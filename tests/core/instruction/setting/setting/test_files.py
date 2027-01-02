from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from tests.core.instruction.setting.setting.stand_in_setting import StandInSettingReader


class TestSettingFiles:
    def write(self, root: Path, name: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}", encoding="utf-8")
        return path

    def names(self, root: Path) -> List[str]:
        return [path.relative_to(root).as_posix() for path in StandInSettingReader().setting_files(root)]

    def test_existing_files_are_listed_in_the_order_of_the_setting_paths(self, tmp_path: Path) -> None:
        self.write(tmp_path, ".stand-in/config.toml")
        self.write(tmp_path, ".stand-in/hooks/z.json")
        self.write(tmp_path, ".stand-in/settings.json")
        assert self.names(tmp_path) == [".stand-in/settings.json", ".stand-in/hooks/z.json", ".stand-in/config.toml"]

    def test_a_folder_is_expanded_to_its_direct_json_and_toml_files_sorted_by_name(self, tmp_path: Path) -> None:
        for name in ("z.toml", "a.json", "B.JSON", "notes.md", "hook.py", "deeper/c.json", "d.json/e.json"):
            self.write(tmp_path, f".stand-in/hooks/{name}")
        assert self.names(tmp_path) == [
            ".stand-in/hooks/B.JSON",
            ".stand-in/hooks/a.json",
            ".stand-in/hooks/z.toml",
        ]

    def test_a_missing_path_is_dropped(self, tmp_path: Path) -> None:
        self.write(tmp_path, ".stand-in/config.toml")
        assert self.names(tmp_path) == [".stand-in/config.toml"]

    def test_a_project_without_settings_has_no_setting_file(self, tmp_path: Path) -> None:
        assert StandInSettingReader().setting_files(tmp_path) == []

    def test_a_file_reached_twice_is_listed_once(self, tmp_path: Path) -> None:
        self.write(tmp_path, ".stand-in/hooks/a.json")
        self.write(tmp_path, ".stand-in/hooks/b.json")
        assert self.names(tmp_path) == [".stand-in/hooks/a.json", ".stand-in/hooks/b.json"]
