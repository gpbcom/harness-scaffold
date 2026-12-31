from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.workflow.extension.extension import WorkflowExtension
from hscaffold.module.lifecycle.workflow.update.update import WorkflowUpdate
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.extension.helpers import (
    OWN_PLAN,
    OWN_REVIEW,
    OWN_ROUNDS,
    OWN_TURNS,
    changed_fields,
    extension_path,
    offer_without,
    read_extension,
    write_extension,
)
from tests.module.lifecycle.workflow.update.update.helpers import (
    ENGINE,
    FIRST,
    NEWER,
    WORKFLOW_NAME,
    build_update,
    contents,
    leftovers,
    pin_of,
    pinned_workflow,
    printed,
)


class TestWorkflowUpdateOverlap:
    def test_the_question_is_the_pinned_one(self) -> None:
        assert WorkflowUpdate.OVERLAP_QUESTION == "Overlap in {name}, {key} {setting}: which to keep?"

    def test_an_overlap_is_asked_with_keep_extension_first(self, offered_base: LocalSource, root: Path) -> None:
        write_extension(root, [OWN_PLAN])
        update, probe = build_update(root, answers="y\nkeep-extension\n")

        run(update.update())

        question = WorkflowUpdate.OVERLAP_QUESTION.format(name=WORKFLOW_NAME, key="plan", setting="max-turns")
        output = printed(probe)
        assert question in output
        assert "(keep-extension/take-base)" in output[output.index(question) :]

    @pytest.mark.parametrize("answer", ["", "keep-extension"])
    def test_keeping_the_extension_is_the_default_and_moves_its_base(
        self, offered_base: LocalSource, root: Path, answer: str
    ) -> None:
        write_extension(root, [OWN_PLAN, OWN_REVIEW])
        update, _ = build_update(root, answers=f"y\n{answer}\n")

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME).version == NEWER
        assert read_extension(root)["base"] == NEWER
        assert changed_fields(root) == {"plan": {"max-turns": OWN_TURNS}, "review": {"rounds": OWN_ROUNDS}}

    def test_taking_the_base_drops_the_change_from_the_extension(self, offered_base: LocalSource, root: Path) -> None:
        write_extension(root, [OWN_PLAN, OWN_REVIEW])
        update, _ = build_update(root, answers="y\ntake-base\n")

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME).version == NEWER
        assert read_extension(root)["base"] == NEWER
        assert changed_fields(root) == {"review": {"rounds": OWN_ROUNDS}}

    def test_keeping_the_extension_on_a_removed_step_writes_a_pack_that_still_resolves(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_without(pinned_workflow(local_source, root), "explain")
        explain: Dict[str, JsonValue] = {"operation": "change", "key": "explain", "fields": {"tier": "light"}}
        write_extension(root, [explain, OWN_REVIEW])
        update, _ = build_update(root, answers="y\nkeep-extension\n")

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert changed_fields(root) == {"review": {"rounds": OWN_ROUNDS}}
        steps = [step.name for step in WorkflowExtension(root, ENGINE).resolve(WORKFLOW_NAME).pack.steps]
        assert "explain" not in steps
        assert "review" in steps

    def test_a_declined_confirmation_keeps_the_old_base_and_the_extension(
        self, offered_base: LocalSource, root: Path
    ) -> None:
        before = write_extension(root, [OWN_PLAN])
        packs = contents(root)
        update, probe = build_update(root, answers="n\n")

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert f"? overlap {WORKFLOW_NAME} plan max-turns" in printed(probe)
        assert contents(root) == packs
        assert pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME).version == FIRST
        assert extension_path(root).read_bytes() == before
        assert leftovers(root) == []

    @pytest.mark.parametrize(("assume_yes", "interactive"), [(True, True), (True, False), (False, False)])
    def test_an_overlap_nobody_can_answer_writes_nothing_and_fails(
        self, offered_base: LocalSource, root: Path, assume_yes: bool, interactive: bool
    ) -> None:
        before = write_extension(root, [OWN_PLAN, OWN_REVIEW])
        packs = contents(root)
        update, probe = build_update(root, assume_yes=assume_yes, interactive=interactive)

        code = run(update.update())

        assert code == ExitCode.FAILURE
        assert f"? overlap {WORKFLOW_NAME} plan max-turns" in printed(probe)
        assert contents(root) == packs
        assert pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME).version == FIRST
        assert extension_path(root).read_bytes() == before
        assert leftovers(root) == []

    @pytest.mark.parametrize(("assume_yes", "interactive"), [(True, True), (False, False)])
    def test_settle_gives_nothing_and_asks_nothing_when_nobody_can_answer(
        self, offered_base: LocalSource, root: Path, assume_yes: bool, interactive: bool
    ) -> None:
        write_extension(root, [OWN_PLAN])
        update, probe = build_update(root, assume_yes=assume_yes, interactive=interactive)
        plan = run(update.plan())

        settled = update.settle(plan)
        update.discard(plan)

        assert plan.overlaps == 1
        assert settled is None
        assert "Overlap in" not in printed(probe)
