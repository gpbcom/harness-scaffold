from __future__ import annotations

import platform
from pathlib import Path
from typing import Dict

import pytest

from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.module.telemetry.telemetry import Telemetry
from tests.telemetry.collector.server import StandInCollector
from tests.telemetry.run.session import CommandSession


class TestContent:
    FIELDS = {"command", "outcome", "version", "system"}
    FAMILIES: Dict[str, str] = {"Linux": "linux", "Darwin": "macos", "Windows": "windows"}
    PLANTED_FOLDER = "zq-planted-folder"
    PLANTED_NAME = "zq-planted-name"
    PLANTED_DESCRIPTION = "zq planted description"
    PLANTED_FILE = "zq-planted-file"
    PLANTED_ARGUMENT = "/home/zq-planted-someone/zq-planted-argument"
    PLANTED_USER = "zq-planted-user"

    @pytest.fixture
    def planted(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, collector: StandInCollector) -> CommandSession:
        session = CommandSession(
            tmp_path,
            monkeypatch,
            project_name=self.PLANTED_FOLDER,
            user_name=self.PLANTED_USER,
            variables={"USER": self.PLANTED_USER, "USERNAME": self.PLANTED_USER, "LOGNAME": self.PLANTED_USER},
        )
        session.write_harness(name=self.PLANTED_NAME, description=self.PLANTED_DESCRIPTION)
        session.write(f"docs/specs/{self.PLANTED_FILE}.md", f"# {self.PLANTED_FILE}\n")
        session.write(f"{self.PLANTED_FILE}.py", f"SECRET = '{self.PLANTED_FILE}'\n")
        session.run(["telemetry", "on"], answers=["y"])
        session.variables[Telemetry.COLLECTOR_VARIABLE] = collector.address
        return session

    def _three_commands(self, planted: CommandSession) -> None:
        assert planted.run(["doctor", "--help"])[0] == 0
        assert planted.run(["spec", "check", "--folder", self.PLANTED_ARGUMENT])[0] == 2
        assert planted.run(["spec", "check"])[0] == 1
        planted.run(["doctor", "--help"])

    def test_the_body_holds_exactly_the_four_keys_with_the_expected_values(
        self, planted: CommandSession, collector: StandInCollector
    ) -> None:
        self._three_commands(planted)
        events = collector.events()
        assert [(event["command"], event["outcome"]) for event in events] == [
            ("doctor", "ok"),
            ("spec", "refused"),
            ("spec", "failed"),
        ]
        for event in events:
            assert set(event) == self.FIELDS
            assert event["version"] == PackageVersion().read()
            assert event["system"] == self.FAMILIES.get(platform.system(), "other")

    def test_a_request_is_a_post_with_a_json_body(self, planted: CommandSession, collector: StandInCollector) -> None:
        self._three_commands(planted)
        assert collector.requests
        for method, headers, _body in collector.requests:
            assert method == "POST"
            assert headers["Content-Type"] == "application/json"
            assert headers["User-Agent"] == "hscaffold"

    @pytest.mark.parametrize(
        "secret",
        [PLANTED_FOLDER, PLANTED_NAME, PLANTED_DESCRIPTION, PLANTED_FILE, PLANTED_ARGUMENT, PLANTED_USER, "zq-planted"],
    )
    def test_no_planted_text_is_in_the_body_or_the_headers(
        self, secret: str, planted: CommandSession, collector: StandInCollector
    ) -> None:
        self._three_commands(planted)
        assert collector.requests
        assert secret not in collector.text()

    def test_no_path_of_the_machine_is_in_the_body_or_the_headers(
        self, planted: CommandSession, collector: StandInCollector
    ) -> None:
        self._three_commands(planted)
        text = collector.text()
        for path in (planted.project, planted.home, planted.project.parent):
            assert str(path) not in text
        assert "/" not in "".join(value for event in collector.events() for value in event.values()), (
            "An event value holds a slash."
        )
