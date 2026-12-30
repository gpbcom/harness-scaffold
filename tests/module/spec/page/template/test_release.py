from __future__ import annotations

# Standard library imports
from re import findall, fullmatch
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.page.template.template import SpecPageTemplate


class TestReleasesTemplate:
    HEADER: ClassVar[str] = "| Version | Name | Reached when | Artefacts |"
    ROADMAP_ID: ClassVar[str] = r"\b(?:P\d+|E\d+\.\d+|T\d+\.\d{2})\b"

    def _text(self) -> str:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        rendered = TemplateRenderer(SpecPageTemplate().templates()).render("releases", config).text
        return DocumentIcons().fill(rendered)

    def _lines(self) -> List[str]:
        return [line.strip() for line in self._text().splitlines()]

    def test_the_table_header_is_followed_by_a_separator_and_no_data_row(self) -> None:
        lines = self._lines()

        assert lines.count(self.HEADER) == 1
        start = lines.index(self.HEADER)
        assert fullmatch(r"\|(?:\s*:?-+:?\s*\|){4}", lines[start + 1])
        assert not "".join(lines[start + 2 : start + 3]).startswith("|")

    @pytest.mark.parametrize("words", ["release.artefacts", "phase", "epic", "list of tickets", "`all`", "`none`"])
    def test_the_prose_names_what_a_row_refers_to(self, words: str) -> None:
        prose = " ".join(self._text().split()).lower()

        assert words in prose

    def test_the_template_has_the_status_line_of_the_page_templates(self) -> None:
        status = f"**Status:** {DocumentIcons().badge('done', 'specified')}"

        assert status in self._lines()

    def test_the_template_invents_no_version(self) -> None:
        assert findall(r"\d+\.\d+\.\d+", self._text()) == []

    def test_no_table_row_holds_a_roadmap_id(self) -> None:
        rows = [line for line in self._lines() if line.startswith("|")]

        assert rows
        assert [row for row in rows if findall(self.ROADMAP_ID, row)] == []
