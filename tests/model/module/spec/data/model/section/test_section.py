from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.data.model.section.exception import (
    SEInvalidPageSectionException,
    SEPageSectionInvalidHeading,
    SEPageSectionInvalidLines,
)
from hscaffold.model.module.spec.data.model.section.section import PageSection

Value = Union[str, int, bool, List[Union[str, int, bool, None]], Dict[str, str], None]


class TestPageSection:
    @pytest.fixture
    def values(self) -> Dict[str, Value]:
        return {"heading": "Fields", "lines": ["None."]}

    def test_defaults(self) -> None:
        assert {name for name, field in PageSection.model_fields.items() if field.is_required()} == {"heading", "lines"}

    def test_full_valid_construction(self) -> None:
        section = PageSection.model_validate({"heading": "  Lifecycle ", "lines": ["  - Draft  ", "", "- Paid"]})
        assert section.heading == "Lifecycle"
        assert section.lines == ["  - Draft  ", "", "- Paid"]

    @pytest.mark.parametrize(
        ("field", "exception"), [("heading", SEPageSectionInvalidHeading), ("lines", SEPageSectionInvalidLines)]
    )
    def test_none_becomes_the_default(
        self, values: Dict[str, Value], field: str, exception: Type[SEInvalidPageSectionException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            PageSection.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("heading", "", SEPageSectionInvalidHeading),
            ("heading", "   ", SEPageSectionInvalidHeading),
            ("heading", 7, SEPageSectionInvalidHeading),
            ("heading", True, SEPageSectionInvalidHeading),
            ("heading", None, SEPageSectionInvalidHeading),
            ("lines", [], SEPageSectionInvalidLines),
            ("lines", "None.", SEPageSectionInvalidLines),
            ("lines", 7, SEPageSectionInvalidLines),
            ("lines", {"line": "None."}, SEPageSectionInvalidLines),
            ("lines", [7], SEPageSectionInvalidLines),
            ("lines", [True], SEPageSectionInvalidLines),
            ("lines", ["None.", None], SEPageSectionInvalidLines),
            ("lines", None, SEPageSectionInvalidLines),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Value],
        field: str,
        value: Value,
        exception: Type[SEInvalidPageSectionException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PageSection.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Value]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PageSection.model_validate(values)

    def test_round_trip(self, values: Dict[str, Value]) -> None:
        section = PageSection.model_validate(values)
        assert PageSection.model_validate(section.model_dump()) == section
        assert PageSection.model_validate_json(section.model_dump_json()) == section

    def test_the_model_is_frozen(self, values: Dict[str, Value]) -> None:
        section = PageSection.model_validate(values)
        with pytest.raises(ValidationError):
            section.heading = "Relations"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidPageSectionException, SEInvalidModelException)

    @pytest.mark.parametrize("exception", [SEPageSectionInvalidHeading, SEPageSectionInvalidLines])
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidPageSectionException]
    ) -> None:
        assert issubclass(exception, SEInvalidPageSectionException)
