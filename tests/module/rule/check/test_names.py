from __future__ import annotations

import io
from pathlib import Path
from typing import List

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.check.check import RuleCheck


class TestEnforcerNames:
    REVIEW = Enforcer.model_validate({"kind": "review", "path": "docs/r.md", "what": "Proves it."})

    @staticmethod
    def pattern(expression: str) -> Enforcer:
        return Enforcer.model_validate({"kind": "pattern", "what": "Proves it.", "pattern": {"expression": expression}})

    def row(self, registry: List[Enforcer], definition: List[Enforcer]) -> str:
        entry = RuleEntry(id="RULE-1", title="Title.", statement="A statement.")
        rule = RuleDefinition.model_validate(
            {
                "id": "RULE-1",
                "examples": {"broken": "e/broken.txt", "clean": "e/clean.txt"},
                "enforcers": [item.model_dump(mode="json") for item in definition],
            }
        )
        report = RuleReport(
            entries=[entry],
            definitions=[rule],
            page_count=0,
            registry_path=".harness/rules/enforcement.json",
            registry=EnforcementRegistry(rules=[RuleEnforcement(rule_id="RULE-1", enforcers=registry)]),
            findings=[],
        )
        stream = io.StringIO()
        probe = ModeProbe(
            environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True
        )
        RuleCheck(Path("project"), TerminalConsole(probe=probe)).show(report, "acme-shop")
        rows = [" ".join(line.split()) for line in stream.getvalue().splitlines() if line.startswith("RULE-1 ")]
        assert len(rows) == 1, stream.getvalue()
        return rows[0]

    def test_an_enforcer_equal_in_the_registry_and_the_rule_file_is_named_once(self) -> None:
        row = self.row([self.pattern("print")], [self.pattern("print")])

        assert row.count("pattern") == 1

    def test_an_enforcer_of_the_registry_only_is_named(self) -> None:
        assert "pattern, review" in self.row([self.pattern("print")], [self.REVIEW])

    def test_different_enforcers_of_one_kind_are_each_named(self) -> None:
        row = self.row([self.pattern("print")], [self.pattern("breakpoint")])

        assert row.count("pattern") == 2

    def test_only_the_enforcer_that_is_equal_is_dropped(self) -> None:
        row = self.row([self.pattern("print"), self.REVIEW], [self.pattern("print"), self.pattern("other")])

        assert row.count("pattern") == 2
        assert row.count("review") == 1
