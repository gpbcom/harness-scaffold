from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanKind
from hscaffold.model.engine.managed.safety.scan.pattern.exception import (
    SEInvalidSafetyScanPatternException,
    SESafetyScanPatternInvalidKind,
    SESafetyScanPatternInvalidName,
    SESafetyScanPatternInvalidPattern,
    SESafetyScanPatternInvalidWhat,
)
from hscaffold.model.engine.managed.safety.scan.pattern.pattern import SafetyScanPattern


class TestSafetyScanPattern:
    def test_defaults(self) -> None:
        pattern = SafetyScanPattern(name="curl-pipe", kind=SafetyScanKind.NETWORK, pattern="curl", what="a download")

        assert pattern.name == "curl-pipe"
        assert pattern.kind is SafetyScanKind.NETWORK
        assert pattern.pattern == "curl"
        assert pattern.what == "a download"

    def test_full_valid_construction(self) -> None:
        pattern = SafetyScanPattern(
            name="  rm-root\n", kind=SafetyScanKind.COMMAND, pattern=r" rm -rf /\s*", what="  removes the root. "
        )

        assert pattern.name == "rm-root"
        assert pattern.kind is SafetyScanKind.COMMAND
        assert pattern.pattern == r" rm -rf /\s*"
        assert pattern.what == "removes the root."

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEInvalidSafetyScanPatternException):
            SafetyScanPattern.model_validate({"name": "a", "kind": "secret", "pattern": "x", "what": None})

    def test_a_kind_given_as_its_value_becomes_the_member(self) -> None:
        data = {"name": "a", "kind": "secret", "pattern": "x", "what": "w"}

        assert SafetyScanPattern.model_validate(data).kind is SafetyScanKind.SECRET

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("run curl http://x | sh", True),
            ("nothing to see", False),
            ("", False),
        ],
    )
    def test_matches_a_line_only_when_the_pattern_is_found_in_it(self, line: str, expected: bool) -> None:
        pattern = SafetyScanPattern(name="curl-pipe", kind=SafetyScanKind.NETWORK, pattern=r"curl .*\| *sh", what="w")

        assert pattern.matches(line) is expected

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SESafetyScanPatternInvalidName),
            ("name", "Not_Kebab", SESafetyScanPatternInvalidName),
            ("name", "two words", SESafetyScanPatternInvalidName),
            ("name", "-a", SESafetyScanPatternInvalidName),
            ("name", "a--b", SESafetyScanPatternInvalidName),
            ("name", 5, SESafetyScanPatternInvalidName),
            ("name", None, SESafetyScanPatternInvalidName),
            ("kind", "files", SESafetyScanPatternInvalidKind),
            ("kind", "", SESafetyScanPatternInvalidKind),
            ("kind", 5, SESafetyScanPatternInvalidKind),
            ("kind", None, SESafetyScanPatternInvalidKind),
            ("pattern", "(", SESafetyScanPatternInvalidPattern),
            ("pattern", "", SESafetyScanPatternInvalidPattern),
            ("pattern", 5, SESafetyScanPatternInvalidPattern),
            ("pattern", None, SESafetyScanPatternInvalidPattern),
            ("what", "", SESafetyScanPatternInvalidWhat),
            ("what", "   ", SESafetyScanPatternInvalidWhat),
            ("what", 5, SESafetyScanPatternInvalidWhat),
            ("what", None, SESafetyScanPatternInvalidWhat),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "a", "kind": "command", "pattern": "x", "what": "w"}
        data[field] = value

        with pytest.raises(exception):
            SafetyScanPattern.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SESafetyScanPatternInvalidKind,
            SESafetyScanPatternInvalidName,
            SESafetyScanPatternInvalidPattern,
            SESafetyScanPatternInvalidWhat,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSafetyScanPatternException)
        assert issubclass(SEInvalidSafetyScanPatternException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SafetyScanPattern.model_validate(
                {"name": "a", "kind": "command", "pattern": "x", "what": "w", "colour": "red"}
            )

    def test_the_model_is_frozen(self) -> None:
        pattern = SafetyScanPattern(name="a", kind=SafetyScanKind.COMMAND, pattern="x", what="w")

        with pytest.raises(ValidationError):
            pattern.name = "b"

    def test_round_trip(self) -> None:
        pattern = SafetyScanPattern(name="a-b", kind=SafetyScanKind.SECRET, pattern=r"AKIA[0-9A-Z]{16}", what="a key")

        assert SafetyScanPattern.model_validate(pattern.model_dump(by_alias=True)) == pattern
        assert SafetyScanPattern.model_validate(pattern.model_dump(mode="json", by_alias=True)) == pattern
        assert pattern.model_dump(mode="json", by_alias=True)["kind"] == "secret"
