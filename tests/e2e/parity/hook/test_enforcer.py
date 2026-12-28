from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.gap.change import GapChange
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.check.gap.gap import GapCheck
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile

PAGE = '# <a id="{anchor}"></a>{id}: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'


class TestEnforcerParity:
    def _rules(
        self, project: Path, write: Callable[[Path, str, str], Path], registry: Dict[str, List[Dict[str, str]]]
    ) -> None:
        settings = RulesConfig()
        lines = "".join(
            f'- <a id="{rule_id.lower()}"></a>[**{rule_id}**](pages/{rule_id}.md) **Title.** A statement.\n'
            for rule_id in registry
        )
        write(project, settings.index_path, "# Rules\n\n" + lines)
        for rule_id in registry:
            write(project, f"{settings.pages_dir}/{rule_id}.md", PAGE.format(anchor=rule_id.lower(), id=rule_id))
        write(project, settings.registry_path, json.dumps({"rules": registry}))

    def test_a_rule_without_an_enforcer_that_runs_is_a_gap(
        self, project: Path, write: Callable[[Path, str, str], Path]
    ) -> None:
        """Proves the parity row of ``TKT-22``."""
        write(project, "docs/review.md", "Read it.\n")
        write(project, "tests/test_rule.py", "")
        self._rules(
            project,
            write,
            {
                "RULE-1": [],
                "RULE-2": [{"kind": "review", "path": "docs/review.md", "what": "A person reads it."}],
                "RULE-3": [{"kind": "test", "path": "tests/test_rule.py", "what": "Fails on it."}],
                "RULE-4": [{"kind": "test", "path": "tests/test_missing.py", "what": "Fails on it."}],
            },
        )

        report = RuleCheck(project).inspect(RulesConfig())

        found: List[Tuple[str, FindingKind]] = [(finding.rule_id or "", finding.kind) for finding in report.findings]
        assert found == [
            ("RULE-1", FindingKind.UNENFORCED),
            ("RULE-2", FindingKind.READING_ONLY),
            ("RULE-4", FindingKind.PATH_NOT_FOUND),
        ]

    def test_an_enforcer_must_fail_on_the_broken_example_of_its_rule(
        self, project: Path, write: Callable[[Path, str, str], Path]
    ) -> None:
        """Proves the parity row of ``TKT-22``."""
        self._rules(project, write, {"RULE-1": []})
        write(project, "examples/broken.txt", "a forbidden word\n")
        write(project, "examples/clean.txt", "all good\n")
        definition: Dict[str, JsonValue] = {
            "id": "RULE-1",
            "examples": {"broken": "examples/broken.txt", "clean": "examples/clean.txt"},
            "enforcers": [{"kind": "pattern", "pattern": "never-present", "what": "Matches nothing."}],
        }
        write(project, f"{RulesConfig().pages_dir}/RULE-1.yaml", yaml.safe_dump(definition))
        checker = RuleCheck(project)

        report = asyncio.run(checker.enforcer.prove(project, RulesConfig(), checker.inspect(RulesConfig())))

        assert [finding.kind for finding in report.findings] == [FindingKind.BROKEN_EXAMPLE_PASSES]

    def test_a_gap_is_closed_only_by_a_fix_a_proving_test_and_a_registered_enforcer(
        self, project: Path, write: Callable[[Path, str, str], Path]
    ) -> None:
        """Proves the parity row of ``TKT-22``."""
        test = "tests/test_rule.py"
        self._rules(project, write, {"RULE-1": [{"kind": "test", "path": test, "what": "Fails on it."}]})
        registry = EnforcementRegistryFile().load(project / RulesConfig().registry_path)
        closed = GapChange(fix_paths=["src/demo/fix.py"], test_paths=[test], rule_ids=["RULE-1"])
        open_gap = GapChange(fix_paths=["src/demo/fix.py"], test_paths=[], rule_ids=["RULE-1"])

        assert GapCheck().review(closed, registry) == []
        assert [finding.kind for finding in GapCheck().review(open_gap, registry)] == [FindingKind.TEST_MISSING]

    @pytest.mark.xfail(strict=True, reason="The engine lacks a record of lessons.")
    def test_the_engine_has_a_command_that_records_the_lessons(self) -> None:
        """Proves the parity row of ``.claude/scripts/reports/lessons.py``."""
        names = [command.name for command in HarnessCommandCatalogFile().read().commands]

        assert [name for name in names if "lesson" in name]
