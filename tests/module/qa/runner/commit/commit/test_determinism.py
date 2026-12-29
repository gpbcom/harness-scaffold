from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.module.qa.runner.commit.commit.helpers import a_commit_run, a_planted_verdict, a_qa_config, run_folders


class TestCommitRunDeterminism:
    def test_a_sample_build_run_twice_gives_the_same_verdict(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_COPY", str(a_planted_verdict(project, "pass")))
        first = a_commit_run(project, a_qa_config(project))
        asyncio.run(first.execute())
        monkeypatch.delenv("HSCAFFOLD_STAND_IN_COPY")
        second = a_commit_run(project, a_qa_config(project))

        asyncio.run(second.execute())

        assert first.verdict is not None
        assert first.verdict.passed is True
        assert second.verdict == first.verdict
        assert second.isolated is not None
        assert second.isolated.duplicate is True
        assert len(run_folders(project)) == 1
