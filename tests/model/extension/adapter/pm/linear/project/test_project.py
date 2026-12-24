from __future__ import annotations

# Standard library imports
from typing import List, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.project.exception import (
    SEInvalidLinearProjectException,
    SELinearProjectInvalidId,
    SELinearProjectInvalidName,
    SELinearProjectInvalidState,
)
from hscaffold.model.extension.adapter.pm.linear.project.project import LinearProject


class TestLinearProject:
    VALID = {
        "id": "p-1",
        "name": "Phase 0",
        "state": "planned",
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in LinearProject.model_fields.values())
        with pytest.raises(ValidationError):
            LinearProject.model_validate({})

    def test_full_valid_construction(self) -> None:
        project = LinearProject.model_validate(self.VALID)
        assert project.id == "p-1"
        assert project.name == "Phase 0"
        assert project.state == "planned"
        assert LinearProject(id="p-1", name="Phase 0", state="planned") == project
        assert LinearProject.model_validate({"id": "  p-1  ", "name": "  Phase 0  ", "state": "  planned  "}) == project

    @pytest.mark.parametrize(
        ("key", "label", "exception"),
        [
            ("id", "id", SELinearProjectInvalidId),
            ("name", "name", SELinearProjectInvalidName),
            ("state", "state", SELinearProjectInvalidState),
        ],
    )
    def test_none_becomes_the_default(
        self, key: str, label: str, exception: Type[SEInvalidLinearProjectException]
    ) -> None:
        with pytest.raises(exception):
            LinearProject.model_validate({**self.VALID, key: None})

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["x"]])
    @pytest.mark.parametrize(
        ("key", "label", "exception"),
        [
            ("id", "id", SELinearProjectInvalidId),
            ("name", "name", SELinearProjectInvalidName),
            ("state", "state", SELinearProjectInvalidState),
        ],
    )
    def test_rejects_bad_values(
        self,
        key: str,
        label: str,
        exception: Type[SEInvalidLinearProjectException],
        value: Union[str, int, bool, List[str]],
    ) -> None:
        with pytest.raises(exception) as caught:
            LinearProject.model_validate({**self.VALID, key: value})
        assert caught.value.cause == f"Invalid {label}: {value!r}."
        assert caught.value.action.startswith("Must be ")
        assert isinstance(caught.value, SEInvalidLinearProjectException)
        assert isinstance(caught.value, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["colour", "token"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises((SEInvalidLinearProjectException, ValidationError)):
            LinearProject.model_validate({**self.VALID, key: "value"})

    def test_round_trip(self) -> None:
        project = LinearProject.model_validate(self.VALID)
        dumped = project.model_dump()
        assert set(dumped) == {"id", "name", "state"}
        assert LinearProject.model_validate(dumped) == project
        assert LinearProject.model_validate_json(project.model_dump_json()) == project

    def test_the_model_is_frozen(self) -> None:
        project = LinearProject.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            project.id = "other"
