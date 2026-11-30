# What Google has published

Collected on 30 November 2026 from Google Search Central and the Search Status Dashboard. Policy pages change and new updates arrive several times a year. When a search or fetch tool is available, check the two links below before you quote a date or a policy, and prefer what you find there over this file.

- Spam policies: https://developers.google.com/search/docs/essentials/spam-policies
- Ranking update history: https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history

Everything in this file is paraphrased. Quote Google directly only from a page you have just read.

## Contents

- Three facts that keep an audit honest
- Scaled content abuse
- Google's guidance on generative AI
- Helpful content and E-E-A-T
- The other spam policies
- 2026 update timeline
- What Google says to do after a core update

## Three facts that keep an audit honest

1. **Google does not act on content for being AI-written.** The scaled content abuse policy applies however the pages were produced: by people, by software or by both. Purpose and value decide it. So this skill estimates the risk that a site looks like scaled, low-value content. It does not detect AI authorship, and no tool can do that reliably.
2. **A core update is not a penalty.** Core updates re-rank the whole index and Google does not say what any one of them targeted. A site can fall because other pages now serve the query better. A **manual action** is the real penalty: a human reviewer applies it for a spam policy breach and it appears in Search Console under Security and Manual Actions. Spam updates and SpamBrain apply the spam policies automatically and leave no message.
3. **Nobody outside Google can read its classifiers.** Any score from this skill is an estimate from published policy and observed patterns. Say that in every report.

## Scaled content abuse

Definition: many pages generated mainly to manipulate rankings and not to help users, usually large volumes of unoriginal, low-value content, however it is produced.

Google's examples:

- Using generative AI or similar tools to make many pages without adding value for users
- Scraping feeds, search results or other content to make many pages, including by synonym swapping, translating or other automated transformation, with little value added
- Stitching or combining content from different pages without adding value
- Creating multiple sites to hide the scaled nature of the content
- Many pages that make little sense to a reader but contain search keywords

Google's instruction for sites that host such content is to keep it out of Search.

The Search Quality Rater Guidelines cover the same ground in section 4.6.5 (scaled content abuse) and 4.6.6 (main content made with little effort, originality or added value). Raters judge main content on effort, originality, talent or skill, and accuracy. Mass-generated text published without oversight or curation counts as little to no effort. Rater scores do not rank pages directly. They show what Google's systems are trained to reward.

## Google's guidance on generative AI

- Generative AI is useful for research and for giving structure to original content.
- Generating many pages without adding value may breach the scaled content abuse policy.
- Fact-check and review all AI output by hand before publishing, because models can state things that are false.
- The same review applies to titles, meta descriptions, structured data and image alt text.
- Tell readers how content was made where they would reasonably wonder. Disclosure is encouraged. It does not make low-value content acceptable.
- Merchant listings: AI-generated images need IPTC `TrainedAlgorithmicMedia` metadata, and AI-generated titles and descriptions must be labelled.

## Helpful content and E-E-A-T

E-E-A-T stands for experience, expertise, authoritativeness and trust. Trust matters most. It is not a single ranking factor. Google weighs it more heavily on topics that affect health, money, safety or society.

Google's self-assessment, condensed:

- **Content:** original information or analysis, a complete treatment, insight beyond the obvious, real added value over sources, an honest descriptive title, no sign of mass production across many pages or sites.
- **Expertise:** clear sourcing, an author or site background a reader can check, written or reviewed by someone who knows the topic, no easily verified errors.
- **People-first:** an audience that would value the page if they came directly, first-hand experience, a clear site focus, a reader who leaves with what they came for.
- **Search-first warning signs:** made mainly for search visits, many topics in the hope some rank, heavy automation across many topics, summaries that add little, trend-chasing outside the audience, a word-count target, a niche entered without expertise, answers promised that do not exist, dates changed to look fresh, content added or removed to look fresh.
- **Who, how, why:** who made the page, how it was made (including any automation), and why. "Why" should be to help people. Using automation mainly to manipulate rankings is the scaled content abuse policy again. Made-up author names, AI headshots and false credentials are deception.

## The other spam policies

| Policy | What it covers | What to look for |
|---|---|---|
| Cloaking | Different content for users and search engines | Compare a browser fetch with a Googlebot user-agent fetch |
| Doorway abuse | Pages or sites built for similar queries that funnel to one destination | City and variant pages with one swapped term, several domains for one query |
| Expired domain abuse | Buying an old domain to rank unrelated low-value content | Topic does not fit the domain's history |
| Hacked content | Content or redirects injected through a security hole | Pages the owner did not make, foreign-language or pharmacy pages |
| Hidden text and links | Text or links readers cannot see | White on white, off-screen positioning, zero font size, one-character links |
| Keyword stuffing | Keywords or numbers repeated to rank | Unnatural repetition, blocks of cities or phone numbers |
| Link spam | Links made to manipulate ranking | Paid links without `sponsored` or `nofollow`, exchanges, automated links, optimised anchors in guest posts and press releases, site-wide footer and widget links |
| Machine-generated traffic | Automated queries to Google | Not visible from the site |
| Malicious practices | Malware, unwanted software, back-button hijacking | Browser warnings, the back button failing |
| Misleading functionality | Tools or services that do not deliver | Fake generators, tools that only show ads |
| Scaled content abuse | See above | See `signals.md` group A |
| Scraping | Republishing others' content without added value | Exact-sentence searches |
| Site reputation abuse | Third-party content hosted to use the host's ranking strength | Sections unrelated to the site, unauthored affiliate content from a partner |
| Sneaky redirects | Redirects to unexpected content | Different destination on mobile or from search |
| Thin affiliation | Affiliate pages copied from the merchant | No original testing, pricing or comparison |
| User-generated spam | Spam in comments, forums, profiles, uploads | Unmoderated sections |
| Policy circumvention | Moving content to new subdomains or sites to dodge an action | New properties that repeat removed content |
| Scam and fraud | Impersonation and false pretences | Fake support pages, copied brand identity |

The introduction to the policies now also names attempts to manipulate generative AI responses in Google Search. Site reputation abuse is handled differently in the European Economic Area since a change published in August 2026.

## 2026 update timeline

From the Search Status Dashboard, US Pacific time. The dashboard lists a start and a duration. End dates here are worked out from those.

| Update | Start | Duration | Ends about |
|---|---|---|---|
| December 2026 core update | announced 24 Nov | not started on 30 Nov. Check the dashboard for its dates | |
| November 2026 core update | 10 Nov | 13 days 20 hours | 24 Nov |
| September 2026 spam update | 24 Sep | 13 days 16 hours | 8 Oct |
| August 2026 spam update | 18 Aug | 2 days 16 hours | 21 Aug |
| June 2026 spam update | 24 Jun | 2 days 1 hour | 26 Jun |
| May 2026 core update | 21 May | 11 days 21 hours | 2 Jun |
| March 2026 core update | 27 Mar | 12 days 4 hours | 8 Apr |
| March 2026 spam update | 24 Mar | 19 hours 30 minutes | 25 Mar |
| February 2026 Discover update | 5 Feb | 21 days 17 hours | 27 Feb |

What is known and what is inferred:

- **Known:** the dates above, and that Google introduced no new spam policy in 2026. The year was enforcement of existing policy.
- **Reported by practitioners, not confirmed by Google:** the November 2026 core update hit large folders of look-alike, templated pages hardest, and some affected sections also lost citations in AI answers. The March spam update was described as aimed at link schemes and scaled content.
- **How to use this:** a traffic drop that lines up with one of these windows is a reason to audit. It does not prove the cause. Label the link as inferred.

## What Google says to do after a core update

1. Confirm the update has finished rolling out.
2. Wait at least a full week after it finishes, then compare with the week before it began.
3. Look at the pages and queries that moved most. A small position drop needs no drastic action. A large drop deserves a full review.
4. Check Web, Images, Video and News results separately.
5. Review the whole site against the self-assessment questions, with people who have no stake in it.
6. Improve content in substance. Avoid quick fixes.
7. Deleting content is a last resort. Removing whole sections that were made for search engines can help the rest of the site.
8. Some changes show within days. Site-wide recovery can take months and may wait for the next core update.
