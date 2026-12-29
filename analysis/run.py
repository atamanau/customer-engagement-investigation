"""Run the SQL notebook locally against a generated dataset."""

import argparse
from pathlib import Path

import duckdb


HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data", type=Path, default=HERE.parent / "data" / "full")
args = parser.parse_args()
with duckdb.connect(config={"threads": 4, "memory_limit": "2GB"}) as db:
    db.execute("SET TimeZone='UTC'")
    db.execute("SET enable_progress_bar=false")
    db.execute("CREATE TEMP MACRO datediff(end_day, start_day) AS date_diff('day', start_day, end_day)")
    for table in ("web_events", "session_acquisition", "campaigns"):
        db.read_parquet(str(args.data / f"{table}.parquet")).create_view(table)
    cells = (HERE / "login_rate.sql").read_text(encoding="utf-8").split("-- COMMAND ----------")
    db.execute(cells[0])
    db.execute("CREATE TEMP TABLE local_visits AS SELECT * FROM visits")
    db.execute("CREATE OR REPLACE TEMP VIEW visits AS FROM local_visits")
    for cell in cells[1:]:
        result = db.execute(cell)
        frame = result.fetchdf()
        if not frame.empty:
            print(frame.to_string(index=False), end="\n\n")
