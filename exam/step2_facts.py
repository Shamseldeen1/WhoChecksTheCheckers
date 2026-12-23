"""Step 2. Run facts.sql and hand the true numbers to the other steps."""
import duckdb

from exam.config import DATA, ROOT, TERRITORIES


def build(csv_path, territories=TERRITORIES):
    """Return a database that holds lines, orders, territory_facts and country_facts."""
    db = duckdb.connect()
    # all_varchar: read everything as text first, so we decide how to convert it.
    db.execute("CREATE TABLE raw AS SELECT * FROM read_csv(?, all_varchar = true, header = true)",
               [str(csv_path)])
    db.execute("CREATE TABLE territories (territory VARCHAR, country VARCHAR)")
    db.executemany("INSERT INTO territories VALUES (?, ?)",
                   [(t, c) for t, countries in territories.items() for c in countries])
    db.execute((ROOT / "exam" / "facts.sql").read_text(encoding="utf-8"))
    return db


def territory_facts(db, territory, quarter):
    """The true numbers of one territory in one quarter, as a dictionary."""
    cur = db.execute("SELECT * FROM territory_facts WHERE territory = ? AND quarter = ?",
                     [territory, quarter])
    names = [col[0] for col in cur.description]
    return dict(zip(names, cur.fetchone()))


def country_revenue(db, territory, quarter):
    """{country: revenue}, biggest country first."""
    return dict(db.execute("""SELECT country, revenue FROM country_facts
                              WHERE territory = ? AND quarter = ? AND revenue IS NOT NULL
                              ORDER BY revenue DESC""", [territory, quarter]).fetchall())


def main():
    db = build(DATA / "online_retail.csv")
    # Rounded to pennies, so the file is exactly the same on every run.
    db.execute(f"""COPY (SELECT territory, quarter, orders, units, cancelled_orders, invoice_lines,
                                round(revenue, 2) AS revenue,
                                round(avg_order_value, 2) AS avg_order_value,
                                round(cancel_rate_pct, 2) AS cancel_rate_pct
                         FROM territory_facts ORDER BY territory, quarter)
                   TO '{(DATA / 'facts.csv').as_posix()}'""")
    return db


if __name__ == "__main__":
    print(main().sql("SELECT * FROM territory_facts ORDER BY ALL"))
