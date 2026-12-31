from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.generation.handback.exception import SEInvalidGenerationHandbackException
from hscaffold.model.module.spec.generation.handback.handback import GenerationHandback


class TestGenerationHandback:
    def test_defaults(self) -> None:
        assert GenerationHandback.model_validate({}).model_dump() == {}

    def test_full_valid_construction(self) -> None:
        assert GenerationHandback() == GenerationHandback.model_validate_json("{}")

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(ValidationError):
            GenerationHandback.model_validate(None)

    @pytest.mark.parametrize("bad", ["done", 3, True, []])
    def test_rejects_bad_values(self, bad: JsonValue) -> None:
        with pytest.raises(ValidationError):
            GenerationHandback.model_validate(bad)

    @pytest.mark.parametrize("data", [{"status": "done"}, {"colour": None}, {"accepted": True}])
    def test_rejects_unknown_keys(self, data: JsonValue) -> None:
        with pytest.raises(ValidationError):
            GenerationHandback.model_validate(data)

    def test_the_model_base_exception_derives_from_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidGenerationHandbackException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        handback = GenerationHandback()
        assert GenerationHandback.model_validate(handback.model_dump(by_alias=True)) == handback
        assert GenerationHandback.model_validate_json(handback.model_dump_json(by_alias=True)) == handback
