from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.module.rule.hook.exception import SEHookUnknownError
from hscaffold.module.rule.hook.flow import HookFlow
from tests.module.rule.hook.stand_in_hook import StandInHook


class TestHookFlow:
    NAME = "format-edited"

    @staticmethod
    def write_config(root: Path, rules_module: bool = True, hooks: Optional[Dict[str, int]] = None) -> None:
        data = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"rules": rules_module},
        }
        if hooks is not None:
            data["rules"] = {"hooks": hooks}
        (root / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def run(
        self,
        cwd: Path,
        verdict: HookVerdict = HookVerdict.ALLOW,
        messages: Optional[List[str]] = None,
        raw: Optional[str] = None,
    ) -> Tuple[ExitCode, StandInHook, str]:
        hook = StandInHook(HookName(self.NAME), HookDecision(verdict=verdict, messages=messages or []))
        text = raw if raw is not None else json.dumps({"cwd": str(cwd)})
        err = io.StringIO()
        flow = HookFlow([hook], source=io.StringIO(text), out=io.StringIO(), err=err)
        code = flow.answer(self.NAME, False, "claude", "local")
        return code, hook, err.getvalue()

    def test_the_default_hooks_are_listed_by_name(self) -> None:
        assert HookFlow().names() == ["check-touched", "format-edited"]

    def test_list_writes_one_line_per_hook(self) -> None:
        out = io.StringIO()
        flow = HookFlow(source=io.StringIO(""), out=out, err=io.StringIO())

        code = flow.answer(None, True, "claude", "local")

        assert code == ExitCode.SUCCESS
        lines = out.getvalue().splitlines()
        assert len(lines) == 2
        assert lines[0].split() == ["check-touched", "rules"]
        assert lines[1].split() == ["format-edited", "rules"]

    @pytest.mark.parametrize("name", ["nope", None])
    def test_an_unknown_name_is_refused_with_the_known_hooks(self, name: Optional[str]) -> None:
        flow = HookFlow(source=io.StringIO(""), out=io.StringIO(), err=io.StringIO())

        with pytest.raises(SEHookUnknownError) as raised:
            flow.answer(name, False, "claude", "local")

        assert "check-touched" in raised.value.cause
        assert "format-edited" in raised.value.cause
        assert raised.value.exit_code == ExitCode.USAGE

    def test_an_unreadable_event_fails_open(self, tmp_path: Path) -> None:
        code, hook, _ = self.run(tmp_path, raw="{broken")

        assert code == ExitCode.SUCCESS
        assert hook.events == []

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

    def test_a_module_that_is_off_runs_no_hook(self, tmp_path: Path) -> None:
        self.write_config(tmp_path, rules_module=False)

        code, hook, _ = self.run(tmp_path, HookVerdict.REFUSE, ["no"])

        assert code == ExitCode.SUCCESS
        assert hook.events == []
