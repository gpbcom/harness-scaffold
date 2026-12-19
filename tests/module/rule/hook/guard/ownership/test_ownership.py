from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.module.rule.hook.guard.ownership.ownership import GuardOwnershipHook
from tests.module.rule.hook.guard.ownership.helpers import (
    a_layout,
    a_worktree,
    event,
    plan_folder,
    write_cyclic_plan,
    write_plan,
)


def decide(cwd: Path, paths: List[str]) -> HookDecision:
    return asyncio.run(GuardOwnershipHook().decide(event(cwd, paths), RuleHooksConfig()))


class TestGuardOwnershipHook:
    def test_it_is_the_ownership_hook_of_the_tickets_module_that_fails_closed(self) -> None:
        assert GuardOwnershipHook.NAME == HookName.GUARD_OWNERSHIP
        assert GuardOwnershipHook.MODULE == "tickets"
        assert GuardOwnershipHook.FAILS_CLOSED is True
        assert GuardOwnershipHook.TIME_LIMIT_S == 9.0

    def test_a_file_of_another_task_of_the_wave_is_refused_with_its_owner_and_the_allowed_way(
        self, tmp_path: Path
    ) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)
        worktree = a_worktree(layout, "K02")

        decision = decide(worktree, ["src/a.py"])

        assert decision.verdict == HookVerdict.REFUSE
        assert len(decision.messages) == 3
        assert "src/a.py" in decision.messages[0]
        assert "K01" in decision.messages[0]
        assert "BR-F5-03" in decision.messages[1]
        assert decision.messages[1].startswith("Rule: ")
        assert decision.messages[2].startswith("Allowed: ")
        assert "blocked" in decision.messages[2]

    def test_a_file_of_the_task_itself_is_allowed(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)

        decision = decide(a_worktree(layout, "K02"), ["src/b.py"])

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_a_file_under_a_folder_another_task_owns_is_refused(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)

        decision = decide(a_worktree(layout, "K02"), ["src/pkg/deep/module.py"])

        assert decision.verdict == HookVerdict.REFUSE
        assert "K01" in decision.messages[0]

    @pytest.mark.parametrize("path", ["src/c.py", "src/nobody.py", "README.md"])
    def test_a_file_of_a_task_of_another_wave_or_of_no_task_is_allowed(self, tmp_path: Path, path: str) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)

        decision = decide(a_worktree(layout, "K02"), [path])

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_a_working_folder_below_the_worktree_root_is_judged_from_the_root(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)
        cwd = a_worktree(layout, "K02") / "src" / "pkg"
        cwd.mkdir(parents=True)

        assert decide(cwd, ["tool.py"]).verdict == HookVerdict.REFUSE
        assert decide(cwd, ["../b.py"]).verdict == HookVerdict.ALLOW

    def test_a_path_that_leaves_the_working_folder_but_stays_in_the_worktree_is_judged(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)
        cwd = a_worktree(layout, "K02") / "docs" / "deep"
        cwd.mkdir(parents=True)

        refused = decide(cwd, ["../../src/a.py"])
        allowed = decide(cwd, ["../../src/b.py"])

        assert refused.verdict == HookVerdict.REFUSE
        assert "K01" in refused.messages[0]
        assert allowed.verdict == HookVerdict.ALLOW

    def test_a_path_into_the_main_checkout_is_judged_the_same_way(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)
        worktree = a_worktree(layout, "K02")

        refused = decide(worktree, [(layout.checkout / "src" / "a.py").as_posix()])
        allowed = decide(worktree, [(layout.checkout / "src" / "b.py").as_posix()])
        parent = decide(worktree, ["../../project/src/pkg/x.py"])

        assert refused.verdict == HookVerdict.REFUSE
        assert "K01" in refused.messages[0]
        assert allowed.verdict == HookVerdict.ALLOW
        assert parent.verdict == HookVerdict.REFUSE

    def test_a_path_outside_the_worktree_and_the_checkout_is_allowed(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)
        worktree = a_worktree(layout, "K02")

        decision = decide(worktree, [(layout.outside / "src" / "a.py").as_posix(), "../../elsewhere/src/a.py"])

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_one_refused_path_among_several_refuses_the_event(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)

        decision = decide(a_worktree(layout, "K02"), ["src/b.py", "src/c.py", "src/a.py"])

        assert decision.verdict == HookVerdict.REFUSE
        assert "src/a.py" in decision.messages[0]

    def test_a_working_folder_in_no_worker_worktree_is_allowed_with_one_message(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)

        decision = decide(layout.checkout, ["src/a.py"])

        assert decision.verdict == HookVerdict.ALLOW
        assert len(decision.messages) == 1

    def test_a_ticket_with_no_plan_is_allowed_and_says_the_plan_does_not_exist_yet(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        plan_folder(layout)

        decision = decide(a_worktree(layout, "K02"), ["src/a.py"])

        assert decision.verdict == HookVerdict.ALLOW
        assert len(decision.messages) == 1
        assert "the wave plan does not exist yet" in decision.messages[0]

    def test_a_task_that_is_not_in_the_plan_is_allowed_with_one_message(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_plan(layout)

        decision = decide(a_worktree(layout, "K09"), ["src/a.py"])

        assert decision.verdict == HookVerdict.ALLOW
        assert len(decision.messages) == 1
        assert "K09" in decision.messages[0]

    def test_a_plan_that_cannot_be_read_is_refused_naming_the_rule(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        (plan_folder(layout) / "PLAN.md").write_text("Nothing to read here.\n", encoding="utf-8")

        decision = decide(a_worktree(layout, "K02"), ["src/b.py"])

        assert decision.verdict == HookVerdict.REFUSE
        assert any("BR-F5-03" in message for message in decision.messages)

    def test_a_plan_the_task_graph_refuses_is_refused_naming_the_rule(self, tmp_path: Path) -> None:
        layout = a_layout(tmp_path)
        write_cyclic_plan(layout)

        decision = decide(a_worktree(layout, "K02"), ["src/b.py"])

        assert decision.verdict == HookVerdict.REFUSE
        assert any("BR-F5-03" in message for message in decision.messages)
