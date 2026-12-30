from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable, Dict

import pytest
from typer.testing import Result

from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading
from hscaffold.module.ticket.exception import SETicketPlanNotApproved
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.helpers import a_task

TASK_FILES = {"K01": "tests/sample/test_sample.py", "K02": "src/sample/sample.py"}
WORKER_SCRIPT = f"""\
import json
import re
import sys
from pathlib import Path

if sys.argv[1:] == ["--version"]:
    sys.stdout.write("stand-in 1.0.0\\n")
    raise SystemExit(0)
prompt = sys.stdin.read()
files = {TASK_FILES!r}
found = re.search(r"^Task: (\\S+)", prompt, re.MULTILINE)
if found and found.group(1) in files:
    target = Path.cwd() / files[found.group(1)]
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("# " + found.group(1) + "\\n", encoding="utf-8")
answer = {{"status": "done"}}
if prompt.startswith("Agent: reviewer"):
    answer = {{"verdict": "approve", "findings": []}}
if prompt.startswith("Agent: explainer"):
    answer = {{"explain": "# Explanation\\n", "implementation": "# Implementation\\n"}}
sys.stdout.write(json.dumps({{"result": json.dumps(answer), "is_error": False}}))
"""
TICKET = "T1.01"


class TestTicketRunCommand:
    def _git(self, project: Path, *arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=project, capture_output=True, text=True, check=True)
        return done.stdout

    def _plan(self, project: Path) -> TicketPlanFile:
        return TicketPlanFile(project / "docs" / "tickets" / TICKET)

    def _write_plan(self, project: Path, approved: bool) -> None:
        plan = self._plan(project)
        plan.write(
            "Sample",
            [
                a_task("K01", agent="test-writer", files=[TASK_FILES["K01"]]),
                a_task("K02", agent="implementer", depends_on=["K01"], files=[TASK_FILES["K02"]]),
            ],
        )
        if approved:
            lines = plan.path.read_text(encoding="utf-8").splitlines()
            lines[0] = plan.approved_line()
            plan.path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    @pytest.fixture(autouse=True)
    def repository(self, project: Path, stand_in_claude: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        (stand_in_claude / "stand_in.py").write_text(WORKER_SCRIPT, encoding="utf-8")
        (project / "harness.yaml").write_text(
            (project / "harness.yaml").read_text(encoding="utf-8").replace("languages: [python]", "languages: []"),
            encoding="utf-8",
        )
        monkeypatch.setattr(
            MachineMeter,
            "read",
            lambda self: MachineReading(cpu_percent=1.0, memory_used_bytes=1, memory_total_bytes=100),
        )
        self._git(project, "init", "-q")
        self._git(project, "config", "user.email", "test@example.com")
        self._git(project, "config", "user.name", "Test")
        self._git(project, "config", "commit.gpgsign", "false")

    def _commit(self, project: Path) -> str:
        self._git(project, "add", "-A")
        self._git(project, "commit", "-q", "-m", "start")
        return self._git(project, "log", "--oneline")

    def test_an_approved_plan_of_two_waves_builds_its_files_and_commits_nothing(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        self._write_plan(project, approved=True)
        log = self._commit(project)
        result = invoke(["ticket", "run", TICKET])
        assert result.exit_code == 0, result.output
        for name in TASK_FILES.values():
            assert (project / name).is_file()
        assert self._git(project, "log", "--oneline") == log

    def test_a_second_call_while_the_push_awaits_exits_non_zero_and_changes_no_file(
        self, project: Path, invoke: Callable[..., Result], snapshot: Callable[[], Dict[str, bytes]]
    ) -> None:
        self._write_plan(project, approved=True)
        self._commit(project)
        assert invoke(["ticket", "run", TICKET]).exit_code == 0

        def outside_git() -> Dict[str, bytes]:
            return {name: data for name, data in snapshot().items() if not name.startswith(".git/")}

        before = outside_git()
        assert invoke(["ticket", "run", TICKET]).exit_code != 0
        assert outside_git() == before

    def test_a_plan_not_approved_is_refused_and_creates_nothing(
        self, project: Path, invoke: Callable[..., Result], snapshot: Callable[[], Dict[str, bytes]]
    ) -> None:
        self._write_plan(project, approved=False)
        self._commit(project)
        before = snapshot()
        result = invoke(["ticket", "run", TICKET])
        assert result.exit_code == 1
        assert isinstance(result.exception, SETicketPlanNotApproved) or SETicketPlanNotApproved.__name__ in (
            result.output
        )
        assert not any((project / name).exists() for name in TASK_FILES.values())
        assert {k: v for k, v in snapshot().items() if not k.startswith(".git/")} == {
            k: v for k, v in before.items() if not k.startswith(".git/")
        }

    def test_a_ticket_with_no_plan_exits_one(self, project: Path, invoke: Callable[..., Result]) -> None:
        self._commit(project)
        result = invoke(["ticket", "run", TICKET])
        assert result.exit_code == 1
        assert not any((project / name).exists() for name in TASK_FILES.values())
