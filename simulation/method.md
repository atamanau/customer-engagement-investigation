# Simulation notes - read after the investigation

Follow the [setup instructions](../docs/setup.md) for the standard datasets. To generate a second copy without replacing existing data, run these commands from the repository root:

```powershell
& '.\.venv\Scripts\python.exe' '.\simulation\generate.py' demo --output '.\data\repeat-demo'
& '.\.venv\Scripts\python.exe' '.\simulation\generate.py' full --output '.\data\repeat-full'
```

Use `--seed` to change the default seed (71359). The validator reads the standard directories, not custom output paths.

## Underlying assumptions

The generator draws fixed totals across market-days, weighting baseline market size, growth, weekday patterns, daily noise and activity windows. It samples arrival purposes within those days. Volumes are conditional on the selected dataset size, not forecasts. The two scales aren't nested samples.

The programme adds ongoing traffic from October 2023. The first quarter of 2025 includes a concentrated device promotion, a staggered migration of subscription plans and a recurring March billing notice. Summer travel activity overlaps the comparison period. There is no explicit quarterly target for the login rate. Traffic composition, eligibility to return already signed in and the random journeys jointly determine the measured change.

Browsers come from two persistent pools and a one-visit population. They remain within one market and use one device. The model limits repeat visits to one per half-day slot. Returning browsers can retain a sign-in until a randomly sampled expiry or an explicit sign-out. Expiry does not refresh on every visit. This is a simulation assumption, not a claim about real authentication systems.

Campaign attribution can be incomplete. Visits can include redirection, sign-in attempts, content visibility, clicks and later sign-out. The tracking dictionary constrains events but doesn't specify a full navigation graph. An impression is a recorded display, not proof that a person read the content.

Dashboard counts accumulate as events are emitted. Validation reconstructs the recorded KPI separately from the Parquet files. These checks test consistency, not the causal impact of advertising. No underlying intent, browser pool or expiry time is exported to the analyst tables.
