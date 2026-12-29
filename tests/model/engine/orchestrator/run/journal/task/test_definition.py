from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.task import exception
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask


class TestJournalTaskDefinition:
    DIGEST: ClassVar[str] = "sha256:" + "a" * 64
    DEFINITION: ClassVar[str] = "sha256:" + "0123456789abcdef" * 4

    def base_data(self) -> Dict[str, JsonValue]:
        return {"id": "K03", "digest": self.DIGEST}

    def test_the_definition_defaults_to_none(self) -> None:
        task = JournalTask.model_validate(self.base_data())

        assert task.definition is None

    def test_a_definition_of_none_stays_none(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "definition": None})

        assert task.definition is None

    def test_a_dump_that_excludes_none_leaves_the_definition_out(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "definition": None})

        assert "definition" not in task.model_dump(mode="json", by_alias=True, exclude_none=True)

    @pytest.mark.parametrize("value", [DEFINITION, f"  {DEFINITION}\n"], ids=["plain", "padded"])
    def test_a_valid_definition_is_kept_stripped(self, value: str) -> None:
        task = JournalTask.model_validate({**self.base_data(), "definition": value})

        assert task.definition == self.DEFINITION

    @pytest.mark.parametrize(
        "value",
        [
            "a" * 64,
            "sha1:" + "a" * 64,
            "sha256:" + "A" * 64,
            "sha256:" + "a" * 63,
            "sha256:" + "a" * 65,
            "sha256:" + "g" * 64,
            "",
            5,
            True,
        ],
    )
    def test_a_bad_definition_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(exception.SEJournalTaskInvalidDefinition):
            JournalTask.model_validate({**self.base_data(), "definition": value})

    def test_the_refusal_is_an_invalid_journal_task_exception(self) -> None:
        assert issubclass(exception.SEJournalTaskInvalidDefinition, exception.SEInvalidJournalTaskException)

    def test_a_task_with_a_definition_survives_a_round_trip_through_its_keys(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "definition": self.DEFINITION})

        dumped = task.model_dump(mode="json", by_alias=True)

        assert dumped["definition"] == self.DEFINITION
        assert JournalTask.model_validate(dumped) == task
        assert JournalTask.model_validate_json(task.model_dump_json(by_alias=True)) == task
