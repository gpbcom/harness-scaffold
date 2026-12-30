from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

import hscaffold.model.extension.adapter.capture.settings.exception as package
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.capture.settings.exception import (
    SECaptureSettingsInvalidBaseUrl,
    SECaptureSettingsInvalidExecutable,
    SECaptureSettingsInvalidLimit,
    SEInvalidCaptureSettingsException,
)
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings


class TestCaptureSettings:
    def test_defaults(self) -> None:
        settings = CaptureSettings()

        assert CaptureSettings.LIMIT_MIN == 1
        assert settings.executable is None
        assert settings.base_url is None
        assert settings.limit == 1

    def test_full_valid_construction(self) -> None:
        settings = CaptureSettings.model_validate(
            {"executable": "  /usr/bin/chromium ", "base_url": " http://localhost:3000/app ", "limit": 4}
        )

        assert settings.executable == "/usr/bin/chromium"
        assert settings.base_url == "http://localhost:3000/app"
        assert settings.limit == 4

    @pytest.mark.parametrize("url", ["http://localhost", "https://example.test:8443", "http://127.0.0.1:80/"])
    def test_an_http_or_https_address_with_a_host_is_kept(self, url: str) -> None:
        assert CaptureSettings.model_validate({"base_url": url}).base_url == url

    @pytest.mark.parametrize(("field", "default"), [("executable", None), ("base_url", None), ("limit", 1)])
    def test_none_becomes_the_default(self, field: str, default: Union[int, None]) -> None:
        assert getattr(CaptureSettings.model_validate({field: None}), field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("executable", "", SECaptureSettingsInvalidExecutable),
            ("executable", "   ", SECaptureSettingsInvalidExecutable),
            ("executable", True, SECaptureSettingsInvalidExecutable),
            ("executable", 7, SECaptureSettingsInvalidExecutable),
            ("base_url", "", SECaptureSettingsInvalidBaseUrl),
            ("base_url", "localhost:3000", SECaptureSettingsInvalidBaseUrl),
            ("base_url", "/app", SECaptureSettingsInvalidBaseUrl),
            ("base_url", "ftp://example.test", SECaptureSettingsInvalidBaseUrl),
            ("base_url", "file:///tmp/page.html", SECaptureSettingsInvalidBaseUrl),
            ("base_url", "http://", SECaptureSettingsInvalidBaseUrl),
            ("base_url", "https:///app", SECaptureSettingsInvalidBaseUrl),
            ("base_url", "http://:8080", SECaptureSettingsInvalidBaseUrl),
            ("base_url", True, SECaptureSettingsInvalidBaseUrl),
            ("base_url", 7, SECaptureSettingsInvalidBaseUrl),
            ("limit", True, SECaptureSettingsInvalidLimit),
            ("limit", False, SECaptureSettingsInvalidLimit),
            ("limit", 0, SECaptureSettingsInvalidLimit),
            ("limit", -1, SECaptureSettingsInvalidLimit),
            ("limit", "2", SECaptureSettingsInvalidLimit),
            ("limit", 1.5, SECaptureSettingsInvalidLimit),
        ],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: Union[str, int, float, bool],
        exception: Type[SEInvalidCaptureSettingsException],
    ) -> None:
        with pytest.raises(exception):
            CaptureSettings.model_validate({field: value})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("executable", 7, SECaptureSettingsInvalidExecutable),
            ("base_url", "ftp://example.test", SECaptureSettingsInvalidBaseUrl),
            ("limit", 0, SECaptureSettingsInvalidLimit),
        ],
    )
    def test_a_refusal_names_the_field_and_the_value(
        self,
        field: str,
        value: Union[str, int],
        exception: Type[SEInvalidCaptureSettingsException],
    ) -> None:
        with pytest.raises(exception) as raised:
            CaptureSettings.model_validate({field: value})

        assert raised.value.cause == f"Invalid {field}: {value!r}."
        assert raised.value.action.startswith("Must be ")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CaptureSettings.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        values: Dict[str, Union[str, int]] = {
            "executable": "/usr/bin/chromium",
            "base_url": "https://example.test",
            "limit": 2,
        }
        settings = CaptureSettings.model_validate(values)

        assert CaptureSettings.model_validate(settings.model_dump()) == settings

    def test_the_model_is_frozen(self) -> None:
        settings = CaptureSettings()

        with pytest.raises(ValidationError):
            settings.limit = 2

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidCaptureSettingsException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [SECaptureSettingsInvalidBaseUrl, SECaptureSettingsInvalidExecutable, SECaptureSettingsInvalidLimit],
    )
    def test_each_field_exception_subclasses_the_model_base(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidCaptureSettingsException)

    def test_the_exception_package_exports_every_class_in_a_sorted_list(self) -> None:
        assert package.__all__ == [
            "SECaptureSettingsInvalidBaseUrl",
            "SECaptureSettingsInvalidExecutable",
            "SECaptureSettingsInvalidLimit",
            "SEInvalidCaptureSettingsException",
        ]
