-- Databricks notebook source
-- Run in the schema containing the three Telora tables. The site uses /account for signed-in content.
-- A page view alone can precede a redirect. Count only explicit status or evidence of loaded content.
CREATE OR REPLACE TEMP VIEW visits AS
WITH flags AS (
    SELECT session_id, min(user_id) AS user_id, min(market) AS market,
           max(CASE WHEN authentication_status = 'logged in'
                     OR (event_name IN ('impression', 'interaction')
                         AND (page_path = '/account' OR page_path LIKE '/account/%'))
                    THEN 1 ELSE 0 END) AS signed_in
    FROM web_events
    GROUP BY session_id
)
SELECT a.session_id, a.session_date, CAST(date_trunc('quarter', a.session_date) AS DATE) AS q,
       f.user_id, f.market, f.signed_in, a.landing_page, a.medium, a.campaign_id, c.campaign_name
FROM session_acquisition a
JOIN flags f ON a.session_id = f.session_id
LEFT JOIN campaigns c ON a.campaign_id = c.campaign_id;

-- COMMAND ----------
-- Was Q2 unusually low, or was Q1 unusually high?
SELECT q, count(*) AS sessions, sum(signed_in) AS logged_in_sessions,
       round(100.0 * avg(signed_in), 3) AS login_pct,
       count(DISTINCT CASE WHEN signed_in = 1 THEN user_id END) AS logged_in_browsers,
       round(sum(signed_in) * 1.0 / nullif(count(DISTINCT CASE WHEN signed_in = 1 THEN user_id END), 0), 3)
           AS visits_per_logged_in_browser
FROM visits
GROUP BY q ORDER BY q;
