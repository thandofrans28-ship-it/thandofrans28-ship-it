---
name: quality-check
description: Run technical QA on a WAV and explain the result against its profile gates.
---
1. `.venv/bin/python -m app.cli qa <file> --profile <profile> [--loop] [--transients] [--ignore-head s --ignore-tail s]`.
2. Explain each failure in plain words and the likely fix. Say clearly that passing QA is technical only: it says nothing about whether the music is good.
