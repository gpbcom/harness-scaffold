from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.preview.exception import (
    SEChangePreviewDuplicatePath,
    SEChangePreviewInvalidChanges,
    SEChangePreviewInvalidEngineFrom,
    SEChangePreviewInvalidEngineTo,
    SEChangePreviewInvalidManifest,
    SEChangePreviewInvalidOverridesKept,
    SEChangePreviewInvalidScope,
    SEInvalidChangePreviewException,
)
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview


class TestChangePreview:
    @staticmethod
    def a_preview(kinds: List[ChangeKind]) -> ChangePreview:
        changes = [FileChange(path=f"f{index}.md", kind=kind) for index, kind in enumerate(kinds)]
        return ChangePreview(scope=AiToolScope.PROJECT, manifest=".hscaffold/manifest.json", changes=changes)

    def test_defaults(self) -> None:
        preview = ChangePreview(scope=AiToolScope.PROJECT, manifest=".hscaffold/manifest.json")

        assert preview.scope == AiToolScope.PROJECT
        assert preview.manifest == ".hscaffold/manifest.json"
        assert preview.engine_from is None
        assert preview.engine_to is None
        assert preview.changes == []
        assert preview.overrides_kept == 0

    def test_full_valid_construction(self) -> None:
        preview = ChangePreview(
            scope=AiToolScope.GLOBAL,
            manifest="  .hscaffold/manifest.json ",
            engine_from=" 0.1.0 ",
            engine_to="0.2.0\n",
            changes=[
                FileChange(path="b.md", kind=ChangeKind.ADDED),
                FileChange(path="a.md", kind=ChangeKind.CHANGED, reason="new template"),
            ],
            overrides_kept=3,
        )

        assert preview.scope == AiToolScope.GLOBAL
        assert preview.manifest == ".hscaffold/manifest.json"
        assert preview.engine_from == "0.1.0"
        assert preview.engine_to == "0.2.0"
        assert [change.path for change in preview.changes] == ["a.md", "b.md"]
        assert preview.changes[0].reason == "new template"
        assert preview.overrides_kept == 3

    def test_none_becomes_the_default(self) -> None:
        preview = ChangePreview.model_validate(
            {
                "scope": "project",
                "manifest": ".hscaffold/manifest.json",
                "engine_from": None,
                "engine_to": None,
                "changes": None,
            }
        )

        assert preview.engine_from is None
        assert preview.engine_to is None
        assert preview.changes == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("scope", "elsewhere", SEChangePreviewInvalidScope),
            ("scope", 5, SEChangePreviewInvalidScope),
            ("scope", None, SEChangePreviewInvalidScope),
            ("manifest", "", SEChangePreviewInvalidManifest),
            ("manifest", "   ", SEChangePreviewInvalidManifest),
            ("manifest", 5, SEChangePreviewInvalidManifest),
            ("manifest", None, SEChangePreviewInvalidManifest),
            ("engine_from", "", SEChangePreviewInvalidEngineFrom),
            ("engine_from", "  ", SEChangePreviewInvalidEngineFrom),
            ("engine_from", 1, SEChangePreviewInvalidEngineFrom),
            ("engine_to", "", SEChangePreviewInvalidEngineTo),
            ("engine_to", "  ", SEChangePreviewInvalidEngineTo),
            ("engine_to", 1, SEChangePreviewInvalidEngineTo),
            ("changes", "a.md", SEChangePreviewInvalidChanges),
            ("changes", 5, SEChangePreviewInvalidChanges),
            ("changes", ["a.md"], SEChangePreviewInvalidChanges),
            ("changes", [5], SEChangePreviewInvalidChanges),
            ("overrides_kept", -1, SEChangePreviewInvalidOverridesKept),
            ("overrides_kept", True, SEChangePreviewInvalidOverridesKept),
            ("overrides_kept", False, SEChangePreviewInvalidOverridesKept),
            ("overrides_kept", "2", SEChangePreviewInvalidOverridesKept),
            ("overrides_kept", 1.5, SEChangePreviewInvalidOverridesKept),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"scope": "project", "manifest": ".hscaffold/manifest.json"}
        data[field] = value

        with pytest.raises(exception):
            ChangePreview.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEChangePreviewDuplicatePath,
            SEChangePreviewInvalidChanges,
            SEChangePreviewInvalidEngineFrom,
            SEChangePreviewInvalidEngineTo,
            SEChangePreviewInvalidManifest,
            SEChangePreviewInvalidOverridesKept,
            SEChangePreviewInvalidScope,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidChangePreviewException)
        assert issubclass(SEInvalidChangePreviewException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ChangePreview.model_validate({"scope": "project", "manifest": ".hscaffold/manifest.json", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        preview = ChangePreview(scope=AiToolScope.PROJECT, manifest=".hscaffold/manifest.json")

        with pytest.raises(ValidationError):
            preview.overrides_kept = 2

    def test_changes_are_sorted_by_path(self) -> None:
        preview = ChangePreview(
            scope=AiToolScope.PROJECT,
            manifest=".hscaffold/manifest.json",
            changes=[
                FileChange(path="c.md", kind=ChangeKind.ADDED),
                FileChange(path="a/z.md", kind=ChangeKind.ADDED),
                FileChange(path="a.md", kind=ChangeKind.ADDED),
            ],
        )

        paths = [change.path for change in preview.changes]
        assert paths == sorted(paths)
        assert len(paths) == 3

    def test_a_duplicate_path_is_refused(self) -> None:
        with pytest.raises(SEChangePreviewDuplicatePath):
            ChangePreview(
                scope=AiToolScope.PROJECT,
                manifest=".hscaffold/manifest.json",
                changes=[
                    FileChange(path="a.md", kind=ChangeKind.ADDED),
                    FileChange(path="a.md", kind=ChangeKind.CHANGED),
                ],
            )

    def test_pending_holds_the_added_changed_and_removed_changes_in_path_order(self) -> None:
        preview = ChangePreview(
            scope=AiToolScope.PROJECT,
            manifest=".hscaffold/manifest.json",
            changes=[
                FileChange(path="e.md", kind=ChangeKind.REMOVED),
                FileChange(path="d.md", kind=ChangeKind.UNCHANGED),
                FileChange(path="c.md", kind=ChangeKind.CHANGED),
                FileChange(path="b.md", kind=ChangeKind.DRIFTED),
                FileChange(path="a.md", kind=ChangeKind.ADDED),
                FileChange(path="f.md", kind=ChangeKind.ORPHAN),
            ],
        )

        assert [change.path for change in preview.pending] == ["a.md", "c.md", "e.md"]

    def test_drifted_holds_only_the_drifted_changes(self) -> None:
        preview = self.a_preview([ChangeKind.ADDED, ChangeKind.DRIFTED, ChangeKind.ORPHAN, ChangeKind.DRIFTED])

        assert [change.path for change in preview.drifted] == ["f1.md", "f3.md"]

    def test_kept_holds_only_the_kept_changes_in_path_order(self) -> None:
        preview = self.a_preview([ChangeKind.KEPT, ChangeKind.ADDED, ChangeKind.UNCHANGED, ChangeKind.KEPT])

        assert [change.path for change in preview.kept] == ["f0.md", "f3.md"]

    def test_a_kept_change_is_neither_pending_nor_drifted(self) -> None:
        preview = self.a_preview([ChangeKind.KEPT])

        assert preview.pending == []
        assert preview.drifted == []

    def test_a_preview_of_only_kept_and_unchanged_changes_is_up_to_date(self) -> None:
        preview = self.a_preview([ChangeKind.KEPT, ChangeKind.UNCHANGED, ChangeKind.KEPT])

        assert preview.is_up_to_date is True

    def test_orphans_holds_only_the_orphan_changes(self) -> None:
        preview = self.a_preview([ChangeKind.ORPHAN, ChangeKind.DRIFTED, ChangeKind.ORPHAN])

        assert [change.path for change in preview.orphans] == ["f0.md", "f2.md"]

    def test_unchanged_count_counts_the_unchanged_changes(self) -> None:
        preview = self.a_preview([ChangeKind.UNCHANGED, ChangeKind.ADDED, ChangeKind.UNCHANGED, ChangeKind.UNCHANGED])

        assert preview.unchanged_count == 3
        assert ChangePreview(scope=AiToolScope.PROJECT, manifest=".hscaffold/manifest.json").unchanged_count == 0

    @pytest.mark.parametrize(
        ("kinds", "expected"),
        [
            ([], True),
            ([ChangeKind.UNCHANGED, ChangeKind.ORPHAN], True),
            ([ChangeKind.ADDED], False),
            ([ChangeKind.CHANGED], False),
            ([ChangeKind.REMOVED], False),
            ([ChangeKind.DRIFTED], False),
            ([ChangeKind.ORPHAN, ChangeKind.ADDED], False),
        ],
    )
    def test_is_up_to_date_ignores_orphans_and_unchanged_entries(self, kinds: List[ChangeKind], expected: bool) -> None:
        assert self.a_preview(kinds).is_up_to_date is expected

    def test_round_trip(self) -> None:
        preview = ChangePreview(
            scope=AiToolScope.GLOBAL,
            manifest=".hscaffold/manifest.json",
            engine_from="0.1.0",
            engine_to="0.2.0",
            changes=[
                FileChange(path="b.md", kind=ChangeKind.DRIFTED, reason="edited"),
                FileChange(path="a.md", kind=ChangeKind.ADDED),
            ],
            overrides_kept=2,
        )

        assert ChangePreview.model_validate(preview.model_dump()) == preview
        assert ChangePreview.model_validate_json(preview.model_dump_json()) == preview
