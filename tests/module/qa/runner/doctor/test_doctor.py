from __future__ import annotations

import asyncio
import inspect
import socket
import sys
from pathlib import Path
from typing import Iterator

import pytest

from hscaffold.module.qa.runner.doctor.doctor import QaDoctor
from hscaffold.module.qa.runner.egress.allowlist.allowlist import EgressAllowlist
from hscaffold.module.qa.runner.egress.proxy.factory.factory import EgressProxyFactory
from hscaffold.module.qa.runner.egress.proxy.proxy import EgressProxy
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection
from tests.e2e.qa.runner.egress.stand_in_server import StandInServer


class TestQaDoctorProbe:
    @pytest.fixture
    def server(self) -> Iterator[StandInServer]:
        server = StandInServer()
        server.start()
        yield server
        server.stop()

    def _source(self) -> str:
        return Path(inspect.getfile(QaDoctor)).read_text(encoding="utf-8")

    def _allowlist(self, tmp_path: Path, *lines: str) -> Path:
        path = tmp_path / "egress-allowlist.txt"
        path.write_text("\n".join(["# the doctor's allowlist", *lines]) + "\n", encoding="utf-8")
        return path

    def _doctor(self, tmp_path: Path, allowlist: Path) -> QaDoctor:
        settings = RunnerSettingsSection().read()
        return QaDoctor(project=tmp_path, allowlist=allowlist, settings=settings, runtime=[sys.executable])

    def _proxy(self, allowlist: Path, port: int = 0) -> EgressProxy:
        return EgressProxyFactory(EgressAllowlist(allowlist), host="127.0.0.1", port=port).create()

    @pytest.mark.parametrize("name", ["open_connection", "wait_for", "import asyncio", "Thread", "subprocess"])
    def test_the_doctor_does_no_network_work_of_its_own(self, name: str) -> None:
        assert name not in self._source()

    def test_the_doctor_builds_its_probe_through_the_factory(self) -> None:
        assert "ProxyProbeFactory" in self._source()

    def test_a_probe_of_a_proxy_on_a_closed_port_gets_no_status(self, tmp_path: Path) -> None:
        allowlist = self._allowlist(tmp_path)
        doctor = self._doctor(tmp_path, allowlist)
        # The port stays bound, never listening, until the probe is done: no other test can take it meanwhile.
        with socket.socket() as held:
            held.bind(("127.0.0.1", 0))
            proxy = self._proxy(allowlist, port=int(held.getsockname()[1]))
            assert asyncio.run(doctor._probe(proxy, "127.0.0.1", doctor.DEFAULT_PORT)) == 0

    def test_a_probe_of_the_refused_host_of_the_settings_gets_403(self, tmp_path: Path) -> None:
        allowlist = self._allowlist(tmp_path)
        doctor = self._doctor(tmp_path, allowlist)
        refused = doctor.settings.refused_host
        status = asyncio.run(self._probe_through(doctor, self._proxy(allowlist), refused, doctor.DEFAULT_PORT))
        assert status == 403

    def test_a_probe_of_an_allowed_listening_host_gets_200(self, tmp_path: Path, server: StandInServer) -> None:
        allowlist = self._allowlist(tmp_path, f"127.0.0.1:{server.port}")
        doctor = self._doctor(tmp_path, allowlist)
        status = asyncio.run(self._probe_through(doctor, self._proxy(allowlist), "127.0.0.1", server.port))
        assert status == 200

    async def _probe_through(self, doctor: QaDoctor, proxy: EgressProxy, host: str, port: int) -> int:
        await proxy.initialize()
        try:
            return await doctor._probe(proxy, host, port)
        finally:
            await proxy.close()
