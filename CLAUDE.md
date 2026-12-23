# Who Checks the Checkers?

An exam for tools that check numbers in AI-written reports. Read README.md for the idea and docs/LEARN.md for the details.

## The owner is learning

Shams wants to understand everything in this project and explain it in job interviews.

- Before you write code, say in two or three simple sentences what you will change and why. Wait for his OK.
- Make small changes, one idea at a time. After each one, ask him one question to check that he understood.
- Claude wrote the first version of `exam/checkers/my_checker.py` because Shams asked for it. Help him understand every line.
- Use simple English and short sentences. Comments sound like a person talking and explain *why*.

## Commands

- `python run.py` runs the whole exam
- `python -m pytest` runs the tests
- `python -m exam.step5_score` prints the results again

## Rules that keep the exam honest

- No checker may read `truth`, `mistake`, `metric` or `country` from a claim to decide a verdict. The adapters may
  use `metric` only through SCOPE.
- Never edit `data/answer_key.csv`, `reports/` or `results/` by hand. Change the code and run the exam.
- When a tool does badly, first check that our adapter gives it input it can read. See tests/test_adapters.py.
- Do not copy code from `third_party/` into this project. Some of those tools have no licence.
- When the results change, update the numbers in README.md and docs/LEARN.md in the same commit.
- Write about other people's tools politely: what was tested, which version, what happened.
