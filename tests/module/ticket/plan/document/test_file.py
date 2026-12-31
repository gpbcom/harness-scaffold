from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphCycle
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.helpers import a_plan, a_task

BLOCK = re.compile(r"```json\n(.*?)\n```", re.DOTALL)


def a_file(folder: Path, tasks: List[PlanTask]) -> TicketPlanFile:
    plan = TicketPlanFile(folder)
    plan.write("A title", tasks)
    return plan


def a_variant() -> PersonalVariant:
    return PersonalVariant(parts=[VariantPart(kind=VariantPartKind.RULE, name="my-rule", hash="sha256:" + "c" * 64)])


def block_of(text: str) -> str:
    match = BLOCK.search(text)
    assert match is not None
    return match.group(1)


class TestTicketPlanFile:
    def test_the_file_is_named_plan_md_in_its_folder(self, tmp_path: Path) -> None:
        plan = TicketPlanFile(tmp_path)
        assert plan.path == tmp_path / "PLAN.md"
        assert not plan.exists()

    def test_a_plan_that_keeps_its_variant_keeps_it_when_written_again_without_one(self, tmp_path: Path) -> None:
        TicketPlanFile(tmp_path).write("A title", a_plan(), variant=a_variant())
        plan = TicketPlanFile(tmp_path, keeps_variant=True)
        lines, digest = plan.variant_lines(), plan.variant_digest()
        plan.write("A title", a_plan()[:1])
        assert plan.variant_lines() == lines
        assert plan.variant_digest() == digest

    def test_a_plan_written_again_without_a_variant_records_none(self, tmp_path: Path) -> None:
        plan = TicketPlanFile(tmp_path)
        plan.write("A title", a_plan(), variant=a_variant())
        plan.write("A title", a_plan())
        assert plan.variant_digest() == plan.section.NONE_DIGEST

    def test_the_first_line_written_is_awaiting_approval(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        assert plan.exists()
        text = plan.path.read_text(encoding="utf-8")
        assert text.splitlines()[0] == plan.awaiting_line()
        assert "# 🎫 Plan of " + tmp_path.name + ": A title" in text
        assert TicketPlanFile.VIEW_START in text
        assert TicketPlanFile.VIEW_END in text

    def test_the_file_holds_one_json_block_that_reads_back_as_the_same_tasks(self, tmp_path: Path) -> None:
        tasks = a_plan()
        plan = a_file(tmp_path, tasks)
        text = plan.path.read_text(encoding="utf-8")
        assert len(BLOCK.findall(text)) == 1
        assert plan.tasks() == tasks
        TaskGraph(plan.tasks(), PlanArrangement.AGENT_ROLES).validate()

    def test_the_tasks_of_the_file_validate_with_the_task_graph(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        waves = plan.waves()
        assert [[task.id for task in wave] for wave in waves] == [["K01", "K02"], ["K03", "K04"], ["K05"]]

    def test_the_keys_of_the_block_are_kebab_case(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        data = json.loads(block_of(plan.path.read_text(encoding="utf-8")))
        assert "depends-on" in data[0]
        assert "done-when" in data[0]
        assert all("_" not in key for task in data for key in task)

    def test_no_carriage_return_is_written(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        assert b"\r" not in plan.path.read_bytes()

    def test_a_brief_with_three_backticks_survives_the_round_trip(self, tmp_path: Path) -> None:
        tasks = [a_task("K01", brief="Write this:\n```python\nprint(1)\n```\nThen stop.")]
        plan = a_file(tmp_path, tasks)
        assert plan.tasks() == tasks

    def test_a_refused_graph_writes_nothing(self, tmp_path: Path) -> None:
        tasks = [a_task("K01", depends_on=["K02"]), a_task("K02", depends_on=["K01"])]
        plan = TicketPlanFile(tmp_path)
        with pytest.raises(SEGraphCycle):
            plan.write("A title", tasks)
        assert not plan.exists()

    def test_a_new_file_is_not_approved(self, tmp_path: Path) -> None:
        assert not a_file(tmp_path, a_plan()).approved()

    def test_the_file_is_approved_once_the_person_writes_the_approved_line(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        assert plan.approved()

    def test_the_file_is_current_after_write(self, tmp_path: Path) -> None:
        assert a_file(tmp_path, a_plan()).current()

    def test_the_file_is_still_current_after_the_status_line_changed(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        assert plan.current()

    def test_the_file_is_not_current_once_a_brief_of_the_block_is_edited(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        head, marker, tail = plan.path.read_text(encoding="utf-8").partition(TicketPlanFile.VIEW_END)
        edited = head + marker + tail.replace("Do the work of K01.", "Do other work.")
        assert edited != head + marker + tail
        plan.path.write_text(edited, encoding="utf-8")
        assert not plan.current()

    def test_the_file_is_not_current_once_a_brief_is_edited_in_the_view_and_the_block(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        text = plan.path.read_text(encoding="utf-8")
        assert text.count("Do the work of K01.") == 2
        plan.path.write_text(text.replace("Do the work of K01.", "Do other work."), encoding="utf-8")
        assert not plan.current()

    def test_the_file_is_not_current_without_its_fingerprint(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        text = plan.path.read_text(encoding="utf-8")
        line = TicketPlanFile.FINGERPRINT.format(digest=plan.digest())
        assert text.count(line) == 1
        plan.path.write_text(text.replace(line + "\n", ""), encoding="utf-8")
        assert not plan.current()

    def test_the_digest_follows_the_graph_and_not_the_status_line(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        before = plan.digest()
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        assert plan.digest() == before
        plan.write("A title", a_plan()[:1])
        assert plan.digest() != before

    def test_void_puts_the_line_back_and_changes_nothing_else(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        original = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(original.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        plan.void()
        assert plan.path.read_text(encoding="utf-8") == original
        assert not plan.approved()

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            (None, "-"),
            ("**Push:** 🟡 Awaiting code review", "AWAITING CODE REVIEW"),
            ("**Push:** 🟢 Approved", "APPROVED"),
        ],
    )
    def test_push_reads_its_line(self, tmp_path: Path, line: str, expected: str) -> None:
        plan = a_file(tmp_path, a_plan())
        if line is not None:
            text = plan.path.read_text(encoding="utf-8")
            first, _, rest = text.partition("\n")
            plan.path.write_text(f"{first}\n{line}\n{rest}", encoding="utf-8")
        assert plan.push() == expected

    def test_a_missing_file_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketPlanUnreadable):
            TicketPlanFile(tmp_path).tasks()

    @pytest.mark.parametrize(
        "text",
        [
            "**Plan:** 🟡 Awaiting approval\n\nNo block here.\n",
            "**Plan:** 🟡 Awaiting approval\n\n```json\n[]\n```\n\n```json\n[]\n```\n",
            "**Plan:** 🟡 Awaiting approval\n\n```json\n[not json\n```\n",
        ],
    )
    def test_a_file_without_exactly_one_json_block_that_parses_is_unreadable(self, tmp_path: Path, text: str) -> None:
        (tmp_path / "PLAN.md").write_text(text, encoding="utf-8")
        with pytest.raises(SETicketPlanUnreadable):
            TicketPlanFile(tmp_path).tasks()

    def test_a_refused_task_is_named_with_its_field(self, tmp_path: Path) -> None:
        plan = a_file(tmp_path, a_plan())
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace('"K01"', '"bad"', 1), encoding="utf-8")
        with pytest.raises(SETicketPlanUnreadable) as caught:
            plan.tasks()
        assert "id" in str(caught.value)
