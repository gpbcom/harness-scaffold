from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.fix.drift.drift import DevelopmentDrift


class TestDevelopmentDrift:
    def _git(self, repository: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=repository, capture_output=True, text=True, check=True, encoding="utf-8"
        )
        return done.stdout.strip()

    def _commit(self, repository: Path, name: str, text: str) -> None:
        target = repository / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self._git(repository, "add", "-A")
        self._git(repository, "commit", "-q", "-m", f"Change {name}")

    def _ticket_branch_with_development_ahead(self, repository: Path) -> None:
        self._git(repository, "branch", "-M", "feature")
        self._git(repository, "checkout", "-q", "-b", "develop")
        self._commit(repository, "src/app.py", "print('develop')\n")
        self._git(repository, "checkout", "-q", "feature")
        self._commit(repository, "README.md", "# Feature\n")

    def test_a_drift_holds_its_checkout_and_branch(self, sample_repository: Path) -> None:
        drift = DevelopmentDrift(sample_repository, "develop")
        assert drift.root == sample_repository
        assert drift.development_branch == "develop"
        assert isinstance(drift.git, GitProcess)
        assert drift.REMOTE == "origin"

    @pytest.mark.parametrize(
        ("path", "expected"),
        [("src/app.py", True), ("tests/test_app.py", False), ("README.md", False)],
        ids=["changed-on-develop", "untouched", "changed-by-the-ticket-only"],
    )
    def test_a_file_is_changed_only_when_the_development_branch_changed_it(
        self, sample_repository: Path, path: str, expected: bool
    ) -> None:
        self._ticket_branch_with_development_ahead(sample_repository)
        assert asyncio.run(DevelopmentDrift(sample_repository, "develop").changed(path)) is expected

    def test_the_local_branch_is_the_reference_without_a_remote_one(self, sample_repository: Path) -> None:
        self._ticket_branch_with_development_ahead(sample_repository)
        drift = DevelopmentDrift(sample_repository, "develop")
        assert asyncio.run(drift.reference()) == "refs/heads/develop"

    def test_the_remote_branch_wins_over_the_local_one(self, sample_repository: Path) -> None:
        self._ticket_branch_with_development_ahead(sample_repository)
        start = self._git(sample_repository, "merge-base", "feature", "develop")
        self._git(sample_repository, "update-ref", "refs/remotes/origin/develop", start)
        drift = DevelopmentDrift(sample_repository, "develop")
        assert asyncio.run(drift.reference()) == "refs/remotes/origin/develop"
        assert asyncio.run(drift.changed("src/app.py")) is False

    def test_no_development_branch_gives_false_with_a_warning(
        self, sample_repository: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._git(sample_repository, "branch", "-M", "feature")
        drift = DevelopmentDrift(sample_repository, "develop")
        with caplog.at_level(logging.WARNING):
            assert asyncio.run(drift.reference()) is None
            assert asyncio.run(drift.changed("src/app.py")) is False
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_no_merge_base_gives_false_with_a_warning(
        self, sample_repository: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._git(sample_repository, "branch", "-M", "feature")
        self._git(sample_repository, "checkout", "-q", "--orphan", "develop")
        self._commit(sample_repository, "src/app.py", "print('orphan')\n")
        self._git(sample_repository, "checkout", "-q", "feature")
        with caplog.at_level(logging.WARNING):
            assert asyncio.run(DevelopmentDrift(sample_repository, "develop").changed("src/app.py")) is False
        assert any(record.levelno == logging.WARNING for record in caplog.records)
