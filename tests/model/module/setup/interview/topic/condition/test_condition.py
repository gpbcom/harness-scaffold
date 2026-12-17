from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition


class TestTopicCondition:
    @pytest.mark.parametrize(
        ("expression", "expected"),
        [
            ("gui", [["gui"]]),
            ("gui and answer:FT-06", [["gui", "answer:FT-06"]]),
            ("answer:FT-20 or module:tickets", [["answer:FT-20"], ["module:tickets"]]),
            ("gui and answer:FT-06 or existing", [["gui", "answer:FT-06"], ["existing"]]),
            ("  gui  and  existing ", [["gui", "existing"]]),
            ("language:fortran", [["language:fortran"]]),
            ("language:android", [["language:android"]]),
        ],
    )
    def test_alternatives_splits_on_or_then_on_and(self, expression: str, expected: List[List[str]]) -> None:
        assert TopicCondition.alternatives(expression) == expected

    @pytest.mark.parametrize(
        "expression",
        [
            "always",
            "gui",
            "existing",
            "module:qa",
            "language:python",
            "language:fortran",
            "language:android",
            "answer:FT-06",
            "gui and answer:FT-06",
            "answer:FT-20 or module:tickets",
        ],
    )
    def test_a_valid_expression_is_accepted(self, expression: str) -> None:
        assert TopicCondition.is_valid(expression) is True

    @pytest.mark.parametrize(
        "expression",
        ["", "module:unknown", "answer:XX-01", "language:Python", "sometimes"],
    )
    def test_an_invalid_expression_is_refused_without_raising(self, expression: str) -> None:
        assert TopicCondition.is_valid(expression) is False

    @pytest.mark.parametrize(
        ("expression", "expected"),
        [
            ("gui", []),
            ("gui and answer:FT-06", ["FT-06"]),
            ("answer:FT-20 or module:tickets or answer:TT-03", ["FT-20", "TT-03"]),
        ],
    )
    def test_answers_returns_the_answer_ids_in_order(self, expression: str, expected: List[str]) -> None:
        assert TopicCondition.answers(expression) == expected
