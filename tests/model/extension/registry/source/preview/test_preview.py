from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.exception import (
    SEInvalidPackPreviewException,
    SEPackPreviewInvalidCheckout,
    SEPackPreviewInvalidFiles,
    SEPackPreviewInvalidPin,
)
from hscaffold.model.extension.registry.source.preview.preview import PackPreview

PIN = {
    "kind": "rule",
    "name": "alpha",
    "source": "https://example.com/packs.git",
    "version": "1.0.0",
    "engine": ">=0.4",
    "signature": "unsigned",
    "hash": "sha256:" + "ef" * 32,
}

Values = Dict[str, Union[Dict[str, str], List[str], PackPin, str, int, Path, None]]


class TestPackPreview:
    @pytest.fixture
    def values(self) -> Values:
        return {"pin": dict(PIN), "files": ["rules/a.md", "pack.yaml"], "checkout": "/tmp/checkout"}

    @pytest.mark.parametrize("missing", ["pin", "files", "checkout"])
    def test_a_missing_required_field_is_refused(self, values: Values, missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            PackPreview.model_validate(values)

    def test_defaults(self, values: Values) -> None:
        preview = PackPreview.model_validate(values)
        assert preview.pin == PackPin.model_validate(PIN)

    def test_full_valid_construction(self, values: Values) -> None:
        preview = PackPreview.model_validate(values)
        assert isinstance(preview.pin, PackPin)
        assert preview.files == ["pack.yaml", "rules/a.md"]
        assert preview.checkout == Path("/tmp/checkout")

    def test_a_pin_given_as_a_model_is_kept(self, values: Values) -> None:
        pin = PackPin.model_validate(PIN)
        values["pin"] = pin
        assert PackPreview.model_validate(values).pin == pin

    def test_none_for_the_required_files_is_refused(self, values: Values) -> None:
        values["files"] = None
        with pytest.raises(SEPackPreviewInvalidFiles):
            PackPreview.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pin", None, SEPackPreviewInvalidPin),
            ("pin", "alpha", SEPackPreviewInvalidPin),
            ("pin", 7, SEPackPreviewInvalidPin),
            ("files", [], SEPackPreviewInvalidFiles),
            ("files", "pack.yaml", SEPackPreviewInvalidFiles),
            ("files", [""], SEPackPreviewInvalidFiles),
            ("files", ["a", "  "], SEPackPreviewInvalidFiles),
            ("files", ["/etc/passwd"], SEPackPreviewInvalidFiles),
            ("files", ["../outside"], SEPackPreviewInvalidFiles),
            ("files", ["a/../../outside"], SEPackPreviewInvalidFiles),
            ("files", [7], SEPackPreviewInvalidFiles),
            ("checkout", "", SEPackPreviewInvalidCheckout),
            ("checkout", "   ", SEPackPreviewInvalidCheckout),
            ("checkout", 7, SEPackPreviewInvalidCheckout),
            ("checkout", None, SEPackPreviewInvalidCheckout),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, List[str], None],
        exception: Type[SEInvalidPackPreviewException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PackPreview.model_validate(values)

    def test_a_bad_pin_mapping_raises_the_pin_exception_or_the_preview_one(self, values: Values) -> None:
        values["pin"] = {**PIN, "version": "latest"}
        with pytest.raises(SEInvalidModelException):
            PackPreview.model_validate(values)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PackPreview.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        preview = PackPreview.model_validate(values)
        assert PackPreview.model_validate(preview.model_dump()) == preview

    def test_the_model_is_frozen(self, values: Values) -> None:
        preview = PackPreview.model_validate(values)
        with pytest.raises(ValidationError):
            preview.files = ["x"]

    def test_files_are_sorted_and_unique(self, values: Values) -> None:
        values["files"] = ["b.md", "a.md", "b.md", "dir/c.md"]
        assert PackPreview.model_validate(values).files == ["a.md", "b.md", "dir/c.md"]

    def test_a_checkout_given_as_a_path_is_kept(self, values: Values) -> None:
        values["checkout"] = Path("/var/tmp/pack")
        assert PackPreview.model_validate(values).checkout == Path("/var/tmp/pack")

    def test_a_checkout_given_as_a_str_becomes_a_path(self, values: Values) -> None:
        values["checkout"] = "/var/tmp/pack"
        assert isinstance(PackPreview.model_validate(values).checkout, Path)

    @pytest.mark.parametrize(
        "exception",
        [SEPackPreviewInvalidCheckout, SEPackPreviewInvalidFiles, SEPackPreviewInvalidPin],
    )
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidPackPreviewException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackPreviewException)
        assert error.exit_code == ExitCode.USAGE

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidPackPreviewException, SEInvalidModelException)
