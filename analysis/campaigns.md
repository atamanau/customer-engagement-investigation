# Did any of the self-service campaigns underperform?

The biggest drop among the likely self-service campaigns was in Spanish paid search. Its login rate fell from 50.58% to 47.35%, on roughly 2,100 sessions in each quarter. Even if the Q1 rate had held in Q2, that's about 68 additional logged-in sessions, or 0.02 percentage points across the website.

I'd check that campaign with Marketing. I wouldn't change the programme on the strength of a 4.95 percentage point drop in the website rate.

## What changed across the site?

Q1 stands out more than Q2. The login rate was between 16.21% and 16.89% throughout 2024. It reached 22.12% in Q1 2025 and fell to 17.17% in Q2. Of the two previous years available, neither had a comparable drop between Q1 and Q2.

The number of browsers with a logged-in session fell from 62,722 to 45,898. Logged-in sessions per such browser fell from 1.285 to 1.249. That makes the number of browsers the more useful starting point for the next part of the investigation. A browser isn't necessarily a unique customer.

## Which campaigns did I include?

I started with names referring to an online account or personal area: Manage online, Mi cuenta and Mon espace. My line, Fai da te and Mijn bundel were less clear, so I checked whether including them changed the conclusion.

| Selection | Q1 sessions | Q2 sessions | Q1 login rate | Q2 login rate |
| --- | ---: | ---: | ---: | ---: |
| Initial list | 12,867 | 13,239 | 52.36% | 51.70% |
| Including the less certain names | 22,484 | 23,373 | 51.28% | 50.76% |

Both groups had a slightly lower login rate but brought in more logged-in sessions. The wider group contributed 0.39 percentage points more to the website rate in Q2. That's logged-in sessions attributed to the group divided by **all** website sessions in each quarter.

The campaign list still needs confirmation. Paid traffic without a campaign ID is reported separately. We don't have targets or spend, so a lower rate flags a campaign for review but doesn't establish that it missed its target or became less cost-effective.

## What about other campaigns?

Orion X accounted for 30,916 sessions in Q1, with a login rate of 44.38%. There were no sessions attributed to it in Q2. That doesn't establish when advertising stopped.

Excluding Orion X from both the numerator and denominator brings the Q1 rate down to 20.06%. The gap narrows to 2.89 percentage points. This isn't an estimate of what would have happened without the campaign. Some of those visitors might have come to the site anyway.

The [SQL notebook](login_rate.sql) also reports each group's contribution to the overall rate. Orion X contributed 3.76 percentage points in Q1. Removing those visits changes the denominator too, which is why the gap narrows by less than 3.76 points. The two figures shouldn't be added together.

## Reproduce the comparison

After [generating the full dataset](../docs/setup.md), run `.\.venv\Scripts\python.exe .\analysis\run.py` from the repository root. The local runner uses DuckDB to execute the SQL cells in order. The dashboard figures and the results here use the full dataset, not the demo.
