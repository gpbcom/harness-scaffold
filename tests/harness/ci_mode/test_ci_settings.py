from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.wiring.helpers import read_json, repo_text


class TestCiSettings:
    PATH = ".claude/ci/settings.json"

    def settings(self) -> Dict[str, JsonValue]:
        return read_json(self.PATH)

    def guard_hooks(self) -> List[Dict[str, JsonValue]]:
        entries = self.settings().get("hooks", {}).get("PreToolUse", [])  # type: ignore[attr-defined]
        found: List[Dict[str, JsonValue]] = []
        for entry in entries:
            if entry.get("matcher") == "*":
                found.extend(entry.get("hooks", []))
        return found

    def test_the_ci_settings_are_valid_json(self) -> None:
        assert isinstance(json.loads(repo_text(self.PATH)), dict)

    def test_the_harness_mode_is_ci(self) -> None:
        assert self.settings()["env"]["HS_HARNESS_MODE"] == "ci"  # type: ignore[index]

    def test_every_tool_call_goes_through_the_role_guard(self) -> None:
        commands = [
            hook
            for hook in self.guard_hooks()
            if hook.get("type") == "command"
            and isinstance(hook.get("timeout"), int)
            and not isinstance(hook.get("timeout"), bool)
            and "HS_HARNESS_MODE=ci" in str(hook.get("command"))
            and "$CLAUDE_PROJECT_DIR" in str(hook.get("command"))
            and ".claude/hooks/guard_role.py" in str(hook.get("command"))
        ]
        assert commands

    @pytest.mark.parametrize(
        "denied",
        [
            "Bash(gh pr merge:*)",
            "Bash(git merge:*)",
            "Bash(gh pr ready:*)",
            "Bash(gh project item-edit:*)",
            "Bash(gh label delete:*)",
            "Bash(gh workflow run:*)",
            "Bash(gh release create:*)",
            "Bash(kubectl apply:*)",
            "Bash(helm install:*)",
            "Bash(helm upgrade:*)",
            "Bash(terraform apply:*)",
            "Bash(terraform destroy:*)",
        ],
    )
    def test_merging_and_deploying_are_denied(self, denied: str) -> None:
        assert denied in self.settings()["permissions"]["deny"]  # type: ignore[index]

    def test_the_ci_settings_allow_nothing_more(self) -> None:
        permissions = self.settings()["permissions"]
        assert "allow" not in permissions  # type: ignore[operator]
        assert permissions.get("defaultMode") not in ("bypassPermissions", "acceptEdits")  # type: ignore[union-attr]

    def test_the_local_harness_is_unchanged(self) -> None:
        local = read_json(".claude/settings.json")
        assert "guard_role.py" not in json.dumps(local)
        bash_hooks = [
            hook
            for entry in local["hooks"]["PreToolUse"]  # type: ignore[index]
            if "Bash" in str(entry.get("matcher"))
            for hook in entry["hooks"]
        ]
        assert any(".claude/hooks/guard_git.py" in str(hook.get("command")) for hook in bash_hooks)
