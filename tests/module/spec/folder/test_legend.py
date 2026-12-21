from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.folder.folder import SpecFolder


class TestSpecFolderLegend:
    USE_CASE_OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/use-case.md"
    LEGEND_HEADING = "## 🔣 Icon legend"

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

    def _rendered(self, root: Path) -> Dict[str, str]:
        rendered, _report = SpecFolder(
            ScopeRoots(project=root, home=root / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())
        return {managed.path: content.decode("utf-8") for managed, content in rendered}

    def test_the_root_readme_holds_the_legend_heading(self, tmp_path: Path) -> None:
        readme = self._rendered(tmp_path)["docs/specs/README.md"]

        assert self.LEGEND_HEADING in readme.splitlines()

    def test_the_legend_lists_each_icon_of_the_list_with_its_words(self, tmp_path: Path) -> None:
        readme = self._rendered(tmp_path)["docs/specs/README.md"]
        legend = readme[readme.index(self.LEGEND_HEADING) :]
        icons = DocumentIcons()

        for icon in icons.every_icon():
            assert icon in legend
        assert icons.word("not-started") in legend
        assert icons.word("previous") in legend

    def test_no_file_keeps_a_placeholder(self, tmp_path: Path) -> None:
        for path, text in self._rendered(tmp_path).items():
            assert "{{icon:" not in text, path
            assert "{{badge:" not in text, path
            assert "{{legend:" not in text, path

    def test_every_section_heading_of_a_page_template_has_an_icon(self, tmp_path: Path) -> None:
        heading = DocumentHeading()
        checked = 0
        for path, text in self._rendered(tmp_path).items():
            if "/_templates/" not in path or path.endswith("README.md"):
                continue
            for line in text.splitlines():
                if line.startswith("## "):
                    checked += 1
                    assert heading.words(line) != line, f"{path}: {line}"
        assert checked > 0

    def test_an_override_is_used_as_it_is(self, tmp_path: Path) -> None:
        mine = "# Mine\n\n## Flowchart\n\nmy chart\n\n## Sequence diagram\n\nmy sequence\n"
        target = tmp_path / self.USE_CASE_OVERRIDE
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(mine, encoding="utf-8", newline="")

        assert self._rendered(tmp_path)["docs/specs/_templates/use-case.md"] == mine
