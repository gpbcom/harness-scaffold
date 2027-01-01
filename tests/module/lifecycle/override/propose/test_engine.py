from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from tests.module.lifecycle.override.propose.fake.host import StandInHost
from tests.module.lifecycle.override.propose.helpers import (
    SHAPED,
    a_project_override,
    a_repository,
    branches,
    git,
    printed,
    propose,
    pull_requests,
    step_records,
)

ADDITION = "Prefer a small function to a long one.\n"
ISSUE = "https://github.com/gpbcom/harness-scaffold/issues/new"


class TestEngineProposal:
    def _files(self, root: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(root).parts
        }

    def test_the_proposal_and_the_issue_address_are_printed_and_nothing_is_written_or_pushed(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)
        override = a_project_override(root, "agent/reviewer.md", ADDITION)
        step_records(root, ADDITION)
        files = self._files(root)
        head = git(root, "rev-parse", "HEAD")

        code, probe = propose(root, home, override, OverrideLevel.ENGINE, built, interactive=False)

        assert code == ExitCode.SUCCESS
        shown = printed(probe)
        for part in ("agent/reviewer.md", ADDITION.strip(), *SHAPED, "900", ISSUE):
            assert part in shown
        assert self._files(root) == files
        assert git(root, "rev-parse", "HEAD") == head
        assert branches(root) == ["develop"]
        assert branches(tmp_path / "origin.git") == ["develop"]
        assert pull_requests(built) == []
