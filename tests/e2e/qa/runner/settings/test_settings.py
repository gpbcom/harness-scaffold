from __future__ import annotations

from pathlib import Path
from typing import Final

import pytest

import hscaffold
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.exception import SEQaRunnerSettingsUnreadable
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection

IMAGE_FOLDER: Final = Path(hscaffold.__file__).resolve().parent / "module" / "qa" / "runner" / "image"


def write_config(tmp_path: Path, text: str) -> AppConfigFile:
    path = tmp_path / "app.yaml"
    path.write_text(text, encoding="utf-8")
    return AppConfigFile(path=path)


class TestRunnerSettingsSection:
    def test_the_shipped_section_gives_valid_settings(self) -> None:
        settings = RunnerSettingsSection().read()

        assert isinstance(settings, RunnerSettings)
        assert settings.runtimes[0] == "docker"
        assert settings.user.split(":")[0] not in ("0", "root")
        assert ".py" in settings.code_extensions
        assert "GITHUB_TOKEN" in settings.credential_variables

    def test_a_config_without_the_section_is_refused(self, tmp_path: Path) -> None:
        config = write_config(tmp_path, "other:\n  key: value\n")

        with pytest.raises(SEQaRunnerSettingsUnreadable):
            RunnerSettingsSection(config).read()

    def test_a_config_with_an_invalid_section_is_refused(self, tmp_path: Path) -> None:
        config = write_config(tmp_path, "qa-runner:\n  runtimes: []\n  user: root\n  unknown-key: 1\n")

        with pytest.raises(SEQaRunnerSettingsUnreadable):
            RunnerSettingsSection(config).read()

    def test_a_missing_config_file_is_refused(self, tmp_path: Path) -> None:
        config = AppConfigFile(path=tmp_path / "missing.yaml")

        with pytest.raises(SEQaRunnerSettingsUnreadable):
            RunnerSettingsSection(config).read()

    def test_the_runner_image_runs_as_a_non_root_user(self) -> None:
        dockerfile = IMAGE_FOLDER / "Dockerfile"

        assert dockerfile.is_file()
        users = [
            line.split()[1]
            for line in dockerfile.read_text(encoding="utf-8").splitlines()
            if line.strip().upper().startswith("USER ")
        ]
        assert users
        assert users[-1].split(":")[0] not in ("root", "0")

    def test_the_egress_allowlist_ships_with_comments_only(self) -> None:
        allowlist = IMAGE_FOLDER / "egress-allowlist.txt"

        assert allowlist.is_file()
        for line in allowlist.read_text(encoding="utf-8").splitlines():
            assert not line.strip() or line.strip().startswith("#")
