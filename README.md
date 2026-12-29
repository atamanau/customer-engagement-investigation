# Investigating a Decline in Website Login Rate

Telora's website login rate fell from **22.12% in Q1 2025 to 17.17% in Q2**. Marketing wanted to know which paid campaigns promoting the online account had underperformed.

**I'd check Spanish paid search, but I wouldn't cut the programme budget based on the website rate.** Even if that campaign had maintained its Q1 login rate, the website rate would have been only 0.02 percentage points higher in Q2.

The bigger difference was where visits came from. A device promotion and visits starting on the plan and bills pages accounted for a much larger share of Q1 traffic. Applying each group's Q1 login rate to its Q2 share of visits accounts for **4.45 of the 4.95 percentage point drop**.

![Website login rate fell from 22.12% to 17.17%. The change in traffic mix accounts for 4.45 percentage points and changes within groups for 0.50.](analysis/login-rate-waterfall.png)

## Was Q2 unusually low?

Telora is a fictional European telecommunications provider. The login rate is the share of website sessions in which the visitor was logged in at any point. It includes customers who arrived already signed in.

| Website metric | Q1 2025 | Q2 2025 |
| --- | ---: | ---: |
| Sessions | 364,521 | 333,818 |
| Logged-in sessions | 80,625 | 57,316 |
| Login rate | 22.12% | 17.17% |

Q2 was above every quarter of 2024. What needed explaining was why Q1 was so high.

![Quarterly login rate peaks in Q1 2025. The largest falls in first logged-in visits are on the device offer, plan and bills pages.](analysis/summary.png)

## What I'd change

I'd keep the overall rate on the dashboard, but show logged-in visits from the self-service campaigns separately. Those visits increased in Q2, even when I excluded campaigns whose names were ambiguous. Without spend data, I can't say whether the campaigns became more cost-effective.

The [original request](docs/brief.md) covered campaigns only. The [campaign analysis](analysis/campaigns.md) explains how I identified them. The [wider investigation](analysis/findings.md) covers browser activity, landing pages, return visits and why the breakdown isn't a measure of advertising impact.

## Data and reproduction

The [data specification](docs/data-specification.md) and [tracking dictionary](docs/tracking.csv) cover 30 months of website activity across six markets. The full dataset contains 3 million sessions. The smaller demo is for trying out queries and won't reproduce the figures above.

The [SQL notebook](analysis/login_rate.sql) ran on the full dataset in Databricks SQL. All 12 result sets matched the [local DuckDB run](docs/setup.md), so you can reproduce the analysis without a Databricks account.

## About this case study

This case study is inspired by an investigation I conducted as part of my professional work. The business scenario, implementation, data and results were independently created for this project. No confidential employer or customer information is included.

I used AI assistance to develop the simulation, run the analysis and draft the write-up.
