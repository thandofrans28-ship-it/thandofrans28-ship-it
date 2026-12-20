# Approved Models
**None.** No AI audio model is used in production. Re-verified 2026-12-05; details and sources in [[Music Generation Models]].

| Model | Code | Weights | Commercial? | Feasible on target (7.7 GB RAM, Iris Xe, no CUDA)? | Class |
|---|---|---|---|---|---|
| ACE-Step v1.5 | MIT (CORRECTED, was Apache-2.0) | MIT per HF card (CORRECTED, was UNVERIFIED); https://huggingface.co/ACE-Step/Ace-Step1.5 | Card states commercial use allowed; not independently audited | CPU-only documented but slow; untested | CONDITIONAL, not approved until benchmarked and registered |
| ACE-Step v1 | Apache-2.0 | Apache-2.0 per HF card | Yes per licence | No | superseded |
| MusicGen / AudioCraft | MIT | CC-BY-NC 4.0, VERIFIED (LICENSE_weights read) | No | No (GPU) | NON-COMMERCIAL |
| Stable Audio Open 1.0 | MIT | Stability AI Community License, VERIFIED https://stability.ai/community-license-agreement | Yes if registered and revenue under US $1M; attribution required | Unknown, untested | CONDITIONAL |
| YuE v1 | Apache-2.0 | Apache-2.0 per HF card (CORRECTED, was CC-BY-NC) | Yes per card | No (24 GB VRAM class) | APPROVED on paper, infeasible here |
| YuE2 (main) | Apache-2.0 | CC BY-NC 4.0 with creator permission, VERIFIED (README) | Individuals/creators: monetising outputs permitted; companies need a licence | No | CONDITIONAL, infeasible here |

Rule reminder: nothing is APPROVED until it is in `config/asset-registry.json` with licence text, URL and date.
