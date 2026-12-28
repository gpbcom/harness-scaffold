from __future__ import annotations

import socket
from pathlib import Path
from typing import Iterator

import pytest
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection
from tests.e2e.qa.runner.egress.stand_in_server import StandInServer

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestQaDoctorCommand:
    @pytest.fixture
    def server(self) -> Iterator[StandInServer]:
        server = StandInServer()
        server.start()
        yield server
        server.stop()

    def _project(self, tmp_path: Path) -> Path:
        project = tmp_path / "project"
        page = project / "docs" / "specs" / "02-functional" / "f01-orders"
        page.mkdir(parents=True)
        (page / "uc-f1-01-place-an-order.md").write_text("# UC-F1-01 Place an order\n", encoding="utf-8")
        return project

    def _allowlist(self, tmp_path: Path, *lines: str) -> Path:
        path = tmp_path / "egress-allowlist.txt"
        path.write_text("\n".join(["# the doctor's allowlist", *lines]) + "\n", encoding="utf-8")
        return path

    def test_doctor_exits_zero_and_names_the_allowed_and_the_refused_host(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, server: StandInServer
    ) -> None:
        project = self._project(tmp_path)
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        monkeypatch.chdir(project)
        monkeypatch.setenv("PATH", str(tmp_path))
        result = CliRunner().invoke(
            HscaffoldCommand().application(),
            ["qa", "doctor", "--allowlist", str(allowlist)],
            prog_name="hscaffold",
            env=ENVIRONMENT,
        )
        assert result.exit_code == 0
        assert "127.0.0.1" in result.output
        assert RunnerSettingsSection().read().refused_host in result.output

    def test_doctor_exits_one_when_the_allowlist_is_closed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path)
        monkeypatch.chdir(project)
        monkeypatch.setenv("PATH", str(tmp_path))
        # The port stays bound, never listening, until the doctor is done: no other test can take it meanwhile.
        with socket.socket() as held:
            held.bind(("127.0.0.1", 0))
            allowlist = self._allowlist(tmp_path, f"127.0.0.1:{int(held.getsockname()[1])}")
            result = CliRunner().invoke(
                HscaffoldCommand().application(),
                ["qa", "doctor", "--allowlist", str(allowlist)],
                prog_name="hscaffold",
                env=ENVIRONMENT,
            )
        assert result.exit_code == 1
