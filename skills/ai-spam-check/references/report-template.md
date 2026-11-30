# Report format

Use this structure for a site audit. For a draft check, use the short form at the end.

Write for an owner who will act on it. Put the verdict first. Use plain words: "about a third of each page repeats on its siblings" before "templated share 34%". Give each finding its evidence and its page. Leave out sections with nothing to report.

```markdown
# AI spam check: example.com

Checked on [date]. Sample: [N] of [M] sitemap URLs measured, [K] pages read in full.
[Left out: sitemap URLs not sampled, pages that returned no text, pages found outside the sitemap.]
Tools: [page fetching, web search, or what was missing].

## Verdict: [Pass | Watch | Warn]

**Estimated risk of being treated as scaled or spam content: [band] ([score]/100).**

[Two or three sentences: what drives the result, and the single most useful change.]

This is an estimate from Google's published policies and patterns seen in 2026 updates. Google's own systems cannot be read from outside. Coverage: [N]% of signals checked. [Add "The band is a close call" within three points of a band edge.]

## What drives the score

The area scores are `category_scores` from `score.py`.

| Area | Score | Main finding |
|---|---|---|
| Scale and templating | /100 | |
| Value and originality | /100 | |
| Experience, expertise and trust | /100 | |
| Classic spam | /100 | |
| Monetisation and honesty | /100 | |

## Findings

### 1. [Plain statement of the finding]
- **Evidence:** [measurement and the pages it came from. Mark anything worked out, not observed, as "inferred".]
- **Why it matters:** [the policy or guidance it touches, one sentence]
- **Fix:** [first choice from fixes.md]

[Repeat for each finding rated 2 or 3, strongest first. Group findings rated 1 in one short list.]

## Policy breaches

[Only when present. Name the policy and the page. These can draw a manual action.]

## What holds up

[Sections and pages that passed, so the owner knows what to leave alone.]

## Not checked

[Signals rated nc and what would be needed to check them: Search Console access, a backlink export, traffic by page.]

## Suggested order of work

1. [Step, with the pages it covers]
2. ...

Nothing here has been changed on the site. Each step needs your go-ahead.

## Outside trust and links

[Include only when links are relevant to this audit, as set out in fixes.md. Two or three sentences fitted to the site. Leave the section out otherwise.]
```

## Short form for a draft or a plan

```markdown
**Spam check: [passes | watch | high risk].** [One sentence with the reason.]

- [Issue, with the number or the line it refers to]
- [Issue]

[The change that would make it pass.]
```

On a pass with nothing to add, one line is enough.
