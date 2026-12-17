from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.exception import (
    SEInvalidPackLockException,
    SEPackLockDuplicatePin,
    SEPackLockInvalidPacks,
)
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.exception import SEPackPinInvalidName
from hscaffold.model.extension.registry.source.pin.pin import PackPin

HASH = "sha256:" + "cd" * 32


def a_pin(kind: str = "rule", name: str = "alpha", version: str = "1.0.0") -> PackPin:
    return PackPin.model_validate(
        {
            "kind": kind,
            "name": name,
            "source": "https://example.com/packs.git",
            "version": version,
            "engine": ">=0.4",
            "signature": "unsigned",
            "hash": HASH,
        }
    )


def keys(lock: PackLock) -> List[str]:
    return [f"{pin.kind.value}/{pin.name}" for pin in lock.packs]


class TestPackLock:
    def test_defaults(self) -> None:
        assert PackLock().packs == []

    def test_full_valid_construction(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin("agent", "bob"), a_pin("rule", "alpha")]})
        assert keys(lock) == ["agent/bob", "rule/alpha"]

    def test_a_mapping_item_is_validated_as_a_pin(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin().model_dump()]})
        assert lock.packs == [a_pin()]

    def test_none_becomes_the_default(self) -> None:
        assert PackLock.model_validate({"packs": None}).packs == []

    @pytest.mark.parametrize("value", ["rule", 7, {"a": 1}, True])
    def test_rejects_bad_values(self, value: Union[str, int, bool, Dict[str, int]]) -> None:
        with pytest.raises(SEPackLockInvalidPacks):
            PackLock.model_validate({"packs": value})

    def test_a_bad_mapping_item_raises_the_pin_exception(self) -> None:
        item = a_pin().model_dump()
        item["name"] = "Bad_Name"
        with pytest.raises(SEPackPinInvalidName):
            PackLock.model_validate({"packs": [item]})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackLock.model_validate({"packs": [], "colour": "red"})

    def test_round_trip(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin(), a_pin("agent", "bob")]})
        assert PackLock.model_validate(lock.model_dump()) == lock

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            PackLock().packs = []

    def test_two_pins_of_one_kind_and_name_are_refused(self) -> None:
        with pytest.raises(SEPackLockDuplicatePin) as caught:
            PackLock.model_validate({"packs": [a_pin(version="1.0.0"), a_pin(version="2.0.0")]})
        assert "rule" in str(caught.value)
        assert "alpha" in str(caught.value)

    def test_the_same_name_in_two_kinds_is_not_a_duplicate(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin("rule", "x"), a_pin("agent", "x")]})
        assert keys(lock) == ["agent/x", "rule/x"]

    def test_pins_are_kept_sorted_by_kind_then_name(self) -> None:
        pins = [a_pin("workflow", "a"), a_pin("rule", "z"), a_pin("rule", "b"), a_pin("agent", "m")]
        lock = PackLock.model_validate({"packs": pins})
        assert keys(lock) == ["agent/m", "rule/b", "rule/z", "workflow/a"]

    def test_find_returns_the_pin_of_a_kind_and_name(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin("rule", "x"), a_pin("agent", "x", "3.0")]})
        assert lock.find(PackKind.AGENT, "x") == a_pin("agent", "x", "3.0")

    @pytest.mark.parametrize(("kind", "name"), [(PackKind.RULE, "missing"), (PackKind.LANGUAGE, "alpha")])
    def test_find_returns_none_when_the_pin_is_absent(self, kind: PackKind, name: str) -> None:
        assert PackLock.model_validate({"packs": [a_pin()]}).find(kind, name) is None

    def test_with_pin_adds_a_pin_in_order(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin("rule", "b")]}).with_pin(a_pin("rule", "a"))
        assert keys(lock) == ["rule/a", "rule/b"]

    def test_with_pin_replaces_the_pin_of_the_same_kind_and_name(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin(version="1.0.0")]})
        updated = lock.with_pin(a_pin(version="2.0.0"))
        assert [pin.version for pin in updated.packs] == ["2.0.0"]

    def test_with_pin_leaves_the_original_lock_unchanged(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin(version="1.0.0")]})
        lock.with_pin(a_pin(version="2.0.0"))
        assert lock.packs[0].version == "1.0.0"

    def test_without_removes_the_pin(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin("rule", "a"), a_pin("rule", "b")]})
        assert keys(lock.without(PackKind.RULE, "a")) == ["rule/b"]

    def test_without_an_absent_pin_gives_an_equal_lock(self) -> None:
        lock = PackLock.model_validate({"packs": [a_pin()]})
        assert lock.without(PackKind.AGENT, "nothing") == lock

    @pytest.mark.parametrize("exception", [SEPackLockDuplicatePin, SEPackLockInvalidPacks])
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidPackLockException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackLockException)
        assert error.exit_code == ExitCode.USAGE

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidPackLockException, SEInvalidModelException)
