from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.safety.mcp.tool.exception import (
    SEInvalidMcpToolListException,
    SEMcpToolListInvalidKey,
    SEMcpToolListInvalidLack,
    SEMcpToolListInvalidServer,
    SEMcpToolListInvalidTools,
)
from hscaffold.model.engine.managed.safety.mcp.tool.tool import McpToolList


def valid_data() -> Dict[str, JsonValue]:
    return {"server": "files"}


class TestMcpToolList:
    def test_defaults(self) -> None:
        record = McpToolList.model_validate(valid_data())

        assert record.server == "files"
        assert record.key is None
        assert record.tools == []
        assert record.lack is None

    def test_full_valid_construction(self) -> None:
        record = McpToolList(
            server="  docs ",
            key=" enabled_tools ",
            tools=["search", "fetch"],
            lack="  The tool has no per-server list. ",
        )

        assert record.server == "docs"
        assert record.key == "enabled_tools"
        assert record.tools == ["search", "fetch"]
        assert record.lack == "The tool has no per-server list."

    @pytest.mark.parametrize(("field", "default"), [("key", None), ("tools", []), ("lack", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = valid_data()
        data[field] = None

        assert getattr(McpToolList.model_validate(data), field) == default

    def test_none_for_the_server_is_refused(self) -> None:
        with pytest.raises(SEMcpToolListInvalidServer):
            McpToolList.model_validate({"server": None})

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("server", SEMcpToolListInvalidServer),
        ],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        del data[field]

        with pytest.raises((ValidationError, exception)):
            McpToolList.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("server", "", SEMcpToolListInvalidServer),
            ("server", "   ", SEMcpToolListInvalidServer),
            ("server", 5, SEMcpToolListInvalidServer),
            ("server", True, SEMcpToolListInvalidServer),
            ("server", ["a"], SEMcpToolListInvalidServer),
            ("key", "", SEMcpToolListInvalidKey),
            ("key", "   ", SEMcpToolListInvalidKey),
            ("key", 5, SEMcpToolListInvalidKey),
            ("key", True, SEMcpToolListInvalidKey),
            ("key", ["a"], SEMcpToolListInvalidKey),
            ("lack", "", SEMcpToolListInvalidLack),
            ("lack", "   ", SEMcpToolListInvalidLack),
            ("lack", 5, SEMcpToolListInvalidLack),
            ("lack", True, SEMcpToolListInvalidLack),
            ("lack", ["a"], SEMcpToolListInvalidLack),
            ("tools", "search", SEMcpToolListInvalidTools),
            ("tools", True, SEMcpToolListInvalidTools),
            ("tools", 5, SEMcpToolListInvalidTools),
            ("tools", {"a": "b"}, SEMcpToolListInvalidTools),
            ("tools", [5], SEMcpToolListInvalidTools),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            McpToolList.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEMcpToolListInvalidKey,
            SEMcpToolListInvalidLack,
            SEMcpToolListInvalidServer,
            SEMcpToolListInvalidTools,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidMcpToolListException)
        assert issubclass(SEInvalidMcpToolListException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            McpToolList.model_validate(data)

    def test_round_trip(self) -> None:
        record = McpToolList.model_validate({**valid_data(), "key": "enabled_tools", "tools": ["search"]})

        assert McpToolList.model_validate(record.model_dump()) == record
        assert McpToolList.model_validate(record.model_dump(mode="json")) == record
