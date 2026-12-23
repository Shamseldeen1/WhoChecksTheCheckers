"""Can each tool really read what we give it?

Before we say "this tool failed", we must be sure we did not hand it something it cannot
read. We made that mistake once, see exam/checkers/numcheck.py.
"""
import pytest

from exam import step2_facts as facts
from exam import step3_reports as reports
from exam.checkers import APPROVED, numcheck, recomputecheck, report_verifier
from exam.config import DATA, TOOLS

pytestmark = pytest.mark.skipif(not (DATA / "online_retail.csv").exists() or not TOOLS.exists(),
                                reason="run python run.py first")


@pytest.fixture(scope="module")
def db():
    return facts.build(DATA / "online_retail.csv")


@pytest.mark.parametrize("tool", [numcheck, recomputecheck, report_verifier])
def test_the_tool_approves_a_plain_correct_revenue(db, tool):
    correct = [c for c in reports.load_key()
               if c.metric == "revenue" and c.style == "plain" and not c.is_wrong]
    assert correct
    for claim in correct:
        answer = tool.check(db, [claim])[0]
        assert answer.verdict == APPROVED, answer.why


def test_numcheck_reads_every_row_of_our_tables(db):
    claim = reports.load_key()[0]
    numcheck.check(db, [claim])                    # puts the tool on the import path
    import numcheck as tool
    read = {f.metric for f in tool.read_source(numcheck.source_document(db, claim))}
    assert {"revenue", "orders", "units_sold", "average_order_value", "cancelled_orders",
            "cancellation_rate"} <= read
