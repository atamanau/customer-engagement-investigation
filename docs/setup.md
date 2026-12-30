# Reproduce the website data

Run the following commands from the repository root. You'll need [uv](https://docs.astral.sh/uv/) and Python 3.12. The [pinned dependencies](../requirements.txt) are for the local environment. No credentials or cloud resources are required.

```powershell
uv venv --python 3.12
uv pip sync requirements.txt --python .\.venv\Scripts\python.exe
```

The commands on this page are written for PowerShell on Windows, which is where I ran them. On macOS or Linux only the interpreter path changes:

```bash
uv venv --python 3.12
uv pip sync requirements.txt --python .venv/bin/python
.venv/bin/python simulation/generate.py demo
```

## Try the demo

```powershell
& '.\.venv\Scripts\python.exe' '.\simulation\generate.py' demo
& '.\.venv\Scripts\python.exe' '.\validate.py' demo
```

## Reproduce the investigation dataset

```powershell
& '.\.venv\Scripts\python.exe' '.\simulation\generate.py' full
& '.\.venv\Scripts\python.exe' '.\validate.py' full
```

Each run writes `web_events.parquet`, `session_acquisition.parquet`, `campaigns.parquet` and `dashboard.csv` to either `data/demo` or `data/full`. The generator refuses to overwrite an existing directory. If the files already exist, run just the validation command. Generated files stay local.

| Scale | Sessions | Events with the default seed |
| --- | ---: | ---: |
| Demo | 500,000 | 2,155,729 |
| Full | 3,000,000 | 12,957,214 |

The [validator](../validate.py) uses DuckDB to reconstruct login rate from recorded events and compare it with all 30 monthly and 10 quarterly reference rows. It also checks session boundaries, campaign attribution, event definitions and quarterly user counts. Don't continue with the analysis if a check fails.

## Run the investigation

```powershell
& '.\.venv\Scripts\python.exe' '.\analysis\run.py' --charts-dir '.\data\full\charts'
```

The [runner](../analysis/run.py) executes the [SQL notebook](../analysis/login_rate.sql) in order. It checks the quarterly results against the reference, reconciles the browser groups and landing pages, and checks that the changes in traffic mix and within-group rates sum to the observed change.

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s analysis
```

The [test](../analysis/test_login_rate.py) applies the login definition to a few hand-made sessions. A page view on an account page that ends in a redirect doesn't count as a login.

To check the [published results](../analysis/results.md), add `--results .\data\full\results.md`. This writes each query and the rows it returned to a Markdown file. With the full dataset and the default seed, the output is identical to the published file.

`--charts-dir` writes `summary.png`, `login-rate-waterfall.png` and `return-visits.png` into the specified folder. Omit it for tables only, or use `--chart .\data\full\summary.png` for just the overview. To try the demo instead, add `--data .\data\demo` and use a separate output folder.

For Databricks, import the SQL source as a notebook and select the schema containing `web_events`, `session_acquisition` and `campaigns`. Run the cells in order in the same session with UTC as the session time zone. The SQL uses temporary views. The local runner materialises the visit-level data once and supplies a DuckDB equivalent of Databricks' two-argument `datediff`.
