from __future__ import annotations

from typing import Dict, Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.engine.managed.override.layer.exception import (
    SEInvalidOverrideLayerException,
    SEOverrideLayerInvalidHash,
    SEOverrideLayerInvalidPath,
)
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer

Values = Dict[str, str]


class TestOverrideLayer:
    @pytest.fixture
    def values(self) -> Values:
        return {"path": ".hscaffold/overrides/agents/planner.md", "hash": "sha256:" + "a" * 64}

    def test_defaults(self) -> None:
        for field in ("path", "hash"):
            assert OverrideLayer.model_fields[field].is_required()

    def test_full_valid_construction(self, values: Values) -> None:
        layer = OverrideLayer.model_validate(values)
        assert layer.path == values["path"]
        assert layer.hash == values["hash"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("path", SEOverrideLayerInvalidPath), ("hash", SEOverrideLayerInvalidHash)],
    )
    def test_none_becomes_the_default(
        self, values: Values, field: str, exception: Type[SEInvalidOverrideLayerException]
    ) -> None:
        with pytest.raises(exception):
            OverrideLayer.model_validate({**values, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SEOverrideLayerInvalidPath),
            ("path", "   ", SEOverrideLayerInvalidPath),
            ("path", "/etc/a.md", SEOverrideLayerInvalidPath),
            ("path", "\\etc\\a.md", SEOverrideLayerInvalidPath),
            ("path", "..", SEOverrideLayerInvalidPath),
            ("path", "../a.md", SEOverrideLayerInvalidPath),
            ("path", "a/../b.md", SEOverrideLayerInvalidPath),
            ("path", "a\\..\\b.md", SEOverrideLayerInvalidPath),
            ("path", 7, SEOverrideLayerInvalidPath),
            ("path", True, SEOverrideLayerInvalidPath),
            ("hash", "", SEOverrideLayerInvalidHash),
            ("hash", "a" * 64, SEOverrideLayerInvalidHash),
            ("hash", "sha256:" + "a" * 63, SEOverrideLayerInvalidHash),
            ("hash", "sha256:" + "a" * 65, SEOverrideLayerInvalidHash),
            ("hash", "sha256:" + "A" * 64, SEOverrideLayerInvalidHash),
            ("hash", "sha256:" + "g" * 64, SEOverrideLayerInvalidHash),
            ("hash", "sha1:" + "a" * 64, SEOverrideLayerInvalidHash),
            ("hash", "sha256:" + "a" * 64 + "\n0", SEOverrideLayerInvalidHash),
            ("hash", 7, SEOverrideLayerInvalidHash),
        ],
    )
    def test_rejects_bad_values(
        self, values: Values, field: str, value: JsonValue, exception: Type[SEInvalidOverrideLayerException]
    ) -> None:
        with pytest.raises(exception):
            OverrideLayer.model_validate({**values, field: value})

    def test_the_path_is_stripped(self, values: Values) -> None:
        values["path"] = "  agents/planner.md  "
        assert OverrideLayer.model_validate(values).path == "agents/planner.md"

    def test_a_backslash_of_the_path_is_read_as_a_slash(self, values: Values) -> None:
        values["path"] = "agents\\planner.md"
        assert OverrideLayer.model_validate(values).path == "agents/planner.md"

    def test_rejects_unknown_keys(self, values: Values) -> None:
        with pytest.raises(ValidationError):
            OverrideLayer.model_validate({**values, "colour": "red"})

    def test_round_trip(self, values: Values) -> None:
        layer = OverrideLayer.model_validate(values)
        assert OverrideLayer.model_validate(layer.model_dump(mode="json")) == layer

    def test_the_model_is_frozen(self, values: Values) -> None:
        layer = OverrideLayer.model_validate(values)
        with pytest.raises(ValidationError):
            layer.path = "other.md"
