# Customer engagement investigation

The share of website visits where customers are signed in has fallen. Does that mean fewer members are coming back to book classes?

This is the starting point for a fictional fitness subscription service. Anyone can browse the timetable, but only signed-in members can book a class. A campaign promoting the public timetable could bring the share down even if the same members still book just as often.

Before the product team changes the sign-in flow, I want to check what actually changed. Are members visiting less often, are they having trouble signing in, or are we simply getting more visits to the public pages?

## What counts as a signed-in visit?

I'll compare two consecutive four-week periods, each starting on a Monday. I'll count each website session once, in the period when it started (UTC), excluding bots and test traffic. A session that starts on Sunday and ends on Monday stays in the first period if it crosses the boundary.

| Metric | Definition for each period |
| --- | --- |
| Signed-in session share | Sessions with at least one signed-in event divided by all sessions. This includes members who were already signed in when they arrived. |
| Active members | Distinct member IDs observed on signed-in events. |
| Visits per active member | Distinct signed-in session and member ID pairs divided by active members. |
| Sign-in completion rate | Sessions with a sign-in attempt followed by a successful sign-in in the same session, divided by sessions with an attempt. Retrying in the same session doesn't increase the denominator. |
| Booking rate among active members | Active members with at least one confirmed class booking during those sessions divided by active members. |

I'll report the underlying counts alongside each rate. If the denominator is zero, the rate is undefined. Changes in rates will be shown in percentage points.

## How I'll investigate

First I'll check whether the tracking changed. For example, if the site stops recording sign-in successes on one device type, the completion rate could fall without anyone having trouble signing in.

Then I'll split sessions into signed-in and anonymous visits and compare the counts by traffic source and device. For members, I'll check who was active in both periods, who was only active in the first and who was only active in the second. A member I only see in the second period isn't necessarily new.

Finally I'll compare sign-in completion with class bookings. If fewer people complete sign-in, I'd look at the failed attempts first. If the change is mostly in anonymous traffic and booking activity is stable, I wouldn't recommend redesigning sign-in on that evidence.

I can't tell from anonymous visits alone whether an existing member tried to come back. To check that, I'd need evidence beyond the session counts.

## Project status

This is the analysis plan, not a report of findings. The next step is to generate synthetic events and validate the metric definitions in SQL.

The case study is an independent reconstruction inspired by a professional analytics question. The business is fictional. No employer code, customer records or company results are included.
