# Voice research checked at source, 12 Dec 2026

Checks `research-voice.md` (7 Dec draft) and the local VoiceStudio clone. A Haiku agent read the clone and the
model cards; the main session re-checked the clone facts by search (default repo, 2.4 GB checkpoint, licence
file). Model cards were read at `main` unless a pinned commit is named.

## VoiceStudio as installed (`C:\dev\_later\free-repos\VoiceStudio`)

| Fact | Evidence |
|---|---|
| App licence AGPL-3.0-only; bundled `omnivoice/` package Apache-2.0 | `LICENSE-NOTICE.md` |
| Default (required) model `k2-fsa/OmniVoice`, pinned revision `c5fdb5c…` | `backend/config/models.yaml` l.42; `backend/config/model_licenses.json` |
| Checkpoint about 2.4 GB, downloaded on first synthesis | `backend/api/routers/archetypes.py` l.20; `models.yaml` |
| Telemetry: PostHog, off by default; kill switch `OMNIVOICE_ANALYTICS_DISABLED=1` | `backend/core/analytics.py` |
| No Sentry, Amplitude or Plausible in the manifests (draft said there were) | `pyproject.toml`, `uv.lock`, `package.json` |

## Weight licences (decision B4)

| Weights | Licence as stated | Commercial use |
|---|---|---|
| `k2-fsa/OmniVoice` model | Card: code Apache-2.0, **pre-trained model CC-BY-NC** (version not stated) | **No** |
| `k2-fsa/OmniVoice` `audio_tokenizer/` (pinned commit) | Boson Higgs Audio 2 Community Licence (Llama-3-based): no use to improve other LLMs; expanded licence above 100 000 annual active users | Not barred below the threshold, but the model it serves is NC |

**B4 stands: VoiceStudio with its default weights is non-commercial only.** Any commercial voice work needs a
different model, checked the same way.

## Draft claims

| Claim | Verdict | Source |
|---|---|---|
| Sentry/Amplitude/Plausible present | CONTRADICTED (only PostHog) | local manifests |
| VoiceStudio RAM need | STILL-UNVERIFIED (no figure in docs) | `docs/performance.md` |
| Higgs tokenizer terms | VERIFIED | HF `k2-fsa/OmniVoice` `audio_tokenizer/LICENSE` at `c5fdb5c` |
| IndexTTS licence granted below large-user thresholds (100 M MAU / RMB 1 bn) | VERIFIED (reading, not legal advice) | https://huggingface.co/IndexTeam/IndexTTS-2.5/blob/main/LICENSE |
| GPT-SoVITS, RVC base weights licence | STILL-UNVERIFIED (card metadata says MIT; no licence file; RVC repo has files flagged unsafe) | huggingface.co/lj1995 |
| NNSVS, OpenUtau code MIT | VERIFIED (voicebank licences not covered) | github.com/nnsvs/nnsvs, github.com/openutau/OpenUtau |
| Spotify: vocal impersonation only with the artist's authorisation; AI disclosures via DDEX | VERIFIED (25 Sep 2025 newsroom) | newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/ |
| YouTube: cloning one's own voice for voice-overs needs no disclosure | VERIFIED | support.google.com/youtube/answer/14328491 |
| YouTube rule dates (Nov 2023 / Mar 2024) | STILL-UNVERIFIED (page has no dates) | same |
| DistroKid accepts AI-assisted music | STILL-UNVERIFIED (help centre behind a bot check) | — |
| UMG v DistroKid suit "not corroborated" | CONTRADICTED: filed 15 Sep 2026 (Delaware), reported by Variety; allegations only | variety.com/2026/music/news/distrokid-seeks-dismissal-universal-music-group-ai-lawsuit-1236965866/ |
| Breeze-TTS-2 v1.1 restricts commercial use of outputs | VERIFIED | huggingface.co/BreezeBlue/Breeze-TTS-2/blob/main/LICENSE |
