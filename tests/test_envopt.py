import os
import time

import pytest

from envopt import caches, cli, core, projects, runtimes
from envopt.core import Item


def write(path, data=b"x" * 10):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def test_dir_size_counts_files_recursively(tmp_path):
    write(str(tmp_path / "a" / "f1"), b"12345")
    write(str(tmp_path / "a" / "b" / "f2"), b"123")
    assert core.dir_size(str(tmp_path)) == 8


def test_rmtree_refuses_shallow_and_home(tmp_path):
    with pytest.raises(ValueError):
        core.rmtree(core.HOME)
    with pytest.raises(ValueError):
        core.rmtree(os.path.abspath(os.sep))
    target = tmp_path / "x" / "y"
    write(str(target / "f"))
    os.chmod(target / "f", 0o444)  # read-only files must still go
    core.rmtree(str(target))
    assert not target.exists()


def rt(version, source, active=False, tool="python"):
    return Item("runtime", tool, f"/fake/{source}/{version}", version, source, fix=["x"], active=active)


def test_analyze_flags_older_patch_same_manager_and_overlap_across_managers():
    old, new, other = rt("3.13.12", "uv"), rt("3.13.13", "uv"), rt("3.13.5", "conda-base")
    lone = rt("3.10.20", "uv")
    runtimes.analyze([old, new, other, lone])
    assert (old.status, new.status, other.status, lone.status) == ("redundant", "ok", "overlap", "ok")
    assert other.fix is None  # overlaps are never auto-removed


def test_analyze_prefers_active_and_flags_exact_duplicates():
    active, dup = rt("20.1.0", "path", active=True, tool="node"), rt("20.1.0", "nvm", tool="node")
    newer = rt("20.5.0", "nvm", tool="node")
    runtimes.analyze([active, dup, newer])
    assert active.status == "ok"
    assert dup.status == "redundant"
    assert newer.status == "overlap"


def test_link_venvs_blocks_auto_removal(tmp_path):
    base = tmp_path / "py313"
    base.mkdir()
    r = Item("runtime", "python", str(base), "3.13.12", "uv", fix=["uv"], status="redundant")
    runtimes.link_venvs([r], [str(base)])
    assert r.users == 1 and r.fix is None


def test_find_artifacts(tmp_path):
    proj = tmp_path / "p1"
    write(str(proj / "package.json"))
    write(str(proj / "node_modules" / "dep" / "nested" / "node_modules" / "x.js"))
    write(str(proj / ".venv" / "pyvenv.cfg"), b"home = /some/python\n")
    write(str(tmp_path / "rs" / "Cargo.toml"))
    write(str(tmp_path / "rs" / "target" / "debug" / "bin"))
    write(str(tmp_path / "other" / "target" / "keep"))  # no Cargo.toml: not a cargo target
    found = {(i.tool, os.path.relpath(i.path, tmp_path)) for i in projects.find_artifacts([str(tmp_path)])}
    assert found == {("node_modules", os.path.join("p1", "node_modules")),
                     ("venv", os.path.join("p1", ".venv")),
                     ("cargo-target", os.path.join("rs", "target"))}
    venv = next(i for i in projects.find_artifacts([str(proj)]) if i.tool == "venv")
    assert venv.link == "/some/python"


def test_orphan_cache_detected_when_tool_moved_its_cache(tmp_path, monkeypatch):
    old, new = tmp_path / "old", tmp_path / "new"
    old.mkdir()
    new.mkdir()
    monkeypatch.setattr(caches, "specs", lambda conda: [("uv", str(new), [str(old)], ["uv", "cache", "clean"])])
    items = {i.path: i for i in caches.find_all(None)}
    assert items[str(new)].status == "ok"
    assert items[str(old)].status == "orphan" and items[str(old)].fix == ["<rmtree>"]


def test_default_cache_is_active_when_tool_unknown(tmp_path, monkeypatch):
    d = tmp_path / "pip"
    d.mkdir()
    monkeypatch.setattr(caches, "specs", lambda conda: [("pip", None, [str(d)], None)])
    [it] = caches.find_all(None)
    assert it.status == "ok"


def test_nested_sizes_not_double_counted():
    base = Item("runtime", "python", os.path.abspath("/conda"), size=100)
    pkgs = Item("cache", "conda-pkgs", os.path.abspath("/conda/pkgs"), size=60)
    cli._subtract_nested([base, pkgs])
    assert base.size == 40


def test_stale_marking_and_dry_run(tmp_path, monkeypatch, capsys):
    proj = tmp_path / "old"
    write(str(proj / "package.json"))
    write(str(proj / "node_modules" / "x.js"))
    past = time.time() - 200 * 86400
    os.utime(proj / "package.json", (past, past))
    monkeypatch.setattr(runtimes, "conda_info", lambda: None)
    monkeypatch.setattr(runtimes, "find_all", lambda conda: [])
    monkeypatch.setattr(runtimes, "tool_venv_homes", lambda: [])
    monkeypatch.setattr(caches, "find_all", lambda conda: [])
    cli.main(["clean", "--stale", "--roots", str(tmp_path)])
    assert "Dry run" in capsys.readouterr().out
    assert (proj / "node_modules").exists()
    cli.main(["clean", "--stale", "--yes", "--roots", str(tmp_path)])
    assert not (proj / "node_modules").exists()


def test_wsl_windows_tools_are_ignored(monkeypatch):
    monkeypatch.setattr(core, "WIN", False)
    assert core.foreign("/mnt/c/Program Files/nodejs/npm")
    assert not core.foreign("/usr/bin/npm")
