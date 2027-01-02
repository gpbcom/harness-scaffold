from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.module.adoption.ticket.task.exception import (
    SECarriedTaskInvalidEntries,
    SEInvalidCarriedTaskException,
)
from hscaffold.model.module.adoption.ticket.task.task import CarriedTask

ENTRIES: List[JsonValue] = [
    {"key": "id", "value": "K1"},
    {"key": "files", "value": ["src/a.py"]},
    {"key": "depends_on", "value": []},
]
VALID: Dict[str, JsonValue] = {"entries": ENTRIES}


class TestCarriedTask:
    def test_defaults(self) -> None:
        assert CarriedTask().entries == []

    def test_full_valid_construction(self) -> None:
        entries = [JsonEntry(key="id", value="K1"), JsonEntry(key="files", value=["src/a.py"])]
        assert CarriedTask(entries=entries).entries == entries

    def test_none_becomes_the_default(self) -> None:
        assert CarriedTask.model_validate({"entries": None}) == CarriedTask()

    @pytest.mark.parametrize(
        "value",
        [
            "id",
            3,
            {"id": "K1"},
            [{"key": "id", "value": "K1"}, {"key": "id", "value": "K2"}],
            [JsonEntry(key="id", value="K1"), JsonEntry(key="id", value="K1")],
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SECarriedTaskInvalidEntries) as raised:
            CarriedTask.model_validate({"entries": value})
        assert isinstance(raised.value, SEInvalidCarriedTaskException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CarriedTask.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        task = CarriedTask.model_validate(VALID)
        assert task.model_dump() == VALID
        assert CarriedTask.model_validate(task.model_dump()) == task
        assert CarriedTask.model_validate_json(task.model_dump_json()) == task

    def test_the_entries_keep_the_order_of_the_task_object(self) -> None:
        task = CarriedTask.model_validate(VALID)
        assert [entry.key for entry in task.entries] == ["id", "files", "depends_on"]

    def test_the_model_is_frozen(self) -> None:
        task = CarriedTask.model_validate(VALID)
        with pytest.raises(ValidationError):
            task.entries = []
