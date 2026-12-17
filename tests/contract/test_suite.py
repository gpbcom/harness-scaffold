from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.contract.suite import AdapterSuite


class TestAdapterSuite:
    def a_class(self, module: str) -> type:
        return type("Adapter", (), {"__module__": module})

    def test_an_adapter_with_a_conftest_in_its_mirrored_folder_has_its_own_suite(self, tmp_path: Path) -> None:
        (tmp_path / "jira").mkdir()
        (tmp_path / "jira" / "conftest.py").write_text("", encoding="utf-8")
        suite = AdapterSuite("hscaffold.extension.adapter.pm", tmp_path)
        assert suite.has_own(self.a_class("hscaffold.extension.adapter.pm.jira.adapter"))

    def test_a_nested_package_is_mirrored_folder_by_folder(self, tmp_path: Path) -> None:
        (tmp_path / "github" / "project").mkdir(parents=True)
        (tmp_path / "github" / "project" / "conftest.py").write_text("", encoding="utf-8")
        suite = AdapterSuite("hscaffold.extension.adapter.pm", tmp_path)
        assert suite.has_own(self.a_class("hscaffold.extension.adapter.pm.github.project.adapter"))

    def test_a_folder_without_a_conftest_is_no_suite_of_its_own(self, tmp_path: Path) -> None:
        (tmp_path / "none").mkdir()
        suite = AdapterSuite("hscaffold.extension.adapter.pm", tmp_path)
        assert not suite.has_own(self.a_class("hscaffold.extension.adapter.pm.none.none"))

    def test_an_adapter_outside_the_package_runs_in_the_generic_suite(self, tmp_path: Path) -> None:
        (tmp_path / "jira").mkdir()
        (tmp_path / "jira" / "conftest.py").write_text("", encoding="utf-8")
        suite = AdapterSuite("hscaffold.extension.adapter.pm", tmp_path)
        assert not suite.has_own(self.a_class("acme_jira.adapter"))
        assert not suite.has_own(self.a_class("tests.contract.pm.fake.tool"))

    def test_a_module_right_under_the_package_has_no_folder_of_its_own(self, tmp_path: Path) -> None:
        (tmp_path / "conftest.py").write_text("", encoding="utf-8")
        suite = AdapterSuite("hscaffold.extension.adapter.pm", tmp_path)
        assert not suite.has_own(self.a_class("hscaffold.extension.adapter.pm.tool"))
