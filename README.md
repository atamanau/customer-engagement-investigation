# Investigating a Decline in Website Login Rate

At Telora, a fictional European telecommunications provider, the share of website sessions in which a visitor was logged in fell from **22.12% in Q1 2025 to 17.17% in Q2**. The team promoting online self-service wanted to know whether any of its paid campaigns were underperforming.

| Website metric | Q1 2025 | Q2 2025 |
| --- | ---: | ---: |
| Sessions | 364,521 | 333,818 |
| Logged-in sessions | 80,625 | 57,316 |
| Login rate | 22.12% | 17.17% |

The login rate fell by 4.95 percentage points. It includes visits where customers were already logged in, so the decline alone tells us little about how often sign-in attempts succeeded.

## What needs investigating

Telora encourages customers to manage their subscriptions online instead of calling support. Before recommending changes to the campaigns, I want to establish how much of the decline comes from changes in where visitors came from and how much comes from changes in their behaviour once on the site.

The [investigation brief](docs/brief.md) sets out the question from Marketing. The [campaign analysis](analysis/campaigns.md) checks individual campaigns and how much they contributed to the website login rate.

## Data and reproduction

The [data specification](docs/data-specification.md) and [tracking dictionary](docs/tracking.csv) cover 30 months of website activity across six markets. The full dataset contains 3 million sessions. The smaller demo is for trying out queries and won't reproduce the figures above.

To generate and check the data locally, follow the [setup instructions](docs/setup.md). No Databricks account is needed for this step. To investigate independently, leave the simulation code and notes until after you've written down your conclusions.

## About this case study

This case study is inspired by an investigation I conducted as part of my professional work. The business scenario, implementation, data and results were independently created for this project. No confidential employer or customer information is included.
