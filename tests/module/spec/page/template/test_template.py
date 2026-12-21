from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.spec.exception import SESpecTemplateNoSection, SESpecTemplateSectionRemoved
from hscaffold.module.spec.page.template.template import SpecPageTemplate


class TestSpecPageTemplate:
    FOLDER = "docs/specs"
    BR_OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/business-rule.md"
    UC_OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/use-case.md"
    BR_SECTIONS = [
        "## Statement",
        "## Why",
        "## Examples",
        "## Applies to",
        "## Exceptions",
        "## Configurable",
        "## Open questions",
    ]
    BREADCRUMB = "🏠 [Specs](../../../README.md) › 📏 BR-F4-08 X"
    HEADING = "# 📏 BR-F4-08 X"
    FOOTER = "⬅️ [BR-F4-07 Y](br-f4-07-y.md) · ⬆️ [Up](README.md)"

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "Acme Project"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _kind(self, code: str, template: str, icon: str) -> SpecKind:
        return SpecKind.model_validate(
            {
                "code": code,
                "prefix": code.upper(),
                "template": template,
                "icon": icon,
                "section": "02-functional",
                "folder": "folder",
                "owner": "functional",
            }
        )

    def _override(self, root: Path, relative: str, text: str) -> None:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="")

    def _sections(self, text: str) -> List[str]:
        heading = DocumentHeading()
        return [heading.words(line) for line in text.splitlines() if line.startswith("## ")]

    def test_the_shipped_business_rule_template_holds_its_sections_in_order(self, tmp_path: Path) -> None:
        text = SpecPageTemplate().text(tmp_path, self.FOLDER, self._kind("br", "business-rule", "📏"), self._config())

        assert self._sections(text) == self.BR_SECTIONS

    def test_an_override_file_replaces_the_shipped_template(self, tmp_path: Path) -> None:
        mine = "# Mine\n\n## Statement\n\nmy own\n"
        self._override(tmp_path, self.BR_OVERRIDE, mine)

        text = SpecPageTemplate().text(tmp_path, self.FOLDER, self._kind("br", "business-rule", "📏"), self._config())

        assert text == mine

    def test_a_use_case_override_without_its_flowchart_is_refused(self, tmp_path: Path) -> None:
        self._override(tmp_path, self.UC_OVERRIDE, "# Mine\n\n## Sequence diagram\n\nonly this\n")

        with pytest.raises(SESpecTemplateSectionRemoved):
            SpecPageTemplate().text(tmp_path, self.FOLDER, self._kind("uc", "use-case", "🎬"), self._config())

    def test_an_override_with_no_section_is_refused(self, tmp_path: Path) -> None:
        self._override(tmp_path, self.BR_OVERRIDE, "Just a paragraph, no section.\n")

        with pytest.raises(SESpecTemplateNoSection):
            SpecPageTemplate().text(tmp_path, self.FOLDER, self._kind("br", "business-rule", "📏"), self._config())

    def _page(self, tmp_path: Path) -> str:
        template = SpecPageTemplate()
        text = template.text(tmp_path, self.FOLDER, self._kind("br", "business-rule", "📏"), self._config())
        return template.page(text, self.HEADING, self.BREADCRUMB, self.FOOTER)

    def test_a_page_starts_with_its_breadcrumb_heading_and_status(self, tmp_path: Path) -> None:
        page = self._page(tmp_path)

        assert page.startswith(f"{self.BREADCRUMB}\n\n{self.HEADING}\n\n**Status:** ⬜ to specify\n")

    def test_a_page_keeps_every_section_of_its_template_in_order(self, tmp_path: Path) -> None:
        assert self._sections(self._page(tmp_path)) == self.BR_SECTIONS

    def test_a_page_drops_the_status_and_the_heading_of_its_template(self, tmp_path: Path) -> None:
        page = self._page(tmp_path)

        assert "✅ specified" not in page
        assert page.count("**Status:**") == 1
        assert "Business rule template" not in page

    def test_a_page_ends_with_a_rule_and_its_footer(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).endswith(f"\n\n---\n\n{self.FOOTER}\n")
