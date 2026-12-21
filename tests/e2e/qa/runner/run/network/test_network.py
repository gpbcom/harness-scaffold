from __future__ import annotations

import ipaddress
import json
import socket
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.module.qa.runner.enums import RunStatus
from hscaffold.module.qa.runner.exception import SEQaRunnerEgressFailed
from tests.e2e.qa.runner.run.helpers import a_run, execute, run_folder


class TestRunNetwork:
    def _calls(self, log: Path) -> List[List[str]]:
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def _local_address(self) -> Optional[str]:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            try:
                probe.connect(("192.0.2.1", 9))
                address = str(probe.getsockname()[0])
            except OSError:
                return None
        return None if ipaddress.ip_address(address).is_loopback else address

    def test_the_network_is_created_internal_used_by_the_container_then_removed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        log = tmp_path / "calls.log"
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_LOG", str(log))
        run = execute(a_run(tmp_path))
        assert run.record is not None
        calls = self._calls(log)
        name = f"hscaffold-qa-{run.record.run_id}"
        created = calls[0]
        assert created[:3] == ["network", "create", "--internal"]
        assert created[3] == name
        container = next(call for call in calls if call[:1] == ["run"])
        assert container[container.index("--network") + 1] == name
        assert calls[-1] == ["network", "rm", name]

    def test_the_container_reaches_the_proxy_on_the_gateway_of_the_network(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        address = self._local_address()
        if address is None:
            pytest.skip("The machine has no non-loopback IPv4 address to listen on.")
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_GATEWAY", address)
        run = execute(a_run(tmp_path))
        assert run.record is not None
        arguments: List[str] = json.loads(
            (run_folder(tmp_path, run.record) / "output" / "arguments.json").read_text(encoding="utf-8")
        )
        proxies = [arguments[index + 1] for index, value in enumerate(arguments) if value == "--env"]
        assert proxies
        for proxy in proxies:
            host = proxy.split("=", 1)[1].removeprefix("http://").rsplit(":", 1)[0]
            assert host == address
            assert not ipaddress.ip_address(host).is_loopback

    def test_a_network_that_cannot_be_created_aborts_the_run_and_it_can_start_again(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_NETWORK_EXIT", "1")
        failed = a_run(tmp_path)
        with pytest.raises(SEQaRunnerEgressFailed):
            execute(failed)
        assert failed.record is not None
        assert failed.record.status is RunStatus.ABORTED_ENV
        assert failed.record.failure
        monkeypatch.delenv("HSCAFFOLD_STAND_IN_NETWORK_EXIT")
        again = execute(a_run(tmp_path))
        assert again.duplicate is False
        assert again.record is not None
        assert (again.record.attempt, again.record.status) == (2, RunStatus.COMPLETED)
