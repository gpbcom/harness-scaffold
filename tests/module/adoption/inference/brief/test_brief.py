from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.module.adoption.inference.brief.brief import InferenceBrief
from hscaffold.module.adoption.inference.secret.secret import SecretFilePattern


class TestInferenceBrief:
    STATEMENTS = ("Lines are at most 120 characters long.", "Every commit names its ticket.")

    @pytest.fixture
    def scan(self, tmp_path: Path) -> ScanResult:
        return ScanResult(
            root=tmp_path,
            languages=[
                LanguageFinding(id="python", name="Python", folders=["."]),
                LanguageFinding(id="typescript", name="TypeScript", folders=["web"]),
            ],
        )

    def rules(self) -> List[ExtractedRule]:
        source = RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", read_by="python")
        return [
            ExtractedRule(id=f"AR-0{number}", statement=statement, origin=ExtractedRuleOrigin.LINTER, sources=[source])
            for number, statement in enumerate(self.STATEMENTS, start=1)
        ]

    def test_the_brief_names_every_language_of_the_scan(self, scan: ScanResult) -> None:
        prompt = InferenceBrief().build(scan, [])
        assert "Python" in prompt
        assert "TypeScript" in prompt

    def test_the_brief_holds_every_rule_statement(self, scan: ScanResult) -> None:
        prompt = InferenceBrief().build(scan, self.rules())
        for statement in self.STATEMENTS:
            assert statement in prompt

    @pytest.mark.parametrize("key", ["conventions", "statement", "reason", "evidence", "path", "line"])
    def test_the_brief_gives_the_answer_shape(self, key: str) -> None:
        assert InferenceBrief.ANSWER_KEY == "conventions"
        assert key in InferenceBrief().build(None, [])

    @pytest.mark.parametrize("pattern", SecretFilePattern.PATTERNS)
    def test_the_brief_names_every_secret_pattern(self, scan: ScanResult, pattern: str) -> None:
        assert pattern in InferenceBrief().build(scan, [])

    @pytest.mark.parametrize("word", ["never", "write", "move", "delete"])
    def test_the_brief_orders_to_change_no_file(self, word: str) -> None:
        assert word in InferenceBrief().build(None, []).lower()

    def test_the_brief_is_built_without_a_scan_or_rules(self) -> None:
        prompt = InferenceBrief().build(None, [])
        assert InferenceBrief.ANSWER_KEY in prompt
