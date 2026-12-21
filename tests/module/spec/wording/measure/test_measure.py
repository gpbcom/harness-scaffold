from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.wording.catalog.catalog import WordingCatalog
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.wording.measure.measure import MeasureCheck


class TestMeasureCheck:
    PAGE = "docs/specs/a.md"
    CONFIG = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    SHIPPED: Dict[str, JsonValue] = {
        "requirement-kinds": ["req"],
        "statement-heading": "Statement",
        "scenario-headings": ["Acceptance criteria"],
        "empty-bodies": ["None", "None."],
        "requirement-words": ["SHALL", "MUST"],
        "placeholders": ["TBD"],
        "vague-words": ["quickly", "user-friendly", "etc.", "as appropriate"],
        "quality-words": ["fast", "secure", "reliable"],
        "statement-length-words": 60,
    }

    def _catalog(self, **changes: JsonValue) -> WordingCatalog:
        values: Dict[str, JsonValue] = {**self.SHIPPED, **changes}
        return WordingCatalog.model_validate(values)

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(self.CONFIG)

    def _tree(self, tmp_path: Path, body: str) -> SpecTree:
        path = tmp_path / self.PAGE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# A page\n\n{body}\n", encoding="utf-8")
        tree = SpecTree(tmp_path / "docs" / "specs")
        tree.add(path)
        return tree

    def _ask(self, tmp_path: Path, body: str, catalog: Optional[WordingCatalog] = None) -> List[ClarificationFinding]:
        tree = self._tree(tmp_path, body)
        return MeasureCheck(catalog or self._catalog()).questions(tree, self._config())

    def test_a_quality_word_with_no_measure_gives_one_question(self, tmp_path: Path) -> None:
        findings = self._ask(tmp_path, "The tool is fast.")
        assert len(findings) == 1
        finding = findings[0]
        assert finding.check is ClarificationCheck.MEASURE
        assert finding.page.endswith("a.md")
        assert finding.line == 3
        assert "fast" in finding.finding
        assert finding.recommended == 1

    def test_the_options_come_from_the_other_numbers_of_the_page(self, tmp_path: Path) -> None:
        body = "The tool is fast.\n\nThe preview appears in under 3 seconds for 300 files."
        findings = self._ask(tmp_path, body)
        assert len(findings) == 1
        assert "3 seconds" in findings[0].options[0].label

    def test_without_another_number_the_options_ask_for_a_measure_or_keep_the_requirement(self, tmp_path: Path) -> None:
        findings = self._ask(tmp_path, "The tool is fast.")
        labels = [option.label for option in findings[0].options]
        assert labels == [
            "Give a measure and a target",
            "Keep it as a requirement a test proves true or false",
        ]

    def test_at_most_the_options_max_targets_are_given(self, tmp_path: Path) -> None:
        body = (
            "The tool is fast.\n\nIt takes 1 second.\n\nIt takes 2 seconds.\n\nIt takes 3 minutes.\n\nIt takes 4 hours."
        )
        findings = self._ask(tmp_path, body)
        assert len(findings[0].options) == MeasureCheck.OPTIONS_MAX + 2
        assert "1 second" in findings[0].options[0].label

    @pytest.mark.parametrize(
        "body",
        [
            "The preview appears in under 3 seconds for 300 files.",
            "The command refuses an unknown ID.",
            "The tool is fast: under 2 seconds.",
            "The tool is the best breakfast.",
        ],
    )
    def test_a_statement_with_a_measure_or_no_quality_word_gives_nothing(self, tmp_path: Path, body: str) -> None:
        assert self._ask(tmp_path, body) == []

    def test_a_catalogue_without_quality_words_gives_nothing(self, tmp_path: Path) -> None:
        assert self._ask(tmp_path, "The tool is fast.", self._catalog(**{"quality-words": []})) == []

    def test_the_shipped_catalogue_is_read_when_none_is_given(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, "The tool is fast.")
        findings = MeasureCheck().questions(tree, self._config())
        assert len(findings) == 1
        assert findings[0].check is ClarificationCheck.MEASURE

    def test_no_file_of_the_tree_changes(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, "The tool is fast.")
        path = tmp_path / self.PAGE
        before = path.read_bytes()
        MeasureCheck(self._catalog()).questions(tree, self._config())
        assert path.read_bytes() == before
        assert [item.name for item in path.parent.iterdir()] == ["a.md"]
