"""Every command a worker runs in its worktree keeps its temporary files out of ``/tmp`` (TKT-27, L-205).

The PreToolUse hook on Bash, ``guard_git.py``, gives the command ``TEMP``, ``TMP`` and ``TMPDIR`` pointing at the
worker's own folder beside the main checkout, so that pytest's ``/tmp/pytest-of-<user>`` and every other tool's
scratch files leave ``/tmp``. The main session's commands are left as they are.
"""

from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

HOOK = Path(__file__).resolve().parents[3] / ".claude" / "hooks" / "guard_git.py"
GETTEMPDIR = "python3 -c 'import tempfile; print(tempfile.gettempdir())'"


def a_worktree(main: Path, name: str) -> Path:
    tree = main / ".claude" / "worktrees" / name
    tree.mkdir(parents=True)
    return tree


def bash(command: str, cwd: Path, agent_type: str = "implementer") -> JsonTypes.Object:
    found: JsonTypes.Object = {
        "tool_name": "Bash",
        "tool_input": {"command": command, "description": "Run it", "timeout": 600000},
        "cwd": str(cwd),
    }
    if agent_type:
        found["agent_type"] = agent_type
        found["agent_id"] = "a1"
    return found


def hook_output(found: JsonTypes.Object, cwd: Path) -> Optional[JsonTypes.Object]:
    ran = subprocess.run(
        [sys.executable, str(HOOK)], input=json.dumps(found), cwd=cwd, capture_output=True, text=True, check=True
    )
    if not ran.stdout.strip():
        return None
    output = json.loads(ran.stdout)["hookSpecificOutput"]
    assert isinstance(output, dict)
    return output


def rewritten(found: JsonTypes.Object, cwd: Path) -> JsonTypes.Object:
    output = hook_output(found, cwd)
    assert output is not None
    assert output["hookEventName"] == "PreToolUse"
    assert "permissionDecision" not in output
    updated = output["updatedInput"]
    assert isinstance(updated, dict)
    return updated


class TestTempRedirect:
    def test_a_worker_s_command_gets_its_temporary_folder_beside_the_main_checkout(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path / "repo", "wf_abc-1")
        folder = tmp_path / ".repo-erp-checks" / "worker-wf_abc-1-tmp"
        updated = rewritten(bash("uv run pytest tests/module -n 2 -q", tree), tree)
        command = str(updated["command"])
        assert command.endswith("\nuv run pytest tests/module -n 2 -q")
        for name in ("TMPDIR", "TMP", "TEMP"):
            assert f"{name}={folder}" in command
        assert updated["description"] == "Run it"
        assert updated["timeout"] == 600000
        assert folder.is_dir()

    def test_the_rewritten_command_s_tools_write_their_temporary_files_there(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path / "repo", "wf_abc-1")
        (tree / "tests").mkdir()
        updated = rewritten(bash(f"cd tests && {GETTEMPDIR}", tree), tree)
        environment = {key: value for key, value in os.environ.items() if key not in ("TMPDIR", "TMP", "TEMP")}
        ran = subprocess.run(
            ["bash", "-c", str(updated["command"])], cwd=tree, capture_output=True, text=True, env=environment
        )
        assert ran.returncode == 0, ran.stderr
        assert ran.stdout.strip() == str(tmp_path / ".repo-erp-checks" / "worker-wf_abc-1-tmp")

    def test_a_command_from_a_folder_inside_the_worktree_is_rewritten_too(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path / "repo", "wf_abc-1")
        (tree / "tests" / "harness").mkdir(parents=True)
        updated = rewritten(bash("ls", tree / "tests" / "harness"), tree)
        assert "worker-wf_abc-1-tmp" in str(updated["command"])

    def test_the_main_session_s_commands_are_left_as_they_are(self, tmp_path: Path) -> None:
        main = tmp_path / "repo"
        a_worktree(main, "wf_abc-1")
        assert hook_output(bash("uv run pytest tests -n 2", main, agent_type=""), main) is None
        assert hook_output(bash("uv run pytest tests -n 2", main), main) is None
        assert not (tmp_path / ".repo-erp-checks").exists()

    def test_a_refusal_still_wins_over_the_temporary_folder(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path / "repo", "wf_abc-1")
        output = hook_output(bash("git commit --no-verify -m wip", tree), tree)
        assert output is not None
        assert output["permissionDecision"] == "deny"
        assert "updatedInput" not in output

    def test_a_command_already_given_its_folder_is_not_given_it_twice(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path / "repo", "wf_abc-1")
        once = str(rewritten(bash("ls", tree), tree)["command"])
        assert hook_output(bash(once, tree), tree) is None

    def test_another_tool_is_left_alone(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path / "repo", "wf_abc-1")
        found: JsonTypes.Object = {"tool_name": "Read", "tool_input": {"file_path": "x"}, "cwd": str(tree)}
        assert hook_output(found, tree) is None
