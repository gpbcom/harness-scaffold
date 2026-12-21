from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.wording.catalog.catalog import WordingCatalog
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.wording.measure.measure import MeasureCheck
from hscaffold.module.spec.wording.selection.selection import WordingSelection
from hscaffold.module.spec.wording.wording import WordingCheck


class TestWordingSelection:
    CATALOG = {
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
    CONFIG = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }

    def _catalog(self) -> WordingCatalog:
        return WordingCatalog.model_validate(self.CATALOG)

    def _selection(self) -> WordingSelection:
        return WordingSelection(self._catalog())

    def _kinds(self, checks: List[SemanticCheck]) -> List[type]:
        return [type(check) for check in checks]

    def _questions(self, tmp_path: Path, checks: List[SemanticCheck]) -> List[ClarificationFinding]:
        page = tmp_path / "03-technical" / "requirements" / "req-t1-01-speed.md"
        page.parent.mkdir(parents=True)
        page.write_text(
            "# REQ-T1-01 Speed\n\n## Statement\n\nThe tool is fast. It must respond quickly.\n\n"
            "## Acceptance criteria\n\nNone.\n",
            encoding="utf-8",
        )
        tree = SpecTree(tmp_path)
        tree.add(page)
        config = HarnessConfig.model_validate(self.CONFIG)
        found: List[ClarificationFinding] = []
        for check in checks:
            found.extend(check.questions(tree, config))
        return found

    def test_no_list_gives_the_wording_check_then_the_measure_check(self) -> None:
        assert self._kinds(self._selection().checks()) == [WordingCheck, MeasureCheck]

    def test_none_gives_the_wording_check_then_the_measure_check(self) -> None:
        assert self._kinds(self._selection().checks(None)) == [WordingCheck, MeasureCheck]

    def test_the_measure_name_alone_gives_only_the_measure_check(self) -> None:
        assert self._kinds(self._selection().checks([ClarificationCheck.MEASURE])) == [MeasureCheck]

    def test_the_wording_name_alone_gives_only_the_wording_check(self) -> None:
        assert self._kinds(self._selection().checks([ClarificationCheck.WORDING])) == [WordingCheck]

    def test_an_empty_list_gives_no_check(self) -> None:
        assert self._selection().checks([]) == []

    def test_the_checks_come_in_the_order_of_the_list(self) -> None:
        enabled = [ClarificationCheck.MEASURE, ClarificationCheck.WORDING]
        assert self._kinds(self._selection().checks(enabled)) == [MeasureCheck, WordingCheck]

    @pytest.mark.parametrize("other", [ClarificationCheck.GLOSSARY, ClarificationCheck.DRIFT])
    def test_a_check_of_another_ticket_is_passed_over(self, other: ClarificationCheck) -> None:
        checks = self._selection().checks([other, ClarificationCheck.WORDING])
        assert self._kinds(checks) == [WordingCheck]

    @pytest.mark.parametrize("other", [ClarificationCheck.GLOSSARY, ClarificationCheck.DRIFT])
    def test_a_list_of_other_checks_only_gives_none(self, other: ClarificationCheck) -> None:
        assert self._selection().checks([other]) == []

    def test_every_check_returned_holds_the_catalogue_of_the_selection(self) -> None:
        catalog = self._catalog()
        checks = WordingSelection(catalog).checks()
        assert len(checks) == 2
        for check in checks:
            assert isinstance(check, SemanticCheck)
            assert check.catalog == catalog  # type: ignore[attr-defined]

    def test_the_selection_keeps_its_catalogue(self) -> None:
        catalog = self._catalog()
        assert WordingSelection(catalog).catalog is catalog

    def test_a_check_not_listed_does_not_run(self, tmp_path: Path) -> None:
        asked = self._questions(tmp_path, self._selection().checks([ClarificationCheck.WORDING]))
        assert asked
        assert all(finding.check is ClarificationCheck.WORDING for finding in asked)
        assert not [finding for finding in asked if finding.check is ClarificationCheck.MEASURE]

    def test_a_check_listed_runs(self, tmp_path: Path) -> None:
        asked = self._questions(tmp_path, self._selection().checks())
        assert {finding.check for finding in asked} == {ClarificationCheck.WORDING, ClarificationCheck.MEASURE}
