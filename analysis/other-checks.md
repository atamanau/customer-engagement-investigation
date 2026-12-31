# Checks that didn't explain the drop

The [findings](findings.md) attribute most of the fall in login rate to a change in the mix of visits. Before settling on that, I checked whether returning visitors were being logged out sooner and whether a change in measurement could explain it.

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
