"""Adapter for numcheck: https://github.com/jaydonchua8/numcheck

numcheck compares a memo with a SOURCE DOCUMENT, so we give it the true numbers as
tables with one column per quarter, the layout its own sample file uses.

Lesson learned here: the first version printed money as plain numbers. numcheck only
reads a table as money when the header declares a scale such as "USD in 000s", so it
answered "the source states no revenue" 56 times. That was OUR mistake, not the tool's.
tests/test_adapters.py now makes sure every tool can really read what we give it.
"""
import sys

from exam import step2_facts as facts
from exam.checkers import APPROVED, EVERYTHING, FLAGGED, REVIEW, Answer, in_dollars, to_float
from exam.config import TOOLS

# It never skips a number: what it can't place goes to a human. The one exception is
# growth: its README promises year-over-year growth, and our reports compare quarters.
SCOPE = [m for m in EVERYTHING if m != "revenue_growth"]

COUNTS = [("Orders", "orders", "{:,.0f}"), ("Units sold", "units", "{:,.0f}"),
          ("Cancelled orders", "cancelled_orders", "{:,.0f}"),
          ("Cancellation rate", "cancel_rate_pct", "{:.1f}%")]


def table(title, quarters, rows):
    out = [f"{title:<34}{quarters[0]:>14}{quarters[1]:>14}"]
    return out + [f"{label:<34}{before:>14}{now:>14}" for label, before, now in rows]


def source_document(db, claim):
    quarters = [claim.previous, claim.quarter]
    before, now = (facts.territory_facts(db, claim.territory, q) for q in quarters)
    old, new = (facts.country_revenue(db, claim.territory, q) for q in quarters)

    def money(value):                       # £1,786,126 is written 1,786.126 in thousands
        return "n/a" if value is None else f"{value / 1000:,.5f}"

    counts = [(label, fmt.format(before[key]), fmt.format(now[key])) for label, key, fmt in COUNTS]
    amounts = [("Revenue", money(before["revenue"]), money(now["revenue"])),
               ("Average order value", money(before["avg_order_value"]), money(now["avg_order_value"]))]
    amounts += [(f"Revenue from {c}", money(old.get(c)), money(new[c])) for c in new]
    return "\n".join([f"{claim.territory} sales summary", "",
                      *table("Activity", quarters, counts), "",
                      *table("(USD in 000s)", quarters, amounts)]) + "\n"


def check(db, claims):
    folder = str(TOOLS / "numcheck")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    import memo

    # Rebuild the report line by line so its line numbers match ours.
    text = [""] * max(c.line for c in claims)
    for c in claims:
        text[c.line - 1] = in_dollars(c.sentence)
    found = memo.check_memo(source_document(db, claims[0]), "\n".join(text))

    answers = []
    for c in claims:
        match = [x for x in found if x.line == c.line and to_float(x.text) == to_float(c.number)]
        if not match:
            answers.append(Answer(REVIEW, "numcheck did not list this number"))
            continue
        status, note = match[0].status, match[0].note
        if status.startswith("supported"):
            verdict = APPROVED
        elif status.startswith(("unbound", "ambiguous")):
            verdict = REVIEW
        else:
            verdict = FLAGGED
        answers.append(Answer(verdict, f"{status}: {note}"))
    return answers
