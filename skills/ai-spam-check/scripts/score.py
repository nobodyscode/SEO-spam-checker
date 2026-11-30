#!/usr/bin/env python3
"""Turn signal ratings into a risk score and a band.

python3 score.py "A1=2 A2=3 A3=1 B1=2 C1=nc ..." [--ymyl]

Each signal is rated 0 to 3 as described in references/signals.md, or "nc" when it applies but
could not be checked. A signal that does not apply to the site is a 0. Signals left out count as
not checked. Ratings count as 0, 15, 55 and 100 risk points, so a few minor issues do not add up
to a warning.

score = max(average, 0.55 x average + 0.45 x worst area), where an area counts once half its
weight has been rated and the monetisation area is left out. The score is the weighted share of risk points across the
signals that were checked, so an audit with gaps still gives a number, and "coverage" shows how
much of the model the number rests on. The worst area (scale, value, trust or classic spam) then
pulls the score up, because a site that is clean on links and keywords can still be made of
templated pages, and one weak area is enough to lose rankings.

The score is an estimate built from published policy and observed patterns. It is not a number
Google produces, and no outside tool can read Google's classifiers.
"""
import json
import sys

# signal: (weight, label). Weights add up to 100.
SIGNALS = {
    "A1": (9, "Templated text across sibling pages"),
    "A2": (8, "Programmatic page families"),
    "A3": (5, "Publishing bursts"),
    "A4": (4, "Near-duplicate and overlapping pages"),
    "A5": (4, "Bulk translation or spun variants"),
    "B1": (8, "Original information and effort"),
    "B2": (5, "Search-first signs"),
    "B3": (3, "Unedited model prose"),
    "B4": (4, "Accuracy and sourcing"),
    "C1": (6, "Authorship"),
    "C2": (5, "First-hand experience claims"),
    "C3": (4, "Care on sensitive topics"),
    "C4": (3, "Site identity"),
    "C5": (2, "Topical focus"),
    "D1": (4, "Keyword stuffing"),
    "D2": (4, "Link density and outbound link spam"),
    "D3": (3, "Thin affiliation"),
    "D4": (3, "Doorway pages"),
    "D5": (3, "Hidden text, cloaking and sneaky redirects"),
    "D6": (2, "Scraped or stitched content"),
    "D7": (1, "Site reputation and expired domain abuse"),
    "E1": (4, "Ad and affiliate load"),
    "E2": (3, "Misleading titles and fake freshness"),
    "E3": (3, "Misleading functionality and user spam"),
}
CATEGORIES = {"A": "Scale and templating", "B": "Value and originality", "C": "Experience, expertise and trust",
              "D": "Classic spam", "E": "Monetisation and honesty"}
# A rating of 3 on any of these is a direct breach of a named spam policy and can draw a manual
# action on its own, whatever the total says.
HARD = {"D1", "D2", "D4", "D5", "D6", "D7", "E3"}
BANDS = [(25, "Low", "Pass"), (50, "Moderate", "Watch"), (75, "High", "Warn"), (101, "Very high", "Warn")]
# Risk points for a rating. A 1 is "minor, on a few pages", so it counts for little.
POINTS = {0: 0.0, 1: 0.15, 2: 0.55, 3: 1.0}


def pts(r: float) -> float:
    lo = int(r)
    return POINTS[lo] if r == lo else POINTS[lo] + (r - lo) * (POINTS[lo + 1] - POINTS[lo])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ymyl = "--ymyl" in sys.argv
    if not args:
        print(__doc__)
        return 2
    ratings = {}
    for item in " ".join(args).replace(",", " ").split():
        if "=" not in item:
            continue
        k, v = item.split("=", 1)
        k = k.strip().upper()
        if k not in SIGNALS:
            print(f"unknown signal {k}", file=sys.stderr)
            return 2
        if v.strip().lower() in ("nc", "na", ""):
            continue
        try:
            r = float(v)
        except ValueError:
            print(f"{k} must be 0 to 3 or nc", file=sys.stderr)
            return 2
        if not 0 <= r <= 3:
            print(f"{k} must be 0 to 3 or nc", file=sys.stderr)
            return 2
        ratings[k] = r
    weights = {k: w * (1.5 if ymyl and k[0] == "C" else 1.0) for k, (w, _) in SIGNALS.items()}
    total_w = sum(weights.values())
    checked_w = sum(weights[k] for k in ratings)
    if not checked_w:
        print("no signals rated", file=sys.stderr)
        return 2
    average = 100 * sum(weights[k] * pts(r) for k, r in ratings.items()) / checked_w
    coverage = round(100 * checked_w / total_w)
    cats, worst, worst_name = {}, 0.0, ""
    for c, name in CATEGORIES.items():
        ks = [k for k in ratings if k[0] == c]
        w = sum(weights[k] for k in ks)
        full = sum(v for k, v in weights.items() if k[0] == c)
        cats[name] = round(100 * sum(weights[k] * pts(ratings[k]) for k in ks) / w) if w else None
        # One weak area is enough to sink a site, so the worst well-covered area pulls the score up.
        if w and w >= 0.5 * full and c != "E" and cats[name] > worst:
            worst, worst_name = cats[name], name
    score = round(max(average, 0.55 * average + 0.45 * worst))
    band, action = next((b, a) for limit, b, a in BANDS if score < limit)
    hard = [f"{k} {SIGNALS[k][1]}" for k in sorted(ratings) if k in HARD and ratings[k] >= 3]
    drivers = sorted(ratings, key=lambda k: -weights[k] * ratings[k])[:5]
    out = {
        "risk_score": score,
        "band": band,
        "verdict": "Warn" if hard else action,
        "coverage_pct": coverage,
        "sensitive_topic_weighting": ymyl,
        "average_of_all_signals": round(average),
        "worst_area": worst_name,
        "category_scores": cats,
        "top_drivers": [f"{k} {SIGNALS[k][1]} (rated {ratings[k]:g})" for k in drivers if ratings[k] > 0],
        "policy_breaches": hard,
        "not_checked": [f"{k} {SIGNALS[k][1]}" for k in SIGNALS if k not in ratings],
    }
    if coverage < 60:
        out["caution"] = "Under 60% of the model was checked. Report the band as provisional."
    if hard:
        out["caution_policy"] = "At least one named spam policy looks breached. Flag it whatever the score says."
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
