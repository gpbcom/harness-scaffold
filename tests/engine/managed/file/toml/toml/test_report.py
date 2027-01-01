from __future__ import annotations

# Standard library imports
import json
import tomllib
from pathlib import Path
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.exception import SESettingsFileUnparsable
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.engine.managed.file.toml.toml import TomlSettingsFile
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.settings.part.part import SettingsPart


class TestTomlReport:
    RELATIVE: ClassVar[str] = ".codex/config.toml"

    def change(self, path: Path, key: str, value: str) -> None:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        data[key] = value
        path.write_bytes(TomlSettingsFile().to_text(data).encode("utf-8"))

    @pytest.mark.parametrize("prefix", ["", "\ufeff"])
    def test_parse_gives_the_part_of_a_rendered_file(self, team_text: str, prefix: str) -> None:
        part = TomlSettingsFile().parse(self.RELATIVE, prefix + team_text)
        assert isinstance(part, SettingsPart)
        assert part.path == self.RELATIVE
        assert part.model_dump()["data"] == tomllib.loads(team_text)

    def test_parse_refuses_text_that_is_not_toml(self) -> None:
        with pytest.raises(SESettingsFileUnparsable) as raised:
            TomlSettingsFile().parse(self.RELATIVE, "[table\n")
        assert raised.value.cause == f"{self.RELATIVE} is not valid TOML."

    def test_the_digest_and_the_keys_are_those_of_the_same_data_in_json(self, harness: Dict[str, JsonValue]) -> None:
        toml = TomlSettingsFile()
        data = toml.parse(self.RELATIVE, toml.to_text(harness)).model_dump()["data"]
        held = SettingsFile().parse(".claude/settings.json", json.dumps(harness)).model_dump()["data"]
        assert toml.digest(data) == SettingsFile().digest(held)
        assert toml.managed_keys(data) == SettingsFile().managed_keys(held)

    def test_an_upgraded_file_gives_a_clean_report_and_no_drift(
        self, team_path: Path, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        settings = TomlSettingsFile()
        settings.upgrade(team_path, harness)
        assert settings.key_report(tmp_path, self.RELATIVE, harness).findings == []
        assert settings.key_drift(tmp_path, self.RELATIVE, settings.managed_keys(harness)).findings == []

    def test_a_changed_harness_key_is_named_by_the_report_and_the_drift(
        self, team_path: Path, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        settings = TomlSettingsFile()
        settings.upgrade(team_path, harness)
        keys = settings.managed_keys(harness)
        self.change(team_path, "sandbox_mode", "danger-full-access")
        before = team_path.read_bytes()
        expected = [(self.RELATIVE, DriftState.DRIFTED, "sandbox_mode")]
        report = settings.key_report(tmp_path, self.RELATIVE, harness)
        assert [(finding.path, finding.state, finding.detail) for finding in report.findings] == expected
        drift = settings.key_drift(tmp_path, self.RELATIVE, keys)
        assert [(finding.path, finding.state, finding.detail) for finding in drift.findings] == expected
        data = settings.parse(self.RELATIVE, before.decode("utf-8")).model_dump()["data"]
        assert settings.changed_keys(data, keys) == ["sandbox_mode"]
        assert team_path.read_bytes() == before

    def test_an_absent_file_is_one_missing_finding(self, tmp_path: Path, harness: Dict[str, JsonValue]) -> None:
        settings = TomlSettingsFile()
        keys = settings.managed_keys(harness)
        for report in (
            settings.key_report(tmp_path, self.RELATIVE, harness),
            settings.key_drift(tmp_path, self.RELATIVE, keys),
        ):
            assert [(finding.path, finding.state) for finding in report.findings] == [
                (self.RELATIVE, DriftState.MISSING)
            ]

    def test_an_unparsable_file_is_one_unreadable_finding(
        self, config_path: Path, tmp_path: Path, harness: Dict[str, JsonValue]
    ) -> None:
        config_path.parent.mkdir()
        config_path.write_text("[table\n", encoding="utf-8")
        settings = TomlSettingsFile()
        keys = settings.managed_keys(harness)
        for report in (
            settings.key_report(tmp_path, self.RELATIVE, harness),
            settings.key_drift(tmp_path, self.RELATIVE, keys),
        ):
            assert [(finding.path, finding.state) for finding in report.findings] == [
                (self.RELATIVE, DriftState.UNREADABLE)
            ]
            assert report.findings[0].detail
