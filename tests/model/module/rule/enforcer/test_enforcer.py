from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.exception import (
    SEEnforcerInvalidCommand,
    SEEnforcerInvalidKind,
    SEEnforcerInvalidPath,
    SEEnforcerInvalidPattern,
    SEEnforcerInvalidWhat,
    SEEnforcerMisplacedField,
    SEEnforcerNoCommand,
    SEEnforcerNoPath,
    SEEnforcerNoPattern,
    SEInvalidEnforcerException,
)
from hscaffold.model.module.rule.enforcer.pattern.pattern import EnforcerPattern
from hscaffold.model.module.rule.enums import EnforcerKind


def _data() -> Dict[str, JsonValue]:
    return {"kind": "hook", "path": ".claude/hooks/format_edited.py", "what": "Formats each edited file."}


class TestEnforcer:
    def test_defaults(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        assert enforcer.kind is EnforcerKind.HOOK
        assert enforcer.path == ".claude/hooks/format_edited.py"
        assert enforcer.what == "Formats each edited file."

    def test_full_valid_construction(self) -> None:
        enforcer = Enforcer(kind=EnforcerKind.TEST, path="  tests/a/test_b.py ", what="  Fails without the fix. ")

        assert enforcer.kind is EnforcerKind.TEST
        assert enforcer.path == "tests/a/test_b.py"
        assert enforcer.what == "Fails without the fix."

    def test_none_becomes_the_default(self) -> None:
        data = _data()
        data["what"] = None

        with pytest.raises(SEEnforcerInvalidWhat):
            Enforcer.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "robot", SEEnforcerInvalidKind),
            ("kind", "", SEEnforcerInvalidKind),
            ("kind", 5, SEEnforcerInvalidKind),
            ("kind", True, SEEnforcerInvalidKind),
            ("kind", None, SEEnforcerInvalidKind),
            ("path", "", SEEnforcerInvalidPath),
            ("path", "   ", SEEnforcerInvalidPath),
            ("path", 5, SEEnforcerInvalidPath),
            ("path", True, SEEnforcerInvalidPath),
            ("path", "/etc/passwd", SEEnforcerInvalidPath),
            ("path", "\\etc\\passwd", SEEnforcerInvalidPath),
            ("path", "C:/tools/run.py", SEEnforcerInvalidPath),
            ("path", "C:\\tools\\run.py", SEEnforcerInvalidPath),
            ("path", "../outside.py", SEEnforcerInvalidPath),
            ("path", "a/../../b.py", SEEnforcerInvalidPath),
            ("path", "a\\..\\b.py", SEEnforcerInvalidPath),
            ("command", 5, SEEnforcerInvalidCommand),
            ("command", True, SEEnforcerInvalidCommand),
            ("command", ["a"], SEEnforcerInvalidCommand),
            ("command", {"line": ""}, SEEnforcerInvalidCommand),
            ("command", {"colour": "red"}, SEEnforcerInvalidCommand),
            ("what", "", SEEnforcerInvalidWhat),
            ("what", "   ", SEEnforcerInvalidWhat),
            ("what", "Two\nlines", SEEnforcerInvalidWhat),
            ("what", 5, SEEnforcerInvalidWhat),
            ("what", True, SEEnforcerInvalidWhat),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(exception):
            Enforcer.model_validate(data)

    @pytest.mark.parametrize("exception", [SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEnforcerException)
        assert issubclass(SEInvalidEnforcerException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = _data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            Enforcer.model_validate(data)

    def test_a_missing_required_field_is_refused(self) -> None:
        data = _data()
        del data["kind"]

        with pytest.raises(ValidationError):
            Enforcer.model_validate(data)

    def test_a_hook_without_a_path_is_refused(self) -> None:
        data = _data()
        del data["path"]

        with pytest.raises(SEEnforcerNoPath):
            Enforcer.model_validate(data)

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        with pytest.raises(ValidationError):
            enforcer.path = "other.py"

    def test_round_trip(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        assert Enforcer.model_validate(enforcer.model_dump()) == enforcer
        assert Enforcer.model_validate_json(enforcer.model_dump_json()) == enforcer

    @pytest.mark.parametrize("kind", list(EnforcerKind))
    def test_a_kind_is_accepted_as_its_string_value(self, kind: EnforcerKind) -> None:
        data = _data()
        data["kind"] = kind.value
        if kind is EnforcerKind.COMMAND:
            data["command"] = "x"
        if kind is EnforcerKind.PATTERN:
            data["pattern"] = "x"

        assert Enforcer.model_validate(data).kind is kind

    def test_a_path_with_backslashes_is_stored_with_forward_slashes(self) -> None:
        data = _data()
        data["path"] = ".claude\\hooks\\format_edited.py"

        assert Enforcer.model_validate(data).path == ".claude/hooks/format_edited.py"

    def test_a_dotted_file_name_is_not_a_parent_segment(self) -> None:
        data = _data()
        data["path"] = "docs/..notes/a..b.md"

        assert Enforcer.model_validate(data).path == "docs/..notes/a..b.md"

    def test_a_t3_01_enforcer_dumps_back_its_three_keys(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        assert enforcer.command is None
        assert enforcer.pattern is None
        assert enforcer.model_dump(exclude_none=True) == {
            "kind": EnforcerKind.HOOK,
            "path": ".claude/hooks/format_edited.py",
            "what": "Formats each edited file.",
        }

    def test_a_command_enforcer_needs_no_path_and_takes_a_string_command(self) -> None:
        enforcer = Enforcer.model_validate({"kind": "command", "what": "Lints.", "command": "ruff check {file}"})

        assert enforcer.path is None
        assert enforcer.command == EnforcerCommand(line="ruff check {file}")

    def test_a_command_enforcer_takes_a_kebab_case_mapping(self) -> None:
        enforcer = Enforcer.model_validate(
            {
                "kind": "command",
                "what": "Lints.",
                "command": {"line": "ruff check {file}", "file-pattern": "(?P<file>.+\\.py)", "file-key": "file"},
            }
        )

        assert enforcer.command == EnforcerCommand.model_validate(
            {"line": "ruff check {file}", "file-pattern": "(?P<file>.+\\.py)", "file-key": "file"}
        )

    def test_a_command_enforcer_keeps_an_enforcer_command_instance(self) -> None:
        command = EnforcerCommand(line="ruff check")

        enforcer = Enforcer(kind=EnforcerKind.COMMAND, what="Lints.", command=command)

        assert enforcer.command == command

    def test_a_pattern_enforcer_takes_a_string_pattern(self) -> None:
        enforcer = Enforcer.model_validate({"kind": "pattern", "what": "No print.", "pattern": "print\\("})

        assert enforcer.path is None
        assert enforcer.pattern == EnforcerPattern(expression="print\\(")

    def test_a_pattern_enforcer_takes_a_mapping_pattern(self) -> None:
        enforcer = Enforcer.model_validate({"kind": "pattern", "what": "No print.", "pattern": {"expression": "x"}})

        assert enforcer.pattern == EnforcerPattern(expression="x")

    def test_a_test_enforcer_may_hold_a_path_and_a_command(self) -> None:
        enforcer = Enforcer.model_validate(
            {"kind": "test", "path": "tests/a.py", "what": "Fails.", "command": "pytest {file}"}
        )

        assert enforcer.path == "tests/a.py"
        assert enforcer.command == EnforcerCommand(line="pytest {file}")

    def test_a_review_enforcer_with_a_path_is_valid(self) -> None:
        enforcer = Enforcer.model_validate({"kind": "review", "path": "docs/review.md", "what": "A person reads."})

        assert enforcer.kind is EnforcerKind.REVIEW

    @pytest.mark.parametrize(
        ("data", "exception"),
        [
            ({"kind": "hook", "what": "w"}, SEEnforcerNoPath),
            ({"kind": "test", "what": "w"}, SEEnforcerNoPath),
            ({"kind": "review", "what": "w"}, SEEnforcerNoPath),
            ({"kind": "command", "what": "w"}, SEEnforcerNoCommand),
            ({"kind": "pattern", "what": "w"}, SEEnforcerNoPattern),
            ({"kind": "hook", "path": "a.py", "what": "w", "command": "x"}, SEEnforcerMisplacedField),
            ({"kind": "test", "path": "a.py", "what": "w", "pattern": "x"}, SEEnforcerMisplacedField),
            ({"kind": "pattern", "what": "w", "pattern": "x", "command": "x"}, SEEnforcerMisplacedField),
            ({"kind": "command", "what": "w", "command": "x", "pattern": "x"}, SEEnforcerMisplacedField),
        ],
    )
    def test_a_field_that_does_not_fit_its_kind_is_refused(
        self, data: Dict[str, JsonValue], exception: Type[Exception]
    ) -> None:
        with pytest.raises(exception):
            Enforcer.model_validate(data)

    def test_the_missing_path_is_reported_before_the_missing_command(self) -> None:
        with pytest.raises(SEEnforcerNoPath):
            Enforcer.model_validate({"kind": "test", "what": "w", "pattern": "x"})

    @pytest.mark.parametrize("value", [5, True, ["a"], {"expression": ""}, {"colour": "red"}])
    def test_a_bad_pattern_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEEnforcerInvalidPattern):
            Enforcer.model_validate({"kind": "pattern", "what": "w", "pattern": value})

    @pytest.mark.parametrize(
        "exception", [SEEnforcerInvalidCommand, SEEnforcerInvalidPattern, SEEnforcerMisplacedField]
    )
    def test_every_new_exception_is_an_enforcer_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEnforcerException)
        assert issubclass(SEEnforcerNoCommand, SEInvalidEnforcerException)
        assert issubclass(SEEnforcerNoPath, SEInvalidEnforcerException)
        assert issubclass(SEEnforcerNoPattern, SEInvalidEnforcerException)

    @pytest.mark.parametrize(
        ("data", "expected"),
        [
            ({"kind": "pattern", "what": "w", "pattern": "x"}, True),
            ({"kind": "command", "what": "w", "command": "x"}, True),
            ({"kind": "test", "path": "a.py", "what": "w", "command": "x"}, True),
            ({"kind": "test", "path": "a.py", "what": "w"}, False),
            ({"kind": "hook", "path": "a.py", "what": "w"}, False),
            ({"kind": "script", "path": "a.py", "what": "w"}, False),
            ({"kind": "ci", "path": "a.yml", "what": "w"}, False),
            ({"kind": "workflow", "path": "a.yml", "what": "w"}, False),
            ({"kind": "agent", "path": "a.md", "what": "w"}, False),
            ({"kind": "review", "path": "a.md", "what": "w"}, False),
        ],
    )
    def test_provable_tells_whether_it_can_run_on_one_file(self, data: Dict[str, JsonValue], expected: bool) -> None:
        assert Enforcer.model_validate(data).provable is expected

    def test_a_full_enforcer_round_trips(self) -> None:
        enforcer = Enforcer.model_validate(
            {"kind": "test", "path": "tests/a.py", "what": "w", "command": {"line": "pytest", "file-key": "k"}}
        )

        assert Enforcer.model_validate(enforcer.model_dump()) == enforcer
        assert Enforcer.model_validate_json(enforcer.model_dump_json()) == enforcer
