"""``progress.py coordinator`` measures the main session's work outside the ticket workflows (TKT-30, LV-P0-15).

The P0 report could not say what the coordinator's twelve harness merges cost. The command reads the main sessions'
transcripts and those of the agents they started (the Agent tool), never the workflows' steps, which the timings of
each ticket already count, and splits the time and the tokens by the branch they worked on.
"""

from __future__ import annotations

# Standard library imports
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

REPOSITORY = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY / ".claude" / "scripts" / "reports" / "progress.py"
WORK = "docs/tickets/HARNESS-WORK-P9.md"


def main_checkout() -> Path:
    out = subprocess.run(
        ["git", "-C", str(REPOSITORY), "worktree", "list", "--porcelain"], capture_output=True, text=True, check=True
    ).stdout
    return Path(out.splitlines()[0].split(" ", 1)[1])


def row(stamp: str, branch: str = "", ident: str = "", usage: Optional[Dict[str, int]] = None) -> JsonTypes.Object:
    found: JsonTypes.Object = {"timestamp": f"2026-11-28T{stamp}"}
    if branch:
        found["gitBranch"] = branch
    if usage is not None:
        found["message"] = {"id": ident, "model": "claude-opus-5", "usage": usage}
    return found


def write(path: Path, rows: List[JsonTypes.Object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(item) + "\n" for item in rows), encoding="utf-8")


def transcripts(config_dir: Path) -> None:
    """Write a main session (harness work, then ticket work), a helper agent on a fix branch, and a workflow step."""
    project = config_dir / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(main_checkout()))
    harness = {"output_tokens": 1000, "cache_read_input_tokens": 9000}
    write(
        project / "s1.jsonl",
        [
            row("09:00:00", "feature/harness-x", "h0", harness),
            row("10:00:00", "feature/harness-x", "h1", harness),
            row("10:00:01", "feature/harness-x", "h1", harness),
            row("10:02:00", "feature/harness-x"),
            row("10:30:00", "feature/tickets", "t1", {"output_tokens": 5000}),
            row("10:31:00"),
        ],
    )
    helper = {"output_tokens": 2000, "cache_read_input_tokens": 8000}
    write(project / "s1" / "subagents" / "agent-x.jsonl", [row("10:05:00", "bugfix/y", "b1", helper), row("10:06:00")])
    write(
        project / "s1" / "subagents" / "workflows" / "wf" / "agent-w.jsonl",
        [row("10:10:00", "feature/tickets", "w1", {"output_tokens": 900_000}), row("10:11:00")],
    )


def a_repository(tmp_path: Path, started: str = "") -> Path:
    top = tmp_path / "repo"
    (top / "docs" / "tickets").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(top)], check=True)
    if started:
        progress = top / "docs" / "tickets" / "T9.01" / "PROGRESS.md"
        progress.parent.mkdir()
        progress.write_text(f"| 🕒 Ticket started | {started} |\n", encoding="utf-8")
    return top


def coordinator(top: Path, config_dir: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(config_dir)}
    command = [sys.executable, str(SCRIPT), "coordinator", "--phase", "P9", "--until", "2026-11-28T11:00:00", *args]
    return subprocess.run(command, cwd=top, capture_output=True, text=True, env=env, check=False)


class TestProgressCoordinator:
    def test_the_work_is_split_by_branch_with_each_call_counted_once_and_the_workflows_left_out(
        self, tmp_path: Path
    ) -> None:
        config_dir = tmp_path / "config"
        transcripts(config_dir)
        top = a_repository(tmp_path)
        result = coordinator(top, config_dir, "--since", "2026-11-28T09:30:00", "--write")
        assert result.returncode == 0, result.stderr
        text = (top / WORK).read_text(encoding="utf-8")
        assert "| 💬 Main sessions | 1 |" in text
        assert "| 🤖 Helper agents (outside the workflows) | 1 |" in text
        assert (
            "| 🧰 Harness and fix branches (feature/harness-*, bugfix/*, hotfix/*) | 3m00s | 0k | 3k | 0k | 17k | 20k |"
            in text
        )
        assert "| 🎫 Tickets' branch (feature/tickets) | 1m00s | 0k | 5k | 0k | 0k | 5k |" in text
        assert "| 🪙 Tokens (input, output, cache write, cache read) | 25k |" in text
        assert "| `feature/harness-x` | harness | 2m00s | 10k |" in text
        assert "| `bugfix/y` | harness | 1m00s | 10k |" in text
        assert "<!-- coordinator -->" in text
        assert "<!-- /coordinator -->" in text

    def test_the_window_starts_with_the_first_ticket_of_the_phase(self, tmp_path: Path) -> None:
        config_dir = tmp_path / "config"
        transcripts(config_dir)
        top = a_repository(tmp_path, started="2026-11-28 10:20:00")
        result = coordinator(top, config_dir)
        assert result.returncode == 0, result.stderr
        assert "| 🕒 From | 2026-11-28 10:20:00 |" in result.stdout
        assert "| 🤖 Helper agents (outside the workflows) | 0 |" in result.stdout
        assert not (top / WORK).exists()

    def test_a_phase_with_no_ticket_started_needs_a_since(self, tmp_path: Path) -> None:
        config_dir = tmp_path / "config"
        transcripts(config_dir)
        result = coordinator(a_repository(tmp_path), config_dir)
        assert result.returncode == 1
        assert "--since" in result.stderr
