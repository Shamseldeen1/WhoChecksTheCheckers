# Who Checks the Checkers?

AI writes data reports. Other tools promise to catch the wrong numbers in them.
**This project gives those tools a fair exam.**

I took real orders from an online shop, wrote 20 short sales reports, hid 60 mistakes in them,
and gave the reports to three open-source checkers. An answer key knows where every mistake is.

## What I found (version 1)

| Checker | Wrong sentences | Caught | Sent to a human | **Missed** | Correct sentences | **False alarms** |
|---|---:|---:|---:|---:|---:|---:|
| Number search (my baseline) | 60 | 24 | 0 | **36** | 120 | **0** |
| [numcheck](https://github.com/jaydonchua8/numcheck) | 58 | 22 | 36 | **0** | 102 | **7** |
| [RecomputeCheck](https://github.com/acsuopeople-del/RecomputeCheck-) | 39 | 19 | 20 | **0** | 61 | **0** |
| [ai-report-verifier](https://github.com/Seba3y7/ai-report-verifier) | 44 | 32 | 0 | **12** | 76 | **0** |
| my_checker (this project) | 60 | 60 | 0 | **0** | 120 | **0** |

**Do not read the last row as "the best tool".** my_checker was written after the exam, by people who had seen
its sentences. The other tools had not. The row shows that these mistakes *can* be caught, not that the
problem is solved. See [Limits](#limits).

Each tool is graded only on the claims its own documentation says it handles, so the totals differ.

1. **A real number in the wrong place is the hardest mistake.** "Channel Islands brought in £50,438"
   uses a true number that belongs to another country. ai-report-verifier approved all 12 of these.
2. **"Safe" can mean "ask a human".** numcheck and RecomputeCheck missed nothing, but they
   sent more than half of the *correct* sentences to a human too (64 of 102 and 40 of 61).
3. **None of the three tools caught "1.2 percent" written instead of "1.2 percentage points".** Only numcheck and
   the baseline were in scope. numcheck sent all 12 to a human, the baseline approved all 12.
4. **Catching can be luck.** numcheck flagged all 12 wrong-country sentences, but it also
   flagged all 7 correct ones, because it read "revenue from EIRE" as the total revenue.

Full tables: [results/RESULTS.md](results/RESULTS.md). Every single verdict: [results/verdicts.csv](results/verdicts.csv).

## Run it

You need Python 3.10 or newer, and git.

```
python -m venv .venv
.venv\Scripts\activate          (Windows)      source .venv/bin/activate   (Mac/Linux)
pip install -r requirements.txt
python run.py
python -m pytest
```

The first run downloads the data (45 MB) and the three tools. After that it takes a few seconds.

## How it works

```mermaid
flowchart LR
    A[Real shop orders] -->|facts.sql| B[True numbers]
    B --> C[20 reports<br/>180 sentences<br/>60 hidden mistakes]
    B --> K[Answer key]
    C --> D[Checkers]
    D --> E[Score]
    K --> E
```

| The five mistakes | Example |
|---|---|
| Wrong quarter | last quarter's number under this quarter's name |
| Wrong country | another country's revenue |
| Double counting | invoice lines counted as orders: 93,473 instead of 4,124 |
| % instead of points | "fell by 1.2 percent" when it fell by 1.2 percentage points |
| Made-up number | 8% to 30% away from the truth |

## Is the exam fair?

- **The true numbers are proven twice:** once in SQL, once in plain Python (`tests/test_exam.py`).
- **Every tool gets the input format it was made for**, and a test checks that it can really read it.
  This matters: my first version fed numcheck a table it could not read, and it raised 56 false alarms
  that were my fault. After the fix it raised 7.
- **"£" is replaced by "$"** before a tool reads a sentence, because the tools were built for dollars.

## Limits

- 20 reports from one shop, written from two sets of sentences that I made. Real reports are messier.
- Each kind of mistake appears 12 times, so a difference of one or two sentences means nothing.
- I repeated the exam with three other random seeds. The counts moved a little and the four findings stayed the same.
- Results are for one exact version of each tool (see `exam/config.py`), tested in December 2026.
- numcheck was built for company finance documents, not for shop reports.
- For RecomputeCheck I test its Python engine, not its web app.
- ai-report-verifier receives only the current quarter, which makes "wrong quarter" easier for it.

- my_checker knows this shop's metrics and a short list of words. On harder sentences it still makes mistakes:
  it calls "Last quarter, revenue was £1,636,048" wrong (it does not understand "last quarter"), and it
  approves "Cancelled orders cost us £806" (806 is a count, not money). It sends "Turnover was..." to a human.

## Next

- Teach my_checker the sentences above
- A language model as a checker
- Reports written by AI and by people, and two more datasets

## Credits

- Data: Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository.
  https://doi.org/10.24432/C5BW33. Licence: CC BY 4.0. I cleaned it and calculated totals from it.
- The three tools belong to their authors. Their code is downloaded when you run the project and is not copied here.
- Built by Shams Eldin Wasiya with help from Claude Code.
