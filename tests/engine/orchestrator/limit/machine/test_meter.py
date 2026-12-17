from __future__ import annotations

from typing import Callable, List, Tuple, Union, cast

import pytest

from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading


def _memory_ok() -> Tuple[int, int]:
    return (4_000, 16_000)


def _cpu_ok() -> float:
    return 42


def _raise_os_error() -> float:
    raise OSError("no counter")


def _raise_runtime_error() -> float:
    raise RuntimeError("no sample")


def _raise_memory_os_error() -> Tuple[int, int]:
    raise OSError("no memory")


class TestMachineMeter:
    def test_read_gives_the_reader_figures_and_a_float_cpu(self) -> None:
        reading = MachineMeter(cpu_reader=_cpu_ok, memory_reader=_memory_ok).read()

        assert isinstance(reading, MachineReading)
        assert reading.cpu_percent == 42.0
        assert isinstance(reading.cpu_percent, float)
        assert reading.memory_used_bytes == 4_000
        assert reading.memory_total_bytes == 16_000

    @pytest.mark.parametrize("reader", [_raise_os_error, _raise_runtime_error])
    def test_a_failing_cpu_reader_gives_no_cpu_but_still_reads_the_memory(self, reader: Callable[[], float]) -> None:
        reading = MachineMeter(cpu_reader=reader, memory_reader=_memory_ok).read()

        assert reading.cpu_percent is None
        assert reading.memory_used_bytes == 4_000
        assert reading.memory_total_bytes == 16_000

    def test_a_failing_memory_reader_gives_no_memory_but_still_reads_the_cpu(self) -> None:
        reading = MachineMeter(cpu_reader=_cpu_ok, memory_reader=_raise_memory_os_error).read()

        assert reading.cpu_percent == 42.0
        assert reading.memory_used_bytes is None
        assert reading.memory_total_bytes is None

    @pytest.mark.parametrize("value", [150.0, -1.0, True, "62"])
    def test_a_wrong_cpu_figure_becomes_not_known(self, value: Union[float, bool, str]) -> None:
        meter = MachineMeter(cpu_reader=cast(Callable[[], float], lambda: value), memory_reader=_memory_ok)

        assert meter.read_cpu_percent() is None
        assert meter.read().cpu_percent is None

    @pytest.mark.parametrize(
        "pair",
        [(20, 10), (0, 0), (5, 0), (True, 10), (1, True), (-1, 10), (1.5, 10), "ab", None],
    )
    def test_a_wrong_memory_figure_becomes_not_known(
        self, pair: Union[Tuple[Union[int, float], Union[int, float]], str, None]
    ) -> None:
        meter = MachineMeter(cpu_reader=_cpu_ok, memory_reader=cast(Callable[[], Tuple[int, int]], lambda: pair))

        assert meter.read_memory() == (None, None)
        reading = meter.read()
        assert reading.memory_used_bytes is None
        assert reading.memory_total_bytes is None

    def test_a_wrong_figure_is_logged_as_a_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level("WARNING"):
            MachineMeter(cpu_reader=_raise_os_error, memory_reader=_memory_ok).read()

        warnings: List[str] = [record.getMessage() for record in caplog.records if record.levelname == "WARNING"]
        assert any("OSError" in message for message in warnings)

    def test_the_default_meter_reads_the_real_machine_within_range(self) -> None:
        reading = MachineMeter().read()

        if reading.cpu_percent is not None:
            assert 0 <= reading.cpu_percent <= 100
        used, total = reading.memory_used_bytes, reading.memory_total_bytes
        assert (used is None) == (total is None)
        if used is not None and total is not None:
            assert total > 0
            assert 0 <= used <= total
