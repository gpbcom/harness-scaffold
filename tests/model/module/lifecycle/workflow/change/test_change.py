from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.module.lifecycle.workflow.change.change import PackChange
from hscaffold.model.module.lifecycle.workflow.change.exception import (
    SEInvalidPackChangeException,
    SEPackChangeInvalidCurrent,
    SEPackChangeInvalidDifferences,
    SEPackChangeInvalidPreview,
    SEPackChangeMismatch,
)

PIN = {
    "kind": "rule",
    "name": "alpha",
    "source": "https://example.com/packs.git",
    "version": "1.0.0",
    "engine": ">=0.4",
    "signature": "unsigned",
    "hash": "sha256:" + "ab" * 32,
}
OFFERED = {**PIN, "version": "1.1.0", "hash": "sha256:" + "cd" * 32, "previous": "1.0.0"}

Values = Dict[str, Union[PackPin, PackPreview, Dict[str, str], List[str], str, int, None]]


class TestPackChange:
    @pytest.fixture
    def preview(self, tmp_path: Path) -> PackPreview:
        return PackPreview.model_validate(
            {"pin": PackPin.model_validate(OFFERED), "files": ["pack.yaml"], "checkout": tmp_path}
        )

    @pytest.fixture
    def values(self, preview: PackPreview) -> Values:
        return {"preview": preview, "current": PackPin.model_validate(PIN)}

    def test_defaults(self, values: Values) -> None:
        assert PackChange.model_validate(values).differences == []

    @pytest.mark.parametrize("missing", ["preview", "current"])
    def test_a_missing_required_field_is_refused(self, values: Values, missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            PackChange.model_validate(values)

    def test_full_valid_construction(self, values: Values, preview: PackPreview) -> None:
        values["differences"] = [" rules/a.md changed ", "rules/b.md added"]
        change = PackChange.model_validate(values)
        assert change.preview == preview
        assert change.current == PackPin.model_validate(PIN)
        assert change.differences == ["rules/a.md changed", "rules/b.md added"]

    def test_mappings_validate_as_the_preview_and_the_pin(self, tmp_path: Path) -> None:
        change = PackChange.model_validate(
            {
                "preview": {"pin": dict(OFFERED), "files": ["pack.yaml"], "checkout": str(tmp_path)},
                "current": dict(PIN),
            }
        )
        assert isinstance(change.preview, PackPreview)
        assert isinstance(change.current, PackPin)
        assert change.preview.checkout == tmp_path

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["differences"] = None
        assert PackChange.model_validate(values).differences == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("preview", None, SEPackChangeInvalidPreview),
            ("preview", "alpha", SEPackChangeInvalidPreview),
            ("preview", 7, SEPackChangeInvalidPreview),
            ("current", None, SEPackChangeInvalidCurrent),
            ("current", "alpha", SEPackChangeInvalidCurrent),
            ("current", 7, SEPackChangeInvalidCurrent),
            ("differences", "rules/a.md changed", SEPackChangeInvalidDifferences),
            ("differences", 7, SEPackChangeInvalidDifferences),
            ("differences", [""], SEPackChangeInvalidDifferences),
            ("differences", ["a", "  "], SEPackChangeInvalidDifferences),
            ("differences", [7], SEPackChangeInvalidDifferences),
            ("differences", [None], SEPackChangeInvalidDifferences),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, List[str], None],
        exception: Type[SEInvalidPackChangeException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception) as caught:
            PackChange.model_validate(values)
        assert caught.value.cause.startswith(f"Invalid {field}: ")
        assert caught.value.action.startswith("Must be")

    @pytest.mark.parametrize(("field", "value"), [("kind", "workflow"), ("name", "beta")])
    def test_a_preview_of_another_pack_than_the_current_pin_is_refused(
        self, values: Values, field: str, value: str
    ) -> None:
        values["current"] = PackPin.model_validate({**PIN, field: value})
        with pytest.raises(SEPackChangeMismatch):
            PackChange.model_validate(values)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PackChange.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        values["differences"] = ["rules/a.md changed"]
        change = PackChange.model_validate(values)
        assert PackChange.model_validate(change.model_dump()) == change

    def test_the_model_is_frozen(self, values: Values) -> None:
        change = PackChange.model_validate(values)
        with pytest.raises(ValidationError):
            change.differences = ["x"]

    @pytest.mark.parametrize(
        "exception",
        [
            SEPackChangeInvalidCurrent,
            SEPackChangeInvalidDifferences,
            SEPackChangeInvalidPreview,
            SEPackChangeMismatch,
        ],
    )
    def test_every_exception_belongs_to_the_invalid_model_family(
        self, exception: Type[SEInvalidPackChangeException]
    ) -> None:
        assert issubclass(exception, SEInvalidPackChangeException)
        assert issubclass(exception, SEInvalidModelException)
