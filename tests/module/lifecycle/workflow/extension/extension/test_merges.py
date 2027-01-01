from __future__ import annotations

from pathlib import Path
from typing import Callable

from hscaffold.model.extension.registry.source.enums import PackKind
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.extension.extension.helpers import (
    ANY_VERSION,
    a_change,
    an_offer,
    extensions,
    write_extension,
    write_file,
)
from tests.module.lifecycle.workflow.update.update.helpers import (
    CATALOGUE_NAME,
    FIRST_TURNS,
    NEWER,
    NEWER_TURNS,
    WORKFLOW_NAME,
    offer_catalogue,
    offer_workflow,
    pinned_catalogue,
    pinned_workflow,
    workflow_text,
)


class TestWorkflowExtensionMerges:
    def test_changes_that_do_not_overlap_both_survive(
        self, root: Path, local_source: Callable[[str], LocalSource]
    ) -> None:
        source = pinned_workflow(local_source, root)
        write_extension(root, "mine", f"team@{ANY_VERSION}", [a_change("waves", **{"max-agents": 4})])
        offer_workflow(source)

        merges = extensions(root).merges(an_offer(root, source, PackKind.WORKFLOW, WORKFLOW_NAME))

        assert len(merges) == 1
        assert merges[0].extension.name == "mine"
        assert merges[0].version == NEWER
        assert merges[0].merge.clean is True
        assert merges[0].merge.overlaps == []
        items = {item.key: item for item in merges[0].merge.items}
        assert items["plan"].serialize_fields(items["plan"].fields)["max-turns"] == NEWER_TURNS
        assert items["plan"].origin == WORKFLOW_NAME
        assert items["waves"].serialize_fields(items["waves"].fields)["max-agents"] == 4
        assert items["waves"].origin == "mine"

    def test_a_setting_changed_on_both_sides_is_an_overlap_that_keeps_the_extension(
        self, root: Path, local_source: Callable[[str], LocalSource]
    ) -> None:
        source = pinned_workflow(local_source, root)
        write_extension(root, "mine", f"team@{ANY_VERSION}", [a_change("plan", **{"max-turns": 70})])
        offer_workflow(source)

        merges = extensions(root).merges(an_offer(root, source, PackKind.WORKFLOW, WORKFLOW_NAME))

        assert len(merges) == 1
        assert merges[0].merge.clean is False
        assert len(merges[0].merge.overlaps) == 1
        overlap = merges[0].merge.overlaps[0]
        assert (overlap.key, overlap.setting) == ("plan", "max-turns")
        assert (overlap.base, overlap.extension, overlap.offered) == (FIRST_TURNS, 70, NEWER_TURNS)
        items = {item.key: item for item in merges[0].merge.items}
        assert items["plan"].serialize_fields(items["plan"].fields)["max-turns"] == 70

    def test_only_the_extensions_of_the_offered_pack_are_merged(
        self, root: Path, local_source: Callable[[str], LocalSource]
    ) -> None:
        source = pinned_workflow(local_source, root)
        write_extension(root, "team", f"team@{ANY_VERSION}")
        write_extension(root, "mine", f"team@{ANY_VERSION}")
        write_extension(root, "other")
        write_file(root, "copy", workflow_text("copy").encode("utf-8"))
        offer_workflow(source)

        merges = extensions(root).merges(an_offer(root, source, PackKind.WORKFLOW, WORKFLOW_NAME))

        assert sorted(merge.extension.name for merge in merges) == ["mine", "team"]

    def test_an_extension_whose_range_excludes_the_offered_version_is_not_merged(
        self, root: Path, local_source: Callable[[str], LocalSource]
    ) -> None:
        source = pinned_workflow(local_source, root)
        write_extension(root, "mine", "team@>=1,<1.1")
        offer_workflow(source)

        assert extensions(root).merges(an_offer(root, source, PackKind.WORKFLOW, WORKFLOW_NAME)) == []

    def test_an_offered_catalogue_gives_no_merge(self, root: Path, local_source: Callable[[str], LocalSource]) -> None:
        source = pinned_catalogue(local_source, root)
        write_extension(root, "mine", f"{CATALOGUE_NAME}@{ANY_VERSION}")
        offer_catalogue(source)

        assert extensions(root).merges(an_offer(root, source, PackKind.CATALOGUE, CATALOGUE_NAME)) == []
