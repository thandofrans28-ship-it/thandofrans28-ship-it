# Open Source Repositories
Checked 2026-12-04 (Agents A–C); re-verified 2026-12-05 with the GitHub API (`gh api repos/<repo>` and `/contents`, root listing). Licence = GitHub-detected licence plus root-file listing. Related: [[Music Generation Models]], [[Restricted Assets]], [[Approved Models]].

| Repo | Licence | Last commit | Use |
|---|---|---|---|
| ORourkeJM/ambient-forge | VERIFIED 2026-12-05: no LICENSE file in repo root (GitHub detects none); README claims "MIT". A README line is not a licence grant file | 2026-03-16 (pushed 2026-03-16) | techniques only |
| yulcat/noisebox | VERIFIED 2026-12-05: no LICENSE file in repo root (GitHub detects none); README claims "MIT"; single commit; repo is **archived** | 2026-02-10 | techniques only |
| 1verah/algonoise | VERIFIED 2026-12-05: **none** (no LICENSE, no licence detected; Go module) | 2026-03-10 | do not copy |
| ACE-Music/ACE-Step-1.5 | CORRECTED: code MIT (LICENSE file read), weights MIT per HF card (was "Apache-2.0 code; weights UNVERIFIED"). Source https://github.com/ACE-Music/ACE-Step-1.5 and https://huggingface.co/ACE-Step/Ace-Step1.5 | default branch 2026-08-29; pushed 2026-11-08 | deferred, benchmark first |
| ace-step/ACE-Step (v1) | VERIFIED: Apache-2.0 code; weights Apache-2.0 per HF card | 2026-02-15 | superseded |
| cheaper-inference/OmniRoute | VERIFIED 2026-12-05: MIT (GitHub-detected; LICENSE and THIRD_PARTY_NOTICES.md in root) | pushed 2026-12-05 | research gateway; not wired in; free-tier routes only via `config/free-model-registry.json` |

Reliability: high (API data). Reasoning for the three small repos: a README statement of "MIT" without a LICENSE file leaves the copyright notice and grant text unconfirmed, so code stays unusable beyond reading techniques. Checking `package.json` licence fields was not done: UNVERIFIED, reason: out of scope, would not change the decision.
