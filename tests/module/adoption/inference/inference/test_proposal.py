from __future__ import annotations

# Standard library imports
import io
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.module.adoption.inference.inference.inference import ConventionInference
from hscaffold.module.adoption.inference.rule.rule import InferredRuleMaker
from tests.module.adoption.inference.fake.tool import StandInTool
from tests.module.adoption.inference.inference.helpers import (
    EVIDENCE_PATH,
    STATEMENT,
    a_convention,
    a_routing,
    an_inference,
    inferred,
)


class TestProposal:
    def test_the_inference_asks_the_convention_analyst(self) -> None:
        assert ConventionInference.KIND is AgentKind.CONVENTION_ANALYST
        assert ConventionInference.TASK_ID == "adoption-inference"

    def test_a_given_routing_names_the_tool_that_is_run(self, project: Path, tool: StandInTool, tmp_path: Path) -> None:
        tool.plan(tool.answer({"conventions": [a_convention()]}))
        inference = an_inference(
            project, tmp_path / "missing" / "claude", tmp_path / "state", routing=a_routing(tool.executable)
        )

        rules = inferred(inference)

        assert len(tool.calls()) == 1
        assert [rule.statement for rule in rules] == [STATEMENT]

    def test_a_habit_of_the_code_becomes_a_proposed_rule_with_its_evidence(
        self, inference: ConventionInference, tool: StandInTool, project: Path
    ) -> None:
        tool.plan(tool.answer({"conventions": [a_convention()]}))

        rules = inferred(inference)

        assert [rule.statement for rule in rules] == [STATEMENT]
        assert rules[0].status == ExtractedRuleStatus.PROPOSED
        assert rules[0].origin == ExtractedRuleOrigin.INFERRED
        assert [(source.kind, source.path, source.line_start) for source in rules[0].sources] == [
            (RuleSourceKind.INFERRED, EVIDENCE_PATH, 1)
        ]
        assert (project / rules[0].sources[0].path).is_file()
        assert InferredRuleMaker("claude-code").label(rules[0]) == f"{STATEMENT} (Proposed)"
        assert inference.skip_reason is None
        assert inference.incomplete is False

    def test_the_rule_names_the_adapter_that_read_the_code(
        self, inference: ConventionInference, tool: StandInTool
    ) -> None:
        tool.plan(tool.answer({"conventions": [a_convention()]}))

        rules = inferred(inference)

        assert [source.read_by for source in rules[0].sources] == ["claude-code"]

    def test_a_status_claimed_by_the_agent_is_ignored(self, inference: ConventionInference, tool: StandInTool) -> None:
        tool.plan(tool.answer({"conventions": [a_convention(status="confirmed")]}))

        rules = inferred(inference)

        assert [rule.status for rule in rules] == [ExtractedRuleStatus.PROPOSED]

    @pytest.mark.parametrize(
        ("path", "line"),
        [("src/app/missing_service.py", 1), (EVIDENCE_PATH, 99)],
        ids=["missing-file", "missing-line"],
    )
    def test_a_convention_citing_what_does_not_exist_is_dropped(
        self, inference: ConventionInference, tool: StandInTool, path: str, line: int
    ) -> None:
        invented = a_convention(statement="Every repository is cached", path=path, line=line)
        tool.plan(tool.answer({"conventions": [invented, a_convention()]}))

        rules = inferred(inference)

        assert [rule.statement for rule in rules] == [STATEMENT]

    def test_without_a_terminal_every_inferred_rule_stays_proposed(
        self, inference: ConventionInference, tool: StandInTool, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(sys, "stdin", io.StringIO())
        tool.plan(
            tool.answer(
                {
                    "conventions": [
                        a_convention(status="confirmed"),
                        a_convention(statement="Every module holds one class"),
                    ]
                }
            )
        )

        rules = inferred(inference)

        assert [rule.status for rule in rules] == [ExtractedRuleStatus.PROPOSED, ExtractedRuleStatus.PROPOSED]
