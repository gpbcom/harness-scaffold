from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.task.exception import (
    SEInvalidJournalTaskException,
    SEJournalTaskInvalidTool,
)
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask


class TestJournalTaskTool:
    DIGEST: ClassVar[str] = "sha256:" + "a" * 64

    def base_data(self) -> Dict[str, JsonValue]:
        return {"id": "K03", "digest": self.DIGEST}

    def test_defaults(self) -> None:
        task = JournalTask.model_validate(self.base_data())

        assert task.tool is None
        assert "tool" not in task.model_dump(by_alias=True, exclude_none=True)
        assert JournalTask.TOOL_PATTERN == r"[a-z0-9]+(-[a-z0-9]+)*"

    @pytest.mark.parametrize(
        ("value", "expected"),
        [("second-tool", "second-tool"), ("  claude-code ", "claude-code"), ("codex", "codex"), ("tool-2", "tool-2")],
    )
    def test_full_valid_construction(self, value: str, expected: str) -> None:
        task = JournalTask.model_validate({**self.base_data(), "tool": value})

        assert task.tool == expected

    def test_none_becomes_the_default(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "tool": None})

        assert task.tool is None
        assert task == JournalTask.model_validate(self.base_data())

    @pytest.mark.parametrize(
        "value",
        ["", "   ", "Bad_Tool", "bad_tool", "Tool", "two words", "-tool", "tool-", "a--b", 3, True, ["codex"]],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEJournalTaskInvalidTool):
            JournalTask.model_validate({**self.base_data(), "tool": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            JournalTask.model_validate({**self.base_data(), "tools": "codex"})

    def test_round_trip(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "tool": "second-tool"})

        dumped = task.model_dump(mode="json", by_alias=True, exclude_none=True)

        assert dumped["tool"] == "second-tool"
        assert JournalTask.model_validate(dumped) == task
        assert JournalTask.model_validate_json(task.model_dump_json(by_alias=True)) == task

    def test_the_refusal_is_an_invalid_journal_task_exception(self) -> None:
        assert issubclass(SEJournalTaskInvalidTool, SEInvalidJournalTaskException)
