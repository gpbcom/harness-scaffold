from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.notion.property.enums import NotionPropertyKind
from hscaffold.model.extension.adapter.pm.notion.property.exception import (
    SEInvalidNotionPropertyException,
    SENotionPropertyInvalidKind,
    SENotionPropertyInvalidName,
    SENotionPropertyInvalidValues,
)
from hscaffold.model.extension.adapter.pm.notion.property.property import NotionProperty

REQUIRED = {"name": "Assignee", "kind": "people"}
FULL = {"name": "Assignee", "kind": "people", "values": ["u1", "u2"]}
SINGLE_VALUED = (NotionPropertyKind.SELECT, NotionPropertyKind.STATUS, NotionPropertyKind.TITLE)
MANY_VALUED = (NotionPropertyKind.MULTI_SELECT, NotionPropertyKind.PEOPLE, NotionPropertyKind.RELATION)


class TestNotionProperty:
    def test_defaults(self) -> None:
        setting = NotionProperty.model_validate(REQUIRED)
        assert setting.values == []
        for missing in REQUIRED:
            data = {key: value for key, value in REQUIRED.items() if key != missing}
            with pytest.raises((SEInvalidNotionPropertyException, ValidationError)):
                NotionProperty.model_validate(data)

    def test_full_valid_construction(self) -> None:
        setting = NotionProperty.model_validate({**FULL, "name": " Assignee ", "values": [" u1 ", "u2"]})
        assert setting.name == "Assignee"
        assert setting.kind is NotionPropertyKind.PEOPLE
        assert setting.values == ["u1", "u2"]
        by_name = NotionProperty(name="Name", kind=NotionPropertyKind.TITLE, values=["Models"])
        assert by_name.kind is NotionPropertyKind.TITLE
        assert by_name.values == ["Models"]

    @pytest.mark.parametrize("kind", SINGLE_VALUED)
    def test_a_single_valued_kind_holds_exactly_one_value(self, kind: NotionPropertyKind) -> None:
        assert NotionProperty(name="Status", kind=kind, values=["Done"]).values == ["Done"]

    @pytest.mark.parametrize("values", [[], ["Done", "Ready"]])
    @pytest.mark.parametrize("kind", SINGLE_VALUED)
    def test_a_single_valued_kind_refuses_none_or_several_values(
        self, kind: NotionPropertyKind, values: JsonValue
    ) -> None:
        with pytest.raises(SENotionPropertyInvalidValues):
            NotionProperty.model_validate({"name": "Status", "kind": kind.value, "values": values})

    @pytest.mark.parametrize("values", [[], ["a"], ["a", "b"]])
    @pytest.mark.parametrize("kind", MANY_VALUED)
    def test_a_many_valued_kind_holds_any_number_of_values(self, kind: NotionPropertyKind, values: JsonValue) -> None:
        setting = NotionProperty.model_validate({"name": "Labels", "kind": kind.value, "values": values})
        assert setting.values == values

    def test_none_becomes_the_default(self) -> None:
        setting = NotionProperty.model_validate({**REQUIRED, "values": None})
        assert setting == NotionProperty.model_validate(REQUIRED)
        assert setting.values == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SENotionPropertyInvalidName),
            ("name", "  ", SENotionPropertyInvalidName),
            ("name", 3, SENotionPropertyInvalidName),
            ("name", None, SENotionPropertyInvalidName),
            ("kind", "date", SENotionPropertyInvalidKind),
            ("kind", "multi_select", SENotionPropertyInvalidKind),
            ("kind", 3, SENotionPropertyInvalidKind),
            ("kind", None, SENotionPropertyInvalidKind),
            ("values", "ada", SENotionPropertyInvalidValues),
            ("values", 3, SENotionPropertyInvalidValues),
            ("values", [3], SENotionPropertyInvalidValues),
            ("values", [""], SENotionPropertyInvalidValues),
            ("values", ["  "], SENotionPropertyInvalidValues),
            ("values", ["a", None], SENotionPropertyInvalidValues),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            NotionProperty.model_validate({**REQUIRED, field: value})
        assert isinstance(raised.value, SEInvalidNotionPropertyException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidNotionPropertyException, ValidationError)):
            NotionProperty.model_validate({**REQUIRED, "colour": "red"})

    def test_round_trip(self) -> None:
        setting = NotionProperty.model_validate(FULL)
        assert NotionProperty.model_validate(setting.model_dump()) == setting
        assert NotionProperty.model_validate_json(setting.model_dump_json()) == setting

    def test_the_model_is_frozen(self) -> None:
        setting = NotionProperty.model_validate(REQUIRED)
        with pytest.raises(ValidationError):
            setting.name = "x"
