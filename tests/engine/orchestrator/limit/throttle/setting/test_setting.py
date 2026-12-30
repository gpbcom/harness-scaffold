from __future__ import annotations

import logging
from pathlib import Path
from typing import ClassVar

import pytest

from hscaffold.engine.orchestrator.limit.throttle.setting.setting import ThrottleSettingsReader
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig


class TestThrottleSettingsReader:
    PLAIN: ClassVar[str] = (
        "project:\n"
        "  name: acme-api\n"
        "  description: Billing API for Acme\n"
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "  main-branch: main\n"
        "  development-branch: develop\n"
        "project-management:\n"
        "  tool: jira\n"
        "  site: https://acme.atlassian.net\n"
        "  project: PRJ\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
    )
    THROTTLED: ClassVar[str] = PLAIN + "orchestrator:\n  throttle:\n    max-running: 3\n    max-starts-per-minute: 4\n"

    def a_file(self, folder: Path, content: bytes) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "harness.yaml").write_bytes(content)

    def expected(self) -> OrchestratorThrottleConfig:
        return OrchestratorThrottleConfig.model_validate({"max-running": 3, "max-starts-per-minute": 4})

    def test_a_folder_with_no_harness_yaml_gives_none(self, tmp_path: Path) -> None:
        assert ThrottleSettingsReader().read(tmp_path) is None

    @pytest.mark.parametrize(
        "text",
        [
            pytest.param(PLAIN, id="no-orchestrator"),
            pytest.param(PLAIN + "orchestrator:\n  max-agents: 2\n", id="no-throttle"),
        ],
    )
    def test_a_harness_yaml_without_the_section_gives_none(self, tmp_path: Path, text: str) -> None:
        self.a_file(tmp_path, text.encode("utf-8"))
        assert ThrottleSettingsReader().read(tmp_path) is None

    def test_a_harness_yaml_with_the_section_gives_it(self, tmp_path: Path) -> None:
        self.a_file(tmp_path, self.THROTTLED.encode("utf-8"))
        assert ThrottleSettingsReader().read(tmp_path) == self.expected()

    def test_a_sub_folder_finds_the_harness_yaml_of_a_parent(self, tmp_path: Path) -> None:
        self.a_file(tmp_path, self.THROTTLED.encode("utf-8"))
        folder = tmp_path / "src" / "package"
        folder.mkdir(parents=True)

        assert ThrottleSettingsReader().read(folder) == self.expected()

    def test_the_nearest_harness_yaml_wins_over_one_further_up(self, tmp_path: Path) -> None:
        self.a_file(tmp_path, self.THROTTLED.encode("utf-8"))
        self.a_file(tmp_path / "inner", self.PLAIN.encode("utf-8"))

        assert ThrottleSettingsReader().read(tmp_path / "inner") is None

    @pytest.mark.parametrize(
        "content",
        [
            pytest.param(b"project: [unclosed\n  name: x\n", id="unparsable"),
            pytest.param(b"project: \xff\xfe\n", id="not-utf-8"),
            pytest.param(b"", id="empty"),
            pytest.param((PLAIN + "orchestrator:\n  throttle:\n    max-running: -1\n").encode("utf-8"), id="invalid"),
        ],
    )
    def test_an_unusable_harness_yaml_gives_none_and_warns(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, content: bytes
    ) -> None:
        self.a_file(tmp_path, content)

        with caplog.at_level(logging.WARNING):
            read = ThrottleSettingsReader().read(tmp_path)

        assert read is None
        assert [record for record in caplog.records if record.levelno == logging.WARNING]
