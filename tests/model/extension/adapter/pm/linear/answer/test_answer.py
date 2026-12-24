from __future__ import annotations

# Third-party imports
import pytest
from pydantic import ValidationError
from pydantic.alias_generators import to_camel

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class TestLinearAnswer:
    def test_it_is_a_linear_model(self) -> None:
        assert issubclass(LinearAnswer, LinearModel)

    def test_it_has_no_field(self) -> None:
        assert LinearAnswer.model_fields == {}

    def test_an_empty_answer_is_accepted(self) -> None:
        assert LinearAnswer.model_validate({}).model_dump() == {}

    def test_an_unknown_key_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            LinearAnswer.model_validate({"colour": "red"})

    def test_the_configuration_of_the_base_is_inherited(self) -> None:
        assert LinearAnswer.model_config["frozen"] is True
        assert LinearAnswer.model_config["alias_generator"] is to_camel

    def test_the_answer_is_frozen(self) -> None:
        answer = LinearAnswer.model_validate({})
        with pytest.raises(ValidationError):
            answer.colour = "red"  # type: ignore[attr-defined]
