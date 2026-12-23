# Requirements

## The problem

People trust tools that check AI-written reports. The authors of these tools mostly test them on
examples they made themselves, so a buyer or a user cannot compare them.

## Who needs this

| Who | What they want to know |
|---|---|
| A data analyst choosing a checker | Which mistakes will still get through? |
| A manager who reads AI-written reports | Can I trust a report that "passed"? |
| The author of a checker | Where does my tool fail, with examples? |

## User stories

**US1.** As an analyst, I want to see what each tool misses, so that I know what I must still check myself.
- Given a finished exam, when I open RESULTS.md, then I see caught, sent to a human and missed for every tool.
- Given a kind of mistake, when I read the last table, then I see how many of the 12 each tool caught.

**US2.** As a tool author, I want proof for every verdict, so that I can reproduce the problem.
- Given a verdict, when I open verdicts.csv, then I see the sentence, the truth and the tool's own explanation.

**US3.** As a sceptical reader, I want to repeat the exam, so that I don't have to believe the author.
- Given a clean computer, when I run `python run.py`, then I get exactly the same results.

## Requirements and where they are proven

| ID | The system must... | Built in | Proven by |
|---|---|---|---|
| R1 | calculate every true number from the raw data | `facts.sql` | `test_facts.py`, `test_exam.py` |
| R2 | count an order once, however many lines it has | `facts.sql`, table `orders` | `test_an_order_with_two_lines_is_still_one_order` |
| R3 | plant each kind of mistake equally often | `make_exam` | `test_every_mistake_appears_equally_often` |
| R4 | never plant a mistake that is too small to see | `MIN_GAP` | `test_correct_sentences_are_correct_and_wrong_ones_are_clearly_wrong` |
| R5 | give every tool input it can read | `exam/checkers/` | `test_adapters.py` |
| R6 | never show a tool the answer key | only sentences are passed | code review |
| R7 | grade a tool only on what it says it handles | `SCOPE` in each adapter | code review |
| R8 | give the same result on every run | `SEED`, pinned versions, rounding in `facts.sql` | `test_revenue_is_rounded_to_pennies`, GitHub Actions |

## Out of scope for version 1

Charts inside reports, text claims without a number, languages other than English.
