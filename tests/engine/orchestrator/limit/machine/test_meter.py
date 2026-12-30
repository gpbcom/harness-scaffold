from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Callable, List, Tuple, Union, cast

import psutil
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


def _volume_ok(folder: Path) -> Tuple[int, int, int, int]:
    return (500, 1_000, 2_000, 8_000)


def _raise_volume_os_error(folder: Path) -> Tuple[int, int, int, int]:
    raise OSError("no volume")


def _raise_volume_not_implemented(folder: Path) -> Tuple[int, int, int, int]:
    raise NotImplementedError("no statvfs")


def _raise_volume_runtime_error(folder: Path) -> Tuple[int, int, int, int]:
    raise RuntimeError("no volume")


def _raise_volume_value_error(folder: Path) -> Tuple[int, int, int, int]:
    raise ValueError("no volume")


def _raise_volume_type_error(folder: Path) -> Tuple[int, int, int, int]:
    raise TypeError("no volume")


def _raise_volume_psutil_error(folder: Path) -> Tuple[int, int, int, int]:
    raise psutil.Error()


_NO_VOLUME = (None, None, None, None)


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

    def test_read_gives_the_figures_of_the_temporary_folder_volume(self, tmp_path: Path) -> None:
        meter = MachineMeter(cpu_reader=_cpu_ok, memory_reader=_memory_ok, volume_reader=_volume_ok)

        reading = meter.read()

        assert reading.temp_free_inodes == 500
        assert reading.temp_total_inodes == 1_000
        assert reading.temp_free_bytes == 2_000
        assert reading.temp_total_bytes == 8_000

    @pytest.mark.parametrize(
        "reader",
        [
            _raise_volume_os_error,
            _raise_volume_not_implemented,
            _raise_volume_runtime_error,
            _raise_volume_value_error,
            _raise_volume_type_error,
            _raise_volume_psutil_error,
        ],
    )
    def test_a_failing_volume_reader_gives_no_volume_but_still_reads_the_cpu_and_memory(
        self, reader: Callable[[Path], Tuple[int, int, int, int]], tmp_path: Path
    ) -> None:
        meter = MachineMeter(cpu_reader=_cpu_ok, memory_reader=_memory_ok, volume_reader=reader, temp_folder=tmp_path)

        reading = meter.read()

        assert meter.read_volume() == _NO_VOLUME
        assert reading.temp_free_inodes is None
        assert reading.temp_total_inodes is None
        assert reading.temp_free_bytes is None
        assert reading.temp_total_bytes is None
        assert reading.cpu_percent == 42.0
        assert reading.memory_used_bytes == 4_000
        assert reading.memory_total_bytes == 16_000

    def test_a_failing_volume_reader_is_logged_as_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        meter = MachineMeter(volume_reader=_raise_volume_os_error, temp_folder=tmp_path)

        with caplog.at_level("DEBUG"):
            meter.read_volume()

        warnings: List[str] = [record.getMessage() for record in caplog.records if record.levelname == "WARNING"]
        assert any("OSError" in message for message in warnings)

    def test_a_system_without_statvfs_is_no_warning(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        meter = MachineMeter(volume_reader=_raise_volume_not_implemented, temp_folder=tmp_path)

        with caplog.at_level("DEBUG"):
            meter.read_volume()

        levels: List[str] = [record.levelname for record in caplog.records]
        assert "DEBUG" in levels
        assert "WARNING" not in levels

    @pytest.mark.parametrize(
        "figures",
        [
            (1, 10, 100),
            (True, 10, 100, 1000),
            (1, 10, 100, "1000"),
            (1.5, 10, 100, 1000),
            [1, 10, 100, 1000],
            "abcd",
            None,
        ],
    )
    def test_a_wrong_volume_figure_becomes_not_known(
        self,
        figures: Union[Tuple[Union[int, float, str], ...], List[int], str, None],
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        reader = cast(Callable[[Path], Tuple[int, int, int, int]], lambda folder: figures)
        meter = MachineMeter(volume_reader=reader, temp_folder=tmp_path)

        with caplog.at_level("WARNING"):
            volume = meter.read_volume()

        assert volume == _NO_VOLUME
        assert any(record.levelname == "WARNING" for record in caplog.records)

    @pytest.mark.parametrize(
        ("figures", "expected"),
        [
            ((0, 0, 100, 1000), (None, None, 100, 1000)),
            ((11, 10, 100, 1000), (None, None, 100, 1000)),
            ((-1, 10, 100, 1000), (None, None, 100, 1000)),
            ((1, 10, 0, 0), (1, 10, None, None)),
            ((1, 10, 1001, 1000), (1, 10, None, None)),
            ((1, 10, -1, 1000), (1, 10, None, None)),
        ],
    )
    def test_each_pair_of_volume_figures_is_judged_alone(
        self,
        figures: Tuple[int, int, int, int],
        expected: Tuple[Union[int, None], Union[int, None], Union[int, None], Union[int, None]],
        tmp_path: Path,
    ) -> None:
        meter = MachineMeter(
            cpu_reader=_cpu_ok, memory_reader=_memory_ok, volume_reader=lambda folder: figures, temp_folder=tmp_path
        )

        reading = meter.read()

        assert meter.read_volume() == expected
        assert (
            reading.temp_free_inodes,
            reading.temp_total_inodes,
            reading.temp_free_bytes,
            reading.temp_total_bytes,
        ) == expected

    def test_a_temporary_folder_not_made_yet_is_read_through_its_closest_parent(self, tmp_path: Path) -> None:
        folders: List[Path] = []

        def record(folder: Path) -> Tuple[int, int, int, int]:
            folders.append(folder)
            return _volume_ok(folder)

        temp_folder = tmp_path / "run" / "temp"
        meter = MachineMeter(volume_reader=record, temp_folder=temp_folder)

        meter.read_volume()

        assert folders == [tmp_path]
        assert meter.temp_folder == temp_folder
        assert not temp_folder.exists()

    def test_an_existing_temporary_folder_is_read_itself(self, tmp_path: Path) -> None:
        folders: List[Path] = []

        def record(folder: Path) -> Tuple[int, int, int, int]:
            folders.append(folder)
            return _volume_ok(folder)

        MachineMeter(volume_reader=record, temp_folder=tmp_path).read_volume()

        assert folders == [tmp_path]

    def test_the_default_temporary_folder_is_the_system_one(self) -> None:
        assert MachineMeter().temp_folder == Path(tempfile.gettempdir())

    def test_the_default_volume_reader_reads_the_real_volume(self, tmp_path: Path) -> None:
        volume = MachineMeter(temp_folder=tmp_path).read_volume()

        if not hasattr(os, "statvfs"):
            assert volume == _NO_VOLUME
            return
        free_inodes, total_inodes, free_bytes, total_bytes = volume
        assert isinstance(free_inodes, int)
        assert isinstance(total_inodes, int)
        assert isinstance(free_bytes, int)
        assert isinstance(total_bytes, int)
        assert 0 <= free_inodes <= total_inodes
        assert 0 <= free_bytes <= total_bytes
