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

## Were returning visitors already logged in?

I checked the first visit on each return day, grouped by the time since the browser's last logged-in day. The strict measure requires an explicit logged-in status on arrival. The chart also counts an impression or interaction on the same account page immediately after a page view with unknown status.

![In Q2, more visitors were already logged in after a gap of up to a week, but fewer were logged in after a gap of 15 to 28 days.](return-visits.png)

<details>
<summary>Compare the two ways of measuring login status on arrival</summary>

| Days since last logged-in day | Q1 strict | Q2 strict | Q1 with additional evidence | Q2 with additional evidence |
| --- | ---: | ---: | ---: | ---: |
| 1-7 | 72.65% | 74.69% | 75.35% | 76.84% |
| 8-14 | 64.81% | 63.48% | 66.98% | 65.34% |
| 15-28 | 37.65% | 34.90% | 38.86% | 35.93% |
| 29-42 | 6.74% | 5.90% | 6.89% | 6.09% |
| 43 or more | 0.03% | 0.02% | 0.04% | 0.02% |

</details>

The pattern isn't consistent across intervals. Visitors returning within a week were more often logged in on arrival in Q2. For those returning after 15 to 28 days, the opposite was true. Even with the additional evidence, arrival status was unresolved on 18.37% of Q2 return days in that interval. I'd check the authentication settings before drawing conclusions about session expiry.

Across all visits, unknown arrival status barely changed (19.02% to 19.00%). Single-page visits increased from 31.88% to 33.68%, but even among visits with several page views the login rate fell from 30.44% to 24.27%. The extra single-page visits alone don't explain the drop.

## Is login rate the right measure of self-service?

Someone who arrives already logged in, checks an upgrade offer and leaves counts towards the programme's headline KPI. Someone who downloads an invoice in the app doesn't. Both are good reasons to keep the website rate out of a decision about how much to spend on self-service campaigns.

I'd keep the rate on the website dashboard. It did its job here: it drew attention to an unusual quarter. For a programme review I'd separate three questions.

| Decision | Measure I'd use | What the team would need |
| --- | --- | --- |
| Which campaign needs attention? | Logged-in visits from each campaign, alongside the share of that campaign's visits that were logged in | Marketing confirms the campaign IDs. Show unattributed paid visits separately. Add spend before comparing costs. |
| Did customers complete the advertised task? | For an invoice campaign, visits with a recorded invoice download divided by all visits from that campaign | Product and Analytics agree on the intended task and check whether the download event confirms delivery or just records a click. Opening the bills page isn't enough. |
| Did online service reduce support demand? | Billing enquiries per 1,000 eligible accounts over the same follow-up period in a promoted group and a comparable group without the promotion | Support contact reasons, eligible account counts and a credible comparison. Include app activity when interpreting the result. |

For example, if logged-in visits rose but invoice downloads per campaign visit fell, I'd check where the ad sends customers and whether the download still works. If downloads rose too, I'd still need the support comparison before translating them into calls avoided.

The second and third rows are proposed measures. The current extract can't establish that a customer resolved an issue or avoided a call.
