"""YOUR checker. This is stage 2 of the project, and it is yours to write.

Goal: catch what the others miss (wrong country, "percent" instead of "percentage
points") without raising false alarms on correct sentences.

A good first plan:
  1. Read the sentence. Which metric is it about? Which quarter? Which country?
  2. Look up the true number for exactly that metric, quarter and country.
  3. Compare. Same number -> APPROVED. Different -> FLAGGED. Not sure -> REVIEW.
  4. If the sentence is about a change in a rate, also check the unit word.

You may use claim.sentence, claim.number, claim.territory, claim.quarter and claim.previous.
You may NOT use claim.truth, claim.mistake, claim.metric or claim.country: those come from the
answer key, and reading them is cheating in the exam.

When it works, add it to CHECKERS in exam/step4_run.py and run `python run.py`.
"""
from exam.checkers import EVERYTHING

SCOPE = EVERYTHING


def check(db, claims):
    raise NotImplementedError("Stage 2: write me. Ask Claude Code: /teach-me my_checker")
