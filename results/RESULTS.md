# Results

Made by `python run.py`. Do not edit by hand.

Each checker is graded only on the kinds of claim its own documentation says it handles.

## The wrong sentences

| Checker | Wrong sentences | Caught | Sent to a human | **Missed** |
|---|---:|---:|---:|---:|
| number search (baseline) | 60 | 24 | 0 | **36** |
| numcheck | 58 | 22 | 36 | **0** |
| RecomputeCheck | 39 | 19 | 20 | **0** |
| ai-report-verifier | 44 | 32 | 0 | **12** |
| my_checker (this project) | 60 | 60 | 0 | **0** |

## The correct sentences

| Checker | Correct sentences | Approved | Sent to a human | **False alarms** |
|---|---:|---:|---:|---:|
| number search (baseline) | 120 | 120 | 0 | **0** |
| numcheck | 102 | 31 | 64 | **7** |
| RecomputeCheck | 61 | 21 | 40 | **0** |
| ai-report-verifier | 76 | 76 | 0 | **0** |
| my_checker (this project) | 120 | 120 | 0 | **0** |

## Caught, by kind of mistake

`5/12` = caught 5 of 12. `-` = outside what the tool says it does.

| Checker | Wrong quarter | Wrong country | Double counting | % instead of points | Made-up number |
|---|---:|---:|---:|---:|---:|
| number search (baseline) | 0/12 | 0/12 | 12/12 | 0/12 | 12/12 |
| numcheck | 2/12 | 12/12 | 0/12 | 0/12 | 8/10 |
| RecomputeCheck | 2/7 | 0/12 | 12/12 | - | 5/8 |
| ai-report-verifier | 12/12 | 0/12 | 12/12 | - | 8/8 |
| my_checker (this project) | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
