from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from tests.module.ticket.group.run.helpers import PHASES_FOLDER, a_project
from tests.module.ticket.run.helpers import a_console, a_limit, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestGroupRunPilots:
    FILES: Dict[str, List[str]] = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"], "T1.03": ["src/c.py"]}
    AREAS: Dict[str, str] = {
        "T1.01": "`frontend/backoffice/`",
        "T1.02": "`frontend/portals/`",
        "T1.03": "`frontend/mobile/`",
    }

    def _project(self, tmp_path: Path, keys: Dict[str, JsonValue]) -> Tuple[Path, StandInWorkerAdapter]:
        root, tasks = a_project(tmp_path, self.FILES)
        page = root / PHASES_FOLDER / "p1.md"
        text = page.read_text(encoding="utf-8")
        for ticket_id, area in self.AREAS.items():
            row = f"| {ticket_id} Ticket {ticket_id} | Delivers | "
            text = text.replace(f"{row}Where |", f"{row}{area} |")
        page.write_text(text, encoding="utf-8")
        if keys:
            HarnessConfigFile().write_keys(keys, root / "harness.yaml")
        git(root, "commit", "-q", "-a", "-m", "The tickets open a front end")
        return root, StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)

    def test_a_phase_that_opens_a_new_kind_of_area_starts_only_the_pilot(self, tmp_path: Path) -> None:
        root, adapter = self._project(tmp_path, {})
        run = TicketGroupRun(root, ["P1"], console=a_console(), adapter=adapter, limit=a_limit())
        asyncio.run(run.execute())
        reason = TicketGroupRun.PILOT_REASON.format(pilots="T1.01")
        assert run.started == ["T1.01"]
        assert run.held == {"T1.02": [reason], "T1.03": [reason]}

    @pytest.mark.parametrize(
        "keys",
        [{}, {"tickets.pilots": True}],
        ids=["the-default", "pilots-on-in-the-configuration"],
    )
    def test_the_no_pilots_choice_starts_the_largest_set(self, tmp_path: Path, keys: Dict[str, JsonValue]) -> None:
        root, adapter = self._project(tmp_path, keys)
        run = TicketGroupRun(root, ["P1"], console=a_console(), adapter=adapter, limit=a_limit(), pilots=False)
        asyncio.run(run.execute())
        assert sorted(run.started) == list(self.FILES)

    @pytest.mark.parametrize(
        ("refs", "keys"),
        [(["P1"], {"tickets.pilots": False}), (["E1.1"], {})],
        ids=["pilots-off-in-the-configuration", "an-epic-and-no-whole-phase"],
    )
    def test_no_pilot_is_chosen(self, tmp_path: Path, refs: List[str], keys: Dict[str, JsonValue]) -> None:
        root, adapter = self._project(tmp_path, keys)
        run = TicketGroupRun(root, refs, console=a_console(), adapter=adapter, limit=a_limit())
        asyncio.run(run.execute())
        assert sorted(run.started) == list(self.FILES)
        assert run.held == {}
