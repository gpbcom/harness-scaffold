from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.queue.queue import StartQueueLog
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.run.helpers import a_config, a_limit
from tests.module.ticket.start.rule.rule.helpers import TICKET, a_repository, a_row, a_rule, judge, write_plan

REASON = "The prerequisite T1.02 is not done."
EVENT = "Held by the start rule: " + REASON


class TestRecord:
    def _held(self) -> StartVerdict:
        return StartVerdict(ticket=TICKET, state=StartState.HELD, reasons=[REASON])

    def _progress(self, root: Path) -> TicketProgressFile:
        return TicketProgressFile(root / "docs" / "tickets" / TICKET)

    def _files(self, root: Path) -> Dict[str, bytes]:
        found: List[Path] = [path for path in root.rglob("*") if path.is_file()]
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for path in found
            if ".git" not in path.relative_to(root).parts
        }

    def test_the_rule_keeps_its_own_queue_log_of_its_checkout(self, root: Path) -> None:
        rule = a_rule(root)
        assert isinstance(rule.queue, StartQueueLog)
        assert rule.queue.root == root

    def test_a_refusal_of_an_approved_ticket_is_recorded_once(self, root: Path) -> None:
        rule = a_rule(root)
        assert rule.record_refusal(self._held()) == [REASON]
        assert rule.record_refusal(self._held()) == []
        assert self._progress(root).events() == [EVENT]

    @pytest.mark.parametrize("planned", [True, False])
    def test_a_refusal_of_a_ticket_without_an_approved_plan_is_not_recorded(
        self, tmp_path: Path, planned: bool
    ) -> None:
        a_repository(tmp_path)
        if planned:
            write_plan(tmp_path, TICKET, ["src/own.py"], approved=False)
        assert a_rule(tmp_path).record_refusal(self._held()) == []
        assert not self._progress(tmp_path).path.exists()

    def test_a_given_queue_log_gets_the_refusal_and_the_start(
        self, root: Path, tmp_path_factory: pytest.TempPathFactory
    ) -> None:
        elsewhere = tmp_path_factory.mktemp("elsewhere")
        queue = StartQueueLog(elsewhere)
        rule = StartRule(root, a_config(), a_limit(), queue=queue)
        assert rule.queue is queue
        assert rule.record_refusal(self._held()) == [REASON]
        rule.record_start(TICKET)
        assert self._progress(elsewhere).events() == [EVENT, "Build run started"]
        assert not self._progress(root).path.exists()

    def test_the_start_of_a_build_run_is_recorded(self, root: Path) -> None:
        a_rule(root).record_start(TICKET)
        assert self._progress(root).events() == ["Build run started"]

    def test_judging_a_held_ticket_writes_no_file(self, root: Path) -> None:
        rule = a_rule(root, over=True)
        before = self._files(root)
        assert judge(rule, a_row()).state is StartState.HELD
        assert self._files(root) == before
