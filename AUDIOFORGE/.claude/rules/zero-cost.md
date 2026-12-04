# Zero-cost rule
No purchase, subscription, paid API, paid model, paid GPU or paid fallback. Free-tier routes are used only
when listed as verified in config/free-model-registry.json. If a free route fails, fall back to local code
or this session — never to a paid route. Record every free-tier failure in reports/agent-performance.md.
