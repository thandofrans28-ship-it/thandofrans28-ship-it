---
name: improve-generator
description: Run a bounded improvement cycle and record the outcome.
---
1. Optionally add a candidate value to `tunable` in `config/improvement-policy.json` — only with the user's OK, since that file is human-owned.
2. `.venv/bin/python -m app.cli improve --cycles 1` (hard cap 10, time budget enforced).
3. Report the decision from `reports/improvement-history.md`. Promotion needs a measured gain and no held-out regression; otherwise nothing changes. Rollback: copy the file named in benchmarks/benchmark-results.json to config/stable.json.
