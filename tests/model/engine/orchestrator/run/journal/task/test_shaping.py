from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.run.journal.task.exception import (
    SEInvalidJournalTaskException,
    SEJournalTaskInvalidShaping,
)
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.engine.orchestrator.run.shaping.input.input import ShapingInput
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping


class TestJournalTaskShaping:
    DIGEST: ClassVar[str] = "sha256:" + "a" * 64
    HASH: ClassVar[str] = "sha256:" + "b" * 64

    def base_data(self) -> Dict[str, JsonValue]:
        return {"id": "K03", "digest": self.DIGEST}

    def shaping_data(self) -> Dict[str, JsonValue]:
        return {
            "inputs": [
                {"kind": "workflow-pack", "name": "ticket", "version": "1.2.0", "hash": self.HASH},
                {"kind": "override", "path": ".hscaffold/override/worker.md", "hash": self.HASH},
            ],
            "company-source": "git@example.invalid:company/harness.git",
            "company-version": "3.0.0",
            "tool-calls": {"read": 4, "shell": 0},
            "refusals": [{"hook": "guard-role", "tool": "shell"}],
        }

    def test_a_task_recorded_before_the_requirement_reads_with_shaping_not_known(self) -> None:
        old = {
            **self.base_data(),
            "state": "handed-off",
            "started": "2026-12-03T09:12:00Z",
            "ended": "2026-12-03T09:30:00Z",
            "handoff": "pending/K03.patch",
            "tool": "claude-code",
            "definition": self.DIGEST,
        }

        task = JournalTask.model_validate(old)

        assert task.shaping is None
        assert task.model_dump(mode="json", by_alias=True, exclude_none=True) == old

    def test_a_shaping_of_none_stays_none(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "shaping": None})

        assert task.shaping is None
        assert task == JournalTask.model_validate(self.base_data())

    def test_a_task_without_shaping_is_dumped_without_the_key(self) -> None:
        task = JournalTask.model_validate(self.base_data())

        dumped = task.model_dump(mode="json", by_alias=True, exclude_none=True)

        assert "shaping" not in dumped

    def test_a_task_takes_a_step_shaping(self) -> None:
        shaping = StepShaping(
            inputs=[ShapingInput(kind=ShapingInputKind.AGENT_PACK, name="worker", version="1.0.0", hash=self.HASH)]
        )

        task = JournalTask.model_validate({**self.base_data(), "shaping": shaping})

        assert task.shaping == shaping

    def test_a_task_takes_a_kebab_case_dict(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "shaping": self.shaping_data()})

        assert task.shaping == StepShaping.model_validate(self.shaping_data())
        assert task.shaping is not None
        assert task.shaping.company_version == "3.0.0"
        assert task.shaping.tool_calls == [CountEntry(key="read", count=4), CountEntry(key="shell", count=0)]
        assert [item.kind for item in task.shaping.inputs] == [
            ShapingInputKind.WORKFLOW_PACK,
            ShapingInputKind.OVERRIDE,
        ]

    def test_tool_calls_and_refusals_the_tool_did_not_report_stay_not_known(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "shaping": {"inputs": []}})

        assert task.shaping is not None
        assert task.shaping.tool_calls is None
        assert task.shaping.refusals is None

    @pytest.mark.parametrize(
        "value",
        [
            "",
            "not known",
            5,
            True,
            ["workflow-pack"],
            {"colour": "red"},
            {"company_version": "3.0.0"},
            {"inputs": [{"kind": "agent-pack"}]},
            {"inputs": [{"kind": "plugin", "name": "worker"}]},
            {"tool-calls": {"read": -1}},
            {"tool-calls": [{"key": "read", "count": 1}, {"key": "read", "count": 2}]},
            {"refusals": [{"hook": "guard-role"}]},
        ],
    )
    def test_a_bad_shaping_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEJournalTaskInvalidShaping):
            JournalTask.model_validate({**self.base_data(), "shaping": value})

    def test_an_unknown_key_beside_shaping_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            JournalTask.model_validate({**self.base_data(), "shapings": self.shaping_data()})

    def test_a_round_trip_keeps_the_shaping(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "shaping": self.shaping_data()})

        dumped = task.model_dump(mode="json", by_alias=True, exclude_none=True)

        assert dumped["shaping"]["company-source"] == "git@example.invalid:company/harness.git"
        assert dumped["shaping"]["tool-calls"] == {"read": 4, "shell": 0}
        assert JournalTask.model_validate(dumped) == task
        assert JournalTask.model_validate_json(task.model_dump_json(by_alias=True)) == task

    def test_the_record_writes_the_tool_calls_as_the_mapping_in_the_order_read(self) -> None:
        data = {**self.base_data(), "shaping": {"tool-calls": {"shell": 2, "read": 3}}}

        task = JournalTask.model_validate(data)

        assert task.shaping is not None
        assert task.shaping.tool_calls == [CountEntry(key="shell", count=2), CountEntry(key="read", count=3)]
        dumped = task.model_dump(mode="json", by_alias=True)
        assert list(dumped["shaping"]["tool-calls"].items()) == [("shell", 2), ("read", 3)]
        assert '"tool-calls":{"shell":2,"read":3}' in task.model_dump_json(by_alias=True)

    def test_the_refusal_is_an_invalid_journal_task_exception(self) -> None:
        assert issubclass(SEJournalTaskInvalidShaping, SEInvalidJournalTaskException)
