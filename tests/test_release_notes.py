"""Tests for scripts/release_notes.py: the gate in front of a GitHub release."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("release_notes", ROOT / "scripts" / "release_notes.py")
rn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rn)

LOG = "# Changelog\n\n## 1.2.0 — 2026-01-02\n\n- new\n\n## 1.1.0 - 2026-01-01\n\n- old\n"


def repo(tmp_path, version="1.2.0", changelog=LOG):
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}))
    if changelog is not None:
        (tmp_path / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
    return tmp_path


def test_prints_only_that_section(tmp_path, capsys):
    assert rn.main(["v1.2.0"], repo(tmp_path)) == 0
    assert capsys.readouterr().out == "- new\n"


def test_last_section_and_hyphen_heading():
    assert rn.notes("v1.1.0", "1.1.0", LOG) == "- old\n"


@pytest.mark.parametrize("tag,version,changelog", [
    ("v1.2.1", "1.2.0", LOG),  # tag ahead of plugin.json
    ("1.2.0", "1.2.0", LOG),  # no v
    ("v1.3.0", "1.3.0", LOG),  # no changelog section
    ("v1.2", "1.2", LOG),  # a prefix of 1.2.0 is not a match
    ("v1.2.0", "1.2.0", "## 1.2.0 — d\n\n## 1.1.0\n- old\n"),  # empty section
    ("v1.2.0", "1.2.0", None),  # no CHANGELOG.md
])
def test_must_fail(tmp_path, capsys, tag, version, changelog):
    assert rn.main([tag], repo(tmp_path, version, changelog)) == 1
    out = capsys.readouterr()
    assert out.out == "" and out.err.startswith("release_notes:")


def test_usage():
    assert rn.main([]) == 2


def test_this_repo_is_releasable():
    version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]
    assert rn.notes(f"v{version}", version, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
