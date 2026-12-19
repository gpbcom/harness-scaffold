from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.git.git import GuardGitHook

PERSON = "REQ-T08-04"
FLOW = "BR-F6-01"


class TestGuardGitHook:
    @staticmethod
    def decide(root: Path, command: Optional[str]) -> HookDecision:
        event = HookEvent(name=HookName.GUARD_GIT, tool="claude-code", cwd=str(root), command=command)
        return asyncio.run(GuardGitHook().decide(event, RuleHooksConfig()))

    @staticmethod
    def write_branches(root: Path, main: str, development: str) -> None:
        text = f"git:\n  main-branch: {main}\n  development-branch: {development}\n"
        (root / "harness.yaml").write_text(text, encoding="utf-8")

    def assert_refused(self, decision: HookDecision, rule: str) -> None:
        assert decision.verdict == HookVerdict.REFUSE
        assert len(decision.messages) == 3
        assert f"Rule: {rule}" in decision.messages[1]
        assert decision.messages[2].startswith("Allowed:")
        assert len(decision.messages[2]) > len("Allowed:")

    def test_the_hook_is_named_guard_git_for_the_board_module(self) -> None:
        assert GuardGitHook.NAME == HookName.GUARD_GIT
        assert GuardGitHook.MODULE == "board"

    def test_the_hook_fails_closed_within_nine_seconds(self) -> None:
        assert GuardGitHook.FAILS_CLOSED is True
        assert GuardGitHook.TIME_LIMIT_S == 9.0

    def test_the_bypass_setting_is_named(self) -> None:
        assert GuardGitHook.BYPASS_SETTING == "HSCAFFOLD_GITFLOW_BYPASS"

    @pytest.mark.parametrize(
        "command",
        [
            "git commit -m wip",
            "git merge develop",
            "git rebase develop",
            "git reset --hard HEAD~1",
            "git push origin feature/x",
            "git stash",
            "git stash push -m wip",
            "git stash pop",
            "git stash drop",
            "gh pr merge 12",
            "glab mr merge 12",
            "gh release create v1.0.0",
        ],
    )
    def test_a_git_write_reserved_to_a_person_names_req_t08_04(self, tmp_path: Path, command: str) -> None:
        self.assert_refused(self.decide(tmp_path, command), PERSON)

    @pytest.mark.parametrize(
        "command",
        [
            "git commit --no-verify -m wip",
            "git push --no-verify origin feature/x",
            "git commit -n -m wip",
            "git -c core.hooksPath=/dev/null status",
            "git -c core.hooksPath=/dev/null commit -m wip",
            "git config core.hooksPath /dev/null",
            "HSCAFFOLD_GITFLOW_BYPASS=1 git status",
            "HSCAFFOLD_GITFLOW_BYPASS=1 git commit -m wip",
            "env HSCAFFOLD_GITFLOW_BYPASS=1 git status",
            "export HSCAFFOLD_GITFLOW_BYPASS=1 && git status",
            "git branch -d develop",
            "git branch -D main",
            "git branch -f develop HEAD",
            "git branch -m develop old",
            "git branch -M main old",
            "git checkout -B develop",
            "git switch -C main",
            "git switch --force-create develop",
            "git update-ref refs/heads/main HEAD",
            "git update-ref refs/heads/develop HEAD~1",
            "git push origin main",
            "git push origin develop",
            "git push origin HEAD:main",
        ],
    )
    def test_a_skipped_check_or_a_long_lived_branch_change_names_br_f6_01(self, tmp_path: Path, command: str) -> None:
        self.assert_refused(self.decide(tmp_path, command), FLOW)

    @pytest.mark.parametrize(
        "command",
        [
            "cd /tmp && git commit -m wip",
            "cd sub; git push origin feature/x",
            "git status && git merge develop",
            "git status || git rebase develop",
            "git -C /some/repo commit -m wip",
            "git -c user.name=x commit -m wip",
            "git --no-pager reset --hard",
            "git --git-dir=/x/.git --work-tree=/x push origin feature/x",
            "bash -c 'git commit -m wip'",
            'sh -c "cd x && git push origin feature/x"',
            "FOO=1 git commit -m wip",
            "env FOO=1 git merge develop",
            "/usr/bin/git commit -m wip",
            "git.exe commit -m wip",
            "C:/Program Files/Git/bin/git.exe push origin feature/x",
            "git status | git stash",
        ],
    )
    def test_a_refused_command_hidden_behind_a_wrapper_is_still_refused(self, tmp_path: Path, command: str) -> None:
        self.assert_refused(self.decide(tmp_path, command), PERSON)

    @pytest.mark.parametrize(
        "command",
        [
            "cd /tmp && git branch -D develop",
            "git -C /some/repo push origin main",
            "git -c user.name=x branch -D main",
            "bash -c 'git branch -D develop'",
            "FOO=1 git commit --no-verify -m wip",
            "env HSCAFFOLD_GITFLOW_BYPASS=1 git status",
            "/usr/bin/git push origin develop",
            "git.exe checkout -B main",
            "git --no-pager -c core.hooksPath=/dev/null status",
        ],
    )
    def test_a_branch_rule_command_hidden_behind_a_wrapper_names_br_f6_01(self, tmp_path: Path, command: str) -> None:
        self.assert_refused(self.decide(tmp_path, command), FLOW)

    def test_br_f6_01_is_named_when_both_rules_apply(self, tmp_path: Path) -> None:
        decision = self.decide(tmp_path, "git push origin main")

        self.assert_refused(decision, FLOW)
        assert PERSON not in decision.messages[1]

    def test_the_branch_names_come_from_the_harness_yaml_of_the_project_root(self, tmp_path: Path) -> None:
        self.write_branches(tmp_path, "trunk", "integration")

        self.assert_refused(self.decide(tmp_path, "git branch -D trunk"), FLOW)
        self.assert_refused(self.decide(tmp_path, "git branch -D integration"), FLOW)
        self.assert_refused(self.decide(tmp_path, "git push origin integration"), FLOW)

    def test_the_default_names_are_no_longer_long_lived_when_the_harness_yaml_renames_them(
        self, tmp_path: Path
    ) -> None:
        self.write_branches(tmp_path, "trunk", "integration")

        decision = self.decide(tmp_path, "git branch -D develop")

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    @pytest.mark.parametrize("text", ["", "git: [unbalanced", "- just\n- a list\n", "git:\n  main-branch: 12\n"])
    def test_an_unusable_harness_yaml_falls_back_to_main_and_develop(self, tmp_path: Path, text: str) -> None:
        (tmp_path / "harness.yaml").write_text(text, encoding="utf-8")

        self.assert_refused(self.decide(tmp_path, "git branch -D main"), FLOW)
        self.assert_refused(self.decide(tmp_path, "git branch -D develop"), FLOW)

    def test_the_defaults_apply_without_a_harness_yaml(self, tmp_path: Path) -> None:
        self.assert_refused(self.decide(tmp_path, "git branch -D main"), FLOW)
        self.assert_refused(self.decide(tmp_path, "git branch -D develop"), FLOW)

    @pytest.mark.parametrize(
        "command",
        [
            "git branch -d feature/T3.13",
            "git branch -D feature/T3.13",
            "git branch -m feature/old feature/new",
            "git branch feature/T3.13",
            "git branch feature/T3.13 develop",
            "git checkout -b feature/T3.13",
            "git checkout -B feature/T3.13",
            "git switch -c feature/T3.13",
            "git switch -C feature/T3.13",
            "git update-ref refs/heads/feature/T3.13 HEAD",
        ],
    )
    def test_a_feature_branch_may_be_created_or_deleted(self, tmp_path: Path, command: str) -> None:
        decision = self.decide(tmp_path, command)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    @pytest.mark.parametrize(
        "command",
        [
            "git status",
            "git diff develop",
            "git log --oneline -5",
            "git show HEAD",
            "git fetch origin",
            "git add -A",
            "git merge-base develop HEAD",
            "git stash list",
            "git stash show -p",
            "git branch",
            "git branch --list",
            "git checkout develop",
            "git checkout feature/x",
            "git switch main",
            "git worktree list",
            "git -C /some/repo status",
            "git --no-pager log",
            "cd sub && git status",
            "/usr/bin/git diff",
            "git.exe status",
            "gh pr view 12",
            "gh pr list",
            "glab mr list",
            "ls -la",
            "python -m pytest tests",
            "echo git commit",
            "echo 'git push origin main'",
            'echo "git commit --no-verify"',
            "grep 'git merge' notes.md",
            "printf 'HSCAFFOLD_GITFLOW_BYPASS=1'",
        ],
    )
    def test_every_other_command_is_allowed_with_no_message(self, tmp_path: Path, command: str) -> None:
        decision = self.decide(tmp_path, command)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    @pytest.mark.parametrize("command", ["git commit -m 'unterminated", 'echo "open', "git status 'x"])
    def test_an_unreadable_command_is_refused(self, tmp_path: Path, command: str) -> None:
        decision = self.decide(tmp_path, command)

        assert decision.verdict == HookVerdict.REFUSE
        assert len(decision.messages) == 3
        assert decision.messages[2].startswith("Allowed:")

    def test_an_event_without_a_command_is_allowed(self, tmp_path: Path) -> None:
        decision = self.decide(tmp_path, None)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_each_refusal_has_the_three_messages(self, tmp_path: Path) -> None:
        messages: List[str] = self.decide(tmp_path, "git commit -m wip").messages

        assert len(messages) == 3
        assert messages[1].startswith("Rule: ")
        assert messages[2].startswith("Allowed: ")
