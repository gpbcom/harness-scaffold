from __future__ import annotations

import sys

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.ai.version.factory.factory import ToolVersionProbeFactory
from hscaffold.extension.adapter.ai.version.probe import ToolVersionProbe


class TestToolVersionProbeFactory:
    def test_it_is_a_runnable_factory(self) -> None:
        assert isinstance(ToolVersionProbeFactory(sys.executable, "--version", 30), RunnableFactory)

    def test_create_returns_a_probe_holding_its_inputs(self) -> None:
        probe = ToolVersionProbeFactory(sys.executable, "--version", 12.5).create()
        assert isinstance(probe, ToolVersionProbe)
        assert (probe.executable, probe.option, probe.timeout_s) == (sys.executable, "--version", 12.5)
        assert (probe.version, probe.process) == (None, None)

    def test_create_returns_a_new_instance_each_call(self) -> None:
        factory = ToolVersionProbeFactory(sys.executable, "--version", 30)
        assert factory.create() is not factory.create()
