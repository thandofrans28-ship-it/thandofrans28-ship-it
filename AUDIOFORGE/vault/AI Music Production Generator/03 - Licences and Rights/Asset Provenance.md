# Asset Provenance
Every release writes `provenance.json`: job, selected seed, plan, layers, generation settings, mastering, software versions, AUDIOFORGE version, git commit, models used (none), samples used (none), SHA-256 of every output file, and a UTC timestamp.
External assets: none registered (`config/asset-registry.json` is empty). An unregistered asset blocks release (tested).
