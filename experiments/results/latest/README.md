# Reproducible experiment export

Profile: `standard`; seed: `20261120`; warm-ups: `1`; measured runs: `5`.

Re-run from the repository root with the same Python environment:

```powershell
.venv312\Scripts\python.exe -m experiments.run_all --profile standard --output experiments/results/latest
```

Correctness checks execute before timed runs. Generated files are intentionally ignored by Git; preserve the complete directory when submitting measured evidence.
