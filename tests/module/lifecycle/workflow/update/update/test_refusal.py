from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.extension.registry.source.exception import SEPackSourceUnreachableError
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.module.lifecycle.workflow.refusal.enums import PackRefusalReason
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.helpers import (
    CATALOGUE_NAME,
    FIRST,
    LATER_RANGE,
    NEWER,
    RANGE,
    WORKFLOW_NAME,
    build_update,
    contents,
    leftovers,
    offer_catalogue,
    offer_workflow,
    pin_of,
    pinned_catalogue,
    pinned_workflow,
    printed,
)


class TestWorkflowUpdateRefusal:
    @pytest.mark.parametrize(
        ("signing", "engine", "extra", "reason", "phrase"),
        [
            ("untrusted", RANGE, "", PackRefusalReason.SIGNATURE, "not offered:"),
            ("none", RANGE, "", PackRefusalReason.UNSIGNED, "not offered:"),
            ("trusted", LATER_RANGE, "", PackRefusalReason.ENGINE_RANGE, "incompatible:"),
            ("trusted", RANGE, "# opus\n", PackRefusalReason.NOT_NEUTRAL, "not offered:"),
        ],
        ids=["untrusted-key", "unsigned-over-signed", "engine-excluded", "not-neutral"],
    )
    def test_a_refused_version_is_named_and_not_written(
        self,
        local_source: Callable[[str], LocalSource],
        root: Path,
        signing: str,
        engine: str,
        extra: str,
        reason: PackRefusalReason,
        phrase: str,
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root), signing=signing, engine=engine, extra=extra)
        before = contents(root)
        planned, _ = build_update(root)
        plan = run(planned.plan())
        planned.discard(plan)
        update, probe = build_update(root, assume_yes=True)

        code = run(update.update())

        assert [(refusal.name, refusal.reason) for refusal in plan.refusals] == [(WORKFLOW_NAME, reason)]
        assert plan.changes == []
        assert code == ExitCode.SUCCESS
        assert f"workflow {WORKFLOW_NAME} {phrase}" in printed(probe)
        assert contents(root) == before
        assert leftovers(root) == []

    def test_an_incompatible_version_is_listed_with_the_range_it_needs(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root), engine=LATER_RANGE)
        update, probe = build_update(root, dry_run=True)

        run(update.update())

        assert LATER_RANGE in printed(probe)

    def test_a_refused_pack_does_not_hold_back_another(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_workflow(pinned_workflow(local_source, root), signing="untrusted")
        offer_catalogue(pinned_catalogue(local_source, root))
        update, probe = build_update(root, assume_yes=True)

        code = run(update.update())

        assert code == ExitCode.SUCCESS
        assert pin_of(root, PackKind.CATALOGUE, CATALOGUE_NAME).version == NEWER
        assert pin_of(root, PackKind.WORKFLOW, WORKFLOW_NAME).version == FIRST
        output = printed(probe)
        assert f"workflow {WORKFLOW_NAME} not offered:" in output
        assert f"catalogue {CATALOGUE_NAME} {FIRST} -> {NEWER}" in output

    def test_an_unreachable_source_is_named_and_nothing_is_written(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        offer_catalogue(pinned_catalogue(local_source, root))
        source = pinned_workflow(local_source, root)
        url = source.url
        FileTree().remove(source.folder)
        before = contents(root)
        update, _ = build_update(root, assume_yes=True)

        with pytest.raises(SEPackSourceUnreachableError) as raised:
            run(update.update())

        assert url in raised.value.cause
        assert contents(root) == before
        assert leftovers(root) == []
