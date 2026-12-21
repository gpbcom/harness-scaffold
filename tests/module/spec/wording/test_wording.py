from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.wording.catalog.catalog import WordingCatalog
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.wording.wording import WordingCheck


class TestWordingCheck:
    REQUIREMENT = "03-technical/t01-engine-core/requirements/req-t01-09-respond.md"
    OTHER = "03-technical/t01-engine-core/requirements/req-t01-10-answer.md"

    def _catalog(self, length: int = 60) -> WordingCatalog:
        return WordingCatalog.model_validate(
            {
                "requirement-kinds": ["req"],
                "statement-heading": "Statement",
                "scenario-headings": ["Acceptance criteria"],
                "empty-bodies": ["None", "None."],
                "requirement-words": ["SHALL", "MUST"],
                "placeholders": ["TBD"],
                "vague-words": ["quickly", "user-friendly", "etc.", "as appropriate"],
                "quality-words": ["fast", "secure", "reliable"],
                "statement-length-words": length,
            }
        )

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _requirement(self, statement: str, criteria: Optional[str] = "None") -> str:
        text = f"# REQ-T01-09 Respond\n\n## Statement\n\n{statement}\n"
        if criteria is not None:
            text += f"\n## Acceptance criteria\n\n{criteria}\n"
        return text

    def _ask(
        self,
        tmp_path: Path,
        pages: Dict[str, str],
        catalog: Optional[WordingCatalog] = None,
    ) -> List[ClarificationFinding]:
        base = tmp_path / "specs"
        tree = SpecTree(base)
        for relative, text in pages.items():
            path = base / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            tree.add(path)
        return WordingCheck(catalog or self._catalog()).questions(tree, self._config())

    def _about(self, findings: List[ClarificationFinding], word: str) -> List[ClarificationFinding]:
        return [finding for finding in findings if word in finding.finding]

    def test_the_check_is_the_wording_one(self) -> None:
        assert WordingCheck.NAME is ClarificationCheck.WORDING

    def test_a_weak_requirement_with_no_scenario_gives_three_findings(self, tmp_path: Path) -> None:
        findings = self._ask(tmp_path, {self.REQUIREMENT: self._requirement("The engine SHOULD respond quickly.")})
        assert len(findings) == 3
        assert all(finding.check is ClarificationCheck.WORDING for finding in findings)
        assert all(finding.page == self.REQUIREMENT for finding in findings)
        (words,) = self._about(findings, "SHALL")
        (scenario,) = self._about(findings, "scenario")
        (vague,) = self._about(findings, "quickly")
        assert words.line == 5
        assert scenario.line == 7
        assert vague.line == 5

    @pytest.mark.parametrize("word", ["MUST", "must", "SHALL", "shall"])
    def test_a_requirement_word_in_any_case_is_enough(self, tmp_path: Path, word: str) -> None:
        text = self._requirement(f"The engine {word} respond in 2 seconds.", "Given a request, the answer comes.")
        assert self._ask(tmp_path, {self.REQUIREMENT: text}) == []

    def test_a_requirement_with_no_acceptance_criteria_section_is_asked_about_once(self, tmp_path: Path) -> None:
        text = self._requirement("The engine MUST respond in 2 seconds.", None)
        findings = self._ask(tmp_path, {self.REQUIREMENT: text})
        assert len(findings) == 1
        assert "scenario" in findings[0].finding
        assert findings[0].line == 3

    def test_an_empty_acceptance_criteria_with_a_full_stop_is_asked_about(self, tmp_path: Path) -> None:
        text = self._requirement("The engine MUST respond in 2 seconds.", "None.")
        findings = self._ask(tmp_path, {self.REQUIREMENT: text})
        assert len(findings) == 1
        assert findings[0].line == 7

    def test_a_page_that_is_not_a_requirement_is_not_asked_for_shall_must_or_a_scenario(self, tmp_path: Path) -> None:
        pages = {
            "06-decisions/d1-first-choice.md": "# D1 First choice\n\n## Statement\n\nThe engine SHOULD respond.\n",
            "notes/plain.md": "# Plain\n\n## Statement\n\nThe engine SHOULD respond.\n",
        }
        assert self._ask(tmp_path, pages) == []

    def test_a_placeholder_is_asked_about_on_its_line_and_no_file_changes(self, tmp_path: Path) -> None:
        pages = {"notes/plain.md": "# Plain\n\nThe size is TBD for now.\n"}
        base = tmp_path / "specs"
        self._ask(tmp_path, pages)
        before = {path: path.read_bytes() for path in sorted(base.rglob("*")) if path.is_file()}
        findings = self._ask(tmp_path, pages)
        after = {path: path.read_bytes() for path in sorted(base.rglob("*")) if path.is_file()}
        assert len(findings) == 1
        assert findings[0].line == 3
        assert findings[0].page == "notes/plain.md"
        assert "TBD" in findings[0].finding
        assert before == after

    @pytest.mark.parametrize(
        "text",
        [
            "# Plain\n\n```text\nTBD\n```\n",
            "# Plain\n\nThe size is `TBD` for now.\n",
            "# Plain\n\nThe size is TBDX for now.\n",
            "# Plain\n\nThe size is tbd for now.\n",
        ],
    )
    def test_a_placeholder_in_code_or_inside_another_word_is_not_asked_about(self, tmp_path: Path, text: str) -> None:
        assert self._ask(tmp_path, {"notes/plain.md": text}) == []

    def test_a_statement_over_the_limit_is_asked_about_on_its_first_line_with_its_count_and_limit(
        self, tmp_path: Path
    ) -> None:
        half = " ".join(["word"] * 36)
        text = f"# Plain\n\n{half}\n{half}.\n"
        findings = self._ask(tmp_path, {"notes/plain.md": text})
        assert len(findings) == 1
        assert findings[0].line == 3
        assert "72" in findings[0].finding
        assert "60" in findings[0].finding

    def test_the_limit_is_data(self, tmp_path: Path) -> None:
        text = "# Plain\n\nOne two three four five six.\n"
        assert self._ask(tmp_path, {"notes/plain.md": text}) == []
        findings = self._ask(tmp_path, {"notes/plain.md": text}, self._catalog(length=5))
        assert len(findings) == 1
        assert findings[0].line == 3
        assert "6" in findings[0].finding
        assert "5" in findings[0].finding

    @pytest.mark.parametrize(
        ("sentence", "word"),
        [
            ("Do it quickly.", "quickly"),
            ("Do it QUICKLY.", "quickly"),
            ("Handle it as appropriate today.", "as appropriate"),
            ("Handle it As Appropriate today.", "as appropriate"),
            ("Apples, pears, etc. and more.", "etc."),
            ("A user-friendly screen.", "user-friendly"),
        ],
    )
    def test_a_vague_word_is_asked_about_whatever_its_case(self, tmp_path: Path, sentence: str, word: str) -> None:
        findings = self._ask(tmp_path, {"notes/plain.md": f"# Plain\n\n{sentence}\n"})
        assert len(findings) == 1
        assert findings[0].line == 3
        assert word in findings[0].finding

    @pytest.mark.parametrize("sentence", ["The quicklyness grows.", "A super-user-friendly screen.", "Use fetc. now."])
    def test_a_vague_word_inside_another_word_is_not_asked_about(self, tmp_path: Path, sentence: str) -> None:
        assert self._ask(tmp_path, {"notes/plain.md": f"# Plain\n\n{sentence}\n"}) == []

    def test_every_finding_has_two_options_with_the_first_recommended_and_no_edit(self, tmp_path: Path) -> None:
        pages = {
            self.REQUIREMENT: self._requirement("The engine SHOULD respond quickly."),
            "notes/plain.md": "# Plain\n\nThe size is TBD and etc. here.\n",
        }
        findings = self._ask(tmp_path, pages)
        assert len(findings) >= 5
        for finding in findings:
            assert len(finding.options) >= 2
            assert finding.recommended == 1
            assert all(option.edit is None for option in finding.options)

    def test_the_findings_are_sorted_by_page_then_line_and_the_same_on_a_second_run(self, tmp_path: Path) -> None:
        pages = {
            "notes/b.md": "# B\n\nThe size is TBD.\n\nDo it quickly.\n",
            "notes/a.md": "# A\n\nDo it quickly.\n\nThe size is TBD.\n",
            self.REQUIREMENT: self._requirement("The engine SHOULD respond quickly."),
        }
        findings = self._ask(tmp_path, pages)
        keys = [(finding.page, finding.line) for finding in findings]
        assert keys == sorted(keys)
        assert len(findings) == 7
        assert findings == self._ask(tmp_path, pages)

    def test_a_clean_requirement_gives_no_finding(self, tmp_path: Path) -> None:
        text = self._requirement("The engine MUST respond in 2 seconds.", "Given a request, the answer comes.")
        assert self._ask(tmp_path, {self.REQUIREMENT: text, self.OTHER: text}) == []

    def test_without_a_catalogue_the_shipped_section_is_read(self, tmp_path: Path) -> None:
        base = tmp_path / "specs"
        page = base / "notes" / "plain.md"
        page.parent.mkdir(parents=True)
        page.write_text("# Plain\n\nDo it quickly, as appropriate.\n", encoding="utf-8")
        tree = SpecTree(base)
        tree.add(page)
        check = WordingCheck()
        findings = check.questions(tree, self._config())
        assert check.catalog is not None
        assert check.catalog.statement_length_words == 60
        assert len(findings) == 2
        assert len(self._about(findings, "quickly")) == 1
        assert len(self._about(findings, "as appropriate")) == 1
