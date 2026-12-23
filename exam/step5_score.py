"""Step 5. Compare the verdicts with the answer key and write RESULTS.md.

A wrong sentence can end three ways:   caught / sent to a human / missed
A correct sentence can end three ways: approved / sent to a human / false alarm
Sending something to a human is not a failure, but it is not free either.
"""
import csv
from collections import Counter

from exam.checkers import APPROVED, FLAGGED, REVIEW
from exam.config import MISTAKES, RESULTS

PLAIN_NAMES = {
    "wrong_period": "Wrong quarter", "wrong_group": "Wrong country",
    "double_counting": "Double counting", "percent_vs_points": "% instead of points",
    "made_up": "Made-up number",
}


def score(rows):
    """{checker: {...counts...}}"""
    out = {}
    for name in dict.fromkeys(r["checker"] for r in rows):
        mine = [r for r in rows if r["checker"] == name]
        wrong = Counter(r["verdict"] for r in mine if r["mistake"])
        right = Counter(r["verdict"] for r in mine if not r["mistake"])
        out[name] = {
            "wrong": sum(wrong.values()), "caught": wrong[FLAGGED],
            "wrong_review": wrong[REVIEW], "missed": wrong[APPROVED],
            "right": sum(right.values()), "approved": right[APPROVED],
            "right_review": right[REVIEW], "false_alarm": right[FLAGGED],
            "by_mistake": {m: Counter(r["verdict"] for r in mine if r["mistake"] == m)
                           for m in MISTAKES},
        }
    return out


def to_markdown(scores):
    md = ["# Results", "",
          "Made by `python run.py`. Do not edit by hand.", "",
          "Each checker is graded only on the kinds of claim its own documentation says it handles.",
          "", "## The wrong sentences", "",
          "| Checker | Wrong sentences | Caught | Sent to a human | **Missed** |",
          "|---|---:|---:|---:|---:|"]
    md += [f"| {n} | {s['wrong']} | {s['caught']} | {s['wrong_review']} | **{s['missed']}** |"
           for n, s in scores.items()]
    md += ["", "## The correct sentences", "",
           "| Checker | Correct sentences | Approved | Sent to a human | **False alarms** |",
           "|---|---:|---:|---:|---:|"]
    md += [f"| {n} | {s['right']} | {s['approved']} | {s['right_review']} | **{s['false_alarm']}** |"
           for n, s in scores.items()]
    md += ["", "## Caught, by kind of mistake", "",
           "`5/12` = caught 5 of 12. `-` = outside what the tool says it does.", "",
           "| Checker | " + " | ".join(PLAIN_NAMES[m] for m in MISTAKES) + " |",
           "|---|" + "---:|" * len(MISTAKES)]
    for n, s in scores.items():
        cells = [f"{c[FLAGGED]}/{sum(c.values())}" if c else "-" for c in s["by_mistake"].values()]
        md.append(f"| {n} | " + " | ".join(cells) + " |")
    return "\n".join(md) + "\n"


def main():
    with open(RESULTS / "verdicts.csv", newline="", encoding="utf-8") as f:
        scores = score(list(csv.DictReader(f)))
    text = to_markdown(scores)
    (RESULTS / "RESULTS.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
