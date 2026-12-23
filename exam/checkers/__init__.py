"""One file per checker. Every checker offers the same two things:

    SCOPE                      the kinds of claim the tool says it can handle
    check(db, claims) -> list  one Answer per claim, for the claims of ONE report

A checker never sees `truth` or `mistake`. Those belong to the answer key.
"""
import re
from dataclasses import dataclass

APPROVED = "approved"    # the tool says the number is fine
FLAGGED = "flagged"      # the tool says the number is wrong
REVIEW = "review"        # the tool says "I can't decide, ask a human"

EVERYTHING = ["revenue", "previous_revenue", "orders", "units", "avg_order_value",
              "cancelled_orders", "revenue_growth", "cancel_rate_change", "country_revenue"]


@dataclass
class Answer:
    verdict: str
    why: str


def to_float(text):
    """'$1,234.50' -> 1234.5 and '1.2 percent' -> 1.2"""
    return float(re.search(r"\d[\d,]*\.?\d*", text).group().replace(",", ""))


def in_dollars(text):
    """numcheck and the others were written for $ amounts. Swapping the sign keeps the
    exam about wrong numbers, not about which currency a tool happens to know."""
    return text.replace("£", "$")
