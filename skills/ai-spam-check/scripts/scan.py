#!/usr/bin/env python3
"""Measure the signs of scaled, templated or spammy content on a site or in a draft.

Site mode:   python3 scan.py https://example.com [--max-pages 60] [--per-family 8] [--out scan.json]
Pages mode:  python3 scan.py --urls urls.txt [--out scan.json]
Draft mode:  python3 scan.py --file draft.md [--keyword "main phrase"] [--out scan.json]

The script only measures. It gives no verdict. Rate the signals with references/signals.md
and turn the ratings into a score with score.py.

Standard library only. It sends plain GET requests, a few at a time, and reads robots.txt,
the sitemap and a sample of pages. It never logs in, posts or submits anything.
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; content-audit/1.0)"
TIMEOUT = 20
SKIP_TAGS = {"script", "style", "noscript", "template", "svg", "iframe", "select", "option", "button"}
CHROME_TAGS = {"nav", "header", "footer", "aside", "form"}
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BLOCK_TAGS = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "tr", "section", "article",
              "blockquote", "figcaption", "dt", "dd", "br", "ul", "ol", "table", "main", "summary", "details"}
STOP = set("""a an and are as at be been but by can do does for from had has have how i if in into is it its
of on or our so than that the their them then there these they this to up was we were what when which who
will with you your not no more most also about just over out such may should would could any each other
some very after before while where why all one two only own same both few here me my us he she his her
""".split())
# Stock phrases that unedited model output leans on. Weak evidence on their own: a careful
# human writer can use any of them, and edited AI text may use none.
STOCK = [
    "in today's", "in the world of", "in the realm of", "in the ever-evolving", "ever-changing landscape",
    "it's important to note", "it is important to note", "it's worth noting", "it is worth noting",
    "when it comes to", "plays a crucial role", "plays a vital role", "a testament to", "delve into",
    "dive into", "let's dive", "let's explore", "navigating the", "unlock the", "unleash", "game-changer",
    "game changer", "in conclusion", "in summary", "whether you're a", "whether you are a",
    "look no further", "rest assured", "seamless", "robust", "tapestry", "elevate your", "harness the power",
    "at the end of the day", "the bottom line", "not only", "comprehensive guide", "ultimate guide",
    "everything you need to know", "take your", "to the next level", "first and foremost",
]
AFFILIATE = re.compile(
    r"(amazon\.[a-z.]+/.*[?&]tag=|amzn\.to/|[?&](aff|affiliate|aff_id|affid|ref|refid|partner|clickid|irclickid|subid|utm_medium=affiliate)[=_]"
    r"|/go/|/out/|/recommends/|/refer/|shareasale\.com|awin1\.com|impact\.com|go\.skimresources|rstyle\.me|clickbank|rfsn=|/aff/)",
    re.I,
)
HIDDEN_STYLE = re.compile(
    r"(display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0(px|em|rem|%)?\s*(;|$)|opacity\s*:\s*0\s*(;|$)"
    r"|text-indent\s*:\s*-\d{3,}|left\s*:\s*-\d{4,}px)",
    re.I,
)


def fetch(url: str, want_text: bool = True):
    """Return (status, final_url, headers, body). Status 0 means the request failed."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            raw = r.read(4_000_000)
            if r.headers.get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
                try:
                    raw = gzip.decompress(raw)
                except OSError:
                    pass
            body = raw.decode(r.headers.get_content_charset() or "utf-8", "replace") if want_text else raw
            return r.status, r.geturl(), dict(r.headers), body
    except urllib.error.HTTPError as e:
        return e.code, url, dict(e.headers or {}), ""
    except Exception as e:  # network errors, bad TLS, timeouts
        return 0, url, {"error": str(e)[:200]}, ""


class Page(HTMLParser):
    """Pull the text, headings, links and metadata out of one HTML page."""

    def __init__(self, base: str):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.host = urllib.parse.urlparse(base).netloc.lower().removeprefix("www.")
        self.stack: list[str] = []
        self.skip = 0
        self.chrome = 0
        self.hidden_depth: list[int] = []
        self.chrome_depth: list[int] = []
        self.content_depth: list[int] = []
        self.internal_links: set[str] = set()
        self.hidden_words = 0
        self.title = ""
        self.meta: dict[str, str] = {}
        self.canonical = ""
        self.lang = ""
        self.hreflang = 0
        self.headings: list[tuple[str, str]] = []
        self.cur_heading: list[str] | None = None
        self.blocks: list[str] = []
        self.cur: list[str] = []
        self.links: list[dict] = []
        self.cur_link: dict | None = None
        self.jsonld: list[str] = []
        self.in_jsonld = False
        self.in_title = False
        self.images = 0
        self.images_no_alt = 0
        self.has_main = False
        self.main_depth = 0
        self.author_hint = ""

    def flush(self):
        text = re.sub(r"\s+", " ", "".join(self.cur)).strip()
        if text:
            self.blocks.append(text)
        self.cur = []

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang", "")
        if tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
            return
        if tag == "link":
            rel = a.get("rel", "").lower()
            if "canonical" in rel:
                self.canonical = urllib.parse.urljoin(self.base, a.get("href", ""))
            if "alternate" in rel and a.get("hreflang"):
                self.hreflang += 1
            return
        if tag == "img":
            self.images += 1
            if not a.get("alt", "").strip():
                self.images_no_alt += 1
            return
        if tag in VOID_TAGS:
            if tag == "br":
                self.cur.append(" ")
            return
        self.stack.append(tag)
        if tag == "script" and "ld+json" in a.get("type", "").lower():
            self.in_jsonld = True
            self.jsonld.append("")
        if tag in SKIP_TAGS:
            self.skip += 1
        if tag in ("main", "article") or a.get("role") == "main":
            self.has_main = True
            self.content_depth.append(len(self.stack))
        # A <header> or <footer> inside <main> or <article> is the page's own hero or byline.
        if tag in CHROME_TAGS and not (tag in ("header", "footer") and self.content_depth):
            self.chrome += 1
            self.chrome_depth.append(len(self.stack))
        if tag == "title":
            self.in_title = True
        style = a.get("style", "")
        if (style and HIDDEN_STYLE.search(style)) or "hidden" in a and tag not in ("input",):
            # aria-hidden is not counted: it hides from screen readers, not from sighted readers.
            self.hidden_depth.append(len(self.stack))
        cls = (a.get("class", "") + " " + a.get("rel", "") + " " + a.get("itemprop", "")).lower()
        if not self.author_hint and re.search(r"\b(author|byline)\b", cls):
            self.author_hint = "markup"
        if tag in BLOCK_TAGS:
            self.flush()
        if re.fullmatch(r"h[1-6]", tag):
            self.cur_heading = []
        if tag == "a" and a.get("href"):
            href = urllib.parse.urljoin(self.base, a["href"])
            self.cur_link = {"href": href, "rel": a.get("rel", "").lower(), "text": [],
                             "chrome": self.chrome > 0}

    def handle_endtag(self, tag):
        if tag in VOID_TAGS or tag not in self.stack:
            return
        while self.stack:
            top = self.stack.pop()
            depth = len(self.stack) + 1
            if self.hidden_depth and self.hidden_depth[-1] == depth:
                self.hidden_depth.pop()
            if top in SKIP_TAGS:
                self.skip = max(0, self.skip - 1)
            if self.chrome_depth and self.chrome_depth[-1] == depth:
                self.chrome_depth.pop()
                self.chrome = max(0, self.chrome - 1)
            if self.content_depth and self.content_depth[-1] == depth:
                self.content_depth.pop()
            if top == "script":
                self.in_jsonld = False
            if top == "title":
                self.in_title = False
            if re.fullmatch(r"h[1-6]", top) and self.cur_heading is not None:
                text = re.sub(r"\s+", " ", "".join(self.cur_heading)).strip()
                if text:
                    self.headings.append((top, text))
                self.cur_heading = None
            if top == "a" and self.cur_link is not None:
                self.cur_link["text"] = re.sub(r"\s+", " ", "".join(self.cur_link["text"])).strip()
                self.links.append(self.cur_link)
                self.cur_link = None
            if top in BLOCK_TAGS:
                self.flush()
            if top == tag:
                break

    def handle_data(self, data):
        if self.in_jsonld and self.jsonld:
            self.jsonld[-1] += data
            return
        if self.in_title:
            self.title += data
            return
        if self.skip:
            return
        if self.hidden_depth:
            self.hidden_words += len(data.split())
            return
        if self.cur_link is not None:
            self.cur_link["text"].append(data)
        if self.cur_heading is not None:
            self.cur_heading.append(data)
        if self.chrome:
            return
        self.cur.append(data)


def words(text: str) -> list[str]:
    return re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", text.lower(), re.UNICODE)


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?。])\s+|\n+", text)
    return [p.strip() for p in parts if p.strip()]


def norm(s: str) -> str:
    return re.sub(r"[^\w\s]", "", re.sub(r"\d+", "#", s.lower())).strip()


def ngram_counts(tokens: list[str], n: int) -> Counter:
    return Counter(" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1))


def text_metrics(text: str, title: str = "", keyword: str = "") -> dict:
    """Keyword, repetition and stock-phrase measurements for one piece of text."""
    toks = words(text)
    total = len(toks)
    sents = sentences(text)
    out: dict = {"words": total, "sentences": len(sents)}
    if total < 50:
        return out
    lengths = [len(words(s)) for s in sents if words(s)]
    if lengths:
        mean = sum(lengths) / len(lengths)
        var = sum((x - mean) ** 2 for x in lengths) / len(lengths)
        out["sentence_len_mean"] = round(mean, 1)
        out["sentence_len_stdev"] = round(var ** 0.5, 1)
    content = [t for t in toks if t not in STOP and len(t) > 2]
    uni = Counter(content)
    out["top_words"] = [{"term": w, "count": c, "per_100_words": round(100 * c / total, 2)} for w, c in uni.most_common(8)]
    phrases = []
    for n in (2, 3):
        for p, c in ngram_counts(toks, n).most_common(60):
            parts = p.split()
            if parts[0] in STOP or parts[-1] in STOP or c < 3:
                continue
            phrases.append({"phrase": p, "count": c, "per_100_words": round(100 * c * n / total, 2)})
    phrases.sort(key=lambda x: -x["per_100_words"])
    out["top_phrases"] = phrases[:8]
    target = keyword.lower().strip()
    if not target and title:
        t = [w for w in words(re.split(r"[|:·—–-]\s", title)[0]) if w not in STOP]
        tt = ngram_counts([w for w in words(title)], 2)
        cand = [p for p in tt if not set(p.split()) & STOP]
        target = max(cand, key=lambda p: text.lower().count(p), default=" ".join(t[:2])) if cand else " ".join(t[:2])
    if target:
        hits = len(re.findall(r"(?<!\w)" + re.escape(target) + r"(?!\w)", text.lower()))
        n = max(1, len(target.split()))
        out["target_phrase"] = {"phrase": target, "count": hits, "share_of_words_pct": round(100 * hits * n / total, 2),
                                "source": "given" if keyword else "guessed from title"}
    low = text.lower()
    stock = {p: low.count(p) for p in STOCK if low.count(p)}
    out["stock_phrases"] = {"count": sum(stock.values()), "per_1000_words": round(1000 * sum(stock.values()) / total, 1),
                            "found": dict(sorted(stock.items(), key=lambda x: -x[1])[:10])}
    out["em_dashes_per_1000_words"] = round(1000 * text.count("—") / total, 1)
    openers = Counter(" ".join(words(s)[:2]) for s in sents if len(words(s)) > 3)
    if openers and len(sents) >= 10:
        top, c = openers.most_common(1)[0]
        out["most_common_sentence_opener"] = {"opener": top, "share_pct": round(100 * c / len(sents), 1)}
    return out


def jsonld_facts(blocks: list[str]) -> dict:
    types: Counter = Counter()
    author, published, modified = "", "", ""

    def walk(node):
        nonlocal author, published, modified
        if isinstance(node, list):
            for x in node:
                walk(x)
        elif isinstance(node, dict):
            t = node.get("@type")
            for x in (t if isinstance(t, list) else [t]):
                if isinstance(x, str):
                    types[x] += 1
            a = node.get("author")
            if a and not author:
                first = a[0] if isinstance(a, list) and a else a
                author = first.get("name", "") if isinstance(first, dict) else str(first)
                if isinstance(first, dict) and first.get("@type") == "Organization":
                    author = "(organization) " + author
            published = published or str(node.get("datePublished", ""))[:10]
            modified = modified or str(node.get("dateModified", ""))[:10]
            for v in node.values():
                walk(v)

    for b in blocks:
        try:
            walk(json.loads(b))
        except Exception:
            continue
    return {"types": dict(types), "author": author, "date_published": published, "date_modified": modified}


def analyse_page(url: str) -> dict:
    status, final, headers, body = fetch(url)
    rec: dict = {"url": url, "status": status}
    if final.rstrip("/") != url.rstrip("/"):
        rec["redirected_to"] = final
    if status != 200 or not body:
        if "error" in headers:
            rec["error"] = headers["error"]
        return rec
    ctype = (headers.get("Content-Type") or headers.get("content-type") or "").lower()
    if "html" not in ctype and "<html" not in body[:2000].lower():
        rec["skipped"] = "not HTML"
        return rec
    p = Page(final)
    try:
        p.feed(body)
        p.flush()
    except Exception as e:
        rec["parse_error"] = str(e)[:120]
    text = "\n".join(p.blocks)
    rec.update({
        "title": re.sub(r"\s+", " ", p.title).strip(),
        "meta_description": p.meta.get("description", "")[:300],
        "robots_meta": ", ".join(x for x in (p.meta.get("robots", ""), ("googlebot: " + p.meta["googlebot"]) if p.meta.get("googlebot") else "") if x),
        "x_robots_tag": headers.get("X-Robots-Tag") or headers.get("x-robots-tag") or "",
        "canonical": p.canonical,
        "canonical_is_self": (not p.canonical) or p.canonical.rstrip("/") == final.rstrip("/"),
        "lang": p.lang,
        "hreflang_alternates": p.hreflang,
        "h1": [t for h, t in p.headings if h == "h1"][:3],
        "h2": [t for h, t in p.headings if h == "h2"][:40],
    })
    rec["text"] = text
    m = text_metrics(text, rec["title"])
    rec["metrics"] = m
    total = max(1, m["words"])
    body_links = [l for l in p.links if not l["chrome"] and l["href"].startswith("http")]
    internal, external = [], []
    for l in body_links:
        h = urllib.parse.urlparse(l["href"]).netloc.lower().removeprefix("www.")
        (internal if h == p.host or h.endswith("." + p.host) else external).append(l)
    anchor_words = sum(len(l["text"].split()) for l in body_links)
    aff = [l for l in external + internal if AFFILIATE.search(l["href"])]
    unq = [l for l in aff if not re.search(r"sponsored|nofollow", l["rel"])]
    ext_follow = [l for l in external if not re.search(r"sponsored|nofollow|ugc", l["rel"])]
    anchors = Counter(l["text"].lower() for l in body_links if l["text"])
    rec["links"] = {
        "in_body_internal": len(internal),
        "in_body_external": len(external),
        "external_followed": len(ext_follow),
        "external_domains": len({urllib.parse.urlparse(l["href"]).netloc for l in external}),
        "links_per_100_words": round(100 * len(body_links) / total, 2),
        "anchor_text_share_of_words_pct": min(100.0, round(100 * anchor_words / total, 1)),
        "affiliate_style_links": len(aff),
        "affiliate_links_without_sponsored_or_nofollow": len(unq),
        "most_repeated_anchor": dict(anchors.most_common(1)) if anchors and anchors.most_common(1)[0][1] > 2 else {},
        "all_links_incl_navigation": len(p.links),
    }
    ld = jsonld_facts(p.jsonld)
    byline = re.search(r"(?:^|\n)\s*(?:written |reviewed |medically reviewed )?by\s+([A-Z][\w.'-]+(?:\s+[A-Z][\w.'-]+){0,3})", text)
    rec["trust"] = {
        "author_in_schema": ld["author"],
        "author_meta": p.meta.get("author", ""),
        "byline_in_text": byline.group(1) if byline else "",
        "author_markup_present": bool(p.author_hint),
        "date_published": ld["date_published"] or p.meta.get("article:published_time", "")[:10],
        "date_modified": ld["date_modified"] or p.meta.get("article:modified_time", "")[:10],
        "schema_types": ld["types"],
    }
    rec["trust"]["author_kind"] = ("organization" if ld["author"].startswith("(organization)") else "person") if (
        ld["author"] or byline or p.meta.get("author")) else "none"
    rec["internal_links_found"] = sorted({l["href"].split("#")[0].split("?")[0] for l in p.links
                                          if urllib.parse.urlparse(l["href"]).netloc.lower().removeprefix("www.") == p.host})[:300]
    rec["hidden_text_words"] = p.hidden_words
    rec["images"] = {"img_tags": p.images, "without_alt": p.images_no_alt, "inline_svg": body.lower().count("<svg")}
    rec["html_bytes"] = len(body)
    rec["text_to_html_pct"] = round(100 * len(text) / max(1, len(body)), 1)
    return rec


def sitemap_urls(site: str, cap: int = 5000) -> tuple[list[dict], list[str]]:
    notes: list[str] = []
    root = f"{urllib.parse.urlparse(site).scheme}://{urllib.parse.urlparse(site).netloc}"
    status, _, _, robots = fetch(root + "/robots.txt")
    maps = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots) if status == 200 else []
    if not maps:
        maps = [root + "/sitemap.xml", root + "/sitemap_index.xml"]
        notes.append("robots.txt names no sitemap; tried /sitemap.xml and /sitemap_index.xml")
    seen, queue, urls = set(), list(maps), []
    while queue and len(urls) < cap and len(seen) < 60:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        status, _, _, body = fetch(sm)
        if status != 200 or "<" not in body[:500]:
            notes.append(f"sitemap not readable: {sm} (status {status})")
            continue
        if "<sitemapindex" in body[:2000].lower():
            queue.extend(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body))
            continue
        for block in re.findall(r"<url>(.*?)</url>", body, re.S):
            loc = re.search(r"<loc>\s*([^<\s]+)\s*</loc>", block)
            if not loc:
                continue
            lm = re.search(r"<lastmod>\s*([^<\s]+)\s*</lastmod>", block)
            urls.append({"url": loc.group(1).replace("&amp;", "&"), "lastmod": (lm.group(1)[:10] if lm else "")})
            if len(urls) >= cap:
                notes.append(f"sitemap capped at {cap} URLs")
                break
    return urls, notes


LOCALE = re.compile(r"^[a-z]{2}(-[a-zA-Z]{2,4})?$")
ROOT_PATTERNS: dict[str, str] = {}  # slug word -> family name, filled from the sitemap


def family_of(url: str) -> str:
    """Group a URL with its siblings: locale prefix plus the first path folder."""
    segs = [s for s in urllib.parse.urlparse(url).path.split("/") if s]
    if not segs:
        return "/"
    locale = ""
    if LOCALE.match(segs[0]) and len(segs[0]) <= 7:
        locale = "/" + segs[0]
        segs = segs[1:]
    if not segs:
        return locale + "/"
    if len(segs) == 1:
        # Root-level pages: group by a shared last or first slug word, e.g. "-alternative".
        parts = re.split(r"[-_]", segs[0])
        if len(parts) > 1:
            for key in ("tail:" + parts[-1], "head:" + parts[0]):
                if key in ROOT_PATTERNS:
                    return locale + "/" + ROOT_PATTERNS[key]
        return locale + "/(root)"
    return locale + "/" + segs[0] + "/*"


def slug_patterns(urls: list[str]) -> dict:
    """Find root-level slugs that share a first or last word, a sign of one template."""
    tail, head = Counter(), Counter()
    for u in urls:
        segs = [s for s in urllib.parse.urlparse(u).path.split("/") if s]
        if len(segs) != 1:
            continue
        parts = re.split(r"[-_]", segs[0])
        if len(parts) > 1:
            tail["*-" + parts[-1]] += 1
            head[parts[0] + "-*"] += 1
    found = {k: v for k, v in (tail + head).most_common(8) if v >= 5}
    for k in found:
        ROOT_PATTERNS[("tail:" + k[2:]) if k.startswith("*-") else ("head:" + k[:-2])] = k
    return found


def pick_sample(urls: list[dict], home: str, max_pages: int, per_family: int) -> list[str]:
    fams: dict[str, list[str]] = defaultdict(list)
    for u in urls:
        fams[family_of(u["url"])].append(u["url"])
    if len(urls) <= max_pages:
        return list(dict.fromkeys([home] + [u["url"] for u in urls]))[:max_pages + 1]
    sample = [home]
    order = sorted(fams.items(), key=lambda kv: -len(kv[1]))
    for fam, members in order:
        take = per_family if len(members) >= 5 else min(3, len(members))
        step = max(1, len(members) // take)
        sample.extend(members[::step][:take])
    out, seen = [], set()
    for u in sample:
        if u.rstrip("/") not in seen:
            seen.add(u.rstrip("/"))
            out.append(u)
    return out[:max_pages]


def shingles(text: str, n: int = 5) -> set:
    t = words(text)
    return {" ".join(t[i:i + n]) for i in range(0, max(0, len(t) - n + 1))}


def compare_pages(pages: list[dict]) -> dict:
    """Templated share per page, family summaries and near-duplicate pairs."""
    ok = [p for p in pages if p.get("text") and p["metrics"]["words"] >= 80]
    if len(ok) < 3:
        return {"note": "fewer than 3 readable pages, so pages were not compared"}
    sent_sets = {}
    for p in ok:
        sent_sets[p["url"]] = {norm(s) for s in sentences(p["text"]) if len(words(s)) >= 6}
    everywhere = Counter(s for ss in sent_sets.values() for s in ss)
    chrome = {s for s, c in everywhere.items() if c >= max(4, 0.6 * len(ok))}
    fams: dict[str, list[dict]] = defaultdict(list)
    for p in ok:
        fams[family_of(p["url"])].append(p)
    fam_out = {}
    for fam, members in fams.items():
        if len(members) < 3:
            continue
        counts = Counter(s for m in members for s in (sent_sets[m["url"]] - chrome))
        shares = []
        for m in members:
            own = sent_sets[m["url"]] - chrome
            if not own:
                continue
            rep = sum(1 for s in own if counts[s] >= 3 or (counts[s] >= 2 and len(members) <= 4))
            m["templated_share_pct"] = round(100 * rep / len(own), 1)
            shares.append(m["templated_share_pct"])
        h2sets = [set(norm(h) for h in m.get("h2", [])) for m in members]
        h2count = Counter(h for hs in h2sets for h in hs)
        shared_h2 = [h for h, c in h2count.items() if c >= 0.8 * len(members)]
        avg_h2 = sum(len(hs) for hs in h2sets) / max(1, len(h2sets))
        titles = [words(m.get("title", "")) for m in members]
        tcount = Counter(w for t in titles for w in set(t))
        common_t = {w for w, c in tcount.items() if c >= 0.8 * len(members)}
        tshare = [len([w for w in t if w in common_t]) / len(t) for t in titles if t]
        wc = sorted(m["metrics"]["words"] for m in members)
        fam_out[fam] = {
            "pages_compared": len(members),
            "templated_share_pct_median": sorted(shares)[len(shares) // 2] if shares else None,
            "templated_share_pct_max": max(shares) if shares else None,
            "h2_headings_shared_by_80pct_of_pages": len(shared_h2),
            "h2_headings_per_page_avg": round(avg_h2, 1),
            "title_words_shared_pct": round(100 * sum(tshare) / len(tshare), 1) if tshare else None,
            "word_count_min_median_max": [wc[0], wc[len(wc) // 2], wc[-1]],
            "word_count_spread_pct": round(100 * (wc[-1] - wc[0]) / max(1, wc[len(wc) // 2]), 1),
            "examples_of_repeated_sentences": [s for s, c in counts.most_common(40) if c >= 3][:3],
        }
    sh = {p["url"]: shingles("\n".join(s for s in sentences(p["text"]) if norm(s) not in chrome)) for p in ok}
    pairs = []
    for i in range(len(ok)):
        for j in range(i + 1, len(ok)):
            a, b = sh[ok[i]["url"]], sh[ok[j]["url"]]
            if not a or not b:
                continue
            inter = len(a & b)
            if inter < 20:
                continue
            jac = inter / len(a | b)
            if jac >= 0.3:
                pairs.append({"a": ok[i]["url"], "b": ok[j]["url"], "similarity": round(jac, 2)})
    pairs.sort(key=lambda x: -x["similarity"])
    return {"families": fam_out, "near_duplicate_pairs": pairs[:15],
            "site_chrome_sentences_ignored": len(chrome)}


def summarise(pages: list[dict]) -> dict:
    ok = [p for p in pages if p.get("metrics") and p["metrics"]["words"] >= 50]
    if not ok:
        return {}

    def med(vals):
        vals = sorted(vals)
        return vals[len(vals) // 2] if vals else None

    named = [p for p in ok if p["trust"]["author_kind"] == "person"]
    orgs = [p for p in ok if p["trust"]["author_kind"] == "organization"]
    titles = Counter(p.get("title", "") for p in pages if p.get("title"))
    empty = [p["url"] for p in pages if p.get("status") == 200 and p.get("metrics", {}).get("words", 0) < 50 and not p.get("skipped")]
    authors = Counter((p["trust"]["author_in_schema"] or p["trust"]["byline_in_text"] or p["trust"]["author_meta"]) for p in named)
    kw = [p["metrics"]["target_phrase"]["share_of_words_pct"] for p in ok if p["metrics"].get("target_phrase")]
    dated = [p["trust"]["date_published"] for p in ok if p["trust"]["date_published"]]
    return {
        "pages_read": len(ok),
        "word_count_median": med([p["metrics"]["words"] for p in ok]),
        "pages_under_300_words": sum(1 for p in ok if p["metrics"]["words"] < 300),
        "pages_with_almost_no_text": empty[:20],
        "duplicate_titles": {t: c for t, c in titles.most_common(5) if c > 1},
        "pages_with_a_named_person_as_author": len(named),
        "pages_with_an_organization_as_author": len(orgs),
        "distinct_authors": dict(authors.most_common(6)),
        "pages_with_a_published_date": len(dated),
        "most_common_published_dates": dict(Counter(dated).most_common(5)),
        "target_phrase_note": "The target phrase is guessed from each title. Read the page before treating a high share as stuffing: brand and product names repeat honestly.",
        "target_phrase_share_pct_median": med(kw),
        "target_phrase_share_pct_max": max(kw) if kw else None,
        "pages_with_target_phrase_over_3pct": sum(1 for x in kw if x > 3),
        "stock_phrases_per_1000_words_median": med([p["metrics"]["stock_phrases"]["per_1000_words"] for p in ok if "stock_phrases" in p["metrics"]]),
        "links_per_100_words_median": med([p["links"]["links_per_100_words"] for p in ok]),
        "links_per_100_words_max": max(p["links"]["links_per_100_words"] for p in ok),
        "anchor_text_share_pct_max": max(p["links"]["anchor_text_share_of_words_pct"] for p in ok),
        "pages_with_affiliate_style_links": sum(1 for p in ok if p["links"]["affiliate_style_links"]),
        "affiliate_links_without_sponsored_or_nofollow": sum(p["links"]["affiliate_links_without_sponsored_or_nofollow"] for p in ok),
        "pages_with_hidden_text_over_50_words": [p["url"] for p in ok if p["hidden_text_words"] > 50][:10],
        "pages_noindexed": [p["url"] for p in pages if re.search(r"noindex", (p.get("robots_meta", "") + p.get("x_robots_tag", "")), re.I)][:20],
        "pages_canonical_elsewhere": [p["url"] for p in ok if not p["canonical_is_self"]][:20],
        "pages_not_200": [{"url": p["url"], "status": p["status"]} for p in pages if p["status"] != 200][:20],
        "templated_share_pct_median_all_pages": med([p["templated_share_pct"] for p in ok if "templated_share_pct" in p]),
    }


def site_scan(args) -> dict:
    site = args.site if "://" in args.site else "https://" + args.site
    host = urllib.parse.urlparse(site).netloc
    home = f"{urllib.parse.urlparse(site).scheme}://{host}/"
    notes: list[str] = []
    if args.urls:
        with open(args.urls) as f:
            listed = [{"url": l.strip(), "lastmod": ""} for l in f if l.strip().startswith("http")]
    else:
        listed, notes = sitemap_urls(site)
    listed = [u for u in listed if urllib.parse.urlparse(u["url"]).netloc.removeprefix("www.") == host.removeprefix("www.")] or listed
    patterns = slug_patterns([u["url"] for u in listed])
    fam_sizes = Counter(family_of(u["url"]) for u in listed)
    lastmods = Counter(u["lastmod"] for u in listed if u["lastmod"])
    top_day = lastmods.most_common(1)[0] if lastmods else ("", 0)
    locales = Counter(m.group(0) for u in listed
                      if (m := re.match(r"[a-z]{2}(-[a-zA-Z]{2,4})?(?=/|$)", urllib.parse.urlparse(u["url"]).path.lstrip("/"))))
    inventory = {
        "urls_in_sitemap": len(listed),
        "families": [{"family": f, "urls": c, "share_pct": round(100 * c / max(1, len(listed)), 1)} for f, c in fam_sizes.most_common(20)],
        "root_slug_patterns": patterns,
        "locale_folders": dict(locales.most_common(12)),
        "lastmod_present_on": sum(lastmods.values()),
        "lastmod_busiest_days": dict(lastmods.most_common(6)),
        "share_of_urls_on_busiest_lastmod_day_pct": round(100 * top_day[1] / max(1, len(listed)), 1),
    }
    if not listed:
        notes.append("No sitemap URLs found. Only the homepage and its links were read; pass --urls with a list for a real sample.")
    sample = [u["url"] for u in listed] if args.urls else pick_sample(listed, home, args.max_pages, args.per_family)
    if not listed:
        st, fin, _, body = fetch(home)
        p = Page(fin)
        try:
            p.feed(body)
        except Exception:
            pass
        own = [l["href"].split("#")[0] for l in p.links if urllib.parse.urlparse(l["href"]).netloc.removeprefix("www.") == host.removeprefix("www.")]
        sample = list(dict.fromkeys([home] + own))[:args.max_pages]
    with ThreadPoolExecutor(max_workers=4) as ex:
        pages = list(ex.map(analyse_page, sample))
    comparison = compare_pages(pages)
    summary = summarise(pages)
    key = lambda u: u.rstrip("/")
    listed_set, sampled_set = {key(u["url"]) for u in listed}, {key(u) for u in sample}
    found = {key(l) for p in pages for l in p.get("internal_links_found", [])}
    unlisted = sorted(u for u in found - listed_set - {key(home)}
                      if not re.search(r"\.(png|jpe?g|gif|svg|webp|css|js|pdf|xml|ico|zip|woff2?)$|/(login|signup|sign-in|cart|account|admin|api)\b", u, re.I))
    inventory["sitemap_urls_not_sampled"] = len(listed_set - sampled_set)
    inventory["sitemap_urls_not_sampled_examples"] = sorted(listed_set - sampled_set)[:15]
    inventory["linked_but_not_in_sitemap"] = unlisted[:40] if listed else []
    if summary.get("pages_with_almost_no_text"):
        notes.append(f"{len(summary['pages_with_almost_no_text'])} sampled pages returned almost no text. They may render only with JavaScript; "
                     "open them in a browser before judging, and note that crawlers may see them empty too.")
    if unlisted and listed:
        notes.append(f"{len(unlisted)} internal URLs are linked from sampled pages but absent from the sitemap. Check them for page families the sitemap hides.")
    notes.append("Pages were fetched with a generic crawler user agent. A site behind bot protection may answer differently to a browser.")
    for p in pages:
        p.pop("text", None)
        p.pop("internal_links_found", None)
    return {"mode": "site", "site": home, "scanned_at": time.strftime("%Y-%m-%d"), "notes": notes,
            "inventory": inventory, "sample_size": len(sample), "summary": summary,
            "comparison": comparison, "pages": pages}


def draft_scan(args) -> dict:
    with open(args.file, encoding="utf-8", errors="replace") as f:
        raw = f.read()
    title = ""
    m = re.search(r"(?m)^#\s+(.+)$", raw) or re.search(r"(?is)<title>(.*?)</title>", raw)
    if m:
        title = m.group(1).strip()
    if "<html" in raw[:3000].lower() or "<body" in raw.lower():
        p = Page("https://draft.invalid/")
        p.feed(raw)
        p.flush()
        text, links = "\n".join(p.blocks), [l["href"] for l in p.links]
    else:
        links = re.findall(r"\]\((https?://[^)\s]+)\)", raw) + re.findall(r"(?<!\()\bhttps?://[^\s)>\]]+", raw)
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", raw)
        text = re.sub(r"(?m)^\s*[#>*+-]+\s*", "", re.sub(r"[`*_]{1,3}", "", text))
    m = text_metrics(text, title, args.keyword or "")
    total = max(1, m["words"])
    aff = [l for l in links if AFFILIATE.search(l)]
    heads = re.findall(r"(?m)^#{1,6}\s+(.+)$", raw)
    kw = (m.get("target_phrase") or {}).get("phrase", "")
    return {"mode": "draft", "file": args.file, "scanned_at": time.strftime("%Y-%m-%d"), "title": title, "metrics": m,
            "links": {"count": len(links), "links_per_100_words": round(100 * len(links) / total, 2),
                      "distinct_domains": len({urllib.parse.urlparse(l).netloc for l in links}),
                      "affiliate_style_links": len(aff)},
            "headings": {"count": len(heads),
                         "containing_target_phrase": sum(1 for h in heads if kw and kw in h.lower())},
            "note": "A draft scan covers keyword, link and phrasing signals only. Originality, accuracy and scale need judgement."}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", nargs="?", help="site URL or domain")
    ap.add_argument("--urls", help="text file with one URL per line; read these pages and skip the sitemap")
    ap.add_argument("--file", help="draft file (markdown, text or HTML) to check before publishing")
    ap.add_argument("--keyword", help="target keyword of the draft")
    ap.add_argument("--max-pages", type=int, default=60)
    ap.add_argument("--per-family", type=int, default=8)
    ap.add_argument("--out", help="write the full JSON here")
    args = ap.parse_args()
    if args.file:
        result = draft_scan(args)
    else:
        if not args.site and args.urls:
            with open(args.urls) as f:
                args.site = next((l.strip() for l in f if l.strip().startswith("http")), None)
        if not args.site:
            ap.error("give a site URL, --urls or --file")
        result = site_scan(args)
    if args.out:
        with open(args.out, "w") as f:
            json.dump(result, f, indent=1, ensure_ascii=False)
        brief = {k: v for k, v in result.items() if k != "pages"}
        if result["mode"] == "site":
            brief["pages"] = f"{len(result['pages'])} page records are in {args.out}"
        print(json.dumps(brief, indent=1, ensure_ascii=False))
    else:
        print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
