from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.model.module.rule.hook.owner.owner import FailureOwners
from hscaffold.model.module.ticket.plan.holding.holding import TicketHolding
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from tests.module.rule.hook.check.helpers import GIT_REQUIRED, a_repository, git_dir_of, write_file


@GIT_REQUIRED
class TestOther:
    OWN_FILE = "src/app.py"
    OTHER_FILE = "src/other.py"
    HELD_FILE = "src/held/module.py"
    ROUNDS = 2

    @staticmethod
    def a_failing_check(tmp_path: Path, *lines: str) -> HookCheck:
        script = tmp_path / "printing.py"
        script.write_text(f"import sys\nprint({chr(10).join(lines)!r})\nsys.exit(1)\n", encoding="utf-8")
        return HookCheck(name="lint", pattern=r"\.py$", command=[sys.executable, str(script)])

    @staticmethod
    def an_error(path: str) -> str:
        return f"{path}:3: error: Incompatible return value type"

    def a_worktree(self, tmp_path: Path) -> Path:
        _, worktree = a_repository(tmp_path)
        write_file(worktree, self.OWN_FILE)
        return worktree

    def the_owners(self) -> FailureOwners:
        return FailureOwners(
            own=[self.OWN_FILE],
            other_files=[self.OTHER_FILE],
            open_tickets=[TicketHolding(ticket="T1.02", files=["src/held"])],
        )

    def decide(self, check: HookCheck, worktree: Path, owners: Optional[FailureOwners]) -> HookDecision:
        hook = CheckTouchedHook(sets=[HookSet(pack="python", checks=[check])], owners=owners)
        event = HookEvent(name=HookName.CHECK_TOUCHED, tool="claude-code", cwd=str(worktree), paths=[])
        settings = RuleHooksConfig.model_validate({"check": True, "max-fix-rounds": self.ROUNDS})
        return asyncio.run(hook.decide(event, settings))

    @staticmethod
    def others_note(path: str, holder: str) -> str:
        return CheckTouchedHook.OTHERS_NOTE.format(name="lint", note=f"{path} ({holder}): left to the done check.")

    @pytest.mark.parametrize(
        ("path", "holder"),
        [(OTHER_FILE, "another task"), (HELD_FILE, "T1.02")],
        ids=["another-task", "open-ticket"],
    )
    def test_a_failure_on_files_of_others_only_lets_the_worker_go(self, tmp_path: Path, path: str, holder: str) -> None:
        worktree = self.a_worktree(tmp_path)
        check = self.a_failing_check(tmp_path, self.an_error(path))

        decision = self.decide(check, worktree, self.the_owners())

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == [self.others_note(path, holder)]
        assert CheckTouchedHook().round_count(git_dir_of(worktree)) == 0

    def test_the_whole_output_is_judged_before_its_tail_is_kept(self, tmp_path: Path) -> None:
        worktree = self.a_worktree(tmp_path)
        noise = ["noise"] * (CheckTouchedHook.TAIL_LINES + 1)
        check = self.a_failing_check(tmp_path, self.an_error(self.OTHER_FILE), *noise)

        decision = self.decide(check, worktree, self.the_owners())

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == [self.others_note(self.OTHER_FILE, "another task")]

    @pytest.mark.parametrize(
        "paths",
        [[OTHER_FILE, OWN_FILE], [OWN_FILE, HELD_FILE], []],
        ids=["own-and-another-task", "own-and-open-ticket", "no-file-named"],
    )
    def test_a_failure_that_may_be_the_workers_is_reported_and_counts_a_round(
        self, tmp_path: Path, paths: List[str]
    ) -> None:
        worktree = self.a_worktree(tmp_path)
        lines = [self.an_error(path) for path in paths] or ["boom happened"]
        check = self.a_failing_check(tmp_path, *lines)

        decision = self.decide(check, worktree, self.the_owners())

        assert decision.verdict == HookVerdict.REPORT
        assert CheckTouchedHook.FIX_MESSAGE in decision.messages
        assert any(message.startswith("lint failed:") for message in decision.messages)
        assert CheckTouchedHook().round_count(git_dir_of(worktree)) == 1

    def test_the_worker_is_let_go_after_the_fix_rounds_of_its_own_failures(self, tmp_path: Path) -> None:
        worktree = self.a_worktree(tmp_path)
        check = self.a_failing_check(tmp_path, self.an_error(self.OWN_FILE))
        owners = self.the_owners()

        reported = [self.decide(check, worktree, owners).verdict for _ in range(self.ROUNDS)]
        last = self.decide(check, worktree, owners)

        assert reported == [HookVerdict.REPORT] * self.ROUNDS
        assert last.verdict == HookVerdict.ALLOW
        assert CheckTouchedHook.FIX_MESSAGE not in last.messages
        assert "Checks still failing (lint)" in "\n".join(last.messages)

    def test_every_failure_blocks_when_no_plan_can_be_read(self, tmp_path: Path) -> None:
        worktree = self.a_worktree(tmp_path)
        check = self.a_failing_check(tmp_path, self.an_error(self.OTHER_FILE))

        decision = self.decide(check, worktree, None)

        assert decision.verdict == HookVerdict.REPORT
        assert CheckTouchedHook.FIX_MESSAGE in decision.messages
        assert CheckTouchedHook().round_count(git_dir_of(worktree)) == 1
