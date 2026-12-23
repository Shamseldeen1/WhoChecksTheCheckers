---
name: add-mistake
description: Guide for adding a new kind of mistake to the exam. Use when Shams wants to plant a new type of error.
---
Guide him. He types the code.

1. Ask him to describe the mistake with one correct and one wrong sentence.
2. Ask how a reader could prove it is wrong from the data. If they can't, it doesn't belong in the exam.
3. Let him change, in this order: MISTAKES in exam/config.py, CAN_HIDE_IN and wrong_value() in
   exam/step3_reports.py, PLAIN_NAMES in exam/step5_score.py.
4. Run `python -m pytest`. The test that counts mistakes will fail, because the number of trios changes.
   Work out the new expected count together.
5. Run `python run.py` and compare the old and new results before updating the README.
