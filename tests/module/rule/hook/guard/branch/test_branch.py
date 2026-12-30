from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.branch.branch import SyncBranchesHook

SCRIPT = (
    "import pathlib, sys, time\n"
    "print('child-stdout-text')\n"
    "print('child-stderr-text', file=sys.stderr)\n"
    "gate = pathlib.Path(sys.argv[1])\n"
    "deadline = time.monotonic() + 60\n"
    "while not gate.exists() and time.monotonic() < deadline:\n"
    "    time.sleep(0.05)\n"
    "pathlib.Path('synced.marker').write_text('done', encoding='utf-8')\n"
)


def an_event(root: Path) -> HookEvent:
    return HookEvent(name=HookName.SYNC_BRANCHES, tool="claude-code", cwd=str(root), paths=[], agent_id=None)


def a_command(root: Path) -> List[str]:
    script = root / "sync.py"
    script.write_text(SCRIPT, encoding="utf-8")
    return [sys.executable, str(script), str(root / "gate")]


def wait_for(path: Path, limit_s: float = 30.0) -> bool:
    deadline = time.monotonic() + limit_s
    while time.monotonic() < deadline:
        if path.exists():
            return True
        time.sleep(0.05)
    return path.exists()


class TestSyncBranchesHook:
    def test_the_hook_is_named_sync_branches_for_the_board(self) -> None:
        assert SyncBranchesHook.NAME == HookName.SYNC_BRANCHES
        assert SyncBranchesHook.MODULE == "board"
        assert SyncBranchesHook.TIME_LIMIT_S == 9.0

    def test_by_default_the_hook_prunes_and_rebases_the_live_branches(self) -> None:
        assert SyncBranchesHook().command == ["hscaffold", "board", "prune", "--rebase-live"]
        assert SyncBranchesHook.COMMAND == ("hscaffold", "board", "prune", "--rebase-live")

    def test_an_empty_command_allows_and_says_none_is_set(self, tmp_path: Path) -> None:
        decision = asyncio.run(SyncBranchesHook(command=[]).decide(an_event(tmp_path), RuleHooksConfig()))

        assert SyncBranchesHook.NO_COMMAND_MESSAGE == (
            "The branches were not synchronised: no synchronisation command is set."
        )
        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == [SyncBranchesHook.NO_COMMAND_MESSAGE]
        assert list(tmp_path.iterdir()) == []

    def test_a_command_runs_in_the_background_and_the_hook_returns_at_once(self, tmp_path: Path) -> None:
        hook = SyncBranchesHook(command=a_command(tmp_path))
        started = time.monotonic()

        decision = asyncio.run(hook.decide(an_event(tmp_path), RuleHooksConfig()))
        elapsed_s = time.monotonic() - started

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert elapsed_s < 10.0
        assert not (tmp_path / "synced.marker").exists()
        (tmp_path / "gate").write_text("go", encoding="utf-8")
        assert wait_for(tmp_path / "synced.marker")

    def test_the_child_output_reaches_neither_stdout_nor_stderr(
        self, tmp_path: Path, capfd: pytest.CaptureFixture[str]
    ) -> None:
        hook = SyncBranchesHook(command=a_command(tmp_path))
        (tmp_path / "gate").write_text("go", encoding="utf-8")

        asyncio.run(hook.decide(an_event(tmp_path), RuleHooksConfig()))
        assert wait_for(tmp_path / "synced.marker")

        captured = capfd.readouterr()
        assert "child-stdout-text" not in captured.out + captured.err
        assert "child-stderr-text" not in captured.out + captured.err

    def test_a_command_that_cannot_be_started_is_allowed_with_a_warning_message(self, tmp_path: Path) -> None:
        hook = SyncBranchesHook(command=[str(tmp_path / "no-such-program")])

        decision = asyncio.run(hook.decide(an_event(tmp_path), RuleHooksConfig()))

        assert decision.verdict == HookVerdict.ALLOW
        assert len(decision.messages) == 1
        assert "could not be synchronised" in decision.messages[0]
