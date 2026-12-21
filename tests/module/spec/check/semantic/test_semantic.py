from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.clarification.clarification.stand_in_check import StandInCheck


class TestSemanticCheck:
    class NoQuestions(SemanticCheck):
        NAME = ClarificationCheck.DRIFT

    def _options(self) -> List[ClarificationOption]:
        return [ClarificationOption(label="Change it"), ClarificationOption(label="Keep it")]

    def test_the_base_cannot_be_built(self) -> None:
        with pytest.raises(TypeError):
            SemanticCheck()  # type: ignore[abstract]

    def test_a_check_without_questions_cannot_be_built(self) -> None:
        with pytest.raises(TypeError):
            self.NoQuestions()  # type: ignore[abstract]

    def test_a_check_with_questions_can_be_built_and_asked(self, tmp_path: Path) -> None:
        check = StandInCheck(lambda: [])
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        assert check.questions(SpecTree(tmp_path), config) == []
        assert isinstance(check, SemanticCheck)

    def test_the_clarification_is_filled_with_the_page_and_the_name_of_the_check(self, tmp_path: Path) -> None:
        document = SpecDocument(tmp_path / "docs" / "a.md", "docs/a.md", "# A\n\nText.\n")
        options = self._options()
        made = StandInCheck(lambda: [])._clarification(document, 3, "The text is vague.", options)
        assert isinstance(made, ClarificationFinding)
        assert made.page == "docs/a.md"
        assert made.check is ClarificationCheck.WORDING
        assert made.line == 3
        assert made.finding == "The text is vague."
        assert made.options == options
        assert made.recommended == 1

    def test_a_clarification_with_one_option_is_refused(self, tmp_path: Path) -> None:
        document = SpecDocument(tmp_path / "a.md", "a.md", "# A\n")
        with pytest.raises(SEInvalidModelException):
            StandInCheck(lambda: [])._clarification(document, 1, "Vague.", self._options()[:1])

    def test_a_new_check_has_no_notices(self) -> None:
        assert StandInCheck(lambda: []).notices == []
