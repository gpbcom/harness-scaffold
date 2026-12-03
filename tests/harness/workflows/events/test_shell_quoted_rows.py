"""The workflows pass each event row to ``progress.py event`` as one shell word (LV-P0-09, TKT-10).

The rows of the 📝 Events table hold quotes, ``$`` and backticks: file names, commands, review findings. Written in
double quotes, the shell would expand them, run a command a row quotes, or cut the row at its first quote.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from tests.harness.progress.records.helpers import PROGRESS, SCRIPT, events
from tests.harness.workflows.helpers import PLAN, RUN, js_function

ROWS = [
    (
        "| Stopped: checks failing. Open: ruff src/a.py: don't call `print` | workflow | ❌ |",
        "Stopped: checks failing. Open: ruff src/a.py: don't call `print` | workflow | ❌",
    ),
    (
        "| Fix $HOME and $(touch pwned) and `touch pwned` | workers | 🔁 |",
        "Fix $HOME and $(touch pwned) and `touch pwned` | workers | 🔁",
    ),
    (
        "| It's \"quoted\" and 'single' and \\ back | workflow | ✅ |",
        "It's \"quoted\" and 'single' and \\ back | workflow | ✅",
    ),
    ("| Two\nlines  and\tspaces | workflow | ✅ |", "Two lines and spaces | workflow | ✅"),
]


class TestShellQuotedRows:
    def quoted(self, workflow: str, text: str) -> str:
        code = f"{js_function(workflow, 'shellQuote')}\nprocess.stdout.write(shellQuote({json.dumps(text)}))"
        return subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout

    @pytest.mark.parametrize("workflow", [RUN, PLAN])
    @pytest.mark.parametrize(("row", "written"), ROWS)
    def test_a_row_reaches_the_events_table_as_it_is(
        self, workflow: str, row: str, written: str, tmp_path: Path
    ) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS, encoding="utf-8")
        line = f"{sys.executable} {SCRIPT} event --ticket T9.08 --file {path} --row {self.quoted(workflow, row)}"
        result = subprocess.run(["bash", "-c", line], cwd=tmp_path, capture_output=True, text=True, check=False)
        assert result.returncode == 0, result.stderr
        assert events(path)[-1].split(" | ", 1)[1] == f"{written} |"
        assert not (tmp_path / "pwned").exists()

    def test_both_workflows_quote_the_same_way(self) -> None:
        assert js_function(RUN, "shellQuote") == js_function(PLAN, "shellQuote")
