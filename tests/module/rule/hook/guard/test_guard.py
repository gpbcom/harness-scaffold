from __future__ import annotations

import logging
from pathlib import Path
from typing import Type

import pytest

from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from hscaffold.module.rule.hook.guard.guard import GuardHook
from hscaffold.module.rule.hook.hook import Hook
from tests.module.rule.hook.guard.stand_in_guard import StandInGuard


class TestGuardHook:
    def test_a_guard_is_a_hook(self) -> None:
        assert issubclass(GuardHook, Hook)

    def test_a_guard_fails_closed(self) -> None:
        assert GuardHook.FAILS_CLOSED is True

    def test_a_guard_has_a_time_limit_under_the_ten_seconds_of_the_settings(self) -> None:
        assert GuardHook.TIME_LIMIT_S is not None
        assert 0 < GuardHook.TIME_LIMIT_S < 10

    def test_a_guard_reads_the_rules_module_and_harness_yaml(self) -> None:
        assert GuardHook.MODULE == "rules"
        assert GuardHook.CONFIG_FILE == "harness.yaml"

    def test_the_guard_base_stays_abstract(self) -> None:
        with pytest.raises(TypeError):
            GuardHook()  # type: ignore[abstract]

    @pytest.mark.parametrize("hook", [FormatEditedHook, CheckTouchedHook, Hook])
    def test_the_other_hooks_fail_open_and_keep_the_rules_module(self, hook: Type[Hook]) -> None:
        assert hook.FAILS_CLOSED is False
        assert hook.TIME_LIMIT_S is None
        assert hook.MODULE == "rules"

    def test_a_refusal_has_the_refuse_verdict(self) -> None:
        decision = StandInGuard().refuse("git push", "no push", "git status")

        assert decision.verdict == HookVerdict.REFUSE

    def test_a_refusal_holds_what_was_refused_the_rule_and_the_allowed_way(self) -> None:
        decision = StandInGuard().refuse("git push", "no push", "git status")

        assert decision.messages == ["git push", "Rule: no push", "Allowed: git status"]

    def test_a_refusal_is_logged_at_info(self, caplog: pytest.LogCaptureFixture) -> None:
        guard = StandInGuard(logging.getLogger("guard-test"))

        with caplog.at_level(logging.DEBUG, logger="guard-test"):
            guard.refuse("git push", "no push", "git status")

        assert [record.levelno for record in caplog.records if record.name == "guard-test"].count(logging.INFO) >= 1

    def test_an_allowance_has_the_allow_verdict_and_no_message(self) -> None:
        decision = StandInGuard().allow()

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_an_allowance_carries_its_messages(self) -> None:
        decision = StandInGuard().allow(["a note", "another"])

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == ["a note", "another"]

    def test_the_project_root_is_the_nearest_folder_upwards_holding_harness_yaml(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("", encoding="utf-8")
        (tmp_path / "a" / "b").mkdir(parents=True)

        assert StandInGuard().root(str(tmp_path / "a" / "b")) == tmp_path

    def test_the_nearest_harness_yaml_wins(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("", encoding="utf-8")
        (tmp_path / "a" / "b").mkdir(parents=True)
        (tmp_path / "a" / "harness.yaml").write_text("", encoding="utf-8")

        assert StandInGuard().root(str(tmp_path / "a" / "b")) == tmp_path / "a"

    def test_the_folder_itself_is_the_root_when_it_holds_harness_yaml(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("", encoding="utf-8")

        assert StandInGuard().root(str(tmp_path)) == tmp_path

    def test_the_given_folder_is_the_root_when_no_harness_yaml_is_found(self, tmp_path: Path) -> None:
        folder = tmp_path / "a"
        folder.mkdir()

        assert StandInGuard().root(str(folder)) == folder
