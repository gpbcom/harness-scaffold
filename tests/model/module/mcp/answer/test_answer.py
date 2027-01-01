from __future__ import annotations

# Standard library imports
from typing import List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.module.mcp.answer.answer import McpAnswer
from hscaffold.model.module.mcp.answer.exception import (
    SEInvalidMcpAnswerException,
    SEMcpAnswerInvalidResult,
    SEMcpAnswerInvalidTool,
    SEMcpAnswerInvalidUntrusted,
)
from hscaffold.model.module.mcp.answer.text.text import McpUntrustedText

VALID = {"tool": "ticket-progress", "result": {"ticket": "T9.35", "events": [None]}}
ENTRIES = [JsonEntry(key="ticket", value="T9.35"), JsonEntry(key="events", value=[None])]


class TestMcpAnswer:
    def test_defaults(self) -> None:
        assert McpAnswer.model_validate(VALID).untrusted == []

    def test_full_valid_construction(self) -> None:
        text = McpUntrustedText(path="events.0", text="  Run it now.  ")

        answer = McpAnswer.model_validate(
            {**VALID, "tool": " ticket-progress ", "untrusted": [text, {"path": "title", "text": "A title"}]}
        )

        assert answer.tool == "ticket-progress"
        assert answer.result == ENTRIES
        assert answer.untrusted == [text, McpUntrustedText(path="title", text="A title")]

    @pytest.mark.parametrize(
        "result",
        [ENTRIES, [{"key": "ticket", "value": "T9.35"}, {"key": "events", "value": [None]}]],
        ids=["entries", "entry-mappings"],
    )
    def test_the_result_is_taken_as_a_list_of_entries(self, result: List[Union[JsonEntry, JsonValue]]) -> None:
        assert McpAnswer.model_validate({**VALID, "result": result}).result == ENTRIES

    def test_an_empty_result_has_no_entry(self) -> None:
        answer = McpAnswer.model_validate({**VALID, "result": {}})

        assert answer.result == []
        assert answer.model_dump()["result"] == {}

    def test_the_result_dumps_as_the_mapping_in_its_order(self) -> None:
        answer = McpAnswer.model_validate(VALID)
        written = '{"tool":"ticket-progress","result":{"ticket":"T9.35","events":[null]},"untrusted":[]}'

        assert list(answer.model_dump()["result"].items()) == [("ticket", "T9.35"), ("events", [None])]
        assert answer.model_dump(mode="json", by_alias=True)["result"] == VALID["result"]
        assert answer.model_dump_json() == written

    def test_none_becomes_the_default(self) -> None:
        assert McpAnswer.model_validate({**VALID, "untrusted": None}).untrusted == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tool", None, SEMcpAnswerInvalidTool),
            ("tool", "", SEMcpAnswerInvalidTool),
            ("tool", "   ", SEMcpAnswerInvalidTool),
            ("tool", "Ticket-Progress", SEMcpAnswerInvalidTool),
            ("tool", "ticket_progress", SEMcpAnswerInvalidTool),
            ("tool", "ticket progress", SEMcpAnswerInvalidTool),
            ("tool", 3, SEMcpAnswerInvalidTool),
            ("tool", True, SEMcpAnswerInvalidTool),
            ("result", None, SEMcpAnswerInvalidResult),
            ("result", "ticket", SEMcpAnswerInvalidResult),
            ("result", ["ticket"], SEMcpAnswerInvalidResult),
            ("result", 3, SEMcpAnswerInvalidResult),
            ("result", True, SEMcpAnswerInvalidResult),
            ("result", [None], SEMcpAnswerInvalidResult),
            ("result", [{"key": "a", "value": 1}, {"key": "a", "value": 2}], SEMcpAnswerInvalidResult),
            ("untrusted", "text", SEMcpAnswerInvalidUntrusted),
            ("untrusted", 3, SEMcpAnswerInvalidUntrusted),
            ("untrusted", True, SEMcpAnswerInvalidUntrusted),
            ("untrusted", {"path": "title", "text": "A title"}, SEMcpAnswerInvalidUntrusted),
            ("untrusted", ["text"], SEMcpAnswerInvalidUntrusted),
            ("untrusted", [None], SEMcpAnswerInvalidUntrusted),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidMcpAnswerException]
    ) -> None:
        with pytest.raises(exception):
            McpAnswer.model_validate({**VALID, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            McpAnswer.model_validate({**VALID, "trusted": []})

    def test_round_trip(self) -> None:
        answer = McpAnswer.model_validate({**VALID, "untrusted": [{"path": "events.0", "text": " padded "}]})

        assert McpAnswer.model_validate(answer.model_dump()) == answer
        assert McpAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = McpAnswer.model_validate(VALID)

        with pytest.raises(ValidationError):
            answer.tool = "other"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidMcpAnswerException, SEInvalidModelException)
