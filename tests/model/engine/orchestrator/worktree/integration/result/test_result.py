from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.orchestrator.worktree.integration.result import exception as result_exceptions
from hscaffold.model.engine.orchestrator.worktree.integration.result.exception import (
    SEIntegrationResultConflictWithoutTask,
    SEIntegrationResultInvalidAppended,
    SEIntegrationResultInvalidConflictOwners,
    SEIntegrationResultInvalidConflictTask,
    SEIntegrationResultInvalidIntegrated,
    SEIntegrationResultInvalidPending,
    SEIntegrationResultInvalidRefused,
    SEInvalidIntegrationResultException,
)
from hscaffold.model.engine.orchestrator.worktree.integration.result.result import IntegrationResult


def full() -> Dict[str, JsonValue]:
    return {
        "integrated": ["K01", "K02"],
        "refused": {"K03": ["src/x.py"]},
        "appended": {"K01": ["src/new.py"]},
        "conflict-task": "K04",
        "conflict-owners": {"src/y.py": "K02"},
        "pending": ["K05"],
    }


def forwarded() -> Dict[str, JsonValue]:
    return {"task": "K02", "owner": "K01", "file": "src/z.py", "diff": "diff --git a/src/z.py b/src/z.py"}


def full_with_forwarded() -> Dict[str, JsonValue]:
    return {**full(), "forwarded": [forwarded()]}


class TestIntegrationResult:
    def test_defaults(self) -> None:
        result = IntegrationResult()
        assert result.integrated == []
        assert result.refused == []
        assert result.appended == []
        assert result.conflict_task is None
        assert result.conflict_owners == []
        assert result.pending == []
        assert result.forwarded == []
        assert result.stopped is False

    def test_full_valid_construction(self) -> None:
        result = IntegrationResult.model_validate(full_with_forwarded())
        assert result.integrated == ["K01", "K02"]
        assert result.refused == [ListEntry(key="K03", values=["src/x.py"])]
        assert result.appended == [ListEntry(key="K01", values=["src/new.py"])]
        assert result.conflict_task == "K04"
        assert result.conflict_owners == [TextEntry(key="src/y.py", value="K02")]
        assert result.pending == ["K05"]
        assert [(c.task, c.owner, c.file) for c in result.forwarded] == [("K02", "K01", "src/z.py")]
        assert result.forwarded[0].diff == "diff --git a/src/z.py b/src/z.py"
        assert result.stopped is True

    @pytest.mark.parametrize(
        "field", ["integrated", "refused", "appended", "conflict-task", "conflict-owners", "pending", "forwarded"]
    )
    def test_none_becomes_the_default(self, field: str) -> None:
        result = IntegrationResult.model_validate({field: None})
        assert result == IntegrationResult()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("integrated", "K01", SEIntegrationResultInvalidIntegrated),
            ("integrated", [1], SEIntegrationResultInvalidIntegrated),
            ("integrated", ["-K"], SEIntegrationResultInvalidIntegrated),
            ("integrated", [True], SEIntegrationResultInvalidIntegrated),
            ("refused", ["K03"], SEIntegrationResultInvalidRefused),
            ("refused", {"K03": "src/x.py"}, SEIntegrationResultInvalidRefused),
            ("refused", {"K03": ["/abs.py"]}, SEIntegrationResultInvalidRefused),
            ("refused", {"K 03": ["a.py"]}, SEIntegrationResultInvalidRefused),
            ("refused", {"K03": ["../a.py"]}, SEIntegrationResultInvalidRefused),
            ("appended", ["K01"], SEIntegrationResultInvalidAppended),
            ("appended", {"K01": [1]}, SEIntegrationResultInvalidAppended),
            ("appended", {"K01": ["a\\b.py"]}, SEIntegrationResultInvalidAppended),
            ("appended", {"": ["a.py"]}, SEIntegrationResultInvalidAppended),
            ("conflict-task", 3, SEIntegrationResultInvalidConflictTask),
            ("conflict-task", True, SEIntegrationResultInvalidConflictTask),
            ("conflict-task", "", SEIntegrationResultInvalidConflictTask),
            ("conflict-task", "a b", SEIntegrationResultInvalidConflictTask),
            ("conflict-owners", ["K02"], SEIntegrationResultInvalidConflictOwners),
            ("conflict-owners", {"/abs.py": "K02"}, SEIntegrationResultInvalidConflictOwners),
            ("conflict-owners", {"a.py": 2}, SEIntegrationResultInvalidConflictOwners),
            ("conflict-owners", {"a.py": "-K"}, SEIntegrationResultInvalidConflictOwners),
            ("pending", "K05", SEIntegrationResultInvalidPending),
            ("pending", [2], SEIntegrationResultInvalidPending),
            ("pending", ["a b"], SEIntegrationResultInvalidPending),
            ("refused", [{"key": "K 03", "values": ["a.py"]}], SEIntegrationResultInvalidRefused),
            ("refused", [{"key": "K03", "values": ["/abs.py"]}], SEIntegrationResultInvalidRefused),
            ("refused", [{"key": "K03", "values": "a.py"}], SEIntegrationResultInvalidRefused),
            ("appended", [{"key": "K01", "values": ["../a.py"]}], SEIntegrationResultInvalidAppended),
            ("appended", [1], SEIntegrationResultInvalidAppended),
            ("conflict-owners", [{"key": "/abs.py", "value": "K02"}], SEIntegrationResultInvalidConflictOwners),
            ("conflict-owners", [{"key": "a.py", "value": "-K"}], SEIntegrationResultInvalidConflictOwners),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidIntegrationResultException]
    ) -> None:
        with pytest.raises(exception):
            IntegrationResult.model_validate({**full(), field: value})

    @pytest.mark.parametrize(
        ("field", "entry", "exception"),
        [
            ("refused", {"key": "K03", "values": ["a.py"]}, SEIntegrationResultInvalidRefused),
            ("appended", {"key": "K01", "values": ["a.py"]}, SEIntegrationResultInvalidAppended),
            ("conflict-owners", {"key": "a.py", "value": "K02"}, SEIntegrationResultInvalidConflictOwners),
        ],
    )
    def test_a_key_given_twice_is_refused(
        self, field: str, entry: Dict[str, JsonValue], exception: Type[SEInvalidIntegrationResultException]
    ) -> None:
        with pytest.raises(exception):
            IntegrationResult.model_validate({**full(), field: [entry, entry]})

    def test_a_key_given_twice_once_stripped_is_refused(self) -> None:
        with pytest.raises(SEIntegrationResultInvalidRefused):
            IntegrationResult.model_validate({**full(), "refused": {"K03": [], " K03 ": []}})

    @pytest.mark.parametrize("as_mappings", [False, True])
    def test_lists_of_entries_are_taken_in_their_order(self, as_mappings: bool) -> None:
        refused = [ListEntry(key="K09", values=["b.py"]), ListEntry(key="K02", values=["a.py"])]
        owners = [TextEntry(key="b.py", value="K09"), TextEntry(key="a.py", value="K02")]
        result = IntegrationResult.model_validate(
            {
                "refused": [entry.model_dump() for entry in refused] if as_mappings else refused,
                "appended": [entry.model_dump() for entry in refused] if as_mappings else refused,
                "conflict-task": "K04",
                "conflict-owners": [entry.model_dump() for entry in owners] if as_mappings else owners,
            }
        )
        assert result.refused == refused
        assert result.appended == refused
        assert result.conflict_owners == owners

    @pytest.mark.parametrize(
        "value",
        [
            "K01",
            {"task": "K02"},
            ["src/z.py"],
            [None],
            [{}],
            [{"task": "K02", "owner": "K02", "file": "a.py", "diff": "diff --git a/a.py b/a.py"}],
            [{"task": "K02", "owner": "K01", "file": "/a.py", "diff": "diff --git a/a.py b/a.py"}],
        ],
    )
    def test_rejects_bad_forwarded_values(self, value: JsonValue) -> None:
        with pytest.raises(result_exceptions.SEIntegrationResultInvalidForwarded):
            IntegrationResult.model_validate({**full(), "forwarded": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            IntegrationResult.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        result = IntegrationResult.model_validate(full_with_forwarded())
        assert json.loads(result.model_dump_json()) == full_with_forwarded()
        assert IntegrationResult.model_validate_json(result.model_dump_json()) == result
        assert IntegrationResult.model_validate(result.model_dump()) == result

    def test_every_dump_writes_the_run_json_of_before(self) -> None:
        written = {**full_with_forwarded(), "refused": {"K09": ["b.py"], "K03": ["src/x.py"]}}
        result = IntegrationResult.model_validate(written)
        assert result.model_dump(mode="json", by_alias=True) == written
        assert result.model_dump_json() == json.dumps(written, separators=(",", ":"))
        assert result.model_dump()["refused"] == written["refused"]
        assert result.model_dump()["conflict-owners"] == written["conflict-owners"]

    @pytest.mark.parametrize(
        "data",
        [
            {"conflict-owners": {"a.py": "K02"}},
            {"pending": ["K05"]},
            {"conflict-owners": {"a.py": "K02"}, "pending": ["K05"]},
        ],
    )
    def test_a_conflict_without_a_task_is_refused(self, data: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEIntegrationResultConflictWithoutTask):
            IntegrationResult.model_validate(data)

    def test_a_conflict_task_alone_stops_the_wave(self) -> None:
        result = IntegrationResult.model_validate({"conflict-task": "K04"})
        assert result.stopped is True
        assert result.pending == []

    def test_a_result_without_conflict_task_is_not_stopped(self) -> None:
        assert IntegrationResult.model_validate({"integrated": ["K01"]}).stopped is False

    def test_the_dump_uses_kebab_case_keys(self) -> None:
        dumped = json.loads(IntegrationResult.model_validate(full()).model_dump_json())
        assert dumped["conflict-task"] == "K04"
        assert dumped["conflict-owners"] == {"src/y.py": "K02"}
        assert "conflict_task" not in dumped
        assert "conflict_owners" not in dumped

    def test_python_names_are_accepted_on_input(self) -> None:
        result = IntegrationResult.model_validate({"conflict_task": "K04", "conflict_owners": {"a.py": "K01"}})
        assert result.conflict_task == "K04"
        assert result.conflict_owners == [TextEntry(key="a.py", value="K01")]

    def test_integrated_keeps_the_order_applied(self) -> None:
        assert IntegrationResult.model_validate({"integrated": ["K09", "K02"]}).integrated == ["K09", "K02"]

    def test_the_model_is_frozen(self) -> None:
        result = IntegrationResult()
        with pytest.raises(ValidationError):
            result.pending = ["K01"]

    def test_every_integration_result_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidIntegrationResultException, SEInvalidModelException)
        assert issubclass(SEIntegrationResultConflictWithoutTask, SEInvalidIntegrationResultException)

    def test_the_forwarded_exception_is_an_invalid_integration_result_exception(self) -> None:
        assert issubclass(result_exceptions.SEIntegrationResultInvalidForwarded, SEInvalidIntegrationResultException)
