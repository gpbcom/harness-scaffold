from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.company.reference.exception import (
    SECompanyReferenceInvalidText,
    SECompanyReferenceInvalidUrl,
    SECompanyReferenceInvalidVersion,
    SEInvalidCompanyReferenceException,
)
from hscaffold.model.core.config.company.reference.reference import CompanyReference


class TestCompanyReference:
    URL: ClassVar[str] = "https://example.com/acme/company.git"

    def a_mapping(self) -> Dict[str, JsonValue]:
        return {"url": self.URL, "version": "v1.2.0"}

    def test_defaults(self) -> None:
        with pytest.raises(ValidationError) as caught:
            CompanyReference.model_validate({})

        assert sorted(error["loc"][0] for error in caught.value.errors()) == ["url", "version"]

    def test_full_valid_construction(self) -> None:
        reference = CompanyReference.model_validate(self.a_mapping())

        assert reference.url == self.URL
        assert reference.version == "v1.2.0"

    @pytest.mark.parametrize(
        ("field", "error_type"),
        [("url", SECompanyReferenceInvalidUrl), ("version", SECompanyReferenceInvalidVersion)],
    )
    def test_none_becomes_the_default(self, field: str, error_type: Type[SEInvalidCompanyReferenceException]) -> None:
        data = self.a_mapping()
        data[field] = None

        with pytest.raises(error_type):
            CompanyReference.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "error_type"),
        [
            ("url", "", SECompanyReferenceInvalidUrl),
            ("url", "   ", SECompanyReferenceInvalidUrl),
            ("url", "https://example.com/a company.git", SECompanyReferenceInvalidUrl),
            ("url", 5, SECompanyReferenceInvalidUrl),
            ("version", "", SECompanyReferenceInvalidVersion),
            ("version", "main", SECompanyReferenceInvalidVersion),
            ("version", 5, SECompanyReferenceInvalidVersion),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, error_type: Type[SEInvalidCompanyReferenceException]
    ) -> None:
        data = self.a_mapping()
        data[field] = value

        with pytest.raises(error_type):
            CompanyReference.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self.a_mapping()
        data["branch"] = "main"

        with pytest.raises(ValidationError):
            CompanyReference.model_validate(data)

    def test_round_trip(self) -> None:
        reference = CompanyReference.model_validate(f"{self.URL}@v1.2.0")

        dumped = yaml.safe_load(yaml.safe_dump(reference.model_dump(mode="json")))

        assert CompanyReference.model_validate(dumped) == reference
        assert CompanyReference.model_validate(reference.text) == reference

    @pytest.mark.parametrize(
        ("text", "url", "version"),
        [
            ("https://example.com/acme/company.git@v1.2.0", "https://example.com/acme/company.git", "v1.2.0"),
            ("git@host:org/repo.git@v1.2.0", "git@host:org/repo.git", "v1.2.0"),
            ("ssh://git@host/org/repo.git@1.2.0", "ssh://git@host/org/repo.git", "1.2.0"),
            ("/srv/company@1.2", "/srv/company", "1.2"),
            ("/srv/company@1.0.0-next", "/srv/company", "1.0.0-next"),
        ],
    )
    def test_a_text_is_split_at_its_last_at_sign(self, text: str, url: str, version: str) -> None:
        reference = CompanyReference.model_validate(text)

        assert (reference.url, reference.version) == (url, version)
        assert reference.text == text

    @pytest.mark.parametrize("version", ["latest", "LATEST", "^1.2.0", "~1.2", ">=1.0.0", "1.x", "*", "1.0.0, 2.0.0"])
    def test_a_range_or_latest_is_refused(self, version: str) -> None:
        with pytest.raises(SECompanyReferenceInvalidVersion):
            CompanyReference.model_validate(f"{self.URL}@{version}")

    @pytest.mark.parametrize("text", ["", "/srv/company", "/srv/company@", "@v1.2.0"])
    def test_a_text_without_a_url_and_a_version_is_refused(self, text: str) -> None:
        with pytest.raises(SECompanyReferenceInvalidText):
            CompanyReference.model_validate(text)

    @pytest.mark.parametrize("scheme", ["http", "https"])
    def test_a_url_holding_a_password_is_refused_without_quoting_it(self, scheme: str) -> None:
        with pytest.raises(SECompanyReferenceInvalidUrl) as caught:
            CompanyReference.model_validate(f"{scheme}://user:s3cret-value@example.com/company.git@v1.2.0")

        assert "s3cret-value" not in str(caught.value)
