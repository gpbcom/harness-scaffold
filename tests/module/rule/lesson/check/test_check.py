from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, List

import pytest

from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.lesson.lesson import Lesson
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.lesson.check.check import LessonCheck


class TestCheck:
    @staticmethod
    def findings(root: Path, settings: RulesConfig) -> List[RuleFinding]:
        return LessonCheck(root).findings(settings)

    @staticmethod
    def write(root: Path, name: str, content: str) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    @staticmethod
    def edit(path: Path, old: str, new: str) -> None:
        text = path.read_text(encoding="utf-8")
        assert old in text
        path.write_text(text.replace(old, new), encoding="utf-8")

    @staticmethod
    def snapshot(root: Path) -> Dict[str, bytes]:
        return {path.as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}

    def test_a_project_with_no_page_and_no_citation_has_no_findings(self, project: Path, settings: RulesConfig) -> None:
        assert self.findings(project, settings) == []

    def test_a_page_that_was_written_has_no_findings(
        self,
        project: Path,
        settings: RulesConfig,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        closed = a_lesson(number=2, status="closed", fix="A fix.", tests=["tests/test_a.py"], rules=["RULE-1"])
        write_page([a_lesson(), closed])
        assert self.findings(project, settings) == []

    def test_a_page_edited_into_another_shape_is_reported(
        self,
        project: Path,
        settings: RulesConfig,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        page = write_page([a_lesson()])
        page.write_text(page.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        findings = self.findings(project, settings)
        assert [(finding.kind, finding.file) for finding in findings] == [
            (FindingKind.LESSON_PAGE_RESHAPED, settings.lessons_file)
        ]

    def test_a_missing_part_is_named(
        self,
        project: Path,
        settings: RulesConfig,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        page = write_page([a_lesson()])
        self.edit(page, "- **Cause:** A cause.\n", "")
        findings = self.findings(project, settings)
        assert [(finding.kind, finding.subject) for finding in findings] == [
            (FindingKind.LESSON_PART_MISSING, "L-01: Cause")
        ]

    def test_an_id_used_twice_is_named(
        self,
        project: Path,
        settings: RulesConfig,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        page = write_page([a_lesson(), a_lesson(number=2, title="Another gap")])
        self.edit(page, "L-02", "L-01")
        self.edit(page, "l-02", "l-01")
        findings = self.findings(project, settings)
        assert (FindingKind.LESSON_ID_REPEATED, "L-01") in [(finding.kind, finding.subject) for finding in findings]

    def test_a_heading_without_its_icon_is_reported_beside_the_reshaped_page(
        self,
        project: Path,
        settings: RulesConfig,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        page = write_page([a_lesson()])
        icon = DocumentIcons().icon("how-to-read")
        self.edit(page, f"## {icon} How this page works", "## How this page works")
        findings = self.findings(project, settings)
        assert [finding.kind for finding in findings] == [FindingKind.LESSON_PAGE_RESHAPED, FindingKind.ICON_MISSING]
        assert {finding.file for finding in findings} == {settings.lessons_file}

    def test_a_closed_lesson_whose_test_was_deleted_is_reported(
        self,
        project: Path,
        settings: RulesConfig,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        write_page([a_lesson(status="closed", fix="A fix.", tests=["tests/test_a.py"], rules=["RULE-1"])])
        (project / "tests/test_a.py").unlink()
        findings = self.findings(project, settings)
        assert [finding.kind for finding in findings] == [FindingKind.LESSON_PROOF_MISSING]
        assert "L-01" in str(findings[0].subject)

    @pytest.mark.parametrize("has_page", [False, True], ids=["no-page", "page"])
    @pytest.mark.parametrize(
        "name",
        [
            ".harness/rules/pages/RULE-1.md",
            ".harness/rules/index.md",
            "skills/demo/SKILL.md",
            ".claude/skills/demo/SKILL.md",
            "agents/reviewer.md",
        ],
    )
    def test_a_citation_of_an_unknown_lesson_names_its_file_and_line(
        self,
        project: Path,
        settings: RulesConfig,
        write_page: Callable[[List[Lesson]], Path],
        name: str,
        has_page: bool,
    ) -> None:
        if has_page:
            write_page([])
        self.write(project, name, "one\ntwo L-99\nL-99 again\n")
        findings = self.findings(project, settings)
        assert [(finding.kind, finding.subject, finding.file, finding.line) for finding in findings] == [
            (FindingKind.LESSON_CITATION_UNKNOWN, "L-99", name, 2)
        ]

    def test_the_citations_are_reported_in_the_order_of_their_files(self, project: Path, settings: RulesConfig) -> None:
        self.write(project, "skills/demo/SKILL.md", "L-99\n")
        self.write(project, "agents/reviewer.md", "L-98\n")
        findings = self.findings(project, settings)
        assert [finding.file for finding in findings] == ["agents/reviewer.md", "skills/demo/SKILL.md"]

    @pytest.mark.parametrize(
        "name", [".git/agents/reviewer.md", "docs/notes.md", "skills/demo/notes.txt"], ids=["git", "other", "text"]
    )
    def test_a_file_that_is_not_part_of_the_harness_is_not_read(
        self, project: Path, settings: RulesConfig, name: str
    ) -> None:
        self.write(project, name, "L-99\n")
        assert self.findings(project, settings) == []

    @pytest.mark.parametrize(
        "folder", [".venv", "venv", "node_modules", "site-packages", "dist", "build", "__pycache__"]
    )
    def test_the_harness_folders_of_a_dependency_or_a_build_are_not_read(
        self, project: Path, settings: RulesConfig, folder: str
    ) -> None:
        self.write(project, f"{folder}/lib/skills/x.md", "L-99\n")
        self.write(project, f"web/{folder}/lib/agents/x.md", "L-99\n")
        self.write(project, f"skills/demo/{folder}/x.md", "L-99\n")
        assert self.findings(project, settings) == []

    @pytest.mark.parametrize("name", ["skills/build/SKILL.md", ".claude/skills/dist/SKILL.md", "agents/build/a.md"])
    def test_a_skill_or_an_agent_named_as_a_skipped_folder_is_read(
        self, project: Path, settings: RulesConfig, name: str
    ) -> None:
        self.write(project, name, "L-99\n")
        assert [finding.file for finding in self.findings(project, settings)] == [name]

    def test_a_citation_is_matched_by_its_number(
        self,
        project: Path,
        settings: RulesConfig,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        write_page([a_lesson()])
        self.write(project, "agents/reviewer.md", "See L-1.\n")
        assert self.findings(project, settings) == []

    def test_the_text_of_the_page_is_never_a_citation(
        self,
        project: Path,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        write_page([a_lesson(seen="It looked like L-99.")])
        assert self.findings(project, RulesConfig()) == []

    def test_the_check_changes_no_file(
        self,
        project: Path,
        settings: RulesConfig,
        a_lesson: Callable[..., Lesson],
        write_page: Callable[[List[Lesson]], Path],
    ) -> None:
        page = write_page([a_lesson()])
        page.write_text(page.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        self.write(project, "agents/reviewer.md", "L-99\n")
        before = self.snapshot(project)
        assert self.findings(project, settings) != []
        assert self.snapshot(project) == before
