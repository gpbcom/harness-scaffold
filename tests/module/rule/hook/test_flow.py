from __future__ import annotations

import io
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookMode, HookName, HookVerdict
from hscaffold.module.rule.hook.exception import SEHookUnknownError
from hscaffold.module.rule.hook.flow import HookFlow
from tests.module.rule.hook.stand_in_hook import StandInHook

ALL_NAMES = [
    "check-touched",
    "format-edited",
    "guard-confirm",
    "guard-git",
    "guard-ownership",
    "guard-role",
    "notify",
    "sync-branches",
]


class TestHookFlow:
    NAME = "format-edited"

    @pytest.fixture(autouse=True)
    def _in_a_folder(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)

    @staticmethod
    def write_config(
        root: Path,
        modules: Optional[Dict[str, bool]] = None,
        hooks: Optional[Dict[str, int]] = None,
        tools: Optional[List[str]] = None,
    ) -> None:
        module_flags: Dict[str, JsonValue] = {**(modules if modules is not None else {"rules": True})}
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": tool, "scope": "project"} for tool in (tools or ["claude-code"])],
            "modules": module_flags,
        }
        if hooks is not None:
            hook_flags: Dict[str, JsonValue] = {**hooks}
            data["rules"] = {"hooks": hook_flags}
        (root / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def run(
        self,
        cwd: Path,
        verdict: HookVerdict = HookVerdict.ALLOW,
        messages: Optional[List[str]] = None,
        raw: Optional[str] = None,
        fails_closed: bool = False,
        time_limit_s: Optional[float] = None,
        delay_s: float = 0.0,
        module: str = "rules",
    ) -> Tuple[ExitCode, StandInHook, str]:
        hook = StandInHook(
            HookName(self.NAME),
            HookDecision(verdict=verdict, messages=messages or []),
            fails_closed=fails_closed,
            time_limit_s=time_limit_s,
            delay_s=delay_s,
            module=module,
        )
        text = raw if raw is not None else json.dumps({"cwd": str(cwd)})
        err = io.StringIO()
        flow = HookFlow([hook], source=io.StringIO(text), out=io.StringIO(), err=err)
        code = flow.answer(self.NAME, False, "claude", HookMode.LOCAL)
        return code, hook, err.getvalue()

    def listing(self) -> List[str]:
        out = io.StringIO()
        flow = HookFlow(source=io.StringIO(""), out=out, err=io.StringIO())
        assert flow.answer(None, True, "claude", HookMode.LOCAL) == ExitCode.SUCCESS
        return out.getvalue().splitlines()

    def test_the_default_hooks_are_the_eight_of_the_catalogue(self) -> None:
        assert HookFlow().names() == ALL_NAMES

    def test_guard_confirm_refuses_an_agent_yes_through_the_tool_mapping(self, tmp_path: Path) -> None:
        raw = json.dumps(
            {"cwd": str(tmp_path), "tool_name": "Bash", "tool_input": {"command": "hscaffold upgrade --yes"}}
        )
        err = io.StringIO()
        flow = HookFlow(source=io.StringIO(raw), out=io.StringIO(), err=err)

        code = flow.answer("guard-confirm", False, "claude-code", HookMode.LOCAL)

        assert code == ExitCode.USAGE
        assert "Refused:" in err.getvalue()
        assert "BR-F3-08" in err.getvalue()

    def test_the_config_file_is_harness_yaml(self) -> None:
        assert HookFlow.CONFIG_FILE == "harness.yaml"

    def test_list_writes_one_sorted_line_per_hook_without_a_configuration(self) -> None:
        lines = self.listing()

        assert [line.split()[0] for line in lines] == ALL_NAMES
        assert all(len(line.split()) == 2 for line in lines)

    def test_list_names_the_module_of_each_hook(self) -> None:
        modules = {line.split()[0]: line.split()[1] for line in self.listing()}

        assert modules["check-touched"] == "rules"
        assert modules["format-edited"] == "rules"
        assert modules["guard-git"] == "board"
        assert modules["guard-confirm"] == "tickets"
        assert modules["guard-role"] == "tickets"
        assert modules["notify"] == "rules"
        assert set(modules.values()) <= {"rules", "tickets", "board"}

    def test_list_gives_the_event_or_the_lack_of_each_tool_of_the_configuration(self, tmp_path: Path) -> None:
        self.write_config(tmp_path, tools=["claude-code", "codex", "antigravity"])

        lines = self.listing()
        by_name = {line.split()[0]: line for line in lines if not line.startswith("status-line")}

        assert "  claude-code: PreToolUse" in by_name["guard-git"]
        assert "  codex: PreToolUse" in by_name["guard-git"]
        assert "  claude-code: SubagentStop" in by_name["check-touched"]
        assert "  codex: not available, " in by_name["check-touched"]
        assert "  codex: not available, " in by_name["guard-ownership"]
        assert "  antigravity: not available" in by_name["guard-git"]
        assert "  claude-code: Notification" in by_name["notify"]
        assert "  codex: not available, " in by_name["notify"]
        assert by_name["guard-git"].index("claude-code") < by_name["guard-git"].index("codex")
        assert by_name["guard-git"].index("codex") < by_name["guard-git"].index("antigravity")

    def test_list_ends_with_the_status_line_of_a_tool_that_has_none(self, tmp_path: Path) -> None:
        self.write_config(tmp_path, tools=["claude-code", "codex"])

        lines = self.listing()

        assert [line.split()[0] for line in lines[:8]] == ALL_NAMES
        assert lines[8:] == [line for line in lines[8:] if line.startswith("status-line  codex: not available, ")]
        assert len(lines) > 8

    def test_list_gives_no_tool_when_the_configuration_is_unusable(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("project: [unclosed", encoding="utf-8")

        lines = self.listing()

        assert len(lines) == 8
        assert all(len(line.split()) == 2 for line in lines)

    @pytest.mark.parametrize("name", ["nope", None])
    def test_an_unknown_name_is_refused_with_the_known_hooks(self, name: Optional[str]) -> None:
        flow = HookFlow(source=io.StringIO(""), out=io.StringIO(), err=io.StringIO())

        with pytest.raises(SEHookUnknownError) as raised:
            flow.answer(name, False, "claude", HookMode.LOCAL)

        for known in ALL_NAMES:
            assert known in raised.value.cause
        assert raised.value.EXIT_CODE == ExitCode.USAGE

    def test_an_unreadable_event_fails_open_for_a_hook_that_does_not_fail_closed(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.WARNING):
            code, hook, err = self.run(tmp_path, raw="{broken")

        assert code == ExitCode.SUCCESS
        assert hook.events == []
        assert err == ""
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_an_unreadable_event_refuses_for_a_hook_that_fails_closed(self, tmp_path: Path) -> None:
        code, hook, err = self.run(tmp_path, raw="{broken", fails_closed=True)

        assert code == ExitCode.USAGE
        assert hook.events == []
        assert "could not be read" in err
        assert self.NAME in err
        assert "REQ-T13-02" in err

    def test_a_hook_past_its_limit_fails_open_for_a_hook_that_does_not_fail_closed(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.WARNING):
            code, _, err = self.run(tmp_path, HookVerdict.REFUSE, ["no"], time_limit_s=0.05, delay_s=2.0)

        assert code == ExitCode.SUCCESS
        assert "no" not in err.splitlines()
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_hook_past_its_limit_refuses_for_a_hook_that_fails_closed(self, tmp_path: Path) -> None:
        code, _, err = self.run(tmp_path, time_limit_s=0.05, delay_s=2.0, fails_closed=True)

        assert code == ExitCode.USAGE
        assert "ran past its limit" in err
        assert self.NAME in err
        assert "REQ-T13-02" in err

    def test_a_hook_within_its_limit_gives_its_decision(self, tmp_path: Path) -> None:
        code, hook, err = self.run(tmp_path, HookVerdict.REFUSE, ["fix this"], time_limit_s=5.0, delay_s=0.01)

        assert code == ExitCode.USAGE
        assert len(hook.events) == 1
        assert err == "fix this\n"

    def test_an_allow_decision_succeeds_and_writes_its_messages(self, tmp_path: Path) -> None:
        code, hook, err = self.run(tmp_path, HookVerdict.ALLOW, ["first", "second"])

        assert code == ExitCode.SUCCESS
        assert len(hook.events) == 1
        assert err == "first\nsecond\n"

    @pytest.mark.parametrize("verdict", [HookVerdict.REPORT, HookVerdict.REFUSE])
    def test_a_blocking_decision_returns_the_usage_code(self, tmp_path: Path, verdict: HookVerdict) -> None:
        code, _, err = self.run(tmp_path, verdict, ["fix this"])

        assert code == ExitCode.USAGE
        assert code == 2
        assert err == "fix this\n"

    def test_the_decision_is_written_as_the_mapping_gives_it(self, tmp_path: Path) -> None:
        hook = StandInHook(HookName.FORMAT_EDITED, HookDecision(verdict=HookVerdict.REFUSE, messages=["a", "b"]))
        out, err = io.StringIO(), io.StringIO()
        flow = HookFlow([hook], source=io.StringIO(json.dumps({"cwd": str(tmp_path)})), out=out, err=err)

        code = flow.answer(self.NAME, False, "claude-code", HookMode.LOCAL)

        assert code == 2
        assert err.getvalue() == "a\nb\n"
        assert out.getvalue() == ""

    def test_without_a_configuration_the_hook_gets_the_defaults(self, tmp_path: Path) -> None:
        _, hook, _ = self.run(tmp_path)

        assert hook.settings == [RuleHooksConfig()]

    def test_the_configured_settings_reach_the_hook(self, tmp_path: Path) -> None:
        self.write_config(tmp_path, hooks={"max-fix-rounds": 1})

        _, hook, _ = self.run(tmp_path)

        assert hook.settings[0].fix_rounds == 1

    def test_an_invalid_configuration_gives_the_defaults(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("project: [unclosed", encoding="utf-8")

        code, hook, _ = self.run(tmp_path)

        assert code == ExitCode.SUCCESS
        assert hook.settings == [RuleHooksConfig()]

    @pytest.mark.parametrize("module", ["rules", "tickets", "board"])
    def test_a_hook_whose_module_is_off_runs_nothing(self, tmp_path: Path, module: str) -> None:
        self.write_config(tmp_path, modules={module: False})

        code, hook, err = self.run(tmp_path, HookVerdict.REFUSE, ["no"], module=module, fails_closed=True)

        assert code == ExitCode.SUCCESS
        assert hook.events == []
        assert err == ""

    @pytest.mark.parametrize("module", ["rules", "tickets", "board"])
    def test_a_hook_whose_module_is_off_succeeds_on_an_unreadable_event(self, tmp_path: Path, module: str) -> None:
        self.write_config(tmp_path, modules={module: False})

        code, hook, err = self.run(tmp_path, raw="{broken", module=module, fails_closed=True)

        assert code == ExitCode.SUCCESS
        assert hook.events == []
        assert err == ""

    def test_another_module_that_is_off_does_not_stop_the_hook(self, tmp_path: Path) -> None:
        self.write_config(tmp_path, modules={"rules": True, "board": False})

        code, hook, _ = self.run(tmp_path, HookVerdict.REFUSE, ["no"], module="rules")

        assert code == ExitCode.USAGE
        assert len(hook.events) == 1
