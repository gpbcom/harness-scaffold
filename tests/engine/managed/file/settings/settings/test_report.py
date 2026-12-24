from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.model.engine.managed.drift.finding.enums import DriftState

RELATIVE = ".claude/settings.json"


class TestSettingsFileReport:
    def test_a_clean_file_gives_a_clean_report(self, tmp_path: Path, harness: Dict[str, JsonValue]) -> None:
        settings = SettingsFile()
        settings.upgrade(tmp_path / ".claude" / "settings.json", harness)
        report = settings.key_report(tmp_path, RELATIVE, harness)
        assert report.is_clean
        assert report.findings == []

    def test_a_removed_deny_entry_is_one_drifted_finding_naming_the_entry(
        self, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / ".claude" / "settings.json"
        settings = SettingsFile()
        settings.upgrade(path, harness)
        data = json.loads(path.read_text(encoding="utf-8"))
        data["permissions"] = {"deny": []}
        path.write_text(json.dumps(data), encoding="utf-8")
        report = settings.key_report(tmp_path, RELATIVE, harness)
        assert not report.is_clean
        assert len(report.findings) == 1
        finding = report.findings[0]
        assert finding.state == DriftState.DRIFTED
        assert finding.path == RELATIVE
        assert finding.detail == 'permissions.deny["Bash(git push:*)"]'

    def test_an_absent_file_is_one_missing_finding(self, tmp_path: Path, harness: Dict[str, JsonValue]) -> None:
        report = SettingsFile().key_report(tmp_path, RELATIVE, harness)
        assert [(finding.path, finding.state) for finding in report.findings] == [(RELATIVE, DriftState.MISSING)]

    def test_an_unparsable_file_is_one_unreadable_finding(self, tmp_path: Path, harness: Dict[str, JsonValue]) -> None:
        path = tmp_path / ".claude" / "settings.json"
        path.parent.mkdir()
        path.write_text("{ not json", encoding="utf-8")
        report = SettingsFile().key_report(tmp_path, RELATIVE, harness)
        assert len(report.findings) == 1
        assert report.findings[0].state == DriftState.UNREADABLE
        assert report.findings[0].path == RELATIVE
        assert report.findings[0].detail

    def test_the_team_extra_keys_give_no_finding(
        self, tmp_path: Path, harness: Dict[str, JsonValue], team: Dict[str, JsonValue]
    ) -> None:
        path = tmp_path / ".claude" / "settings.json"
        path.parent.mkdir()
        path.write_text(json.dumps(team), encoding="utf-8")
        settings = SettingsFile()
        settings.upgrade(path, harness)
        assert settings.key_report(tmp_path, RELATIVE, harness).is_clean

    def test_the_report_never_writes(self, tmp_path: Path, harness: Dict[str, JsonValue]) -> None:
        path = tmp_path / ".claude" / "settings.json"
        path.parent.mkdir()
        path.write_text("{}", encoding="utf-8")
        SettingsFile().key_report(tmp_path, RELATIVE, harness)
        assert path.read_text(encoding="utf-8") == "{}"
