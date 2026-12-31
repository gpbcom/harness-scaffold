from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.start.rule.rule.helpers import OTHER, THIRD, TICKET, a_row, a_rule, judge, write_plan


class TestStartRuleForcedProgress:
    def test_a_forced_start_logs_one_event_per_reason_in_the_progress_file(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/b.py"])
        rule = a_rule(root)
        row = a_row(OTHER, [TICKET, THIRD])
        verdict = judge(rule, row)
        assert verdict.state is StartState.HELD
        assert len(verdict.reasons) == 2
        assert asyncio.run(rule.force(row, verdict)) == []
        events = TicketProgressFile(root / "docs" / "tickets" / OTHER).events()
        assert events == [StartRule.FORCED_EVENT.format(reason=reason) for reason in verdict.reasons]

    def test_a_forced_start_creates_the_missing_folder_and_progress_file(self, root: Path) -> None:
        rule = a_rule(root)
        row = a_row(OTHER)
        verdict = judge(rule, row)
        assert verdict.reasons == [StartRule.PLAN_REASON.format(ticket=OTHER)]
        assert asyncio.run(rule.force(row, verdict)) == []
        progress = TicketProgressFile(root / "docs" / "tickets" / OTHER)
        assert progress.path.is_file()
        assert progress.events() == [StartRule.FORCED_EVENT.format(reason=verdict.reasons[0])]
