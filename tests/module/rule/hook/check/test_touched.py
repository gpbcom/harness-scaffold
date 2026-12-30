from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from tests.module.rule.hook.check.helpers import GIT_REQUIRED, a_repository, check_scripts, git_dir_of, write_file


@GIT_REQUIRED
class TestCheckTouchedHook:
    @staticmethod
    def a_check(
        command: List[str],
        pattern: str = r"\.py$",
        needs: Optional[List[str]] = None,
        cost_class: CostClass = CostClass.LIGHT,
    ) -> HookCheck:
        return HookCheck(name="lint", pattern=pattern, command=command, needs=needs or [], cost_class=cost_class)

    @staticmethod
    def text(decision: HookDecision) -> str:
        return "\n".join(decision.messages)

    def test_the_hook_is_named_check_touched(self) -> None:
        assert CheckTouchedHook.NAME == HookName.CHECK_TOUCHED

    @staticmethod
    def decide(
        check: HookCheck,
        cwd: Path,
        settings: Optional[RuleHooksConfig] = None,
        paths: Optional[List[str]] = None,
    ) -> HookDecision:
        hook = CheckTouchedHook(sets=[HookSet(pack="python", checks=[check])])
        event = HookEvent(name=HookName.CHECK_TOUCHED, tool="claude-code", cwd=str(cwd), paths=paths or [])
        return asyncio.run(
            hook.decide(event, settings or RuleHooksConfig.model_validate({"check": True, "max-fix-rounds": 2}))
        )

    def test_a_change_of_markdown_only_runs_nothing(self, tmp_path: Path) -> None:
        _, failing, _ = check_scripts(tmp_path)
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "docs/readme.md")

        decision = self.decide(self.a_check(failing), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert self.text(decision) == ""

    def test_a_failing_check_is_reported_the_first_two_times_then_the_worker_is_let_go(self, tmp_path: Path) -> None:
        _, failing, _ = check_scripts(tmp_path)
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        check = self.a_check(failing)

        first = self.decide(check, worktree)
        second = self.decide(check, worktree)
        third = self.decide(check, worktree)

        for decision in (first, second):
            assert decision.verdict == HookVerdict.REPORT
            assert "lint failed:" in self.text(decision)
            assert "boom happened" in self.text(decision)
            assert CheckTouchedHook.FIX_MESSAGE in decision.messages
        assert third.verdict == HookVerdict.ALLOW
        assert "Checks still failing (lint)" in self.text(third)
        assert CheckTouchedHook.FIX_MESSAGE not in third.messages

    def test_no_fix_round_lets_the_worker_go_at_once(self, tmp_path: Path) -> None:
        _, failing, _ = check_scripts(tmp_path)
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")

        decision = self.decide(
            self.a_check(failing), worktree, RuleHooksConfig.model_validate({"check": True, "max-fix-rounds": 0})
        )

        assert decision.verdict == HookVerdict.ALLOW
        assert "Checks still failing (lint)" in self.text(decision)

    def test_a_passing_run_resets_the_counter(self, tmp_path: Path) -> None:
        passing, failing, _ = check_scripts(tmp_path)
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        git_dir = git_dir_of(worktree)

        self.decide(self.a_check(failing), worktree)
        assert CheckTouchedHook().round_count(git_dir) == 1
        decision = self.decide(self.a_check(passing), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert CheckTouchedHook().round_count(git_dir) == 0

    def test_a_missing_executable_is_a_note_and_never_a_failure(self, tmp_path: Path) -> None:
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")

        decision = self.decide(self.a_check(["no-such-tool-hscaffold", "{files}"]), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert "no-such-tool-hscaffold is not installed, lint was not run." in self.text(decision)

    def test_a_heavy_check_runs_when_a_slot_is_free(self, tmp_path: Path) -> None:
        passing, _, arguments = check_scripts(tmp_path)
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")

        decision = self.decide(self.a_check([*passing, "{files}"], cost_class=CostClass.HEAVY), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert arguments.read_text(encoding="utf-8") == "src/app.py"

    def test_a_missing_needs_file_is_noted(self, tmp_path: Path) -> None:
        _, failing, _ = check_scripts(tmp_path)
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")

        decision = self.decide(self.a_check(failing, needs=["pyproject.toml"]), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert "lint skipped: pyproject.toml is missing." in self.text(decision)

    def test_a_disabled_check_runs_nothing(self, tmp_path: Path) -> None:
        _, failing, _ = check_scripts(tmp_path)
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")

        decision = self.decide(self.a_check(failing), worktree, RuleHooksConfig(check=False))

        assert decision.verdict == HookVerdict.ALLOW
        assert self.text(decision) == ""

    def test_an_event_in_the_main_checkout_is_allowed_without_a_message(self, tmp_path: Path) -> None:
        _, failing, _ = check_scripts(tmp_path)
        main, _ = a_repository(tmp_path)
        write_file(main, "src/app.py")

        decision = self.decide(self.a_check(failing), main)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_files_is_replaced_by_the_matched_paths_only(self, tmp_path: Path) -> None:
        passing, _, arguments = check_scripts(tmp_path)
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        write_file(worktree, "src/util.py")
        write_file(worktree, "docs/readme.md")

        decision = self.decide(self.a_check([*passing, "--flag", "{files}"]), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert arguments.read_text(encoding="utf-8").splitlines() == ["--flag", "src/app.py", "src/util.py"]
