from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.workflow.exception import (
    SEWorkflowAmbiguousPack,
    SEWorkflowNoPrevious,
    SEWorkflowNotPinned,
)
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.helpers import (
    FIRST,
    NEWER,
    WORKFLOW_NAME,
    build_update,
    contents,
    leftovers,
    offer_workflow,
    pin_of,
    pinned_catalogue,
    pinned_workflow,
    printed,
)


class TestWorkflowUpdateRollback:
    def test_a_rollback_brings_the_previous_version_and_hash_back(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root))
        old = pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME)
        update, _ = build_update(root, assume_yes=True)
        run(update.update())
        rollback, probe = build_update(root, assume_yes=True)

        code = run(rollback.update(WORKFLOW_NAME))

        assert code == ExitCode.SUCCESS
        back = pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME)
        assert (back.version, back.hash, back.previous) == (FIRST, old.hash, NEWER)
        store = PackStore(root)
        assert store.hash_of(store.folder(PackKind.WORKFLOW, WORKFLOW_NAME)) == old.hash
        assert f"{NEWER} -> {FIRST}" in printed(probe)
        assert leftovers(root) == []

    def test_a_name_that_is_not_pinned_is_refused(self, root: Path) -> None:
        update, _ = build_update(root, assume_yes=True)

        with pytest.raises(SEWorkflowNotPinned):
            run(update.update(WORKFLOW_NAME))

    def test_a_pin_with_no_previous_version_is_refused(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        pinned_workflow(local_source, root)
        before = contents(root)
        update, _ = build_update(root, assume_yes=True)

        with pytest.raises(SEWorkflowNoPrevious):
            run(update.update(WORKFLOW_NAME))

        assert contents(root) == before

    def test_a_name_pinned_as_workflow_pack_and_catalogue_is_refused(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        pinned_workflow(local_source, root)
        pinned_catalogue(local_source, root, name=WORKFLOW_NAME)
        before = contents(root)
        update, _ = build_update(root, assume_yes=True)

        with pytest.raises(SEWorkflowAmbiguousPack):
            run(update.update(WORKFLOW_NAME))

        assert contents(root) == before
