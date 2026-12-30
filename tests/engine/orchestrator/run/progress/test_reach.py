from __future__ import annotations

from typing import Optional

import pytest

from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach
from hscaffold.model.engine.orchestrator.run.progress.report.report import ProgressReport
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile
from tests.engine.orchestrator.run.progress.conftest import ConsoleKit
from tests.engine.orchestrator.run.progress.source_stand_in import ProgressSourceStandIn


class TestProgressReporterReach:
    def _report(
        self,
        kit: ConsoleKit,
        meter: MachineMeter,
        source: ProgressSourceStandIn,
        profile: Optional[DesktopProfile] = None,
    ) -> ProgressReport:
        reporter = ProgressReporter(source, meter, ProgressReportPrinter(kit.console), profile=profile)
        return reporter.build_report()

    @pytest.mark.parametrize(
        "profile",
        [None, DesktopProfile(), DesktopProfile(pull_request_hint="claude --from-pr {number}")],
        ids=["no-profile", "no-conversation", "hint-without-a-pull-request"],
    )
    def test_a_report_names_the_ticket_and_the_skill_to_call(
        self,
        plain_kit: ConsoleKit,
        machine_meter: MachineMeter,
        four_agent_snapshot: RunSnapshot,
        profile: Optional[DesktopProfile],
    ) -> None:
        report = self._report(plain_kit, machine_meter, ProgressSourceStandIn(four_agent_snapshot), profile)

        assert report.reach == TicketReach(ticket="T5.05", address=None, skill="tickets-run", hint=None)

    def test_a_tool_with_a_conversation_per_ticket_has_no_reach(
        self, plain_kit: ConsoleKit, machine_meter: MachineMeter, four_agent_snapshot: RunSnapshot
    ) -> None:
        profile = DesktopProfile(conversation_commands=["claude --resume"])

        report = self._report(plain_kit, machine_meter, ProgressSourceStandIn(four_agent_snapshot), profile)

        assert report.snapshot is not None
        assert report.reach is None

    def test_a_report_without_a_snapshot_has_no_reach(self, plain_kit: ConsoleKit, machine_meter: MachineMeter) -> None:
        report = self._report(plain_kit, machine_meter, ProgressSourceStandIn(fail=True), DesktopProfile())

        assert report.snapshot is None
        assert report.reach is None
