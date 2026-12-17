from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.python.rule.catalog import PythonRuleCatalog


class TestPythonRuleCatalog:
    RULES: List[Tuple[str, str]] = [
        ("one-class-per-file", "shape"),
        ("files-per-folder", "shape"),
        ("module-level-code", "shape"),
        ("enum-placement", "enumeration"),
        ("enum-order", "enumeration"),
        ("enum-unique", "enumeration"),
        ("enum-tests", "enumeration"),
        ("enum-folder", "enumeration"),
        ("unit-names", "name"),
        ("exception-names", "exception"),
        ("exception-shape", "exception"),
        ("exception-exports", "exception"),
        ("internal-helper-names", "banner"),
        ("banner-order", "banner"),
        ("banner-shape", "banner"),
        ("banner-names", "banner"),
        ("async-after-sync", "banner"),
        ("future-import", "importing"),
        ("import-groups", "importing"),
        ("import-placement", "importing"),
        ("union-pipe", "annotation"),
        ("any-object", "annotation"),
        ("builtin-generics", "annotation"),
        ("unannotated", "annotation"),
        ("missing-docstring", "docstring"),
        ("docstring-sections", "docstring"),
        ("docstring-completeness", "docstring"),
        ("attribute-docs", "docstring"),
        ("logger-argument", "log"),
        ("logger-not-passed", "log"),
        ("lazy-log", "log"),
        ("raise-log", "log"),
        ("silent-function", "log"),
        ("message-lines", "message"),
        ("file-encoding", "style"),
        ("except-name", "style"),
        ("em-dash", "style"),
        ("print-call", "style"),
        ("pytest-files", "style"),
        ("british-english", "prose"),
    ]

    def _templates(self) -> Path:
        return PythonPack().template_path("")

    def test_the_rules_are_the_forty_of_the_table_in_order(self) -> None:
        rules = PythonRuleCatalog().rules()

        assert [rule.name for rule in rules] == [name for name, _ in self.RULES]

    def test_every_rule_names_its_scanner_as_its_enforcer(self) -> None:
        rules = PythonRuleCatalog().rules()

        assert [rule.enforcers for rule in rules] == [
            ["tests/convention/scanner/" + family + "/" + name.replace("-", "_") + ".py"] for name, family in self.RULES
        ]

    def test_every_rule_has_a_statement(self) -> None:
        assert all(rule.statement.strip() for rule in PythonRuleCatalog().rules())

    @pytest.mark.parametrize(("name", "family"), RULES)
    def test_every_rule_has_its_scanner_template_on_disk(self, name: str, family: str) -> None:
        template = self._templates() / "convention" / "scanner" / family / (name + ".py.tpl")

        assert template.is_file()

    @pytest.mark.parametrize(("name", "family"), RULES)
    def test_every_rule_has_a_non_empty_fixture_folder_on_disk(self, name: str, family: str) -> None:
        folder = self._templates() / "convention" / "fixtures" / name

        assert folder.is_dir()
        assert [path for path in folder.rglob("*") if path.is_file()]

    @pytest.mark.parametrize("prefix", ["", "app/"])
    def test_the_target_paths_carry_the_prefix_and_drop_the_template_suffix(self, prefix: str) -> None:
        files = PythonRuleCatalog().files(prefix)

        assert files
        for item in files:
            assert item.target_path.startswith(prefix + "tests/convention/")
            assert not item.target_path.endswith(".tpl")
            assert item.template.startswith("convention/")
            assert item.template.endswith(".tpl")

    def test_a_scanner_target_turns_the_dashes_of_its_file_name_into_underscores(self) -> None:
        pairs = {item.template: item.target_path for item in PythonRuleCatalog().files("")}

        assert (
            pairs["convention/scanner/shape/one-class-per-file.py.tpl"]
            == "tests/convention/scanner/shape/one_class_per_file.py"
        )
        assert (
            pairs["convention/fixtures/pytest-files/tests/--init--.py.txt.tpl"]
            == "tests/convention/fixtures/pytest-files/tests/__init__.py.txt"
        )

    def test_the_folder_names_of_a_target_are_kept_as_they_are(self) -> None:
        targets = [item.target_path for item in PythonRuleCatalog().files("")]

        assert any("/fixtures/one-class-per-file/" in target for target in targets)

    def test_every_skeleton_file_has_its_template_on_disk(self) -> None:
        pack = PythonPack()

        for item in PythonRuleCatalog().files("app/"):
            assert pack.template_path(item.template).is_file()

    def test_every_scanner_and_fixture_template_is_listed(self) -> None:
        root = self._templates() / "convention"
        on_disk = sorted(
            "convention/" + path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()
        )

        assert sorted(item.template for item in PythonRuleCatalog().files("")) == on_disk

    def test_the_files_are_sorted_by_template_and_stable(self) -> None:
        catalog = PythonRuleCatalog()
        files = catalog.files("")

        assert [item.template for item in files] == sorted(item.template for item in files)
        assert files == catalog.files("")

    def test_the_rules_are_stable(self) -> None:
        catalog = PythonRuleCatalog()

        assert catalog.rules() == catalog.rules()

    def test_no_template_holds_a_placeholder(self) -> None:
        for item in PythonRuleCatalog().files(""):
            text = PythonPack().template_path(item.template).read_text(encoding="utf-8")
            assert "{{" not in text, item.template

    def test_the_catalogue_writes_nothing_into_the_working_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)

        PythonRuleCatalog().files("")
        PythonRuleCatalog().rules()

        assert list(tmp_path.iterdir()) == []
