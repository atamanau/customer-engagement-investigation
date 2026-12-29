# Reproduce the website data

Run the following commands in PowerShell from the repository root. You'll need [uv](https://docs.astral.sh/uv/) and Python 3.12. The [pinned dependencies](../requirements.txt) are for the local environment. No credentials or cloud resources are required.

```powershell
uv venv --python 3.12
uv pip sync requirements.txt --python .\.venv\Scripts\python.exe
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
