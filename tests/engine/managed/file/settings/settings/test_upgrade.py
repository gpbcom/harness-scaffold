from __future__ import annotations

# Standard library imports
import json
import os
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.exception import SESettingsFileUnparsable, SESettingsFileUnreadable
from hscaffold.engine.managed.file.settings.settings import SettingsFile


class TestSettingsFileUpgrade:
    def test_an_absent_file_is_read_as_an_empty_object(self, tmp_path: Path) -> None:
        path = tmp_path / "settings.json"
        assert SettingsFile().upgrade(path, {}) is True
        assert json.loads(path.read_text(encoding="utf-8")) == {}

    @pytest.mark.parametrize("text", ["not json", "", "[1, 2]", '"text"', "3", "null"])
    def test_a_file_that_is_no_json_object_is_refused_and_left_unchanged(
        self, tmp_path: Path, harness: Dict[str, JsonValue], text: str
    ) -> None:
        path = tmp_path / "settings.json"
        path.write_text(text, encoding="utf-8")
        with pytest.raises(SESettingsFileUnparsable):
            SettingsFile().upgrade(path, harness)
        assert path.read_text(encoding="utf-8") == text

    def test_a_folder_in_place_of_the_file_is_refused(self, tmp_path: Path, harness: Dict[str, JsonValue]) -> None:
        path = tmp_path / "settings.json"
        path.mkdir()
        with pytest.raises(SESettingsFileUnreadable):
            SettingsFile().upgrade(path, harness)
        assert list(path.iterdir()) == []

    def test_a_file_that_is_not_utf_8_is_refused_and_left_unchanged(
        self, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        path.write_bytes(b"\xff\xfe\x00")
        with pytest.raises(SESettingsFileUnreadable):
            SettingsFile().upgrade(path, harness)
        assert path.read_bytes() == b"\xff\xfe\x00"

    def test_an_upgrade_keeps_the_object_of_the_file(self, tmp_path: Path, team: Dict[str, JsonValue]) -> None:
        path = tmp_path / "settings.json"
        path.write_text(json.dumps(team), encoding="utf-8")
        SettingsFile().upgrade(path, {})
        assert json.loads(path.read_text(encoding="utf-8")) == team

    def test_the_text_is_indented_by_two_spaces_and_ends_with_one_newline(self) -> None:
        text = SettingsFile().to_text({"a": {"b": 1}})
        assert text == '{\n  "a": {\n    "b": 1\n  }\n}\n'

    def test_the_text_keeps_the_order_of_the_keys_and_non_ascii_characters(self) -> None:
        text = SettingsFile().to_text({"b": "é", "a": 1})
        assert text.index('"b"') < text.index('"a"')
        assert "é" in text

    def test_the_digest_does_not_depend_on_the_key_order(self) -> None:
        first: Dict[str, JsonValue] = {"a": 1, "b": {"c": 2, "d": 3}}
        second: Dict[str, JsonValue] = {"b": {"d": 3, "c": 2}, "a": 1}
        assert SettingsFile().digest(first) == SettingsFile().digest(second)

    def test_the_digest_has_the_sha256_prefix(self, harness: Dict[str, JsonValue]) -> None:
        assert SettingsFile().digest(harness).startswith("sha256:")

    def test_a_different_harness_part_gives_a_different_digest(self, harness: Dict[str, JsonValue]) -> None:
        other: Dict[str, JsonValue] = {"permissions": {"deny": ["Bash(rm:*)"]}}
        assert SettingsFile().digest(harness) != SettingsFile().digest(other)

    def test_upgrading_twice_keeps_the_team_keys_and_holds_the_harness_keys_once(
        self, tmp_path: Path, harness: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        path.write_text(json.dumps(team), encoding="utf-8")
        settings = SettingsFile()
        settings.upgrade(path, harness)
        settings.upgrade(path, harness)
        text = path.read_text(encoding="utf-8")
        assert text.count("Bash(make test:*)") == 1
        assert text.count("team-format") == 1
        assert text.count("team-model") == 1
        assert text.count("Bash(git push:*)") == 1
        assert text.count("harness-guard") == 1

    def test_a_second_upgrade_returns_false_and_leaves_the_bytes_and_the_mtime(
        self, tmp_path: Path, harness: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        path.write_text(json.dumps(team), encoding="utf-8")
        settings = SettingsFile()
        assert settings.upgrade(path, harness) is True
        before = path.read_bytes()
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        mtime_ns = path.stat().st_mtime_ns
        assert settings.upgrade(path, harness) is False
        assert path.read_bytes() == before
        assert path.stat().st_mtime_ns == mtime_ns

    def test_upgrading_an_absent_file_creates_it_and_its_parent_folders(
        self, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "a" / "b" / "settings.json"
        assert SettingsFile().upgrade(path, harness) is True
        assert json.loads(path.read_text(encoding="utf-8")) == harness
        assert path.read_text(encoding="utf-8") == SettingsFile().to_text(harness)

    def test_an_unparsable_file_is_refused_and_left_unchanged(
        self, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        path.write_bytes(b"{ not json")
        with pytest.raises(SESettingsFileUnparsable):
            SettingsFile().upgrade(path, harness)
        assert path.read_bytes() == b"{ not json"

    def test_uninstalling_removes_only_the_harness_keys(
        self, tmp_path: Path, harness: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        path.write_text(json.dumps(team), encoding="utf-8")
        settings = SettingsFile()
        settings.upgrade(path, harness)
        assert settings.uninstall(path, harness) is True
        assert json.loads(path.read_text(encoding="utf-8")) == team

    def test_uninstalling_deletes_the_file_when_nothing_remains(
        self, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        settings = SettingsFile()
        settings.upgrade(path, harness)
        assert settings.uninstall(path, harness) is True
        assert not path.exists()

    def test_uninstalling_an_absent_file_returns_false(self, tmp_path: Path, harness: Dict[str, JsonValue]) -> None:
        assert SettingsFile().uninstall(tmp_path / "settings.json", harness) is False

    def test_uninstalling_a_file_without_the_harness_keys_changes_nothing(
        self, tmp_path: Path, harness: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        text = SettingsFile().to_text(team)
        path.write_text(text, encoding="utf-8")
        assert SettingsFile().uninstall(path, harness) is False
        assert path.read_text(encoding="utf-8") == text

    def test_uninstalling_from_an_unparsable_file_is_refused_and_leaves_it_unchanged(
        self, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        path.write_bytes(b"[]")
        with pytest.raises(SESettingsFileUnparsable):
            SettingsFile().uninstall(path, harness)
        assert path.read_bytes() == b"[]"
