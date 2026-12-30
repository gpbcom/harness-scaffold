from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot
from tests.module.rule.hook.check.helpers import GIT_REQUIRED, a_repository, write_file


@GIT_REQUIRED
class TestCheckTouchedHookSlot:
    SCRIPT: ClassVar[str] = (
        "import os, sys\n"
        "from pathlib import Path\n"
        "Path(sys.argv[1]).write_text(os.environ.get('HSCAFFOLD_HEAVY_SLOT', ''), encoding='utf-8')\n"
        "sys.exit(int(sys.argv[2]))\n"
    )
    HARNESS: ClassVar[str] = (
        "project:\n"
        "  name: reading\n"
        "  description: A reading list\n"
        "languages:\n"
        "  - python\n"
        "git:\n"
        "  host: github\n"
        "  main-branch: main\n"
        "  development-branch: develop\n"
        "project-management:\n"
        "  tool: none\n"
        "ai-tools:\n"
        "  - id: claude-code\n"
        "    scope: project\n"
        "orchestrator:\n"
        "  hand-back-wait-s: {wait_s}\n"
    )
    TIMEOUT_S: ClassVar[int] = 60

    @pytest.fixture(autouse=True)
    def no_parent_slot(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv(HeavySlot.ENVIRONMENT_KEY, raising=False)

    @staticmethod
    def slot_folder(main: Path) -> Path:
        return main.resolve() / ".git" / "hscaffold" / "slot"

    @staticmethod
    def hold_every_slot(folder: Path) -> List[HeavySlot]:
        holders = [HeavySlot(folder) for _ in range(HeavySlot.SLOTS_DEFAULT)]
        assert all([holder.try_take() for holder in holders])
        return holders

    @staticmethod
    def release(holders: List[HeavySlot]) -> None:
        for holder in holders:
            holder.release()

    def assert_every_slot_is_free(self, folder: Path) -> None:
        self.release(self.hold_every_slot(folder))

    def a_check(
        self,
        tmp_path: Path,
        cost_class: CostClass = CostClass.HEAVY,
        exit_code: int = 0,
        pattern: str = r"\.py$",
    ) -> HookCheck:
        script = tmp_path / "marking.py"
        script.write_text(self.SCRIPT, encoding="utf-8")
        command = [sys.executable, str(script), str(tmp_path / "marker.txt"), str(exit_code)]
        return HookCheck(name="lint", pattern=pattern, command=command, needs=[], cost_class=cost_class)

    @staticmethod
    def a_hook(check: HookCheck, slot: Optional[HeavySlot] = None, wait_s: Optional[int] = None) -> CheckTouchedHook:
        return CheckTouchedHook(sets=[HookSet(pack="python", checks=[check])], slot=slot, hand_back_wait_s=wait_s)

    def decide(self, hook: CheckTouchedHook, cwd: Path) -> HookDecision:
        event = HookEvent(name=HookName.CHECK_TOUCHED, tool="claude-code", cwd=str(cwd), paths=[])
        settings = RuleHooksConfig.model_validate({"check": True, "max-fix-rounds": 2})
        return asyncio.run(asyncio.wait_for(hook.decide(event, settings), self.TIMEOUT_S))

    def test_a_heavy_check_runs_in_a_slot_of_the_common_git_directory_and_gives_it_back(self, tmp_path: Path) -> None:
        main, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")

        decision = self.decide(self.a_hook(self.a_check(tmp_path)), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        passed_on = Path((tmp_path / "marker.txt").read_text(encoding="utf-8"))
        assert passed_on.parent == self.slot_folder(main)
        self.assert_every_slot_is_free(self.slot_folder(main))

    def test_a_failing_heavy_check_is_reported_and_gives_its_slot_back(self, tmp_path: Path) -> None:
        main, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")

        decision = self.decide(self.a_hook(self.a_check(tmp_path, exit_code=1)), worktree)

        assert decision.verdict == HookVerdict.REPORT
        assert (tmp_path / "marker.txt").exists()
        self.assert_every_slot_is_free(self.slot_folder(main))

    def test_the_slot_given_to_the_hook_is_the_one_taken(self, tmp_path: Path) -> None:
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        folder = tmp_path / "given"
        slot = HeavySlot(folder, slots=1)

        decision = self.decide(self.a_hook(self.a_check(tmp_path), slot=slot), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert Path((tmp_path / "marker.txt").read_text(encoding="utf-8")).parent == folder
        assert slot.held is False

    def test_a_heavy_check_with_no_free_slot_in_time_is_left_to_the_done_check(self, tmp_path: Path) -> None:
        main, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        holders = self.hold_every_slot(self.slot_folder(main))

        try:
            decision = self.decide(self.a_hook(self.a_check(tmp_path), wait_s=1), worktree)
        finally:
            self.release(holders)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == ["lint left to the done check: no heavy-work slot within 1 s."]
        assert not (tmp_path / "marker.txt").exists()

    @pytest.mark.parametrize(("written_s", "given_s", "waited_s"), [(2, None, 2), (900, 1, 1)])
    def test_the_wait_is_the_one_given_else_the_one_of_the_worktree_harness_file(
        self, tmp_path: Path, written_s: int, given_s: Optional[int], waited_s: int
    ) -> None:
        main, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        write_file(worktree, "harness.yaml", self.HARNESS.format(wait_s=written_s))
        holders = self.hold_every_slot(self.slot_folder(main))

        try:
            decision = self.decide(self.a_hook(self.a_check(tmp_path), wait_s=given_s), worktree)
        finally:
            self.release(holders)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == [f"lint left to the done check: no heavy-work slot within {waited_s} s."]
        assert not (tmp_path / "marker.txt").exists()

    @pytest.mark.parametrize("text", [None, "orchestrator: [unclosed\n"], ids=["missing", "unusable"])
    def test_without_a_usable_harness_file_the_hook_still_waits_for_a_slot(
        self, tmp_path: Path, text: Optional[str]
    ) -> None:
        main, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        if text is not None:
            write_file(worktree, "harness.yaml", text)
        holders = self.hold_every_slot(self.slot_folder(main))
        hook = self.a_hook(self.a_check(tmp_path))
        event = HookEvent(name=HookName.CHECK_TOUCHED, tool="claude-code", cwd=str(worktree), paths=[])

        async def scenario() -> HookDecision:
            deciding = asyncio.create_task(hook.decide(event, RuleHooksConfig()))
            await asyncio.sleep(1)
            assert not deciding.done()
            self.release(holders)
            return await asyncio.wait_for(deciding, self.TIMEOUT_S)

        try:
            decision = asyncio.run(scenario())
        finally:
            self.release(holders)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert (tmp_path / "marker.txt").exists()

    def test_a_slot_held_by_a_parent_runs_the_heavy_check_without_waiting(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        holders = self.hold_every_slot(self.slot_folder(main))
        inherited = str(holders[0].folder / HeavySlot.FILE_NAME.format(number=1))
        monkeypatch.setenv(HeavySlot.ENVIRONMENT_KEY, inherited)

        try:
            decision = self.decide(self.a_hook(self.a_check(tmp_path), wait_s=1), worktree)
        finally:
            self.release(holders)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert (tmp_path / "marker.txt").read_text(encoding="utf-8") == inherited

    def test_a_light_check_runs_while_every_slot_is_held(self, tmp_path: Path) -> None:
        main, worktree = a_repository(tmp_path)
        write_file(worktree, "src/app.py")
        holders = self.hold_every_slot(self.slot_folder(main))

        try:
            decision = self.decide(self.a_hook(self.a_check(tmp_path, cost_class=CostClass.LIGHT)), worktree)
        finally:
            self.release(holders)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert (tmp_path / "marker.txt").read_text(encoding="utf-8") == ""

    def test_a_heavy_check_that_matches_no_changed_file_waits_for_no_slot(self, tmp_path: Path) -> None:
        main, worktree = a_repository(tmp_path)
        write_file(worktree, "docs/readme.md")
        holders = self.hold_every_slot(self.slot_folder(main))

        try:
            decision = self.decide(self.a_hook(self.a_check(tmp_path), wait_s=1), worktree)
        finally:
            self.release(holders)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert not (tmp_path / "marker.txt").exists()
