from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.budget.cap.cap import SessionCap
from hscaffold.model.module.rule.budget.cap.exception import (
    SEInvalidSessionCapException,
    SESessionCapInvalidCapBytes,
    SESessionCapInvalidPath,
    SESessionCapInvalidTool,
)

FIELD_EXCEPTIONS: Dict[str, Type[Exception]] = {
    "tool": SESessionCapInvalidTool,
    "path": SESessionCapInvalidPath,
    "cap_bytes": SESessionCapInvalidCapBytes,
}


class TestSessionCap:
    @pytest.mark.parametrize("field", list(FIELD_EXCEPTIONS))
    def test_defaults(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"tool": "codex", "path": "AGENTS.md", "cap_bytes": 32768}
        del data[field]

        assert SessionCap.CAP_BYTES_MIN == 1
        with pytest.raises((FIELD_EXCEPTIONS[field], ValidationError), match=field):
            SessionCap.model_validate(data)

    def test_full_valid_construction(self) -> None:
        cap = SessionCap.model_validate({"tool": " codex ", "path": " AGENTS.md ", "cap_bytes": 32768})

        assert cap.tool == "codex"
        assert cap.path == "AGENTS.md"
        assert cap.cap_bytes == 32768

    @pytest.mark.parametrize("field", list(FIELD_EXCEPTIONS))
    def test_none_becomes_the_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"tool": "codex", "path": "AGENTS.md", "cap_bytes": 32768}
        data[field] = None

        with pytest.raises(FIELD_EXCEPTIONS[field]):
            SessionCap.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("tool", 5),
            ("tool", True),
            ("tool", ""),
            ("tool", "   "),
            ("path", 5),
            ("path", True),
            ("path", ""),
            ("path", "   "),
            ("cap_bytes", True),
            ("cap_bytes", 0),
            ("cap_bytes", -1),
            ("cap_bytes", "3"),
            ("cap_bytes", 1.5),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        data: Dict[str, JsonValue] = {"tool": "codex", "path": "AGENTS.md", "cap_bytes": 32768}
        data[field] = value

        with pytest.raises(FIELD_EXCEPTIONS[field]):
            SessionCap.model_validate(data)

    def test_the_least_cap_is_accepted(self) -> None:
        assert SessionCap(tool="codex", path="AGENTS.md", cap_bytes=1).cap_bytes == 1

    @pytest.mark.parametrize("exception", list(FIELD_EXCEPTIONS.values()))
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSessionCapException)
        assert issubclass(SEInvalidSessionCapException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SessionCap.model_validate({"tool": "codex", "path": "AGENTS.md", "cap_bytes": 1, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            SessionCap(tool="codex", path="AGENTS.md", cap_bytes=1).cap_bytes = 2

    def test_round_trip(self) -> None:
        cap = SessionCap(tool="codex", path="AGENTS.md", cap_bytes=32768)

        assert SessionCap.model_validate(cap.model_dump()) == cap
        assert SessionCap.model_validate_json(cap.model_dump_json()) == cap
