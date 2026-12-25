"""A worker writes only in its own worktree, never in a Claude Code session's folder (TKT-5, L-192).

On 2026-12-24 a test-writer of T5.19 wrote ``scratchpad/probe/test_probe.py`` into the coordinator's scratchpad,
``/tmp/claude-<uid>/s/<session>/scratchpad/``, and wiped the coordinator's files there.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

import pytest

from bootstrap_harness.hooks.scratch_guard.scratch_guard import ScratchGuard
from bootstrap_harness.models.json_types import JsonTypes

HOOKS = Path(__file__).resolve().parents[3] / ".claude" / "hooks"
SESSION = Path("/tmp") / f"claude-{os.getuid()}" / "s" / "409663372169"
SCRATCHPAD = SESSION / "scratchpad"
PROBE = SCRATCHPAD / "probe" / "test_probe.py"
REASON = "is in a Claude Code session's folder, outside your own worktree"
WORKERS = ["test-writer", "implementer", "frontend-implementer", "doc-writer", "plugin:implementer"]


def a_worktree(base: Path) -> Path:
    tree = base / "worktree"
    tree.mkdir()
    subprocess.run(["git", "init", "-q", str(tree)], check=True)
    return tree


def payload(tool: str, tool_input: JsonTypes.Object, cwd: Path, agent_type: str = "") -> JsonTypes.Object:
    found: JsonTypes.Object = {"tool_name": tool, "tool_input": tool_input, "cwd": str(cwd)}
    if agent_type:
        found["agent_type"] = agent_type
        found["agent_id"] = "a1"
    return found


def write(path: Path, cwd: Path, agent_type: str = "") -> JsonTypes.Object:
    return payload("Write", {"file_path": str(path), "content": "probe"}, cwd, agent_type)


def bash(command: str, cwd: Path, agent_type: str = "") -> JsonTypes.Object:
    return payload("Bash", {"command": command}, cwd, agent_type)


def decision(found: JsonTypes.Object) -> Optional[str]:
    judged = ScratchGuard().decide(found)
    return f"{judged.decision}: {judged.reason}" if judged else None


def hook_decision(hook: str, found: JsonTypes.Object, cwd: Path) -> Optional[str]:
    ran = subprocess.run(
        [sys.executable, str(HOOKS / hook)],
        input=json.dumps(found),
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    if not ran.stdout.strip():
        return None
    output = json.loads(ran.stdout)["hookSpecificOutput"]
    return f"{output['permissionDecision']}: {output['permissionDecisionReason']}"


class TestScratchGuard:
    @pytest.mark.parametrize("agent_type", WORKERS)
    @pytest.mark.parametrize("tool", ["Write", "Edit", "MultiEdit"])
    def test_a_worker_writing_into_the_coordinators_scratchpad_is_denied(
        self, tmp_path: Path, agent_type: str, tool: str
    ) -> None:
        tree = a_worktree(tmp_path)
        found = decision(payload(tool, {"file_path": str(PROBE)}, tree, agent_type))
        assert found is not None
        assert found.startswith(f"deny: {PROBE} {REASON} {tree.resolve()}.")
        assert ".scratch/" in found

    def test_a_notebook_edit_into_a_session_folder_is_denied(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path)
        found = payload("NotebookEdit", {"notebook_path": str(SCRATCHPAD / "a.ipynb")}, tree, "implementer")
        assert (decision(found) or "").startswith("deny:")

    def test_the_main_session_keeps_its_scratchpad(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path)
        assert decision(write(PROBE, tree)) is None
        assert decision(bash(f"rm -rf {SCRATCHPAD}/*", tree)) is None

    @pytest.mark.parametrize("agent_type", ["verifier", "runner", "scribe", "integrator", "general-purpose"])
    def test_an_agent_that_is_no_worker_is_left_to_the_other_guards(self, tmp_path: Path, agent_type: str) -> None:
        tree = a_worktree(tmp_path)
        assert decision(write(PROBE, tree, agent_type)) is None

    def test_a_worker_writing_in_its_own_worktree_is_allowed(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path)
        assert decision(write(tree / "tests" / "test_probe.py", tree, "test-writer")) is None
        assert decision(write(tree / ".scratch" / "probe.py", tree, "test-writer")) is None
        assert decision(bash("mkdir -p .scratch && echo probe > .scratch/out.txt", tree, "test-writer")) is None

    @pytest.mark.parametrize(
        "command",
        [
            f"mkdir -p {SCRATCHPAD}/probe && cat > {PROBE} <<'EOF'\nimport pytest\nEOF",
            f"cd {SCRATCHPAD} && cat > probe/test_probe.py <<'EOF'\nimport pytest\nEOF",
            f"rm -rf {SCRATCHPAD}/*",
            f"uv run pytest tests -q 2>&1 | tee {SCRATCHPAD}/pytest.txt",
            f"echo probe >> {SCRATCHPAD}/notes.md",
            f"python3 probe.py &> {SCRATCHPAD}/out.txt",
            f"cp tests/test_probe.py {SCRATCHPAD}/",
            f"mv {SCRATCHPAD}/live-runs.md /dev/null",
            f"touch {SESSION}/coord/live-runs.md",
            f"bash -c 'rm -rf {SCRATCHPAD}'",
            f"cd {SESSION} && cd scratchpad && rm -f relay.md",
        ],
    )
    def test_a_worker_command_that_writes_into_a_session_folder_is_denied(self, tmp_path: Path, command: str) -> None:
        tree = a_worktree(tmp_path)
        found = decision(bash(command, tree, "test-writer"))
        assert found is not None
        assert found.startswith("deny:")
        assert REASON in found

    @pytest.mark.parametrize(
        "command",
        [
            f"cat {SCRATCHPAD}/notes.md",
            f"ls -la {SESSION}",
            f"cp {SCRATCHPAD}/fixture.json tests/fixture.json",
            f"grep -rn probe {SESSION} > .scratch/found.txt",
            "uv run pytest tests/harness -q -n 2 > /dev/null 2>&1",
            f'echo "see {SCRATCHPAD}/notes.md" > .scratch/note.txt',
            "rm -rf $SCRATCH/probe",
        ],
    )
    def test_a_worker_command_that_only_reads_a_session_folder_is_allowed(self, tmp_path: Path, command: str) -> None:
        tree = a_worktree(tmp_path)
        assert decision(bash(command, tree, "implementer")) is None

    def test_the_ownership_hook_refuses_a_worker_write_into_the_scratchpad(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path)
        found = hook_decision("guard_ownership.py", write(PROBE, tree, "test-writer"), tree)
        assert (found or "").startswith(f"deny: {PROBE} {REASON}")
        assert hook_decision("guard_ownership.py", write(PROBE, tree), tree) is None

    def test_the_git_hook_refuses_a_worker_command_that_wipes_the_scratchpad(self, tmp_path: Path) -> None:
        tree = a_worktree(tmp_path)
        found = hook_decision("guard_git.py", bash(f"rm -rf {SCRATCHPAD}/*", tree, "doc-writer"), tree)
        assert (found or "").startswith("deny:")
        assert REASON in (found or "")
        assert hook_decision("guard_git.py", bash(f"rm -rf {SCRATCHPAD}/*", tree), tree) is None

    @pytest.mark.parametrize("agent", ["test-writer", "implementer", "frontend-implementer", "doc-writer"])
    def test_each_worker_is_told_the_only_folders_it_writes(self, agent: str) -> None:
        text = (HOOKS.parent / "agents" / f"{agent}.md").read_text(encoding="utf-8")
        assert "**Write only in your own worktree**" in text
        assert "`.scratch/` folder" in text
        assert "`/tmp/claude-<uid>/...`" in text

    def test_git_ignores_a_workers_scratch_folder(self) -> None:
        repository = HOOKS.parents[1]
        ignored = subprocess.run(["git", "-C", str(repository), "check-ignore", "-q", ".scratch/probe.py"], check=False)
        assert ignored.returncode == 0
