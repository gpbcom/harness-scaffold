from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.approval.change.change import RequiredChange
from hscaffold.model.module.lifecycle.approval.change.enums import ChangeCaller
from hscaffold.model.module.lifecycle.approval.change.exception import (
    SEInvalidRequiredChangeException,
    SERequiredChangeInvalidCaller,
    SERequiredChangeInvalidCallerKind,
    SERequiredChangeInvalidContent,
    SERequiredChangeInvalidFile,
    SERequiredChangeInvalidSummary,
    SERequiredChangeOutsideHarness,
)


def a_file(path: str = ".claude/settings.json") -> ManagedFile:
    return ManagedFile(path=path, tool="claude-code", kind=ManagedFileKind.PERMISSIONS, template="claude/settings.json")


def a_data(path: str = ".claude/settings.json") -> Dict[str, JsonValue]:
    return {
        "file": a_file(path).model_dump(mode="json"),
        "content": "{}\n",
        "summary": "Adds the permissions.",
        "caller": "no-force-push",
        "caller_kind": "rule",
    }


class TestRequiredChange:
    def test_defaults(self) -> None:
        for field in ("file", "content", "summary", "caller", "caller_kind"):
            data = a_data()
            del data[field]

            with pytest.raises(ValidationError):
                RequiredChange.model_validate(data)

    def test_full_valid_construction(self) -> None:
        change = RequiredChange.model_validate(
            {
                "file": a_file(),
                "content": "  {}\n",
                "summary": "  Adds the permissions. ",
                "caller": " no-force-push ",
                "caller_kind": " pack ",
            }
        )

        assert change.file == a_file()
        assert change.content == "  {}\n"
        assert change.summary == "Adds the permissions."
        assert change.caller == "no-force-push"
        assert change.caller_kind == ChangeCaller.PACK

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("file", SERequiredChangeInvalidFile),
            ("content", SERequiredChangeInvalidContent),
            ("summary", SERequiredChangeInvalidSummary),
            ("caller", SERequiredChangeInvalidCaller),
            ("caller_kind", SERequiredChangeInvalidCallerKind),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = None

        with pytest.raises(exception):
            RequiredChange.model_validate(data)

    @pytest.mark.parametrize("caller_kind", list(ChangeCaller))
    def test_every_caller_kind_is_accepted_by_member_and_by_value(self, caller_kind: ChangeCaller) -> None:
        data = a_data()
        data["caller_kind"] = caller_kind
        assert RequiredChange.model_validate(data).caller_kind == caller_kind
        data["caller_kind"] = caller_kind.value
        assert RequiredChange.model_validate(data).caller_kind == caller_kind

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("file", "a.md", SERequiredChangeInvalidFile),
            ("file", 5, SERequiredChangeInvalidFile),
            ("file", ["a"], SERequiredChangeInvalidFile),
            ("content", "", SERequiredChangeInvalidContent),
            ("content", "  \n ", SERequiredChangeInvalidContent),
            ("content", 5, SERequiredChangeInvalidContent),
            ("content", True, SERequiredChangeInvalidContent),
            ("summary", "", SERequiredChangeInvalidSummary),
            ("summary", "   ", SERequiredChangeInvalidSummary),
            ("summary", 5, SERequiredChangeInvalidSummary),
            ("summary", ["a"], SERequiredChangeInvalidSummary),
            ("caller", "", SERequiredChangeInvalidCaller),
            ("caller", "   ", SERequiredChangeInvalidCaller),
            ("caller", 5, SERequiredChangeInvalidCaller),
            ("caller", True, SERequiredChangeInvalidCaller),
            ("caller_kind", "unknown", SERequiredChangeInvalidCallerKind),
            ("caller_kind", "", SERequiredChangeInvalidCallerKind),
            ("caller_kind", 5, SERequiredChangeInvalidCallerKind),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            RequiredChange.model_validate(data)

    @pytest.mark.parametrize(
        "path", ["src/app.py", "opencode.json", "harness.yaml", "docs/.claude/a.md", "claude/a.md", ".git/config"]
    )
    def test_a_path_outside_the_harness_folders_is_refused(self, path: str) -> None:
        with pytest.raises(SERequiredChangeOutsideHarness):
            RequiredChange.model_validate(a_data(path))

    @pytest.mark.parametrize("folder", list(RequiredChange.HARNESS_FOLDERS))
    def test_a_path_inside_each_harness_folder_is_accepted(self, folder: str) -> None:
        change = RequiredChange.model_validate(a_data(f"{folder}a.json"))

        assert change.file.path == f"{folder}a.json"

    @pytest.mark.parametrize("folder", [".codex/", ".gemini/", ".cursor/", ".grok/", ".agents/", ".opencode/"])
    def test_a_required_file_in_the_folder_of_each_ai_tool_is_accepted(self, folder: str) -> None:
        change = RequiredChange.model_validate(a_data(f"{folder}a.json"))

        assert change.file.path == f"{folder}a.json"

    def test_the_harness_folders_are_those_of_every_ai_tool_and_of_the_git_hooks(self) -> None:
        assert RequiredChange.HARNESS_FOLDERS == (
            ".claude/",
            ".codex/",
            ".gemini/",
            ".cursor/",
            ".grok/",
            ".agents/",
            ".opencode/",
            ".github/",
            ".githooks/",
            ".husky/",
            ".git/hooks/",
        )

    @pytest.mark.parametrize(
        "exception",
        [
            SERequiredChangeInvalidCaller,
            SERequiredChangeInvalidCallerKind,
            SERequiredChangeInvalidContent,
            SERequiredChangeInvalidFile,
            SERequiredChangeInvalidSummary,
            SERequiredChangeOutsideHarness,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRequiredChangeException)
        assert issubclass(SEInvalidRequiredChangeException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RequiredChange.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        change = RequiredChange.model_validate(a_data())

        with pytest.raises(ValidationError):
            change.summary = "other"

    def test_round_trip(self) -> None:
        change = RequiredChange.model_validate(a_data())

        assert RequiredChange.model_validate(change.model_dump()) == change
        assert RequiredChange.model_validate_json(change.model_dump_json()) == change
