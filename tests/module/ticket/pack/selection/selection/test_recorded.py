from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.module.ticket.pack.exception import SETicketPackRefused
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.engine.orchestrator.pack.file.helpers import smallest_pack
from tests.module.ticket.assignee.helpers import console
from tests.module.ticket.pack.selection.selection.helpers import SMALL, a_selection, write_project
from tests.module.ticket.plan.helpers import a_plan


class TestRecordedPack:
    def _plan(self, root: Path, pack_name: Optional[str]) -> TicketPlanFile:
        folder = root / "docs" / "tickets" / SMALL
        folder.mkdir(parents=True)
        plan = TicketPlanFile(folder, console=console([]))
        pack = WorkflowPack.model_validate(smallest_pack(pack_name)) if pack_name else None
        plan.write("A plan", a_plan(), pack=pack)
        return plan

    @pytest.mark.parametrize(
        ("recorded", "expected"),
        [("quick", "quick"), ("thorough", "thorough"), (None, "default")],
        ids=["quick", "thorough", "none-recorded"],
    )
    def test_the_pack_a_plan_records_is_given_back(
        self, tmp_path: Path, recorded: Optional[str], expected: str
    ) -> None:
        root = write_project(tmp_path)
        plan = self._plan(root, recorded)

        assert a_selection(root, console([])).recorded(plan).name == expected

    def test_a_recorded_pack_that_is_missing_is_refused_by_name(self, tmp_path: Path) -> None:
        root = write_project(tmp_path)
        plan = self._plan(root, "gone")

        with pytest.raises(SETicketPackRefused) as raised:
            a_selection(root, console([])).recorded(plan)

        assert "gone" in raised.value.cause
