from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition


class TestTypeScriptPackRecognition:
    def _touch(self, path: Path, text: str = "{}") -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_an_empty_folder_gives_nothing_and_stays_empty(self, tmp_path: Path) -> None:
        assert TypeScriptPack().recognise(tmp_path) is None
        assert list(tmp_path.iterdir()) == []

    def test_a_missing_folder_gives_nothing(self, tmp_path: Path) -> None:
        assert TypeScriptPack().recognise(tmp_path / "missing") is None

    def test_a_file_instead_of_a_folder_gives_nothing(self, tmp_path: Path) -> None:
        self._touch(tmp_path / "package.json")
        assert TypeScriptPack().recognise(tmp_path / "package.json") is None

    def test_a_folder_with_a_package_json_owns_the_root(self, tmp_path: Path) -> None:
        self._touch(tmp_path / "package.json")
        assert TypeScriptPack().recognise(tmp_path) == PackRecognition(folders=["."], package_manager=None)

    @pytest.mark.parametrize(
        ("lock", "manager"),
        [("pnpm-lock.yaml", "pnpm"), ("package-lock.json", "npm"), ("yarn.lock", "yarn"), ("bun.lockb", "bun")],
    )
    def test_the_lock_file_names_the_package_manager(self, tmp_path: Path, lock: str, manager: str) -> None:
        self._touch(tmp_path / "package.json")
        self._touch(tmp_path / lock, "")
        recognition = TypeScriptPack().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == manager

    def test_the_package_manager_field_is_used_when_there_is_no_lock(self, tmp_path: Path) -> None:
        self._touch(tmp_path / "package.json", '{"packageManager": "pnpm@10.0.0"}')
        recognition = TypeScriptPack().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == "pnpm"

    def test_an_unreadable_package_json_gives_no_package_manager(self, tmp_path: Path) -> None:
        self._touch(tmp_path / "package.json", "{not json")
        assert TypeScriptPack().recognise(tmp_path) == PackRecognition(folders=["."], package_manager=None)

    def test_the_owned_sub_folders_are_sorted_and_skip_hidden_and_node_modules(self, tmp_path: Path) -> None:
        for name in ["web", "admin", "node_modules/x", ".hidden"]:
            self._touch(tmp_path / name / "package.json")
        recognition = TypeScriptPack().recognise(tmp_path)
        assert recognition == PackRecognition(folders=["admin", "web"], package_manager=None)

    def test_a_lock_in_an_owned_folder_names_the_package_manager(self, tmp_path: Path) -> None:
        self._touch(tmp_path / "web" / "package.json")
        self._touch(tmp_path / "web" / "package-lock.json", "")
        recognition = TypeScriptPack().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == "npm"

    def test_the_lock_beside_the_folder_wins_over_the_package_manager_field(self, tmp_path: Path) -> None:
        self._touch(tmp_path / "package.json", '{"packageManager": "yarn@4.0.0"}')
        self._touch(tmp_path / "package-lock.json", "")
        recognition = TypeScriptPack().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == "npm"

    def test_recognition_writes_nothing_and_repeats(self, tmp_path: Path) -> None:
        self._touch(tmp_path / "package.json")
        before = sorted(path.name for path in tmp_path.iterdir())
        pack = TypeScriptPack()
        assert pack.recognise(tmp_path) == pack.recognise(tmp_path)
        assert sorted(path.name for path in tmp_path.iterdir()) == before
