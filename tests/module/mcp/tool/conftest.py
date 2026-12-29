from __future__ import annotations

# Standard library imports
import asyncio
import hashlib
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, Coroutine, Dict, TypeVar

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.board.board.sample_roadmap import SampleRoadmap
from tests.module.lifecycle.doctor.helpers import install

ResultT = TypeVar("ResultT")

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: true
  board: true
"""


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    """A real Git project with a harness, a roadmap, an installed scope, a claim and one ticket's progress."""
    project = tmp_path / "project"
    home = tmp_path / "home"
    project.mkdir()
    home.mkdir()
    (project / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    SampleRoadmap().write(project)
    install(project, AiToolScope.PROJECT)
    folder = project / "docs" / "tickets" / "T1.01"
    folder.mkdir(parents=True)
    progress = TicketProgressFile(folder)
    progress.add_assumptions(["The loader reads YAML.", "No network is needed."])
    progress.add_event("Wave 1 started.", datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC))
    progress.add_follow_ups(["Document the loader."])
    for arguments in (
        ["init", "--quiet", "--initial-branch=develop"],
        ["config", "user.name", "Tester"],
        ["config", "user.email", "tester@example.com"],
        ["config", "commit.gpgsign", "false"],
        ["config", "core.autocrlf", "false"],
        ["add", "--all"],
        ["commit", "--quiet", "--message", "Start"],
    ):
        subprocess.run(["git", *arguments], cwd=project, check=True, capture_output=True)
    now = datetime.now(UTC)
    claim = ClaimRecord(
        ticket="T1.04", person="ada", verified=ClaimVerification.STATED, claimed_at=now, last_activity_at=now
    )
    ClaimFile(project).write(ClaimRegister(claims=[claim]))
    subprocess.run(["git", "status", "--porcelain"], cwd=project, check=True, capture_output=True)
    return ScopeRoots(project=project, home=home)


@pytest.fixture
def run_read_only(tmp_path: Path) -> Callable[[Coroutine[None, None, ResultT]], ResultT]:
    """Run a coroutine and show that no file of the project, of ``.git/`` or of the home changed, even on a raise."""

    def digest() -> Dict[str, str]:
        return {
            path.relative_to(tmp_path).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            if path.is_file()
            else ""
            for path in sorted(tmp_path.rglob("*"))
        }

    def run(coroutine: Coroutine[None, None, ResultT]) -> ResultT:
        before = digest()
        try:
            return asyncio.run(coroutine)
        finally:
            assert digest() == before

    return run
