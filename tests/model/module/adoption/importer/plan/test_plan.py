from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.plan.exception import (
    SEImportPlanInvalidChanges,
    SEImportPlanInvalidCreate,
    SEImportPlanInvalidNotImported,
    SEImportPlanInvalidReplace,
    SEImportPlanInvalidSource,
    SEImportPlanInvalidUnchanged,
    SEInvalidImportPlanException,
)
from hscaffold.model.module.adoption.importer.plan.plan import ImportPlan

LISTS = ["create", "replace", "unchanged", "not-imported"]


def an_item(source_id: str = "FR1") -> ImportItem:
    return ImportItem(source_id=source_id, kind="br", owner="F1", title="T", text="x", file="a.md", line=1)


def a_skipped_item() -> ImportItem:
    return ImportItem(source_id="FR2", kind=None, title="T", text="x", file="a.md", line=2, reason="No page kind fits.")


def a_change() -> ImportedChange:
    return ImportedChange(name="c", file="openspec/changes/c", added=["a/One"])


def a_plan(**changes: JsonValue) -> ImportPlan:
    data: Dict[str, JsonValue] = {"source": "bmad"}
    data.update(changes)
    return ImportPlan.model_validate(data)


class TestImportPlan:
    def test_defaults(self) -> None:
        plan = a_plan()
        assert plan.source is ImportSource.BMAD
        assert plan.create == []
        assert plan.replace == []
        assert plan.unchanged == []
        assert plan.not_imported == []
        assert plan.changes == []

    def test_a_missing_source_is_located_at_its_key(self) -> None:
        with pytest.raises(ValidationError) as caught:
            ImportPlan.model_validate({})
        assert caught.value.errors()[0]["loc"] == ("source",)

    def test_full_valid_construction(self) -> None:
        created, skipped, change = an_item("FR1"), a_skipped_item(), a_change()
        plan = ImportPlan(
            source=ImportSource.OPENSPEC,
            create=[created],
            replace=[an_item("FR3")],
            unchanged=[an_item("FR4")],
            not_imported=[skipped],
            changes=[change],
        )
        assert plan.create == [created]
        assert plan.replace == [an_item("FR3")]
        assert plan.unchanged == [an_item("FR4")]
        assert plan.not_imported == [skipped]
        assert plan.changes == [change]

    @pytest.mark.parametrize("field", [*LISTS, "changes"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(a_plan(**{field: None}), field.replace("-", "_")) == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("source", "unknown", SEImportPlanInvalidSource),
            ("source", 3, SEImportPlanInvalidSource),
            ("create", "item", SEImportPlanInvalidCreate),
            ("create", [3], SEImportPlanInvalidCreate),
            ("replace", "item", SEImportPlanInvalidReplace),
            ("replace", [3], SEImportPlanInvalidReplace),
            ("unchanged", "item", SEImportPlanInvalidUnchanged),
            ("unchanged", [3], SEImportPlanInvalidUnchanged),
            ("not-imported", "item", SEImportPlanInvalidNotImported),
            ("not-imported", [3], SEImportPlanInvalidNotImported),
            ("changes", "change", SEImportPlanInvalidChanges),
            ("changes", [3], SEImportPlanInvalidChanges),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_plan(**{field: bad})

    def test_the_lists_hold_dicts_as_items(self) -> None:
        item = an_item()
        assert a_plan(create=[item.model_dump(by_alias=True)]).create == [item]

    def test_not_imported_is_written_under_its_kebab_case_alias(self) -> None:
        dumped = a_plan().model_dump(by_alias=True)
        assert "not-imported" in dumped
        assert "not_imported" not in dumped

    def test_a_plan_with_nothing_to_create_or_replace_does_not_write(self) -> None:
        plan = ImportPlan(source=ImportSource.BMAD, unchanged=[an_item()], not_imported=[a_skipped_item()])
        assert plan.writes is False

    def test_an_empty_plan_does_not_write(self) -> None:
        assert a_plan().writes is False

    @pytest.mark.parametrize("field", ["create", "replace"])
    def test_a_plan_with_something_to_create_or_replace_writes(self, field: str) -> None:
        changes: Dict[str, JsonValue] = {field: [an_item().model_dump(by_alias=True)]}
        assert a_plan(**changes).writes is True

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_plan().source = ImportSource.OPENSPEC

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_plan(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        exceptions: List[Type[SEInvalidImportPlanException]] = [
            SEImportPlanInvalidChanges,
            SEImportPlanInvalidCreate,
            SEImportPlanInvalidNotImported,
            SEImportPlanInvalidReplace,
            SEImportPlanInvalidSource,
            SEImportPlanInvalidUnchanged,
        ]
        for exception in exceptions:
            assert issubclass(exception, SEInvalidImportPlanException)
        assert issubclass(SEInvalidImportPlanException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        plan = ImportPlan(
            source=ImportSource.OPENSPEC,
            create=[an_item()],
            not_imported=[a_skipped_item()],
            changes=[a_change()],
        )
        assert ImportPlan.model_validate(plan.model_dump(by_alias=True)) == plan
        assert ImportPlan.model_validate_json(plan.model_dump_json(by_alias=True)) == plan
