# Security and reliability audit — 12 Dec 2026 (mission Part 16)

Checked on Thando's laptop, 14:55–15:05 SAST. Each row says how it was checked.

| Area | Finding | Check | Status |
|---|---|---|---|
| Network exposure | Dashboard listens on `127.0.0.1:8765` only; OmniRoute on `127.0.0.1:20128` only | `Get-NetTCPConnection -State Listen` | OK |
| Cross-site requests | POST needs JSON content type, an exact loopback Origin (or none, for the CLI) and a loopback Host (DNS rebinding) | existing `test_dashboard_endpoints_and_stop` | OK |
| Path traversal | Job ids must match `JOB_ID`; `/files/` refuses `..`; release segments whitelisted | same test (3 traversal cases) | OK |
| Request size | **Gap found and fixed:** a POST body of any size was read into memory. Now refused with 413 above 256 KB before reading | new assertion in the same test | FIXED |
| Command execution | No `shell=True`, `eval`, `exec`, `pickle` or `os.system` in `app/`; every `subprocess.run` uses an argument list | grep | OK |
| Subprocess hangs | ffprobe in `audio_audit.py` had no timeout | fixed earlier today (`timeout=60`) | FIXED |
| Dependencies | numpy 2.5.5, scipy 1.18.1, soundfile 0.14.0, mido 1.3.3, cffi, pytest and helpers | `uvx pip-audit --no-deps`: "No known vulnerabilities found" | OK |
| Secrets | No API key or token literal in the project; free-agent prompts are scrubbed for keys, private keys and credential assignments before sending; `logs/free-agent.jsonl` stores no prompts | grep + `free_agent.py` lines 47–51 | OK |
| Personal data in the public repo | Whole-repo scan | `scripts/check_no_personal_data.py --all`: exit 0 | OK |
| Voice data | `voice-data/` is git-ignored; no tracked `.wav` | `git ls-files` + `.gitignore:22` | OK |
| Authentication | None: the dashboard trusts anyone who can reach loopback, i.e. any program running as Thando. Acceptable for a single-user laptop; **must not be exposed on a network** | design | ACCEPTED RISK |
| Job isolation / limits | Renders run in a child process; one heavy job at a time; refused below 3 GB commit headroom | existing job tests | OK |
| Temp files | Raw pre-master renders deleted after packaging; mastered candidates kept on purpose for comparison | `pipeline._cleanup` | OK |

Not done: no fuzzing of the JSON handlers; no audit of OmniRoute itself (third-party Node app; it binds loopback only).
