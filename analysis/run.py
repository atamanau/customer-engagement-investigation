"""Run the SQL notebook locally against a generated dataset."""

import argparse
from math import isclose
from pathlib import Path

import duckdb
import pandas as pd


def check_results(results, data):
    reference = pd.read_csv(data / "dashboard.csv").set_index("period")
    history = results["visits_per_logged_in_browser"]
    for row in history.itertuples():
        key = f"{row.q.year}-Q{row.q.quarter}"
        expected = reference.loc[key]
        if (row.sessions, row.logged_in_sessions) != (expected.sessions, expected.logged_in_sessions):
            raise ValueError(f"Dashboard mismatch: {key}")

    cohorts = results["activity"]
    for q, groups in cohorts.groupby("q"):
        totals = history.loc[history.q == q].iloc[0]
        if groups.browsers.sum() != totals.logged_in_browsers or groups.logged_in_sessions.sum() != totals.logged_in_sessions:
            raise ValueError(f"Quarterly browser groups do not reconcile: {q}")
        entries = results["q1_browsers"][f"q{q.quarter}_browsers"]
        if entries.sum() != groups.loc[groups.activity != "Both quarters", "browsers"].sum():
            raise ValueError(f"Entry pages do not reconcile: {q}")

    change = 100 * (reference.loc["2025-Q2", "login_rate"] - reference.loc["2025-Q1", "login_rate"])
    split = results["mix_pp"]
    # Allow half a rounding unit per displayed contribution.
    for values, precision in [(results["change_pp"].change_pp, 3), (split.mix_pp + split.within_pp, 4)]:
        if not isclose(values.sum(), change, abs_tol=len(values) * 10 ** -precision):
            raise ValueError("Traffic contributions do not explain the dashboard change")


def plot_summary(results, output):
    from matplotlib.figure import Figure
    from matplotlib.ticker import PercentFormatter

    history = results["visits_per_logged_in_browser"]
    entries = results["q1_browsers"].set_index("landing_page")
    changes = pd.concat([entries.change.nsmallest(3), entries.change.nlargest(1)])
    navy, teal, orange = "#153650", "#00776E", "#AC441E"
    fig = Figure(figsize=(12, 4.6), facecolor="white")
    trend, pages = fig.subplots(1, 2)
    fig.subplots_adjust(left=.065, right=.96, bottom=.23, top=.77, wspace=.44)
    for ax in (trend, pages):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=navy, pad=7)
        ax.set_axisbelow(True)
    trend.set_title("Website login rate", loc="left", color=navy, weight="bold", pad=20)
    trend.plot(history.index, history.login_pct, marker="o", lw=2.5, color=teal)
    trend.set_xticks(history.index, [f"Q{d.quarter}\n{d.year}" if d.quarter == 1 else f"Q{d.quarter}"
                                    for d in history.q])
    trend.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    trend.set_ylim(10, 25)
    trend.grid(axis="y", color="#E1E8ED")
    for i, offset in zip(history.index[-2:], [12, -18], strict=True):
        trend.annotate(f"{history.login_pct[i]:.2f}%", (i, history.login_pct[i]),
                       xytext=(-6, offset), textcoords="offset points", ha="center", color=navy, weight="bold")
    pages.set_title("Largest changes by landing page", loc="left", color=navy, weight="bold", pad=20)
    bars = pages.barh(changes.index, changes, height=.55, color=[orange if v < 0 else teal for v in changes])
    pages.invert_yaxis()
    pages.axvline(0, lw=1, color=navy)
    pages.set_xticks([])
    pages.set_xlim(min(changes) * 1.38, max(changes) + abs(min(changes)) * .36)
    pages.bar_label(bars, labels=[f"{v:+,}" for v in changes], padding=5, color=navy)
    fig.text(.065, .065, "All sessions, by quarter. Synthetic data.", color=navy, fontsize=10)
    fig.text(.59, .065, "Change in browsers, Q2 vs Q1 2025. First logged-in visit\n"
             "for browsers not logged in the previous quarter.", color=navy, fontsize=10)
    fig.savefig(output, dpi=150)


HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data", type=Path, default=HERE.parent / "data" / "full")
parser.add_argument("--chart", type=Path, help="Write the investigation summary as a PNG")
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
    results = {}
    for cell in cells[1:]:
        result = db.execute(cell)
        frame = result.fetchdf()
        if not frame.empty:
            print(frame.to_string(index=False), end="\n\n")
            for key in ("visits_per_logged_in_browser", "activity", "q1_browsers", "change_pp", "mix_pp"):
                if key in frame:
                    results[key] = frame
    check_results(results, args.data)
    if args.chart:
        plot_summary(results, args.chart)
