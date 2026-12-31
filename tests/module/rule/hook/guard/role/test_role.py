from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, Mapping, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookMode, HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.role.role import GuardRoleHook


class TestRole:
    ROLE = "implementer"
    ROLES_YAML = (
        "orchestrator:\n"
        "  ci-roles:\n"
        "    reader:\n"
        "      - Read\n"
        "      - Grep\n"
        "    implementer:\n"
        "      - Read\n"
        "      - Bash(git status)\n"
        "      - Bash(uv run pytest)\n"
        "    shell:\n"
        "      - Bash\n"
    )
    LABEL_ROLE = "triager"
    LABEL_ROLES_YAML = "orchestrator:\n  ci-roles:\n    triager:\n      - Bash(gh pr)\n      - Bash(gh issue)\n"
    LABEL_REMOVALS = (
        "gh pr edit 12 --remove-label needs-maintainer-approval",
        "gh issue edit 12 --remove-label=needs-maintainer-approval",
        "gh pr edit 12 --remove-label bug,needs-maintainer-approval",
        "gh -R o/r pr edit 12 --remove-label needs-maintainer-approval",
    )

    def a_project(self, tmp_path: Path, text: Optional[str] = None) -> Path:
        (tmp_path / "harness.yaml").write_text(self.ROLES_YAML if text is None else text, encoding="utf-8")
        return tmp_path

    def decide(
        self,
        folder: Path,
        tool_name: Optional[str] = "Bash",
        command: Optional[str] = None,
        role: Optional[str] = ROLE,
        mode: HookMode = HookMode.CI,
    ) -> HookDecision:
        environment: Dict[str, str] = {} if role is None else {GuardRoleHook.ROLE_SETTING: role}
        return self.decide_with(environment, folder, tool_name, command, mode)

    def decide_with(
        self,
        environment: Mapping[str, str],
        folder: Path,
        tool_name: Optional[str],
        command: Optional[str],
        mode: HookMode,
    ) -> HookDecision:
        event = HookEvent(
            name=HookName.GUARD_ROLE,
            tool="claude-code",
            cwd=str(folder),
            mode=mode,
            tool_name=tool_name,
            command=command,
        )
        return asyncio.run(GuardRoleHook(environment=environment).decide(event, RuleHooksConfig()))

    def test_the_hook_is_the_guard_role_of_the_tickets_module(self) -> None:
        assert GuardRoleHook.NAME == HookName.GUARD_ROLE
        assert GuardRoleHook.MODULE == "tickets"
        assert GuardRoleHook.ROLE_SETTING == "HSCAFFOLD_AGENT_ROLE"
        assert GuardRoleHook.FAILS_CLOSED is True

    def test_the_denied_commands_are_the_twelve_reserved_to_a_person(self) -> None:
        assert set(GuardRoleHook.DENIED_COMMANDS) == {
            ("gh", "pr", "merge"),
            ("gh", "pr", "ready"),
            ("gh", "project", "item-edit"),
            ("gh", "label", "delete"),
            ("gh", "workflow", "run"),
            ("gh", "release", "create"),
            ("kubectl", "apply"),
            ("kubectl", "delete"),
            ("helm", "upgrade"),
            ("helm", "uninstall"),
            ("terraform", "apply"),
            ("terraform", "destroy"),
        }

    def test_local_mode_allows_everything_silently(self, tmp_path: Path) -> None:
        decision = self.decide(tmp_path, command="gh pr merge 5", role=None, mode=HookMode.LOCAL)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_a_listed_tool_is_allowed(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), tool_name="Read")

        assert decision.verdict == HookVerdict.ALLOW

    def test_an_unlisted_tool_is_refused_naming_the_role_and_the_tool(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), tool_name="Write")

        text = "\n".join(decision.messages)
        assert decision.verdict == HookVerdict.REFUSE
        assert self.ROLE in text
        assert "Write" in text
        assert "REQ-T13-05" in text
        assert len(decision.messages) == 3
        assert decision.messages[1].startswith("Rule: ")
        assert decision.messages[2].startswith("Allowed: ")

    @pytest.mark.parametrize(
        "command",
        [
            "git status",
            "git status --short",
            "uv run pytest tests -n 2",
            "git status && uv run pytest",
            "git status | uv run pytest",
        ],
    )
    def test_a_command_is_allowed_when_every_simple_command_starts_with_a_prefix(
        self, tmp_path: Path, command: str
    ) -> None:
        decision = self.decide(self.a_project(tmp_path), command=command)

        assert decision.verdict == HookVerdict.ALLOW

    @pytest.mark.parametrize(
        "command",
        ["git push", "git status && git push", "git status; rm -rf x", "gitstatus", "git", "ls $(git status)"],
    )
    def test_a_command_outside_the_prefixes_is_refused(self, tmp_path: Path, command: str) -> None:
        decision = self.decide(self.a_project(tmp_path), command=command)

        text = "\n".join(decision.messages)
        assert decision.verdict == HookVerdict.REFUSE
        assert "REQ-T13-05" in text
        assert self.ROLE in text
        assert "Bash" in text

    def test_a_tool_with_prefixes_is_refused_without_a_command(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), command=None)

        assert decision.verdict == HookVerdict.REFUSE

    def test_the_whole_shell_tool_allows_any_command(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), role="shell", command="git push origin main")

        assert decision.verdict == HookVerdict.ALLOW

    @pytest.mark.parametrize("role", ["reader", "implementer", "shell"])
    @pytest.mark.parametrize("words", GuardRoleHook.DENIED_COMMANDS)
    def test_a_denied_command_is_refused_for_every_role(self, tmp_path: Path, role: str, words: tuple) -> None:
        decision = self.decide(self.a_project(tmp_path), role=role, command=" ".join(words) + " 42")

        text = "\n".join(decision.messages)
        assert decision.verdict == HookVerdict.REFUSE
        assert "REQ-T08-04" in text
        assert " ".join(words) in text

    @pytest.mark.parametrize(
        "command",
        [
            "/usr/bin/gh pr merge 5",
            "/usr/local/bin/kubectl apply -f x",
            "gh -R owner/repo pr merge 5",
            "gh --repo owner/repo pr merge 5",
            "kubectl -n prod apply -f x",
            "kubectl --namespace=prod delete pod p",
            "helm -n ns upgrade r c",
            "terraform -chdir=infra apply",
            "terraform -chdir=infra destroy",
            "GH_TOKEN=x /usr/bin/gh pr ready 5",
            "GH.EXE pr merge 5",
        ],
    )
    def test_a_denied_command_given_by_path_or_after_an_option_is_refused(self, tmp_path: Path, command: str) -> None:
        decision = self.decide(self.a_project(tmp_path), role="shell", command=command)

        assert decision.verdict == HookVerdict.REFUSE
        assert "REQ-T08-04" in "\n".join(decision.messages)

    def test_a_denied_command_inside_a_line_is_refused(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), role="shell", command="echo done && gh pr merge 5")

        assert decision.verdict == HookVerdict.REFUSE
        assert "REQ-T08-04" in "\n".join(decision.messages)

    def test_the_command_text_is_never_in_the_message(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), role="shell", command="gh pr merge 5 --body hunter2token")

        assert "hunter2token" not in "\n".join(decision.messages)

    def test_no_role_is_refused_saying_why(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), role=None, tool_name="Read")

        text = "\n".join(decision.messages)
        assert decision.verdict == HookVerdict.REFUSE
        assert GuardRoleHook.ROLE_SETTING in text
        assert "REQ-T13-05" in text

    def test_an_unknown_role_is_refused_saying_why(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), role="stranger", tool_name="Read")

        text = "\n".join(decision.messages)
        assert decision.verdict == HookVerdict.REFUSE
        assert "stranger" in text

    def test_no_ci_roles_is_refused_saying_why(self, tmp_path: Path) -> None:
        folder = self.a_project(tmp_path, "orchestrator:\n  max-agents: 2\n")

        decision = self.decide(folder, tool_name="Read")

        assert decision.verdict == HookVerdict.REFUSE
        assert "ci-roles" in "\n".join(decision.messages)

    def test_no_orchestrator_section_is_refused(self, tmp_path: Path) -> None:
        folder = self.a_project(tmp_path, "telemetry: false\n")

        decision = self.decide(folder, tool_name="Read")

        assert decision.verdict == HookVerdict.REFUSE

    @pytest.mark.parametrize("text", [None, "orchestrator: [unclosed\n", "orchestrator:\n  ci-roles: 5\n"])
    def test_an_absent_or_unusable_harness_yaml_is_refused(self, tmp_path: Path, text: Optional[str]) -> None:
        if text is not None:
            (tmp_path / "harness.yaml").write_text(text, encoding="utf-8")

        decision = self.decide(tmp_path, tool_name="Read")

        assert decision.verdict == HookVerdict.REFUSE
        assert "harness.yaml" in "\n".join(decision.messages)

    def test_an_event_without_a_tool_name_is_refused(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), tool_name=None)

        assert decision.verdict == HookVerdict.REFUSE

    def test_an_unreadable_command_is_refused(self, tmp_path: Path) -> None:
        decision = self.decide(self.a_project(tmp_path), command='git status "unclosed')

        assert decision.verdict == HookVerdict.REFUSE
        assert "unclosed" not in "\n".join(decision.messages)

    def test_the_environment_given_to_the_constructor_is_the_one_read(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(GuardRoleHook.ROLE_SETTING, "shell")

        decision = self.decide(self.a_project(tmp_path), role="reader", tool_name="Write")

        assert decision.verdict == HookVerdict.REFUSE

    @pytest.mark.parametrize("command", LABEL_REMOVALS)
    def test_removing_the_maintainer_approval_label_is_refused(self, tmp_path: Path, command: str) -> None:
        folder = self.a_project(tmp_path, self.LABEL_ROLES_YAML)

        decision = self.decide(folder, role=self.LABEL_ROLE, command=command)

        assert decision.verdict == HookVerdict.REFUSE
        assert decision.messages[0] == (
            "The role triager cannot remove the label needs-maintainer-approval with the tool Bash."
        )
        assert "REQ-T08-04" in decision.messages[1]
        assert decision.messages[2] == "Allowed: A person removes it."

    @pytest.mark.parametrize(
        "command",
        ["gh pr edit 12 --remove-label bug", "gh pr edit 12 --add-label needs-maintainer-approval"],
    )
    def test_another_label_change_is_allowed(self, tmp_path: Path, command: str) -> None:
        folder = self.a_project(tmp_path, self.LABEL_ROLES_YAML)

        decision = self.decide(folder, role=self.LABEL_ROLE, command=command)

        assert decision.verdict == HookVerdict.ALLOW

    @pytest.mark.parametrize("command", LABEL_REMOVALS)
    def test_local_mode_allows_removing_the_maintainer_approval_label(self, tmp_path: Path, command: str) -> None:
        folder = self.a_project(tmp_path, self.LABEL_ROLES_YAML)

        decision = self.decide(folder, role=self.LABEL_ROLE, command=command, mode=HookMode.LOCAL)

        assert decision.verdict == HookVerdict.ALLOW
