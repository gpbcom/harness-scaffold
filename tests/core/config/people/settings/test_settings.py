from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, Dict, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.people.settings.exception import (
    SEPersonalSettingsInvalid,
    SEPersonalSettingsUnreadable,
    SEPersonalSettingsUnwritable,
)
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.personal.settings import PersonalSettings


class TestPersonalSettingsFile:
    SECRET: ClassVar[str] = "s3cr3t-value"
    CONTENT: ClassVar[bytes] = b"team:\n  me: ana\n"

    @staticmethod
    def a_snapshot(folder: Path) -> Dict[str, bytes]:
        return {
            str(item.relative_to(folder)): item.read_bytes() for item in sorted(folder.rglob("*")) if item.is_file()
        }

    @staticmethod
    def a_file(home: Path, content: bytes, platform: str = "linux") -> PersonalSettingsFile:
        settings_file = PersonalSettingsFile(home=home, environment={}, platform=platform)
        settings_file.path().parent.mkdir(parents=True, exist_ok=True)
        settings_file.path().write_bytes(content)
        return settings_file

    @pytest.mark.parametrize("platform", ["linux", "freebsd"])
    def test_linux_and_other_systems_use_the_config_folder(self, tmp_path: Path, platform: str) -> None:
        path = PersonalSettingsFile(home=tmp_path, environment={}, platform=platform).path()
        assert path == tmp_path / ".config" / "hscaffold" / "settings.yaml"

    def test_macos_uses_application_support(self, tmp_path: Path) -> None:
        path = PersonalSettingsFile(home=tmp_path, environment={}, platform="darwin").path()
        assert path == tmp_path / "Library" / "Application Support" / "hscaffold" / "settings.yaml"

    def test_windows_uses_appdata_for_the_users_own_home(self, tmp_path: Path) -> None:
        environment = {"APPDATA": str(tmp_path / "roaming")}
        path = PersonalSettingsFile(environment=environment, platform="win32").path()
        assert path == tmp_path / "roaming" / "hscaffold" / "settings.yaml"

    def test_windows_without_appdata_uses_roaming_under_the_home(self, tmp_path: Path) -> None:
        path = PersonalSettingsFile(home=tmp_path, environment={}, platform="win32").path()
        assert path == tmp_path / "AppData" / "Roaming" / "hscaffold" / "settings.yaml"

    def test_windows_with_another_home_ignores_appdata(self, tmp_path: Path) -> None:
        environment = {"APPDATA": str(tmp_path / "roaming")}
        home = tmp_path / "other"
        path = PersonalSettingsFile(home=home, environment=environment, platform="win32").path()
        assert path == home / "AppData" / "Roaming" / "hscaffold" / "settings.yaml"

    @pytest.mark.parametrize("content", [None, b""])
    def test_a_missing_or_empty_file_reads_as_empty_settings_and_writes_nothing(
        self, tmp_path: Path, content: Optional[bytes]
    ) -> None:
        settings_file = PersonalSettingsFile(home=tmp_path, environment={}, platform="linux")
        if content is not None:
            settings_file = self.a_file(tmp_path, content)
        before = self.a_snapshot(tmp_path)
        assert settings_file.read() == PersonalSettings()
        assert self.a_snapshot(tmp_path) == before

    def test_the_recorded_id_is_read_back(self, tmp_path: Path) -> None:
        settings_file = self.a_file(tmp_path, self.CONTENT)
        assert settings_file.read().team.me == "ana"

    def test_record_me_creates_the_folders_and_the_file(self, tmp_path: Path) -> None:
        settings_file = PersonalSettingsFile(home=tmp_path, environment={}, platform="linux")
        assert settings_file.record_me("ana") is True
        assert settings_file.path().read_bytes() == self.CONTENT
        assert settings_file.read().team.me == "ana"

    def test_recording_the_same_id_again_returns_false_and_leaves_the_file_untouched(self, tmp_path: Path) -> None:
        settings_file = PersonalSettingsFile(home=tmp_path, environment={}, platform="linux")
        settings_file.record_me("ana")
        before = self.a_snapshot(tmp_path)
        mtime_ns = settings_file.path().stat().st_mtime_ns
        assert settings_file.record_me("ana") is False
        assert self.a_snapshot(tmp_path) == before
        assert settings_file.path().stat().st_mtime_ns == mtime_ns

    def test_recording_another_id_replaces_the_first(self, tmp_path: Path) -> None:
        settings_file = PersonalSettingsFile(home=tmp_path, environment={}, platform="linux")
        settings_file.record_me("ana")
        assert settings_file.record_me("bob") is True
        assert settings_file.path().read_bytes() == b"team:\n  me: bob\n"

    @pytest.mark.parametrize("platform", ["linux", "darwin", "win32"])
    def test_the_bytes_written_are_the_same_on_every_system(self, tmp_path: Path, platform: str) -> None:
        settings_file = PersonalSettingsFile(home=tmp_path, environment={}, platform=platform)
        settings_file.record_me("ana")
        assert settings_file.path().read_bytes() == self.CONTENT

    @pytest.mark.parametrize(
        "text",
        [
            "colour: red\n",
            "team:\n  colour: red\n",
            "team:\n  approvers:\n    - ana\n",
            "team:\n  me: ana\n  token: s3cr3t-value\n",
            "token: s3cr3t-value\n",
            "team:\n  me: Ana Smith\n",
        ],
    )
    def test_a_file_with_a_bad_key_or_value_is_refused_naming_the_file(self, tmp_path: Path, text: str) -> None:
        settings_file = self.a_file(tmp_path, text.encode("utf-8"))
        with pytest.raises(SEPersonalSettingsInvalid) as error:
            settings_file.read()
        assert str(settings_file.path()) in error.value.cause
        assert self.SECRET not in str(error.value)

    def test_an_invalid_file_exits_with_usage(self, tmp_path: Path) -> None:
        settings_file = self.a_file(tmp_path, b"colour: red\n")
        with pytest.raises(SEPersonalSettingsInvalid) as error:
            settings_file.read()
        assert error.value.exit_code == ExitCode.USAGE

    @pytest.mark.parametrize(
        "content", [b"team: [unclosed\n", b"team:\n  me: ana\n\t- bad\n", b"\xff\xfe\x00team: x\n"]
    )
    def test_text_that_is_no_yaml_or_no_utf8_is_unreadable_naming_the_file(
        self, tmp_path: Path, content: bytes
    ) -> None:
        settings_file = self.a_file(tmp_path, content)
        with pytest.raises(SEPersonalSettingsUnreadable) as error:
            settings_file.read()
        assert str(settings_file.path()) in error.value.cause

    def test_a_folder_that_cannot_be_created_is_unwritable_naming_the_file(self, tmp_path: Path) -> None:
        (tmp_path / ".config").write_bytes(b"a file where a folder should be")
        settings_file = PersonalSettingsFile(home=tmp_path, environment={}, platform="linux")
        with pytest.raises(SEPersonalSettingsUnwritable) as error:
            settings_file.record_me("ana")
        assert str(settings_file.path()) in error.value.cause

    def test_no_value_is_in_a_log_record(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        settings_file = PersonalSettingsFile(home=tmp_path, environment={}, platform="linux")
        settings_file.record_me("marker-person")
        settings_file.read()
        settings_file.record_me("marker-person")
        settings_file.path().write_bytes(f"team:\n  me: ana\n  token: {self.SECRET}\n".encode())
        with pytest.raises(SEPersonalSettingsInvalid):
            settings_file.read()
        messages = [record.getMessage() for record in caplog.records]
        assert not any("marker-person" in message or self.SECRET in message for message in messages)
