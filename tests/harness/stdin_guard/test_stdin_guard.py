"""A Bash command whose ``cat`` waits on the tool's standard input is refused before it runs (TKT-5, L-220).

On 2027-01-01 two implementers of T9.50 (run wf_184f0625-0ad) each began a command with a bare ``cat`` before the
heredoc they meant: the Bash tool's standard input is a socket that never closes, so each waited 10 minutes, until
the tool's timeout.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Optional

import pytest

from bootstrap_harness.hooks.shell.bash_command_reader import BashCommandReader
from bootstrap_harness.hooks.stdin_guard.stdin_guard import StdinGuard
from bootstrap_harness.models.json_types import JsonTypes

HOOK = Path(__file__).resolve().parents[3] / ".claude" / "hooks" / "guard_git.py"
REASON = "reads the Bash tool's standard input, which never closes"
INCIDENTS = [
    "cat > .scratch_k10.py 2>/dev/null; rm -f .scratch_k10.py; mkdir -p .scratch && cat > .scratch/edit.py <<'EOF'\n"
    "print('edit')\nEOF\npython3 .scratch/edit.py && rm -rf .scratch",
    "cat > /dev/null && mkdir -p .scratch && cat > .scratch/make.py <<'EOF'\nprint('make')\nEOF\n"
    "python3 .scratch/make.py && rm -rf .scratch",
]
WAITING = [
    "cat",
    "cat > out.txt",
    "cat >> out.txt",
    "cat -",
    "cat -n",
    "cat - notes.txt",
    "cat 2>/dev/null > out.txt",
    "cat >out.txt 2>&1",
    "cat &> out.txt",
    "/bin/cat > out.txt",
    "LC_ALL=C cat > out.txt",
    "ls && cat > out.txt",
    "cat > out.txt | tee copy.txt",
    "if true; then cat > out.txt; fi",
    "{ cat > out.txt; }",
    "echo start\ncat > out.txt",
    "bash -c 'cat > out.txt'",
    "git status && cat > f <<'EOF'\nbody\nEOF\ncat > g",
]
READING = [
    "cat notes.txt",
    "cat -n notes.txt",
    "cat -- -notes.txt",
    "cat < notes.txt",
    "cat 0< notes.txt",
    "cat <<'EOF'\nbody\nEOF",
    "cat > out.txt <<'EOF'\nbody\nEOF",
    "cat >> out.txt <<-EOF\n\tbody\n\tEOF",
    "cat<<EOF > out.txt\nbody\nEOF",
    "cat <<< 'body' > out.txt",
    "cat <(ls) > out.txt",
    "echo body | cat",
    "echo body | cat > out.txt",
    "echo body |& cat -n",
    "echo 'cat > out.txt'",
    'grep "cat" notes.txt',
    'echo "; cat; " > out.txt',
    "python3 - <<'EOF'\ncat > out.txt\ncat\nEOF",
    "catalog > out.txt",
    "bash -c 'cat notes.txt'",
    "git commit -m 'cat'",
    "echo 'unbalanced",
]


def bash(command: str) -> JsonTypes.Object:
    return {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": "/tmp"}


def decision(found: JsonTypes.Object) -> Optional[str]:
    judged = StdinGuard().decide(found)
    return f"{judged.decision}: {judged.reason}" if judged else None


def hook_decision(found: JsonTypes.Object, cwd: Path) -> Optional[str]:
    ran = subprocess.run(
        [sys.executable, str(HOOK)], input=json.dumps(found), cwd=cwd, capture_output=True, text=True, check=True
    )
    if not ran.stdout.strip():
        return None
    output = json.loads(ran.stdout).get("hookSpecificOutput", {})
    return f"{output.get('permissionDecision')}: {output.get('permissionDecisionReason')}"


class TestStdinGuard:
    @pytest.mark.parametrize("command", INCIDENTS)
    def test_the_commands_of_the_incident_are_refused_by_the_hook(self, tmp_path: Path, command: str) -> None:
        found = hook_decision({**bash(command), "cwd": str(tmp_path)}, tmp_path)
        assert found is not None
        assert found.startswith("deny: ")
        assert REASON in found
        assert "heredoc" in found
        assert "Write tool" in found

    @pytest.mark.parametrize("agent_type", ["", "implementer", "test-writer", "plugin:runner"])
    @pytest.mark.parametrize("command", WAITING)
    def test_a_cat_that_waits_on_standard_input_is_denied_for_every_caller(self, command: str, agent_type: str) -> None:
        found = decision({**bash(command), "agent_type": agent_type})
        assert found is not None
        assert found.startswith("deny: ")
        assert REASON in found

    @pytest.mark.parametrize("command", READING)
    def test_a_cat_with_a_file_an_input_or_a_pipe_and_text_that_only_mentions_cat_pass(self, command: str) -> None:
        assert decision(bash(command)) is None

    @pytest.mark.parametrize("command", READING)
    def test_the_hook_lets_the_same_commands_run(self, tmp_path: Path, command: str) -> None:
        found = hook_decision({**bash(command), "cwd": str(tmp_path)}, tmp_path)
        assert found is None or REASON not in found

    @pytest.mark.parametrize("tool", ["Write", "Edit", "Read"])
    def test_other_tools_are_left_alone(self, tool: str) -> None:
        assert decision({"tool_name": tool, "tool_input": {"command": "cat"}}) is None

    def test_the_reader_tells_a_command_a_pipe_feeds(self) -> None:
        reader = BashCommandReader()
        plain = reader.segments("cat > out.txt | tee copy.txt && echo done")
        scoped = reader.scoped_segments("(echo body | cat) && cat")
        assert plain is not None
        assert scoped is not None
        assert [segment.piped_in for segment in plain] == [False, True, False]
        assert [segment.piped_in for segment in scoped] == [False, True, False]
