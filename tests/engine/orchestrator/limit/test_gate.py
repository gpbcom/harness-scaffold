from __future__ import annotations

# Standard library imports
from logging import INFO
from pathlib import Path
from typing import Callable, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig

TOTAL_BYTES = 1000
TOTAL_INODES = 1000


def a_volume(inodes_percent: float = 50.0, bytes_percent: float = 50.0) -> Callable[[Path], Tuple[int, int, int, int]]:
    free_inodes = int(inodes_percent * TOTAL_INODES / 100)
    free_bytes = int(bytes_percent * TOTAL_BYTES / 100)
    return lambda folder: (free_inodes, TOTAL_INODES, free_bytes, TOTAL_BYTES)


def a_gate(
    cpu: float = 10.0,
    memory_percent: float = 10.0,
    config: Optional[OrchestratorConfig] = None,
    inodes_percent: float = 50.0,
    bytes_percent: float = 50.0,
) -> LimitGate:
    used = int(memory_percent * TOTAL_BYTES / 100)
    meter = MachineMeter(
        cpu_reader=lambda: cpu,
        memory_reader=lambda: (used, TOTAL_BYTES),
        volume_reader=a_volume(inodes_percent, bytes_percent),
    )
    return LimitGate(meter, config)


def failing_cpu() -> float:
    raise OSError("no cpu figure")


def failing_memory() -> Tuple[int, int]:
    raise OSError("no memory figure")


def failing_volume(folder: Path) -> Tuple[int, int, int, int]:
    raise OSError("no volume figure")


def unsupported_volume(folder: Path) -> Tuple[int, int, int, int]:
    raise NotImplementedError("no inode figure on this system")


class TestLimitGate:
    @pytest.mark.parametrize(
        ("ready", "running", "expected"),
        [(10, 0, 8), (10, 5, 3), (10, 8, 0), (10, 10, 0), (2, 0, 2), (0, 0, 0)],
    )
    def test_startable_fills_the_free_slots_up_to_max_agents(self, ready: int, running: int, expected: int) -> None:
        assert a_gate().startable(ready, running) == expected

    def test_the_default_config_allows_eight_agents(self) -> None:
        assert a_gate().config.max_agents == 8

    def test_max_agents_set_by_its_kebab_case_key_is_honoured(self) -> None:
        config = OrchestratorConfig.model_validate({"max-agents": 3})
        assert a_gate(config=config).startable(10, 0) == 3

    def test_the_gate_stores_a_default_config_when_none_is_given(self) -> None:
        meter = MachineMeter(cpu_reader=lambda: 1.0, memory_reader=lambda: (1, TOTAL_BYTES), volume_reader=a_volume())
        assert LimitGate(meter).config.max_agents == 8

    def test_memory_over_the_limit_starts_nothing(self) -> None:
        gate = a_gate(memory_percent=90.0)
        assert gate.over_machine_limit() is True
        assert gate.startable(10, 0) == 0
        assert gate.may_start(0) is False

    def test_starts_resume_once_the_memory_drops_below_the_limit(self) -> None:
        figures: List[int] = [900, 500]

        def memory() -> Tuple[int, int]:
            return figures[0], TOTAL_BYTES

        gate = LimitGate(MachineMeter(cpu_reader=lambda: 10.0, memory_reader=memory, volume_reader=a_volume()))
        assert gate.startable(10, 0) == 0
        figures.pop(0)
        assert gate.startable(10, 0) == 8
        assert gate.may_start(0) is True

    @pytest.mark.parametrize(("cpu", "expected"), [(84.9, 8), (85.0, 0), (99.0, 0)])
    def test_the_cpu_limit_is_reached_at_equality(self, cpu: float, expected: int) -> None:
        assert a_gate(cpu=cpu).startable(10, 0) == expected

    @pytest.mark.parametrize(("memory", "expected"), [(79.0, 8), (80.0, 0), (95.0, 0)])
    def test_the_memory_limit_is_reached_at_equality(self, memory: float, expected: int) -> None:
        assert a_gate(memory_percent=memory).startable(10, 0) == expected

    @pytest.mark.parametrize("running", [0, 3, 8, 12])
    def test_over_a_limit_startable_is_zero_and_never_negative(self, running: int) -> None:
        assert a_gate(cpu=99.0).startable(10, running) == 0

    def test_running_agents_above_max_agents_never_give_a_negative_count(self) -> None:
        assert a_gate().startable(10, 12) == 0

    @pytest.mark.parametrize("name", ["stop", "kill", "terminate"])
    def test_the_gate_has_no_method_that_stops_an_agent(self, name: str) -> None:
        assert not hasattr(LimitGate, name)
        assert not any(name in attribute.lower() for attribute in dir(LimitGate) if not attribute.startswith("__"))

    @pytest.mark.parametrize(
        ("cpu_reader", "memory_reader"),
        [
            (failing_cpu, lambda: (100, TOTAL_BYTES)),
            (lambda: 10.0, failing_memory),
            (failing_cpu, failing_memory),
        ],
    )
    def test_a_figure_that_cannot_be_read_does_not_block_starts(
        self, cpu_reader: Callable[[], float], memory_reader: Callable[[], Tuple[int, int]]
    ) -> None:
        gate = LimitGate(MachineMeter(cpu_reader=cpu_reader, memory_reader=memory_reader, volume_reader=a_volume()))
        assert gate.over_machine_limit() is False
        assert gate.startable(10, 0) == 8

    @pytest.mark.parametrize("running", [0, 4, 7, 8, 9])
    @pytest.mark.parametrize("cpu", [10.0, 95.0])
    def test_may_start_agrees_with_startable_of_one(self, running: int, cpu: float) -> None:
        gate = a_gate(cpu=cpu)
        assert gate.may_start(running) == (gate.startable(1, running) == 1)

    @pytest.mark.parametrize(("inodes", "space"), [(5.0, 50.0), (50.0, 5.0), (5.0, 5.0), (9.9, 50.0), (50.0, 9.9)])
    def test_a_nearly_full_temporary_volume_starts_nothing(self, inodes: float, space: float) -> None:
        gate = a_gate(inodes_percent=inodes, bytes_percent=space)
        assert gate.over_machine_limit() is True
        assert gate.startable(10, 0) == 0
        assert gate.may_start(0) is False

    @pytest.mark.parametrize(("inodes", "space"), [(10.0, 50.0), (50.0, 10.0), (10.0, 10.0), (10.1, 10.1)])
    def test_a_temporary_volume_at_or_above_the_threshold_holds_nothing(self, inodes: float, space: float) -> None:
        gate = a_gate(inodes_percent=inodes, bytes_percent=space)
        assert gate.over_machine_limit() is False
        assert gate.startable(10, 0) == 8
        assert gate.may_start(0) is True

    @pytest.mark.parametrize("volume_reader", [failing_volume, unsupported_volume])
    @pytest.mark.parametrize(("cpu", "memory", "expected"), [(10.0, 100, 8), (99.0, 100, 0), (10.0, 900, 0)])
    def test_a_volume_that_cannot_be_read_leaves_only_the_cpu_and_memory_limits(
        self,
        volume_reader: Callable[[Path], Tuple[int, int, int, int]],
        cpu: float,
        memory: int,
        expected: int,
    ) -> None:
        meter = MachineMeter(
            cpu_reader=lambda: cpu, memory_reader=lambda: (memory, TOTAL_BYTES), volume_reader=volume_reader
        )
        gate = LimitGate(meter)
        assert gate.over_machine_limit() is (expected == 0)
        assert gate.startable(10, 0) == expected

    @pytest.mark.parametrize(("inodes", "space"), [(5.0, 50.0), (50.0, 5.0)])
    def test_starts_resume_once_the_temporary_volume_has_room_again(self, inodes: float, space: float) -> None:
        readers = [a_volume(inodes, space), a_volume()]

        def volume(folder: Path) -> Tuple[int, int, int, int]:
            return readers[0](folder)

        meter = MachineMeter(cpu_reader=lambda: 10.0, memory_reader=lambda: (100, TOTAL_BYTES), volume_reader=volume)
        gate = LimitGate(meter)
        assert gate.startable(10, 0) == 0
        readers.pop(0)
        assert gate.startable(10, 0) == 8
        assert gate.may_start(0) is True

    @pytest.mark.parametrize(
        ("inodes", "space", "message"),
        [
            (5.0, 50.0, "Free inodes of the temporary folder's volume at 5.0 percent are below 10.0 percent"),
            (50.0, 5.0, "Free space of the temporary folder's volume at 5.0 percent is below 10.0 percent"),
        ],
    )
    def test_a_hold_for_the_temporary_volume_is_logged_with_its_figure_and_threshold(
        self, caplog: pytest.LogCaptureFixture, inodes: float, space: float, message: str
    ) -> None:
        gate = a_gate(inodes_percent=inodes, bytes_percent=space)
        with caplog.at_level(INFO):
            gate.over_machine_limit()
        held = [record.getMessage() for record in caplog.records if record.levelno == INFO]
        assert [text for text in held if "temporary folder" in text] == [f"{message}, so no agent starts."]

    def test_the_gate_offers_no_public_method_but_the_three_that_decide_starts(self) -> None:
        public = {name for name in dir(LimitGate) if not name.startswith("_")}
        assert public == {"over_machine_limit", "startable", "may_start"}
