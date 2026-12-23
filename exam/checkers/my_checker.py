"""This project's own checker.

The other tools ask "does this number exist?". This one asks "is this the right number for
exactly what the sentence says?" It works in four steps:

  1. Read the sentence: which metric, which quarter, which country?
  2. Look up the true number for exactly that.
  3. Compare, allowing only for normal rounding.
  4. For a change, also check the direction (grew or fell) and the unit (percent or points).

When it does not understand a sentence it says REVIEW. Guessing would be worse than asking.

It reads only claim.sentence, number, territory, quarter and previous. Reading truth, mistake,
metric or country would be cheating, and tests/test_my_checker.py makes sure it can't.
"""
import re

from exam import step2_facts as facts
from exam.checkers import APPROVED, EVERYTHING, FLAGGED, REVIEW, Answer, to_float

SCOPE = EVERYTHING

UP = r"\b(grew|rose|up|increased|climbed|higher)\b"
DOWN = r"\b(fell|down|decreased|dropped|declined|lower)\b"
POINTS = r"\b(percentage points?|pp)\b"


def find_metric(text):
    """The order matters: "average order value" also contains the word "order"."""
    if re.search(r"\bcancel", text):
        return "cancel_rate_pct" if re.search(r"\b(rate|share)\b", text) else "cancelled_orders"
    if re.search(r"\b(average|typical)\b", text) and "order" in text:
        return "avg_order_value"
    if re.search(r"\bunits?\b", text):
        return "units"
    if re.search(r"\b(revenue|sales)\b", text):
        return "revenue"
    if re.search(r"\borders?\b", text):
        return "orders"
    return None


def same_number(written, true):
    """'39,484' has no decimals, so it may be up to 0.5 away. '1.2' may be up to 0.05 away."""
    decimals = len(written.partition(".")[2])
    return abs(to_float(written) - true) <= 0.5 * 10 ** -decimals + 1e-9


def verdict(written, true, what):
    if same_number(written, true):
        return Answer(APPROVED, f"{what} is {true:,.2f}")
    return Answer(FLAGGED, f"{what} is {true:,.2f}, not {written}")


def check_change(claim, text, metric, now, before):
    """'Revenue grew by 9.2%' or 'the cancellation rate fell by 1.2 percentage points'."""
    relative = 100 * (now[metric] / before[metric] - 1)
    if metric == "cancel_rate_pct" and re.search(POINTS, text):
        change = now[metric] - before[metric]
        what = "the change in percentage points"
    elif re.search(r"%|\bpercent\b", text) and not re.search(POINTS, text):
        change = relative
        what = "the change in percent"
    else:
        return Answer(REVIEW, "I can't tell the unit of this change")
    if bool(re.search(UP, text)) != (change > 0):
        return Answer(FLAGGED, f"wrong direction: {what} is {change:+.2f}")
    return verdict(claim.number, abs(change), what)


def check_one(db, claim):
    text = claim.sentence.lower()
    metric = find_metric(text)
    quarters = set(re.findall(r"q[1-4] \d{4}", text))
    known = [r[0] for r in db.execute("SELECT DISTINCT country FROM country_facts").fetchall()]
    countries = [c for c in known if re.search(rf"\b{re.escape(c.lower())}\b", text)]

    if metric is None:
        return Answer(REVIEW, "I don't know which metric this is")
    if re.search(re.escape(claim.number) + r"\s?(k|m|thousand|million)\b", text):
        return Answer(REVIEW, "I can't read short forms such as 1.8 million")
    if len(countries) > 1:
        return Answer(REVIEW, "more than one country in the sentence")

    going_up, going_down = re.search(UP, text), re.search(DOWN, text)
    if going_up and going_down:
        return Answer(REVIEW, "it says both up and down")
    if going_up or going_down:
        # We only know how to compare this report's quarter with the one before it.
        if countries or not quarters <= {claim.quarter.lower(), claim.previous.lower()}:
            return Answer(REVIEW, "I can't check this comparison")
        return check_change(claim, text, metric,
                            facts.territory_facts(db, claim.territory, claim.quarter),
                            facts.territory_facts(db, claim.territory, claim.previous))

    if len(quarters) > 1:
        return Answer(REVIEW, "more than one quarter in the sentence")
    quarter = quarters.pop().upper() if quarters else claim.quarter
    if countries:
        if metric != "revenue":
            return Answer(REVIEW, "I only know revenue per country")
        row = db.execute("SELECT revenue FROM country_facts WHERE country = ? AND quarter = ?",
                         [countries[0], quarter]).fetchone()
        if row is None or row[0] is None:
            return Answer(REVIEW, f"no data for {countries[0]} in {quarter}")
        return verdict(claim.number, row[0], f"revenue of {countries[0]} in {quarter}")
    if quarter not in (claim.quarter, claim.previous):
        return Answer(REVIEW, f"{quarter} is outside this report")
    true = facts.territory_facts(db, claim.territory, quarter)[metric]
    return verdict(claim.number, true, f"{metric} in {quarter}")


def check(db, claims):
    return [check_one(db, claim) for claim in claims]
