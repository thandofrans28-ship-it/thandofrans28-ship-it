---
name: prepare-release
description: Check a produced release against the platform checklist and present it for human approval. Never uploads.
---
1. Read `releases/<job>/manifest.json`; it must be AWAITING_HUMAN_APPROVAL with QA and rights passed.
2. Walk `vault/AI Music Production Generator/07 - Releases/Release Checklist.md` and list every unchecked item, including policy items still UNVERIFIED.
3. Ask the user to listen and decide. Only after they say so in chat: `.venv/bin/python -m app.cli approve <job> --reason "..."`. Publishing is always done by the user.
