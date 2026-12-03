from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

import pytest

from tests.harness.ticket_tree.helpers import TICKET, environment, make_repo, run, script_path, worker_writes
from tests.harness.workflows.helpers import RUN, repo_root

FILE_COUNT = 90
GATE_BUDGET_BYTES = 2_000
FILES: Dict[str, str] = {
    f"backend/inventory/src/inventory/service/stock/movements/stock_movement_rule_{n:02d}.py": "x = 1\n"
    for n in range(FILE_COUNT)
}
SCRIPT = "python3 .claude/scripts/tickets/ticket_tree.py"


def gate_command(name: str) -> str:
    """Return the command of one step of the run gate, as ``ticket-run.js`` writes it."""
    text = (repo_root() / RUN).read_text(encoding="utf-8")
    found = re.search(rf"\{{ name: '{name}', command: `([^`]*)`", text)
    assert found is not None, name
    return found.group(1)


def run_gate_command(main: Path, name: str) -> str:
    """Run the gate's command of ``name`` in the fixture repository and return what it printed."""
    command = gate_command(name).replace("${ID}", TICKET)
    assert command.startswith(SCRIPT), command
    args = [sys.executable, str(script_path()), *shlex.split(command[len(SCRIPT) :])]
    result = subprocess.run(
        args, cwd=main, check=True, capture_output=True, text=True, encoding="utf-8", env=environment(), timeout=120
    )
    return result.stdout + result.stderr


@pytest.fixture
def many_files(tmp_path: Path) -> Path:
    main = make_repo(tmp_path)
    assert run(main, "prepare").returncode == 0
    worker_writes(main, "w1", "K01", FILES)
    assert run(main, "integrate", "--task", "K01").returncode == 0
    return main


class TestGateOutputSize:
    """Gap 5 of T1.17: the run gate's ``status`` and ``prepare`` print what the gate reads, not the paths (TKT-7)."""

    def test_a_ticket_with_many_files_keeps_the_gate_output_under_its_budget(self, many_files: Path) -> None:
        printed = [run_gate_command(many_files, name) for name in ("integrated", "prepare")]
        assert sum(len(text.encode("utf-8")) for text in printed) < GATE_BUDGET_BYTES

    def test_the_gate_still_reads_the_integrated_tasks_the_home_and_the_tree(self, many_files: Path) -> None:
        status = json.loads(run_gate_command(many_files, "integrated"))
        prepared = json.loads(run_gate_command(many_files, "prepare"))
        assert status["integrated"] == ["K01"]
        assert prepared["home"] == str(many_files)
        assert re.fullmatch(r"[0-9a-f]{40}", prepared["tree"])
        assert status["path_count"] == prepared["path_count"] == FILE_COUNT + 1

    def test_every_other_caller_still_gets_the_paths(self, many_files: Path) -> None:
        for command in ("status", "prepare"):
            result = run(many_files, command)
            assert result.returncode == 0, result.stderr
            paths: List[str] = json.loads(result.stdout)["paths"]
            assert set(FILES) <= set(paths)
