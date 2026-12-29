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

-- COMMAND ----------
-- Names suggest a purpose, but Marketing hasn't confirmed the campaign list.
CREATE OR REPLACE TEMP VIEW traffic AS
SELECT *, CASE
    WHEN medium IN ('cpc','paid_social') AND campaign_id IS NULL THEN 'Paid without ID'
    WHEN lower(campaign_name) LIKE '%manage online%' OR lower(campaign_name) LIKE '%mi cuenta%'
        OR lower(campaign_name) LIKE '%mon espace%' THEN 'Account candidates'
    WHEN lower(campaign_name) LIKE '%my line%' OR lower(campaign_name) LIKE '%fai da te%'
        OR lower(campaign_name) LIKE '%mijn bundel%' THEN 'Ambiguous candidates'
    WHEN lower(campaign_name) LIKE '%orion x%' THEN 'Orion X'
    WHEN medium IN ('cpc','paid_social') THEN 'Other paid'
    WHEN medium = 'email' THEN 'Email'
    ELSE 'Other arrivals' END AS channel
FROM visits WHERE q IN (DATE '2025-01-01', DATE '2025-04-01');

-- COMMAND ----------
-- Compare the shortlist with a wider definition and check individual campaigns.
SELECT coalesce(campaign_name, 'All candidates') AS campaign,
       count(CASE WHEN q = DATE '2025-01-01' THEN 1 END) AS q1_n,
       count(CASE WHEN q = DATE '2025-04-01' THEN 1 END) AS q2_n,
       round(100.0 * avg(CASE WHEN q = DATE '2025-01-01' THEN signed_in END), 2) AS q1_pct,
       round(100.0 * avg(CASE WHEN q = DATE '2025-04-01' THEN signed_in END), 2) AS q2_pct
FROM traffic WHERE channel IN ('Account candidates','Ambiguous candidates')
GROUP BY GROUPING SETS ((campaign_id, campaign_name), ())
ORDER BY campaign;

-- COMMAND ----------
-- Contributions sum to the overall change. A missing campaign has zero contribution, not a zero login rate.
WITH by_channel AS (
    SELECT q, channel, count(*) AS n, sum(signed_in) AS k,
           sum(count(*)) OVER (PARTITION BY q) AS total
    FROM traffic GROUP BY q, channel
)
SELECT channel,
       sum(CASE WHEN month(q)=1 THEN n ELSE 0 END) AS q1_n,
       sum(CASE WHEN month(q)=4 THEN n ELSE 0 END) AS q2_n,
       round(max(CASE WHEN month(q)=1 THEN 100.0*k/n END), 2) AS q1_pct,
       round(max(CASE WHEN month(q)=4 THEN 100.0*k/n END), 2) AS q2_pct,
       round(sum(CASE WHEN month(q)=1 THEN -100.0 ELSE 100.0 END * k / total), 3) AS change_pp
FROM by_channel GROUP BY channel ORDER BY change_pp;

-- COMMAND ----------
-- Sensitivity check: exclude tagged Orion X visits from both numerator and denominator.
SELECT q, count(*) AS sessions, round(100.0*avg(signed_in), 3) AS login_pct
FROM traffic WHERE channel <> 'Orion X' GROUP BY q ORDER BY q;
