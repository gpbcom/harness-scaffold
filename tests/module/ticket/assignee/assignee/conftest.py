from __future__ import annotations

from pathlib import Path

import pytest

from tests.module.ticket.assignee.helpers import write_board, write_harness, write_page, write_settings
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool


@pytest.fixture
def root(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    (project / ".git").mkdir(parents=True)
    write_harness(project, ["ana", "ben"])
    write_board(project, {"T9.98": "item-98", "T9.99": "item-99"})
    write_page(project, "T9.98")
    return project


@pytest.fixture
def home(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    write_settings(folder)
    return folder


@pytest.fixture
def tool() -> StandInTool:
    return StandInTool({"item-98": None, "item-99": None}, accounts=["ana", "ben"])


@pytest.fixture
def host() -> StandInHost:
    return StandInHost("ana")
