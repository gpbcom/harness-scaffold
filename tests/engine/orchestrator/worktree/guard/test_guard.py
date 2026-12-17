from __future__ import annotations

from datetime import UTC, timedelta

import pytest

from hscaffold.engine.orchestrator.worktree.exception import SEWorktreeActionRefusedError
from hscaffold.engine.orchestrator.worktree.guard.guard import GitGuard
from hscaffold.model.engine.orchestrator.worktree.refusal.enums import GitAction
from hscaffold.model.engine.orchestrator.worktree.refusal.refusal import GitRefusal

WINDOWS_GIT = r'"C:\Program Files\Git\cmd\git.exe" commit -m x'


class TestGitGuard:
    @pytest.mark.parametrize("action", list(GitAction))
    def test_each_reserved_action_is_found_plain(self, action: GitAction) -> None:
        assert GitGuard("T5.03").action_of(f"git {action.value} -m x") is action

    @pytest.mark.parametrize(
        ("command", "action"),
        [
            ('git -C "my repo é" commit', GitAction.COMMIT),
            ("git -c user.name=x push", GitAction.PUSH),
            ("git --git-dir=.git --work-tree=. stash", GitAction.STASH),
            ("git --git-dir .git --work-tree . merge x", GitAction.MERGE),
            ("git --namespace=n rebase main", GitAction.REBASE),
            ("cd src && git reset --hard", GitAction.RESET),
            ("ls; git rebase main", GitAction.REBASE),
            ("git status | git merge x", GitAction.MERGE),
            ("false || git commit", GitAction.COMMIT),
            ("sleep 1 & git push", GitAction.PUSH),
            ("ls\ngit stash", GitAction.STASH),
            ("GIT_DIR=.git git push", GitAction.PUSH),
            ("A=1 B=2 git reset", GitAction.RESET),
            ("/usr/bin/git push", GitAction.PUSH),
            (WINDOWS_GIT, GitAction.COMMIT),
            ("git.EXE push", GitAction.PUSH),
            ('sh -c "git commit -m x"', GitAction.COMMIT),
            ("bash -lc 'git push'", GitAction.PUSH),
            ("git commit -m 'unbalanced", GitAction.COMMIT),
            ('echo "x && git push', GitAction.PUSH),
        ],
    )
    def test_reserved_actions_are_found_in_any_shape_of_command(self, command: str, action: GitAction) -> None:
        assert GitGuard("T5.03").action_of(command) is action

    @pytest.mark.parametrize(
        "command",
        [
            "git status",
            "git diff HEAD",
            "git add -A",
            "git log --oneline",
            "git apply --check x.patch",
            "git worktree list",
            "echo commit",
            "grep push file",
            "pytest",
        ],
    )
    def test_allowed_lines_give_no_action_and_no_record(self, command: str) -> None:
        guard = GitGuard("T5.03")

        assert guard.action_of(command) is None
        guard.check(command)
        assert guard.refusals == []

    def test_a_refused_check_records_the_task_the_action_and_a_utc_time(self) -> None:
        guard = GitGuard("T5.03")

        with pytest.raises(SEWorktreeActionRefusedError):
            guard.check("git commit -m x")

        assert len(guard.refusals) == 1
        refusal = guard.refusals[0]
        assert isinstance(refusal, GitRefusal)
        assert refusal.task == "T5.03"
        assert refusal.action is GitAction.COMMIT
        assert refusal.at.tzinfo is not None
        assert refusal.at.utcoffset() == timedelta(0)
        assert refusal.at.astimezone(UTC) == refusal.at

    def test_two_refused_attempts_give_two_records_in_order(self) -> None:
        guard = GitGuard("T5.03")

        with pytest.raises(SEWorktreeActionRefusedError):
            guard.check("git push")
        with pytest.raises(SEWorktreeActionRefusedError):
            guard.check("git reset --hard")

        assert [refusal.action for refusal in guard.refusals] == [GitAction.PUSH, GitAction.RESET]
        assert guard.refusals[0].at <= guard.refusals[1].at

    def test_the_error_and_the_record_never_hold_the_command_line(self) -> None:
        guard = GitGuard("T5.03")

        with pytest.raises(SEWorktreeActionRefusedError) as raised:
            guard.check("git push https://user:secret@host/repo")

        assert "secret" not in str(raised.value)
        assert "secret" not in repr(raised.value)
        assert "secret" not in repr(guard.refusals)
        assert "secret" not in guard.refusals[0].model_dump_json()

    def test_the_error_names_the_task_and_the_action(self) -> None:
        with pytest.raises(SEWorktreeActionRefusedError) as raised:
            GitGuard("T5.03").check("git merge x")

        assert "T5.03" in str(raised.value)
        assert "merge" in str(raised.value)
