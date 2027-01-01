from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.rule.budget.file.file import BudgetFile
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.check.check import RuleCheck


class TestReport:
    REGISTRY: str = ".harness/rules/enforcement.json"

    @staticmethod
    def entry(rule_id: str, retired: bool = False) -> RuleEntry:
        return RuleEntry(id=rule_id, title="Title.", statement="A statement.", retired=retired)

    @staticmethod
    def registry(rules: Dict[str, List[Tuple[EnforcerKind, str]]]) -> EnforcementRegistry:
        return EnforcementRegistry(
            rules=[
                RuleEnforcement(
                    rule_id=rule_id,
                    enforcers=[Enforcer(kind=kind, path=path, what="Proves it.") for kind, path in enforcers],
                )
                for rule_id, enforcers in rules.items()
            ]
        )

    @staticmethod
    def finding(
        kind: FindingKind, rule_id: str, subject: Optional[str] = None, file: Optional[str] = None
    ) -> RuleFinding:
        return RuleFinding(kind=kind, rule_id=rule_id, subject=subject, file=file)

    def report(
        self,
        entries: List[RuleEntry],
        rules: Dict[str, List[Tuple[EnforcerKind, str]]],
        findings: List[RuleFinding],
        page_count: int = 0,
        questions: Optional[List[RuleFinding]] = None,
        definitions: Optional[List[RuleDefinition]] = None,
        budget: Optional[BudgetMeasure] = None,
    ) -> RuleReport:
        return RuleReport(
            questions=questions or [],
            definitions=definitions or [],
            entries=entries,
            page_count=page_count,
            registry_path=self.REGISTRY,
            registry=self.registry(rules),
            findings=findings,
            budget=budget,
        )

    @staticmethod
    def question(rule_id: str) -> RuleFinding:
        return RuleFinding(
            kind=FindingKind.EXAMPLES_MISSING,
            rule_id=rule_id,
            subject="no examples, add them?",
            file=f".harness/rules/pages/{rule_id}.yaml",
        )

    @staticmethod
    def definition(rule_id: str, kinds: List[str]) -> RuleDefinition:
        raw: Dict[str, JsonValue] = {
            "id": rule_id,
            "examples": {"broken": "e/broken.txt", "clean": "e/clean.txt"},
            "enforcers": [
                {
                    "kind": kind,
                    "path": "docs/r.md" if kind == "review" else None,
                    "what": "Proves it.",
                    **({"pattern": "forbidden"} if kind == "pattern" else {}),
                }
                for kind in kinds
            ],
        }
        return RuleDefinition.model_validate(raw)

    def show(self, report: RuleReport, project: str = "acme-shop") -> str:
        stream = io.StringIO()
        probe = ModeProbe(
            environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True
        )
        RuleCheck(Path("project"), TerminalConsole(probe=probe)).show(report, project)
        return stream.getvalue()

    def lines(self, output: str) -> List[str]:
        return [" ".join(line.split()) for line in output.splitlines() if line.strip()]

    def row(self, output: str, rule_id: str) -> str:
        rows = [line for line in self.lines(output) if line.startswith(rule_id + " ")]
        assert len(rows) == 1, output
        return rows[0]

    def test_the_output_is_plain_with_no_colour_code(self) -> None:
        output = self.show(self.report([self.entry("RULE-1")], {"RULE-1": [(EnforcerKind.TEST, "t.py")]}, []))
        assert "\x1b" not in output

    def test_the_header_names_the_command_and_the_project(self) -> None:
        output = self.show(self.report([self.entry("RULE-1")], {"RULE-1": [(EnforcerKind.TEST, "t.py")]}, []))
        header = self.lines(output)[0]
        assert "rule check" in header
        assert "project: acme-shop" in header

    def test_the_rules_line_counts_the_entries_the_pages_and_names_the_registry(self) -> None:
        report = self.report(
            [self.entry("RULE-1"), self.entry("RULE-2")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")], "RULE-2": [(EnforcerKind.SCRIPT, "s.py")]},
            [],
            page_count=2,
        )
        lines = self.lines(self.show(report))
        assert f"Rules 2 in the index, 2 pages, registry {self.REGISTRY}" in lines

    def test_the_table_has_its_three_columns(self) -> None:
        output = self.show(self.report([self.entry("RULE-1")], {"RULE-1": [(EnforcerKind.TEST, "t.py")]}, []))
        assert "RULE ENFORCERS VERDICT" in self.lines(output)

    def test_a_rule_with_a_test_and_a_script_is_ok(self) -> None:
        report = self.report(
            [self.entry("RULE-1")], {"RULE-1": [(EnforcerKind.TEST, "t.py"), (EnforcerKind.SCRIPT, "s.py")]}, []
        )
        row = self.row(self.show(report), "RULE-1")
        assert "test, script" in row
        assert row.endswith("ok")

    def test_a_rule_with_an_agent_only_fails_as_reading_only(self) -> None:
        report = self.report(
            [self.entry("RULE-3")],
            {"RULE-3": [(EnforcerKind.AGENT, "a.md")]},
            [self.finding(FindingKind.READING_ONLY, "RULE-3")],
        )
        row = self.row(self.show(report), "RULE-3")
        assert "agent" in row
        assert row.endswith("FAIL reading only")

    def test_a_rule_with_no_enforcer_fails_as_unenforced_and_shows_none(self) -> None:
        report = self.report([self.entry("RULE-4")], {}, [self.finding(FindingKind.UNENFORCED, "RULE-4")])
        row = self.row(self.show(report), "RULE-4")
        assert "none" in row
        assert row.endswith("FAIL unenforced")

    def test_a_kind_whose_path_is_not_found_is_written_with_its_path(self) -> None:
        report = self.report(
            [self.entry("RULE-5")],
            {"RULE-5": [(EnforcerKind.TEST, "tests/rules/test_old.py")]},
            [self.finding(FindingKind.PATH_NOT_FOUND, "RULE-5", "tests/rules/test_old.py", self.REGISTRY)],
        )
        row = self.row(self.show(report), "RULE-5")
        assert "test tests/rules/test_old.py" in row
        assert row.endswith("FAIL path not found")

    def test_a_rule_with_no_page_fails_as_page_missing(self) -> None:
        report = self.report(
            [self.entry("RULE-6")],
            {"RULE-6": [(EnforcerKind.SCRIPT, "s.py")]},
            [self.finding(FindingKind.PAGE_MISSING, "RULE-6", ".harness/rules/pages/RULE-6.md")],
        )
        row = self.row(self.show(report), "RULE-6")
        assert row.endswith("FAIL page missing")

    def test_several_findings_of_one_rule_are_joined_by_commas(self) -> None:
        report = self.report(
            [self.entry("RULE-4")],
            {},
            [
                self.finding(FindingKind.PAGE_MISSING, "RULE-4", "p.md"),
                self.finding(FindingKind.UNENFORCED, "RULE-4"),
            ],
        )
        assert self.row(self.show(report), "RULE-4").endswith("FAIL page missing, unenforced")

    def test_a_retired_rule_is_written_retired(self) -> None:
        report = self.report([self.entry("RULE-8", retired=True)], {}, [])
        assert self.row(self.show(report), "RULE-8").endswith("retired")

    def test_a_long_statement_is_listed_under_the_index(self) -> None:
        report = self.report(
            [self.entry("RULE-7")],
            {"RULE-7": [(EnforcerKind.TEST, "t.py")]},
            [self.finding(FindingKind.STATEMENT_TOO_LONG, "RULE-7", "statement is 5 lines, the limit is 3")],
        )
        output = self.show(report)
        assert "Index RULE-7: statement is 5 lines, the limit is 3 FAIL" in self.lines(output)
        assert self.row(output, "RULE-7").endswith("ok")

    def test_a_page_with_no_entry_is_listed_under_the_index(self) -> None:
        report = self.report(
            [self.entry("RULE-1")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")]},
            [self.finding(FindingKind.PAGE_UNLISTED, "RULE-9", ".harness/rules/pages/RULE-9.md")],
        )
        expected = "Index RULE-9: page .harness/rules/pages/RULE-9.md is not in the index FAIL"
        assert expected in self.lines(self.show(report))

    def test_a_registry_entry_for_an_unknown_rule_is_listed_under_the_index(self) -> None:
        report = self.report(
            [self.entry("RULE-1")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")]},
            [self.finding(FindingKind.ENTRY_UNKNOWN, "RULE-8", "RULE-8", self.REGISTRY)],
        )
        expected = "Index RULE-8: registry entry for a rule not in the index FAIL"
        assert expected in self.lines(self.show(report))

    def test_an_empty_report_says_so(self) -> None:
        lines = self.lines(self.show(self.report([], {}, [])))
        assert lines[-1] == "No rules in the index. Add one with hscaffold rule new."

    def test_a_passing_report_ends_with_the_count_of_rules(self) -> None:
        report = self.report(
            [self.entry("RULE-1"), self.entry("RULE-2")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")], "RULE-2": [(EnforcerKind.SCRIPT, "s.py")]},
            [],
        )
        assert self.lines(self.show(report))[-1] == "All 2 rules are enforced."

    def test_a_failing_report_ends_with_the_numbers_of_findings_in_the_rules_and_the_index(self) -> None:
        report = self.report(
            [self.entry("RULE-3"), self.entry("RULE-4"), self.entry("RULE-7")],
            {"RULE-3": [(EnforcerKind.AGENT, "a.md")], "RULE-7": [(EnforcerKind.TEST, "t.py")]},
            [
                self.finding(FindingKind.READING_ONLY, "RULE-3"),
                self.finding(FindingKind.UNENFORCED, "RULE-4"),
                self.finding(FindingKind.STATEMENT_TOO_LONG, "RULE-7", "statement is 5 lines, the limit is 3"),
            ],
        )
        assert self.lines(self.show(report))[-1] == "2 findings in rules, 1 in the index. Exit code 1."

    def test_a_rule_with_a_question_is_asked(self) -> None:
        report = self.report(
            [self.entry("RULE-1")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")]},
            [],
            questions=[self.question("RULE-1")],
        )
        assert self.row(self.show(report), "RULE-1").endswith("ASK no examples, add them?")
        assert RuleCheck.ASK == "ASK no examples, add them?"

    def test_a_failure_wins_over_a_question(self) -> None:
        report = self.report(
            [self.entry("RULE-4")],
            {},
            [self.finding(FindingKind.UNENFORCED, "RULE-4")],
            questions=[self.question("RULE-4")],
        )
        row = self.row(self.show(report), "RULE-4")
        assert row.endswith("FAIL unenforced")
        assert "ASK" not in row

    def test_a_retired_rule_stays_retired_whatever_the_questions(self) -> None:
        report = self.report([self.entry("RULE-8", retired=True)], {}, [], questions=[self.question("RULE-8")])
        assert self.row(self.show(report), "RULE-8").endswith("retired")

    def test_one_question_is_added_to_the_done_line(self) -> None:
        report = self.report(
            [self.entry("RULE-1")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")]},
            [],
            questions=[self.question("RULE-1")],
        )
        assert self.lines(self.show(report))[-1] == "All 1 rules are enforced. 1 question."

    def test_two_questions_are_added_to_the_done_line(self) -> None:
        report = self.report(
            [self.entry("RULE-1"), self.entry("RULE-2")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")], "RULE-2": [(EnforcerKind.TEST, "t.py")]},
            [],
            questions=[self.question("RULE-1"), self.question("RULE-2")],
        )
        assert self.lines(self.show(report))[-1] == "All 2 rules are enforced. 2 questions."

    def test_questions_are_added_to_the_failed_line(self) -> None:
        report = self.report(
            [self.entry("RULE-1"), self.entry("RULE-4")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")]},
            [self.finding(FindingKind.UNENFORCED, "RULE-4")],
            questions=[self.question("RULE-1")],
        )
        assert self.lines(self.show(report))[-1] == "1 findings in rules, 0 in the index. Exit code 1. 1 question."

    def test_no_question_adds_nothing_to_the_last_line(self) -> None:
        report = self.report([self.entry("RULE-1")], {"RULE-1": [(EnforcerKind.TEST, "t.py")]}, [])
        assert "question" not in self.lines(self.show(report))[-1]

    def test_the_enforcers_of_the_rule_file_follow_the_registry_ones(self) -> None:
        report = self.report(
            [self.entry("RULE-1")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")]},
            [],
            definitions=[self.definition("RULE-1", ["pattern", "review"])],
        )
        assert "test, pattern, review" in self.row(self.show(report), "RULE-1")

    def test_a_rule_file_enforcer_whose_path_is_not_found_is_written_with_its_path(self) -> None:
        report = self.report(
            [self.entry("RULE-1")],
            {},
            [self.finding(FindingKind.PATH_NOT_FOUND, "RULE-1", "docs/r.md", ".harness/rules/pages/RULE-1.yaml")],
            definitions=[self.definition("RULE-1", ["pattern", "review"])],
        )
        row = self.row(self.show(report), "RULE-1")
        assert "pattern, review docs/r.md" in row
        assert row.endswith("FAIL path not found")

    INDEX: str = ".harness/rules/index.md"

    def passing_budget(self) -> BudgetMeasure:
        files = [BudgetFile(path="CLAUDE.md", size_bytes=31000), BudgetFile(path=self.INDEX, size_bytes=9000)]
        return BudgetMeasure(files=files, index_path=self.INDEX)

    def failing_budget(self) -> BudgetMeasure:
        files = [BudgetFile(path="CLAUDE.md", size_bytes=60000), BudgetFile(path=self.INDEX, size_bytes=9000)]
        finding = RuleFinding(kind=FindingKind.BUDGET_SESSION_EXCEEDED, subject="69,000 bytes, the limit is 48,500")
        return BudgetMeasure(files=files, index_path=self.INDEX, findings=[finding])

    def one_rule(self, budget: Optional[BudgetMeasure], questions: Optional[List[RuleFinding]] = None) -> RuleReport:
        return self.report(
            [self.entry("RULE-1")],
            {"RULE-1": [(EnforcerKind.TEST, "t.py")]},
            [],
            questions=questions,
            budget=budget,
        )

    def test_a_report_with_no_budget_prints_no_budget_part(self) -> None:
        output = self.show(self.one_rule(None))
        assert "Budget bytes loaded by every session" not in " ".join(output.split())

    def test_a_passing_budget_is_printed_with_its_two_measures(self) -> None:
        lines = self.lines(self.show(self.one_rule(self.passing_budget())))
        assert "Budget bytes loaded by every session" in lines
        assert "index 9,000 / 12,000 (default) ok" in lines
        assert "all loaded files 40,000 / 48,500 (default) ok" in lines

    def test_the_budget_comes_after_the_rules_table_and_before_the_last_line(self) -> None:
        lines = self.lines(self.show(self.one_rule(self.passing_budget())))
        rule_row = next(i for i, line in enumerate(lines) if line.startswith("RULE-1 "))
        title = lines.index("Budget bytes loaded by every session")
        assert rule_row < title < len(lines) - 1

    def test_a_passing_budget_ends_with_the_done_budget_line(self) -> None:
        lines = self.lines(self.show(self.one_rule(self.passing_budget())))
        assert lines[-1] == "All 1 rules are enforced and within the budget."
        assert RuleCheck.DONE_BUDGET == "All {count} rules are enforced and within the budget."

    def test_a_failing_budget_prints_its_fail_line_and_the_largest_files(self) -> None:
        lines = self.lines(self.show(self.one_rule(self.failing_budget())))
        assert "all loaded files 69,000 / 48,500 (default) FAIL" in lines
        assert "largest files" in lines
        assert "CLAUDE.md 60,000" in lines

    def test_a_failing_budget_ends_with_the_failed_budget_line(self) -> None:
        lines = self.lines(self.show(self.one_rule(self.failing_budget())))
        assert lines[-1] == "0 findings in rules, 0 in the index, 1 in the budget. Exit code 1."

    def test_a_failing_budget_and_a_failing_rule_are_counted_apart(self) -> None:
        report = self.report(
            [self.entry("RULE-4")],
            {},
            [self.finding(FindingKind.UNENFORCED, "RULE-4")],
            budget=self.failing_budget(),
        )
        assert self.lines(self.show(report))[-1] == "1 findings in rules, 0 in the index, 1 in the budget. Exit code 1."

    def test_a_question_is_added_to_the_done_budget_line(self) -> None:
        report = self.one_rule(self.passing_budget(), questions=[self.question("RULE-1")])
        assert self.lines(self.show(report))[-1] == "All 1 rules are enforced and within the budget. 1 question."

    def test_an_empty_index_with_a_failing_budget_says_so_and_ends_with_the_failed_budget_line(self) -> None:
        lines = self.lines(self.show(self.report([], {}, [], budget=self.failing_budget())))
        assert "No rules in the index. Add one with hscaffold rule new." in lines
        assert lines[-1] == "0 findings in rules, 0 in the index, 1 in the budget. Exit code 1."

    def test_an_empty_index_with_a_passing_budget_adds_no_last_line(self) -> None:
        lines = self.lines(self.show(self.report([], {}, [], budget=self.passing_budget())))
        assert "No rules in the index. Add one with hscaffold rule new." in lines
        assert not any("Exit code 1" in line or "within the budget." in line for line in lines)
