from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

import pytest

from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.pattern.pattern import EnforcerPattern
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind
from hscaffold.model.module.rule.example.example import RuleExamples
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.enforcer.enforcer import RuleEnforcer

RULE_FILE = ".harness/rules/pages/RULE-1.yaml"
QUERY = "rules/queries/controller-sql.scm"
WHAT = "A controller never calls a SQL client."


class TestProof:
    QUERIES: ClassVar[Dict[str, str]] = {
        "python": (
            "(call function: (attribute object: (identifier) @client attribute: (identifier) @method) "
            '(#eq? @client "cursor") (#eq? @method "execute")) @violation\n'
        ),
        "typescript": (
            "(call_expression function: (member_expression object: (identifier) @client "
            'property: (property_identifier) @method) (#eq? @client "sql") (#eq? @method "query")) @violation\n'
        ),
    }
    NOTHING: ClassVar[Dict[str, str]] = {
        "python": (
            "(call function: (attribute object: (identifier) @client attribute: (identifier) @method) "
            '(#eq? @client "nothing") (#eq? @method "nothing")) @violation\n'
        ),
        "typescript": (
            "(call_expression function: (member_expression object: (identifier) @client "
            'property: (property_identifier) @method) (#eq? @client "nothing") (#eq? @method "nothing")) @violation\n'
        ),
    }
    EVERY_CALL: ClassVar[Dict[str, str]] = {
        "python": "(call function: (attribute object: (identifier) @client)) @violation\n",
        "typescript": "(call_expression function: (member_expression object: (identifier) @client)) @violation\n",
    }
    EXTENSION: ClassVar[Dict[str, str]] = {"python": "py", "typescript": "ts"}
    BROKEN_TEXT: ClassVar[Dict[str, str]] = {
        "python": 'def list_orders(cursor):\n    cursor.execute("SELECT * FROM orders")\n',
        "typescript": 'export function listOrders() {\n  sql.query("SELECT * FROM orders");\n}\n',
    }
    CLEAN_TEXT: ClassVar[Dict[str, str]] = {
        "python": (
            '# cursor.execute("SELECT * FROM orders")\ndef list_orders(repository):\n    return repository.all()\n'
        ),
        "typescript": (
            '// sql.query("SELECT * FROM orders")\nexport function listOrders() {\n  return repository.all();\n}\n'
        ),
    }

    def _write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _root(self, tmp_path: Path, language: str, query: Optional[str] = None) -> Path:
        root = tmp_path.resolve()
        self._write(root / QUERY, query if query is not None else self.QUERIES[language])
        extension = self.EXTENSION[language]
        self._write(root / f"examples/broken.{extension}", self.BROKEN_TEXT[language])
        self._write(root / f"examples/clean.{extension}", self.CLEAN_TEXT[language])
        return root

    def _broken(self, language: str) -> str:
        return f"examples/broken.{self.EXTENSION[language]}"

    def _clean(self, language: str) -> str:
        return f"examples/clean.{self.EXTENSION[language]}"

    def _enforcer(self) -> Enforcer:
        return Enforcer(kind=EnforcerKind.STRUCTURE, path=QUERY, what=WHAT)

    def _report(self, enforcers: List[Enforcer], broken: str, clean: str) -> RuleReport:
        definition = RuleDefinition(id="RULE-1", examples=RuleExamples(broken=broken, clean=clean), enforcers=enforcers)
        entry = RuleEntry(id="RULE-1", title="No SQL in a controller", statement=WHAT)
        return RuleReport(registry_path="registry.yaml", entries=[entry], definitions=[definition])

    def _prove(self, root: Path, report: RuleReport) -> RuleReport:
        return run(RuleEnforcer().prove(root, RulesConfig(), report))

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_structure_rule_fails_on_its_broken_example_naming_it(self, tmp_path: Path, language: str) -> None:
        root = self._root(tmp_path, language)
        outcome = run(RuleEnforcer().judge(self._enforcer(), root, self._broken(language)))
        assert outcome.failed is True
        assert outcome.names(self._broken(language))

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_structure_rule_passes_on_a_clean_example_that_names_the_call_in_a_comment(
        self, tmp_path: Path, language: str
    ) -> None:
        root = self._root(tmp_path, language)
        outcome = run(RuleEnforcer().judge(self._enforcer(), root, self._clean(language)))
        assert outcome.failed is False
        assert outcome.files == []

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_structure_rule_that_proves_itself_adds_no_finding(self, tmp_path: Path, language: str) -> None:
        root = self._root(tmp_path, language)
        report = self._report([self._enforcer()], self._broken(language), self._clean(language))
        assert self._prove(root, report).findings == []

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_query_that_matches_nothing_is_a_broken_example_that_passes(self, tmp_path: Path, language: str) -> None:
        root = self._root(tmp_path, language, self.NOTHING[language])
        report = self._report([self._enforcer()], self._broken(language), self._clean(language))
        assert self._prove(root, report).findings == [
            RuleFinding(
                kind=FindingKind.BROKEN_EXAMPLE_PASSES, rule_id="RULE-1", subject=self._broken(language), file=RULE_FILE
            )
        ]

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_query_that_matches_the_clean_example_too_flags_it(self, tmp_path: Path, language: str) -> None:
        root = self._root(tmp_path, language, self.EVERY_CALL[language])
        report = self._report([self._enforcer()], self._broken(language), self._clean(language))
        assert self._prove(root, report).findings == [
            RuleFinding(
                kind=FindingKind.CLEAN_EXAMPLE_FLAGGED, rule_id="RULE-1", subject=self._clean(language), file=RULE_FILE
            )
        ]

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_query_that_does_not_compile_makes_the_enforcer_unrunnable_once(
        self, tmp_path: Path, language: str
    ) -> None:
        root = self._root(tmp_path, language, "(this is not a query\n")
        report = self._report([self._enforcer()], self._broken(language), self._clean(language))
        assert self._prove(root, report).findings == [
            RuleFinding(kind=FindingKind.ENFORCER_UNRUNNABLE, rule_id="RULE-1", subject=WHAT, file=RULE_FILE)
        ]

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_an_example_in_a_file_type_with_no_grammar_makes_the_enforcer_unrunnable_once(
        self, tmp_path: Path, language: str
    ) -> None:
        root = self._root(tmp_path, language)
        self._write(root / "examples/broken.unknown", "a broken example\n")
        self._write(root / "examples/clean.unknown", "a clean example\n")
        report = self._report([self._enforcer()], "examples/broken.unknown", "examples/clean.unknown")
        assert self._prove(root, report).findings == [
            RuleFinding(kind=FindingKind.ENFORCER_UNRUNNABLE, rule_id="RULE-1", subject=WHAT, file=RULE_FILE)
        ]

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_pattern_and_a_structure_enforcer_both_run_and_only_the_failing_one_is_reported(
        self, tmp_path: Path, language: str
    ) -> None:
        root = self._root(tmp_path, language)
        pattern = Enforcer(
            kind=EnforcerKind.PATTERN, what="Matches nothing.", pattern=EnforcerPattern(expression="never-present")
        )
        report = self._report([pattern, self._enforcer()], self._broken(language), self._clean(language))
        assert self._prove(root, report).findings == [
            RuleFinding(
                kind=FindingKind.BROKEN_EXAMPLE_PASSES, rule_id="RULE-1", subject=self._broken(language), file=RULE_FILE
            )
        ]
