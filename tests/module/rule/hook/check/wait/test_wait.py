from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.event.event import JournalEvent
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot
from tests.module.rule.hook.check.helpers import GIT_REQUIRED, git, write_file


@GIT_REQUIRED
class TestWait:
    TICKET: ClassVar[str] = "T1.01"
    TASK: ClassVar[str] = "K03"
    TIMEOUT_S: ClassVar[int] = 60
    PLAN: ClassVar[List[Dict[str, JsonValue]]] = [{"id": "K03", "title": "Three", "brief": "Build K03."}]

    @pytest.fixture(autouse=True)
    def no_parent_slot(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv(HeavySlot.ENVIRONMENT_KEY, raising=False)

    def a_repository(self, tmp_path: Path, name: str = "T1.01-K03") -> Tuple[Path, Path]:
        main = tmp_path / "main"
        main.mkdir()
        git(main, "init", "-q")
        write_file(main, "tracked.txt")
        git(main, "add", "-A")
        git(main, "commit", "-q", "-m", "first")
        worktree = tmp_path / name
        git(main, "worktree", "add", "-q", "--detach", str(worktree))
        write_file(worktree, "src/app.py")
        return main.resolve() / ".git", worktree.resolve()

    def a_journal(self, common: Path) -> JournalRecorder:
        recorder = JournalRecorder(common, self.TICKET)
        recorder.begin(["src/app.py"], self.PLAN)
        return recorder

    def a_hook(self, tmp_path: Path, slot: HeavySlot, names: Optional[List[str]] = None) -> CheckTouchedHook:
        command = [sys.executable, "-c", "pass"]
        checks = [
            HookCheck(name=name, pattern=r"\.py$", command=command, needs=[], cost_class=CostClass.HEAVY)
            for name in names or ["lint"]
        ]
        return CheckTouchedHook(sets=[HookSet(pack="python", checks=checks)], slot=slot, hand_back_wait_s=1)

    def decide(self, hook: CheckTouchedHook, cwd: Path) -> HookDecision:
        event = HookEvent(name=HookName.CHECK_TOUCHED, tool="claude-code", cwd=str(cwd), paths=[])
        settings = RuleHooksConfig.model_validate({"check": True, "max-fix-rounds": 2})
        return asyncio.run(asyncio.wait_for(hook.decide(event, settings), self.TIMEOUT_S))

    def decide_while_the_slot_is_held(
        self, tmp_path: Path, worktree: Path, names: Optional[List[str]] = None
    ) -> HookDecision:
        holder = HeavySlot(tmp_path / "slot", slots=1)
        assert holder.try_take()
        try:
            hook = self.a_hook(tmp_path, HeavySlot(tmp_path / "slot", slots=1), names)
            return self.decide(hook, worktree)
        finally:
            holder.release()

    def give_ups(self, recorder: JournalRecorder) -> List[JournalEvent]:
        return [event for event in recorder.events() if event.kind == JournalEventKind.SLOT_GIVE_UP]

    @pytest.mark.parametrize("names", [["lint"], ["lint", "types"]], ids=["one-check", "two-checks"])
    def test_a_give_up_lets_the_worker_go_and_records_one_event_of_the_run(
        self, tmp_path: Path, names: List[str]
    ) -> None:
        common, worktree = self.a_repository(tmp_path)
        recorder = self.a_journal(common)

        decision = self.decide_while_the_slot_is_held(tmp_path, worktree, names)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == [f"{name} left to the done check: no heavy-work slot within 1 s." for name in names]
        [event] = self.give_ups(recorder)
        assert event.task == self.TASK
        assert event.by == "check-touched"
        assert event.waited_s is not None
        assert event.waited_s >= 1
        assert event.reason == CheckTouchedHook.GIVE_UP_REASON.format(
            wait_s=int(event.waited_s), checks=", ".join(names)
        )

    def test_a_give_up_without_a_journal_lets_the_worker_go_as_before(self, tmp_path: Path) -> None:
        common, worktree = self.a_repository(tmp_path)

        decision = self.decide_while_the_slot_is_held(tmp_path, worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == ["lint left to the done check: no heavy-work slot within 1 s."]
        assert not JournalRecorder(common, self.TICKET).exists()

    def test_a_check_that_got_its_slot_records_nothing(self, tmp_path: Path) -> None:
        common, worktree = self.a_repository(tmp_path)
        recorder = self.a_journal(common)

        decision = self.decide(self.a_hook(tmp_path, HeavySlot(tmp_path / "slot", slots=1)), worktree)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert recorder.events() == []

    @pytest.mark.parametrize(
        ("folder", "run"),
        [
            ("T1.01-K03", ("T1.01", "K03")),
            ("T9.73-fix-K05", ("T9.73-fix", "K05")),
            ("linked", None),
            ("T1.01-", None),
            ("-K03", None),
        ],
    )
    def test_the_run_is_the_one_the_worktree_folder_names(
        self, tmp_path: Path, folder: str, run: Optional[Tuple[str, str]]
    ) -> None:
        assert CheckTouchedHook().run_of(tmp_path / folder) == run

    def test_a_give_up_is_recorded_with_the_time_waited(self, tmp_path: Path) -> None:
        recorder = self.a_journal(tmp_path)

        recorded = CheckTouchedHook().record_give_up(tmp_path, tmp_path / "T1.01-K03", 3.5, ["lint", "types"])

        assert recorded is True
        [event] = self.give_ups(recorder)
        assert (event.task, event.waited_s, event.by) == (self.TASK, 3.5, "check-touched")
        assert event.reason == "No heavy-work slot within 3 s: lint, types left to the done check."

    def test_nothing_is_written_for_a_run_without_a_journal(self, tmp_path: Path) -> None:
        recorded = CheckTouchedHook().record_give_up(tmp_path, tmp_path / "T1.01-K03", 1.5, ["lint"])

        assert recorded is False
        assert list(tmp_path.iterdir()) == []

    def test_nothing_is_written_for_a_folder_that_names_no_run(self, tmp_path: Path) -> None:
        recorder = self.a_journal(tmp_path)
        written = recorder.location().read_bytes()

        recorded = CheckTouchedHook().record_give_up(tmp_path, tmp_path / "linked", 1.5, ["lint"])

        assert recorded is False
        assert recorder.location().read_bytes() == written

    def test_a_journal_that_cannot_be_read_is_left_as_it_is(self, tmp_path: Path) -> None:
        recorder = self.a_journal(tmp_path)
        recorder.location().write_text("{", encoding="utf-8")

        recorded = CheckTouchedHook().record_give_up(tmp_path, tmp_path / "T1.01-K03", 1.5, ["lint"])

        assert recorded is False
        assert recorder.location().read_text(encoding="utf-8") == "{"
