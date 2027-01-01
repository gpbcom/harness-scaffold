from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.calibration.calibration import Calibration
from hscaffold.model.module.ticket.schedule.calibration.exception import (
    SECalibrationInvalidAgent,
    SECalibrationInvalidEstimatedH,
    SECalibrationInvalidMeasuredH,
    SECalibrationInvalidPhase,
    SECalibrationInvalidRatio,
    SECalibrationInvalidSizes,
    SECalibrationInvalidTickets,
    SEInvalidCalibrationException,
)
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.size.enums import CalibrationRule
from hscaffold.model.module.ticket.schedule.size.size import SizeCalibration


def valid_data() -> Dict[str, JsonValue]:
    return {
        "phase": "P0",
        "tickets": 25,
        "measured_h": 15.86,
        "estimated_h": 22.4,
        "ratio": 0.71,
        "sizes": {"M": {"tickets": 19, "estimate_h": 0.8, "median_h": 0.57, "rule": "median"}},
    }


class TestCalibration:
    def test_defaults(self) -> None:
        calibration = Calibration.model_validate(valid_data())

        assert calibration.agent == []
        for name in ("phase", "tickets", "measured_h", "estimated_h", "ratio", "sizes"):
            assert Calibration.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        calibration = Calibration(
            phase=" P12 ",
            tickets=0,
            measured_h=0,
            estimated_h=3,
            ratio=1,
            sizes=[SizeCalibration(size=" S ", tickets=2, estimate_h=0.4, rule=CalibrationRule.RATIO)],
            agent=[HourEntry(key=" S ", hours_h=1), HourEntry(key="M", hours_h=0.57)],
        )

        assert calibration.phase == "P12"
        assert calibration.tickets == 0
        assert calibration.measured_h == 0.0
        assert calibration.estimated_h == 3.0
        assert calibration.ratio == 1.0
        assert calibration.sizes == [SizeCalibration(size="S", tickets=2, estimate_h=0.4, rule=CalibrationRule.RATIO)]
        assert calibration.agent == [HourEntry(key="S", hours_h=1.0), HourEntry(key="M", hours_h=0.57)]

    def test_none_becomes_the_default(self) -> None:
        calibration = Calibration.model_validate({**valid_data(), "agent": None})

        assert calibration.agent == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("phase", "", SECalibrationInvalidPhase),
            ("phase", "0", SECalibrationInvalidPhase),
            ("phase", "P", SECalibrationInvalidPhase),
            ("phase", "p0", SECalibrationInvalidPhase),
            ("phase", "P0a", SECalibrationInvalidPhase),
            ("phase", 0, SECalibrationInvalidPhase),
            ("phase", None, SECalibrationInvalidPhase),
            ("tickets", -1, SECalibrationInvalidTickets),
            ("tickets", True, SECalibrationInvalidTickets),
            ("tickets", 1.5, SECalibrationInvalidTickets),
            ("tickets", "25", SECalibrationInvalidTickets),
            ("tickets", None, SECalibrationInvalidTickets),
            ("measured_h", -1, SECalibrationInvalidMeasuredH),
            ("measured_h", True, SECalibrationInvalidMeasuredH),
            ("measured_h", "15", SECalibrationInvalidMeasuredH),
            ("measured_h", None, SECalibrationInvalidMeasuredH),
            ("estimated_h", -1, SECalibrationInvalidEstimatedH),
            ("estimated_h", True, SECalibrationInvalidEstimatedH),
            ("estimated_h", "22", SECalibrationInvalidEstimatedH),
            ("estimated_h", None, SECalibrationInvalidEstimatedH),
            ("ratio", -0.1, SECalibrationInvalidRatio),
            ("ratio", False, SECalibrationInvalidRatio),
            ("ratio", "0.7", SECalibrationInvalidRatio),
            ("ratio", None, SECalibrationInvalidRatio),
            ("sizes", "S", SECalibrationInvalidSizes),
            ("sizes", [5], SECalibrationInvalidSizes),
            ("sizes", None, SECalibrationInvalidSizes),
            ("sizes", {"": {"tickets": 1, "estimate_h": 1, "rule": "ratio"}}, SECalibrationInvalidSizes),
            ("sizes", {"  ": {"tickets": 1, "estimate_h": 1, "rule": "ratio"}}, SECalibrationInvalidSizes),
            ("agent", "S", SECalibrationInvalidAgent),
            ("agent", [5], SECalibrationInvalidAgent),
            ("agent", {"": 1}, SECalibrationInvalidAgent),
            ("agent", {"  ": 1}, SECalibrationInvalidAgent),
            ("agent", {"S": -1}, SECalibrationInvalidAgent),
            ("agent", {"S": True}, SECalibrationInvalidAgent),
            ("agent", {"S": "1"}, SECalibrationInvalidAgent),
            ("agent", {"S": None}, SECalibrationInvalidAgent),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            Calibration.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            Calibration.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        calibration = Calibration.model_validate({**valid_data(), "agent": {"M": 0.57}})

        assert Calibration.model_validate(calibration.model_dump()) == calibration
        assert Calibration.model_validate_json(calibration.model_dump_json()) == calibration

    def test_the_calibration_of_the_ticket_graph_reads_back_as_written(self) -> None:
        root = Path(__file__).resolve().parents[6]
        graph = root / "docs" / "specs" / "00-vision" / "roadmap" / "phases" / "gantt" / "ticket-graph.json"
        block = json.loads(graph.read_text(encoding="utf-8"))["hours"]["calibration"]

        calibration = Calibration.model_validate(block)

        assert calibration.model_dump(mode="json", exclude={"agent"}) == block

    def test_the_model_is_frozen(self) -> None:
        calibration = Calibration.model_validate(valid_data())

        with pytest.raises(ValidationError):
            calibration.tickets = 3

    @pytest.mark.parametrize(
        "exception",
        [
            SECalibrationInvalidAgent,
            SECalibrationInvalidEstimatedH,
            SECalibrationInvalidMeasuredH,
            SECalibrationInvalidPhase,
            SECalibrationInvalidRatio,
            SECalibrationInvalidSizes,
            SECalibrationInvalidTickets,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidCalibrationException)
        assert issubclass(SEInvalidCalibrationException, SEInvalidModelException)

    def test_the_mapping_and_the_list_of_entries_give_equal_models(self) -> None:
        mapping = Calibration.model_validate({**valid_data(), "agent": {"S": 1, "M": 0.57}})

        models = Calibration.model_validate(
            {
                **valid_data(),
                "sizes": [
                    SizeCalibration(size="M", tickets=19, estimate_h=0.8, median_h=0.57, rule=CalibrationRule.MEDIAN)
                ],
                "agent": [HourEntry(key="S", hours_h=1.0), HourEntry(key="M", hours_h=0.57)],
            }
        )
        mappings = Calibration.model_validate(
            {
                **valid_data(),
                "sizes": [{"size": "M", "tickets": 19, "estimate_h": 0.8, "median_h": 0.57, "rule": "median"}],
                "agent": [{"key": "S", "hours_h": 1.0}, {"key": "M", "hours_h": 0.57}],
            }
        )

        assert models == mapping
        assert mappings == mapping

    def test_an_empty_mapping_and_an_empty_list_of_sizes_are_the_same(self) -> None:
        listed = Calibration.model_validate({**valid_data(), "sizes": []})

        assert listed == Calibration.model_validate({**valid_data(), "sizes": {}})
        assert listed.sizes == []

    @pytest.mark.parametrize(
        "sizes",
        [
            {
                "M": {"tickets": 1, "estimate_h": 1, "rule": "ratio"},
                " M ": {"tickets": 1, "estimate_h": 1, "rule": "ratio"},
            },
            [
                SizeCalibration(size="M", tickets=1, estimate_h=1, rule=CalibrationRule.RATIO),
                SizeCalibration(size="M", tickets=2, estimate_h=1, rule=CalibrationRule.RATIO),
            ],
        ],
        ids=["mapping", "list"],
    )
    def test_a_size_given_twice_is_refused(self, sizes: JsonValue) -> None:
        with pytest.raises(SECalibrationInvalidSizes):
            Calibration.model_validate({**valid_data(), "sizes": sizes})

    @pytest.mark.parametrize(
        "agent",
        [{"S": 1, " S ": 2}, [HourEntry(key="S", hours_h=1), HourEntry(key="S", hours_h=2)]],
        ids=["mapping", "list"],
    )
    def test_an_agent_size_given_twice_is_refused(self, agent: JsonValue) -> None:
        with pytest.raises(SECalibrationInvalidAgent):
            Calibration.model_validate({**valid_data(), "agent": agent})

    def test_the_dumps_write_the_mappings_of_before(self) -> None:
        calibration = Calibration.model_validate(
            {
                **valid_data(),
                "sizes": {
                    "M": {"tickets": 19, "estimate_h": 0.8, "median_h": 0.57, "rule": "median"},
                    "L": {"tickets": 2, "estimate_h": 2, "rule": "ratio"},
                },
                "agent": {"M": 0.57, "L": 2},
            }
        )
        expected = {
            "sizes": {
                "M": {"tickets": 19, "estimate_h": 0.8, "median_h": 0.57, "rule": "median"},
                "L": {"tickets": 2, "estimate_h": 2.0, "median_h": None, "rule": "ratio"},
            },
            "agent": {"M": 0.57, "L": 2.0},
        }

        assert calibration.model_dump(include={"sizes", "agent"}) == expected
        assert calibration.model_dump(mode="json", by_alias=True, include={"sizes", "agent"}) == expected
        assert calibration.model_dump_json(by_alias=True, include={"sizes", "agent"}) == (
            '{"sizes":{"M":{"tickets":19,"estimate_h":0.8,"median_h":0.57,"rule":"median"},'
            '"L":{"tickets":2,"estimate_h":2.0,"median_h":null,"rule":"ratio"}},'
            '"agent":{"M":0.57,"L":2.0}}'
        )
