from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.exception import (
    SEInvalidPackPreviewException,
    SEPackPreviewInvalidCheckout,
    SEPackPreviewInvalidFiles,
    SEPackPreviewInvalidHomepage,
    SEPackPreviewInvalidLicenceChanged,
    SEPackPreviewInvalidPin,
    SEPackPreviewInvalidPreviousLicence,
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

SOURCE_LINE = "source: https://example.com/packs.git"
HOMEPAGE = "https://example.org/alpha"
INDEX = "https://example.org/index@2026.12"

Values = Dict[str, Union[Dict[str, Optional[str]], List[str], PackPin, str, int, Path, None]]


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

    def test_the_licence_fields_default_to_nothing_changed(self, values: Values) -> None:
        preview = PackPreview.model_validate(values)
        assert preview.homepage is None
        assert preview.previous_licence is None
        assert preview.licence_changed is False
        assert PackPreview.NOT_STATED == "not stated"

    def test_none_for_licence_changed_becomes_false(self, values: Values) -> None:
        values["licence_changed"] = None
        assert PackPreview.model_validate(values).licence_changed is False

    @pytest.mark.parametrize("field", ["homepage", "previous_licence"])
    def test_none_for_the_homepage_or_the_previous_licence_stays_none(self, values: Values, field: str) -> None:
        values[field] = None
        assert getattr(PackPreview.model_validate(values), field) is None

    @pytest.mark.parametrize(
        "previous_licence", ["not stated", "MIT", "MIT OR Apache-2.0", "proprietary https://example.org/terms"]
    )
    def test_a_previous_licence_is_not_stated_spdx_or_proprietary(self, values: Values, previous_licence: str) -> None:
        values["previous_licence"] = previous_licence
        assert PackPreview.model_validate(values).previous_licence == previous_licence

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("homepage", "", SEPackPreviewInvalidHomepage),
            ("homepage", 7, SEPackPreviewInvalidHomepage),
            ("homepage", "example.org", SEPackPreviewInvalidHomepage),
            ("homepage", "https://user:token@example.org", SEPackPreviewInvalidHomepage),
            ("previous_licence", "", SEPackPreviewInvalidPreviousLicence),
            ("previous_licence", 7, SEPackPreviewInvalidPreviousLicence),
            ("previous_licence", "see the file", SEPackPreviewInvalidPreviousLicence),
            ("licence_changed", "true", SEPackPreviewInvalidLicenceChanged),
            ("licence_changed", "", SEPackPreviewInvalidLicenceChanged),
            ("licence_changed", 0, SEPackPreviewInvalidLicenceChanged),
            ("licence_changed", 1, SEPackPreviewInvalidLicenceChanged),
        ],
    )
    def test_a_bad_licence_or_homepage_value_is_refused(
        self,
        values: Values,
        field: str,
        value: Union[str, int],
        exception: Type[SEInvalidPackPreviewException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PackPreview.model_validate(values)

    def test_a_preview_with_the_licence_fields_round_trips(self, values: Values) -> None:
        values["pin"] = {**PIN, "licence": "MIT", "index": INDEX}
        values["homepage"] = HOMEPAGE
        values["previous_licence"] = "Apache-2.0"
        values["licence_changed"] = True
        preview = PackPreview.model_validate(values)
        assert PackPreview.model_validate(preview.model_dump()) == preview

    def test_the_terms_of_a_pack_without_a_licence_say_it_is_not_stated(self, values: Values) -> None:
        assert PackPreview.model_validate(values).terms() == [SOURCE_LINE, "licence: not stated"]

    def test_the_terms_name_the_licence_and_the_homepage(self, values: Values) -> None:
        values["pin"] = {**PIN, "licence": "MIT"}
        values["homepage"] = HOMEPAGE
        assert PackPreview.model_validate(values).terms() == [SOURCE_LINE, "licence: MIT", f"homepage: {HOMEPAGE}"]

    def test_the_terms_of_a_pin_with_an_index_name_it(self, values: Values) -> None:
        values["pin"] = {**PIN, "index": INDEX}
        assert PackPreview.model_validate(values).terms() == [SOURCE_LINE, f"index: {INDEX}", "licence: not stated"]

    @pytest.mark.parametrize(
        ("previous_licence", "licence", "last_lines"),
        [
            ("MIT", "Apache-2.0", ["licence: Apache-2.0", "licence changed: MIT -> Apache-2.0"]),
            (None, "MIT", ["licence: MIT", "licence changed: not stated -> MIT"]),
            ("not stated", "MIT", ["licence: MIT", "licence changed: not stated -> MIT"]),
            ("MIT", None, ["licence: not stated", "licence changed: MIT -> not stated"]),
        ],
    )
    def test_the_terms_tell_a_licence_change(
        self, values: Values, previous_licence: Optional[str], licence: Optional[str], last_lines: List[str]
    ) -> None:
        values["pin"] = {**PIN, "licence": licence}
        values["previous_licence"] = previous_licence
        values["licence_changed"] = True
        assert PackPreview.model_validate(values).terms() == [SOURCE_LINE, *last_lines]

    def test_the_terms_stay_silent_about_an_unchanged_licence(self, values: Values) -> None:
        values["pin"] = {**PIN, "licence": "MIT"}
        values["previous_licence"] = "MIT"
        assert PackPreview.model_validate(values).terms() == [SOURCE_LINE, "licence: MIT"]

    def test_the_terms_keep_their_order(self, values: Values) -> None:
        values["pin"] = {**PIN, "licence": "Apache-2.0", "index": INDEX}
        values["homepage"] = HOMEPAGE
        values["previous_licence"] = "MIT"
        values["licence_changed"] = True
        assert PackPreview.model_validate(values).terms() == [
            SOURCE_LINE,
            f"index: {INDEX}",
            "licence: Apache-2.0",
            f"homepage: {HOMEPAGE}",
            "licence changed: MIT -> Apache-2.0",
        ]

    @pytest.mark.parametrize(
        "exception",
        [SEPackPreviewInvalidHomepage, SEPackPreviewInvalidLicenceChanged, SEPackPreviewInvalidPreviousLicence],
    )
    def test_the_licence_exceptions_are_usage_errors_of_the_model(
        self, exception: Type[SEInvalidPackPreviewException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackPreviewException)
        assert error.exit_code == ExitCode.USAGE
