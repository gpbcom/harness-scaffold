from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from hscaffold.module.spec.coverage.cell.cell import SpecCoverageCell
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.check.helpers import CheckProject

PAGE = "../../../specs/02-functional/f04-specifications/business-rules/br-f4-01-first-rule.md"
TECHNICAL = "\U0001f6e0️ technical"
TECHNICAL_BARE = "\U0001f6e0 technical"
NOT_SPECIFIED = "\U0001f6ab not specified"
NOT_SPECIFIED_BARE = "\U0001f6ab not specified"


class TestCell:
    def _reason(self, tmp_path: Path, text: str) -> Optional[str]:
        project = CheckProject(tmp_path)
        tree = SpecTree(project.docs)
        for path in tree.paths():
            tree.add(path)
        file = project.root / "docs" / "harness" / "retro-specs" / "coverage" / "F4.md"
        return SpecCoverageCell(project.root, tree).reason(text, file)

    def test_an_empty_cell_is_refused_with_its_sentence(self, tmp_path: Path) -> None:
        assert self._reason(tmp_path, "") == "the Covered by cell is empty."

    @pytest.mark.parametrize("text", ["UC-F4-01", "UC-F4-01, BR-F4-01", "UC-F4-01,BR-F4-01, BR-F4-02"])
    def test_one_or_several_ids_that_have_a_page_are_valid(self, tmp_path: Path, text: str) -> None:
        assert self._reason(tmp_path, text) is None

    def test_an_unknown_id_is_named_in_the_reason(self, tmp_path: Path) -> None:
        reason = self._reason(tmp_path, "UC-F4-01, UC-F9-99")
        assert reason is not None
        assert "UC-F9-99" in reason
        assert "UC-F4-01" not in reason

    @pytest.mark.parametrize("text", ["see the wiki", "UC-F4-01 and BR-F4-01", "technical: nothing"])
    def test_a_text_that_is_neither_form_is_refused_in_one_sentence(self, tmp_path: Path, text: str) -> None:
        reason = self._reason(tmp_path, text)
        assert reason is not None
        assert reason.endswith(".")

    @pytest.mark.parametrize("icon", [TECHNICAL, TECHNICAL_BARE])
    def test_a_technical_link_to_an_existing_page_and_anchor_is_valid(self, tmp_path: Path, icon: str) -> None:
        assert self._reason(tmp_path, f"{icon}: [rule]({PAGE}#statement)") is None

    def test_a_technical_link_to_a_missing_page_is_refused(self, tmp_path: Path) -> None:
        reason = self._reason(tmp_path, f"{TECHNICAL}: [rule](../../../specs/nowhere.md#statement)")
        assert reason is not None
        assert "nowhere.md" in reason

    def test_a_technical_link_to_a_missing_anchor_is_refused(self, tmp_path: Path) -> None:
        reason = self._reason(tmp_path, f"{TECHNICAL}: [rule]({PAGE}#no-such-section)")
        assert reason is not None
        assert "no-such-section" in reason

    def test_a_technical_link_to_a_page_outside_the_project_is_refused(self, tmp_path: Path) -> None:
        assert self._reason(tmp_path, f"{TECHNICAL}: [rule](../../../../../../outside.md#top)") is not None

    @pytest.mark.parametrize("icon", [NOT_SPECIFIED, NOT_SPECIFIED_BARE, "\U0001f6ab️ not specified"])
    def test_a_decision_that_exists_is_valid(self, tmp_path: Path, icon: str) -> None:
        assert self._reason(tmp_path, f"{icon}: D1") is None

    def test_a_decision_that_does_not_exist_is_refused_and_named(self, tmp_path: Path) -> None:
        reason = self._reason(tmp_path, f"{NOT_SPECIFIED}: D9")
        assert reason is not None
        assert "D9" in reason

    def test_a_decision_form_naming_an_id_that_is_no_decision_is_refused(self, tmp_path: Path) -> None:
        reason = self._reason(tmp_path, f"{NOT_SPECIFIED}: BR-F4-01")
        assert reason is not None
        assert "BR-F4-01" in reason
