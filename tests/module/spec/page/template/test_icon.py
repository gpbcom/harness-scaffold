from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.model.module.spec.template.enums import SpecTemplateKind
from hscaffold.model.module.spec.template.template import SpecTemplate
from hscaffold.module.spec.exception import SESpecTemplateSectionRemoved
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog
from hscaffold.module.spec.page.template.template import SpecPageTemplate


class TestSpecPageTemplateIcons:
    FOLDER = "docs/specs"
    UC_OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/use-case.md"
    REQUIRED = ["## Flowchart", "## Sequence diagram"]
    SOURCE = ".hscaffold/overrides/docs/specs/_templates/use-case.md"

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

    def _template(self) -> SpecTemplate:
        return SpecTemplate(
            id="use-case",
            version="1",
            kind=SpecTemplateKind.PAGE,
            file="use-case.md",
            target="docs/specs/02-functional/use-cases",
            **{"required-sections": self.REQUIRED},
        )

    def _kinds(self) -> List[SpecKind]:
        return SpecKindCatalog().kinds()

    def _use_case(self) -> SpecKind:
        return next(kind for kind in self._kinds() if kind.template == "use-case")

    def _override(self, root: Path, text: str) -> None:
        target = root / self.UC_OVERRIDE
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="")

    def test_the_status_of_a_new_page_is_the_not_started_badge(self) -> None:
        assert SpecPageTemplate().status() == "⬜ to specify"

    def test_every_shipped_kind_has_no_placeholder_left(self, tmp_path: Path) -> None:
        for kind in self._kinds():
            text = SpecPageTemplate().text(tmp_path, self.FOLDER, kind, self._config())

            assert "{{icon:" not in text
            assert "{{badge:" not in text
            assert "{{legend:" not in text

    def test_every_section_heading_of_every_shipped_kind_has_an_icon(self, tmp_path: Path) -> None:
        template = SpecPageTemplate()
        for kind in self._kinds():
            text = template.text(tmp_path, self.FOLDER, kind, self._config())

            for heading in template.sections(text):
                assert not heading[3].isalnum(), heading

    def test_an_override_without_icons_is_used_as_it_is(self, tmp_path: Path) -> None:
        mine = "# Mine\n\n## Flowchart\n\nmy chart\n\n## Sequence diagram\n\nmy sequence\n"
        self._override(tmp_path, mine)

        text = SpecPageTemplate().text(tmp_path, self.FOLDER, self._use_case(), self._config())

        assert text == mine

    def test_an_override_with_icons_on_the_required_words_passes(self, tmp_path: Path) -> None:
        mine = "# Mine\n\n## 🔀 Flowchart\n\nmy chart\n\n## 📈 Sequence diagram\n\nmy sequence\n"
        self._override(tmp_path, mine)

        text = SpecPageTemplate().text(tmp_path, self.FOLDER, self._use_case(), self._config())

        assert text == mine

    def test_an_override_placeholder_is_filled(self, tmp_path: Path) -> None:
        mine = (
            "# Mine\n\n## {{icon:contents}} Flowchart\n\n## Sequence diagram\n\n"
            "Status {{badge:not-started:to specify}}\n"
        )
        self._override(tmp_path, mine)

        text = SpecPageTemplate().text(tmp_path, self.FOLDER, self._use_case(), self._config())

        assert "## 🗂️ Flowchart" in text
        assert "Status ⬜ to specify" in text
        assert "{{" not in text

    def test_check_sections_accepts_icons_on_the_required_words(self) -> None:
        text = "## 🧭 Summary\n## 🔀 Flowchart\n## 📈 Sequence diagram\n"

        SpecPageTemplate().check_sections(self._template(), text, self.SOURCE)

    def test_check_sections_accepts_no_icons(self) -> None:
        text = "## Summary\n## Flowchart\n## Sequence diagram\n"

        SpecPageTemplate().check_sections(self._template(), text, self.SOURCE)

    @pytest.mark.parametrize(
        "text",
        [
            "## 🔀 Flowchart\n## Other\n",
            "## Flowchart\n## 📈 Other\n",
            "## 🔀 Other\n",
        ],
    )
    def test_an_override_that_drops_a_required_section_is_still_refused(self, text: str) -> None:
        with pytest.raises(SESpecTemplateSectionRemoved):
            SpecPageTemplate().check_sections(self._template(), text, self.SOURCE)

    def test_an_override_that_drops_a_required_section_is_refused_by_text(self, tmp_path: Path) -> None:
        self._override(tmp_path, "# Mine\n\n## 🔀 Flowchart\n\nonly this\n")

        with pytest.raises(SESpecTemplateSectionRemoved):
            SpecPageTemplate().text(tmp_path, self.FOLDER, self._use_case(), self._config())

    def test_a_page_writes_the_not_started_status(self, tmp_path: Path) -> None:
        template = SpecPageTemplate()
        text = template.text(tmp_path, self.FOLDER, self._use_case(), self._config())

        page = template.page(text, "# 📝 UC-F1-01 X", "crumb", "⬆️ [Up](README.md)")

        assert "**Status:** ⬜ to specify\n" in page
