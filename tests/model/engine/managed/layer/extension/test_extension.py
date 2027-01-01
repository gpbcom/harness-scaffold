from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.base.exception import SEInvalidPackBaseException
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.exception import (
    SEInvalidPackExtensionException,
    SEPackExtensionDuplicateChange,
    SEPackExtensionInvalidBase,
    SEPackExtensionInvalidChanges,
    SEPackExtensionInvalidEngine,
    SEPackExtensionInvalidExtends,
    SEPackExtensionInvalidName,
    SEPackExtensionInvalidVersion,
)
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension


class TestPackExtension:
    def _a_document(self) -> Dict[str, JsonValue]:
        return {"name": "team", "version": "1.0", "engine": ">=0.4", "extends": "default@>=1,<2"}

    def _an_extension(self) -> PackExtension:
        changes: List[JsonValue] = [
            {"operation": "change", "key": "build", "fields": {"tier": "low", "rounds": 2}},
            {"operation": "append", "key": "planner", "fields": {"instructions": "Be brief."}},
            {"operation": "replace", "key": "review", "fields": {"tier": "high"}},
            {"operation": "remove", "key": "lint"},
        ]
        return PackExtension.model_validate({**self._a_document(), "changes": changes})

    def test_defaults(self) -> None:
        extension = PackExtension.model_validate(self._a_document())

        assert PackExtension.KEY == "extends"
        assert PackExtension.NAME_PATTERN == r"[a-z0-9]+(-[a-z0-9]+)*"
        assert PackExtension.VERSION_PATTERN == r"\d+(\.\d+)*"
        assert extension.base is None
        assert extension.changes == []
        with pytest.raises(ValidationError):
            PackExtension.model_validate({})

    def test_full_valid_construction(self) -> None:
        change = LayerChange(operation=LayerOperation.REMOVE, key="lint")

        extension = PackExtension.model_validate(
            {
                "name": "team",
                "version": "1.2.0",
                "engine": ">= 0.4, <0.6",
                "extends": {"name": "default", "range": ">=1,<2"},
                "base": "1.4.0",
                "changes": [change],
            }
        )

        assert extension.name == "team"
        assert extension.version == "1.2.0"
        assert extension.engine == ">=0.4,<0.6"
        assert extension.extends == PackBase(name="default", range=">=1,<2")
        assert extension.base == "1.4.0"
        assert extension.changes == [change]

    def test_none_becomes_the_default(self) -> None:
        extension = PackExtension.model_validate({**self._a_document(), "base": None, "changes": None})

        assert extension.base is None
        assert extension.changes == []

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("name", None, SEPackExtensionInvalidName),
            ("name", "", SEPackExtensionInvalidName),
            ("name", "My_Pack", SEPackExtensionInvalidName),
            ("name", "team-", SEPackExtensionInvalidName),
            ("name", 5, SEPackExtensionInvalidName),
            ("version", None, SEPackExtensionInvalidVersion),
            ("version", "", SEPackExtensionInvalidVersion),
            ("version", "v1", SEPackExtensionInvalidVersion),
            ("version", "1.", SEPackExtensionInvalidVersion),
            ("version", 1, SEPackExtensionInvalidVersion),
            ("engine", None, SEPackExtensionInvalidEngine),
            ("engine", "0.4", SEPackExtensionInvalidEngine),
            ("engine", 4, SEPackExtensionInvalidEngine),
            ("extends", None, SEPackExtensionInvalidExtends),
            ("extends", "default", SEPackExtensionInvalidExtends),
            ("extends", "Default@>=1", SEPackExtensionInvalidExtends),
            ("extends", "default@one", SEPackExtensionInvalidExtends),
            ("extends", 5, SEPackExtensionInvalidExtends),
            ("base", "", SEPackExtensionInvalidBase),
            ("base", ">=1", SEPackExtensionInvalidBase),
            ("base", 1, SEPackExtensionInvalidBase),
            ("changes", "lint", SEPackExtensionInvalidChanges),
            ("changes", {"operation": "remove", "key": "lint"}, SEPackExtensionInvalidChanges),
            ("changes", 5, SEPackExtensionInvalidChanges),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, error: Type[SEInvalidPackExtensionException]
    ) -> None:
        with pytest.raises(error):
            PackExtension.model_validate({**self._a_document(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackExtension.model_validate({**self._a_document(), "colour": "red"})

    def test_round_trip(self) -> None:
        extension = self._an_extension().with_base("1.4.0")

        dumped: Dict[str, JsonValue] = extension.model_dump(mode="json", by_alias=True)

        assert dumped["extends"] == "default@>=1,<2"
        assert PackExtension.model_validate(dumped) == extension

    def test_an_invalid_base_keeps_the_error_of_the_base(self) -> None:
        with pytest.raises(SEPackExtensionInvalidExtends) as caught:
            PackExtension.model_validate({**self._a_document(), "extends": "default"})

        assert isinstance(caught.value.__cause__, SEInvalidPackBaseException)

    def test_two_changes_with_one_key_are_refused(self) -> None:
        changes: List[JsonValue] = [
            {"operation": "change", "key": "build", "fields": {"tier": "low"}},
            {"operation": "remove", "key": "build"},
        ]

        with pytest.raises(SEPackExtensionDuplicateChange):
            PackExtension.model_validate({**self._a_document(), "changes": changes})

    def test_with_base_returns_a_copy_merged_with_that_version(self) -> None:
        extension = self._an_extension()

        merged = extension.with_base("1.4.0")

        assert merged.base == "1.4.0"
        assert merged.changes == extension.changes
        assert merged.extends == extension.extends
        assert extension.base is None

    def test_without_drops_the_whole_change_of_a_key(self) -> None:
        extension = self._an_extension()

        kept = extension.without("build")

        assert [change.key for change in kept.changes] == ["planner", "review", "lint"]
        assert len(extension.changes) == 4

    @pytest.mark.parametrize("key", ["review", "lint"])
    def test_without_a_setting_drops_a_change_that_is_no_change_or_append(self, key: str) -> None:
        kept = self._an_extension().without(key, "tier")

        assert key not in [change.key for change in kept.changes]
        assert len(kept.changes) == 3

    def test_without_drops_one_field_of_a_change(self) -> None:
        extension = self._an_extension()

        kept = extension.without("build", "tier")

        assert kept.changes[0].key == "build"
        assert kept.changes[0].fields == [JsonEntry(key="rounds", value=2)]
        assert kept.changes[1:] == extension.changes[1:]
        assert extension.changes[0].fields == [JsonEntry(key="tier", value="low"), JsonEntry(key="rounds", value=2)]

    @pytest.mark.parametrize(("key", "setting"), [("planner", "instructions"), ("build", "rounds")])
    def test_without_drops_a_change_once_no_field_is_left(self, key: str, setting: str) -> None:
        extension = self._an_extension().without("build", "tier")

        kept = extension.without(key, setting)

        assert key not in [change.key for change in kept.changes]
        assert len(kept.changes) == 3

    def test_without_an_unknown_key_returns_an_equal_copy(self) -> None:
        extension = self._an_extension()

        assert extension.without("absent") == extension
        assert extension.without("absent", "tier") == extension

    def test_an_extension_cannot_be_changed_after_construction(self) -> None:
        extension = self._an_extension()

        with pytest.raises(ValidationError):
            extension.name = "other"

    @pytest.mark.parametrize(
        "error",
        [
            SEPackExtensionDuplicateChange,
            SEPackExtensionInvalidBase,
            SEPackExtensionInvalidChanges,
            SEPackExtensionInvalidEngine,
            SEPackExtensionInvalidExtends,
            SEPackExtensionInvalidName,
            SEPackExtensionInvalidVersion,
        ],
    )
    def test_each_exception_is_an_invalid_model_exception(self, error: Type[SEInvalidPackExtensionException]) -> None:
        assert issubclass(error, SEInvalidPackExtensionException)
        assert issubclass(SEInvalidPackExtensionException, SEInvalidModelException)
