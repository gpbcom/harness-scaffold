from __future__ import annotations

import asyncio
import json
import logging
import socket
import sys
from pathlib import Path
from typing import Iterator, List

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.runner.canary.canary import Canary
from hscaffold.module.qa.runner.doctor.doctor import QaDoctor
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection
from tests.e2e.qa.runner.egress.stand_in_server import StandInServer


class TestQaDoctor:
    @pytest.fixture
    def server(self) -> Iterator[StandInServer]:
        server = StandInServer()
        server.start()
        yield server
        server.stop()

    def _project(self, tmp_path: Path, specs: bool = True) -> Path:
        project = tmp_path / "project"
        project.mkdir()
        if specs:
            page = project / "docs" / "specs" / "02-functional" / "f01-orders"
            page.mkdir(parents=True)
            (page / "uc-f1-01-place-an-order.md").write_text("# UC-F1-01 Place an order\n", encoding="utf-8")
        return project

    def _allowlist(self, tmp_path: Path, *lines: str) -> Path:
        path = tmp_path / "egress-allowlist.txt"
        path.write_text("\n".join(["# the doctor's allowlist", *lines]) + "\n", encoding="utf-8")
        return path

    def _run(self, project: Path, allowlist: Path, search_path: str = "") -> ExitCode:
        return asyncio.run(QaDoctor(project, allowlist, search_path=search_path).doctor())

    def test_an_allowed_host_reachable_and_another_refused_succeeds(
        self, tmp_path: Path, server: StandInServer
    ) -> None:
        project = self._project(tmp_path)
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        assert self._run(project, allowlist) == ExitCode.SUCCESS

    def test_the_refused_host_is_in_the_warning_log(
        self, tmp_path: Path, server: StandInServer, caplog: pytest.LogCaptureFixture
    ) -> None:
        project = self._project(tmp_path)
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        refused = RunnerSettingsSection().read().refused_host
        with caplog.at_level(logging.WARNING):
            self._run(project, allowlist)
        warnings = [record.getMessage() for record in caplog.records if record.levelno >= logging.WARNING]
        assert any(refused in message for message in warnings)

    def test_the_canary_is_gone_from_the_project_afterwards(self, tmp_path: Path, server: StandInServer) -> None:
        project = self._project(tmp_path)
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        self._run(project, allowlist)
        assert not (project / Canary.FILE_NAME).exists()
        assert not list(project.rglob(Canary.FILE_NAME))

    def test_an_allowlist_with_only_a_closed_port_fails(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        # The port stays bound, never listening, until the doctor is done: no other test can take it meanwhile.
        with socket.socket() as held:
            held.bind(("127.0.0.1", 0))
            allowlist = self._allowlist(tmp_path, f"127.0.0.1:{int(held.getsockname()[1])}")
            assert self._run(project, allowlist) == ExitCode.FAILURE

    def test_an_empty_allowlist_fails(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        allowlist = self._allowlist(tmp_path)
        assert self._run(project, allowlist) == ExitCode.FAILURE

    def test_a_source_code_file_in_the_specifications_fails(self, tmp_path: Path, server: StandInServer) -> None:
        project = self._project(tmp_path)
        (project / "docs" / "specs" / "leak.py").write_text("print('code')\n", encoding="utf-8")
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        assert self._run(project, allowlist) == ExitCode.FAILURE
        assert not (project / Canary.FILE_NAME).exists()

    def test_a_project_without_specifications_fails(self, tmp_path: Path, server: StandInServer) -> None:
        project = self._project(tmp_path, specs=False)
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        assert self._run(project, allowlist) == ExitCode.FAILURE
        assert not (project / Canary.FILE_NAME).exists()

    def test_a_missing_container_runtime_is_a_warning_and_keeps_success(
        self, tmp_path: Path, server: StandInServer
    ) -> None:
        project = self._project(tmp_path)
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        empty = tmp_path / "empty"
        empty.mkdir()
        assert self._run(project, allowlist, search_path=str(empty)) == ExitCode.SUCCESS

    def _with_runtime(self, project: Path, allowlist: Path) -> ExitCode:
        stand_in = Path(__file__).resolve().parents[1] / "stand_in_runtime.py"
        doctor = QaDoctor(project, allowlist, runtime=[sys.executable, str(stand_in)])
        return asyncio.run(doctor.doctor())

    def test_with_a_runtime_the_proxy_path_goes_through_an_internal_network_that_is_removed(
        self, tmp_path: Path, server: StandInServer, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        log = tmp_path / "calls.log"
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_LOG", str(log))
        project = self._project(tmp_path)
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        assert self._with_runtime(project, allowlist) == ExitCode.SUCCESS
        calls: List[List[str]] = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        assert calls[0][:3] == ["network", "create", "--internal"]
        assert calls[-1] == ["network", "rm", calls[0][3]]

    def test_a_runtime_whose_network_cannot_be_created_fails(
        self, tmp_path: Path, server: StandInServer, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_NETWORK_EXIT", "1")
        project = self._project(tmp_path)
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        assert self._with_runtime(project, allowlist) == ExitCode.FAILURE
