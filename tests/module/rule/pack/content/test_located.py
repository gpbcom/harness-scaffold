from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.module.rule.enums import RuleSeverity
from hscaffold.model.module.rule.pack.rule.rule import RulePackRule
from hscaffold.module.rule.pack.content.content import RulePackContent
from tests.module.rule.pack.content.helpers import (
    BROKEN,
    CLEAN,
    PREFIX,
    TOOL,
    command_enforcer,
    pattern_enforcer,
    review_enforcer,
    write_pack,
)

PAYLOAD = [BROKEN, CLEAN, TOOL, "docs/review.md"]


class TestLocated:
    def _rules(self, folder: Path, enforcers: List[Dict[str, JsonValue]]) -> List[RulePackRule]:
        files = write_pack(folder, ["ACME-1", "ACME-2"], enforcers)
        return RulePackContent().read(folder, files)

    def _located(
        self, folder: Path, enforcers: List[Dict[str, JsonValue]], severity: Optional[RuleSeverity] = None
    ) -> RulePackRule:
        rule = self._rules(folder, enforcers)[0]
        return RulePackContent().located(rule, PAYLOAD, PREFIX, severity)

    def test_the_examples_get_the_prefix(self, tmp_path: Path) -> None:
        located = self._located(tmp_path, [command_enforcer()])
        assert located.definition.examples.broken == f"{PREFIX}/{BROKEN}"
        assert located.definition.examples.clean == f"{PREFIX}/{CLEAN}"

    def test_the_path_of_an_enforcer_gets_the_prefix(self, tmp_path: Path) -> None:
        located = self._located(tmp_path, [review_enforcer("docs/review.md")])
        assert located.definition.enforcers[0].path == f"{PREFIX}/docs/review.md"

    @pytest.mark.parametrize("written", [TOOL, f"./{TOOL}"])
    def test_a_pack_file_in_a_command_line_gets_the_prefix(self, tmp_path: Path, written: str) -> None:
        located = self._located(tmp_path, [command_enforcer(f"python {written} {{file}}")])
        command = located.definition.enforcers[0].command
        assert command is not None
        assert command.line == f"python {PREFIX}/{TOOL} {{file}}"

    def test_a_pack_file_between_quotes_gets_the_prefix(self, tmp_path: Path) -> None:
        located = self._located(tmp_path, [command_enforcer(f"python '{TOOL}' {{file}}")])
        command = located.definition.enforcers[0].command
        assert command is not None
        assert f"{PREFIX}/{TOOL}" in command.line

    @pytest.mark.parametrize(
        "line", [f"python my{TOOL} {{file}}", f"python {TOOL}.bak {{file}}", "python -m tool {file}"]
    )
    def test_a_path_that_only_contains_a_pack_file_name_stays(self, tmp_path: Path, line: str) -> None:
        located = self._located(tmp_path, [command_enforcer(line)])
        command = located.definition.enforcers[0].command
        assert command is not None
        assert command.line == line

    def test_a_pattern_expression_stays(self, tmp_path: Path) -> None:
        located = self._located(tmp_path, [pattern_enforcer(f"{TOOL}|forbidden")])
        pattern = located.definition.enforcers[0].pattern
        assert pattern is not None
        assert pattern.expression == f"{TOOL}|forbidden"

    def test_the_severity_is_changed_only_when_one_is_given(self, tmp_path: Path) -> None:
        kept = self._located(tmp_path, [command_enforcer()])
        changed = self._located(tmp_path, [command_enforcer()], RuleSeverity.WARNING)
        assert kept.definition.severity is RuleSeverity.ERROR
        assert changed.definition.severity is RuleSeverity.WARNING

    def test_the_entry_and_the_page_are_unchanged(self, tmp_path: Path) -> None:
        rule = self._rules(tmp_path, [command_enforcer()])[0]
        located = RulePackContent().located(rule, PAYLOAD, PREFIX, RuleSeverity.WARNING)
        assert located.entry == rule.entry
        assert located.page == rule.page

    def test_the_first_rule_is_not_changed(self, tmp_path: Path) -> None:
        rule = self._rules(tmp_path, [command_enforcer()])[0]
        before = rule.model_copy(deep=True)
        RulePackContent().located(rule, PAYLOAD, PREFIX, RuleSeverity.WARNING)
        assert rule == before
