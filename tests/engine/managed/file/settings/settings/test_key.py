from __future__ import annotations

# Standard library imports
import json
import os
import sys
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import (
    SESettingsFileUnparsable,
    SESettingsFileUnreadable,
    SESettingsFileUnwritable,
)
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.manifest.key.key import ManagedKey
from hscaffold.model.engine.managed.settings.part.part import SettingsPart

RELATIVE = ".claude/settings.json"
DENY_KEY = 'permissions.deny["Bash(git push:*)"]'
HOOK_PREFIX = "hooks.PreToolUse["


class TestSettingsFileKeys:
    @pytest.fixture
    def part(self, harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        return {**harness, "sandbox_mode": "workspace-write"}

    def hash_of(self, value: JsonValue) -> str:
        canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return TextFile().digest(canonical.encode("utf-8"))

    def installed(self, tmp_path: Path, part: Dict[str, JsonValue], team: Dict[str, JsonValue]) -> Path:
        path = tmp_path / ".claude" / "settings.json"
        path.parent.mkdir()
        path.write_text(json.dumps(team), encoding="utf-8")
        SettingsFile().upgrade(path, part)
        return path

    def rewrite(self, path: Path, data: Dict[str, JsonValue]) -> None:
        path.write_text(json.dumps(data), encoding="utf-8")

    def hook_key(self, keys: List[ManagedKey]) -> str:
        return next(entry.key for entry in keys if entry.key.startswith(HOOK_PREFIX))

    @pytest.mark.parametrize("mark", ["", "\ufeff"])
    def test_parsing_gives_the_part_of_the_path_without_the_byte_order_mark(
        self, part: Dict[str, JsonValue], mark: str
    ) -> None:
        parsed = SettingsFile().parse(RELATIVE, mark + json.dumps(part))
        assert parsed == SettingsPart(
            path=RELATIVE, data=[JsonEntry(key=key, value=value) for key, value in part.items()]
        )

    @pytest.mark.parametrize("text", ["not json", "", "[1, 2]", '"text"', "3", "null"])
    def test_parsing_a_text_that_is_no_json_object_is_refused(self, text: str) -> None:
        with pytest.raises(SESettingsFileUnparsable):
            SettingsFile().parse(RELATIVE, text)

    def test_the_keys_of_a_nested_part_are_dotted_and_sorted(self) -> None:
        data: Dict[str, JsonValue] = {"b": {"c": {"d": 1}}, "a": True, "e": {"f": None}}
        keys = SettingsFile().managed_keys(data)
        assert [entry.key for entry in keys] == ["a", "b.c.d", "e.f"]
        assert [entry.hash for entry in keys] == [self.hash_of(True), self.hash_of(1), self.hash_of(None)]

    def test_a_list_gives_one_key_per_item_holding_the_hash_of_the_item(self) -> None:
        keys = SettingsFile().managed_keys({"permissions": {"deny": ["Read(./.env)", "Bash(git push:*)"]}})
        assert [(entry.key, entry.hash) for entry in keys] == [
            (DENY_KEY, self.hash_of("Bash(git push:*)")),
            ('permissions.deny["Read(./.env)"]', self.hash_of("Read(./.env)")),
        ]

    def test_a_mapping_item_of_a_list_is_one_key_written_as_its_json(self, harness: Dict[str, JsonValue]) -> None:
        keys = SettingsFile().managed_keys({"hooks": harness["hooks"]})
        assert len(keys) == 1
        written = keys[0].key
        assert written.startswith(HOOK_PREFIX)
        assert written.endswith("]")
        item: Dict[str, JsonValue] = {"matcher": "Bash", "hooks": [{"type": "command", "command": "harness-guard"}]}
        assert json.loads(written[len(HOOK_PREFIX) : -1]) == item
        assert keys[0].hash == self.hash_of(item)

    def test_the_same_part_gives_the_same_hashes_on_every_run_whatever_the_key_order(
        self, part: Dict[str, JsonValue]
    ) -> None:
        reordered: Dict[str, JsonValue] = dict(reversed(list(part.items())))
        first = SettingsFile().managed_keys(part)
        assert SettingsFile().managed_keys(part) == first
        assert SettingsFile().managed_keys(reordered) == first

    def test_the_file_just_upgraded_has_no_changed_key(
        self, part: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        settings = SettingsFile()
        current: Dict[str, JsonValue] = {**team, **part}
        assert settings.changed_keys(current, settings.managed_keys(part)) == []

    def test_a_team_value_on_a_deny_entry_a_hook_and_the_sandbox_mode_is_named(
        self, tmp_path: Path, part: Dict[str, JsonValue]
    ) -> None:
        settings = SettingsFile()
        keys = settings.managed_keys(part)
        current: Dict[str, JsonValue] = {
            "permissions": {"deny": ["Bash(git push --force:*)"]},
            "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "team-guard"}]}]},
            "sandbox_mode": "danger-full-access",
        }
        expected = sorted([self.hook_key(keys), DENY_KEY, "sandbox_mode"])
        assert settings.changed_keys(current, keys) == expected
        path = tmp_path / ".claude" / "settings.json"
        path.parent.mkdir()
        self.rewrite(path, current)
        report = settings.key_drift(tmp_path, RELATIVE, keys)
        assert [(finding.path, finding.state, finding.detail) for finding in report.findings] == [
            (RELATIVE, DriftState.DRIFTED, name) for name in expected
        ]

    def test_every_key_is_named_when_the_current_settings_are_empty(self, part: Dict[str, JsonValue]) -> None:
        settings = SettingsFile()
        keys = settings.managed_keys(part)
        assert settings.changed_keys({}, keys) == [entry.key for entry in keys]

    def test_team_only_keys_are_never_named(
        self, tmp_path: Path, part: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        self.installed(tmp_path, part, team)
        settings = SettingsFile()
        report = settings.key_drift(tmp_path, RELATIVE, settings.managed_keys(part))
        assert report.is_clean
        assert report.findings == []

    def test_an_absent_file_is_one_missing_finding_and_stays_absent(
        self, tmp_path: Path, part: Dict[str, JsonValue]
    ) -> None:
        settings = SettingsFile()
        report = settings.key_drift(tmp_path, RELATIVE, settings.managed_keys(part))
        assert [(finding.path, finding.state) for finding in report.findings] == [(RELATIVE, DriftState.MISSING)]
        assert not (tmp_path / ".claude").exists()

    @pytest.mark.parametrize("content", [b"{ not json", b"[1, 2]", b"\xff\xfe\x00"])
    def test_a_file_that_cannot_be_read_as_an_object_is_one_unreadable_finding(
        self, tmp_path: Path, part: Dict[str, JsonValue], content: bytes
    ) -> None:
        path = tmp_path / ".claude" / "settings.json"
        path.parent.mkdir()
        path.write_bytes(content)
        settings = SettingsFile()
        report = settings.key_drift(tmp_path, RELATIVE, settings.managed_keys(part))
        assert [(finding.path, finding.state) for finding in report.findings] == [(RELATIVE, DriftState.UNREADABLE)]
        assert report.findings[0].detail
        assert path.read_bytes() == content

    def test_checking_the_drift_writes_nothing(self, tmp_path: Path, part: Dict[str, JsonValue]) -> None:
        path = tmp_path / ".claude" / "settings.json"
        path.parent.mkdir()
        path.write_text('{"sandbox_mode":"read-only"}', encoding="utf-8")
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        mtime_ns = path.stat().st_mtime_ns
        settings = SettingsFile()
        settings.key_drift(tmp_path, RELATIVE, settings.managed_keys(part))
        assert path.read_text(encoding="utf-8") == '{"sandbox_mode":"read-only"}'
        assert path.stat().st_mtime_ns == mtime_ns

    def test_removing_the_keys_keeps_the_team_keys_and_drops_the_mappings_left_empty(
        self, tmp_path: Path, part: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        path = self.installed(tmp_path, part, team)
        settings = SettingsFile()
        assert settings.remove_keys(path, settings.managed_keys(part)) is True
        assert json.loads(path.read_text(encoding="utf-8")) == team

    def test_removing_a_list_item_keeps_the_team_items_of_the_list(
        self, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        self.rewrite(path, {"permissions": {"deny": ["Read(./.env)", "Bash(git push:*)", "Bash(rm:*)"]}})
        settings = SettingsFile()
        keys = settings.managed_keys({"permissions": {"deny": ["Read(./.env)", "Bash(git push:*)"]}})
        assert settings.remove_keys(path, keys) is True
        assert json.loads(path.read_text(encoding="utf-8")) == {"permissions": {"deny": ["Bash(rm:*)"]}}

    def test_a_changed_harness_key_is_kept(self, tmp_path: Path, part: Dict[str, JsonValue]) -> None:
        path = tmp_path / "settings.json"
        settings = SettingsFile()
        settings.upgrade(path, part)
        data = json.loads(path.read_text(encoding="utf-8"))
        data["sandbox_mode"] = "read-only"
        self.rewrite(path, data)
        assert settings.remove_keys(path, settings.managed_keys(part)) is True
        assert json.loads(path.read_text(encoding="utf-8")) == {"sandbox_mode": "read-only"}

    def test_a_table_left_empty_is_dropped_and_the_others_stay(self, tmp_path: Path) -> None:
        path = tmp_path / "settings.json"
        self.rewrite(path, {"a": {"b": {"c": 1}}, "d": {"e": 2, "f": 3}})
        settings = SettingsFile()
        assert settings.remove_keys(path, settings.managed_keys({"a": {"b": {"c": 1}}, "d": {"e": 2}})) is True
        assert json.loads(path.read_text(encoding="utf-8")) == {"d": {"f": 3}}

    def test_the_file_is_deleted_when_nothing_is_left(self, tmp_path: Path, part: Dict[str, JsonValue]) -> None:
        path = tmp_path / "settings.json"
        settings = SettingsFile()
        settings.upgrade(path, part)
        assert settings.remove_keys(path, settings.managed_keys(part)) is True
        assert not path.exists()

    def test_removing_the_keys_of_an_absent_file_returns_false(
        self, tmp_path: Path, part: Dict[str, JsonValue]
    ) -> None:
        settings = SettingsFile()
        path = tmp_path / "settings.json"
        assert settings.remove_keys(path, settings.managed_keys(part)) is False
        assert not path.exists()

    def test_removing_keys_the_file_does_not_hold_changes_nothing(
        self, tmp_path: Path, part: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / "settings.json"
        settings = SettingsFile()
        text = settings.to_text(team)
        path.write_text(text, encoding="utf-8")
        assert settings.remove_keys(path, settings.managed_keys(part)) is False
        assert path.read_text(encoding="utf-8") == text

    @pytest.mark.parametrize("content", [b"{ not json", b"[]"])
    def test_removing_keys_from_an_unparsable_file_is_refused_and_leaves_it_unchanged(
        self, tmp_path: Path, part: Dict[str, JsonValue], content: bytes
    ) -> None:
        path = tmp_path / "settings.json"
        path.write_bytes(content)
        settings = SettingsFile()
        with pytest.raises(SESettingsFileUnparsable):
            settings.remove_keys(path, settings.managed_keys(part))
        assert path.read_bytes() == content

    def test_removing_keys_from_a_folder_is_refused(self, tmp_path: Path, part: Dict[str, JsonValue]) -> None:
        path = tmp_path / "settings.json"
        path.mkdir()
        settings = SettingsFile()
        with pytest.raises(SESettingsFileUnreadable):
            settings.remove_keys(path, settings.managed_keys(part))
        assert path.is_dir()

    @pytest.mark.skipif(sys.platform == "win32" or os.geteuid() == 0, reason="Needs a file its owner may not write to.")
    def test_removing_keys_from_a_file_that_cannot_be_written_is_refused(
        self, tmp_path: Path, part: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        path = self.installed(tmp_path, part, team)
        before = path.read_bytes()
        settings = SettingsFile()
        path.chmod(0o400)
        path.parent.chmod(0o500)
        try:
            with pytest.raises(SESettingsFileUnwritable):
                settings.remove_keys(path, settings.managed_keys(part))
        finally:
            path.parent.chmod(0o700)
        assert path.read_bytes() == before
