from __future__ import annotations

# Standard library imports
from logging import getLogger

# First-party imports
from hscaffold.module.qa.runner.doctor.probe.factory.factory import ProxyProbeFactory
from hscaffold.module.qa.runner.doctor.probe.probe import ProxyProbe


class TestProxyProbeFactory:
    def test_create_gives_a_probe_not_yet_run_carrying_the_arguments(self) -> None:
        factory = ProxyProbeFactory("127.0.0.1", 3128, "example.org", 443, 2.5)

        probe = factory.create()

        assert isinstance(probe, ProxyProbe)
        assert probe.proxy_host == "127.0.0.1"
        assert probe.proxy_port == 3128
        assert probe.host == "example.org"
        assert probe.port == 443
        assert probe.timeout_s == 2.5
        assert probe.status == 0
        assert probe.writer is None

    def test_create_gives_a_new_probe_each_time(self) -> None:
        factory = ProxyProbeFactory("127.0.0.1", 3128, "example.org", 443, 2.5)

        assert factory.create() is not factory.create()

    def test_the_probe_logs_under_its_own_logger(self) -> None:
        logger = getLogger("factory-of-the-test")
        factory = ProxyProbeFactory("127.0.0.1", 3128, "example.org", 443, 2.5, logger=logger)

        assert factory.create().logger is not logger
