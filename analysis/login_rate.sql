-- Databricks notebook source
-- Run in the schema containing the three Telora tables. The site uses /account for signed-in content.
-- A page view alone can precede a redirect. Count only explicit status or evidence of loaded content.
CREATE OR REPLACE TEMP VIEW visits AS
WITH ordered AS (
    SELECT session_id, user_id, market, event_timestamp, event_name, authentication_status,
           event_label, page_path,
           row_number() OVER (PARTITION BY session_id ORDER BY event_timestamp) AS event_no,
           CASE WHEN event_name IN ('impression', 'interaction')
                     AND (page_path = '/account' OR page_path LIKE '/account/%')
                THEN 1 ELSE 0 END AS account_content
    FROM web_events
), flags AS (
    SELECT session_id, min(user_id) AS user_id, min(market) AS market,
           min(event_timestamp) AS started,
           max(CASE WHEN authentication_status = 'logged in' OR account_content = 1
                    THEN 1 ELSE 0 END) AS signed_in,
           max(CASE WHEN event_no = 1 THEN authentication_status END) AS arrival,
           max(CASE WHEN event_no = 2 AND account_content = 1 THEN page_path END) AS second_content,
           sum(CASE WHEN event_name = 'page_view' THEN 1 ELSE 0 END) AS page_views,
           max(CASE WHEN event_name = 'interaction' AND event_label = 'sign_out' THEN 1 ELSE 0 END) AS signed_out
    FROM ordered
    GROUP BY session_id
)
SELECT a.session_id, a.session_date, CAST(date_trunc('quarter', a.session_date) AS DATE) AS q,
       f.user_id, f.market, f.started, f.signed_in, f.arrival, f.page_views, f.signed_out,
       CASE WHEN f.arrival = 'logged in'
              OR (f.arrival = 'unknown' AND f.second_content = a.landing_page)
            THEN 1 ELSE 0 END AS arrival_with_evidence,
       a.landing_page, a.medium, a.campaign_id, c.campaign_name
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

-- COMMAND ----------
-- Start with browsers that logged in this quarter. A missing quarter breaks the sequence.
CREATE OR REPLACE TEMP VIEW browser_quarters AS
SELECT user_id, q, year(q)*4 + quarter(q) AS quarter_no, sum(signed_in) AS logins
FROM visits WHERE q >= DATE '2024-10-01'
GROUP BY user_id, q;

-- COMMAND ----------
-- Label each browser that logged in this quarter by whether it also logged in the quarter before.
CREATE OR REPLACE TEMP VIEW current_browsers AS
SELECT b.q, b.user_id, b.logins,
       CASE WHEN p.logins > 0 THEN 'Both quarters' ELSE 'This quarter but not the previous one' END AS activity
FROM browser_quarters b
LEFT JOIN browser_quarters p ON p.user_id = b.user_id AND p.quarter_no = b.quarter_no - 1
WHERE b.q >= DATE '2025-01-01' AND b.logins > 0;

-- COMMAND ----------
-- How many browsers and logged-in sessions fall into each group?
SELECT q, activity, count(*) AS browsers, sum(logins) AS logged_in_sessions
FROM current_browsers GROUP BY q, activity ORDER BY q, activity;

-- COMMAND ----------
-- Reverse the denominator: follow everyone who logged in last quarter, including those who never returned.
WITH outcomes AS (
    SELECT p.q AS starting_quarter,
           CASE WHEN b.logins > 0 THEN 'Logged in again'
                WHEN b.user_id IS NULL THEN 'No visit'
                ELSE 'Visited without logging in' END AS outcome
    FROM browser_quarters p
    LEFT JOIN browser_quarters b ON b.user_id = p.user_id AND b.quarter_no = p.quarter_no + 1
    WHERE p.logins > 0 AND p.q < DATE '2025-04-01'
)
SELECT starting_quarter, outcome, count(*) AS browsers,
       round(100.0*count(*)/sum(count(*)) OVER (PARTITION BY starting_quarter), 2) AS pct
FROM outcomes GROUP BY starting_quarter, outcome ORDER BY starting_quarter, outcome;

-- COMMAND ----------
-- One landing page per browser, not every page viewed or every login.
CREATE OR REPLACE TEMP VIEW entries AS
SELECT t.q, t.user_id, t.landing_page, t.market, t.channel, t.session_date
FROM traffic t JOIN current_browsers b ON b.user_id = t.user_id AND b.q = t.q
WHERE t.signed_in = 1 AND b.activity = 'This quarter but not the previous one'
QUALIFY row_number() OVER (PARTITION BY t.q, t.user_id ORDER BY t.started, t.session_id) = 1;

-- COMMAND ----------
-- Where did browsers that hadn't logged in the previous quarter start their first logged-in visit?
WITH counts AS (
    SELECT landing_page,
           count(CASE WHEN month(q)=1 THEN 1 END) AS q1_browsers,
           count(CASE WHEN month(q)=4 THEN 1 END) AS q2_browsers,
           count(CASE WHEN channel='Orion X' AND month(q)=1 THEN 1 END) AS q1_orion
    FROM entries GROUP BY landing_page
)
SELECT *, q2_browsers - q1_browsers AS change FROM counts ORDER BY change, landing_page;

-- COMMAND ----------
-- Did plan and bill entries change in the same way in every market?
SELECT market, q, count(*) AS browsers,
       count(CASE WHEN landing_page='/account/plan' THEN 1 END) AS plan_entries,
       count(CASE WHEN landing_page='/account/bills' THEN 1 END) AS bill_entries
FROM entries GROUP BY market, q ORDER BY market, q;

-- COMMAND ----------
-- Find the busiest week for plan and bill entries in each market.
WITH weekly AS (
    SELECT market, landing_page, CAST(date_trunc('week', session_date) AS DATE) AS week_start,
           count(*) AS browsers
    FROM entries WHERE landing_page IN ('/account/plan', '/account/bills')
    GROUP BY market, landing_page, date_trunc('week', session_date)
)
SELECT market, landing_page, week_start, browsers
FROM weekly
QUALIFY row_number() OVER (PARTITION BY market, landing_page ORDER BY browsers DESC, week_start) = 1
ORDER BY landing_page, week_start, market;

-- COMMAND ----------
-- A rate based on all visits can move even if the same kinds of visits perform equally well.
-- Disjoint groups: campaign takes precedence over landing page, including redirected page views.
CREATE OR REPLACE TEMP VIEW journey_rates AS
WITH journeys AS (
    SELECT q, signed_in, CASE
        WHEN channel='Orion X' THEN 'Orion X'
        WHEN landing_page='/account/plan' THEN 'Plan'
        WHEN landing_page='/account/bills' THEN 'Bills'
        ELSE 'Remaining visits' END AS journey
    FROM traffic
)
SELECT q, journey, count(*) AS sessions, sum(signed_in) AS logged_in,
       1.0*count(*)/sum(count(*)) OVER (PARTITION BY q) AS share,
       avg(signed_in) AS rate
FROM journeys GROUP BY q, journey;

-- COMMAND ----------
-- Reweight to Q2 traffic using Q1 rates first. A discontinued group needs no assumed Q2 rate.
WITH pairs AS (
    SELECT coalesce(a.journey,b.journey) AS journey, coalesce(a.sessions,0) AS q1_n,
           coalesce(b.sessions,0) AS q2_n, a.rate AS r1, b.rate AS r2,
           coalesce(a.share,0) AS w1, coalesce(b.share,0) AS w2
    FROM (SELECT * FROM journey_rates WHERE q=DATE '2025-01-01') a
    FULL JOIN (SELECT * FROM journey_rates WHERE q=DATE '2025-04-01') b ON a.journey=b.journey
)
SELECT journey, q1_n, q2_n, round(100*r1,2) AS q1_pct, round(100*r2,2) AS q2_pct,
       round(100*(w2-w1)*coalesce(r1,r2),4) AS mix_pp,
       round(100*w2*coalesce(r2-r1,0),4) AS within_pp
FROM pairs ORDER BY journey;

-- COMMAND ----------
-- The four groups were chosen after the campaign and landing page changes had been found.
-- Repeat the split with other groupings to see how much of the answer depends on that choice.
WITH labelled AS (
    SELECT q, signed_in, 'Market' AS split_by, market AS segment FROM traffic
    UNION ALL
    SELECT q, signed_in, 'Medium', medium FROM traffic
    UNION ALL
    SELECT q, signed_in, 'Campaign group', channel FROM traffic
    UNION ALL
    SELECT q, signed_in, 'Landing page', landing_page FROM traffic
    UNION ALL
    SELECT q, signed_in, 'Four groups used above', CASE
        WHEN channel='Orion X' THEN 'Orion X'
        WHEN landing_page='/account/plan' THEN 'Plan'
        WHEN landing_page='/account/bills' THEN 'Bills'
        ELSE 'Remaining visits' END FROM traffic
    UNION ALL
    SELECT q, signed_in, 'Landing page and campaign group', concat(landing_page, ' | ', channel) FROM traffic
    UNION ALL
    SELECT q, signed_in, 'Landing page, campaign group and market',
           concat(landing_page, ' | ', channel, ' | ', market) FROM traffic
), rates AS (
    SELECT split_by, segment, q, avg(signed_in) AS rate,
           1e0*count(*)/sum(count(*)) OVER (PARTITION BY split_by, q) AS share
    FROM labelled GROUP BY split_by, segment, q
), pairs AS (
    SELECT coalesce(a.split_by,b.split_by) AS split_by, a.rate AS r1, b.rate AS r2,
           coalesce(a.share,0) AS w1, coalesce(b.share,0) AS w2
    FROM (SELECT * FROM rates WHERE q=DATE '2025-01-01') a
    FULL JOIN (SELECT * FROM rates WHERE q=DATE '2025-04-01') b
      ON a.split_by=b.split_by AND a.segment=b.segment
)
SELECT split_by, count(*) AS segments,
       round(sum(100*(w2-w1)*coalesce(r1,r2)),2) AS from_mix_pp,
       round(sum(100*w2*coalesce(r2-r1,0)),2) AS from_rates_pp
FROM pairs GROUP BY split_by ORDER BY from_mix_pp DESC, split_by;

-- COMMAND ----------
-- Did a change in measurement or visitor behaviour affect the comparison?
SELECT q, round(100*avg(CASE WHEN page_views=1 THEN 1.0 ELSE 0 END),2) AS single_page_pct,
       round(100*avg(CASE WHEN page_views>1 THEN signed_in END),2) AS multi_page_login_pct,
       round(100*avg(CASE WHEN arrival='unknown' THEN 1.0 ELSE 0 END),2) AS unknown_arrival_pct,
       round(100*sum(signed_out)/sum(signed_in),2) AS logout_per_100_logged_in
FROM traffic GROUP BY q ORDER BY q;

-- COMMAND ----------
-- Use only the first session on a return day, but look for a login in any session on earlier days.
CREATE OR REPLACE TEMP VIEW returns_by_day AS
WITH days AS (
    SELECT user_id, session_date, q, arrival, arrival_with_evidence,
           max(signed_in) OVER (PARTITION BY user_id, session_date) AS signed_today
    FROM visits
    QUALIFY row_number() OVER (PARTITION BY user_id, session_date ORDER BY started, session_id) = 1
), previous AS (
    SELECT *, max(CASE WHEN signed_today=1 THEN session_date END) OVER (
        PARTITION BY user_id ORDER BY session_date ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
    ) AS last_day
    FROM days
)
SELECT q, arrival, arrival_with_evidence, datediff(session_date, last_day) AS gap_days
FROM previous WHERE q >= DATE '2025-01-01' AND last_day IS NOT NULL;

-- COMMAND ----------
-- How often were returning browsers already logged in, by days since their last logged-in day?
WITH grouped AS (
    SELECT *, CASE WHEN gap_days <= 7 THEN '01-07' WHEN gap_days <= 14 THEN '08-14'
                   WHEN gap_days <= 28 THEN '15-28' WHEN gap_days <= 42 THEN '29-42'
                   ELSE '43+' END AS gap
    FROM returns_by_day
)
SELECT gap, q, count(*) AS return_days,
       round(100*avg(CASE WHEN arrival='logged in' THEN 1 ELSE 0 END),2) AS strict_pct,
       round(100*avg(arrival_with_evidence),2) AS expanded_pct,
       round(100*avg(CASE WHEN arrival='unknown' AND arrival_with_evidence=0 THEN 1 ELSE 0 END),2)
           AS unresolved_pct
FROM grouped GROUP BY gap, q ORDER BY gap, q;
