from __future__ import annotations

# Standard library imports
import json

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.module.adoption.inference.inference.inference import ConventionInference
from tests.module.adoption.inference.fake.tool import StandInTool
from tests.module.adoption.inference.inference.helpers import (
    STATEMENT,
    a_convention,
    an_extracted_rule,
    inferred,
)


def an_envelope(text: str) -> str:
    return json.dumps({"type": "result", "is_error": False, "result": text})


class TestRetry:
    @pytest.mark.parametrize(
        ("stdout", "skip_reason"),
        [
            ("not json", "The answer of Claude Code was not structured data."),
            (an_envelope('{"conventions": "none"}'), "The answer of Claude Code was not structured data."),
            (
                an_envelope('{"conventions": [], "summary": "Tidy."}'),
                "The answer of Claude Code was not structured data.",
            ),
            (an_envelope("The code looks tidy."), "The run of Claude Code failed, so its output was discarded."),
        ],
        ids=["unreadable-output", "conventions-not-a-list", "unknown-key", "text-answer"],
    )
    def test_an_answer_the_call_refuses_is_asked_twice_then_skipped(
        self, inference: ConventionInference, tool: StandInTool, stdout: str, skip_reason: str
    ) -> None:
        tool.plan(tool.raw(stdout))
        rule = an_extracted_rule()

        rules = inferred(inference, [rule])

        assert len(tool.calls()) == 2
        assert rules == [rule]
        assert inference.skip_reason == skip_reason
        assert inference.incomplete is False

    def test_a_second_valid_answer_is_used(self, inference: ConventionInference, tool: StandInTool) -> None:
        tool.plan(tool.raw("not json"), tool.answer({"conventions": [a_convention()]}))

        rules = inferred(inference)

        assert len(tool.calls()) == 2
        assert [(rule.statement, rule.status) for rule in rules] == [(STATEMENT, ExtractedRuleStatus.PROPOSED)]
        assert inference.skip_reason is None
