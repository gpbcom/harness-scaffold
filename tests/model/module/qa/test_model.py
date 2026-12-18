from __future__ import annotations

# Standard library imports
import re
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.module.qa.model import QaModel


class TestQaModel:
    @pytest.fixture
    def sample(self) -> Type[QaModel]:
        class Sample(QaModel):
            display_name: str
            retry_count: int = 3

        return Sample

    def test_a_key_is_read_in_kebab_case(self, sample: Type[QaModel]) -> None:
        assert sample.model_validate({"display-name": "Ada"}).model_dump()["display-name"] == "Ada"

    def test_a_key_is_read_by_its_python_name(self, sample: Type[QaModel]) -> None:
        assert sample.model_validate({"display_name": "Ada"}).model_dump()["display-name"] == "Ada"

    def test_the_default_is_kept_when_the_key_is_absent(self, sample: Type[QaModel]) -> None:
        assert sample.model_validate({"display-name": "Ada"}).model_dump()["retry-count"] == 3

    def test_a_model_is_written_in_kebab_case(self, sample: Type[QaModel]) -> None:
        written = sample.model_validate({"display_name": "Ada"}).model_dump()

        assert written == {"display-name": "Ada", "retry-count": 3}

    def test_an_unknown_key_is_refused(self, sample: Type[QaModel]) -> None:
        with pytest.raises(ValidationError):
            sample.model_validate({"display-name": "Ada", "unknown": 1})

    def test_the_model_is_frozen(self, sample: Type[QaModel]) -> None:
        model = sample.model_validate({"display-name": "Ada"})

        with pytest.raises(ValidationError):
            model.__setattr__("display_name", "Bob")

    @pytest.mark.parametrize("value", ["U03", "UC-A1-04", "BR-F4-08", "D25"])
    def test_a_spec_id_is_accepted(self, value: str) -> None:
        assert re.fullmatch(QaModel.SPEC_ID_PATTERN, value)

    @pytest.mark.parametrize("value", ["u03", "Uc-a1-04", "UC-ABC", "UC-A1-", "-UC-A1", ""])
    def test_a_bad_spec_id_is_refused(self, value: str) -> None:
        assert not re.fullmatch(QaModel.SPEC_ID_PATTERN, value)

    def test_a_slug_is_accepted(self) -> None:
        assert re.fullmatch(QaModel.SLUG_PATTERN, "field-technician")

    @pytest.mark.parametrize("value", ["Field", "a_b", "a--b"])
    def test_a_bad_slug_is_refused(self, value: str) -> None:
        assert not re.fullmatch(QaModel.SLUG_PATTERN, value)

    def test_the_patterns_are_written_as_strings(self) -> None:
        patterns: Dict[str, str] = {
            "spec": QaModel.SPEC_ID_PATTERN,
            "slug": QaModel.SLUG_PATTERN,
        }

        assert all(isinstance(pattern, str) for pattern in patterns.values())
