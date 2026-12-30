from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.exception import SESpecTemplateNoSection, SESpecTemplateSectionRemoved
from hscaffold.module.spec.folder.folder import SpecFolder


class TestFolderRender:
    PROJECT_NAME = "Acme Project"
    USE_CASE_OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/use-case.md"
    SHIPPED_TARGETS = sorted(
        [
            "README.md",
            "00-vision/README.md",
            "01-users/README.md",
            "02-functional/README.md",
            "03-technical/README.md",
            "06-decisions/README.md",
            "07-questions/README.md",
            "_templates/README.md",
        ]
        + [
            f"_templates/{kind}.md"
            for kind in (
                "use-case",
                "entity",
                "business-rule",
                "flow",
                "screen",
                "persona",
                "requirement",
                "interface",
                "decision",
                "question",
                "releases",
            )
        ]
    )

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": self.PROJECT_NAME},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _override(self, root: Path, relative: str, text: str) -> None:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="")

    def _tree(self, root: Path) -> Dict[str, bytes]:
        return {str(path.relative_to(root)): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}

    def _paths(self, rendered: List) -> List[str]:
        return [managed.path for managed, _content in rendered]

    def test_the_shipped_set_renders_nineteen_files_sorted_by_path(self, tmp_path: Path) -> None:
        rendered, _report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())

        paths = self._paths(rendered)
        assert len(paths) == 19
        assert paths == sorted(paths)
        assert sorted(paths) == sorted(f"docs/specs/{target}" for target in self.SHIPPED_TARGETS)

    def test_each_file_is_a_skeleton_of_the_tool_named_after_its_template(self, tmp_path: Path) -> None:
        rendered, _report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())

        for managed, _content in rendered:
            assert managed.kind == ManagedFileKind.SKELETON
            assert managed.tool == SpecFolder.TOOL == "hscaffold"
            assert managed.override is None
            assert managed.template

    def test_the_content_is_utf_8_with_lf_line_ends(self, tmp_path: Path) -> None:
        rendered, _report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())

        for _managed, content in rendered:
            assert isinstance(content, bytes)
            assert b"\r" not in content
            content.decode("utf-8")

    def test_the_root_readme_holds_the_project_name(self, tmp_path: Path) -> None:
        rendered, _report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())

        readme = dict((managed.path, content) for managed, content in rendered)["docs/specs/README.md"]
        assert self.PROJECT_NAME in readme.decode("utf-8")

    def test_the_same_input_renders_the_same_bytes_twice(self, tmp_path: Path) -> None:
        first, first_report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())
        second, second_report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())

        assert first == second
        assert first_report == second_report

    def test_a_replace_override_becomes_the_content(self, tmp_path: Path) -> None:
        text = "# Mine\n\n## Flowchart\n\nmy chart\n\n## Sequence diagram\n\nmy sequence\n"
        self._override(tmp_path, self.USE_CASE_OVERRIDE, text)

        rendered, report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())

        found = {managed.path: (managed, content) for managed, content in rendered}
        managed, content = found["docs/specs/_templates/use-case.md"]
        assert content == text.encode("utf-8")
        assert managed.override == self.USE_CASE_OVERRIDE
        assert "docs/specs/_templates/use-case.md" in report.applied
        assert found["docs/specs/_templates/entity.md"][0].override is None

    def test_an_override_that_drops_a_required_section_is_refused(self, tmp_path: Path) -> None:
        self._override(tmp_path, self.USE_CASE_OVERRIDE, "# Mine\n\n## Sequence diagram\n\nonly this\n")

        with pytest.raises(SESpecTemplateSectionRemoved):
            SpecFolder(ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs").render(
                self._config()
            )

    def test_an_override_with_no_section_is_refused(self, tmp_path: Path) -> None:
        self._override(tmp_path, self.USE_CASE_OVERRIDE, "Just a paragraph, no section.\n")

        with pytest.raises(SESpecTemplateNoSection):
            SpecFolder(ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs").render(
                self._config()
            )

    def test_an_override_of_a_readme_with_no_section_is_accepted(self, tmp_path: Path) -> None:
        self._override(tmp_path, ".hscaffold/overrides/docs/specs/README.md", "Just a paragraph.\n")

        rendered, report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())

        found = {managed.path: content for managed, content in rendered}
        assert found["docs/specs/README.md"] == b"Just a paragraph.\n"
        assert "docs/specs/README.md" in report.applied

    def test_another_folder_moves_every_path(self, tmp_path: Path) -> None:
        rendered, _report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="specs"
        ).render(self._config())

        paths = self._paths(rendered)
        assert paths == sorted(f"specs/{target}" for target in self.SHIPPED_TARGETS)

    def test_an_override_outside_the_folder_is_no_orphan_and_one_inside_is(self, tmp_path: Path) -> None:
        self._override(tmp_path, ".hscaffold/overrides/.claude/agents/planner.md", "# Planner\n")
        self._override(tmp_path, ".hscaffold/overrides/docs/specs/_templates/unknown.md", "# Unknown\n")

        _rendered, report = SpecFolder(
            ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs"
        ).render(self._config())

        assert "docs/specs/_templates/unknown.md" in report.orphans
        assert ".claude/agents/planner.md" not in report.orphans

    def test_nothing_is_written_in_the_project(self, tmp_path: Path) -> None:
        self._override(tmp_path, ".hscaffold/overrides/docs/specs/README.md", "# Mine\n")
        before = self._tree(tmp_path)

        SpecFolder(ScopeRoots(project=tmp_path, home=tmp_path / "home"), "0.0.0", folder="docs/specs").render(
            self._config()
        )

        assert self._tree(tmp_path) == before
