from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.git.description.description import GitHostDescription
from hscaffold.model.extension.adapter.git.description.exception import (
    SEGitHostDescriptionInvalidCapabilities,
    SEGitHostDescriptionInvalidId,
    SEGitHostDescriptionInvalidInterfaceVersion,
)
from hscaffold.model.extension.adapter.git.enums import GitHostCapability


class TestGitHostDescription:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"id": "github", "interface_version": "1.0"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        description = GitHostDescription.model_validate(values)
        assert description.id == "github"
        assert description.interface_version == "1.0"
        assert description.capabilities == []

    def test_full_valid_construction(self) -> None:
        description = GitHostDescription.model_validate(
            {
                "id": " github ",
                "interface_version": " 1.0 ",
                "capabilities": ["pull-requests", GitHostCapability.LABELS, "branch-protection"],
            }
        )
        assert description.id == "github"
        assert description.interface_version == "1.0"
        assert description.capabilities == [
            GitHostCapability.PULL_REQUESTS,
            GitHostCapability.LABELS,
            GitHostCapability.BRANCH_PROTECTION,
        ]

    def test_none_becomes_the_default(self, values: Dict[str, JsonValue]) -> None:
        values["capabilities"] = None
        assert GitHostDescription.model_validate(values).capabilities == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", None, SEGitHostDescriptionInvalidId),
            ("id", "", SEGitHostDescriptionInvalidId),
            ("id", "   ", SEGitHostDescriptionInvalidId),
            ("id", 3, SEGitHostDescriptionInvalidId),
            ("interface_version", None, SEGitHostDescriptionInvalidInterfaceVersion),
            ("interface_version", "", SEGitHostDescriptionInvalidInterfaceVersion),
            ("interface_version", "  ", SEGitHostDescriptionInvalidInterfaceVersion),
            ("interface_version", 1, SEGitHostDescriptionInvalidInterfaceVersion),
            ("capabilities", ["unknown"], SEGitHostDescriptionInvalidCapabilities),
            ("capabilities", [3], SEGitHostDescriptionInvalidCapabilities),
            ("capabilities", "labels", SEGitHostDescriptionInvalidCapabilities),
            ("capabilities", ["labels", "labels"], SEGitHostDescriptionInvalidCapabilities),
            ("capabilities", ["labels", GitHostCapability.LABELS], SEGitHostDescriptionInvalidCapabilities),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            GitHostDescription.model_validate(values)

    @pytest.mark.parametrize("field", ["id", "interface_version"])
    def test_a_missing_required_field_is_refused(self, values: Dict[str, JsonValue], field: str) -> None:
        del values[field]
        refusals = (ValidationError, SEGitHostDescriptionInvalidId, SEGitHostDescriptionInvalidInterfaceVersion)
        with pytest.raises(refusals):
            GitHostDescription.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            GitHostDescription.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        description = GitHostDescription.model_validate({**values, "capabilities": ["labels", "workflows"]})
        assert GitHostDescription.model_validate(description.model_dump(mode="json")) == description
