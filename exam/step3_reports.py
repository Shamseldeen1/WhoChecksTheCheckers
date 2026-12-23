"""Step 3. Write the reports, hide the mistakes, and keep the answer key.

One report = nine sentences. One sentence = one claim = one number to check.
Three of the nine sentences are wrong, and only the answer key knows which.
"""
import csv
import random
from dataclasses import asdict, dataclass, fields
from itertools import combinations

from exam import step2_facts as facts
from exam.config import (DATA, MIN_GAP, MISTAKES, MISTAKES_PER_REPORT, QUARTERS, REPORTS,
                         SEED, STYLES, TERRITORIES)


@dataclass
class Claim:
    report: str
    line: int            # line number inside the report file
    territory: str
    quarter: str
    previous: str
    style: str
    metric: str
    country: str         # only for country_revenue
    number: str          # exactly as written in the sentence, e.g. "51,234"
    truth: str           # what the sentence should have said
    mistake: str         # "" when the sentence is correct
    sentence: str

    @property
    def is_wrong(self):
        return self.mistake != ""


SENTENCES = {
    "plain": {
        "revenue": "Total revenue in {q} was £{n}.",
        "previous_revenue": "Revenue in {p} was £{n}.",
        "orders": "Customers placed {n} orders in {q}.",
        "units": "A total of {n} units were sold in {q}.",
        "avg_order_value": "The average order value in {q} was £{n}.",
        "cancelled_orders": "{n} orders were cancelled in {q}.",
        "revenue_growth": "Revenue {grew} by {n}% compared with {p}.",
        "cancel_rate_change": "The cancellation rate {rose} by {n} {unit} compared with {p}.",
        "country_revenue": "{country} brought in £{n} of revenue in {q}.",
    },
    "varied": {
        "revenue": "The territory closed {q} with revenue of £{n}.",
        "previous_revenue": "For comparison, {p} revenue came to £{n}.",
        "orders": "The number of completed orders in {q} came to {n}.",
        "units": "Units sold reached {n} in {q}.",
        "avg_order_value": "On average, an order was worth £{n} in {q}.",
        "cancelled_orders": "In {q}, the team also handled {n} cancelled orders.",
        "revenue_growth": "Against {p}, revenue was {up} {n}%.",
        "cancel_rate_change": "Compared with {p}, the share of orders cancelled went {up} by {n} {unit}.",
        "country_revenue": "In {q}, revenue from {country} amounted to £{n}.",
    },
}

# Which sentences each kind of mistake can hide in.
CAN_HIDE_IN = {
    "wrong_period": ["revenue", "units", "avg_order_value", "cancelled_orders"],
    "wrong_group": ["country_revenue"],
    "double_counting": ["orders"],
    "percent_vs_points": ["cancel_rate_change"],
    "made_up": ["revenue", "previous_revenue", "units", "avg_order_value",
                "cancelled_orders", "revenue_growth", "country_revenue"],
}


def write_number(metric, value):
    """51234.2 -> '51,234'. Percentages keep one decimal, order value keeps two."""
    if metric in ("revenue_growth", "cancel_rate_change"):
        return f"{abs(value):.1f}"
    if metric == "avg_order_value":
        return f"{value:,.2f}"
    return f"{value:,.0f}"


def true_values(db, territory, quarter, previous):
    now = facts.territory_facts(db, territory, quarter)
    before = facts.territory_facts(db, territory, previous)
    values = {
        "revenue": now["revenue"],
        "previous_revenue": before["revenue"],
        "orders": now["orders"],
        "units": now["units"],
        "avg_order_value": now["avg_order_value"],
        "cancelled_orders": now["cancelled_orders"],
        "revenue_growth": 100 * (now["revenue"] / before["revenue"] - 1),
        "cancel_rate_change": now["cancel_rate_pct"] - before["cancel_rate_pct"],
    }
    return values, now, before


def far_enough(wrong, right):
    return abs(wrong - right) >= MIN_GAP * abs(right)


def wrong_value(kind, metric, values, now, before, countries, country, rng):
    """The number a careless writer would have used. None = this mistake would not be visible."""
    right = countries[country] if metric == "country_revenue" else values[metric]
    if kind == "wrong_period":
        wrong = before[metric]
    elif kind == "wrong_group":
        others = [v for c, v in countries.items() if c != country and far_enough(v, right)]
        wrong = rng.choice(others) if others else right
    elif kind == "double_counting":
        wrong = now["invoice_lines"]          # counted every invoice line as an order
    elif kind == "percent_vs_points":
        return right                          # the number stays, the unit word becomes wrong
    else:                                     # made_up
        wrong = right * (1 + rng.choice([-1, 1]) * rng.uniform(0.08, 0.30))
    written_wrong, written_right = write_number(metric, wrong), write_number(metric, right)
    if written_wrong == written_right or not far_enough(wrong, right):
        return None
    return wrong


def make_report(db, report_id, territory, quarter, previous, style, kinds, rng):
    values, now, before = true_values(db, territory, quarter, previous)
    countries = facts.country_revenue(db, territory, quarter)
    country = rng.choice(list(countries))
    metrics = list(SENTENCES[style])

    # Decide which sentence carries which mistake. Kinds with one possible home go first.
    planted = {}
    for kind in sorted(kinds, key=lambda k: len(CAN_HIDE_IN[k])):
        homes = [m for m in CAN_HIDE_IN[kind] if m not in planted]
        rng.shuffle(homes)
        for metric in homes:
            wrong = wrong_value(kind, metric, values, now, before, countries, country, rng)
            if wrong is not None:
                planted[metric] = (kind, wrong)
                break
        else:
            raise RuntimeError(f"{report_id}: no place to hide {kind}")

    lines = [f"# {territory}: sales report for {quarter}", ""]
    claims = []
    for metric in metrics:
        right = countries[country] if metric == "country_revenue" else values[metric]
        kind, used = planted.get(metric, ("", right))
        n = write_number(metric, used)
        direction = right >= 0
        sentence = SENTENCES[style][metric].format(
            q=quarter, p=previous, n=n, country=country,
            grew="grew" if direction else "fell", rose="rose" if direction else "fell",
            up="up" if direction else "down",
            unit="percent" if kind == "percent_vs_points" else "percentage points")
        lines.append(sentence)
        truth = write_number(metric, right)
        if metric == "cancel_rate_change":
            truth += " percentage points"
        claims.append(Claim(report_id, len(lines), territory, quarter, previous, style, metric,
                            country if metric == "country_revenue" else "", n, truth, kind, sentence))
    return "\n".join(lines) + "\n", claims


def make_exam(db, territories=TERRITORIES):
    rng = random.Random(SEED)
    # 5 kinds, 3 per report: 10 possible trios. Using each trio equally often
    # gives every kind of mistake the same number of appearances.
    trios = list(combinations(MISTAKES, MISTAKES_PER_REPORT))
    rng.shuffle(trios)
    exam, i = [], 0
    for territory in territories:
        for quarter, previous in QUARTERS:
            for style in STYLES:
                report_id = f"R{i + 1:02d}"
                exam.append((report_id, *make_report(db, report_id, territory, quarter, previous,
                                                     style, trios[i % len(trios)], rng)))
                i += 1
    return exam


def save(exam):
    REPORTS.mkdir(exist_ok=True)
    with open(DATA / "answer_key.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, [x.name for x in fields(Claim)])
        writer.writeheader()
        for report_id, text, claims in exam:
            (REPORTS / f"{report_id}.md").write_text(text, encoding="utf-8", newline="\n")
            writer.writerows(asdict(c) for c in claims)


def load_key():
    with open(DATA / "answer_key.csv", newline="", encoding="utf-8") as f:
        return [Claim(**{**row, "line": int(row["line"])}) for row in csv.DictReader(f)]


def main():
    db = facts.build(DATA / "online_retail.csv")
    exam = make_exam(db)
    save(exam)
    print(f"{len(exam)} reports, {sum(len(c) for _, _, c in exam)} claims")


if __name__ == "__main__":
    main()
