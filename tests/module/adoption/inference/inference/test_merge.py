from __future__ import annotations

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.module.adoption.inference.inference.inference import ConventionInference
from tests.module.adoption.inference.fake.tool import StandInTool
from tests.module.adoption.inference.inference.helpers import (
    EVIDENCE_PATH,
    STATEMENT,
    a_convention,
    an_extracted_rule,
    inferred,
)


class TestMerge:
    def test_a_convention_restating_an_extracted_rule_adds_its_source_to_that_rule(
        self, inference: ConventionInference, tool: StandInTool
    ) -> None:
        tool.plan(tool.answer({"conventions": [a_convention(statement=f"  {STATEMENT.upper()}.")]}))

        rules = inferred(inference, [an_extracted_rule(statement=STATEMENT)])

        assert len(rules) == 1
        assert rules[0].id == "AR-01"
        assert rules[0].statement == STATEMENT
        assert rules[0].origin == ExtractedRuleOrigin.LINTER
        assert rules[0].status == ExtractedRuleStatus.EXTRACTED
        assert [(source.kind, source.path) for source in rules[0].sources] == [
            (RuleSourceKind.LINTER_CONFIG, "pyproject.toml"),
            (RuleSourceKind.INFERRED, EVIDENCE_PATH),
        ]
