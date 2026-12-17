from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

import pytest
import yaml

from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.exception import (
    SERuleIndexMalformedError,
    SERuleRegistryUnreadableError,
    SERuleUnknownError,
)


class TestRuleCheck:
    INDEX: ClassVar[str] = ".harness/rules/index.md"
    PAGES: ClassVar[str] = ".harness/rules/pages"
    REGISTRY: ClassVar[str] = ".harness/rules/enforcement.json"
    PAGE: ClassVar[str] = '# <a id="{anchor}"></a>{id}: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'

    @staticmethod
    def write(path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    @staticmethod
    def entry_line(rule_id: str, retired: bool = False) -> str:
        mark = " *Retired.*" if retired else ""
        return f'- <a id="{rule_id.lower()}"></a>[**{rule_id}**](pages/{rule_id}.md) **Title.**{mark} A statement.\n'

    @staticmethod
    def snapshot(root: Path) -> Dict[str, Tuple[bytes, int]]:
        result: Dict[str, Tuple[bytes, int]] = {}
        for folder, _, names in os.walk(root):
            for name in names:
                path = Path(folder) / name
                result[str(path)] = (path.read_bytes(), path.stat().st_mtime_ns)
        return result

    def project(
        self,
        root: Path,
        index_lines: List[str],
        pages: Optional[Dict[str, str]] = None,
        registry: Optional[Dict[str, List[Tuple[str, str]]]] = None,
        files: Optional[List[str]] = None,
    ) -> None:
        self.write(root / self.INDEX, "# Rules\n\n" + "".join(index_lines))
        for page_id, text in (pages or {}).items():
            self.write(root / self.PAGES / f"{page_id}.md", text)
        if registry is not None:
            rules = {
                rule_id: [{"kind": kind, "path": path, "what": "Proves it."} for kind, path in enforcers]
                for rule_id, enforcers in registry.items()
            }
            self.write(root / self.REGISTRY, json.dumps({"rules": rules}))
        for name in files or []:
            self.write(root / name, "x\n")

    def definition(
        self,
        root: Path,
        rule_id: str,
        enforcers: List[Dict[str, str]],
        broken: str = "examples/broken.txt",
        clean: str = "examples/clean.txt",
    ) -> None:
        data = {"id": rule_id, "examples": {"broken": broken, "clean": clean}, "enforcers": enforcers}
        self.write(root / self.PAGES / f"{rule_id}.yaml", yaml.safe_dump(data, sort_keys=False))

    def examples(self, root: Path) -> None:
        self.write(root / "examples/broken.txt", "forbidden\n")
        self.write(root / "examples/clean.txt", "fine\n")

    def page(self, rule_id: str) -> str:
        return self.PAGE.format(anchor=rule_id.lower(), id=rule_id)

    def kinds(self, report: RuleReport) -> List[FindingKind]:
        return [finding.kind for finding in report.findings]

    def test_a_rule_with_a_test_and_an_agent_passes(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1")],
            {"RULE-1": self.page("RULE-1")},
            {"RULE-1": [("test", "tests/test_a.py"), ("agent", "agents/reviewer.md")]},
            ["tests/test_a.py", "agents/reviewer.md"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert report.passed
        assert [entry.id for entry in report.entries] == ["RULE-1"]
        assert report.page_count == 1
        assert report.registry_path == self.REGISTRY
        assert report.statement_lines_max == 3

    def test_a_rule_with_a_script_only_passes(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1")],
            {"RULE-1": self.page("RULE-1")},
            {"RULE-1": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        assert RuleCheck().inspect(tmp_path, RulesConfig()).passed

    def test_a_rule_with_an_agent_only_is_reading_only(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-3")],
            {"RULE-3": self.page("RULE-3")},
            {"RULE-3": [("agent", "agents/reviewer.md")]},
            ["agents/reviewer.md"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.READING_ONLY]
        assert report.findings[0].rule_id == "RULE-3"

    def test_a_rule_with_no_registry_entry_is_unenforced(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-4")], {"RULE-4": self.page("RULE-4")}, {})
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.UNENFORCED]
        assert report.findings[0].rule_id == "RULE-4"

    def test_a_missing_registry_file_leaves_every_rule_unenforced(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-4")], {"RULE-4": self.page("RULE-4")})
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.UNENFORCED]

    def test_a_deleted_test_file_names_its_path(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-5")],
            {"RULE-5": self.page("RULE-5")},
            {"RULE-5": [("test", "tests/rules/test_old.py"), ("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.PATH_NOT_FOUND]
        finding = report.findings[0]
        assert finding.rule_id == "RULE-5"
        assert finding.subject == "tests/rules/test_old.py"
        assert finding.file == self.REGISTRY

    def test_every_missing_path_gets_its_own_finding(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-5")],
            {"RULE-5": self.page("RULE-5")},
            {"RULE-5": [("test", "tests/a.py"), ("script", "scripts/b.py")]},
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert [finding.subject for finding in report.findings] == ["tests/a.py", "scripts/b.py"]

    def test_a_missing_page_names_its_path_and_the_index_line(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-6")],
            {},
            {"RULE-6": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.PAGE_MISSING]
        finding = report.findings[0]
        assert finding.rule_id == "RULE-6"
        assert finding.subject == f"{self.PAGES}/RULE-6.md"
        assert finding.file == self.INDEX
        assert finding.line == 3

    @pytest.mark.parametrize("part", ["Rule", "Why", "Check"])
    def test_a_page_without_a_part_names_that_part(self, tmp_path: Path, part: str) -> None:
        text = self.page("RULE-1").replace(f"## {part}", f"### {part}")
        self.project(
            tmp_path,
            [self.entry_line("RULE-1")],
            {"RULE-1": text},
            {"RULE-1": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.PAGE_PART_MISSING]
        assert report.findings[0].rule_id == "RULE-1"
        assert report.findings[0].subject == part
        assert report.findings[0].file == f"{self.PAGES}/RULE-1.md"

    def test_a_statement_over_the_limit_names_its_size_and_the_limit(self, tmp_path: Path) -> None:
        line = self.entry_line("RULE-7") + "  two\n  three\n  four\n"
        self.project(
            tmp_path,
            [line],
            {"RULE-7": self.page("RULE-7")},
            {"RULE-7": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.STATEMENT_TOO_LONG]
        finding = report.findings[0]
        assert finding.rule_id == "RULE-7"
        assert finding.subject == "statement is 4 lines, the limit is 3"
        assert finding.file == self.INDEX
        assert finding.line == 3

    def test_the_limit_is_read_from_the_settings(self, tmp_path: Path) -> None:
        line = self.entry_line("RULE-7") + "  two\n  three\n  four\n"
        self.project(
            tmp_path,
            [line],
            {"RULE-7": self.page("RULE-7")},
            {"RULE-7": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig.model_validate({"statement-lines-max": 4}))
        assert report.passed
        assert report.statement_lines_max == 4

    def test_a_page_with_no_entry_is_unlisted(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1")],
            {"RULE-1": self.page("RULE-1"), "RULE-9": self.page("RULE-9")},
            {"RULE-1": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.PAGE_UNLISTED]
        assert report.findings[0].rule_id == "RULE-9"
        assert report.findings[0].subject == f"{self.PAGES}/RULE-9.md"
        assert report.page_count == 2

    def test_a_registry_entry_for_a_rule_not_in_the_index_is_unknown(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1")],
            {"RULE-1": self.page("RULE-1")},
            {"RULE-1": [("script", "scripts/check.py")], "RULE-8": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.ENTRY_UNKNOWN]
        finding = report.findings[0]
        assert finding.rule_id == "RULE-8"
        assert finding.subject == "RULE-8"
        assert finding.file == self.REGISTRY

    def test_findings_come_by_entry_then_unlisted_pages_then_unknown_entries(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1"), self.entry_line("RULE-2")],
            {"RULE-2": self.page("RULE-2"), "RULE-5": self.page("RULE-5")},
            {"RULE-9": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert [(finding.kind, finding.rule_id) for finding in report.findings] == [
            (FindingKind.PAGE_MISSING, "RULE-1"),
            (FindingKind.UNENFORCED, "RULE-1"),
            (FindingKind.UNENFORCED, "RULE-2"),
            (FindingKind.PAGE_UNLISTED, "RULE-5"),
            (FindingKind.ENTRY_UNKNOWN, "RULE-9"),
        ]

    def test_a_retired_rule_gets_no_finding(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-5", retired=True)], {}, {})
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert report.passed
        assert [entry.id for entry in report.entries] == ["RULE-5"]

    def test_only_keeps_one_rule_and_its_findings(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1"), self.entry_line("RULE-2")],
            {"RULE-1": self.page("RULE-1"), "RULE-2": self.page("RULE-2")},
            {},
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig(), only="RULE-2")
        assert [entry.id for entry in report.entries] == ["RULE-2"]
        assert [finding.rule_id for finding in report.findings] == ["RULE-2"]

    def test_only_an_unknown_rule_is_refused(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {})
        with pytest.raises(SERuleUnknownError):
            RuleCheck().inspect(tmp_path, RulesConfig(), only="RULE-77")

    def test_an_invalid_registry_is_refused(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")})
        self.write(tmp_path / self.REGISTRY, "{ not json")
        with pytest.raises(SERuleRegistryUnreadableError):
            RuleCheck().inspect(tmp_path, RulesConfig())

    def test_a_malformed_index_is_refused(self, tmp_path: Path) -> None:
        self.write(tmp_path / self.INDEX, "# Rules\n\n- [**RULE-1**](pages/RULE-1.md) **Title.** No anchor.\n")
        with pytest.raises(SERuleIndexMalformedError):
            RuleCheck().inspect(tmp_path, RulesConfig())

    def test_a_missing_index_gives_an_empty_report(self, tmp_path: Path) -> None:
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert report.entries == []
        assert report.passed

    def test_the_paths_come_from_the_settings(self, tmp_path: Path) -> None:
        settings = RulesConfig.model_validate(
            {"index-path": "docs/rules.md", "pages-dir": "docs/pages", "registry-path": "docs/registry.json"}
        )
        self.write(tmp_path / "docs/rules.md", self.entry_line("RULE-1"))
        self.write(tmp_path / "docs/pages/RULE-1.md", self.page("RULE-1"))
        self.write(
            tmp_path / "docs/registry.json",
            json.dumps({"rules": {"RULE-1": [{"kind": "script", "path": "s.py", "what": "Checks."}]}}),
        )
        self.write(tmp_path / "s.py", "x\n")
        report = RuleCheck().inspect(tmp_path, settings)
        assert report.passed
        assert report.registry_path == "docs/registry.json"

    def test_inspect_writes_no_file(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1"), self.entry_line("RULE-2")],
            {"RULE-1": self.page("RULE-1")},
            {"RULE-1": [("agent", "agents/a.md")]},
        )
        before = self.snapshot(tmp_path)
        RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.snapshot(tmp_path) == before

    def test_two_hundred_rules_are_inspected_in_under_two_seconds(self, tmp_path: Path) -> None:
        ids = [f"RULE-{number}" for number in range(1, 201)]
        self.project(
            tmp_path,
            [self.entry_line(rule_id) for rule_id in ids],
            {rule_id: self.page(rule_id) for rule_id in ids},
            {rule_id: [("test", "tests/test_all.py")] for rule_id in ids},
            ["tests/test_all.py"],
        )
        started = time.perf_counter()
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        elapsed_s = time.perf_counter() - started
        assert report.passed
        assert len(report.entries) == 200
        assert elapsed_s < 2.0

    def test_a_rule_with_no_rule_file_gets_a_question_and_no_finding(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1")],
            {"RULE-1": self.page("RULE-1")},
            {"RULE-1": [("script", "scripts/check.py")]},
            ["scripts/check.py"],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert report.passed
        assert report.findings == []
        assert [question.kind for question in report.questions] == [FindingKind.EXAMPLES_MISSING]
        question = report.questions[0]
        assert question.rule_id == "RULE-1"
        assert question.subject == "no examples, add them?"
        assert question.file == f"{self.PAGES}/RULE-1.yaml"
        assert report.definitions == []

    def test_a_retired_rule_gets_no_question(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-5", retired=True)], {}, {})
        assert RuleCheck().inspect(tmp_path, RulesConfig()).questions == []

    def test_a_valid_rule_file_is_kept_in_the_definitions_and_asks_nothing(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {})
        self.examples(tmp_path)
        self.definition(tmp_path, "RULE-1", [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."}])
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert report.passed
        assert report.questions == []
        assert [definition.id for definition in report.definitions] == ["RULE-1"]
        definition = report.definition_of("RULE-1")
        assert definition is not None
        assert definition.examples.broken == "examples/broken.txt"
        assert definition.examples.clean == "examples/clean.txt"

    def test_an_invalid_rule_file_is_a_finding_and_no_question(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {})
        self.write(tmp_path / self.PAGES / "RULE-1.yaml", "id: RULE-1\nexamples: nope\n")
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.RULE_FILE_INVALID]
        finding = report.findings[0]
        assert finding.rule_id == "RULE-1"
        assert finding.subject == f"{self.PAGES}/RULE-1.yaml"
        assert finding.file == f"{self.PAGES}/RULE-1.yaml"
        assert report.questions == []
        assert report.definitions == []

    def test_missing_example_paths_name_the_rule_file(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {})
        self.definition(
            tmp_path,
            "RULE-1",
            [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."}],
            broken="examples/absent-broken.txt",
            clean="examples/absent-clean.txt",
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.PATH_NOT_FOUND, FindingKind.PATH_NOT_FOUND]
        assert {finding.subject for finding in report.findings} == {
            "examples/absent-broken.txt",
            "examples/absent-clean.txt",
        }
        assert {finding.file for finding in report.findings} == {f"{self.PAGES}/RULE-1.yaml"}

    def test_a_missing_rule_file_enforcer_path_names_the_rule_file(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {})
        self.examples(tmp_path)
        self.definition(
            tmp_path,
            "RULE-1",
            [
                {"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."},
                {"kind": "review", "path": "docs/absent.md", "what": "A person reads."},
            ],
        )
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert self.kinds(report) == [FindingKind.PATH_NOT_FOUND]
        assert report.findings[0].subject == "docs/absent.md"
        assert report.findings[0].file == f"{self.PAGES}/RULE-1.yaml"

    def test_an_enforcer_with_no_path_is_never_missing(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {})
        self.examples(tmp_path)
        self.definition(tmp_path, "RULE-1", [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."}])
        assert RuleCheck().inspect(tmp_path, RulesConfig()).passed

    def test_a_rule_file_enforcer_counts_against_unenforced(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {})
        self.examples(tmp_path)
        self.definition(tmp_path, "RULE-1", [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."}])
        assert FindingKind.UNENFORCED not in self.kinds(RuleCheck().inspect(tmp_path, RulesConfig()))

    def test_a_rule_whose_only_enforcer_is_a_review_in_its_rule_file_is_reading_only(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {}, ["docs/r.md"])
        self.examples(tmp_path)
        self.definition(tmp_path, "RULE-1", [{"kind": "review", "path": "docs/r.md", "what": "A person reads."}])
        assert self.kinds(RuleCheck().inspect(tmp_path, RulesConfig())) == [FindingKind.READING_ONLY]

    def test_a_review_in_the_registry_is_reading_only(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1")],
            {"RULE-1": self.page("RULE-1")},
            {"RULE-1": [("review", "docs/r.md")]},
            ["docs/r.md"],
        )
        assert self.kinds(RuleCheck().inspect(tmp_path, RulesConfig())) == [FindingKind.READING_ONLY]

    def test_a_review_beside_a_rule_file_pattern_is_enforced(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1")],
            {"RULE-1": self.page("RULE-1")},
            {"RULE-1": [("review", "docs/r.md")]},
            ["docs/r.md"],
        )
        self.examples(tmp_path)
        self.definition(tmp_path, "RULE-1", [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."}])
        assert RuleCheck().inspect(tmp_path, RulesConfig()).passed

    def test_a_yaml_file_beside_the_pages_is_not_an_unlisted_page(self, tmp_path: Path) -> None:
        self.project(tmp_path, [self.entry_line("RULE-1")], {"RULE-1": self.page("RULE-1")}, {})
        self.examples(tmp_path)
        self.definition(tmp_path, "RULE-1", [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."}])
        self.definition(tmp_path, "RULE-9", [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."}])
        report = RuleCheck().inspect(tmp_path, RulesConfig())
        assert FindingKind.PAGE_UNLISTED not in self.kinds(report)
        assert report.page_count == 1

    def test_only_keeps_the_questions_and_definitions_of_one_rule(self, tmp_path: Path) -> None:
        self.project(
            tmp_path,
            [self.entry_line("RULE-1"), self.entry_line("RULE-2"), self.entry_line("RULE-3")],
            {"RULE-1": self.page("RULE-1"), "RULE-2": self.page("RULE-2"), "RULE-3": self.page("RULE-3")},
            {},
        )
        self.examples(tmp_path)
        self.definition(tmp_path, "RULE-1", [{"kind": "pattern", "pattern": "forbidden", "what": "No forbidden."}])
        report = RuleCheck().inspect(tmp_path, RulesConfig(), only="RULE-2")
        assert [question.rule_id for question in report.questions] == ["RULE-2"]
        assert report.definitions == []
        report = RuleCheck().inspect(tmp_path, RulesConfig(), only="RULE-1")
        assert report.questions == []
        assert [definition.id for definition in report.definitions] == ["RULE-1"]
