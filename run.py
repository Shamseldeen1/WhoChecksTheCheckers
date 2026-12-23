"""Run the whole exam from start to end:  python run.py"""
from exam import step1_data, step2_facts, step3_reports, step4_run, step5_score

for step in (step1_data, step2_facts, step3_reports, step4_run, step5_score):
    print(f"\n--- {step.__name__.split('.')[-1]} ---")
    step.main()
