from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.argument.exception import (
    SEInvalidMcpToolArgumentsException,
    SEMcpToolArgumentsInvalidPhase,
    SEMcpToolArgumentsInvalidScope,
    SEMcpToolArgumentsInvalidTicket,
)


class TestMcpToolArguments:
    def test_defaults(self) -> None:
        arguments = McpToolArguments()

        assert arguments.ticket is None
        assert arguments.phase is None
        assert arguments.scope is None
        assert McpToolArguments.TICKET_PATTERN == r"^T\d+\.\d+$"
        assert McpToolArguments.PHASE_PATTERN == r"^P\d+$"

    def test_full_valid_construction(self) -> None:
        arguments = McpToolArguments.model_validate({"ticket": " T9.35 ", "phase": " P9 ", "scope": "global"})

        assert arguments.ticket == "T9.35"
        assert arguments.phase == "P9"
        assert arguments.scope is AiToolScope.GLOBAL

    @pytest.mark.parametrize("scope", [AiToolScope.PROJECT, AiToolScope.GLOBAL])
    def test_both_scopes_are_accepted(self, scope: AiToolScope) -> None:
        assert McpToolArguments.model_validate({"scope": scope.value}).scope is scope

    @pytest.mark.parametrize("field", ["ticket", "phase", "scope"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(McpToolArguments.model_validate({field: None}), field) is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "../x", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "T1.01/../..", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "../T1.01", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "/etc/passwd", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "T1", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "1.01", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "t1.01", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "T1.01\nT1.02", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "", SEMcpToolArgumentsInvalidTicket),
            ("ticket", "   ", SEMcpToolArgumentsInvalidTicket),
            ("ticket", 3, SEMcpToolArgumentsInvalidTicket),
            ("ticket", True, SEMcpToolArgumentsInvalidTicket),
            ("phase", "9", SEMcpToolArgumentsInvalidPhase),
            ("phase", "p9", SEMcpToolArgumentsInvalidPhase),
            ("phase", "P", SEMcpToolArgumentsInvalidPhase),
            ("phase", "P9.1", SEMcpToolArgumentsInvalidPhase),
            ("phase", "P9/..", SEMcpToolArgumentsInvalidPhase),
            ("phase", "", SEMcpToolArgumentsInvalidPhase),
            ("phase", 9, SEMcpToolArgumentsInvalidPhase),
            ("phase", True, SEMcpToolArgumentsInvalidPhase),
            ("scope", "user", SEMcpToolArgumentsInvalidScope),
            ("scope", "", SEMcpToolArgumentsInvalidScope),
            ("scope", 1, SEMcpToolArgumentsInvalidScope),
            ("scope", True, SEMcpToolArgumentsInvalidScope),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidMcpToolArgumentsException]
    ) -> None:
        with pytest.raises(exception):
            McpToolArguments.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            McpToolArguments.model_validate({"path": "docs"})

    def test_round_trip(self) -> None:
        arguments = McpToolArguments.model_validate({"ticket": "T9.35", "phase": "P9", "scope": "project"})

        assert McpToolArguments.model_validate(arguments.model_dump()) == arguments
        assert McpToolArguments.model_validate_json(arguments.model_dump_json()) == arguments

    def test_the_model_is_frozen(self) -> None:
        arguments = McpToolArguments(ticket="T9.35")

        with pytest.raises(ValidationError):
            arguments.ticket = "T9.36"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidMcpToolArgumentsException, SEInvalidModelException)
