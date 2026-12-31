from __future__ import annotations

import logging
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.model.module.adoption.inference.answer.answer import InferenceAnswer
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.module.adoption.inference.answer.answer import InferenceAnswerReader


class TestInferenceAnswerReader:
    @staticmethod
    def _item(statement: str) -> Dict[str, JsonValue]:
        return {"statement": statement, "reason": "Seen often.", "evidence": [{"path": "src/a.py", "line": 1}]}

    @staticmethod
    def _messages(caplog: pytest.LogCaptureFixture, level: int) -> List[str]:
        return [record.getMessage() for record in caplog.records if record.levelno == level]

    def test_the_conventions_of_an_answer_are_read_in_order(self) -> None:
        answer = InferenceAnswer(conventions=[self._item("First."), self._item("Second.")])

        conventions = InferenceAnswerReader().read(answer)

        assert all(isinstance(convention, InferredConvention) for convention in conventions)
        assert [convention.statement for convention in conventions] == ["First.", "Second."]
        assert conventions[0].reason == "Seen often."
        assert [(evidence.path, evidence.line) for evidence in conventions[0].evidence] == [("src/a.py", 1)]

    def test_an_answer_with_no_convention_gives_an_empty_list(self) -> None:
        assert InferenceAnswerReader().read(InferenceAnswer(conventions=[])) == []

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
        answer = InferenceAnswer(conventions=items)

        with caplog.at_level(logging.DEBUG):
            conventions = InferenceAnswerReader().read(answer)

        assert [convention.statement for convention in conventions] == ["One.", "Two.", "Three.", "Five."]
        warnings = self._messages(caplog, logging.WARNING)
        assert len(warnings) == 1
        assert "3" in warnings[0]
        assert "SENTINEL" not in caplog.text

    def test_a_claimed_status_is_read_and_kept_as_a_string(self) -> None:
        answer = InferenceAnswer(conventions=[{"statement": "Claimed.", "status": "confirmed"}])

        conventions = InferenceAnswerReader().read(answer)

        assert conventions[0].status == "confirmed"
        assert type(conventions[0].status) is str
