from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.exception import (
    SEInvalidMachineReadingException,
    SEMachineReadingInvalidCpuPercent,
    SEMachineReadingInvalidMemoryTotalBytes,
    SEMachineReadingInvalidMemoryUsedBytes,
    SEMachineReadingInvalidTempFreeBytes,
    SEMachineReadingInvalidTempFreeInodes,
    SEMachineReadingInvalidTempTotalBytes,
    SEMachineReadingInvalidTempTotalInodes,
    SEMachineReadingMemoryUsedAboveTotal,
    SEMachineReadingTempFreeBytesAboveTotal,
    SEMachineReadingTempFreeInodesAboveTotal,
)
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading


def valid_data() -> Dict[str, JsonValue]:
    return {
        "cpu_percent": 12.5,
        "memory_used_bytes": 1000,
        "memory_total_bytes": 4000,
        "temp_free_inodes": 250,
        "temp_total_inodes": 1000,
        "temp_free_bytes": 2000,
        "temp_total_bytes": 8000,
    }


class TestMachineReading:
    def test_defaults(self) -> None:
        reading = MachineReading()

        assert reading.cpu_percent is None
        assert reading.memory_used_bytes is None
        assert reading.memory_total_bytes is None
        assert reading.temp_free_inodes is None
        assert reading.temp_total_inodes is None
        assert reading.temp_free_bytes is None
        assert reading.temp_total_bytes is None

    def test_full_valid_construction(self) -> None:
        reading = MachineReading.model_validate(valid_data())

        assert reading.cpu_percent == 12.5
        assert reading.memory_used_bytes == 1000
        assert reading.memory_total_bytes == 4000
        assert reading.temp_free_inodes == 250
        assert reading.temp_total_inodes == 1000
        assert reading.temp_free_bytes == 2000
        assert reading.temp_total_bytes == 8000

    def test_none_becomes_the_default(self) -> None:
        reading = MachineReading.model_validate({field: None for field in valid_data()})

        assert reading == MachineReading()

    def test_every_figure_none_is_valid_when_nothing_could_be_read(self) -> None:
        reading = MachineReading(cpu_percent=None, memory_used_bytes=None, memory_total_bytes=None)

        assert reading.memory_percent() is None

    def test_an_int_cpu_percent_is_kept_as_a_float(self) -> None:
        reading = MachineReading(cpu_percent=50)

        assert isinstance(reading.cpu_percent, float)
        assert reading.cpu_percent == 50.0

    @pytest.mark.parametrize("value", [0, 100, 0.0, 100.0])
    def test_the_cpu_bounds_are_accepted(self, value: float) -> None:
        assert MachineReading(cpu_percent=value).cpu_percent == float(value)

    def test_the_memory_percent_is_used_times_100_over_total(self) -> None:
        assert MachineReading.model_validate(valid_data()).memory_percent() == 25.0

    @pytest.mark.parametrize(
        "data",
        [
            {"memory_used_bytes": 10},
            {"memory_total_bytes": 10},
            {},
        ],
    )
    def test_the_memory_percent_is_none_when_a_figure_is_none(self, data: Dict[str, JsonValue]) -> None:
        assert MachineReading.model_validate(data).memory_percent() is None

    def test_used_equal_to_total_is_accepted(self) -> None:
        reading = MachineReading(memory_used_bytes=4000, memory_total_bytes=4000)

        assert reading.memory_percent() == 100.0

    def test_used_above_total_is_refused(self) -> None:
        with pytest.raises(SEMachineReadingMemoryUsedAboveTotal):
            MachineReading(memory_used_bytes=4001, memory_total_bytes=4000)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("cpu_percent", True, SEMachineReadingInvalidCpuPercent),
            ("cpu_percent", "50", SEMachineReadingInvalidCpuPercent),
            ("cpu_percent", 100.5, SEMachineReadingInvalidCpuPercent),
            ("cpu_percent", -1, SEMachineReadingInvalidCpuPercent),
            ("memory_used_bytes", True, SEMachineReadingInvalidMemoryUsedBytes),
            ("memory_used_bytes", 1.5, SEMachineReadingInvalidMemoryUsedBytes),
            ("memory_used_bytes", -1, SEMachineReadingInvalidMemoryUsedBytes),
            ("memory_used_bytes", "10", SEMachineReadingInvalidMemoryUsedBytes),
            ("memory_total_bytes", True, SEMachineReadingInvalidMemoryTotalBytes),
            ("memory_total_bytes", 1.5, SEMachineReadingInvalidMemoryTotalBytes),
            ("memory_total_bytes", 0, SEMachineReadingInvalidMemoryTotalBytes),
            ("memory_total_bytes", -1, SEMachineReadingInvalidMemoryTotalBytes),
            ("memory_total_bytes", "10", SEMachineReadingInvalidMemoryTotalBytes),
            ("temp_free_inodes", True, SEMachineReadingInvalidTempFreeInodes),
            ("temp_free_inodes", 1.5, SEMachineReadingInvalidTempFreeInodes),
            ("temp_free_inodes", "10", SEMachineReadingInvalidTempFreeInodes),
            ("temp_free_inodes", -1, SEMachineReadingInvalidTempFreeInodes),
            ("temp_total_inodes", True, SEMachineReadingInvalidTempTotalInodes),
            ("temp_total_inodes", 1.5, SEMachineReadingInvalidTempTotalInodes),
            ("temp_total_inodes", "10", SEMachineReadingInvalidTempTotalInodes),
            ("temp_total_inodes", -1, SEMachineReadingInvalidTempTotalInodes),
            ("temp_total_inodes", 0, SEMachineReadingInvalidTempTotalInodes),
            ("temp_free_bytes", True, SEMachineReadingInvalidTempFreeBytes),
            ("temp_free_bytes", 1.5, SEMachineReadingInvalidTempFreeBytes),
            ("temp_free_bytes", "10", SEMachineReadingInvalidTempFreeBytes),
            ("temp_free_bytes", -1, SEMachineReadingInvalidTempFreeBytes),
            ("temp_total_bytes", True, SEMachineReadingInvalidTempTotalBytes),
            ("temp_total_bytes", 1.5, SEMachineReadingInvalidTempTotalBytes),
            ("temp_total_bytes", "10", SEMachineReadingInvalidTempTotalBytes),
            ("temp_total_bytes", -1, SEMachineReadingInvalidTempTotalBytes),
            ("temp_total_bytes", 0, SEMachineReadingInvalidTempTotalBytes),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            MachineReading.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEMachineReadingInvalidCpuPercent,
            SEMachineReadingInvalidMemoryTotalBytes,
            SEMachineReadingInvalidMemoryUsedBytes,
            SEMachineReadingMemoryUsedAboveTotal,
            SEMachineReadingInvalidTempFreeBytes,
            SEMachineReadingInvalidTempFreeInodes,
            SEMachineReadingInvalidTempTotalBytes,
            SEMachineReadingInvalidTempTotalInodes,
            SEMachineReadingTempFreeBytesAboveTotal,
            SEMachineReadingTempFreeInodesAboveTotal,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidMachineReadingException)
        assert issubclass(SEInvalidMachineReadingException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["swap_bytes"] = 1

        with pytest.raises(ValidationError):
            MachineReading.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        reading = MachineReading.model_validate(valid_data())

        with pytest.raises(ValidationError):
            reading.cpu_percent = 1.0

    def test_round_trip(self) -> None:
        reading = MachineReading.model_validate(valid_data())

        assert MachineReading.model_validate(reading.model_dump(mode="json")) == reading

    def test_the_temp_thresholds_are_10_percent(self) -> None:
        assert MachineReading.TEMP_FREE_INODES_PERCENT_MIN == 10.0
        assert MachineReading.TEMP_FREE_BYTES_PERCENT_MIN == 10.0

    @pytest.mark.parametrize(
        ("data", "exception"),
        [
            ({"temp_free_inodes": 11, "temp_total_inodes": 10}, SEMachineReadingTempFreeInodesAboveTotal),
            ({"temp_free_bytes": 11, "temp_total_bytes": 10}, SEMachineReadingTempFreeBytesAboveTotal),
        ],
    )
    def test_a_free_temp_figure_above_its_total_is_refused(
        self, data: Dict[str, JsonValue], exception: Type[Exception]
    ) -> None:
        with pytest.raises(exception):
            MachineReading.model_validate(data)

    def test_a_free_temp_figure_equal_to_its_total_is_accepted(self) -> None:
        reading = MachineReading(temp_free_inodes=10, temp_total_inodes=10, temp_free_bytes=20, temp_total_bytes=20)

        assert reading.temp_free_inodes_percent() == 100.0
        assert reading.temp_free_bytes_percent() == 100.0

    def test_no_free_inode_and_no_free_byte_is_accepted(self) -> None:
        reading = MachineReading(temp_free_inodes=0, temp_total_inodes=10, temp_free_bytes=0, temp_total_bytes=20)

        assert reading.temp_free_inodes_percent() == 0.0
        assert reading.temp_free_bytes_percent() == 0.0

    def test_the_temp_percents_are_free_times_100_over_total(self) -> None:
        reading = MachineReading.model_validate(valid_data())

        assert reading.temp_free_inodes_percent() == 25.0
        assert reading.temp_free_bytes_percent() == 25.0

    @pytest.mark.parametrize("data", [{}, {"temp_free_inodes": 5}, {"temp_total_inodes": 10}])
    def test_the_inode_percent_is_unknown_and_not_low_when_a_figure_is_missing(
        self, data: Dict[str, JsonValue]
    ) -> None:
        reading = MachineReading.model_validate(data)

        assert reading.temp_free_inodes_percent() is None
        assert reading.temp_inodes_low() is False

    @pytest.mark.parametrize("data", [{}, {"temp_free_bytes": 5}, {"temp_total_bytes": 10}])
    def test_the_byte_percent_is_unknown_and_not_low_when_a_figure_is_missing(self, data: Dict[str, JsonValue]) -> None:
        reading = MachineReading.model_validate(data)

        assert reading.temp_free_bytes_percent() is None
        assert reading.temp_bytes_low() is False

    @pytest.mark.parametrize(("free", "low"), [(9, True), (10, False), (11, False)])
    def test_the_inodes_are_low_only_below_10_percent(self, free: int, low: bool) -> None:
        reading = MachineReading(temp_free_inodes=free, temp_total_inodes=100)

        assert reading.temp_inodes_low() is low
        assert reading.temp_bytes_low() is False

    @pytest.mark.parametrize(("free", "low"), [(9, True), (10, False), (11, False)])
    def test_the_bytes_are_low_only_below_10_percent(self, free: int, low: bool) -> None:
        reading = MachineReading(temp_free_bytes=free, temp_total_bytes=100)

        assert reading.temp_bytes_low() is low
        assert reading.temp_inodes_low() is False
