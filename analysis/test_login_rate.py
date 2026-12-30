"""Run with python -m unittest discover -s analysis."""

import unittest
from pathlib import Path

import duckdb


SETUP = Path(__file__).with_name("login_rate.sql").read_text(encoding="utf-8").split("-- COMMAND ----------")[0]


class LoginDefinition(unittest.TestCase):
    def test_an_account_page_view_alone_is_not_a_login(self):
        with duckdb.connect() as db:
            db.execute("SET TimeZone='UTC'")
            db.execute("""
                CREATE TABLE web_events AS
                SELECT session_id, 'browser' AS user_id, 'GB' AS market, CAST(at_time AS TIMESTAMP) AS event_timestamp,
                       event_name, authentication_status, CAST(NULL AS VARCHAR) AS event_label, page_path
                FROM (VALUES
                  ('redirected', '2025-04-01 10:00:00', 'page_view', 'unknown', '/account/bills'),
                  ('loaded', '2025-04-01 11:00:00', 'page_view', 'unknown', '/account/bills'),
                  ('loaded', '2025-04-01 11:00:05', 'impression', 'unknown', '/account/bills'),
                  ('explicit', '2025-04-01 12:00:00', 'page_view', 'logged in', '/offers'),
                  ('similar path', '2025-04-01 13:00:00', 'page_view', 'logged out', '/offers'),
                  ('similar path', '2025-04-01 13:00:09', 'interaction', 'logged out', '/accountancy')
                ) e(session_id, at_time, event_name, authentication_status, page_path)
            """)
            db.execute("""
                CREATE TABLE session_acquisition AS
                SELECT session_id, DATE '2025-04-01' AS session_date, 'organic' AS medium,
                       CAST(NULL AS VARCHAR) AS campaign_id, min_by(page_path, event_timestamp) AS landing_page
                FROM web_events GROUP BY session_id
            """)
            db.execute("CREATE TABLE campaigns (campaign_id VARCHAR, campaign_name VARCHAR)")
            db.execute(SETUP)
            rows = db.execute("""
                SELECT session_id, signed_in, arrival_with_evidence FROM visits ORDER BY session_id
            """).fetchall()
            self.assertEqual(rows, [("explicit", 1, 1), ("loaded", 1, 1), ("redirected", 0, 0),
                                    ("similar path", 0, 0)])
