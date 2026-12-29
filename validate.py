"""Check the analyst files without importing the simulator or reporting drivers."""

import argparse
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent


def validate(folder, expected):
    with duckdb.connect(config={"threads": 4, "memory_limit": "2GB"}) as db:
        db.execute("SET TimeZone='UTC'")
        for name in ("web_events", "session_acquisition", "campaigns"):
            db.read_parquet(str(folder / f"{name}.parquet")).create_view(name)
        db.read_csv(str(folder / "dashboard.csv")).create_view("dashboard")
        db.read_csv(str(ROOT / "docs" / "tracking.csv")).create_view("tracking")

        def require(label, query):
            if db.execute(query).fetchone() != (True,):
                raise ValueError(f"{folder.name}: {label}")

        require("session coverage", f"""
            SELECT count(*) = {expected} AND count(DISTINCT session_id) = {expected}
                AND min(session_date) = DATE '2023-01-01' AND max(session_date) = DATE '2025-06-30'
                AND count(DISTINCT session_date) = 912
                AND count(*) FILTER (WHERE campaign_id IS NULL AND medium IN ('cpc','paid_social')) > 0
            FROM session_acquisition
        """)
        require("campaign IDs", """
            SELECT count(*) = count(DISTINCT campaign_id) AND count(*) > 0 FROM campaigns
        """)
        require("event taxonomy", """
            WITH observed AS (
                SELECT DISTINCT page_path, page_category, event_name, event_category,
                                event_action, event_label FROM web_events
            ), allowed AS (SELECT * EXCLUDE(access) FROM tracking)
            SELECT NOT EXISTS ((FROM observed EXCEPT FROM allowed)
                               UNION ALL (FROM allowed EXCEPT FROM observed))
        """)
        require("event dates and states", """
            SELECT bool_and(event_date = event_timestamp::DATE
                AND authentication_status IN ('logged in','logged out','unknown')
                AND device_category IN ('desktop','mobile','tablet')
                AND market IN ('GB','DE','FR','ES','IT','NL'))
                AND count(DISTINCT market) = 6
            FROM web_events
        """)
        db.execute("""
            CREATE TEMP TABLE sessions AS
            SELECT session_id, min(event_timestamp) AS started, max(event_timestamp) AS finished,
                arg_min(page_path, event_timestamp) AS entry,
                arg_min(event_name, event_timestamp) AS first_event,
                min(user_id) AS uid, min(market) AS site,
                min(user_id)=max(user_id) AND min(market)=max(market)
                    AND min(device_category)=max(device_category) AS stable,
                bool_or(authentication_status='logged in' OR
                    (access='logged in' AND event_name IN ('impression','interaction'))) AS signed,
                bool_or(access='logged in' AND event_name='page_view') AS account_view
            FROM web_events JOIN (SELECT DISTINCT page_path, access FROM tracking) USING(page_path)
            GROUP BY session_id
        """)
        require("session joins, landing pages and attribution", """
            SELECT count(*) FILTER (WHERE s.session_id IS NULL OR a.session_id IS NULL
                OR NOT stable OR first_event <> 'page_view' OR started::DATE <> session_date
                OR entry <> landing_page OR (a.campaign_id IS NOT NULL AND site IS DISTINCT FROM c.market)) = 0
                AND count(*) FILTER (WHERE account_view AND NOT signed) > 0
                AND count(*) FILTER (WHERE started::DATE <> finished::DATE) > 0
            FROM sessions s FULL JOIN session_acquisition a USING(session_id)
            LEFT JOIN campaigns c ON a.campaign_id = c.campaign_id
        """)
        require("browser session separation", """
            SELECT min(gap) >= INTERVAL '30 minutes' FROM (
                SELECT started - lag(finished) OVER (PARTITION BY uid ORDER BY started) AS gap
                FROM sessions)
        """)
        require("timestamps and content visibility", """
            WITH ordered AS (
                SELECT event_timestamp, event_name, page_path, authentication_status,
                    lag(event_timestamp) OVER w AS previous_time,
                    last_value(IF(event_name='page_view',page_path,NULL) IGNORE NULLS) OVER w AS current_page,
                    last_value(IF(event_name='page_view',authentication_status,NULL) IGNORE NULLS) OVER w AS initial_status,
                    countif(event_name='page_view') OVER w AS page_number,
                    event_label, session_id
                FROM web_events WINDOW w AS (PARTITION BY session_id ORDER BY event_timestamp)
            ), flags AS (
                SELECT *, countif(event_name='impression') OVER
                    (PARTITION BY session_id,page_number,event_label) AS impressions
                FROM ordered JOIN (SELECT DISTINCT page_path,access FROM tracking) USING(page_path)
            )
            SELECT count(*)=0 FROM flags WHERE event_timestamp=previous_time
                OR event_timestamp-previous_time >= INTERVAL '30 minutes'
                OR page_path IS DISTINCT FROM current_page OR impressions>1
                OR (access='logged in' AND event_name<>'page_view'
                    AND 'logged out' IN (initial_status,authentication_status))
        """)
        require("dashboard reconciliation", """
            WITH actual AS (
                SELECT period, count(*) AS n, countif(signed) AS k
                FROM sessions, LATERAL (VALUES (strftime(started,'%Y-%m')),
                    (year(started)::VARCHAR || '-Q' || quarter(started)::VARCHAR)) p(period)
                GROUP BY period
            )
            SELECT count(*)=40 AND count(DISTINCT period)=40 AND
                countif(n IS NULL OR sessions IS NULL OR k IS DISTINCT FROM logged_in_sessions
                    OR sessions<>n OR login_rate IS NULL OR abs(login_rate-k/n)>1e-12)=0
            FROM actual FULL JOIN dashboard USING(period)
        """)
        require("quarterly cohorts", """
            WITH activity AS (
                SELECT uid, date_trunc('quarter',started) AS q, bool_or(signed) AS active
                FROM sessions GROUP BY uid,q
            ), transitions AS (
                SELECT coalesce(b.q,a.q+INTERVAL '3 months') AS q,
                    a.active AS prior, b.active AS current_active
                FROM activity a FULL JOIN activity b
                    ON a.uid=b.uid AND a.q+INTERVAL '3 months'=b.q
            )
            SELECT count(*)=9 AND bool_and(in_both>0 AND only_now>0 AND without_login>0 AND absent>0
                AND in_both+only_now=now_total AND in_both+without_login+absent=previous_total)
            FROM (
                SELECT q, countif(prior AND current_active) AS in_both,
                    countif(current_active AND NOT coalesce(prior,false)) AS only_now,
                    countif(prior AND NOT current_active) AS without_login,
                    countif(prior AND current_active IS NULL) AS absent,
                    countif(current_active) AS now_total, countif(prior) AS previous_total
                FROM transitions WHERE q BETWEEN DATE '2023-04-01' AND DATE '2025-04-01'
                GROUP BY q)
        """)
        n = db.execute("SELECT count(*) FROM web_events").fetchone()[0]
        print(f"{folder.name}: {expected:,} sessions, {n:,} events, all 40 periods reconciled")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scale", choices=["demo", "full"])
    args = parser.parse_args()
    validate(ROOT / "data" / args.scale, 500_000 if args.scale == "demo" else 3_000_000)
