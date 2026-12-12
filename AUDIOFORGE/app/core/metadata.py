"""Release metadata: one flat, factual record per release, built only from what the release really contains.

Nothing is invented. A field the release does not have (BPM for noise, an album for a single) is None.
Artist is the project identifier, never a person, and no rights or platform identifiers (ISRC, UPC,
copyright owner) are written: those come from a distributor and a human decision.
"""
from __future__ import annotations

PROJECT_ID = "AudioForge (procedural)"
SCHEMA = 1


def _fmt(manifest: dict, key: str) -> str | None:
    name = (manifest.get("files") or {}).get(key)
    return name.rsplit(".", 1)[-1].upper() if name else None


def build(manifest: dict) -> dict:
    """Metadata for a release manifest (new or old). Pure: reads only the manifest dict."""
    plan = manifest.get("plan") or {}
    gen = manifest.get("generation_settings") or {}
    meta = plan.get("meta") or {}
    qa = manifest.get("qa") or {}
    files = manifest.get("files") or {}
    master = files.get("master_flac") or files.get("master_wav")
    return {
        "schema": SCHEMA,
        "title": manifest.get("title"),
        "album": meta.get("album"),
        "album_id": meta.get("album_id"),
        "track_number": meta.get("track_number"),
        "track_count": meta.get("track_count"),
        "batch_id": meta.get("batch_id"),
        "artist": meta.get("artist") or PROJECT_ID,
        "genre": gen.get("style") or plan.get("style") or plan.get("preset") or manifest.get("mode") or manifest.get("engine"),
        "subgenre": meta.get("subgenre"),
        "mood": meta.get("mood"),
        "theme": meta.get("theme"),
        "engine": manifest.get("engine"),
        "preset": plan.get("preset") or plan.get("style"),
        "preset_name": meta.get("preset_name"),
        "preset_version": meta.get("preset_version"),
        "duration_s": qa.get("duration_s") or manifest.get("duration_s"),
        "bpm": gen.get("tempo"),
        "key": gen.get("key"),
        "seed": manifest.get("selected_seed", manifest.get("seed")),
        "engine_version": manifest.get("audioforge_version"),
        "git_commit": manifest.get("git_commit"),
        "render_config": {k: plan.get(k) for k in ("sample_rate", "bit_depth", "variations", "loop", "profile",
                                                    "tempo", "key_root", "scale") if plan.get(k) is not None},
        "master_file": master,
        "master_format": master.rsplit(".", 1)[-1].upper() if master else None,
        "preview_format": _fmt(manifest, "mp3"),
        "qa_passed": (manifest.get("quality_gate") or {}).get("passed"),
        "integrated_lufs": qa.get("integrated_lufs"),
        "true_peak_dbtp": qa.get("true_peak_dbtp"),
        "release_ready": manifest.get("release_ready"),
        "approved_by_human": manifest.get("approved_by_human", False),
        "generated_utc": manifest.get("created_utc"),
        "sources": {"models_used": manifest.get("models_used", []), "samples_used": manifest.get("samples_used", []),
                    "asset_registry": "config/asset-registry.json"},
        "disclosure": manifest.get("disclosure"),
    }


def write(rel_dir, manifest: dict) -> dict:
    """Write metadata.json beside the manifest and return it."""
    from app.core.io import dump_json
    m = build(manifest)
    dump_json(rel_dir / "metadata.json", m)
    return m
