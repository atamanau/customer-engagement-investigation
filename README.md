# Investigating a decline in website login rate

Telora's website login rate fell from **22.12% in Q1 2025 to 17.17% in Q2**. Marketing wanted to know which paid campaigns promoting the online account had underperformed.

**I'd check Spanish paid search, but I wouldn't cut the programme budget based on the website rate.** Even if that campaign had maintained its Q1 login rate, the website rate would have been only 0.02 percentage points higher in Q2.

The bigger difference was where visits came from. A device promotion and visits starting on the plan and bills pages accounted for a much larger share of Q1 traffic. Applying each group's Q1 login rate to its Q2 share of visits accounts for **4.45 of the 4.95 percentage point drop**. I chose those groups after exploring the data. [Other ways of grouping the visits](analysis/findings.md#does-the-answer-depend-on-how-i-grouped-the-visits) that separate campaign and landing page put the figure between 4.3 and 4.5 points.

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

## Which number should Marketing watch?

The likely self-service campaigns brought in more logged-in visits in Q2, even when I excluded campaigns whose names were ambiguous. If Marketing had used the website rate alone, it would have missed that increase.

I'd keep the website rate as a way to spot changes in traffic. For the programme review, I'd separate [campaign traffic, completed tasks and support demand](analysis/programme-measures.md). We can count a recorded invoice download. We can't tell from the website events whether it saved a call.

The [original request](docs/brief.md) covered campaigns only. The [campaign analysis](analysis/campaigns.md) explains how I identified them. The [wider investigation](analysis/findings.md) covers browser activity, landing pages and why the breakdown isn't a measure of advertising impact. The [other checks](analysis/other-checks.md) cover return visits and measurement.

## Data and reproduction

The [data specification](docs/data-specification.md) and [tracking dictionary](docs/tracking.csv) cover 30 months of website activity across six markets. The full dataset contains 3 million sessions. The smaller demo is for trying out queries and won't reproduce the figures above.

The [query results](analysis/results.md) show each cell of the [SQL notebook](analysis/login_rate.sql) with the rows it returned, so you can check the figures without running anything.

The notebook ran on the full dataset in Databricks SQL. All 13 result sets matched the [local DuckDB run](docs/setup.md), so you can reproduce the analysis without a Databricks account.

The analysis is in the [SQL notebook](analysis/login_rate.sql). The Python stands in for what a company would already have: it generates the fictional website data, runs the notebook locally in DuckDB instead of Databricks, checks the results and draws the charts. The largest part is the simulation of 30 months of web events.

## About this case study

At work I was asked which paid campaigns were behind a fall in a login rate. I widened the question to the other things that can move the rate: who was visiting, where they arrived, how often they came back and whether they were still logged in when they did. That investigation is the starting point for this case study.

Telora, its data and every figure here are fictional and were created for this project. I used AI assistance to write the simulation and the Python around the SQL, run the analysis and draft the write-up. No employer code or customer records are included.
