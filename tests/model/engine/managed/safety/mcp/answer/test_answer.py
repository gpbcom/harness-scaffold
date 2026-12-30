from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.safety.mcp.answer.answer import McpAnswerRecord
from hscaffold.model.engine.managed.safety.mcp.answer.exception import (
    SEInvalidMcpAnswerRecordException,
    SEMcpAnswerRecordInvalidAnswer,
    SEMcpAnswerRecordInvalidDigest,
    SEMcpAnswerRecordInvalidKind,
    SEMcpAnswerRecordInvalidPath,
    SEMcpAnswerRecordInvalidServer,
    SEMcpAnswerRecordInvalidSubject,
)
from hscaffold.model.engine.managed.safety.mcp.enums import McpAnswer, McpFindingKind


def valid_data() -> Dict[str, JsonValue]:
    return {
        "server": "files",
        "path": ".mcp.json",
        "digest": "sha256:" + "0" * 64,
        "kind": "unpinned-package",
        "subject": "server-files",
        "answer": "accept",
    }


class TestMcpAnswerRecord:
    def test_defaults(self) -> None:
        record = McpAnswerRecord.model_validate(valid_data())

        assert record.server == "files"
        assert record.path == ".mcp.json"
        assert record.digest == "sha256:" + "0" * 64
        assert record.kind is McpFindingKind.UNPINNED_PACKAGE
        assert record.subject == "server-files"
        assert record.answer is McpAnswer.ACCEPT

    def test_full_valid_construction(self) -> None:
        record = McpAnswerRecord(
            server="  docs ",
            path=" .cursor/mcp.json ",
            digest=" sha256:" + "0123456789abcdef" * 4 + " ",
            kind=McpFindingKind.REMOTE_HOST,
            subject=" example.com ",
            answer=McpAnswer.SKIP,
        )

        assert record.server == "docs"
        assert record.path == ".cursor/mcp.json"
        assert record.digest == "sha256:" + "0123456789abcdef" * 4
        assert record.kind is McpFindingKind.REMOTE_HOST
        assert record.subject == "example.com"
        assert record.answer is McpAnswer.SKIP

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("server", SEMcpAnswerRecordInvalidServer),
            ("path", SEMcpAnswerRecordInvalidPath),
            ("digest", SEMcpAnswerRecordInvalidDigest),
            ("kind", SEMcpAnswerRecordInvalidKind),
            ("subject", SEMcpAnswerRecordInvalidSubject),
            ("answer", SEMcpAnswerRecordInvalidAnswer),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            McpAnswerRecord.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("server", SEMcpAnswerRecordInvalidServer),
            ("path", SEMcpAnswerRecordInvalidPath),
            ("digest", SEMcpAnswerRecordInvalidDigest),
            ("kind", SEMcpAnswerRecordInvalidKind),
            ("subject", SEMcpAnswerRecordInvalidSubject),
            ("answer", SEMcpAnswerRecordInvalidAnswer),
        ],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        del data[field]

        with pytest.raises((ValidationError, exception)):
            McpAnswerRecord.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("server", "", SEMcpAnswerRecordInvalidServer),
            ("server", "   ", SEMcpAnswerRecordInvalidServer),
            ("server", 5, SEMcpAnswerRecordInvalidServer),
            ("server", True, SEMcpAnswerRecordInvalidServer),
            ("server", ["a"], SEMcpAnswerRecordInvalidServer),
            ("path", "", SEMcpAnswerRecordInvalidPath),
            ("path", "   ", SEMcpAnswerRecordInvalidPath),
            ("path", 5, SEMcpAnswerRecordInvalidPath),
            ("path", True, SEMcpAnswerRecordInvalidPath),
            ("path", ["a"], SEMcpAnswerRecordInvalidPath),
            ("subject", "", SEMcpAnswerRecordInvalidSubject),
            ("subject", "   ", SEMcpAnswerRecordInvalidSubject),
            ("subject", 5, SEMcpAnswerRecordInvalidSubject),
            ("subject", True, SEMcpAnswerRecordInvalidSubject),
            ("subject", ["a"], SEMcpAnswerRecordInvalidSubject),
            ("digest", "", SEMcpAnswerRecordInvalidDigest),
            ("digest", 5, SEMcpAnswerRecordInvalidDigest),
            ("digest", True, SEMcpAnswerRecordInvalidDigest),
            ("digest", "a" * 64, SEMcpAnswerRecordInvalidDigest),
            ("digest", "md5:" + "a" * 64, SEMcpAnswerRecordInvalidDigest),
            ("digest", "sha256:" + "a" * 63, SEMcpAnswerRecordInvalidDigest),
            ("digest", "sha256:" + "a" * 65, SEMcpAnswerRecordInvalidDigest),
            ("digest", "sha256:" + "A" * 64, SEMcpAnswerRecordInvalidDigest),
            ("digest", "sha256:" + "g" * 64, SEMcpAnswerRecordInvalidDigest),
            ("kind", "clean", SEMcpAnswerRecordInvalidKind),
            ("kind", "", SEMcpAnswerRecordInvalidKind),
            ("kind", 5, SEMcpAnswerRecordInvalidKind),
            ("kind", True, SEMcpAnswerRecordInvalidKind),
            ("answer", "write", SEMcpAnswerRecordInvalidAnswer),
            ("answer", "", SEMcpAnswerRecordInvalidAnswer),
            ("answer", 5, SEMcpAnswerRecordInvalidAnswer),
            ("answer", True, SEMcpAnswerRecordInvalidAnswer),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            McpAnswerRecord.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEMcpAnswerRecordInvalidServer,
            SEMcpAnswerRecordInvalidPath,
            SEMcpAnswerRecordInvalidDigest,
            SEMcpAnswerRecordInvalidKind,
            SEMcpAnswerRecordInvalidSubject,
            SEMcpAnswerRecordInvalidAnswer,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidMcpAnswerRecordException)
        assert issubclass(SEInvalidMcpAnswerRecordException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            McpAnswerRecord.model_validate(data)

    def test_round_trip(self) -> None:
        record = McpAnswerRecord.model_validate(valid_data())

        assert McpAnswerRecord.model_validate(record.model_dump()) == record
        assert McpAnswerRecord.model_validate(record.model_dump(mode="json")) == record
        assert record.model_dump(mode="json")["answer"] == "accept"
