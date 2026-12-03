"""The timings count each API call once, and measure the context of each step's first call (TKT-10, LV-P0-15).

A transcript writes one row per content block of a reply, and each row carries the reply's whole usage: summing the
rows counted the tokens of P0 about 2.4 times. The first call of a step tells the context every step pays before it
does anything.
"""

from __future__ import annotations

# Standard library imports
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

REPOSITORY = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY / ".claude" / "scripts" / "reports" / "progress.py"
TICKET = "T9.09"
RUN_ID = "wf_tokens_probe"
FIRST = {"output_tokens": 100_000, "cache_creation_input_tokens": 200_000, "cache_read_input_tokens": 700_000}
SECOND = {"output_tokens": 50_000, "cache_read_input_tokens": 450_000}


def main_checkout() -> Path:
    out = subprocess.run(
        ["git", "-C", str(REPOSITORY), "worktree", "list", "--porcelain"], capture_output=True, text=True, check=True
    ).stdout
    return Path(out.splitlines()[0].split(" ", 1)[1])


def row(stamp: str, ident: str, usage: Dict[str, int]) -> str:
    message = {"id": ident, "model": "claude-sonnet-5", "usage": usage}
    return json.dumps({"timestamp": f"2026-11-28T{stamp}", "message": message})


def a_run(config_dir: Path) -> None:
    """Write a workflow run of one step whose first reply is written as three rows, and a second reply."""
    project = config_dir / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(main_checkout()))
    run = project / "session" / "subagents" / "workflows" / RUN_ID
    run.mkdir(parents=True)
    journal = [
        {"type": "started", "key": "k1", "label": f"{TICKET} K01 implementer", "phase": "Waves", "agentId": "a1"},
        {"type": "result", "key": "k1", "result": {"status": "done"}},
    ]
    (run / "journal.jsonl").write_text("".join(json.dumps(event) + "\n" for event in journal), encoding="utf-8")
    rows: List[str] = [row(f"10:00:0{n}", "m1", FIRST) for n in range(3)] + [row("10:01:00", "m2", SECOND)]
    (run / "agent-a1.jsonl").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (run / "agent-a1.meta.json").write_text(json.dumps({"model": "claude-sonnet-5"}), encoding="utf-8")


def progress(config_dir: Path, *args: str) -> str:
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(config_dir)}
    result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


class TestProgressTokens:
    def test_the_rows_of_one_reply_are_counted_once_in_the_timings(self, tmp_path: Path) -> None:
        a_run(tmp_path)
        text = progress(tmp_path, "timings", "--ticket", TICKET)
        assert "| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **1.50M** |" in text
        assert "| 🔵 sonnet | 0k | 150k | 200k | 1.15M | **1.50M** |" in text

    def test_the_context_of_each_step_s_first_call_is_measured(self, tmp_path: Path) -> None:
        a_run(tmp_path)
        text = progress(tmp_path, "timings", "--ticket", TICKET)
        assert "| 📦 Context of a step's first call (smallest · median · largest) | 900k · 900k · 900k |" in text

    def test_the_progress_report_counts_each_reply_once(self, tmp_path: Path) -> None:
        a_run(tmp_path)
        text = progress(tmp_path, "once", "--run", RUN_ID)
        assert "🪙 150k" in text
        assert f"| ✅ | {TICKET} K01 implementer | 🔵 sonnet | 1m00s | 150k | status: done |" in text
