from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.module.board.claim.claim import TicketClaim
from tests.module.board.claim.claim.helpers import NAMES, FixedToolLookup, account_of, ticket_item, write_project
from tests.module.board.claim.claim.network.tool import NetworkTool
from tests.module.board.claim.stand_in_tool import StandInTool


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return write_project(tmp_path / "project")


@pytest.fixture
def stand_in_tool() -> StandInTool:
    """Replace the in-memory tool with one whose calls run an event loop, as a real adapter's do."""
    return NetworkTool()


@pytest.fixture
def tool(stand_in_tool: StandInTool) -> StandInTool:
    stand_in_tool.add_item(ticket_item("T9.97", closed=True))
    stand_in_tool.add_item(ticket_item("T9.98"))
    stand_in_tool.add_item(ticket_item("T9.99"))
    for person_id in NAMES:
        stand_in_tool.add_account(account_of(person_id))
    return stand_in_tool


@pytest.fixture
def now() -> datetime:
    return datetime(2026, 12, 1, 9, 0, tzinfo=UTC)


@pytest.fixture
def claim_as(project: Path, tool: StandInTool, now: datetime, tmp_path: Path) -> Callable[..., TicketClaim]:
    def build(person_id: Optional[str], at: Optional[datetime] = None, idle_days: Optional[int] = None) -> TicketClaim:
        home = tmp_path / f"home-{person_id or 'nobody'}"
        home.mkdir(parents=True, exist_ok=True)
        if person_id is not None:
            PersonalSettingsFile(home=home).record_me(person_id)
        return TicketClaim(
            root=project,
            home=home,
            lookup=FixedToolLookup(tool),
            clock=lambda: at if at is not None else now,
            idle_days=idle_days,
        )

    return build
