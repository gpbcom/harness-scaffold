from __future__ import annotations

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.setup.check.machine.probe.factory.factory import MachineProbeFactory
from hscaffold.module.setup.check.machine.probe.probe import MachineProbe


class TestMachineProbeFactory:
    def test_it_is_a_runnable_factory(self) -> None:
        assert isinstance(MachineProbeFactory(["git", "--version"], 10), RunnableFactory)

    def test_create_builds_a_new_probe_with_the_arguments_and_the_timeout_each_time(self) -> None:
        factory = MachineProbeFactory(["git", "--version"], 10)
        first = factory.create()
        second = factory.create()
        assert isinstance(first, MachineProbe)
        assert first is not second
        assert (first.arguments, first.timeout_s) == (["git", "--version"], 10)

    def test_the_arguments_are_copied(self) -> None:
        argv = ["git", "--version"]
        factory = MachineProbeFactory(argv, 10)
        argv.append("--more")
        assert factory.create().arguments == ["git", "--version"]
