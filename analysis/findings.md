# Why was the login rate higher in Q1?

There were 23,309 fewer logged-in sessions in Q2. Sessions from browsers that hadn't logged in the preceding quarter fell by 23,543. An increase of 234 sessions from browsers logged in during both quarters partly offset that drop.

## Fewer browsers, or fewer visits per browser?

| Logged-in activity | Q1 browsers | Q2 browsers | Q1 logged-in sessions | Q2 logged-in sessions |
| --- | ---: | ---: | ---: | ---: |
| Logged in during both quarters | 7,965 | 8,846 | 13,925 | 14,159 |
| Logged in this quarter but not the previous quarter | 54,757 | 37,052 | 66,700 | 43,157 |
| Total | 62,722 | 45,898 | 80,625 | 57,316 |

Q1 is compared with Q4 2024, and Q2 with Q1 2025. The second row doesn't mean 17,705 customers left. The groups can contain different people, and a person using two browsers can count twice.

The percentage who logged in again fell from 19.21% to 14.10%, even though the count rose. The reason is the denominator. The first comparison starts with 41,459 browsers in Q4 and the second with 62,722 in Q1. I'd check what brought the larger group to the site before treating this as a retention problem.

## Where did those visits start?

For each browser in the second row I took the landing page of its first logged-in session that quarter. This can be the page that prompted a redirect to sign-in. It doesn't mean the visitor saw the account content on arrival.

| Landing page | Q1 | Q2 | Change in browsers |
| --- | ---: | ---: | ---: |
| Device offer | 11,389 | 763 | -10,626 |
| Subscription plan | 8,232 | 2,154 | -6,078 |
| Bills | 3,000 | 880 | -2,120 |
| Roaming | 1,282 | 2,894 | +1,612 |

Of the 11,389 device offer entries in Q1, 10,032 were tagged Orion X. Adding the campaign effect to the landing page effect would count many of the same visits twice.

The busiest week for bills started on 3 March in all six markets. Plan visits peaked at different times, from the week of 20 January in Great Britain to 14 April in the Netherlands. In the Netherlands, plan entries actually rose from 84 to 758. I'd ask the local teams to check those weeks against their customer communications. The web data shows when customers visited, not what prompted them.

## How much of the rate change does that account for?

I went back to **all sessions** for this calculation. Each session belongs to one group. Orion X takes precedence over the landing page, so no visit contributes twice.

| Group | Q1 sessions | Q2 sessions | Q1 login rate | Q2 login rate |
| --- | ---: | ---: | ---: | ---: |
| Orion X | 30,916 | 0 | 44.38% | No visits |
| Plan | 15,661 | 4,160 | 66.91% | 67.33% |
| Bills | 6,229 | 1,469 | 63.01% | 81.14% |
| Remaining visits | 311,715 | 328,189 | 16.84% | 16.25% |

For each group I multiplied its share of Q2 traffic by its Q1 login rate. The sum was **17.67%**, compared with 22.12% in Q1. Orion X had zero weight in Q2, so there was no need to assume a Q2 login rate for it.

![The Q1 rate of 22.12% falls to 17.67% with the Q2 mix of visits. The observed Q2 rate was 17.17%.](login-rate-waterfall.png)

The remaining 0.50 percentage point drop comes from changes in rates within these groups. The largest group contributed a decrease of 0.59 points, partly offset by higher rates for bills and plans. The split depends on the groups and the choice of Q1 as the reference. The remaining visits include several different journeys, so the 0.50 points can't be attributed to sign-in friction.

### Does the answer depend on how I grouped the visits?

It does. I chose the four groups after the browser analysis had pointed to Orion X and to the plan and bills pages. A split built that way tends to favour the explanation that suggested it. So I repeated the calculation with groupings I hadn't designed.

| Visits grouped by | Groups | Change in traffic mix | Change in rates within groups |
| --- | ---: | ---: | ---: |
| Market | 6 | -0.06 | -4.89 |
| Medium | 8 | -0.76 | -4.19 |
| Campaign group | 7 | -2.65 | -2.30 |
| Landing page | 23 | -3.56 | -1.39 |
| Landing page and campaign group | 43 | -4.34 | -0.60 |
| Landing page, campaign group and market | 246 | -4.33 | -0.62 |
| The four groups used above | 4 | -4.45 | -0.50 |

Each row adds up to the 4.95-point drop, allowing for rounding. Grouping by market puts almost all of it under rates. That doesn't mean customers in every market became less likely to log in. The visits that disappeared were spread across the markets, so this grouping can't see them. Whatever a grouping can't separate ends up in the last column.

Once the campaign and the landing page are both separated, the change in mix accounts for 4.3 to 4.5 points. That holds whether I pick the groups by hand or cross every landing page with every campaign group. My four groups sit at the top of that range, so I'd quote "about 4.3 to 4.5 of the 4.95 points" in a review, not 4.45.

No row measures a cause. The split shows that Q2 had fewer of the kinds of visit that usually include a login. It doesn't show that the same visitors would have logged in at the same rate in Q2, or that the promotion caused them to log in.

## What else I checked

Two other explanations didn't hold up. Returning visitors weren't consistently more or less likely to be logged in on arrival, so I found no clear sign that sessions expired sooner. Single-page visits increased, but the login rate also fell among visits with several page views, from 30.44% to 24.27%. The [other checks](other-checks.md) have the details.

The website rate did its job here: it drew attention to an unusual quarter. It doesn't show whether the self-service programme works. The [proposed programme measures](programme-measures.md) separate campaign traffic, completed tasks and support demand.
