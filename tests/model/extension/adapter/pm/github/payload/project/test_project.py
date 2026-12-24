from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.project.project import ProjectNode
from hscaffold.model.extension.adapter.pm.github.payload.project.exception import (
    SEInvalidProjectPayloadException,
    SEProjectPayloadInvalidProjectV2,
)
from hscaffold.model.extension.adapter.pm.github.payload.project.project import ProjectPayload
from tests.model.extension.adapter.pm.github.helpers import a_project


class TestProjectPayload:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidProjectPayloadException, ValidationError)):
            ProjectPayload.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = ProjectPayload.model_validate({"projectV2": a_project()})
        by_name = ProjectPayload(project_v2=ProjectNode.model_validate(a_project()))
        assert by_key == by_name
        assert by_key.project_v2.id == "project-1"
        assert by_key.project_v2.title == "Roadmap"
        assert by_key.project_v2.url == "https://github.com/orgs/octo-org/projects/1"
        assert by_key.project_v2.field is not None
        assert by_key.project_v2.field.id == "status-field"
        assert [option.name for option in by_key.project_v2.field.options] == ["Backlog", "Ready"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEProjectPayloadInvalidProjectV2):
            ProjectPayload.model_validate({"projectV2": None})

    @pytest.mark.parametrize("value", [[], "x", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEProjectPayloadInvalidProjectV2) as raised:
            ProjectPayload.model_validate({"projectV2": value})
        assert isinstance(raised.value, SEInvalidProjectPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ProjectPayload.model_validate({"projectV2": a_project(), "colour": "red"})
        with pytest.raises(ValidationError):
            ProjectPayload.model_validate({"projectV2": {**a_project(), "colour": "red"}})

    def test_round_trip(self) -> None:
        payload = ProjectPayload.model_validate({"projectV2": a_project()})
        assert payload.model_dump() == {"projectV2": a_project()}
        assert ProjectPayload.model_validate(payload.model_dump()) == payload
        assert ProjectPayload.model_validate_json(payload.model_dump_json()) == payload
