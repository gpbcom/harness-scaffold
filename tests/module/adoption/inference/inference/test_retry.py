from __future__ import annotations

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


class TestRetry:
    def test_the_agent_is_run_again_once_at_most(self) -> None:
        assert ConventionInference.RETRIES == 1

    @pytest.mark.parametrize(
        "stdout",
        [
            "not json",
            '{"type": "result", "is_error": false, "result": "The code looks tidy."}',
            '{"type": "result", "is_error": false, "result": "{\\"conventions\\": \\"none\\"}"}',
        ],
        ids=["unreadable-output", "text-answer", "conventions-not-a-list"],
    )
    def test_an_answer_that_is_not_structured_is_retried_once_then_skipped(
        self, inference: ConventionInference, tool: StandInTool, stdout: str
    ) -> None:
        tool.plan(tool.raw(stdout))
        rule = an_extracted_rule()

        rules = inferred(inference, [rule])

        assert len(tool.calls()) == 2
        assert rules == [rule]
        assert inference.skip_reason

    def test_a_second_valid_answer_is_used(self, inference: ConventionInference, tool: StandInTool) -> None:
        tool.plan(tool.raw("not json"), tool.answer({"conventions": [a_convention()]}))

        rules = inferred(inference)

        assert len(tool.calls()) == 2
        assert [(rule.statement, rule.status) for rule in rules] == [(STATEMENT, ExtractedRuleStatus.PROPOSED)]
        assert inference.skip_reason is None
