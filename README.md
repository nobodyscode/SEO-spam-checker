# SEO Spam Checker

Protect your website and content from accidental AI spam triggers that can happen with LLM-assisted content development.

SEO Spam Checker is a free, open-source Claude skill (`ai-spam-check`) that estimates how likely a website or a draft is to be treated by Google as AI-scaled content or spam, shows the evidence, and warns before risky content is published.

## Who is this for

- **SEO experts** who want to protect themselves from Google spam and core updates.
- **Content teams and writers** who draft with AI and want each article checked before it goes live.
- **Founders and marketers with large websites** planning programmatic SEO, location pages, comparison pages or translations at scale.
- **Agencies and freelancers** who need an evidence-backed audit to hand to a client.
- **Site owners** who lost traffic after an update and want to know where the problem sits before changing anything.
- **Affiliate and niche site publishers** checking for thin affiliation, link problems and trust gaps.
- **Developers** building content pipelines who want a check inside the same session that writes the pages.

## What it does

- **Site audit.** Reads the sitemap, samples every page family and measures templated text, near-duplicate pages, publishing bursts, bulk translations, keyword and link density, authorship, affiliate links and hidden text. Then it reads the pages and rates 24 signals across scale, originality, E-E-A-T, classic spam and monetisation.
- **Risk band.** Low, Moderate, High or Very high, with a 0 to 100 score, the findings behind it and a fix for each. A breach of a named spam policy is flagged whatever the score.
- **Warning before publishing.** While Claude writes or plans content for a site, the skill checks it and speaks up when the plan looks like scaled content: one-term page sets, bulk AI articles, bulk translations, stuffed or link-heavy drafts.
- **Independent auditor.** As a plugin it adds a `spam-auditor` agent that audits the site in a fresh context, so the session that wrote the content is not the one judging it.

The score is an estimate built from Google's published spam policies, its helpful content guidance and patterns seen in the 2026 updates. Google's own classifiers cannot be read from outside, and the skill does not claim to detect AI authorship.

## Install

**Claude Code, as a plugin** (includes the auditor agent and gets updates):

```
/plugin marketplace add nobodyscode/SEO-spam-checker
/plugin install ai-spam-check@seo-spam-checker
```

**Claude Code, as a plain skill:**

```bash
git clone https://github.com/nobodyscode/SEO-spam-checker.git
cp -r SEO-spam-checker/skills/ai-spam-check ~/.claude/skills/
```

**Claude.ai and Claude Desktop:** download [`dist/ai-spam-check.skill`](dist/ai-spam-check.skill), then upload it under Settings, Capabilities, Skills, or attach it in a chat and choose Save skill.

**Other assistants:** the skill is plain markdown. Paste `SKILL.md` into the assistant's instructions, attach the `references/` files, and run the two scripts wherever Python is available.

## Use

- "Does example.com look like AI spam to Google?"
- "Our traffic fell after the November core update. Audit the site."
- "I'm about to publish 200 city pages. Check the plan first."
- "Check this draft before it goes live."

## Scripts

Both need Python 3.9 or later and nothing else.

```bash
python3 skills/ai-spam-check/scripts/scan.py https://example.com --out scan.json
python3 skills/ai-spam-check/scripts/scan.py --file draft.md --keyword "target phrase"
python3 skills/ai-spam-check/scripts/score.py "A1=3 A2=2 B1=2 C1=1 D1=0" --ymyl
```

`scan.py` sends plain GET requests to robots.txt, the sitemap and a sample of pages. It never logs in or submits anything.

## How the score works

The skill rates 24 signals from 0 to 3 in five areas, then turns the ratings into a 0 to 100 risk score.

| Area | Weight | What it covers |
|---|---|---|
| Scale and templating | 30 | Repeated text across sibling pages, programmatic page families, publishing bursts, near-duplicates, bulk translations |
| Value and originality | 20 | Original information, search-first signs, unedited model prose, accuracy and sourcing |
| Experience, expertise and trust | 20 | Authorship, first-hand claims, care on sensitive topics, site identity, topical focus |
| Classic spam | 20 | Keyword stuffing, link density and link spam, thin affiliation, doorways, hidden text and cloaking, scraping, site reputation and expired domain abuse |
| Monetisation and honesty | 10 | Ad and affiliate load, misleading titles and fake freshness, misleading tools and user spam |

| Score | Band | Verdict |
|---|---|---|
| 0 to 24 | Low | Pass |
| 25 to 49 | Moderate | Watch |
| 50 to 74 | High | Warn |
| 75 to 100 | Very high | Warn |

One weak area is enough to lose rankings, so the worst area pulls the score up. A breach of a named spam policy is a Warn whatever the score. Trust signals weigh more on health, money, safety and legal topics.

## What is inside

```
skills/ai-spam-check/
  SKILL.md                      the procedure: site audit, draft and plan check, independent auditor
  references/signals.md         all 24 signals, how to rate them, thresholds
  references/google-policies.md Google's spam policies, helpful content questions, AI guidance, 2026 update timeline
  references/fixes.md           what to change for each finding, and what to do after a traffic drop
  references/report-template.md the report format
  scripts/scan.py               measures a site or a draft
  scripts/score.py              turns ratings into a score and a band
agents/spam-auditor.md          the independent auditor (plugin install)
dist/ai-spam-check.skill        packaged skill for Claude.ai and Claude Desktop
```

## What it is based on

- Google's [spam policies](https://developers.google.com/search/docs/essentials/spam-policies), including scaled content abuse
- Google's guidance on [helpful, people-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content) and [generative AI content](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content)
- The [Search Status Dashboard](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history) record of the 2026 core and spam updates, up to the November 2026 core update
- Patterns seen on sites that lost traffic in those updates

## Limits

- The score is an estimate. Nobody outside Google can read its classifiers, and Google publishes no thresholds. The thresholds here are working rules of thumb.
- It does not detect AI authorship. Google acts on purpose and value however content was produced, so the skill measures those.
- A core update is not a penalty. Only a manual action is, and only the site owner can see one in Search Console.
- The skill changes nothing on a site. It returns a list, and every step is the owner's call.
- Policies and updates change. The skill tells Claude to check Google's pages for anything newer than the bundled reference.

## Contributing

Issues and pull requests are welcome, especially threshold corrections backed by examples and new signals tied to a published Google policy.

## License

MIT. See [LICENSE](LICENSE).

---

Open Source contribution. Made with love by [linkgecko.com](https://linkgecko.com)
