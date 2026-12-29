# Investigating a Decline in Website Login Rate

At Telora, a fictional European telecommunications provider, the share of website sessions in which a visitor was logged in fell from **22.12% in Q1 2025 to 17.17% in Q2**. The team promoting online self-service wanted to know whether any of its paid campaigns were underperforming.

| Website metric | Q1 2025 | Q2 2025 |
| --- | ---: | ---: |
| Sessions | 364,521 | 333,818 |
| Logged-in sessions | 80,625 | 57,316 |
| Login rate | 22.12% | 17.17% |

**I wouldn't cut the self-service campaign budget based on this drop.** The campaigns most likely to belong to the programme brought in more logged-in visits in Q2. The largest individual decline, in Spanish paid search, amounted to about 0.02 percentage points of the site rate at Q2 traffic levels.

![Quarterly login rate peaks in Q1 2025. The largest falls in first logged-in visits are on the device offer, plan and bills pages.](analysis/summary.png)

## What changed?

Q2 was above every quarter of 2024. What needed explaining was why Q1 was so high.

The [original request](docs/brief.md) focused on paid campaigns. I also looked at where visits started. A device promotion and visits starting on the plan and bills pages made up a much larger share of Q1 traffic. Visitors on these journeys were more likely to be logged in than visitors elsewhere on the site.

Applying Q1 login rates to the Q2 mix of visits brings the rate down from 22.12% to 17.67%. That accounts for **4.45 of the 4.95 percentage point decline** in this breakdown. It doesn't tell us what those visitors would have done without the promotion.

The [campaign analysis](analysis/campaigns.md) explains how I identified likely campaigns without a list from Marketing. The [customer journey analysis](analysis/findings.md) covers the remaining difference, return visits and what I'd change in the dashboard.

## Data and reproduction

The [data specification](docs/data-specification.md) and [tracking dictionary](docs/tracking.csv) cover 30 months of website activity across six markets. The full dataset contains 3 million sessions. The smaller demo is for trying out queries and won't reproduce the figures above.

The [setup instructions](docs/setup.md) cover data generation, validation and running the [SQL notebook](analysis/login_rate.sql) locally with DuckDB. The analysis uses synthetic events rather than information about how the simulation works.

## About this case study

This case study is inspired by an investigation I conducted as part of my professional work. The business scenario, implementation, data and results were independently created for this project. No confidential employer or customer information is included.

I used AI assistance to develop the simulation, run the analysis and draft the write-up.
