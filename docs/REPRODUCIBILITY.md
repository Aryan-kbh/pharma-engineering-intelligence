# Reproducibility

Use Python 3.12 and Node.js 18+ in the project root. Install both pinned direct-dependency lists into a fresh environment. No live API key is required.

## Verify the checkpoint

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-app.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m evaluation.run
.\.venv\Scripts\python.exe -m evaluation.phase4b.integration
.\.venv\Scripts\python.exe verification/phase5b/check_sources.py
.\.venv\Scripts\python.exe -m evaluation.phase5a.run main
.\.venv\Scripts\python.exe -m evaluation.phase5a.run reserve
.\.venv\Scripts\python.exe -m evaluation.phase5a.provider --out build/mock.json
```

The last command is a simulated provider evaluation. On Linux/macOS use the matching `.venv/bin/python` executable. Check frozen data with `sha256sum -c verification/phase5c2/frozen.sha256`. Test native Power BI on a disposable working copy only using the [native acceptance guide](../powerbi/ACCEPTANCE.md).

Reproduce the fictional pipeline in a separate output directory:
```powershell
.\.venv\Scripts\python.exe main.py run --output build/reproduction
```

See [validation](VALIDATION.md), [architecture](ARCHITECTURE.md) and [assistant guide](../app/README.md). Historical checkpoint reports are retained separately in the original archive.
