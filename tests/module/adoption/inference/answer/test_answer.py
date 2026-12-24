from __future__ import annotations

import logging
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.module.adoption.inference.answer.answer import InferenceAnswerReader
from hscaffold.module.adoption.inference.exception import SEInferenceAnswerUnreadableError


class TestInferenceAnswerReader:
    @staticmethod
    def _item(statement: str) -> Dict[str, JsonValue]:
        return {"statement": statement, "reason": "Seen often.", "evidence": [{"path": "src/a.py", "line": 1}]}

    @staticmethod
    def _messages(caplog: pytest.LogCaptureFixture, level: int) -> List[str]:
        return [record.getMessage() for record in caplog.records if record.levelno == level]

    def test_the_answer_key_is_conventions(self) -> None:
        assert InferenceAnswerReader.ANSWER_KEY == "conventions"

    def test_the_conventions_of_a_structured_result_are_read_in_order(self) -> None:
        output = AgentOutput(result={"conventions": [self._item("First."), self._item("Second.")]})

        conventions = InferenceAnswerReader().read(output)

        assert all(isinstance(convention, InferredConvention) for convention in conventions)
        assert [convention.statement for convention in conventions] == ["First.", "Second."]
        assert conventions[0].reason == "Seen often."
        assert [(evidence.path, evidence.line) for evidence in conventions[0].evidence] == [("src/a.py", 1)]

    def test_a_json_object_in_the_text_is_read_when_there_is_no_result(self) -> None:
        output = AgentOutput(text='{"conventions": [{"statement": "From the text."}]}')

        conventions = InferenceAnswerReader().read(output)

        assert [convention.statement for convention in conventions] == ["From the text."]

    def test_the_result_is_read_rather_than_the_text(self) -> None:
        output = AgentOutput(
            text='{"conventions": [{"statement": "From the text."}]}',
            result={"conventions": [{"statement": "From the result."}]},
        )

        conventions = InferenceAnswerReader().read(output)

        assert [convention.statement for convention in conventions] == ["From the result."]

    def test_an_answer_with_no_convention_gives_an_empty_list(self) -> None:
        assert InferenceAnswerReader().read(AgentOutput(result={"conventions": []})) == []

    @pytest.mark.parametrize(
        ("text", "result"),
        [
            ("", None),
            ("I found no convention.", None),
            ('{"conventions": [', None),
            ('[{"statement": "A list."}]', None),
            ('"conventions"', None),
            ("", {}),
            ('{"conventions": []}', {"summary": "The result wins."}),
            ('{"summary": "No key."}', None),
            ("", {"conventions": None}),
            ("", {"conventions": "none"}),
            ("", {"conventions": {"statement": "No list."}}),
            ('{"conventions": 3}', None),
        ],
    )
    def test_an_answer_that_is_not_structured_data_is_refused_and_logged(
        self, text: str, result: Optional[Dict[str, JsonValue]], caplog: pytest.LogCaptureFixture
    ) -> None:
        output = AgentOutput(text=text, result=result)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEInferenceAnswerUnreadableError):
            InferenceAnswerReader().read(output)

        assert self._messages(caplog, logging.ERROR)

    @pytest.mark.parametrize(
        "item",
        [
            {"statement": ""},
            {"reason": "No statement."},
            {"statement": "SENTINEL", "severity": "high"},
            {"statement": "SENTINEL", "evidence": [{"path": "src/a.py", "line": 0}]},
            {"statement": "SENTINEL", "evidence": [{"path": "src/a.py", "line": "three"}]},
            {"statement": "SENTINEL", "evidence": "src/a.py"},
            "SENTINEL",
            ["SENTINEL"],
            None,
        ],
    )
    def test_an_invalid_item_is_dropped_and_logged_with_its_index_only(
        self, item: JsonValue, caplog: pytest.LogCaptureFixture
    ) -> None:
        items: List[JsonValue] = [self._item("One."), self._item("Two."), self._item("Three."), item]
        items.append(self._item("Five."))
        output = AgentOutput(result={"conventions": items})

        with caplog.at_level(logging.DEBUG):
            conventions = InferenceAnswerReader().read(output)

        assert [convention.statement for convention in conventions] == ["One.", "Two.", "Three.", "Five."]
        warnings = self._messages(caplog, logging.WARNING)
        assert len(warnings) == 1
        assert "3" in warnings[0]
        assert "SENTINEL" not in caplog.text

    def test_a_claimed_status_is_read_and_kept_as_a_string(self) -> None:
        output = AgentOutput(result={"conventions": [{"statement": "Claimed.", "status": "confirmed"}]})

        conventions = InferenceAnswerReader().read(output)

        assert conventions[0].status == "confirmed"
        assert type(conventions[0].status) is str
