from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.guide.script import GuideScript


class TestGuideScript:
    def _pyproject(self) -> str:
        return (
            "[project]\n"
            'name = "guide-demo"\n\n'
            '[project.entry-points."hscaffold.language_packs"]\n'
            'demo = "guide_demo.pack:DemoPack"\n\n'
            '[project.entry-points."hscaffold.git_hosts"]\n'
            'plain = "guide_demo.host:PlainHost"\n'
        )

    def _page(self, tmp_path: Path, text: str) -> GuideScript:
        page = tmp_path / "guide.md"
        page.write_text(text, encoding="utf-8")
        return GuideScript(page)

    def _guide(self, tmp_path: Path) -> GuideScript:
        text = (
            "# Guide\n\nIntro.\n\n## Install\n\nRun it.\n\n```bash\nuv sync\n\nuv run demo\n```\n\n"
            "## Write\n\n<!-- file: pyproject.toml -->\n\n```toml\n" + self._pyproject() + "```\n\n"
            "<!-- file: src/guide_demo/__init__.py -->\n```python\n```\n\n"
            "<!-- file: src/guide_demo/pack.py -->\n```python\nclass DemoPack:\n"
            '    INTERFACE_VERSION = "1"\n```\n\n'
            "<!-- file: tests/test_pack.py -->\n```python\nassert True\n```\n\n"
            "```python\nnot_a_file = True\n```\n\n"
            "```text\n## Not a heading\n```\n"
        )
        return self._page(tmp_path, text)

    def test_the_headings_are_listed_in_order_outside_fenced_blocks(self, tmp_path: Path) -> None:
        assert self._guide(tmp_path).headings() == ["Install", "Write"]

    def test_a_section_runs_to_the_next_heading(self, tmp_path: Path) -> None:
        section = self._guide(tmp_path).section("Install")

        assert "Run it." in section
        assert "uv run demo" in section
        assert "pyproject.toml" not in section

    def test_a_missing_section_is_refused_naming_the_heading(self, tmp_path: Path) -> None:
        with pytest.raises(AssertionError, match="Missing"):
            self._guide(tmp_path).section("Missing")

    def test_files_are_read_from_their_markers_in_page_order(self, tmp_path: Path) -> None:
        files = self._guide(tmp_path).files()

        assert list(files) == [
            "pyproject.toml",
            "src/guide_demo/__init__.py",
            "src/guide_demo/pack.py",
            "tests/test_pack.py",
        ]
        assert files["tests/test_pack.py"] == "assert True\n"
        assert files["src/guide_demo/pack.py"].startswith("class DemoPack:")

    def test_a_fence_with_no_marker_is_not_a_file(self, tmp_path: Path) -> None:
        assert "not_a_file = True\n" not in self._guide(tmp_path).files().values()

    def test_a_path_given_twice_is_refused_naming_the_path(self, tmp_path: Path) -> None:
        guide = self._page(
            tmp_path, "<!-- file: src/a.py -->\n```python\n```\n\n<!-- file: src/a.py -->\n```python\n```\n"
        )

        with pytest.raises(AssertionError, match=r"src/a\.py"):
            guide.files()

    def test_the_bash_commands_are_each_non_empty_line_in_order(self, tmp_path: Path) -> None:
        assert self._guide(tmp_path).commands() == ["uv sync", "uv run demo"]

    def test_the_entry_points_of_two_groups_are_read(self, tmp_path: Path) -> None:
        assert self._guide(tmp_path).entry_points() == [
            ("hscaffold.language_packs", "demo", "guide_demo.pack:DemoPack"),
            ("hscaffold.git_hosts", "plain", "guide_demo.host:PlainHost"),
        ]

    def test_a_guide_with_no_pyproject_is_refused(self, tmp_path: Path) -> None:
        guide = self._page(tmp_path, "<!-- file: src/a.py -->\n```python\n```\n")

        with pytest.raises(AssertionError, match=r"pyproject\.toml"):
            guide.entry_points()

    def test_install_writes_the_sources_without_the_source_folder_and_skips_the_rest(
        self, tmp_path: Path, site: Path
    ) -> None:
        self._guide(tmp_path).install(site, "guide-demo")

        assert (site / "guide_demo" / "pack.py").is_file()
        assert (site / "guide_demo" / "__init__.py").is_file()
        assert not (site / "src").exists()
        assert not (site / "tests").exists()

    def test_install_makes_the_declared_class_loadable_through_the_registry(self, tmp_path: Path, site: Path) -> None:
        folder = site
        text = (
            "<!-- file: pyproject.toml -->\n```toml\n"
            '[project.entry-points."hscaffold.language_packs"]\n'
            'demo = "guide_demo.pack:DemoPack"\n```\n\n'
            "<!-- file: src/guide_demo/__init__.py -->\n```python\n```\n\n"
            "<!-- file: src/guide_demo/pack.py -->\n```python\nclass DemoPack:\n"
            '    INTERFACE_VERSION = "1"\n```\n'
        )
        self._page(tmp_path, text).install(folder, "guide-demo")

        registry = Registry(paths=[str(site)])

        assert registry.names(RegistryKind.LANGUAGE_PACK) == ["demo"]
        assert registry.get(RegistryKind.LANGUAGE_PACK, "demo").__name__ == "DemoPack"

    def test_install_returns_the_package_it_installed(self, tmp_path: Path, site: Path) -> None:
        folder = site

        package = self._guide(tmp_path).install(folder, "guide-demo")

        assert package.package == "guide-demo"
        assert len(package.declared) == 2
