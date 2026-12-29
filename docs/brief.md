# Investigating a Decline in Website Login Rate

Telora's website login rate fell from 22.12% in Q1 2025 to 17.17% in Q2. That's a decrease of 4.95 percentage points. The rate is the share of sessions in which the visitor was logged in at some point, including visits where they arrived already signed in.

Telora is a fictional European mobile and broadband provider. Since October 2023, Telora has run paid campaigns as part of its Digital Self-Service Programme. The campaigns encourage customers to manage their subscriptions online instead of visiting a store or calling support.

## Request from the product team, July 2025

> Hi Anton,
>
> I was discussing the drop in login rate from Q1 to Q2 with our colleagues in Performance Marketing. We've generally seen higher login rates since the Digital Self-Service Programme started.
>
> Could you please check which of the paid campaigns promoting the online account underperformed in Q2?

## Investigation context

The request came from the Product Owner responsible for the customer account area. I didn't work directly with the marketing team running the campaigns, and the request didn't include any campaign names.

I thought it would be quicker to check the campaign names in the web analytics data first than to ask the Product Owner to get a list from Marketing. I'd still need to confirm any ambiguous campaigns with Marketing if including or excluding them changed the conclusion.

The Product Owner and Performance Marketing only asked about campaign performance. I decided to investigate other possible explanations for the drop as well.

## Available data

Use the full dataset for the investigation. The demo is a separate, smaller simulation for trying out queries. Don't combine them or use the demo figures to reconcile the full dataset.

Each dataset contains website events, session acquisition details, campaign metadata and a dashboard reference. The reference contains monthly and quarterly rows. The rate is stored as a fraction. Use the quarterly counts directly rather than averaging monthly percentages.

The website data doesn't cover the mobile app, calls to customer support or advertising spend. A change in the website login rate alone can't establish whether the programme reduced support enquiries.

All records and results are synthetic. The question is inspired by professional analytics work. No employer data or code is included.
