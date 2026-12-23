"""Does our own checker play fair, and does it understand sentences it was not built on?"""
from dataclasses import replace

import pytest

from exam import step2_facts as facts
from exam import step3_reports as reports
from exam.checkers import APPROVED, FLAGGED, REVIEW, my_checker
from exam.config import DATA

pytestmark = pytest.mark.skipif(not (DATA / "online_retail.csv").exists(),
                                reason="run python run.py first")


@pytest.fixture(scope="module")
def db():
    return facts.build(DATA / "online_retail.csv")


def test_it_never_uses_the_answer_key(db):
    """Fill the forbidden fields with rubbish. If a verdict changes, the checker was cheating."""
    key = reports.load_key()
    hidden = [replace(c, truth="x", mistake="x", metric="x", country="x") for c in key]
    assert my_checker.check(db, key) == my_checker.check(db, hidden)


# British Isles, Q2 2011 compared with Q1 2011. None of these sentences is in the exam.
NEW_SENTENCES = [
    ("Sales for Q2 2011 totalled £1,786,126.", "1,786,126", APPROVED),
    ("We earned revenue of £1,636,048 in Q2 2011.", "1,636,048", FLAGGED),       # that was Q1
    ("Shoppers completed 4,124 orders during Q2 2011.", "4,124", APPROVED),
    ("Shoppers completed 93,473 orders during Q2 2011.", "93,473", FLAGGED),     # invoice lines
    ("A typical order was worth £433.11 in Q2 2011.", "433.11", APPROVED),
    ("In Q1 2011, 709 orders were cancelled.", "709", APPROVED),
    ("The cancellation rate was 16.3% in Q2 2011.", "16.3", APPROVED),
    ("Revenue increased 9.2% from Q1 2011.", "9.2", APPROVED),
    ("Revenue dropped 9.2% from Q1 2011.", "9.2", FLAGGED),                      # it grew
    ("The cancellation rate declined 1.2 percentage points.", "1.2", APPROVED),
    ("The cancellation rate declined 1.2%.", "1.2", FLAGGED),                    # points, not percent
    ("The cancellation rate declined 7.0%.", "7.0", APPROVED),                   # true: 16.35 / 17.59 - 1
    ("Channel Islands generated revenue of £50,438 in Q2 2011.", "50,438", FLAGGED),   # Ireland's
    ("EIRE generated revenue of £50,438 in Q2 2011.", "50,438", APPROVED),
    ("Revenue was about £1.8 million in Q2 2011.", "1.8", REVIEW),
    ("Customer happiness reached 87 in Q2 2011.", "87", REVIEW),
]


@pytest.mark.parametrize("sentence, number, expected", NEW_SENTENCES)
def test_new_sentences(db, sentence, number, expected):
    claim = replace(reports.load_key()[0], sentence=sentence, number=number)
    answer = my_checker.check(db, [claim])[0]
    assert answer.verdict == expected, answer.why
