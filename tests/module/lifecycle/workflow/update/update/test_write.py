from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.exception import SEPackSourceWriteError
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.workflow.update.update import WorkflowUpdate
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.helpers import (
    CANNOT_DENY_WRITES,
    CATALOGUE_NAME,
    FIRST,
    NEWER,
    WORKFLOW_NAME,
    ReadOnlyStoreSource,
    build_update,
    contents,
    leftovers,
    offer_catalogue,
    offer_workflow,
    pin_of,
    pinned_catalogue,
    pinned_workflow,
    printed,
    tree,
)


class TestWorkflowUpdateWrite:
    def test_yes_pins_the_new_version_and_keeps_the_previous_one(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root))
        old = pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME)
        configuration = root / "harness.yaml"
        configuration.write_bytes(b"orchestrator:\n  workflow: team\n")
        update, probe = build_update(root, assume_yes=True, interactive=False)

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        new = pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME)
        assert (new.version, new.previous) == (NEWER, FIRST)
        store = PackStore(root)
        assert new.hash != old.hash
        assert new.hash == store.hash_of(store.folder(PackKind.WORKFLOW, WORKFLOW_NAME))
        assert f"Updated workflow {WORKFLOW_NAME} to {NEWER}." in printed(probe)
        assert configuration.read_bytes() == b"orchestrator:\n  workflow: team\n"
        assert leftovers(root) == []

    def test_a_second_run_is_up_to_date_and_changes_no_file(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root))
        first, _ = build_update(root, assume_yes=True)
        run(first.update())
        before = tree(root)
        second, probe = build_update(root, assume_yes=True)

        code = run(second.update())

        assert code == ExitCode.SUCCESS
        assert "Already up to date." in printed(probe)
        assert tree(root) == before

    def test_a_confirmed_question_writes_after_the_preview(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_catalogue(pinned_catalogue(local_source, root))
        update, probe = build_update(root, answers="y\n")

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        output = printed(probe)
        assert output.index(f"{FIRST} -> {NEWER}") < output.index(WorkflowUpdate.QUESTION)
        assert pin_of(root, PackKind.CATALOGUE, CATALOGUE_NAME).version == NEWER

    @pytest.mark.parametrize(
        ("interactive", "answers", "expected"),
        [(False, "", ExitCode.FAILURE), (True, "n\n", ExitCode.SUCCESS)],
    )
    def test_nothing_is_written_without_approval(
        self,
        local_source: Callable[[str], LocalSource],
        root: Path,
        interactive: bool,
        answers: str,
        expected: ExitCode,
    ) -> None:
        offer_catalogue(pinned_catalogue(local_source, root))
        before = contents(root)
        update, probe = build_update(root, answers=answers, interactive=interactive)

        code = run(update.update())

        assert code == expected
        assert f"{FIRST} -> {NEWER}" in printed(probe)
        assert contents(root) == before
        assert leftovers(root) == []

    @pytest.mark.skipif(CANNOT_DENY_WRITES, reason="A folder cannot be made read-only on Windows or for root.")
    def test_a_failing_write_names_the_path_and_leaves_everything_as_before(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root))
        before = contents(root)
        update, _ = build_update(root, assume_yes=True, source=ReadOnlyStoreSource(root, PackKind.WORKFLOW))

        with pytest.raises(SEPackSourceWriteError) as raised:
            run(update.update())

        assert str(root) in raised.value.cause
        assert contents(root) == before
        assert leftovers(root) == []

    @pytest.mark.skipif(CANNOT_DENY_WRITES, reason="A folder cannot be made read-only on Windows or for root.")
    def test_the_second_pack_failing_leaves_the_first_unchanged_too(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_catalogue(pinned_catalogue(local_source, root))
        offer_workflow(pinned_workflow(local_source, root))
        before = contents(root)
        update, _ = build_update(root, assume_yes=True, source=ReadOnlyStoreSource(root, PackKind.WORKFLOW))

        with pytest.raises(SEPackSourceWriteError):
            run(update.update())

        assert contents(root) == before
        assert pin_of(root, PackKind.CATALOGUE, CATALOGUE_NAME).version == FIRST
        assert leftovers(root) == []
