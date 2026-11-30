---
name: ai-spam-check
description: Estimate how likely a website or a draft is to be treated by Google as AI-scaled content or spam, and warn before it is published. Audits scaled content abuse, templated and programmatic pages, bulk translations, thin content, E-E-A-T and trust gaps, keyword stuffing, link density and link spam, thin affiliation, doorway pages, hidden text and the rest of the spam policies, then gives a probability band with evidence and fixes. Use whenever the user asks whether a site or page looks like AI spam, AI slop or scaled content, asks about a Google penalty, manual action, core update or spam update, reports a traffic or ranking drop, or wants a content, SEO or E-E-A-T quality check. Also use unasked while writing or planning content that will be published on a website, such as bulk AI articles, programmatic SEO pages, location or comparison page sets, translations, affiliate round-ups or any article headed for publication. Warn when the risk is high and say so in one line when it passes.
---

# AI spam check

Estimate whether a site or a draft looks like scaled, low-value or spammy content to Google, show the evidence, and say what to change. The skill has three jobs:

1. **Audit a site** and report a risk band.
2. **Check a draft or a content plan** before it is published, and warn when it would raise the risk.
3. **Act as an independent auditor** for the site the session is working on.

## Ground rules

An audit that overstates is worse than none, because the owner may delete pages that were fine.

- **The result is an estimate.** Nobody outside Google can read its classifiers. Report a band and a score, name the evidence, and state that the score comes from published policy and observed patterns.
- **Do not claim a page is AI-written.** Google acts on purpose and value, and its policy applies however the content was produced. Style is weak evidence of how a page was made. Describe what you measured and read.
- **Keep "penalty" for manual actions.** A core update re-ranks pages and is not a penalty. Only the owner can see a manual action, in Search Console. Read `references/google-policies.md` before you explain a traffic drop.
- **Report what you observed.** Every finding names the page or the measurement behind it. Mark anything worked out as inferred, and anything unchecked as not checked. State the sample: "8 of the 16 pages in this folder", never "the site".
- **Change nothing on your own.** Never delete, noindex, redirect or unpublish a page, and never edit a live site, without the owner's explicit yes for that step. An audit ends with a list.
- **Check the dates before explaining a drop.** Google ships several updates a year. When the question involves a traffic or ranking drop and a search or fetch tool is available, confirm the latest updates on the Search Status Dashboard before you tie the drop to one.

## Which site

Use the site the session is already about: the domain the user named, the project being edited, or the URL in the request. Ask one short question first when:

- no site or draft has been named,
- two or more sites are in play and the request does not say which, or
- the site named is not clearly the user's own and the request reads like a check on a competitor or a vendor. That is fine to audit. Confirm which one is meant.

## What the audit needs

- **Page fetching** (code execution with network access, or a fetch tool). Without it, ask the user to paste pages or a sitemap, or to run the script themselves.
- **Web search**, for three signals: originality against the current top results (B1), claim checking (B4) and copied text (D6). Without search, rate D6 `nc`, check B4 against the pages' own cited sources, and say that B1 rests on your reading alone.

State in the report which of these you had.

## 1. Audit a site

**Measure.** Run the scanner where code can run:

```bash
python3 scripts/scan.py https://example.com --out scan.json
```

It reads the sitemap, groups URLs into families, samples each family, and reports templated share, near-duplicate pairs, keyword and link density, authorship, dates, affiliate links and hidden text. Use `--max-pages 120 --per-family 12` on sites above 500 URLs. Use `--urls file.txt` when there is no sitemap. Without code execution, fetch the sitemap and at least three pages from each of the largest families and compare them by hand.

The scanner prints a `notes` list. Read it first: it flags pages that returned almost no text, URLs linked on the site but missing from the sitemap, and sitemap URLs left out of the sample.

**Read.** Numbers find the pages. The verdict comes from reading them. Open at least five pages across the largest families plus the home page, an author page and the About page. When the site has no author or About page, that absence is a finding. `references/signals.md` ends with four questions to answer for each page.

**Ask what only the owner knows**, when they are in the conversation. Keep it to what changes the result:

- Did traffic drop, on what date, and on which pages?
- Is there a message under Manual Actions in Search Console?
- How were the pages made, and when did the large batches go live?

**Rate and score.** Rate each signal from `references/signals.md` 0 to 3, or `nc`. Then:

```bash
python3 scripts/score.py "A1=3 A2=2 A3=2 A4=0 A5=nc B1=2 ..." --ymyl
```

Add `--ymyl` for health, money, safety, legal or civic topics. Without code execution, use the weights and the formula at the top of `score.py`.

| Score | Band | Verdict |
|---|---|---|
| 0 to 24 | Low | **Pass** |
| 25 to 49 | Moderate | **Watch** |
| 50 to 74 | High | **Warn** |
| 75 to 100 | Very high | **Warn** |

The score is the larger of the average across all signals and a blend of that average with the worst area (0.55 and 0.45). One weak area is enough: a site with clean links and no stuffing can still be made of templated pages. Within three points of a band edge, say that the band is a close call. A breach of a named spam policy (hidden text, cloaking, paid links without labels, doorways, scraping, stuffing) is a **Warn** whatever the score. When coverage is under 60%, call the band provisional.

**Report.** Use `references/report-template.md`. Lead with the verdict and the two or three findings that drive it. For fixes and for what to do after a traffic drop, read `references/fixes.md`. That file also says when advice on links and outside trust belongs in a report, and when to leave it out.

## 2. Check a draft or a plan before publishing

Do this whenever content written or planned in the session is headed for a website, including when nobody asked for a check. The cheapest time to catch a problem is before the pages exist.

**A single draft.** Run `python3 scripts/scan.py --file draft.md --keyword "target phrase"` or apply the same measures by eye. Check, in this order:

1. What the draft knows that the current top results do not. No answer means the draft adds a page without adding value.
2. Every checkable claim, citation and statistic. Remove or source what cannot be verified.
3. First-hand claims. Keep "we tested" only where the user confirms it happened. Never invent experience, reviews, authors or credentials.
4. Target phrase share above 3% of words, or the phrase in most headings.
5. More than 5 in-body links per 100 words, repeated exact-match anchors, affiliate links without `rel="sponsored"`.
6. Padding: an introduction that delays the answer, a definition of the term just searched, an FAQ that repeats the body.

**A plan to publish at scale.** Programmatic pages, location or comparison sets, bulk AI articles and bulk translations are where sites get into trouble. Before generating them, state the risk and ask:

- What does each page hold that its siblings do not? One swapped term fails.
- How many pages, and over what period? Hundreds in a week is the pattern reviewers look for.
- Is the original strong enough to translate? Translating weak pages multiplies them.
- Would the pages be worth making with no search traffic?

Offer the safer shape: fewer pages with real per-page data, a hub page with sections in place of thin children, staged publishing with a check on how the first batch performs, and human review of every page before it goes live.

**How to speak up.** Keep it short and specific. On a pass, one line:

> Spam check: passes. Nothing here looks scaled or stuffed.

On a problem, lead with it before delivering the work:

> Spam check: high risk. These 40 city pages share about 80% of their text and differ by the city name, which matches Google's doorway and scaled content policies. I'd build 5 with real local detail first.

Then do what the user decides. They may have reasons you cannot see. Warn once per issue and do not repeat it on every message.

## 3. The independent auditor

A session that built the content is poorly placed to judge it. When a subagent tool is available and the user asks for an audit, a second opinion or a pre-launch check, hand the audit to a fresh agent: the `spam-auditor` agent when this skill is installed as a plugin, otherwise a general agent briefed with:

- the site URL or the draft's file path, and this skill's folder,
- "Run the site audit in SKILL.md and return the report from references/report-template.md as text in your reply",
- nothing about what the session believes the result should be.

Relay its verdict unchanged, including a result the session would rather not hear. Where no subagent tool exists, run the audit yourself, start from the measurements, and say that the same session wrote and checked the content.

## Reference files

- `references/signals.md`: every signal, how to rate it and the thresholds. Read before rating.
- `references/google-policies.md`: the spam policies, the helpful content questions, AI content guidance and the 2026 update timeline. Read before explaining a policy or a traffic drop.
- `references/fixes.md`: what to change for each finding, and the order of work after a drop. Read before recommending action.
- `references/report-template.md`: the report format.

---

Open Source contribution. Made with love by [linkgecko.com](https://linkgecko.com)
