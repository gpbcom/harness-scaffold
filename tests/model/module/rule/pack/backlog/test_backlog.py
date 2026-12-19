from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.model.module.rule.pack.backlog.exception import (
    SEInvalidRuleBacklogException,
    SERuleBacklogInvalidFiles,
    SERuleBacklogInvalidRule,
)


class TestRuleBacklog:
    def test_defaults(self) -> None:
        backlog = RuleBacklog(rule="PY-3")

        assert backlog.rule == "PY-3"
        assert backlog.files == []

    def test_full_valid_construction(self) -> None:
        backlog = RuleBacklog(rule=" PY-3 ", files=["src/b.py", "src\\a.py", "src/b.py"])

        assert backlog.rule == "PY-3"
        assert backlog.files == ["src/a.py", "src/b.py"]

    def test_none_becomes_the_default(self) -> None:
        assert RuleBacklog.model_validate({"rule": "PY-3", "files": None}).files == []

    def test_a_missing_or_none_rule_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            RuleBacklog.model_validate({"files": []})
        with pytest.raises(SERuleBacklogInvalidRule):
            RuleBacklog.model_validate({"rule": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("rule", "py-3", SERuleBacklogInvalidRule),
            ("rule", "PY-0", SERuleBacklogInvalidRule),
            ("rule", "PY3", SERuleBacklogInvalidRule),
            ("rule", "", SERuleBacklogInvalidRule),
            ("rule", 5, SERuleBacklogInvalidRule),
            ("files", "a.py", SERuleBacklogInvalidFiles),
            ("files", [5], SERuleBacklogInvalidFiles),
            ("files", [""], SERuleBacklogInvalidFiles),
            ("files", ["/etc/passwd"], SERuleBacklogInvalidFiles),
            ("files", ["C:/a.py"], SERuleBacklogInvalidFiles),
            ("files", ["C:\\a.py"], SERuleBacklogInvalidFiles),
            ("files", ["../a.py"], SERuleBacklogInvalidFiles),
            ("files", ["src/../../a.py"], SERuleBacklogInvalidFiles),
            ("files", ["..\\a.py"], SERuleBacklogInvalidFiles),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"rule": "PY-3", "files": ["a.py"]}
        data[field] = value

        with pytest.raises(exception):
            RuleBacklog.model_validate(data)

    @pytest.mark.parametrize("exception", [SERuleBacklogInvalidFiles, SERuleBacklogInvalidRule])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleBacklogException)
        assert issubclass(SEInvalidRuleBacklogException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleBacklog.model_validate({"rule": "PY-3", "colour": "red"})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        with pytest.raises(ValidationError):
            RuleBacklog(rule="PY-3").rule = "PY-4"

    def test_files_are_sorted_and_unique(self) -> None:
        backlog = RuleBacklog(rule="PY-3", files=["c.py", "a.py", "b.py", "a.py"])

        assert backlog.files == ["a.py", "b.py", "c.py"]

    def test_shrunk_with_fourteen_files_and_thirteen_still_breaking_gives_thirteen(self) -> None:
        files = [f"src/f{number:02d}.py" for number in range(14)]
        backlog = RuleBacklog(rule="PY-3", files=files)

        shrunk = backlog.shrunk(files[1:])

        assert shrunk.rule == "PY-3"
        assert shrunk.files == files[1:]
        assert len(shrunk.files) == 13
        assert len(backlog.files) == 14

    def test_shrunk_never_adds_a_file(self) -> None:
        backlog = RuleBacklog(rule="PY-3", files=["a.py", "b.py"])

        assert backlog.shrunk(["a.py", "z.py"]).files == ["a.py"]
        assert backlog.shrunk([]).files == []

    def test_new_breaks_gives_only_the_files_outside_the_backlog_sorted(self) -> None:
        backlog = RuleBacklog(rule="PY-3", files=["a.py", "b.py"])

        assert backlog.new_breaks(["z.py", "a.py", "m.py"]) == ["m.py", "z.py"]

    def test_a_fixed_file_that_breaks_again_is_a_new_break(self) -> None:
        backlog = RuleBacklog(rule="PY-3", files=["a.py", "b.py"])
        shrunk = backlog.shrunk(["b.py"])

        breaks: List[str] = shrunk.new_breaks(["a.py", "b.py"])

        assert breaks == ["a.py"]

    def test_round_trip(self) -> None:
        backlog = RuleBacklog(rule="PY-3", files=["b.py", "a.py"])

        assert RuleBacklog.model_validate(backlog.model_dump()) == backlog
        assert RuleBacklog.model_validate_json(backlog.model_dump_json()) == backlog
