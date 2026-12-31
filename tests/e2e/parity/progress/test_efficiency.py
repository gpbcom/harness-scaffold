from __future__ import annotations

import asyncio
from io import StringIO
from pathlib import Path
from typing import List, Set

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection
from hscaffold.module.rule.efficiency.check.check import EfficiencyReportCheck
from hscaffold.module.rule.efficiency.exception import SEEfficiencyPhaseNotDoneError
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.rule.efficiency.writing.writing import EfficiencyReportWriting
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from tests.module.rule.efficiency.writing.helpers import a_credit, a_harness, a_journal, a_throttle
from tests.module.rule.efficiency.writing.stand_in_analyst import StandInAnalystAdapter
from tests.module.ticket.start.rule.rule.helpers import a_repository, a_row, a_rule, merge


class TestEfficiencyParity:
    REPORT: str = """\
# Efficiency report of P1

> Written from the facts of the sample

## At a glance

2 tickets, 2 done.

```mermaid
flowchart LR
    Tickets --> Levers
```

## Time

Not known.

## Tokens

Not known.

## Rework

Not known.

## Gaps

Not known.

## Person load

Not known.

## Levers

| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |
| --- | --- | --- | --- | --- | --- |
| LV-P1-01 | 2 tickets | not known | S | TKT-4 | before-next-phase |

## Sources

`docs/tickets/T1.01/PROGRESS.md`
"""

    def a_reader(self, root: Path) -> PhaseFactsReader:
        return PhaseFactsReader(root, done=DoneTickets(root, "develop"))

    def test_the_facts_of_a_phase_are_read_from_its_tickets(self, phase_project: Path) -> None:
        """Proves the parity rows of ``TKT-30`` and ``.claude/scripts/reports/efficiency.py``."""
        facts = asyncio.run(self.a_reader(phase_project).read("P1"))

        assert [(ticket.ticket, ticket.done, ticket.calls) for ticket in facts.tickets] == [
            ("T1.01", True, 2),
            ("T1.02", True, 2),
        ]
        assert [ticket.agent_time_s for ticket in facts.tickets] == [120, 120]

    def test_a_report_is_checked_against_the_facts_of_its_phase(
        self, phase_project: Path, plain_console: TerminalConsole
    ) -> None:
        """Proves the parity rows of ``TKT-30`` and ``.claude/scripts/reports/efficiency.py``."""
        reader = self.a_reader(phase_project)
        checker = EfficiencyReportCheck(phase_project, plain_console, reader)
        facts = asyncio.run(reader.read("P1"))

        assert checker.findings(self.REPORT, facts) == []
        broken = self.REPORT.replace("## Rework", "## Other").replace("2 tickets, 2 done.", "9999 tokens, TODO.")
        subjects = {finding.subject for finding in checker.findings(broken, facts)}
        assert {"9999", "TODO", EfficiencyReportFile.HEADINGS[EfficiencySection.REWORK]} <= subjects

    def test_the_report_of_a_done_phase_is_written_and_kept(
        self,
        phase_project: Path,
        tmp_path: Path,
        printing_console: TerminalConsole,
        console_output: StringIO,
    ) -> None:
        """Proves the parity row of ``TKT-30``."""
        a_harness(phase_project)
        credit = a_credit(phase_project)
        writing = EfficiencyReportWriting(
            phase_project,
            console=printing_console,
            adapter=StandInAnalystAdapter(tmp_path / "prompts", self.REPORT),
            reader=self.a_reader(phase_project),
            journal=a_journal(phase_project),
            throttle=a_throttle(phase_project, credit),
            credit=credit,
        )

        code = asyncio.run(writing.write("P1"))

        assert code == ExitCode.SUCCESS, console_output.getvalue()
        assert EfficiencyReportFile(phase_project).read("P1").rstrip() == self.REPORT.rstrip()
        with pytest.raises(SEEfficiencyPhaseNotDoneError):
            asyncio.run(writing.write("P2"))

    def test_a_done_phase_without_its_report_holds_the_next_phase(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-30``."""
        root = a_repository(tmp_path / "project")
        merge(root, "T1.01")

        verdict = asyncio.run(a_rule(root).judge(a_row("T2.01", prerequisites=["T1.01"]), [], set()))

        assert any("efficiency" in reason.lower() for reason in verdict.reasons)

    def test_the_estimates_of_the_next_phase_are_calibrated(self, command_options: List[Set[str]]) -> None:
        """Proves the parity row of ``.claude/scripts/reports/roadmap_gantt.py``."""
        assert any({"--calibrate", "--pilots", "--check"} <= options for options in command_options)
