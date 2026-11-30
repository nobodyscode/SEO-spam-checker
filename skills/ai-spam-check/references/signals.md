# Signals and how to rate them

Rate each signal 0 to 3. Use `nc` only when the signal applies to this site and you could not check it. A signal that does not apply is a 0: a site with no affiliate links is 0 on thin affiliation, and a site outside sensitive topics is 0 on C3. Never guess a rating to fill a gap.

- **0** clean, or the signal does not apply to this site
- **1** minor, limited to a few pages
- **2** clear and affects a whole section
- **3** severe, or it describes most of the site

The thresholds below are working rules of thumb drawn from Google's published policies and from sites that lost traffic in 2026 updates. Google publishes no thresholds. Treat a number near a boundary as a judgement call and say so.

`score.py` counts the ratings as 0, 15, 55 and 100 risk points, so a handful of 1s does not add up to a warning.

## Where each measurement lives in `scan.py` output

| Signal | Site-wide field | Per-page field (`pages[i]`) |
|---|---|---|
| A1 | `comparison.families[family].templated_share_pct_median`, `summary.templated_share_pct_median_all_pages` | `templated_share_pct` |
| A2 | `inventory.families`, `inventory.root_slug_patterns`, `inventory.linked_but_not_in_sitemap` | |
| A3 | `inventory.lastmod_busiest_days`, `summary.most_common_published_dates` | `trust.date_published`, `trust.date_modified` |
| A4 | `comparison.near_duplicate_pairs`, `summary.duplicate_titles` | `title`, `h1` |
| A5 | `inventory.locale_folders` | `hreflang_alternates`, `lang` |
| B3 | `summary.stock_phrases_per_1000_words_median` | `metrics.stock_phrases`, `metrics.em_dashes_per_1000_words`, `metrics.most_common_sentence_opener` |
| C1 | `summary.pages_with_a_named_person_as_author`, `summary.pages_with_an_organization_as_author`, `summary.distinct_authors` | `trust.author_in_schema`, `trust.byline_in_text` |
| C4 | `summary.pages_with_almost_no_text`, `summary.pages_not_200` | |
| D1 | `summary.target_phrase_share_pct_max`, `summary.pages_with_target_phrase_over_3pct` | `metrics.target_phrase`, `metrics.top_phrases` |
| D2, D3 | `summary.links_per_100_words_max`, `summary.affiliate_links_without_sponsored_or_nofollow` | `links.*` |
| D5 | `summary.pages_with_hidden_text_over_50_words` | `hidden_text_words`, `redirected_to` (present only when the page redirected) |

On a site with fewer URLs than `--max-pages` the scanner reads every page. On larger sites check `inventory.sitemap_urls_not_sampled`, and read by hand any page type the sample missed. `images.img_tags` leaves out inline SVG, which is counted in `images.inline_svg`.

## Contents

- A. Scale and templating
- B. Value and originality
- C. Experience, expertise and trust
- D. Classic spam
- E. Monetisation and honesty
- Reading a page the way a reviewer would

## A. Scale and templating

This group carries the most weight because it is what the scaled content abuse policy describes: many pages made mainly to rank, with little value each, however they were produced.

**A1. Templated text across sibling pages.** `comparison.families[*].templated_share_pct_median` is the share of a page's sentences that repeat word for word on its siblings, after site-wide boilerplate is removed.

| Median templated share in a family | Rating |
|---|---|
| Under 10% | 0 |
| 10 to 20% | 1 |
| 20 to 35% | 2 |
| Over 35% | 3 |

Rate the worst family that holds at least 10% of the site's URLs. On a site under 100 URLs, rate the worst family of five or more pages. Raise the rating one step when the family also shares 70% or more of its H2 headings (`h2_headings_shared_by_80pct_of_pages` divided by `h2_headings_per_page_avg`) and its word counts sit in a narrow band (`word_count_spread_pct` under 30). A repeated call to action or sign-up line is normal and usually explains a share under 15%. Check `examples_of_repeated_sentences` to see what repeats. A shared layout is normal for product and documentation pages. The problem is shared sentences around one swapped term.

**A2. Programmatic page families.** Look at `inventory.families` and `root_slug_patterns`. A family is programmatic when its URLs differ by one slot: a city, a symptom, a competitor, a product, a keyword modifier.

- 0: no such family, or each page holds data or analysis found nowhere else on the site
- 1: one small family (under 20 pages) with real per-page substance
- 2: a family of 20 or more pages, or over 30% of the site, where the per-page substance is thin
- 3: over half the site's URLs come from templates and the pages exist to catch query variations

Size alone is not the offence. A family earns a low rating when each page answers something its siblings cannot.

**A3. Publishing bursts.** Use `lastmod_busiest_days`, `most_common_published_dates`, and any dates the owner or the commit history gives you.

- 0: steady output that fits the team's size
- 1: one batch of 10 to 30 pages
- 2: 50 or more pages appearing within a few days
- 3: hundreds of pages in a few days, or repeated large batches

A sitemap `lastmod` shows the last change, so a redesign or a template edit can put every page on one day. Check published dates or ask before you read a single busy day as a burst. When the site exposes no dates and the owner cannot be asked, rate `nc`. A site under 50 pages cannot show a burst of this kind, so rate it 0.

**A4. Near-duplicate and overlapping pages.** `comparison.near_duplicate_pairs` lists pairs by shared five-word runs.

- 0: no pair above 0.3
- 1: one or two pairs between 0.3 and 0.5
- 2: several pairs above 0.5, or pages competing for one query
- 3: many pairs above 0.6

Also rate up when two pages target the same query with different wording. The script cannot see that, so compare titles and H1s yourself. `summary.duplicate_titles` lists pages that share one title, which often means a page that renders only with JavaScript.

**A5. Bulk translation or spun variants.** Check `inventory.locale_folders` and `hreflang_alternates`.

- 0: no translations, or translations added gradually with local adaptation
- 1: one extra language, reviewed
- 2: several languages added in one batch
- 3: every page machine-translated into several languages at once, including pages that are weak in the original

Google's policy names translating existing content to make many pages with little added value. Translations of weak pages multiply the weakness.

## B. Value and originality

**B1. Original information and effort.** Read at least five pages from different families. For each, ask what a reader gets here that the top results for the same query do not already give.

- 0: first-hand data, tests, photos, tools, cases or analysis on most pages
- 1: mostly original, with some filler sections
- 2: competent summaries of what other pages say
- 3: pages restate common knowledge and could be swapped between sites unnoticed

**B2. Search-first signs.** Google's own warning list: content made mainly to attract search visits, many topics covered in the hope some rank, a word-count target, topics outside the site's expertise, promises of an answer that does not exist, pages that send the reader back to search.

- 0: none
- 1: one sign on a few pages
- 2: two or three signs across a section
- 3: the content plan is a keyword list

Padding is the commonest sign. Look for long introductions before the answer, a definition of the topic the reader just searched for, and FAQ blocks that repeat the body.

**B3. Unedited model prose.** Use `stock_phrases.per_1000_words`, `em_dashes_per_1000_words`, `most_common_sentence_opener` and your own reading.

- 0: natural variation, a point of view, specifics
- 1: occasional stock phrasing
- 2: stock phrases above 3 per 1,000 words, uniform paragraph shapes, the same closing move in every section
- 3: obvious raw output: chat leftovers such as "As an AI", "Here is your article", placeholder brackets, or headings that repeat the prompt

This signal has the lowest weight in its group on purpose. Google states that it does not act on content for being AI-written. Style is weak evidence of how a page was made and no evidence of its value. Never call a page AI-written as a finding. Describe what you saw.

**B4. Accuracy and sourcing.** Verify about ten checkable claims across the pages you read, favouring statistics, citations and prices: follow the citation, or find the primary source. Report how many you checked.

- 0: claims check out and sources are named
- 1: sources missing for minor claims
- 2: statistics with no source, or citations that do not support the sentence they sit under
- 3: invented facts, sources that do not exist, or citations pointing to unrelated papers

Wrong citations are a common mark of unreviewed AI drafting, and Google tells publishers to fact-check AI output by hand before it goes out.

## C. Experience, expertise and trust

Run `score.py --ymyl` when the site covers health, money, safety, legal matters or civic information. Google gives E-E-A-T more weight there.

**C1. Authorship.** Use `summary.pages_with_a_named_author` and `distinct_authors`, then open an author page.

- 0: named authors with a background page that can be verified elsewhere
- 1: named authors with thin biographies
- 2: no bylines where a reader would expect them, or "Admin" and "Team"
- 3: invented authors: stock or AI-generated headshots, credentials that cannot be found, one person credited with hundreds of pages on unrelated topics

Google calls fabricated author profiles deception. An honest organisation byline rates better than an invented expert.

**C2. First-hand experience claims.** Compare what the page says it did with what it shows.

- 0: testing, use or visits are shown with photos, measurements, dates or method
- 1: experience is plausible but lightly evidenced
- 2: "we tested", "our experts reviewed" or "hands-on" with nothing to show for it
- 3: fabricated reviews, invented testimonials, or results the site could not have produced

The reverse also costs trust. A guide that says it recommends products and then states that nothing was tested undercuts itself. The page should say plainly what its recommendations rest on.

**C3. Care on sensitive topics.** Skip with `nc` for sites outside sensitive topics.

- 0: claims match expert consensus, limits are stated, sources are primary
- 1: sound but thinly sourced
- 2: contested ideas presented as settled, or advice without a qualified reviewer
- 3: diagnosis, dosage, legal or financial instructions from an unqualified source, or claims that contradict consensus without saying so

**C4. Site identity.** Look for an About page, a way to reach a person, an address or company record where expected, and policies. When no About or author page exists, record the absence here and read the nearest equivalent. A legal or About page listed in `summary.pages_with_almost_no_text` may be empty for crawlers, which counts as missing.

- 0: all present and specific
- 1: present but generic
- 2: missing About or contact
- 3: no way to tell who runs the site

**C5. Topical focus.**

- 0: one clear subject
- 1: a few adjacent topics
- 2: a section that serves a different audience, added for its search volume or affiliate payout
- 3: no primary purpose

## D. Classic spam

A rating of 3 on D1, D2, D4, D5, D6, D7 or E3 is a breach of a named spam policy. Report it as a breach whatever the total score says. See `google-policies.md` for the policy text.

**D1. Keyword stuffing.** Use `target_phrase.share_of_words_pct`, `top_phrases` and headings.

| Target phrase share of all words | Rating |
|---|---|
| Under 2% | 0 |
| 2 to 3% | 1 |
| 3 to 5% | 2 |
| Over 5%, or lists of cities, phone numbers or keyword variants | 3 |

Read the sentences before you rate. A short page about a named product repeats that name honestly. Stuffing reads unnaturally: the phrase in every heading, in image alt text, in anchors, and forced into sentences where a pronoun belongs. The target phrase is guessed from the title unless you passed `--keyword`, so check the guess.

**D2. Link density and outbound link spam.** Use `links.links_per_100_words`, `anchor_text_share_of_words_pct`, `external_followed`, `most_repeated_anchor` and `affiliate_links_without_sponsored_or_nofollow`.

| In-body links per 100 words | Rating |
|---|---|
| Under 3 | 0 |
| 3 to 5 | 1 |
| 5 to 8 | 2 |
| Over 8 | 3 |

Hub, index and resource pages are link lists by design. Rate them on whether the links help a reader. Rate up for exact-match anchors repeated across pages, followed links in sponsored or guest posts, links to unrelated industries such as gambling, loans or pharmacy, footer or widget links placed site-wide, and paid or affiliate links without `rel="sponsored"` or `rel="nofollow"`. Inbound link schemes need a backlink export. Rate them only when the user supplies one.

**D3. Thin affiliation.**

- 0: no affiliate content, or reviews with original testing, comparisons and pricing
- 1: affiliate pages with some original judgement
- 2: round-ups built from merchant descriptions and star ratings
- 3: cookie-cutter product pages copied from the merchant

**D4. Doorway pages.** Pages for each city, region or query variant that funnel to one destination, or several domains aimed at one query.

- 0: none
- 1: a few location pages with real local detail
- 2: location or variant pages with one swapped term
- 3: networks of such pages or domains

**D5. Hidden text, cloaking and sneaky redirects.** Use `hidden_text_words` and `redirected_to`. To test cloaking, fetch one page with a browser user agent and again with `Googlebot` in the user agent, then compare word counts and titles.

- 0: none
- 1: hidden text that has an accessibility or interface purpose
- 3: text hidden from readers, different content for crawlers, or redirects that send visitors somewhere unexpected

There is no 2 here, so rate 0, 1 or 3. Accordions, tabs and screen-reader text are allowed. The script counts text inside elements hidden with inline styles, so open the page before you call it a breach.

**D6. Scraped or stitched content.** Search an exact sentence from three pages in quotes.

- 0: sentences are unique to the site
- 1: properly quoted excerpts
- 2: rewrites of one source per page
- 3: copied, synonym-swapped or feed-fed pages

**D7. Site reputation and expired domain abuse.** Third-party sections that live on the site for its ranking strength, or a domain bought for its history and filled with unrelated content. Check the domain's past in the Wayback Machine when the topic and the domain name do not fit.

- 0: the site's own content on its own long-held subject
- 1: a few guest or partner pages, labelled and on topic
- 2: a third-party section unrelated to the site, such as coupons, casino or loan reviews
- 3: a repurposed expired domain, or most of the site is rented out

## E. Monetisation and honesty

**E1. Ad and affiliate load.**

- 0: monetisation that stays out of the reader's way
- 1: a banner or two
- 2: ads or affiliate blocks interrupt the main content, or sit above it
- 3: the page is mostly ads, interstitials or affiliate buttons

**E2. Misleading titles and fake freshness.**

- 0: titles describe the page and dates reflect real edits
- 1: mild exaggeration
- 2: a year in every title with unchanged content, or `date_modified` bumped across the site without edits
- 3: titles that promise what the page does not hold

**E3. Misleading functionality and user spam.** Tools that do not do what they claim, fake download or generator pages, back-button hijacking, and uncleaned spam in comments, forums or profiles.

- 0: public tools work as described, user content is moderated, or the site has neither
- 1: a tool that oversells, or a little old comment spam
- 2: a tool page that mostly shows ads, or visible unmoderated spam
- 3: a fake tool or generator, hijacked navigation, or sections overrun with spam

Rate what a visitor can reach without an account. A product behind sign-up is outside this signal.

## Reading a page the way a reviewer would

Numbers find the pages to read. The rating comes from reading. For each sampled page, answer four questions in a line each:

1. Who made this, and can a reader tell?
2. What does this page know that a summary of the top five results would not?
3. Would this page exist if search engines did not?
4. Is every checkable claim true?

A page that fails the second and third questions is the kind a scaled content review looks for, however well it is written.
