from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.module.rule.pack.content.content import RulePackContent
from tests.module.rule.pack.content.helpers import (
    PREFIX,
    command_enforcer,
    pattern_enforcer,
    review_enforcer,
    write_examples,
    write_pack,
)


class TestUnproved:
    def _findings(
        self, root: Path, enforcers: List[Dict[str, JsonValue]], broken: str = "", clean: str = ""
    ) -> List[RuleFinding]:
        folder = root / PREFIX
        files = write_pack(folder, ["ACME-1"], enforcers)
        if broken or clean:
            write_examples(folder, broken or "a forbidden word\n", clean or "all good\n")
        content = RulePackContent()
        payload = content.payload(files)
        rules = [content.located(rule, payload, PREFIX) for rule in content.read(folder, files)]
        return run(content.unproved(root, rules))

    def test_rules_that_prove_themselves_give_no_finding(self, tmp_path: Path) -> None:
        assert self._findings(tmp_path, [command_enforcer(), pattern_enforcer()]) == []

    def test_a_rule_whose_broken_example_passes_is_named(self, tmp_path: Path) -> None:
        findings = self._findings(tmp_path, [pattern_enforcer("never-present")])
        assert [(item.kind, item.rule_id) for item in findings] == [(FindingKind.BROKEN_EXAMPLE_PASSES, "ACME-1")]

    def test_a_rule_whose_clean_example_is_flagged_is_named(self, tmp_path: Path) -> None:
        findings = self._findings(tmp_path, [pattern_enforcer(r"\w")])
        assert [(item.kind, item.rule_id) for item in findings] == [(FindingKind.CLEAN_EXAMPLE_FLAGGED, "ACME-1")]

    def test_a_rule_with_only_a_review_enforcer_is_unrunnable(self, tmp_path: Path) -> None:
        findings = self._findings(tmp_path, [review_enforcer()])
        assert [(item.kind, item.rule_id) for item in findings] == [(FindingKind.ENFORCER_UNRUNNABLE, "ACME-1")]

    def test_a_command_enforcer_runs_a_script_of_the_pack(self, tmp_path: Path) -> None:
        findings = self._findings(tmp_path, [command_enforcer()], clean="a forbidden word too\n")
        assert [(item.kind, item.rule_id) for item in findings] == [(FindingKind.CLEAN_EXAMPLE_FLAGGED, "ACME-1")]

    def test_no_rule_gives_no_finding(self, tmp_path: Path) -> None:
        assert run(RulePackContent().unproved(tmp_path, [])) == []
