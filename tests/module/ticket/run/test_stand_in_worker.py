from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import ClassVar, List, Tuple

# First-party imports
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestStandInWorker:
    """The stand-in worker counts the runs of each key exactly, however many processes run it at once."""

    PROCESSES: ClassVar[int] = 24
    BOOT_S: ClassVar[float] = 1.5
    PROMPT: ClassVar[str] = "Agent: reviewer\nTask: review\n"

    def _start(self, adapter: StandInWorkerAdapter, cwd: Path) -> List[subprocess.Popen[str]]:
        return [
            subprocess.Popen(
                [sys.executable, "-c", adapter.script, str(adapter.folder), adapter.SCENARIO_NAME],
                cwd=cwd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
            )
            for _ in range(self.PROCESSES)
        ]

    def _answer(self, child: subprocess.Popen[str]) -> Tuple[str, str]:
        assert child.stdout is not None
        assert child.stderr is not None
        stdout, stderr = child.stdout.read(), child.stderr.read()
        child.wait(timeout=60)
        return stdout, stderr

    def test_concurrent_runs_of_one_key_each_count_once(self, tmp_path: Path) -> None:
        checkout = tmp_path / "checkout"
        checkout.mkdir()
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", checkout, [])
        children = self._start(adapter, checkout)
        time.sleep(self.BOOT_S)
        for child in children:
            assert child.stdin is not None
            child.stdin.write(self.PROMPT)
        for child in children:
            assert child.stdin is not None
            child.stdin.close()
        answers = [self._answer(child) for child in children]
        for child, (stdout, stderr) in zip(children, answers, strict=True):
            assert child.returncode == 0, stderr
            assert json.loads(stdout) == {"verdict": "approve", "findings": []}
        counter = adapter.folder / "count-review.txt"
        assert counter.read_text(encoding="utf-8") == str(self.PROCESSES)
        assert [path.name for path in adapter.folder.iterdir() if path.name.startswith("count-")] == [counter.name]
        assert len([run for run in adapter.runs() if run["event"] == "start"]) == self.PROCESSES
