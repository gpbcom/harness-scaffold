from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.workflow.extension.extension import WorkflowExtension
from hscaffold.module.lifecycle.workflow.update.update import WorkflowUpdate
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.extension.helpers import (
    OWN_REVIEW,
    OWN_ROUNDS,
    changed_fields,
    read_extension,
    write_extension,
)
from tests.module.lifecycle.workflow.update.update.helpers import (
    CANNOT_DENY_WRITES,
    ENGINE,
    FIRST,
    NEWER,
    NEWER_TURNS,
    WORKFLOW_NAME,
    build_update,
    contents,
    leftovers,
    offer_catalogue,
    pin_of,
    pinned_catalogue,
    printed,
)


class TestWorkflowUpdateMerge:
    def test_the_changes_of_the_base_and_of_the_extension_both_survive(
        self, offered_base: LocalSource, root: Path
    ) -> None:
        write_extension(root, [OWN_REVIEW])
        update, probe = build_update(root, answers="y\n")

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME).version == NEWER
        steps = {step.name: step for step in WorkflowExtension(root, ENGINE).resolve(WORKFLOW_NAME).pack.steps}
        assert (steps["plan"].max_turns, steps["review"].rounds) == (NEWER_TURNS, OWN_ROUNDS)
        assert "Overlap in" not in printed(probe)

    @pytest.mark.parametrize(
        ("assume_yes", "interactive", "answers"),
        [(False, True, "y\n"), (True, True, ""), (True, False, "")],
    )
    def test_a_clean_merge_moves_the_base_of_the_extension_to_the_new_version(
        self, offered_base: LocalSource, root: Path, assume_yes: bool, interactive: bool, answers: str
    ) -> None:
        write_extension(root, [OWN_REVIEW])
        update, _ = build_update(root, answers=answers, assume_yes=assume_yes, interactive=interactive)

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert read_extension(root)["base"] == NEWER
        assert changed_fields(root) == {"review": {"rounds": OWN_ROUNDS}}

    def test_the_preview_shows_the_merge_before_the_question(self, offered_base: LocalSource, root: Path) -> None:
        write_extension(root, [OWN_REVIEW])
        update, probe = build_update(root, answers="n\n")

        run(update.update())

        output = printed(probe)
        line = f"{WORKFLOW_NAME} extends {WORKFLOW_NAME}: merged with {NEWER}, 0 overlaps."
        assert output.index(line) < output.index(WorkflowUpdate.QUESTION)

    def test_the_plan_holds_one_merge_of_the_extension_with_the_offered_version(
        self, offered_base: LocalSource, root: Path
    ) -> None:
        write_extension(root, [OWN_REVIEW])
        update, _ = build_update(root)

        plan = run(update.plan())
        update.discard(plan)

        assert [(merge.extension.name, merge.version) for merge in plan.merges] == [(WORKFLOW_NAME, NEWER)]
        assert plan.overlaps == 0

    def test_a_catalogue_change_has_no_merge(self, local_source: Callable[[str], LocalSource], root: Path) -> None:
        offer_catalogue(pinned_catalogue(local_source, root))
        update, _ = build_update(root)

        plan = run(update.plan())
        update.discard(plan)

        assert plan.merges == []

    def test_a_dry_run_leaves_the_extension_and_the_old_base(self, offered_base: LocalSource, root: Path) -> None:
        before = write_extension(root, [OWN_REVIEW])
        update, probe = build_update(root, dry_run=True)

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert f"merged with {NEWER}" in printed(probe)
        assert read_extension(root)["base"] == FIRST
        assert (root / ".hscaffold" / "workflows" / f"{WORKFLOW_NAME}.yaml").read_bytes() == before

    @pytest.mark.skipif(CANNOT_DENY_WRITES, reason="A folder cannot be made read-only on Windows or for root.")
    def test_a_failing_extension_write_puts_the_pins_and_the_extension_back(
        self, offered_base: LocalSource, root: Path
    ) -> None:
        before = write_extension(root, [OWN_REVIEW])
        packs = contents(root)
        folder = root / ".hscaffold" / "workflows"
        update, _ = build_update(root, assume_yes=True)
        folder.chmod(0o500)

        try:
            with pytest.raises(PermissionError):
                run(update.update())
        finally:
            folder.chmod(0o700)

        assert contents(root) == packs
        assert pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME).version == FIRST
        assert (folder / f"{WORKFLOW_NAME}.yaml").read_bytes() == before
        assert leftovers(root) == []
