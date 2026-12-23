"""All the choices of the exam in one place.

If someone asks "why these countries?" or "why these tools?", the answer is here.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
RESULTS = ROOT / "results"
TOOLS = ROOT / "third_party"          # other people's code, downloaded, never committed

# ---- the data ---------------------------------------------------------------
RETAIL_URL = ("https://raw.githubusercontent.com/databricks/Spark-The-Definitive-Guide/"
              "master/data/retail-data/all/online-retail-dataset.csv")
RETAIL_SHA256 = "a2f79bbdd4463df6db8a3f5a50b9c980ae8f645a370bf5e2c0d6097f9e817b05"

# Neighbouring countries grouped the way a sales team would group them.
TERRITORIES = {
    "British Isles": ["United Kingdom", "EIRE", "Channel Islands"],
    "DACH": ["Germany", "Switzerland", "Austria"],
    "France and Benelux": ["France", "Belgium", "Netherlands"],
    "Southern Europe": ["Spain", "Portugal", "Italy"],
    "Nordics": ["Sweden", "Finland", "Norway", "Denmark"],
}
# (quarter the report is about, quarter it is compared with)
QUARTERS = [("Q2 2011", "Q1 2011"), ("Q3 2011", "Q2 2011")]
STYLES = ["plain", "varied"]          # two ways of writing the same sentences

# ---- the mistakes -----------------------------------------------------------
MISTAKES = ["wrong_period", "wrong_group", "double_counting", "percent_vs_points", "made_up"]
MISTAKES_PER_REPORT = 3
# A planted number must be at least this far from the truth. The loosest tool we
# test accepts 2% of difference, so 5% means no tool can blame its rounding.
MIN_GAP = 0.05
SEED = 2026                            # same seed = same exam, every time

# ---- the tools, pinned to one exact version ----------------------------------
TOOL_REPOS = {
    "numcheck": ("https://github.com/jaydonchua8/numcheck", "b47698f"),
    "recomputecheck": ("https://github.com/acsuopeople-del/RecomputeCheck-", "b79045c"),
    "ai-report-verifier": ("https://github.com/Seba3y7/ai-report-verifier", "85a93e9"),
}
