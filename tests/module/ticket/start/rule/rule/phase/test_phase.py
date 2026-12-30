from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.run.helpers import a_limit
from tests.module.ticket.start.rule.rule.helpers import TICKET, a_row, a_rule, judge, merge, write_plan

NEXT = "T2.01"


class TestStartRulePhase:
    def test_a_done_phase_without_its_report_holds_the_next_phase_even_without_a_plan(self, root: Path) -> None:
        merge(root, TICKET)
        rule = a_rule(root)
        verdict = judge(rule, a_row(NEXT))
        assert verdict.state is StartState.HELD
        assert StartRule.PLAN_REASON.format(ticket=NEXT) in verdict.reasons
        assert rule.phase.REASON.format(phase="P1") in verdict.reasons

    def test_no_report_is_required_when_the_configuration_says_so(self, root: Path) -> None:
        merge(root, TICKET)
        write_plan(root, NEXT, ["src/b.py"])
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "modules": {"tickets": True},
                "rules": {"efficiency": {"required-before-next-phase": False}},
            }
        )
        verdict = judge(StartRule(root, config, limit=a_limit()), a_row(NEXT))
        assert verdict.reasons == []
        assert verdict.state is StartState.READY
