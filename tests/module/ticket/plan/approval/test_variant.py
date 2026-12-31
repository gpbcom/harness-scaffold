from __future__ import annotations

import asyncio
import io
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.exception import SETicketPlanStale
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.variant.eligibility.eligibility import PersonalVariantEligibility
from hscaffold.module.ticket.plan.variant.section.section import PlanVariantSection
from hscaffold.module.ticket.plan.variant.variant import PersonalVariantResolver
from hscaffold.module.ticket.progress.progress import TicketProgressFile

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
"""
SETTINGS_YAML = """\
team:
  me: ana
method:
  overrides-dir: "~/method"
"""
TICKET = "T1.01"


class TestPlanApprovalGateVariant:
    def _project(self, tmp_path: Path) -> Tuple[Path, Path]:
        root = tmp_path / "project"
        home = tmp_path / "home"
        root.mkdir()
        (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        settings = home / ".config" / "hscaffold" / "settings.yaml"
        settings.parent.mkdir(parents=True)
        settings.write_text(SETTINGS_YAML, encoding="utf-8")
        self._override(home, "Plan in small steps.\n")
        self._claim(root, "ana")
        return root, home

    def _override(self, home: Path, text: str) -> None:
        path = home / "method" / "agents" / "planner.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _claim(self, root: Path, person: str, handed_over_from: Optional[str] = None) -> None:
        claims = ClaimFile(root)
        moment = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
        record = ClaimRecord(
            ticket=TICKET,
            person=person,
            verified=ClaimVerification.HOST_CREDENTIAL,
            claimed_at=moment,
            last_activity_at=moment,
            handed_over_from=handed_over_from,
        )
        claims.write(claims.read().with_claim(record))

    def _resolver(self, root: Path, home: Path, environment: Dict[str, str]) -> PersonalVariantResolver:
        settings = PersonalSettingsFile(home=home, platform="linux")
        eligibility = PersonalVariantEligibility(root, settings=settings, environment=environment)
        return PersonalVariantResolver(root, settings=settings, eligibility=eligibility, home=home)

    def _gate(
        self, root: Path, home: Path, environment: Optional[Dict[str, str]] = None
    ) -> Tuple[PlanApprovalGate, io.StringIO]:
        stream = io.StringIO()
        probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True)
        variants = self._resolver(root, home, environment if environment is not None else {})
        return PlanApprovalGate(root, console=TerminalConsole(probe=probe), variants=variants), stream

    def _now(self, root: Path, home: Path) -> Optional[PersonalVariant]:
        gate, _ = self._gate(root, home)
        return self._resolver(root, home, {}).for_ticket(TICKET, gate.harness())

    def _plan(self, root: Path) -> TicketPlanFile:
        folder = root / "docs" / "tickets" / TICKET
        folder.mkdir(parents=True, exist_ok=True)
        return TicketPlanFile(folder)

    def _write(self, root: Path, variant: Optional[PersonalVariant]) -> TicketPlanFile:
        plan = self._plan(root)
        task = PlanTask(
            id="K01",
            title="Task K01",
            agent="test-writer",
            depends_on=[],
            files=["src/k01.py"],
            brief="Do the work of K01.",
            done_when="The work of K01 is done.",
            interface="The interface of K01.",
        )
        plan.write("Sample", [task], variant=variant)
        return plan

    def _approve(self, plan: TicketPlanFile) -> None:
        plan.approve()
        assert plan.approved()

    def _events(self, root: Path, text: str) -> List[str]:
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        return [event for event in progress.events() if text in event]

    def _words(self, text: str) -> str:
        return " ".join(text.split())

    def _assert_void(self, root: Path, plan: TicketPlanFile, now: Optional[PersonalVariant]) -> None:
        assert not plan.approved()
        assert plan.path.read_text(encoding="utf-8").splitlines()[0] == plan.awaiting_line()
        assert plan.variant_lines() == PlanVariantSection().lines(now)
        assert plan.variant_digest() == PlanVariantSection().digest(now)
        assert len(self._events(root, PlanApprovalGate.VARIANT_EVENT)) == 1
        assert self._events(root, PlanApprovalGate.VOID_EVENT) == []

    def _assert_shown(self, output: str, recorded: List[str], now: Optional[PersonalVariant]) -> None:
        before, marker, after = self._words(output).partition("Now:")
        assert marker
        _, marker, shown = before.partition("Recorded:")
        assert marker
        for line in recorded:
            assert self._words(line) in shown
        for line in PlanVariantSection().describe(now):
            assert self._words(line) in after

    def test_the_variant_event_names_the_personal_variant(self) -> None:
        assert PlanApprovalGate.VARIANT_EVENT == "Approval void: the personal variant changed"

    def test_a_plan_written_with_the_variant_that_applies_passes_and_is_recorded_once(self, tmp_path: Path) -> None:
        root, home = self._project(tmp_path)
        variant = self._now(root, home)
        assert variant is not None
        plan = self._write(root, variant)
        self._approve(plan)
        gate, _ = self._gate(root, home)
        asyncio.run(gate.check(TICKET))
        asyncio.run(gate.check(TICKET))
        assert plan.approved()
        assert len(self._events(root, PlanApprovalGate.APPROVED_EVENT)) == 1
        assert self._events(root, PlanApprovalGate.VARIANT_EVENT) == []

    @pytest.mark.parametrize("has_line", [True, False], ids=["none-line", "no-line"])
    def test_a_plan_with_no_variant_passes_when_none_applies_now(self, tmp_path: Path, has_line: bool) -> None:
        root, home = self._project(tmp_path)
        plan = self._write(root, None)
        if not has_line:
            none_line = PlanVariantSection().lines(None)[0]
            text = plan.path.read_text(encoding="utf-8")
            assert none_line in text
            plan.path.write_text(text.replace(none_line + "\n", ""), encoding="utf-8")
            assert plan.variant_lines() == []
        self._approve(plan)
        gate, _ = self._gate(root, home, {"CI": "true"})
        asyncio.run(gate.check(TICKET))
        assert plan.approved()
        assert len(self._events(root, PlanApprovalGate.APPROVED_EVENT)) == 1
        assert self._events(root, PlanApprovalGate.VARIANT_EVENT) == []

    @pytest.mark.parametrize("checked_before", [False, True], ids=["first-run", "run-again"])
    def test_a_changed_override_file_voids_the_approval_and_shows_both_variants(
        self, tmp_path: Path, checked_before: bool
    ) -> None:
        root, home = self._project(tmp_path)
        plan = self._write(root, self._now(root, home))
        self._approve(plan)
        recorded = plan.variant_lines()
        if checked_before:
            earlier, _ = self._gate(root, home)
            asyncio.run(earlier.check(TICKET))
        self._override(home, "Plan in large steps.\n")
        now = self._now(root, home)
        gate, stream = self._gate(root, home)
        with pytest.raises(SETicketPlanStale):
            asyncio.run(gate.check(TICKET))
        self._assert_void(root, plan, now)
        assert plan.variant_lines() != recorded
        self._assert_shown(stream.getvalue(), recorded, now)
        assert len(self._events(root, PlanApprovalGate.APPROVED_EVENT)) == int(checked_before)

    def test_a_plan_voided_by_its_variant_passes_once_approved_again(self, tmp_path: Path) -> None:
        root, home = self._project(tmp_path)
        plan = self._write(root, self._now(root, home))
        self._approve(plan)
        self._override(home, "Plan in large steps.\n")
        gate, _ = self._gate(root, home)
        with pytest.raises(SETicketPlanStale):
            asyncio.run(gate.check(TICKET))
        self._approve(plan)
        asyncio.run(gate.check(TICKET))
        assert plan.approved()
        assert len(self._events(root, PlanApprovalGate.APPROVED_EVENT)) == 1
        assert len(self._events(root, PlanApprovalGate.VARIANT_EVENT)) == 1

    def test_a_variant_that_applies_to_a_plan_recorded_without_one_voids_the_approval(self, tmp_path: Path) -> None:
        root, home = self._project(tmp_path)
        plan = self._write(root, None)
        self._approve(plan)
        now = self._now(root, home)
        gate, stream = self._gate(root, home)
        with pytest.raises(SETicketPlanStale):
            asyncio.run(gate.check(TICKET))
        self._assert_void(root, plan, now)
        self._assert_shown(stream.getvalue(), PlanVariantSection().lines(None), now)

    def test_a_ticket_handed_over_to_another_person_makes_the_recorded_variant_stale(self, tmp_path: Path) -> None:
        root, home = self._project(tmp_path)
        plan = self._write(root, self._now(root, home))
        self._approve(plan)
        recorded = plan.variant_lines()
        self._claim(root, "bea", handed_over_from="ana")
        gate, stream = self._gate(root, home)
        with pytest.raises(SETicketPlanStale):
            asyncio.run(gate.check(TICKET))
        self._assert_void(root, plan, None)
        assert "no personal variant" in plan.path.read_text(encoding="utf-8")
        self._assert_shown(stream.getvalue(), recorded, None)

    def test_a_run_in_ci_makes_the_recorded_variant_stale(self, tmp_path: Path) -> None:
        root, home = self._project(tmp_path)
        plan = self._write(root, self._now(root, home))
        self._approve(plan)
        recorded = plan.variant_lines()
        gate, stream = self._gate(root, home, {"CI": "true"})
        with pytest.raises(SETicketPlanStale):
            asyncio.run(gate.check(TICKET))
        self._assert_void(root, plan, None)
        self._assert_shown(stream.getvalue(), recorded, None)
        assert self._events(root, PlanApprovalGate.APPROVED_EVENT) == []
