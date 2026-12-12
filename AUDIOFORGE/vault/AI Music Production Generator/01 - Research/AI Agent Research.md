# AI Agent Research: OmniRoute

Research date: 2026-12-04. Date last checked: 2026-12-04. Reliability: medium (fetched via summarising tool; README truncated at 100,000 of 140,601 chars in first read, second part did not contain Claude Code env vars).

## Source 1: OmniRoute README (GitHub)
- Title: OmniRoute. URL: https://github.com/cheaper-inference/OmniRoute (resolved, no 404). Fetching https://github.com/diegosouzapw/OmniRoute returned the same repo (apparent rename/redirect; not shown as a fork). Web search names diegosouzapw/OmniRoute as canonical; many same-named copies exist, so pin the exact URL. Raw README: https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/README.md
- Publication date: undated. Snapshot branch `release/v3.8.55`; README says "Catalog last audited on 2026-12-04". Stars 92.2k (snapshot).
- Findings:
  - Licence: "free, open-source (MIT)"; "OmniRoute is MIT-licensed and self-hostable." Status VERIFIED (README).
  - What it is: "a free, open-source (MIT) AI gateway" with one OpenAI-compatible endpoint.
  - Install/run: `npm install -g omniroute` then `omniroute`. Dashboard `http://localhost:20128`, API `http://localhost:20128/v1` (model `auto`). Needs Node.js (implied by npm).
  - Claude Code, documented in README: MCP example:
    `omniroute mcp enable --transport streamable-http`
    `claude mcp add --transport http omniroute http://localhost:20128/api/mcp/stream --header "Authorization: Bearer <api-key-with-manage-scope>"`
    Also CLI `omniroute run <tool>` (launch claude, codex, aider, goose, opencode, qwen, gemini) and `omniroute configure <tool>` (claude, ...). Docs table: "Point Claude Code at OmniRoute (local/remote) with `launch` + per-model profiles".
  - NOT found in README text I could read: `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`. A search summary (secondary) claimed `omniroute setup-claude-code` exists. CORRECTED: the command is `setup-claude` ("Fetch the live model catalog from OmniRoute ... and generate ~/.claude/profiles/<name>/ Claude Code profiles"), plus `launch` ("Launch Claude Code pointed at OmniRoute"), per local `omniroute --help` on 3.8.50, 2026-12-04. No `setup-claude-code` appears in that list. Not executed.
  - Free tiers: "Bring your own provider accounts."; "These are third-party free tiers, not a token grant from OmniRoute."; free tiers "may require signup, approval, or a payment method". Counts conflict (150+ free tiers; 282 catalog rows; 34 pools / 465 entries). Examples: OpenCode Zen, Cloudflare AI, NVIDIA NIM, OpenRouter ":free models".
  - Free-only mode: none documented. Closest `auto/cheap` = "Cheapest per token first" / "prioritize free/cheap providers" (a preference, not a restriction). A user-built combo (`omniroute combo ...`) might do it; still UNVERIFIED (not tested: server was offline on 2026-12-04, and no chat request may be sent). For explicit `provider/model` requests the shipped 3.8.50 source shows an emergency hop to `nvidia/openai/gpt-oss-120b` on 402 or billing keywords, disabled by `OMNIROUTE_EMERGENCY_FALLBACK=false`; details and free-route candidates in `reports/omniroute-free-routing-research.md` (VERIFIED against local source, checked 2026-12-04).
  - Paid fallback: routing can "fall back across 4 provider tiers while an eligible healthy target remains" (Subscription, API Key, Cheap, Free). So fallback CAN reach paid tiers if paid keys are connected. `auto/subscription` "fails closed, never a billable fallback." Providers `tos: avoid` excluded by default.
  - CLI commands as documented (visible part only): `omniroute` (serve gateway+dashboard), `omniroute chat`, `omniroute setup`, `omniroute doctor`, `omniroute serve --headless`, `omniroute --mcp` (MCP over stdio), `omniroute run <tool>`, `omniroute configure <tool>`, `omniroute connect <host>`, `omniroute models`, `omniroute tokens create`, `omniroute contexts use`, `omniroute mcp enable`. README claims 80+ top-level commands (groups include providers, keys, combo, health, quota, cost...). Full list not read.
- Technical implications: run locally on 20128; point Claude Code via MCP or `omniroute configure claude`. Node is an extra dependency beside the Python-only AUDIOFORGE; keep it optional and outside the audio pipeline.
- Licence implications: MIT, fine to use. Upstream free-tier terms (training on prompts, commercial use) are per provider, not checked.
- Zero-cost rule: connect only free providers and no paid keys/subscriptions; then no paid route exists. Verify with `omniroute doctor` / dashboard.
- Outstanding: Claude Code env-var method; free-only combo syntax; exact `combo` CLI; `setup-claude-code` existence; release date; security (a secondary article raises CVE concerns, unchecked).

## Source 2: OmniRoute FREE-TIERS-GUIDE
- URL: https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/docs/getting-started/FREE-TIERS-GUIDE.md. Undated.
- Findings: no free-only mode defined; "If no eligible connection succeeds, OmniRoute returns an error rather than falling back to a paid route" (for signup credits). Warnings: Cerebras "requires a payment method for a one-time $5 credit that expires after 30 days"; Vertex AI $300 credit "billing and eligibility rules apply"; LongCat moves to pay-as-you-go after grant.
- Reliability: medium. Tradeoffs include "paid overage, or account-policy risk."

## Source 3: search results (secondary, leads only)
- DEV Community review https://dev.to/andrew-ooo/omniroute-free-ai-gateway-with-231-llm-providers-2026-review-1bbg and levelup.gitconnected critique https://levelup.gitconnected.com/the-ai-tool-that-promises-1-6-billion-free-claude-tokens-and-why-you-shouldnt-touch-it-a63c687f7d91 : not opened in this pass. Still UNVERIFIED: both are secondary opinion pieces (a review and a critique) that cannot override the primary sources; the CVE concern in "Outstanding" above was not checked and needs a search of the project's GitHub security advisories.
