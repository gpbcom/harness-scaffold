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
from hscaffold.module.lifecycle.workflow.update.update import WorkflowUpdate
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.helpers import (
    CATALOGUE_NAME,
    FIRST,
    NEWER,
    NEWER_TURNS,
    WORKFLOW_NAME,
    build_update,
    contents,
    leftovers,
    offer_catalogue,
    offer_workflow,
    pinned_catalogue,
    pinned_workflow,
    printed,
)


class TestWorkflowUpdateDryRun:
    @pytest.mark.parametrize(
        "difference", ["models: 1 changed", "reasoning: 1 changed", "turn limits: 1 changed", "prices: 1 changed"]
    )
    def test_a_newer_catalogue_is_previewed_with_each_change(
        self, local_source: Callable[[str], LocalSource], root: Path, difference: str
    ) -> None:
        offer_catalogue(pinned_catalogue(local_source, root))
        update, probe = build_update(root, dry_run=True)

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        output = printed(probe)
        assert "Packs and catalogues" in output
        assert f"catalogue {CATALOGUE_NAME} {FIRST} -> {NEWER}" in output
        assert difference in output

    def test_a_newer_workflow_pack_is_previewed_with_its_turn_limit(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root))
        update, probe = build_update(root, dry_run=True)

        run(update.update())

        output = printed(probe)
        assert f"pack workflow {WORKFLOW_NAME} {FIRST} -> {NEWER}" in output
        assert f"turn limit of plan: 40 -> {NEWER_TURNS}" in output

    def test_a_dry_run_writes_neither_the_lock_nor_the_store(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_catalogue(pinned_catalogue(local_source, root))
        before = contents(root)
        update, probe = build_update(root, dry_run=True)

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert contents(root) == before
        assert leftovers(root) == []
        assert WorkflowUpdate.QUESTION not in printed(probe)

    def test_nothing_newer_is_already_up_to_date(self, local_source: Callable[[str], LocalSource], root: Path) -> None:
        pinned_catalogue(local_source, root)
        pinned_workflow(local_source, root)
        before = contents(root)
        update, probe = build_update(root)

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert "Already up to date." in printed(probe)
        assert contents(root) == before
        assert leftovers(root) == []

    def test_a_project_with_no_pin_is_already_up_to_date(self, root: Path) -> None:
        update, probe = build_update(root)

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert "Already up to date." in printed(probe)
        assert not (root / "hscaffold.lock").exists()

    def test_the_plan_offers_the_catalogue_before_the_workflow_pack(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root))
        offer_catalogue(pinned_catalogue(local_source, root))
        update, _ = build_update(root)

        plan = run(update.plan())
        kinds = [change.current.kind for change in plan.changes]
        update.discard(plan)

        assert kinds == [PackKind.CATALOGUE, PackKind.WORKFLOW]
        assert leftovers(root) == []
