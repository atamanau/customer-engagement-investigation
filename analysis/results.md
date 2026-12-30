# Query results

Each cell of the [SQL notebook](login_rate.sql) with the rows it returned for the full dataset (3 million sessions, default seed). The [local runner](run.py) writes this file with `--results`, so it can be regenerated and compared. The same queries returned the same rows in Databricks SQL. Quarters are shown by their first day.

## 1. Run in the schema containing the three Telora tables. The site uses /account for signed-in content.

```sql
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
```

## 2. Was Q2 unusually low, or was Q1 unusually high?

```sql
-- Was Q2 unusually low, or was Q1 unusually high?
SELECT q, count(*) AS sessions, sum(signed_in) AS logged_in_sessions,
       round(100.0 * avg(signed_in), 3) AS login_pct,
       count(DISTINCT CASE WHEN signed_in = 1 THEN user_id END) AS logged_in_browsers,
       round(sum(signed_in) * 1.0 / nullif(count(DISTINCT CASE WHEN signed_in = 1 THEN user_id END), 0), 3)
           AS visits_per_logged_in_browser
FROM visits
GROUP BY q ORDER BY q;
```

| q | sessions | logged_in_sessions | login_pct | logged_in_browsers | visits_per_logged_in_browser |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023-01-01 | 250123 | 32657 | 13.056 | 27752 | 1.177 |
| 2023-04-01 | 260300 | 33873 | 13.013 | 28612 | 1.184 |
| 2023-07-01 | 269460 | 35342 | 13.116 | 29726 | 1.189 |
| 2023-10-01 | 290720 | 46239 | 15.905 | 38362 | 1.205 |
| 2024-01-01 | 296512 | 50081 | 16.89 | 41032 | 1.221 |
| 2024-04-01 | 305256 | 50339 | 16.491 | 41001 | 1.228 |
| 2024-07-01 | 317104 | 52910 | 16.685 | 42797 | 1.236 |
| 2024-10-01 | 312186 | 50602 | 16.209 | 41459 | 1.221 |
| 2025-01-01 | 364521 | 80625 | 22.118 | 62722 | 1.285 |
| 2025-04-01 | 333818 | 57316 | 17.17 | 45898 | 1.249 |

## 3. Names suggest a purpose, but Marketing hasn't confirmed the campaign list.

```sql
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
```

## 4. Compare the shortlist with a wider definition and check individual campaigns.

```sql
-- Compare the shortlist with a wider definition and check individual campaigns.
SELECT coalesce(campaign_name, 'All candidates') AS campaign,
       count(CASE WHEN q = DATE '2025-01-01' THEN 1 END) AS q1_n,
       count(CASE WHEN q = DATE '2025-04-01' THEN 1 END) AS q2_n,
       round(100.0 * avg(CASE WHEN q = DATE '2025-01-01' THEN signed_in END), 2) AS q1_pct,
       round(100.0 * avg(CASE WHEN q = DATE '2025-04-01' THEN signed_in END), 2) AS q2_pct
FROM traffic WHERE channel IN ('Account candidates','Ambiguous candidates')
GROUP BY GROUPING SETS ((campaign_id, campaign_name), ())
ORDER BY campaign;
```

| campaign | q1_n | q2_n | q1_pct | q2_pct |
| --- | ---: | ---: | ---: | ---: |
| All candidates | 22484 | 23373 | 51.28 | 50.76 |
| ES-Mi cuenta-google | 2072 | 2097 | 50.58 | 47.35 |
| Fai da te | IT | paid_social | 1110 | 1233 | 45.23 | 44.93 |
| GB-Manage online-instagram | 2044 | 2215 | 53.86 | 54.22 |
| Manage online | GB | cpc | 3333 | 3418 | 55.69 | 54.59 |
| Mon espace | FR | paid_social | 1603 | 1644 | 49.22 | 50.67 |
| My line | DE | paid_social | 1810 | 2006 | 52.38 | 52.19 |
| de_cpc_my line | 2900 | 2944 | 53 | 52.14 |
| es_paid_social_mi cuenta | 1310 | 1402 | 50.99 | 50.07 |
| fr_cpc_mon espace | 2505 | 2463 | 50.9 | 50.75 |
| it_cpc_fai da te | 1694 | 1878 | 47.82 | 47.82 |
| nl_cpc_mijn bundel | 1288 | 1277 | 47.36 | 46.67 |
| nl_paid_social_mijn bundel | 815 | 796 | 47.24 | 48.99 |

## 5. Contributions sum to the overall change. A missing campaign has zero contribution, not a zero login rate.

```sql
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
```

| channel | q1_n | q2_n | q1_pct | q2_pct | change_pp |
| --- | ---: | ---: | ---: | ---: | ---: |
| Orion X | 30916 | 0 | 44.38 |  | -3.764 |
| Other arrivals | 229071 | 221988 | 17.78 | 14.29 | -1.671 |
| Email | 4482 | 604 | 63.3 | 54.3 | -0.68 |
| Paid without ID | 5862 | 5032 | 27.99 | 21.4 | -0.128 |
| Ambiguous candidates | 9617 | 10134 | 49.83 | 49.54 | 0.189 |
| Account candidates | 12867 | 13239 | 52.36 | 51.7 | 0.202 |
| Other paid | 71706 | 82821 | 14.18 | 14.88 | 0.902 |

## 6. Sensitivity check: exclude tagged Orion X visits from both numerator and denominator.

```sql
-- Sensitivity check: exclude tagged Orion X visits from both numerator and denominator.
SELECT q, count(*) AS sessions, round(100.0*avg(signed_in), 3) AS login_pct
FROM traffic WHERE channel <> 'Orion X' GROUP BY q ORDER BY q;
```

| q | sessions | login_pct |
| --- | ---: | ---: |
| 2025-01-01 | 333605 | 20.055 |
| 2025-04-01 | 333818 | 17.17 |

## 7. Start with browsers that logged in this quarter. A missing quarter breaks the sequence.

```sql
-- Start with browsers that logged in this quarter. A missing quarter breaks the sequence.
CREATE OR REPLACE TEMP VIEW browser_quarters AS
SELECT user_id, q, year(q)*4 + quarter(q) AS quarter_no, sum(signed_in) AS logins
FROM visits WHERE q >= DATE '2024-10-01'
GROUP BY user_id, q;
```

## 8. Label each browser that logged in this quarter by whether it also logged in the quarter before.

```sql
-- Label each browser that logged in this quarter by whether it also logged in the quarter before.
CREATE OR REPLACE TEMP VIEW current_browsers AS
SELECT b.q, b.user_id, b.logins,
       CASE WHEN p.logins > 0 THEN 'Both quarters' ELSE 'This quarter but not the previous one' END AS activity
FROM browser_quarters b
LEFT JOIN browser_quarters p ON p.user_id = b.user_id AND p.quarter_no = b.quarter_no - 1
WHERE b.q >= DATE '2025-01-01' AND b.logins > 0;
```

## 9. How many browsers and logged-in sessions fall into each group?

```sql
-- How many browsers and logged-in sessions fall into each group?
SELECT q, activity, count(*) AS browsers, sum(logins) AS logged_in_sessions
FROM current_browsers GROUP BY q, activity ORDER BY q, activity;
```

| q | activity | browsers | logged_in_sessions |
| --- | --- | ---: | ---: |
| 2025-01-01 | Both quarters | 7965 | 13925 |
| 2025-01-01 | This quarter but not the previous one | 54757 | 66700 |
| 2025-04-01 | Both quarters | 8846 | 14159 |
| 2025-04-01 | This quarter but not the previous one | 37052 | 43157 |

## 10. Reverse the denominator: follow everyone who logged in last quarter, including those who never returned.

```sql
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
```

| starting_quarter | outcome | browsers | pct |
| --- | --- | ---: | ---: |
| 2024-10-01 | Logged in again | 7965 | 19.21 |
| 2024-10-01 | No visit | 23370 | 56.37 |
| 2024-10-01 | Visited without logging in | 10124 | 24.42 |
| 2025-01-01 | Logged in again | 8846 | 14.1 |
| 2025-01-01 | No visit | 37415 | 59.65 |
| 2025-01-01 | Visited without logging in | 16461 | 26.24 |

## 11. One landing page per browser, not every page viewed or every login.

```sql
-- One landing page per browser, not every page viewed or every login.
CREATE OR REPLACE TEMP VIEW entries AS
SELECT t.q, t.user_id, t.landing_page, t.market, t.channel, t.session_date
FROM traffic t JOIN current_browsers b ON b.user_id = t.user_id AND b.q = t.q
WHERE t.signed_in = 1 AND b.activity = 'This quarter but not the previous one'
QUALIFY row_number() OVER (PARTITION BY t.q, t.user_id ORDER BY t.started, t.session_id) = 1;
```

## 12. Where did browsers that hadn't logged in the previous quarter start their first logged-in visit?

```sql
-- Where did browsers that hadn't logged in the previous quarter start their first logged-in visit?
WITH counts AS (
    SELECT landing_page,
           count(CASE WHEN month(q)=1 THEN 1 END) AS q1_browsers,
           count(CASE WHEN month(q)=4 THEN 1 END) AS q2_browsers,
           count(CASE WHEN channel='Orion X' AND month(q)=1 THEN 1 END) AS q1_orion
    FROM entries GROUP BY landing_page
)
SELECT *, q2_browsers - q1_browsers AS change FROM counts ORDER BY change, landing_page;
```

| landing_page | q1_browsers | q2_browsers | q1_orion | change |
| --- | ---: | ---: | ---: | ---: |
| /devices/offer | 11389 | 763 | 10032 | -10626 |
| /account/plan | 8232 | 2154 | 0 | -6078 |
| /account/bills | 3000 | 880 | 0 | -2120 |
| /mobile | 1850 | 1747 | 0 | -103 |
| /account/offers | 982 | 890 | 0 | -92 |
| /account | 962 | 872 | 0 | -90 |
| /account/upgrade | 933 | 847 | 0 | -86 |
| /account/rewards | 938 | 855 | 0 | -83 |
| /prepaid | 772 | 689 | 0 | -83 |
| /account/profile | 971 | 902 | 0 | -69 |
| /account/renewal | 952 | 887 | 0 | -65 |
| /account/add-ons | 938 | 878 | 0 | -60 |
| /broadband | 1740 | 1703 | 0 | -37 |
| /coverage | 766 | 731 | 0 | -35 |
| /support | 764 | 739 | 0 | -25 |
| /stores | 745 | 724 | 0 | -21 |
| /devices | 744 | 743 | 0 | -1 |
| /sign-in | 9362 | 9376 | 0 | 14 |
| /account/usage | 954 | 986 | 0 | 32 |
| /account/payments | 849 | 895 | 0 | 46 |
| / | 1249 | 1347 | 0 | 98 |
| /offers | 4383 | 4550 | 0 | 167 |
| /roaming | 1282 | 2894 | 0 | 1612 |

## 13. Did plan and bill entries change in the same way in every market?

```sql
-- Did plan and bill entries change in the same way in every market?
SELECT market, q, count(*) AS browsers,
       count(CASE WHEN landing_page='/account/plan' THEN 1 END) AS plan_entries,
       count(CASE WHEN landing_page='/account/bills' THEN 1 END) AS bill_entries
FROM entries GROUP BY market, q ORDER BY market, q;
```

| market | q | browsers | plan_entries | bill_entries |
| --- | --- | ---: | ---: | ---: |
| DE | 2025-01-01 | 12190 | 2082 | 685 |
| DE | 2025-04-01 | 7795 | 193 | 202 |
| ES | 2025-01-01 | 8277 | 1426 | 433 |
| ES | 2025-04-01 | 5343 | 143 | 137 |
| FR | 2025-01-01 | 9918 | 1594 | 527 |
| FR | 2025-04-01 | 6452 | 177 | 164 |
| GB | 2025-01-01 | 14177 | 2470 | 737 |
| GB | 2025-04-01 | 8904 | 219 | 189 |
| IT | 2025-01-01 | 6199 | 576 | 360 |
| IT | 2025-04-01 | 4917 | 664 | 113 |
| NL | 2025-01-01 | 3996 | 84 | 258 |
| NL | 2025-04-01 | 3641 | 758 | 75 |

## 14. Find the busiest week for plan and bill entries in each market.

```sql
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
```

| market | landing_page | week_start | browsers |
| --- | --- | --- | ---: |
| DE | /account/bills | 2025-03-03 | 289 |
| ES | /account/bills | 2025-03-03 | 169 |
| FR | /account/bills | 2025-03-03 | 203 |
| GB | /account/bills | 2025-03-03 | 324 |
| IT | /account/bills | 2025-03-03 | 164 |
| NL | /account/bills | 2025-03-03 | 114 |
| GB | /account/plan | 2025-01-20 | 978 |
| DE | /account/plan | 2025-02-10 | 791 |
| FR | /account/plan | 2025-02-24 | 596 |
| ES | /account/plan | 2025-03-17 | 548 |
| IT | /account/plan | 2025-03-31 | 443 |
| NL | /account/plan | 2025-04-14 | 306 |

## 15. A rate based on all visits can move even if the same kinds of visits perform equally well.

```sql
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
```

## 16. Reweight to Q2 traffic using Q1 rates first. A discontinued group needs no assumed Q2 rate.

```sql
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
```

| journey | q1_n | q2_n | q1_pct | q2_pct | mix_pp | within_pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bills | 6229 | 1469 | 63.01 | 81.14 | -0.7995 | 0.0798 |
| Orion X | 30916 | 0 | 44.38 |  | -3.7636 | 0 |
| Plan | 15661 | 4160 | 66.91 | 67.33 | -2.0407 | 0.0053 |
| Remaining visits | 311715 | 328189 | 16.84 | 16.25 | 2.156 | -0.5856 |

## 17. The four groups were chosen after the campaign and landing page changes had been found.

```sql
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
```

| split_by | segments | from_mix_pp | from_rates_pp |
| --- | ---: | ---: | ---: |
| Market | 6 | -0.06 | -4.89 |
| Medium | 8 | -0.76 | -4.19 |
| Campaign group | 7 | -2.65 | -2.3 |
| Landing page | 23 | -3.56 | -1.39 |
| Landing page, campaign group and market | 246 | -4.33 | -0.62 |
| Landing page and campaign group | 43 | -4.34 | -0.6 |
| Four groups used above | 4 | -4.45 | -0.5 |

## 18. Did a change in measurement or visitor behaviour affect the comparison?

```sql
-- Did a change in measurement or visitor behaviour affect the comparison?
SELECT q, round(100*avg(CASE WHEN page_views=1 THEN 1.0 ELSE 0 END),2) AS single_page_pct,
       round(100*avg(CASE WHEN page_views>1 THEN signed_in END),2) AS multi_page_login_pct,
       round(100*avg(CASE WHEN arrival='unknown' THEN 1.0 ELSE 0 END),2) AS unknown_arrival_pct,
       round(100*sum(signed_out)/sum(signed_in),2) AS logout_per_100_logged_in
FROM traffic GROUP BY q ORDER BY q;
```

| q | single_page_pct | multi_page_login_pct | unknown_arrival_pct | logout_per_100_logged_in |
| --- | ---: | ---: | ---: | ---: |
| 2025-01-01 | 31.88 | 30.44 | 19.02 | 4.54 |
| 2025-04-01 | 33.68 | 24.27 | 19 | 4.49 |

## 19. Use only the first session on a return day, but look for a login in any session on earlier days.

```sql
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
```

## 20. How often were returning browsers already logged in, by days since their last logged-in day?

```sql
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
```

| gap | q | return_days | strict_pct | expanded_pct | unresolved_pct |
| --- | --- | ---: | ---: | ---: | ---: |
| 01-07 | 2025-01-01 | 7078 | 72.65 | 75.35 | 16.7 |
| 01-07 | 2025-04-01 | 4409 | 74.69 | 76.84 | 15.85 |
| 08-14 | 2025-01-01 | 5675 | 64.81 | 66.98 | 16.9 |
| 08-14 | 2025-04-01 | 3981 | 63.48 | 65.34 | 16.23 |
| 15-28 | 2025-01-01 | 8616 | 37.65 | 38.86 | 17.47 |
| 15-28 | 2025-04-01 | 7103 | 34.9 | 35.93 | 18.37 |
| 29-42 | 2025-01-01 | 6473 | 6.74 | 6.89 | 19.08 |
| 29-42 | 2025-04-01 | 7082 | 5.9 | 6.09 | 18.55 |
| 43+ | 2025-01-01 | 109676 | 0.03 | 0.04 | 18.96 |
| 43+ | 2025-04-01 | 113140 | 0.02 | 0.02 | 19.12 |
