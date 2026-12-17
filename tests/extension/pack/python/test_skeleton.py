from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.python.rule.catalog import PythonRuleCatalog
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.pack.exception import (
    SELanguagePackTargetOutsideError,
    SELanguagePackToolchainUnknownError,
)
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile


class TestPythonPackSkeleton:
    def _config(self, name: str = "demo") -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": name},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _pairs(self, files: List[SkeletonFile]) -> List[Tuple[str, str]]:
        return [(item.target_path, item.template) for item in files]

    def _expected(
        self, prefix: str, package: str = "demo", pyproject: str = "pyproject-default.toml.tpl"
    ) -> List[Tuple[str, str]]:
        return [
            (prefix + "pyproject.toml", pyproject),
            (prefix + "src/" + package + "/__init__.py", "package-init.py.tpl"),
            (prefix + "tests/test_project.py", "test-project.py.tpl"),
        ]

    def _catalog_pairs(self, prefix: str) -> List[Tuple[str, str]]:
        return self._pairs(PythonRuleCatalog().files(prefix))

    def test_the_skeleton_of_the_root_folder_is_the_three_files_then_the_catalogue_files(self) -> None:
        files = PythonPack().skeleton(self._config(), ["."])

        assert self._pairs(files) == self._expected("") + self._catalog_pairs("")

    def test_every_skeleton_file_is_of_the_skeleton_kind(self) -> None:
        files = PythonPack().skeleton(self._config(), ["."])

        assert {item.kind for item in files} == {ManagedFileKind.SKELETON}

    def test_the_skeleton_equals_the_default_toolchain_skeleton(self) -> None:
        pack = PythonPack()

        assert pack.skeleton(self._config(), ["app", "."]) == pack.toolchain_skeleton(
            self._config(), ["app", "."], "default"
        )

    def test_the_poetry_toolchain_differs_only_by_its_pyproject_template(self) -> None:
        files = PythonPack().toolchain_skeleton(self._config(), ["."], "poetry")

        assert self._pairs(files) == self._expected("", pyproject="pyproject-poetry.toml.tpl") + self._catalog_pairs("")

    def test_several_folders_give_the_files_of_each_in_order(self) -> None:
        files = PythonPack().skeleton(self._config(), ["app", "lib"])

        app = self._expected("app/") + self._catalog_pairs("app/")
        lib = self._expected("lib/") + self._catalog_pairs("lib/")
        assert self._pairs(files) == app + lib
        assert all(item.target_path.startswith("app/") for item in files[: len(app)])
        assert all(item.target_path.startswith("lib/") for item in files[len(app) :])

    def test_no_folder_gives_no_file(self) -> None:
        assert PythonPack().skeleton(self._config(), []) == []

    @pytest.mark.parametrize("folder", ["../out", "/abs", ""])
    def test_a_folder_outside_the_project_is_refused(self, folder: str) -> None:
        with pytest.raises(SELanguagePackTargetOutsideError) as raised:
            PythonPack().skeleton(self._config(), [folder])

        assert raised.value.pack_id == "python"

    def test_an_undeclared_toolchain_is_refused(self) -> None:
        with pytest.raises(SELanguagePackToolchainUnknownError):
            PythonPack().toolchain_skeleton(self._config(), ["."], "pipenv")

    def test_the_skeleton_writes_nothing_into_the_working_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)

        PythonPack().skeleton(self._config(), [".", "app"])

        assert list(tmp_path.iterdir()) == []

    def test_two_calls_give_equal_lists(self) -> None:
        pack = PythonPack()

        assert pack.skeleton(self._config(), ["."]) == pack.skeleton(self._config(), ["."])

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("demo", "demo"),
            ("My Shop", "my_shop"),
            ("my-shop", "my_shop"),
            ("2fa", "project_2fa"),
            ("!!!", "project"),
            ("class", "class_"),
        ],
    )
    def test_the_package_name_is_a_valid_python_identifier(self, name: str, expected: str) -> None:
        assert PythonPack().package_name(self._config(name)) == expected

    def test_the_package_folder_follows_the_package_name(self) -> None:
        files = PythonPack().skeleton(self._config("My Shop"), ["."])

        assert files[1].target_path == "src/my_shop/__init__.py"
