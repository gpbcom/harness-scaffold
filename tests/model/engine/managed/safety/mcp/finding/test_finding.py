from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.safety.mcp.enums import McpFindingKind
from hscaffold.model.engine.managed.safety.mcp.finding.exception import (
    SEInvalidMcpFindingException,
    SEMcpFindingInvalidKind,
    SEMcpFindingInvalidPath,
    SEMcpFindingInvalidServer,
    SEMcpFindingInvalidSubject,
    SEMcpFindingInvalidWhat,
)
from hscaffold.model.engine.managed.safety.mcp.finding.finding import McpFinding


def valid_data() -> Dict[str, JsonValue]:
    return {
        "server": "files",
        "path": ".mcp.json",
        "kind": "unpinned-package",
        "subject": "server-files",
        "what": "The package has no version.",
    }


class TestMcpFinding:
    def test_defaults(self) -> None:
        record = McpFinding.model_validate(valid_data())

        assert record.server == "files"
        assert record.path == ".mcp.json"
        assert record.kind is McpFindingKind.UNPINNED_PACKAGE
        assert record.subject == "server-files"
        assert record.what == "The package has no version."

    def test_full_valid_construction(self) -> None:
        record = McpFinding(
            server="  docs ",
            path=" .cursor/mcp.json ",
            kind=McpFindingKind.REMOTE_HOST,
            subject=" example.com ",
            what="  The host is remote. ",
        )

        assert record.server == "docs"
        assert record.path == ".cursor/mcp.json"
        assert record.kind is McpFindingKind.REMOTE_HOST
        assert record.subject == "example.com"
        assert record.what == "The host is remote."

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("server", SEMcpFindingInvalidServer),
            ("path", SEMcpFindingInvalidPath),
            ("kind", SEMcpFindingInvalidKind),
            ("subject", SEMcpFindingInvalidSubject),
            ("what", SEMcpFindingInvalidWhat),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            McpFinding.model_validate(data)

    @pytest.mark.parametrize(
        ("kind", "refused"),
        [
            (McpFindingKind.CREDENTIAL, True),
            (McpFindingKind.EXTERNAL_CONTENT, False),
            (McpFindingKind.NOT_HTTPS, False),
            (McpFindingKind.REMOTE_HOST, False),
            (McpFindingKind.SCAN_PATTERN, False),
            (McpFindingKind.UNPINNED_PACKAGE, False),
        ],
    )
    def test_only_a_credential_is_refused(self, kind: McpFindingKind, refused: bool) -> None:
        record = McpFinding.model_validate({**valid_data(), "kind": kind})

        assert record.refused is refused

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("server", SEMcpFindingInvalidServer),
            ("path", SEMcpFindingInvalidPath),
            ("kind", SEMcpFindingInvalidKind),
            ("subject", SEMcpFindingInvalidSubject),
            ("what", SEMcpFindingInvalidWhat),
        ],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        del data[field]

        with pytest.raises((ValidationError, exception)):
            McpFinding.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("server", "", SEMcpFindingInvalidServer),
            ("server", "   ", SEMcpFindingInvalidServer),
            ("server", 5, SEMcpFindingInvalidServer),
            ("server", True, SEMcpFindingInvalidServer),
            ("server", ["a"], SEMcpFindingInvalidServer),
            ("path", "", SEMcpFindingInvalidPath),
            ("path", "   ", SEMcpFindingInvalidPath),
            ("path", 5, SEMcpFindingInvalidPath),
            ("path", True, SEMcpFindingInvalidPath),
            ("path", ["a"], SEMcpFindingInvalidPath),
            ("subject", "", SEMcpFindingInvalidSubject),
            ("subject", "   ", SEMcpFindingInvalidSubject),
            ("subject", 5, SEMcpFindingInvalidSubject),
            ("subject", True, SEMcpFindingInvalidSubject),
            ("subject", ["a"], SEMcpFindingInvalidSubject),
            ("what", "", SEMcpFindingInvalidWhat),
            ("what", "   ", SEMcpFindingInvalidWhat),
            ("what", 5, SEMcpFindingInvalidWhat),
            ("what", True, SEMcpFindingInvalidWhat),
            ("what", ["a"], SEMcpFindingInvalidWhat),
            ("kind", "clean", SEMcpFindingInvalidKind),
            ("kind", "", SEMcpFindingInvalidKind),
            ("kind", 5, SEMcpFindingInvalidKind),
            ("kind", True, SEMcpFindingInvalidKind),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            McpFinding.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEMcpFindingInvalidServer,
            SEMcpFindingInvalidPath,
            SEMcpFindingInvalidKind,
            SEMcpFindingInvalidSubject,
            SEMcpFindingInvalidWhat,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidMcpFindingException)
        assert issubclass(SEInvalidMcpFindingException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            McpFinding.model_validate(data)

    def test_round_trip(self) -> None:
        record = McpFinding.model_validate(valid_data())

        assert McpFinding.model_validate(record.model_dump()) == record
        assert McpFinding.model_validate(record.model_dump(mode="json")) == record
        assert record.model_dump(mode="json")["kind"] == "unpinned-package"
