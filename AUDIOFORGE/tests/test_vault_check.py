import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("vault_check", Path(__file__).resolve().parents[1] / "scripts" / "vault_check.py")
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)


def test_detects_missing_differs_broken_and_obsidian_only(tmp_path):
    repo, obs = tmp_path / "repo", tmp_path / "obs"
    (repo / "a").mkdir(parents=True)
    (obs / "a").mkdir(parents=True)
    (repo / "a" / "One.md").write_text("see [[Two]] and [[Gone|alias]] and [[One#head]]", encoding="utf-8")
    (repo / "Two.md").write_text("same", encoding="utf-8")
    (repo / "Three.md").write_text("x", encoding="utf-8")
    (obs / "a" / "One.md").write_text("edited", encoding="utf-8")
    (obs / "Two.md").write_text("same", encoding="utf-8")
    (obs / "Extra.md").write_text("", encoding="utf-8")
    r = vc.check(obs, repo, tmp_path / "no-status.md")
    assert r["missing"] == ["Three.md"]
    assert r["differs"] == ["a/One.md"]
    assert r["obsidian_only"] == ["Extra.md"]
    assert r["broken_links"] == ["a/One.md -> [[Gone]]"]
    assert not vc.ok(r)


def test_clean_copy_passes_and_missing_vault_fails(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "N.md").write_text("[[N]] [[N.md]] [[N v1.2]] `[[Code]]`\n```\n[[Fenced]]\n```", encoding="utf-8")
    (repo / "N v1.2.md").write_text("", encoding="utf-8")
    assert vc.ok(vc.check(repo, repo, tmp_path / "none.md"))
    assert not vc.ok(vc.check(tmp_path / "nope", repo, tmp_path / "none.md"))


def test_sync_mirrors_copies_and_never_overwrites_newer_obsidian_edit(tmp_path):
    import os
    root, obs = tmp_path / "root", tmp_path / "obs"
    repo = root / "vault"
    repo.mkdir(parents=True)
    obs.mkdir()
    (root / "AUDIOFORGE_SYSTEM_STATUS.md").write_text("status `abc`", encoding="utf-8")
    (repo / "New.md").write_text("new", encoding="utf-8")
    (repo / "Edited.md").write_text("repo", encoding="utf-8")
    (obs / "Edited.md").write_text("thando edit", encoding="utf-8")
    os.utime(repo / "Edited.md", (1_000_000, 1_000_000))  # repo copy older than the Obsidian edit
    r = vc.sync(obs, repo, root)
    assert (repo / vc.CENTRE / "System Status.md").read_text(encoding="utf-8") == "status `abc`"
    assert "New.md" in r["copied"] and r["kept_newer_in_obsidian"] == ["Edited.md"]
    assert (obs / "Edited.md").read_text(encoding="utf-8") == "thando edit"
    c = vc.check(obs, repo, root / "AUDIOFORGE_SYSTEM_STATUS.md")
    assert c["differs"] == ["Edited.md"] and c["stale_mirrors"] == []
