from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.pattern.enums import PatternPresence, PatternTarget
from hscaffold.model.module.rule.enforcer.pattern.exception import (
    SEEnforcerPatternInvalidExpression,
    SEEnforcerPatternInvalidPresence,
    SEEnforcerPatternInvalidTarget,
    SEInvalidEnforcerPatternException,
)
from hscaffold.model.module.rule.enforcer.pattern.pattern import EnforcerPattern


def _data() -> Dict[str, JsonValue]:
    return {"expression": "TODO", "presence": "forbidden", "target": "text"}


class TestEnforcerPattern:
    def test_defaults(self) -> None:
        pattern = EnforcerPattern.model_validate({"expression": "TODO"})

        assert pattern.expression == "TODO"
        assert pattern.presence is PatternPresence.FORBIDDEN
        assert pattern.target is PatternTarget.TEXT

    def test_full_valid_construction(self) -> None:
        pattern = EnforcerPattern(expression=" ^x ", presence=PatternPresence.REQUIRED, target=PatternTarget.PATH)

        assert pattern.expression == " ^x "
        assert pattern.presence is PatternPresence.REQUIRED
        assert pattern.target is PatternTarget.PATH

    @pytest.mark.parametrize("field", ["presence", "target"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = _data()
        data[field] = None

        pattern = EnforcerPattern.model_validate(data)

        assert pattern.presence is PatternPresence.FORBIDDEN
        assert pattern.target is PatternTarget.TEXT

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("expression", "", SEEnforcerPatternInvalidExpression),
            ("expression", "   ", SEEnforcerPatternInvalidExpression),
            ("expression", 5, SEEnforcerPatternInvalidExpression),
            ("expression", True, SEEnforcerPatternInvalidExpression),
            ("expression", None, SEEnforcerPatternInvalidExpression),
            ("expression", "(unclosed", SEEnforcerPatternInvalidExpression),
            ("presence", "allowed", SEEnforcerPatternInvalidPresence),
            ("presence", 5, SEEnforcerPatternInvalidPresence),
            ("presence", True, SEEnforcerPatternInvalidPresence),
            ("target", "name", SEEnforcerPatternInvalidTarget),
            ("target", 5, SEEnforcerPatternInvalidTarget),
            ("target", True, SEEnforcerPatternInvalidTarget),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(exception):
            EnforcerPattern.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [SEEnforcerPatternInvalidExpression, SEEnforcerPatternInvalidPresence, SEEnforcerPatternInvalidTarget],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEnforcerPatternException)
        assert issubclass(SEInvalidEnforcerPatternException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = _data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            EnforcerPattern.model_validate(data)

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        pattern = EnforcerPattern.model_validate(_data())

        with pytest.raises(ValidationError):
            pattern.expression = "other"

    def test_round_trip(self) -> None:
        pattern = EnforcerPattern.model_validate(_data())

        assert EnforcerPattern.model_validate(pattern.model_dump()) == pattern
        assert EnforcerPattern.model_validate_json(pattern.model_dump_json()) == pattern

    @pytest.mark.parametrize(
        ("presence", "target", "path", "text", "expected"),
        [
            (PatternPresence.FORBIDDEN, PatternTarget.TEXT, "a.py", "x = 1  # TODO", True),
            (PatternPresence.FORBIDDEN, PatternTarget.TEXT, "a.py", "x = 1", False),
            (PatternPresence.REQUIRED, PatternTarget.TEXT, "a.py", "x = 1  # TODO", False),
            (PatternPresence.REQUIRED, PatternTarget.TEXT, "a.py", "x = 1", True),
            (PatternPresence.FORBIDDEN, PatternTarget.PATH, "TODO/a.py", "clean", True),
            (PatternPresence.FORBIDDEN, PatternTarget.PATH, "src/a.py", "TODO", False),
            (PatternPresence.REQUIRED, PatternTarget.PATH, "TODO/a.py", "clean", False),
            (PatternPresence.REQUIRED, PatternTarget.PATH, "src/a.py", "TODO", True),
        ],
    )
    def test_flags_tells_whether_a_file_breaks_the_rule(
        self, presence: PatternPresence, target: PatternTarget, path: str, text: str, expected: bool
    ) -> None:
        pattern = EnforcerPattern(expression="TODO", presence=presence, target=target)

        assert pattern.flags(path, text) is expected

    def test_a_caret_matches_the_start_of_any_line_of_the_text(self) -> None:
        pattern = EnforcerPattern(expression="^import os", presence=PatternPresence.FORBIDDEN)

        assert pattern.flags("a.py", "first line\nimport os\n") is True
