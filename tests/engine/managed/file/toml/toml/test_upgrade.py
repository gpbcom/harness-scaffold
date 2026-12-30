from __future__ import annotations

# Standard library imports
import os
import tomllib
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.exception import (
    SESettingsFileUnparsable,
    SESettingsFileUnreadable,
    SESettingsFileUnwritable,
)
from hscaffold.engine.managed.file.toml.toml import TomlSettingsFile


class TestTomlUpgrade:
    def test_upgrading_an_absent_file_creates_it_and_its_parent_folders(
        self, config_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        assert TomlSettingsFile().upgrade(config_path, harness) is True
        assert tomllib.loads(config_path.read_text(encoding="utf-8")) == harness

    def test_a_second_upgrade_returns_false_and_leaves_the_bytes_and_the_mtime(
        self, team_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        settings = TomlSettingsFile()
        assert settings.upgrade(team_path, harness) is True
        before = team_path.read_bytes()
        os.utime(team_path, ns=(1_000_000_000, 1_000_000_000))
        mtime_ns = team_path.stat().st_mtime_ns
        assert settings.upgrade(team_path, harness) is False
        assert team_path.read_bytes() == before
        assert team_path.stat().st_mtime_ns == mtime_ns
        assert before.count(b"[mcp_servers.hscaffold]") == 1
        assert before.count(b"sandbox_mode") == 1

    @pytest.mark.parametrize("operation", ["uninstall", "remove_keys"])
    def test_removing_the_harness_keys_keeps_the_file_and_the_lines_of_the_team(
        self,
        team_path: Path,
        team_text: str,
        team_lines: List[str],
        harness: Dict[str, JsonValue],
        operation: str,
    ) -> None:
        settings = TomlSettingsFile()
        settings.upgrade(team_path, harness)
        if operation == "uninstall":
            assert settings.uninstall(team_path, harness) is True
        else:
            assert settings.remove_keys(team_path, settings.managed_keys(harness)) is True
        text = team_path.read_text(encoding="utf-8")
        assert tomllib.loads(text) == tomllib.loads(team_text)
        remaining = iter(text.splitlines())
        assert all(line in remaining for line in team_lines)

    @pytest.mark.parametrize("operation", ["uninstall", "remove_keys"])
    def test_removing_the_harness_keys_deletes_a_file_that_held_nothing_else(
        self, config_path: Path, harness: Dict[str, JsonValue], operation: str
    ) -> None:
        settings = TomlSettingsFile()
        settings.upgrade(config_path, harness)
        if operation == "uninstall":
            assert settings.uninstall(config_path, harness) is True
        else:
            assert settings.remove_keys(config_path, settings.managed_keys(harness)) is True
        assert not config_path.exists()

    def test_removing_keys_keeps_a_harness_key_the_team_changed(
        self, config_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        settings = TomlSettingsFile()
        settings.upgrade(config_path, {**harness, "sandbox_mode": "read-only"})
        assert settings.remove_keys(config_path, settings.managed_keys(harness)) is True
        assert tomllib.loads(config_path.read_text(encoding="utf-8")) == {"sandbox_mode": "read-only"}

    def test_uninstalling_a_file_without_the_harness_keys_changes_no_byte(
        self, team_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        before = team_path.read_bytes()
        assert TomlSettingsFile().uninstall(team_path, harness) is False
        assert team_path.read_bytes() == before

    def test_an_absent_file_has_nothing_to_remove(self, config_path: Path, harness: Dict[str, JsonValue]) -> None:
        settings = TomlSettingsFile()
        assert settings.uninstall(config_path, harness) is False
        assert settings.remove_keys(config_path, settings.managed_keys(harness)) is False
        assert not config_path.exists()

    @pytest.mark.parametrize("text", ["not toml", "[table\n", "key = \n", "a = 1\na = 2\n", '{"a": 1}\n'])
    def test_invalid_toml_is_refused_and_left_unchanged(
        self, config_path: Path, harness: Dict[str, JsonValue], text: str
    ) -> None:
        config_path.parent.mkdir()
        config_path.write_bytes(text.encode("utf-8"))
        settings = TomlSettingsFile()
        with pytest.raises(SESettingsFileUnparsable) as raised:
            settings.upgrade(config_path, harness)
        assert raised.value.cause == f"{config_path} is not valid TOML."
        with pytest.raises(SESettingsFileUnparsable):
            settings.uninstall(config_path, harness)
        with pytest.raises(SESettingsFileUnparsable):
            settings.remove_keys(config_path, settings.managed_keys(harness))
        assert config_path.read_bytes() == text.encode("utf-8")

    def test_a_folder_in_place_of_the_file_is_refused(self, config_path: Path, harness: Dict[str, JsonValue]) -> None:
        config_path.mkdir(parents=True)
        with pytest.raises(SESettingsFileUnreadable):
            TomlSettingsFile().upgrade(config_path, harness)
        assert list(config_path.iterdir()) == []

    def test_a_file_that_is_not_utf_8_is_refused_and_left_unchanged(
        self, config_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        config_path.parent.mkdir()
        config_path.write_bytes(b"\xff\xfe\x00")
        with pytest.raises(SESettingsFileUnreadable):
            TomlSettingsFile().upgrade(config_path, harness)
        assert config_path.read_bytes() == b"\xff\xfe\x00"

    def test_a_file_that_cannot_be_written_is_refused(self, tmp_path: Path, harness: Dict[str, JsonValue]) -> None:
        blocker = tmp_path / ".codex"
        blocker.write_text("a file, not a folder", encoding="utf-8")
        with pytest.raises(SESettingsFileUnwritable):
            TomlSettingsFile().upgrade(blocker / "config.toml", harness)
        assert blocker.read_text(encoding="utf-8") == "a file, not a folder"
