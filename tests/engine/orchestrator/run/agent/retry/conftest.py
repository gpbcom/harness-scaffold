from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


@pytest.fixture
def worktree(sample_repository: Path) -> Iterator[Worktree]:
    folder = WorktreeFolder(sample_repository, "T9.99")
    try:
        yield asyncio.run(folder.create("K01"))
    finally:
        asyncio.run(folder.remove_all())


@pytest.fixture
def counter(tmp_path: Path) -> Path:
    return tmp_path / "runs.count"


@pytest.fixture
def agent_request(worktree: Worktree) -> AgentRequest:
    return AgentRequest(
        task_id="T9.99",
        tier=AgentTier.MID,
        prompt="Do the work. PROMPT-MARKER-4821",
        tools=[AgentTool.READ, AgentTool.SEARCH],
        worktree=str(worktree.path),
        timeout_s=30,
    )
