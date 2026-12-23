# Learn this project

Read this with the code open next to it. Each part has a **Try it** and a **Can you answer?**
Don't move on until you can answer without looking.

Time needed: about 6 to 8 hours, split over two days.

---

## 0. The idea in one minute

A teacher wants to know if three students are good at finding mistakes.
So the teacher writes texts, hides mistakes in them, and keeps a list of where they are.
The students read the texts. The teacher compares their answers with the list.

- The students are the three **checkers**.
- The texts are our **reports**.
- The list is the **answer key**.

Everything in the code is one of these things.

## 1. The words you need

| Word | Meaning |
|---|---|
| Claim | One sentence with one number that can be right or wrong |
| Ground truth | The correct number, calculated from the raw data |
| Answer key | The list that says which claims are wrong |
| Adapter | A small file that translates between our project and somebody else's tool |
| Scope | What a tool says it can do. We only grade that |
| Baseline | A very simple method. If a tool can't beat it, the tool adds nothing |
| Missed | A wrong sentence that the tool approved. The dangerous one |
| False alarm | A correct sentence that the tool called wrong. The annoying one |

In machine learning, "caught / all wrong sentences" is called **recall**, and
"really wrong / everything flagged" is called **precision**. Say these words in interviews.

## 2. The map

Read the files in this order. It is also the order in which they run.

| # | File | Its one job |
|---|---|---|
| 1 | `exam/config.py` | Every choice we made |
| 2 | `exam/step1_data.py` | Download the data and the tools |
| 3 | `exam/facts.sql` | Raw rows to true numbers |
| 4 | `exam/step2_facts.py` | Run the SQL from Python |
| 5 | `exam/step3_reports.py` | Write reports, hide mistakes, save the key |
| 6 | `exam/checkers/*.py` | One adapter per tool |
| 7 | `exam/step4_run.py` | Give every report to every checker |
| 8 | `exam/step5_score.py` | Compare with the key |

---

## 3. The data and the SQL (`facts.sql`)

One raw row is **one product on one invoice**, not one order. An invoice with 20 products has 20 rows.
This is the most important sentence in the project.

The SQL builds four tables, each one smaller than the one before:

1. `lines`: clean rows. We remove exact copies, free items, and 3 strange invoices.
2. `orders`: one row per order (`GROUP BY` invoice).
3. `territory_facts`: one row per territory and quarter.
4. `country_facts`: one row per country and quarter.

Two things that may be new:

- `COUNT(*) FILTER (WHERE ...)` counts only the rows that match. We write it as `FILTER (NOT is_cancelled)`.
- `JOIN territories USING (country)` is short for `ON lines.country = territories.country`.

**Try it.** Open a Python prompt in the project folder:

```python
from exam import step2_facts
db = step2_facts.main()
db.sql("SELECT * FROM orders WHERE territory = 'DACH' LIMIT 5")
db.sql("SELECT COUNT(*) FROM lines")
```

Now write your own query: which country has the most cancelled orders in Q3 2011?

**Can you answer?**
- Why is 93,473 the wrong number of orders for the British Isles in Q2 2011? What does it really count?
- What would happen to revenue if we forgot `DISTINCT`?

## 4. Writing the reports (`step3_reports.py`)

Every report has nine sentences. Follow **one** report through the code:

1. `true_values()` gets the correct numbers.
2. `make_report()` receives three kinds of mistake for this report.
3. `wrong_value()` finds the number a careless writer would use.
4. `write_number()` turns 51234.2 into "51,234".
5. The sentence goes into the report, and a `Claim` goes into the answer key.

The five mistakes, with real numbers from the exam:

| Kind | What happened |
|---|---|
| `wrong_period` | Report R01 says 709 cancelled orders. That was Q1. Q2 had 806 |
| `wrong_group` | "Channel Islands brought in £50,438". That is Ireland's number |
| `double_counting` | 93,473 orders instead of 4,124: lines were counted, not orders |
| `percent_vs_points` | "fell by 1.2 percent" instead of "1.2 percentage points" |
| `made_up` | The true number, moved by 8% to 30% |

**Percent and percentage points.** The cancellation rate fell from 17.6% to 16.3%.
That is about 1.2 percentage points (simple subtraction, before rounding).
But compared with where it started, it fell by about 7 percent (1.24 divided by 17.59).
A sentence that says "fell by 1.2 percent" is wrong, and it sounds perfectly fine.

**Why `SEED = 2026`?** The computer picks mistakes at random. A seed makes it pick the same ones
every time, so anyone can repeat the exam.

**Try it.** Open `reports/R01.md`. Find the three wrong sentences yourself, using only SQL.
Then check `data/answer_key.csv`.

**Can you answer?**
- Why must a planted mistake be at least 5% away from the truth?
- Why does each kind of mistake appear exactly 12 times?

## 5. The adapters (`exam/checkers/`)

Each tool wants its food in a different shape:

| Tool | What it eats | How it thinks |
|---|---|---|
| number_search | our facts | Is this number anywhere in the data? |
| numcheck | a document with tables | Which metric and quarter is this number about, and does the table agree? |
| RecomputeCheck | a CSV table | Which column and which formula? Calculate it again |
| ai-report-verifier | one fixed kind of orders CSV | Is this number on my list of calculated numbers? |
| my_checker | our facts | Is this the right number for this metric, quarter and country? |

Every adapter does three steps: prepare the input, call the tool, translate its answer into
`approved`, `flagged` or `review`.

Start with `number_search.py`. We wrote it, and it has no outside code.

**The story to tell in interviews.** The first version of the numcheck adapter gave it a table it read
as plain counts instead of money. The tool answered "the source states no revenue", and we saw 56 false alarms.
It looked like a terrible tool. But its own tests passed, so we checked our side first and found our mistake.
After the fix: 7 false alarms. Now `tests/test_adapters.py` protects us from doing it again.

**Can you answer?**
- Why does ai-report-verifier approve a wrong-country sentence?
- Why do we replace "£" with "$" before asking a tool?
- What would be unfair about grading RecomputeCheck on "compared with Q1 2011"?

## 6. The score (`step5_score.py`)

|  | Tool says fine | Tool says wrong | Tool says "ask a human" |
|---|---|---|---|
| **Sentence is wrong** | Missed | Caught | Sent to a human |
| **Sentence is correct** | Approved | False alarm | Sent to a human |

Never look at only one box. A tool that flags *everything* catches 100% of the mistakes and is useless.
Look at numcheck and countries: it flagged 12 of 12 wrong sentences, and also 7 of 7 correct ones.

**Can you answer?**
- numcheck missed 0 mistakes. Why is it still not enough on its own?
- What are the precision and the recall of ai-report-verifier? (Caught 32 of 44, 0 false alarms.)

## 7. The tests (`tests/`)

| File | The question it asks |
|---|---|
| `test_facts.py` | Is the SQL right on a tiny shop with 9 rows? |
| `test_exam.py` | Are all 180 true numbers confirmed by a second calculation without SQL? |
| `test_adapters.py` | Can each tool read what we give it? |
| `test_scoring.py` | Does every verdict land in the right box? |
| `test_my_checker.py` | Does our checker play fair, and does it understand new sentences? |

**A second story to tell in interviews.** All 13 tests passed, but the baseline caught 24 mistakes in most runs
and 25 in a few. We compared the two verdict files and found one changed sentence. It used France's revenue,
which is exactly £39,484.50. Computers add decimals with tiny errors, and the database adds the rows
in a different order each time. So the number was sometimes written 39,484 and sometimes 39,485.
We now round revenue to pennies in `facts.sql`, and `test_revenue_is_rounded_to_pennies` protects the fix.
The lesson: passing tests do not prove that a result is stable. Run it more than once.

**Try it.** Break something on purpose. In `facts.sql`, delete the word `DISTINCT` and run
`python -m pytest`. Read which tests fail and why. Then put it back.

---

## 8. Your turn

Do these in order. They turn this from "a project I have" into "a project I made".

1. **Easy.** Change `SEED` to another number and run the exam. Do the conclusions stay the same?
   Write down what changed, then set it back to 2026.
2. **Medium.** Add a sixth mistake, "wrong direction": the sentence says "grew" when revenue fell.
   You need `MISTAKES`, `CAN_HIDE_IN`, and one change in `make_report`. The test that counts mistakes will fail.
   Understand why before you fix it.
3. **Big.** Improve `my_checker.py`. Claude Code wrote the first version. It wrongly flags "Last quarter, revenue
   was £1,636,048" and wrongly approves "Cancelled orders cost us £806". Add each sentence to
   `tests/test_my_checker.py`, watch the test fail, then fix the checker yourself.
4. **Real.** Write three reports by hand, in your own words, and see which tools still work.

## 9. Interview practice

Answer out loud, in about 30 seconds each. A good answer has a number and a reason.

1. What is this project, for someone who is not technical?
2. How do you know your own answer key is right?
3. What was the most surprising result?
4. Tell me about a mistake you made and how you found it.
5. What are the weak points of your exam?
6. If a company asked you which tool to use, what would you say?
7. Did you use AI to build it? Which parts did you do yourself?

For number 7, be honest. "I used Claude Code to build the first version, then I improved the checker
and added a mistake type myself, and I can explain every file" is a strong answer, once it is true.

---

## Answers

<details><summary>Open only after you tried</summary>

- **93,473** counts invoice lines. The orders are 4,124.
- **Without DISTINCT**, repeated rows would be added twice and revenue would be too high.
- **5% away:** the loosest tool accepts a 2% difference. A smaller mistake could pass because of rounding,
  and we could not blame the tool.
- **12 each:** otherwise a tool that is good at the most common mistake would look better than it is.
- **ai-report-verifier and countries:** it only asks whether the number exists. Another country's revenue exists.
- **"£" to "$":** the tools were built for dollars. We test number checking, not currency signs.
- **RecomputeCheck and "compared with":** it has one table and no idea of time. It never promised this.
- **numcheck missed 0** because it sent 36 of 58 wrong sentences, and 64 of 102 correct ones, to a human.
  The human still has most of the work.
- **ai-report-verifier:** recall is 32 / 44 = 73%. Precision is 32 / 32 = 100%.

</details>
