import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import tomllib

sys.path.insert(0, str(Path(__file__).parents[1]))

from scripts import fetch_provenance_commits
from scripts.fetch_provenance_commits import required_commits

REGISTRY = Path(__file__).parents[1] / "analysis/docs/rse/control/results-registry.toml"


def test_required_commits_extracts_only_local_provenance_objects() -> None:
    commits = required_commits(tomllib.loads(REGISTRY.read_text()))
    assert set(commits) == {"analysis", "manuscript"}
    assert all(len(commit) == 40 for values in commits.values() for commit in values)
    assert len(commits["analysis"]) >= 8
    assert len(commits["manuscript"]) >= 4


def test_fetch_provenance_commits_fetches_missing_objects_from_origin() -> None:
    calls: list[list[str]] = []

    def fake_run(cmd: list[str], **_kwargs: object) -> SimpleNamespace:
        calls.append(cmd)
        if "cat-file" in cmd:
            return SimpleNamespace(returncode=1)
        return SimpleNamespace(returncode=0)

    with patch.object(fetch_provenance_commits.subprocess, "run", side_effect=fake_run):
        assert fetch_provenance_commits.main() == 0

    fetch_calls = [cmd for cmd in calls if "fetch" in cmd]
    assert len(fetch_calls) == 1
    assert "origin" in fetch_calls[0]
    assert not any("Faber2026-analysis" in arg for arg in fetch_calls[0])
