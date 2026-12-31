from __future__ import annotations

# Standard library imports
import io
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.variant.section.section import PlanVariantSection
from tests.engine.orchestrator.pack.file.helpers import smallest_pack, write_pack
from tests.module.ticket.plan.helpers import a_plan, a_task

TITLE = "Open and plan a ticket"
LOCATION = "docs/tickets/T1.01/PLAN.md"
NONE_LINE = "**Personal variant:** no personal variant"


class TestTicketPlanFileVariant:
    def _variant(self) -> PersonalVariant:
        return PersonalVariant(
            parts=[
                VariantPart(kind=VariantPartKind.WORKFLOW, name="quick", version="2", hash="sha256:" + "a" * 64),
                VariantPart(kind=VariantPartKind.OVERRIDE, name="agents/planner.md", hash="sha256:" + "b" * 64),
                VariantPart(kind=VariantPartKind.RULE, name="my-rule", hash="sha256:" + "c" * 64),
            ]
        )

    def _other(self) -> PersonalVariant:
        return PersonalVariant(
            parts=[VariantPart(kind=VariantPartKind.RULE, name="other-rule", hash="sha256:" + "d" * 64)]
        )

    def _pack(self, tmp_path: Path) -> WorkflowPack:
        folder = tmp_path / "packs"
        folder.mkdir(exist_ok=True)
        data: Dict[str, JsonValue] = {**smallest_pack("careful"), "version": "3"}
        write_pack(folder, data, "careful")
        return WorkflowPackFile(folder=folder, version="0.1").read("careful")

    def _file(self, tmp_path: Path, console: Optional[TerminalConsole] = None) -> TicketPlanFile:
        folder = tmp_path / "T1.01"
        folder.mkdir(exist_ok=True)
        return TicketPlanFile(folder, console=console)

    def _written(self, tmp_path: Path, variant: Optional[PersonalVariant] = None) -> TicketPlanFile:
        plan = self._file(tmp_path)
        plan.write(TITLE, a_plan(), variant=variant)
        return plan

    def _older(self, tmp_path: Path) -> TicketPlanFile:
        plan = self._written(tmp_path)
        text = self._text(plan)
        assert f"{NONE_LINE}\n\n" in text
        plan.path.write_text(text.replace(f"{NONE_LINE}\n\n", "", 1), encoding="utf-8")
        return plan

    def _text(self, plan: TicketPlanFile) -> str:
        return plan.path.read_text(encoding="utf-8")

    def _block(self, variant: Optional[PersonalVariant]) -> str:
        return "\n".join(PlanVariantSection().lines(variant))

    def _filled(self, text: str) -> List[str]:
        return [line for line in text.splitlines() if line]

    def _show(
        self, tmp_path: Path, variant: Optional[PersonalVariant] = None, pack: Optional[WorkflowPack] = None
    ) -> List[str]:
        stream = io.StringIO()
        probe = ModeProbe(environment={}, stdout=stream, plain=True)
        plan = self._file(tmp_path, TerminalConsole(probe=probe))
        plan.write(TITLE, a_plan(), pack, variant)
        plan.show(TITLE, LOCATION, [], [])
        return stream.getvalue().splitlines()

    def test_a_plan_written_without_a_variant_says_so_between_the_title_and_the_view(self, tmp_path: Path) -> None:
        text = self._text(self._written(tmp_path))
        title = next(line for line in text.splitlines() if line.startswith("# "))
        assert f"{title}\n\n{NONE_LINE}\n\n{TicketPlanFile.VIEW_START}" in text

    def test_the_none_line_comes_after_the_workflow_line(self, tmp_path: Path) -> None:
        plan = self._file(tmp_path)
        plan.write(TITLE, a_plan(), self._pack(tmp_path))
        expected = f"**Workflow:** `careful` version 3\n\n{NONE_LINE}\n\n{TicketPlanFile.VIEW_START}"
        assert expected in self._text(plan)

    def test_the_variant_is_listed_between_the_title_and_the_view(self, tmp_path: Path) -> None:
        text = self._text(self._written(tmp_path, self._variant()))
        title = next(line for line in text.splitlines() if line.startswith("# "))
        assert f"{title}\n\n{self._block(self._variant())}\n\n{TicketPlanFile.VIEW_START}" in text
        assert NONE_LINE not in text

    def test_the_variant_is_listed_after_the_workflow_line(self, tmp_path: Path) -> None:
        plan = self._file(tmp_path)
        plan.write(TITLE, a_plan(), self._pack(tmp_path), self._variant())
        workflow = "**Workflow:** `careful` version 3"
        assert f"{workflow}\n\n{self._block(self._variant())}\n\n{TicketPlanFile.VIEW_START}" in self._text(plan)
        assert plan.workflow() == ("careful", "3")

    def test_the_variant_changes_neither_the_view_nor_the_fingerprint(self, tmp_path: Path) -> None:
        plan = self._written(tmp_path)
        today = self._text(plan)
        digest = plan.digest()
        plan.write(TITLE, a_plan(), variant=self._variant())
        assert self._text(plan) == today.replace(NONE_LINE, self._block(self._variant()), 1)
        assert plan.current()
        assert plan.digest() == digest
        assert plan.tasks() == a_plan()

    def test_the_recorded_digest_is_that_of_the_variant(self, tmp_path: Path) -> None:
        plan = self._written(tmp_path, self._variant())
        assert plan.variant_digest() == PlanVariantSection().digest(self._variant())

    def test_a_plan_without_a_variant_has_the_none_digest(self, tmp_path: Path) -> None:
        assert self._written(tmp_path).variant_digest() == PlanVariantSection.NONE_DIGEST

    def test_a_plan_written_before_the_section_has_the_none_digest_and_no_lines(self, tmp_path: Path) -> None:
        plan = self._older(tmp_path)
        assert plan.variant_digest() == PlanVariantSection.NONE_DIGEST
        assert plan.variant_lines() == []

    def test_a_missing_file_has_the_none_digest(self, tmp_path: Path) -> None:
        assert self._file(tmp_path).variant_digest() == PlanVariantSection.NONE_DIGEST

    def test_a_head_line_inside_the_view_is_not_the_recorded_variant(self, tmp_path: Path) -> None:
        head = PlanVariantSection().lines(self._variant())[0]
        plan = self._file(tmp_path)
        plan.write(TITLE, [a_task("K01", brief=head)])
        text = self._text(plan).replace(f"{NONE_LINE}\n\n", "", 1)
        plan.path.write_text(text, encoding="utf-8")
        assert head in text.splitlines()
        assert plan.variant_digest() == PlanVariantSection.NONE_DIGEST
        assert plan.variant_lines() == []
        plan.write_variant(self._other())
        assert head in self._text(plan).splitlines()
        assert plan.variant_digest() == PlanVariantSection().digest(self._other())
        assert plan.current()

    def test_the_recorded_lines_are_the_head_and_one_line_per_part(self, tmp_path: Path) -> None:
        plan = self._written(tmp_path, self._variant())
        assert plan.variant_lines() == PlanVariantSection().lines(self._variant())

    @pytest.mark.parametrize("approved", [False, True])
    def test_replacing_the_variant_changes_only_its_lines(self, tmp_path: Path, approved: bool) -> None:
        plan = self._written(tmp_path, self._variant())
        if approved:
            plan.approve()
        before = self._text(plan)
        digest = plan.digest()
        plan.write_variant(self._other())
        assert self._text(plan) == before.replace(self._block(self._variant()), self._block(self._other()), 1)
        assert self._text(plan).splitlines()[0] == before.splitlines()[0]
        assert plan.approved() is approved
        assert plan.current()
        assert plan.digest() == digest
        assert plan.variant_digest() == PlanVariantSection().digest(self._other())

    def test_replacing_the_variant_by_none_leaves_the_none_line(self, tmp_path: Path) -> None:
        plan = self._written(tmp_path, self._variant())
        before = self._text(plan)
        plan.write_variant(None)
        assert self._text(plan) == before.replace(self._block(self._variant()), NONE_LINE, 1)
        assert plan.variant_digest() == PlanVariantSection.NONE_DIGEST

    def test_a_variant_replaces_the_none_line(self, tmp_path: Path) -> None:
        plan = self._written(tmp_path)
        before = self._text(plan)
        plan.write_variant(self._variant())
        assert self._text(plan) == before.replace(NONE_LINE, self._block(self._variant()), 1)

    def test_a_plan_without_the_section_gets_it_before_the_view(self, tmp_path: Path) -> None:
        expected = self._filled(self._text(self._written(tmp_path, self._variant())))
        plan = self._older(tmp_path)
        digest = plan.digest()
        plan.write_variant(self._variant())
        assert self._filled(self._text(plan)) == expected
        assert plan.variant_lines() == PlanVariantSection().lines(self._variant())
        assert plan.current()
        assert plan.digest() == digest

    def test_approving_and_voiding_keep_the_section(self, tmp_path: Path) -> None:
        plan = self._written(tmp_path, self._variant())
        written = self._text(plan)
        plan.approve()
        assert self._text(plan) == written.replace(plan.awaiting_line(), plan.approved_line(), 1)
        assert plan.variant_digest() == PlanVariantSection().digest(self._variant())
        plan.void()
        assert self._text(plan) == written

    def test_show_says_there_is_no_personal_variant(self, tmp_path: Path) -> None:
        lines = self._show(tmp_path)
        status = next(number for number, line in enumerate(lines) if "Plan: " in line and "Push: " in line)
        assert lines[status + 1] == "Personal variant: no personal variant"

    def test_show_says_there_is_no_personal_variant_for_a_plan_without_the_section(self, tmp_path: Path) -> None:
        self._older(tmp_path)
        stream = io.StringIO()
        probe = ModeProbe(environment={}, stdout=stream, plain=True)
        self._file(tmp_path, TerminalConsole(probe=probe)).show(TITLE, LOCATION, [], [])
        assert "Personal variant: no personal variant" in stream.getvalue().splitlines()

    def test_show_prints_the_head_and_one_indented_line_per_part_after_the_workflow(self, tmp_path: Path) -> None:
        head, *parts = PlanVariantSection().lines(self._variant())
        lines = self._show(tmp_path, self._variant(), self._pack(tmp_path))
        start = lines.index("Workflow: careful 3") + 1
        expected = [head.replace(PlanVariantSection.PREFIX, "Personal variant:", 1)]
        expected += [f"  {part.removeprefix('- ')}" for part in parts]
        assert lines[start : start + len(expected)] == expected
