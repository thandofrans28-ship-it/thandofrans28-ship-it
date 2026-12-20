---
tags: [audioforge, index]
updated: 2026-12-12
---

# AudioForge Index

Start here. Every important AudioForge document is linked below.

The two notes marked *mirror* are exact copies of files in the repository (`AUDIOFORGE/`). `scripts/vault_check.py` fails if a mirror falls behind its repository file.

## Status and continuity
- [[System Status]] (*mirror*): what is running, what finished, where the audio is, what is broken, next priorities. **Read this first.**
- [[System Status#5. What is broken or missing|Known issues]]: section 5 of the status note.
- [[Session Continuation]] (*mirror*): resume checklist for the next Claude session.
- [[Current Status]], [[Next Actions]], [[Project Overview]], [[System Health]]: older dashboard notes. The System Status mirror replaces them where they disagree.

## Command Centre (2026-12-06 overhaul)
- [[System Map]]: one-page map of the system and which note answers which question. Every path is in the repository's `PROJECT_MAP.md`.
- [[Music Engine]]: how a track is made, step by step, and the quality evaluation framework.
- [[Genre Taxonomy]]: genre → subgenre → … → evaluation, the presets with sourced tempos, and status rules. Research: [[Genre Research 2026-12-06]].
- [[Instrument Library]]: every synthesised voice and drum, including the new congas, tom and 16th swing.
- [[Long-form]]: modes, beds, harmony options, verified playback and cancel.
- [[Voice Research]]: the local VoiceStudio audit and voice privacy rules.
- [[Licensing Register]] and [[Model Register]]: what may be used, and what is blocked and why.
- [[Open Source Research 2026-12-06]]: candidates, with licences re-checked through the GitHub API.
- [[Batch and Album Production]] (2026-12-12): batches, album planner, versioned presets.
- [[Source Verification 2026-12-12]]: distributor and voice claims checked at the official page.
- [[Engineering Audit 2026-12-12]]: backup inventory, Python audit, future features ranking.
- [[Integrations and Completion 2026-12-12]]: backup tool, track reproduction, FluidSynth instruments, security audit, master tracker.

## How it works
- [[System Architecture]], [[Audio Pipeline]], [[Data Flow]], [[Agent Architecture]]
- [[Technical Decisions]]: why each design choice was made.
- [[Production Manual]]: commands, outputs and the rules for running jobs on this laptop.
- [[Genre Library]]: what each genre or mode really does today, and what is missing.

## Experiments and quality
- [[Experiment Log]]: every A/B experiment, newest last.
- [[Benchmark Results]], [[Quality Metrics]], [[Regression History]], [[Improvement Log]], [[Failed Experiments]], [[Model Performance]]

## Audio engineering reference
- [[Audio Engineering]], [[Ambient Audio Research]], [[Sleep Audio Research]], [[Procedural Audio Research]]
- [[Ambient Production]], [[Sleep Audio Production]], [[Music Production]], [[Noise Generation]], [[Game Audio Production]]

## Research index
- [[Music Tools and Licences 2026-12-06]]: free synths, DAWs, Python libraries and neural models, with code, weights and output licences kept separate.
- [[Distribution and Spotify 2026-12-06]]: distributors, Spotify specifications, royalty threshold, artificial streaming, AI credits.
- [[Eligibility and AI Disclosure 2026-12-06]]: distributor minimum age and guardian consent, Spotify functional audio, whether procedural music counts as gen AI (main-session checked).
- [[Audience and Monetisation 2026-12-06]]: WhatsApp products, YouTube Partner Program, Spotify Discovery Mode and Marquee.
- [[Music Generation Models]], [[Open Source Repositories]], [[AI Agent Research]], [[Competitor Landscape 2026-12]]
- [[Distribution Research]], [[Monetisation Compliance]]: earlier research. The 2026-12-06 notes are newer.

## Models, licences and rights
- [[Approved Models]], [[Approved Tools]], [[Restricted Assets]], [[Asset Provenance]], [[Attribution Register]]
- Repository registers: `config/asset-registry.json`, `config/dependency-register.json`, `config/free-model-registry.json`.

## Release pipeline and commercial
- [[Release Checklist]], [[Release History]]
- [[Commercial Strategy]]: preliminary first-release plan with its open questions. Nothing is published without Thando's approval.
