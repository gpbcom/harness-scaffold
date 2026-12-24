from __future__ import annotations

# Standard library imports
from typing import List, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.organization.exception import (
    SEInvalidLinearOrganizationException,
    SELinearOrganizationInvalidUrlKey,
)
from hscaffold.model.extension.adapter.pm.linear.organization.organization import LinearOrganization


class TestLinearOrganization:
    VALID = {
        "urlKey": "acme",
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in LinearOrganization.model_fields.values())
        with pytest.raises(ValidationError):
            LinearOrganization.model_validate({})

    def test_full_valid_construction(self) -> None:
        organization = LinearOrganization.model_validate(self.VALID)
        assert organization.url_key == "acme"
        assert LinearOrganization(url_key="acme") == organization
        assert LinearOrganization.model_validate({"urlKey": "  acme  "}) == organization

    @pytest.mark.parametrize(
        ("key", "label", "exception"),
        [
            ("urlKey", "url key", SELinearOrganizationInvalidUrlKey),
        ],
    )
    def test_none_becomes_the_default(
        self, key: str, label: str, exception: Type[SEInvalidLinearOrganizationException]
    ) -> None:
        with pytest.raises(exception):
            LinearOrganization.model_validate({**self.VALID, key: None})

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["x"]])
    @pytest.mark.parametrize(
        ("key", "label", "exception"),
        [
            ("urlKey", "url key", SELinearOrganizationInvalidUrlKey),
        ],
    )
    def test_rejects_bad_values(
        self,
        key: str,
        label: str,
        exception: Type[SEInvalidLinearOrganizationException],
        value: Union[str, int, bool, List[str]],
    ) -> None:
        with pytest.raises(exception) as caught:
            LinearOrganization.model_validate({**self.VALID, key: value})
        assert caught.value.cause == f"Invalid {label}: {value!r}."
        assert caught.value.action.startswith("Must be ")
        assert isinstance(caught.value, SEInvalidLinearOrganizationException)
        assert isinstance(caught.value, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["colour", "token"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises((SEInvalidLinearOrganizationException, ValidationError)):
            LinearOrganization.model_validate({**self.VALID, key: "value"})

    def test_round_trip(self) -> None:
        organization = LinearOrganization.model_validate(self.VALID)
        dumped = organization.model_dump()
        assert set(dumped) == {"urlKey"}
        assert LinearOrganization.model_validate(dumped) == organization
        assert LinearOrganization.model_validate_json(organization.model_dump_json()) == organization

    def test_the_model_is_frozen(self) -> None:
        organization = LinearOrganization.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            organization.url_key = "other"
