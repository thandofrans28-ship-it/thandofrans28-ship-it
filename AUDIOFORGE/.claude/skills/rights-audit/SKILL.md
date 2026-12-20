---
name: rights-audit
description: Audit a release or a proposed external asset/dependency for licence and provenance problems.
---
1. For a release: delegate to the rights-auditor agent with `releases/<job>/`.
2. For a new asset or dependency: research it with the audio-researcher agent, then add it to `config/asset-registry.json` or `config/dependency-register.json` with classification and evidence URL. UNVERIFIED stays blocked.
