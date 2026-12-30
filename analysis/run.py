"""Run the SQL notebook locally against a generated dataset."""

import argparse
from math import isclose
from pathlib import Path

import duckdb
import pandas as pd

NAVY, TEAL, ORANGE = "#153650", "#00776E", "#AC441E"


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
    fig = Figure(figsize=(12, 4.6), facecolor="white")
    trend, pages = fig.subplots(1, 2)
    fig.subplots_adjust(left=.065, right=.96, bottom=.23, top=.77, wspace=.44)
    for ax in (trend, pages):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=NAVY, pad=7)
        ax.set_axisbelow(True)
    trend.set_title("Website login rate", loc="left", color=NAVY, weight="bold", pad=20)
    trend.plot(history.index, history.login_pct, marker="o", lw=2.5, color=TEAL)
    trend.set_xticks(history.index, [f"Q{d.quarter}\n{d.year}" if d.quarter == 1 else f"Q{d.quarter}"
                                    for d in history.q])
    trend.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    trend.set_ylim(10, 25)
    trend.grid(axis="y", color="#E1E8ED")
    for i, offset in zip(history.index[-2:], [12, -18], strict=True):
        trend.annotate(f"{history.login_pct[i]:.2f}%", (i, history.login_pct[i]),
                       xytext=(-6, offset), textcoords="offset points", ha="center", color=NAVY, weight="bold")
    pages.set_title("Largest changes by landing page", loc="left", color=NAVY, weight="bold", pad=20)
    bars = pages.barh(changes.index, changes, height=.55, color=[ORANGE if v < 0 else TEAL for v in changes])
    pages.invert_yaxis()
    pages.axvline(0, lw=1, color=NAVY)
    pages.set_xticks([])
    pages.set_xlim(min(changes) * 1.38, max(changes) + abs(min(changes)) * .36)
    pages.bar_label(bars, labels=[f"{v:+,}" for v in changes], padding=5, color=NAVY)
    fig.text(.065, .065, "All sessions, by quarter. Synthetic data.", color=NAVY, fontsize=10)
    fig.text(.59, .065, "Change in browsers, Q2 vs Q1 2025. First logged-in visit\n"
             "for browsers not logged in the previous quarter.", color=NAVY, fontsize=10)
    fig.savefig(output, dpi=150)


def chart_frame(title, subtitle):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(10, 4.8), facecolor="white")
    ax = fig.subplots()
    fig.subplots_adjust(left=.09, right=.96, bottom=.23, top=.76)
    fig.text(.055, .9, title, color=NAVY, weight="bold", fontsize=16)
    fig.text(.055, .83, subtitle, color=NAVY, fontsize=11)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=NAVY, pad=9, labelsize=11)
    ax.set_axisbelow(True)
    return fig, ax


def plot_waterfall(results, output):
    from matplotlib.ticker import PercentFormatter

    quarters = results["visits_per_logged_in_browser"].set_index("q")
    rates = 100 * quarters.logged_in_sessions / quarters.sessions
    q1, q2 = rates.loc[pd.Timestamp("2025-01-01")], rates.loc[pd.Timestamp("2025-04-01")]
    mix = results["mix_pp"].mix_pp.sum()
    adjusted = q1 + mix
    within = q2 - adjusted
    fig, ax = chart_frame("How the website login rate changed",
                          "The middle bar applies Q1 login rates to the Q2 mix of visits.")
    ax.grid(axis="y", color="#E1E8ED")
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_ylim(0, max(q1, adjusted, q2) * 1.2)
    ax.set_xticks(range(5), ["Q1 2025", "Change in\ntraffic mix", "Q2 mix at\nQ1 rates",
                             "Change in rates\nwithin groups", "Q2 2025"])
    for i, level in enumerate([q1, adjusted, adjusted, q2]):
        ax.plot([i+.32, i+.68], [level, level], color=NAVY, lw=1, ls="--")
    for i, level in [(0, q1), (2, adjusted), (4, q2)]:
        ax.bar(i, level, width=.64, color=TEAL if i == 2 else NAVY)
        ax.text(i, level+.8, f"{level:.2f}%", ha="center", color=NAVY, weight="bold", fontsize=12)
    for i, start, delta in [(1, q1, mix), (3, adjusted, within)]:
        ax.bar(i, delta, bottom=start, width=.64, color=ORANGE if delta < 0 else TEAL)
        ax.text(i, max(start, start+delta)+.8, f"{delta:+.2f} pp", ha="center",
                color=NAVY, weight="bold", fontsize=12)
    fig.text(.055, .045, "pp = percentage points. Each visit counts once: Orion X, plan, bills or other visits.",
             color=NAVY, fontsize=10)
    fig.savefig(output, dpi=150)


def plot_returns(results, output):
    from matplotlib.ticker import PercentFormatter

    rates = results["expanded_pct"].pivot(index="gap", columns="q", values="expanded_pct")
    rates = rates.rename(index={"01-07": "1-7", "08-14": "8-14"})
    fig, ax = chart_frame("Were visitors already logged in when they returned?",
                          "Share of first visits on return days with evidence of a login on arrival.")
    fig.subplots_adjust(left=.14, right=.87, bottom=.19, top=.72)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.grid(axis="x", color="#E1E8ED")
    ax.set_yticks(range(len(rates)), [f"{gap} days" for gap in rates.index])
    ax.invert_yaxis()
    for offset, q, colour in [(-.17, 1, NAVY), (.17, 2, TEAL)]:
        values = rates[pd.Timestamp(2025, 3*q-2, 1)]
        bars = ax.barh([i+offset for i in range(len(rates))], values, height=.29,
                       color=colour, label=f"Q{q} 2025")
        ax.bar_label(bars, fmt="%.2f%%", padding=5, color=colour, fontsize=10)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=2, frameon=False, borderaxespad=0)
    fig.text(.055, .035, "Days since the browser's last logged-in day. Unknown arrivals remain in the denominator.",
             color=NAVY, fontsize=10)
    fig.savefig(output, dpi=150)


def markdown(frame):
    def text(value):
        if pd.isna(value):
            return ""
        if hasattr(value, "strftime"):
            return value.strftime("%Y-%m-%d")
        if isinstance(value, float):
            return f"{value:.4f}".rstrip("0").rstrip(".")
        return str(value)

    numeric = [pd.api.types.is_numeric_dtype(frame[column]) for column in frame.columns]
    lines = ["| " + " | ".join(frame.columns) + " |",
             "| " + " | ".join("---:" if right else "---" for right in numeric) + " |"]
    lines += ["| " + " | ".join(text(value) for value in row) + " |"
              for row in frame.itertuples(index=False)]
    return "\n".join(lines)


def write_results(sections, path):
    """Pair each query with the rows it returned, like an exported notebook."""
    parts = [
        "# Query results",
        "Each cell of the [SQL notebook](login_rate.sql) with the rows it returned for the full dataset "
        "(3 million sessions, default seed). The [local runner](run.py) writes this file with `--results`, "
        "so it can be regenerated and compared. The same queries returned the same rows in Databricks SQL. "
        "Quarters are shown by their first day.",
    ]
    for number, (cell, frame) in enumerate(sections, 1):
        lines = cell.strip().splitlines()
        title = lines[0].removeprefix("-- ") if lines[0].startswith("-- ") else "Query"
        parts += [f"## {number}. {title}", "```sql\n" + "\n".join(lines) + "\n```"]
        if not frame.empty:
            parts.append(markdown(frame))
    path.write_text("\n\n".join(parts) + "\n", encoding="utf-8", newline="\n")


HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data", type=Path, default=HERE.parent / "data" / "full")
parser.add_argument("--results", type=Path, help="Write each query and its rows to a Markdown file")
charts = parser.add_mutually_exclusive_group()
charts.add_argument("--chart", type=Path, help="Write the investigation summary as a PNG")
charts.add_argument("--charts-dir", type=Path, help="Render all three figures in this directory")
args = parser.parse_args()
with duckdb.connect(config={"threads": 4, "memory_limit": "2GB"}) as db:
    db.execute("SET TimeZone='UTC'")
    db.execute("SET enable_progress_bar=false")
    db.execute("CREATE TEMP MACRO datediff(end_day, start_day) AS date_diff('day', start_day, end_day)")
    for table in ("web_events", "session_acquisition", "campaigns"):
        db.read_parquet(str(args.data / f"{table}.parquet")).create_view(table)
    cells = (HERE / "login_rate.sql").read_text(encoding="utf-8").split("-- COMMAND ----------")
    cells[0] = cells[0].split("\n", 1)[1]
    db.execute(cells[0])
    db.execute("CREATE TEMP TABLE local_visits AS SELECT * FROM visits")
    db.execute("CREATE OR REPLACE TEMP VIEW visits AS FROM local_visits")
    results = {}
    sections = [(cells[0], pd.DataFrame())]
    for cell in cells[1:]:
        result = db.execute(cell)
        frame = result.fetchdf()
        sections.append((cell, frame))
        if not frame.empty:
            print(frame.to_string(index=False), end="\n\n")
            for key in ("visits_per_logged_in_browser", "activity", "q1_browsers", "change_pp", "mix_pp", "expanded_pct"):
                if key in frame:
                    results[key] = frame
    check_results(results, args.data)
    if args.results:
        write_results(sections, args.results)
    if args.chart:
        plot_summary(results, args.chart)
    if args.charts_dir:
        args.charts_dir.mkdir(parents=True, exist_ok=True)
        plot_summary(results, args.charts_dir / "summary.png")
        plot_waterfall(results, args.charts_dir / "login-rate-waterfall.png")
        plot_returns(results, args.charts_dir / "return-visits.png")
