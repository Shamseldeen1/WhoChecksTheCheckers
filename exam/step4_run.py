"""Step 4. Hand every report to every checker and write down what each one says."""
import csv
from itertools import groupby

from exam import step2_facts as facts
from exam import step3_reports as reports
from exam.checkers import my_checker, number_search, numcheck, recomputecheck, report_verifier
from exam.config import DATA, RESULTS

CHECKERS = {
    "number search (baseline)": number_search,
    "numcheck": numcheck,
    "RecomputeCheck": recomputecheck,
    "ai-report-verifier": report_verifier,
    "my_checker (this project)": my_checker,
}


def run(db, claims, checkers=CHECKERS):
    rows = []
    for name, checker in checkers.items():
        for _, group in groupby(claims, key=lambda c: c.report):
            in_scope = [c for c in group if c.metric in checker.SCOPE]
            for claim, answer in zip(in_scope, checker.check(db, in_scope), strict=True):
                rows.append({"checker": name, "report": claim.report, "line": claim.line,
                             "style": claim.style, "metric": claim.metric,
                             "mistake": claim.mistake, "verdict": answer.verdict,
                             "sentence": claim.sentence, "truth": claim.truth, "why": answer.why})
    return rows


def main():
    db = facts.build(DATA / "online_retail.csv")
    rows = run(db, reports.load_key())
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / "verdicts.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} verdicts written to results/verdicts.csv")


if __name__ == "__main__":
    main()
