from __future__ import annotations

# Standard library imports
import json
import logging
import shlex
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterError, SEAdapterHookEventUnreadable
from hscaffold.model.extension.adapter.ai.hook.answer.answer import HookAnswer
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookKind, HookMode, HookName, HookVerdict
from tests.extension.adapter.ai.hook.stand_in_mapping import StandInHookMapping
from tests.extension.adapter.ai.stub_ai_tool import StubAiToolAdapter


class TestMapping:
    @staticmethod
    def _text(cwd: Path, tool_name: Optional[str] = None, **tool_input: JsonValue) -> str:
        data: Dict[str, JsonValue] = {"cwd": str(cwd)}
        if tool_name is not None:
            data["tool_name"] = tool_name
        if tool_input:
            data["tool_input"] = dict(tool_input)
        return json.dumps(data)

    @staticmethod
    def _variant(shell_only: bool = True, status_lack: bool = True) -> Type[HookMapping]:
        attributes: Dict[str, Union[bool, Optional[Tuple[str, str]]]] = {
            "SHELL_EVENTS_ONLY": shell_only,
            "STATUS_LINE_LACK": StandInHookMapping.STATUS_LINE_LACK if status_lack else None,
        }
        return type("VariantHookMapping", (StandInHookMapping,), attributes)

    def test_the_contract_constants_are_the_defaults_of_the_base(self) -> None:
        assert HookMapping.CONTRACT_VERSION == "1"
        assert HookMapping.REFUSAL_CODE == 2
        assert HookMapping.LACKS == {}
        assert HookMapping.STATUS_LINE_LACK is None
        assert HookMapping.SHELL_EVENTS_ONLY is True

    @pytest.mark.parametrize("name", list(HookName))
    def test_every_hook_name_has_a_wiring_or_a_lack(self, name: HookName) -> None:
        entry = StandInHookMapping().hook_event(name)
        assert isinstance(entry, HookWiring if name in StandInHookMapping.WIRINGS else Lack)

    def test_a_wired_hook_gives_its_event_and_matcher(self) -> None:
        mapping = StandInHookMapping()
        assert mapping.hook_event(HookName.GUARD_GIT) == HookWiring(event="BeforeShell", matcher="shell")
        assert mapping.hook_event(HookName.GUARD_CONFIRM) == HookWiring(event="BeforeShell", matcher="shell")
        assert mapping.hook_event(HookName.GUARD_ROLE) == HookWiring(event="BeforeAny", matcher=None)

    def test_a_lacking_hook_gives_a_lack_for_the_hooks_capability(self) -> None:
        lack = StandInHookMapping().hook_event(HookName.CHECK_TOUCHED)
        assert lack == Lack(
            capability=AdapterCapability.HOOKS,
            replacement="The orchestrator checks at hand-back.",
            message="The stand-in has no stop event.",
        )

    def test_a_hook_neither_wired_nor_lacking_is_refused_after_an_error_log(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        wirings = {name: wiring for name, wiring in StandInHookMapping.WIRINGS.items() if name != HookName.GUARD_ROLE}
        incomplete = type("IncompleteHookMapping", (StandInHookMapping,), {"WIRINGS": wirings})
        with caplog.at_level(logging.DEBUG), pytest.raises(SEAdapterError):
            incomplete().hook_event(HookName.GUARD_ROLE)
        assert [record for record in caplog.records if record.levelno == logging.ERROR]

    def test_hook_lacks_of_an_incomplete_mapping_is_refused(self) -> None:
        wirings = {name: wiring for name, wiring in StandInHookMapping.WIRINGS.items() if name != HookName.GUARD_ROLE}
        incomplete = type("IncompleteHookMapping", (StandInHookMapping,), {"WIRINGS": wirings})
        with pytest.raises(SEAdapterError):
            incomplete().hook_lacks()

    def test_hook_lacks_lists_the_lacks_then_the_status_lines(self) -> None:
        lacks = StandInHookMapping().hook_lacks()
        assert [lack.message for lack in lacks] == [
            "The stand-in has no stop event.",
            HookMapping.DEFAULT_LACKS[HookName.NOTIFY][1],
            "The stand-in has no session event.",
            "The stand-in has no status line.",
        ]
        assert {lack.capability for lack in lacks} == {AdapterCapability.HOOKS}
        assert lacks[-1].replacement == "Run the status command."

    def test_hook_lacks_has_no_status_line_lack_when_the_tool_has_a_status_line(self) -> None:
        lacks = self._variant(status_lack=False)().hook_lacks()
        assert len(lacks) == 3

    @pytest.mark.parametrize(
        ("name", "kind"),
        [
            (HookName.GUARD_GIT, HookKind.BEFORE_SHELL),
            (HookName.GUARD_CONFIRM, HookKind.BEFORE_SHELL),
            (HookName.GUARD_OWNERSHIP, HookKind.BEFORE_WRITE),
            (HookName.FORMAT_EDITED, HookKind.AFTER_WRITE),
            (HookName.CHECK_TOUCHED, HookKind.AGENT_STOP),
            (HookName.SYNC_BRANCHES, HookKind.SESSION_START),
            (HookName.GUARD_ROLE, HookKind.BEFORE_TOOL),
        ],
    )
    def test_read_event_reads_each_kind_of_event(self, tmp_path: Path, name: HookName, kind: HookKind) -> None:
        text = self._text(tmp_path, "Tool", command="git status", file_path=str(tmp_path / "a.py"))
        event = StandInHookMapping().read_event(name, text)
        assert event.name == name
        assert event.kind == kind
        assert event.tool == "stand-in"
        assert event.cwd == str(tmp_path)
        assert event.mode == HookMode.LOCAL

    def test_read_event_keeps_the_mode_it_is_given(self, tmp_path: Path) -> None:
        event = StandInHookMapping().read_event(HookName.CHECK_TOUCHED, self._text(tmp_path), HookMode.CI)
        assert event.mode == HookMode.CI

    def test_read_event_reads_the_agent_the_tool_name_and_the_command(self, tmp_path: Path) -> None:
        data: Dict[str, JsonValue] = {
            "cwd": str(tmp_path),
            "agent_id": "agent-7",
            "tool_name": "Bash",
            "tool_input": {"command": "git status"},
        }
        event = StandInHookMapping().read_event(HookName.GUARD_ROLE, json.dumps(data))
        assert event.agent_id == "agent-7"
        assert event.tool_name == "Bash"
        assert event.command == "git status"

    def test_an_event_without_an_agent_has_none(self, tmp_path: Path) -> None:
        event = StandInHookMapping().read_event(HookName.CHECK_TOUCHED, self._text(tmp_path))
        assert event.agent_id is None
        assert event.command is None
        assert event.paths == []

    def test_a_command_given_as_a_list_of_words_is_joined_as_a_shell_would(self, tmp_path: Path) -> None:
        words = ["git", "commit", "-m", "a message with spaces"]
        given: List[JsonValue] = list(words)
        event = StandInHookMapping().read_event(HookName.GUARD_GIT, self._text(tmp_path, command=given))
        assert event.command == shlex.join(words)

    @pytest.mark.parametrize("key", ["file_path", "notebook_path"])
    def test_a_path_inside_the_working_folder_is_relative_and_posix(self, tmp_path: Path, key: str) -> None:
        target = tmp_path / "src" / "pkg" / "a.py"
        text = self._text(tmp_path, **{key: str(target)})
        event = StandInHookMapping().read_event(HookName.GUARD_OWNERSHIP, text)
        assert event.paths == ["src/pkg/a.py"]

    def test_a_relative_path_stays_relative(self, tmp_path: Path) -> None:
        event = StandInHookMapping().read_event(HookName.FORMAT_EDITED, self._text(tmp_path, file_path="src/a.py"))
        assert event.paths == ["src/a.py"]

    def test_a_path_outside_the_working_folder_is_dropped_after_a_write(self, tmp_path: Path) -> None:
        (tmp_path / "project").mkdir()
        text = self._text(tmp_path / "project", file_path=str(tmp_path / "other" / "a.py"))
        event = StandInHookMapping().read_event(HookName.FORMAT_EDITED, text)
        assert event.paths == []

    def test_a_path_outside_the_working_folder_is_kept_with_its_parents_before_a_write(self, tmp_path: Path) -> None:
        (tmp_path / "project").mkdir()
        text = self._text(tmp_path / "project", file_path=str(tmp_path / "other" / "a.py"))
        event = StandInHookMapping().read_event(HookName.GUARD_OWNERSHIP, text)
        assert event.paths == ["../other/a.py"]

    @pytest.mark.parametrize(
        "text",
        ["", "not json", "{", "[1, 2]", '"text"', "42", "null"],
    )
    def test_a_text_that_is_no_json_object_is_unreadable(self, text: str) -> None:
        with pytest.raises(SEAdapterHookEventUnreadable):
            StandInHookMapping().read_event(HookName.CHECK_TOUCHED, text)

    @pytest.mark.parametrize("name", list(HookName))
    def test_an_event_without_a_working_folder_is_unreadable(self, name: HookName) -> None:
        text = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls", "file_path": "a.py"}})
        with pytest.raises(SEAdapterHookEventUnreadable):
            StandInHookMapping().read_event(name, text)

    def test_a_git_guard_without_a_command_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEAdapterHookEventUnreadable):
            StandInHookMapping().read_event(HookName.GUARD_GIT, self._text(tmp_path, "Bash"))

    def test_a_confirm_guard_without_a_command_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEAdapterHookEventUnreadable):
            StandInHookMapping().read_event(HookName.GUARD_CONFIRM, self._text(tmp_path, "Bash"))

    def test_an_ownership_guard_without_a_path_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEAdapterHookEventUnreadable):
            StandInHookMapping().read_event(HookName.GUARD_OWNERSHIP, self._text(tmp_path, "Write"))

    def test_a_role_guard_without_a_tool_name_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEAdapterHookEventUnreadable):
            StandInHookMapping().read_event(HookName.GUARD_ROLE, self._text(tmp_path, command="ls"))

    def test_a_tool_whose_git_event_is_no_shell_gives_a_command_of_none(self, tmp_path: Path) -> None:
        mapping = self._variant(shell_only=False)()
        event = mapping.read_event(HookName.GUARD_GIT, self._text(tmp_path, "Write", file_path="a.py"))
        assert event.command is None

    def test_a_tool_whose_git_event_is_no_shell_still_reads_a_command_it_is_given(self, tmp_path: Path) -> None:
        mapping = self._variant(shell_only=False)()
        event = mapping.read_event(HookName.GUARD_GIT, self._text(tmp_path, command="git status"))
        assert event.command == "git status"

    def test_an_unreadable_event_is_logged_at_error_without_any_value(
        self, caplog: pytest.LogCaptureFixture, tmp_path: Path
    ) -> None:
        secret = "s3cr3t-token-value"
        text = json.dumps({"cwd": str(tmp_path), "agent_id": secret, "tool_input": {"file_path": secret}})
        with caplog.at_level(logging.DEBUG), pytest.raises(SEAdapterHookEventUnreadable):
            StandInHookMapping().read_event(HookName.GUARD_GIT, text)
        assert [record for record in caplog.records if record.levelno == logging.ERROR]
        assert secret not in caplog.text

    def test_a_broken_text_is_logged_at_error_without_its_content(self, caplog: pytest.LogCaptureFixture) -> None:
        secret = "s3cr3t-token-value"
        with caplog.at_level(logging.DEBUG), pytest.raises(SEAdapterHookEventUnreadable):
            StandInHookMapping().read_event(HookName.CHECK_TOUCHED, "{" + secret)
        assert [record for record in caplog.records if record.levelno == logging.ERROR]
        assert secret not in caplog.text

    def test_a_readable_event_logs_none_of_its_values(self, caplog: pytest.LogCaptureFixture, tmp_path: Path) -> None:
        text = self._text(tmp_path, "Bash", command="echo s3cr3t-command", file_path="s3cr3t-file.py")
        with caplog.at_level(logging.DEBUG):
            StandInHookMapping().read_event(HookName.GUARD_GIT, text)
        assert "s3cr3t" not in caplog.text

    def test_the_input_is_the_object_under_tool_input(self) -> None:
        mapping = StandInHookMapping()
        assert mapping._input({"tool_input": {"command": "ls"}}) == {"command": "ls"}

    @pytest.mark.parametrize("data", [{}, {"tool_input": None}, {"tool_input": "text"}, {"tool_input": [1]}])
    def test_the_input_is_empty_when_there_is_no_object(self, data: Dict[str, JsonValue]) -> None:
        assert StandInHookMapping()._input(data) == {}

    def test_the_working_folder_is_the_string_under_cwd(self) -> None:
        mapping = StandInHookMapping()
        assert mapping._cwd({"cwd": "/work"}) == "/work"
        assert mapping._cwd({}) is None

    @pytest.mark.parametrize(
        ("verdict", "messages", "exit_code", "stderr"),
        [
            (HookVerdict.ALLOW, [], 0, ""),
            (HookVerdict.REFUSE, ["Rule broken.", "Use the allowed way."], 2, "Rule broken.\nUse the allowed way.\n"),
            (HookVerdict.REPORT, ["One failure."], 2, "One failure.\n"),
        ],
    )
    def test_write_decision_answers_each_verdict(
        self, verdict: HookVerdict, messages: List[str], exit_code: int, stderr: str
    ) -> None:
        answer = StandInHookMapping().write_decision(HookDecision(verdict=verdict, messages=messages))
        assert answer == HookAnswer(exit_code=exit_code, stdout="", stderr=stderr)

    def test_the_refusal_code_is_the_one_the_class_declares(self) -> None:
        answer = StandInHookMapping().write_decision(HookDecision(verdict=HookVerdict.REFUSE, messages=["No."]))
        assert answer.exit_code == StandInHookMapping.REFUSAL_CODE

    def test_the_existing_stub_adapter_has_no_hook_mapping(self) -> None:
        assert StubAiToolAdapter().hook_mapping() is None

    def test_the_tool_id_is_the_one_the_mapping_sets(self, tmp_path: Path) -> None:
        event = StandInHookMapping().read_event(HookName.CHECK_TOUCHED, self._text(tmp_path))
        assert event.tool == StandInHookMapping.TOOL_ID
