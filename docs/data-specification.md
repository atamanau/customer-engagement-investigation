# Investigating a Decline in Website Login Rate

Telora | Website data and measurement rules

The first check is to recalculate the dashboard's login rate from the event data. A sign-in click alone doesn't count as a login, and a visit can count without a click if the visitor is already signed in.

The specification below defines what the analyst can observe. It doesn't specify how often anything happens or what changes between quarters.

## Scope

- Website only, including the public site and the signed-in customer area. No app, customer database, ad platform or identity provider data.
- Markets: GB, DE, FR, ES, IT and NL. A market identifies the site visited, not the visitor's country of residence.
- Sessions started between 1 January 2023 and 30 June 2025, inclusive (UTC). The main comparison is Q1 vs Q2 2025. Q4 2024 provides the previous-quarter login history for the Q1 user groups.
- The self-service programme started in October 2023. This date alone doesn't establish the effect of the programme.
- Two separate Parquet datasets with the same schema: 500,000 sessions for the demo and 3,000,000 for the full investigation. Don't combine them. Use the full dataset for the final report.

## What the analyst receives

Three tables, the [tracking dictionary](tracking.csv) and a separate dashboard reference with monthly and quarterly totals for each scale. The reference contains the period, total sessions, logged-in sessions and the rate calculated from those counts. It provides a baseline for checking the calculations, not an explanation for the change.

All fields are required unless marked nullable. STRING means a UTF-8 string. Dates and timestamps use UTC. Missing values are nulls, not empty strings or the text "NULL".

### web_events

One row per recorded website event. Session IDs are unique across the site, not just within a browser. Event timestamps have microsecond precision and are strictly increasing within each session. The pair `(session_id, event_timestamp)` identifies a row. Don't rely on Parquet row order.

| Field | Type | Definition |
| --- | --- | --- |
| event_date | DATE | Calendar date of the event, not necessarily the session start date. |
| event_timestamp | TIMESTAMP | Time the event occurred. |
| event_name | STRING | `page_view`, `impression` or `interaction`. |
| user_id | STRING | Synthetic browser identifier, stable across visits until reset. Not an account ID. |
| session_id | STRING | Synthetic session identifier shared with session_acquisition. |
| market | STRING | Two-letter site market. |
| device_category | STRING | `desktop`, `mobile` or `tablet`. |
| page_path | STRING | Path without host, query string, language prefix or personal identifiers. |
| page_category | STRING | Functional area as defined in the tracking dictionary. |
| authentication_status | STRING | `logged in`, `logged out` or `unknown` at the time of the event. Unknown is not evidence of being signed out. |
| event_category | STRING, nullable | Legacy grouping for impressions and interactions. |
| event_action | STRING, nullable | Action or impression recorded within that group. |
| event_label | STRING, nullable | Specific control or item. Required except on page views and the support search event. |

Each session starts with a page view and has one browser ID, market and device category. A gap of 30 minutes or more starts a new session. Midnight alone does not. The data includes all events from sessions that started within the reporting period, even if they ended after the cutoff. The simulation does not generate bot or internal test traffic, so there is no traffic flag or filter for it.

### session_acquisition

One row per session, including direct visits. Attribution describes how the visitor arrived for that session. Direct visits do not inherit a campaign from an earlier session.

| Field | Type | Definition |
| --- | --- | --- |
| session_id | STRING | Primary key. Every session has events and exactly one acquisition row. |
| session_date | DATE | UTC date of the first event. Use this for reporting periods. |
| source | STRING | Recorded origin, for example `google`, `newsletter`, `(direct)` or `(unknown)`. |
| medium | STRING | `organic`, `cpc`, `paid_social`, `email`, `referral`, `social`, `(none)` or `(unknown)`. |
| campaign_id | STRING, nullable | Recorded campaign identifier. Null for untagged or unattributed traffic. |
| landing_page | STRING | Path of the first page view, even if the visitor signs in later. |

Direct visits are recorded as `(direct)` / `(none)`. Missing acquisition information is recorded as `(unknown)` / `(unknown)`. A paid visit can have a known medium but no campaign ID. These sessions still count towards total sessions.

### campaigns

One row per campaign ID. A campaign running in several markets has a separate ID for each market. Names aren't unique. Only non-null campaign IDs link to this table, and the campaign market must match the session market.

| Field | Type | Definition |
| --- | --- | --- |
| campaign_id | STRING | Opaque primary key. Doesn't encode campaign purpose. |
| campaign_name | STRING | Name as recorded by the marketing team. |
| market | STRING | Target site market. |
| platform | STRING | `google_ads`, `meta_ads` or `email`. |

Names usually contain a market, an initiative or offer, and a channel or creative description. The order, case and separators can vary. Examples of the format, not a campaign list: `GB_search_manage-online` and `Mon espace | FR | social`. Neither the objective nor a ready-made programme classification is supplied. Keep ambiguous names unclassified and document any assumptions. First and last observed visits aren't confirmed advertising dates.

## How website events are recorded

The [tracking dictionary](tracking.csv) lists the events available on each page. `access` describes the page content, not the visitor's status. Anyone can see `public` content. Content marked `logged in` requires authentication.

- `page_view` is recorded before the site checks whether the visitor can access the page. If a signed-out visitor opens `/account/bills`, the data shows a page view for `/account/bills` followed by one for `/sign-in`. The landing page is `/account/bills`, but no impressions or interactions are recorded there because the bill content never loads. The three legacy parameters are null on page views.
- `impression` is recorded the first time a tracked item becomes visible on a page view. Scrolling away and back doesn't record another impression for the same item, but a new page view can. These are website impressions, not advertising platform impressions.
- `interaction` records an action such as a click or download. A sign-in click records intent only. The authentication service is outside the measured website.

Impressions and interactions have a category, action and label. The exception is the support search interaction on `/support`, where the label is null because the search text isn't collected. If a visitor signs in and returns to the requested page, the site records a new page view. Impressions and interactions can then appear as the content becomes visible or the visitor uses it.

A page view can have no impressions or several. If a visitor sees the bill summary on `/account` but leaves before scrolling to the personalised offer, only the bill summary impression is recorded. The same offer can appear on more than one page, so page path, category and label together identify the placement.

## Metric definitions

Build one row per session before joining campaign data or calculating rates. For events sharing a timestamp across different sessions, use session ID as a deterministic tie-breaker.

| Measure | Rule |
| --- | --- |
| Logged-in session | At least one event reports `authentication_status = 'logged in'` on any page, or an `impression` or `interaction` fires on a page with `access = 'logged in'`. A page path alone never qualifies. Count the session once, even if the visitor later signs out. |
| Login rate | Logged-in sessions divided by all eligible sessions. Use counts for the entire period, not an average of monthly rates. Report rate changes in percentage points. |
| Users and logged-in users | Distinct browser IDs in all sessions and in logged-in sessions respectively. Recalculate for each reporting slice. Don't sum distinct counts across markets or months. |
| Authenticated visit frequency | Logged-in sessions divided by logged-in users in the same period. |
| Campaign traffic share | Sessions attributed to the campaign divided by all eligible sessions in the same scope. |
| Campaign login rate | Logged-in sessions attributed to the campaign divided by all sessions attributed to it. A campaign with no visits has no observed login rate, not a zero rate. |
| Contribution to overall rate | Logged-in sessions from a traffic group divided by all eligible sessions. Compare the two periods in percentage points. Include unattributed traffic. This is an accounting breakdown, not a causal estimate. |

Return null for a zero denominator. Calculate before rounding. A contribution can be zero when a group has no traffic and the site has traffic.

### Quarterly behaviour

Use `user_id` across the website and compare adjacent calendar quarters. Leave the first observed quarter unclassified because there is no lookback.

**Who logged in this quarter?** Start with users who had at least one logged-in session this quarter.

| Logged in during the immediately preceding quarter | Classification |
| --- | --- |
| Yes | Logged in during both quarters |
| No, including no visits | Logged in this quarter but not the previous quarter |

These labels describe consecutive-quarter activity, not visit frequency. A user who logged in weekly in Q1, skipped Q2 and logged in again in Q3 is outside the Q2 split. In Q3 they fall into the second group because they didn't log in during Q2.

**What happened to last quarter's logged-in users?** Start with everyone who had at least one logged-in session last quarter. Assign each user one outcome for the current quarter: logged in again, visited without logging in, or did not visit. Only the first group appears in the current quarter's logged-in population.

For the entry-point analysis, select users who logged in this quarter but not the previous quarter. Take the landing page and acquisition details from each user's first logged-in session this quarter. This is not necessarily the page where authentication was first recorded. Keep this group together regardless of earlier login history.

### Was the visitor already signed in?

Keep this separate from the login rate. For returning browsers with a previously observed logged-in day, measure days since the most recent earlier logged-in UTC date. Use the first visit of each return day. Don't count another session on the same day as a new return day.

For the strict measure, count only a first page view that explicitly reports `logged in`. For an unknown first status, test a second definition allowing an impression or interaction on that same logged-in page as the next event, without an intervening redirect, sign-in click or new page view. Don't infer arrival status from the URL or a later successful login. Report unresolved cases separately and show how much the estimate changes. Neither definition proves how long a cookie lasts.

## Checks before analysis

- Verify the session count for each scale, all 30 reporting months, valid keys, allowed values and complete joins. Joining acquisition and campaign attributes must not multiply or drop sessions.
- Reconcile the dashboard reference monthly and quarterly. Check a cross-quarter session and a visitor who signs out. A redirect followed by a sign-in click alone must not qualify. An impression on a logged-in page with unknown status must qualify, but the same event on a public page must not.
- Reconcile both quarterly cohort totals using distinct browser IDs across the website.
- Sum the contributions of mutually exclusive traffic groups to the site login rate. Don't add overlapping explanations from pages, markets and campaigns.
- Confirm that neither the analyst tables nor the reference contain simulator-only attributes. Keep the generator, parameter choices and explanation of the simulated outcome separate until the investigation is written up.

These checks establish whether the data is internally consistent. They don't explain the change in login rate.
