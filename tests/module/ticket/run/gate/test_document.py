from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.module.ticket.run import exception as run_exception
from hscaffold.module.ticket.run.gate.gate import TicketRunGate
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.run.helpers import TICKET, a_task, write_approved_plan

FOLDER = f"docs/tickets/{TICKET}"


class TestTicketRunGateDocument:
    def _check(self, root: Path, files: List[str], adapter: StandInAiToolAdapter) -> None:
        write_approved_plan(root, [a_task("K01", files=files)])
        asyncio.run(TicketRunGate(root, adapter=adapter).check(TICKET))

    @pytest.mark.parametrize("claiming", [f"{FOLDER}/", "docs/"])
    def test_a_task_given_the_plan_through_a_folder_is_refused_with_its_task_and_the_document(
        self, tmp_path: Path, claiming: str
    ) -> None:
        files = [f"{FOLDER}/EXPLAIN.md", f"{FOLDER}/IMPLEMENTATION.md", claiming]
        with pytest.raises(run_exception.SETicketRunDocumentClaimed) as caught:
            self._check(tmp_path, files, StandInAiToolAdapter())
        message = str(caught.value)
        assert "K01" in message
        assert f"{FOLDER}/PLAN.md" in message

    def test_the_document_step_comes_before_the_tool_step(self, tmp_path: Path) -> None:
        adapter = StandInAiToolAdapter(executable="no-such-tool-for-the-gate")
        with pytest.raises(run_exception.SETicketRunDocumentClaimed):
            self._check(tmp_path, [f"{FOLDER}/"], adapter)

    def test_a_task_that_lists_a_document_exactly_passes(self, tmp_path: Path) -> None:
        write_approved_plan(tmp_path, [a_task("K01", files=[f"{FOLDER}/PLAN.md"])])
        adapter = StandInAiToolAdapter()
        assert asyncio.run(TicketRunGate(tmp_path, adapter=adapter).check(TICKET)) is adapter
