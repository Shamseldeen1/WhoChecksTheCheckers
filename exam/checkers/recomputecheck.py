"""Adapter for RecomputeCheck: https://github.com/acsuopeople-del/RecomputeCheck-

RecomputeCheck reads a CSV TABLE and recalculates each number. We give it one row per
completed order of the quarter, so counting rows = counting orders.
"""
import csv
import io
import sys

from exam.checkers import APPROVED, FLAGGED, REVIEW, Answer, to_float
from exam.config import TOOLS

# Its README lists "sums, averages, counts, rates, min/max, subgroup filters" in scope.
# It has no notion of time, so comparisons with another quarter are left out, and so are
# cancelled orders, because the table holds completed orders only.
SCOPE = ["revenue", "orders", "units", "avg_order_value", "country_revenue"]

VERDICTS = {"VERIFIED": APPROVED, "CONTRADICTED": FLAGGED, "NOT_COMPUTABLE": REVIEW}


def orders_csv(db, claim):
    rows = db.execute("""SELECT invoice, country, units, round(value, 2) FROM orders
                         WHERE territory = ? AND quarter = ? AND NOT is_cancelled
                         ORDER BY invoice""", [claim.territory, claim.quarter]).fetchall()
    out = io.StringIO()
    csv.writer(out).writerows([("order_id", "country", "units", "revenue"), *rows])
    return out.getvalue()


def check(db, claims):
    folder = str(TOOLS / "recomputecheck")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    from ml.extractor import extract_claims_from_report
    from ml.verifier import TableContainer, verify_single_claim

    table = TableContainer.from_csv_string(orders_csv(db, claims[0]))
    answers = []
    for c in claims:
        # It also reads "3" and "2011" out of "Q3 2011". We only grade the claim's own number.
        mine = [x for x in extract_claims_from_report(c.sentence, table.columns)
                if x.claimed_value == to_float(c.number)]
        if not mine:
            answers.append(Answer(REVIEW, "RecomputeCheck did not read this number"))
            continue
        result = verify_single_claim(mine[0], table)
        answers.append(Answer(VERDICTS[result.verdict],
                              f"{result.generated_code or 'no calculation'}: {result.explanation}"))
    return answers
