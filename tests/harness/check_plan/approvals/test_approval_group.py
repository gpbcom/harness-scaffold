from __future__ import annotations

import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

from bootstrap_harness.tickets.group.plan_approvals import PlanApprovals
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups
from tests.harness.tickets.helpers import (
    APPROVED,
    AWAITING,
    DONE,
    EPIC,
    NEXT,
    OTHER_AREA,
    PHASE,
    SAME_AREA,
    a_session,
    environment,
    make_repo,
    open_ticket,
    plan_run,
    repo_root,
    write_plan,
)

FAILS_FOR_OTHER_AREA = f"{shlex.quote(sys.executable)} -c \"import sys; sys.exit(sys.argv[1] == '{OTHER_AREA}')\""


class TestApprovalGroup:
    def _approve(
        self, main: Path, config: Path, *refs: str, check_plan: str = "true"
    ) -> subprocess.CompletedProcess[str]:
        config.mkdir(exist_ok=True)
        env: Dict[str, str] = {**environment(main.parent / "graph.json", check_plan), "CLAUDE_CONFIG_DIR": str(config)}
        script = repo_root() / ".claude" / "scripts" / "tickets" / "tickets.py"
        return subprocess.run(
            [sys.executable, str(script), "approve", *refs],
            cwd=main,
            check=False,
            capture_output=True,
            text=True,
            env=env,
            timeout=60,
        )

    def _lines(self, result: subprocess.CompletedProcess[str]) -> List[str]:
        return [line for line in result.stdout.splitlines() if line.strip()]

    def _stopped_ticket(self, tmp_path: Path) -> Path:
        main = make_repo(tmp_path)
        open_ticket(main, NEXT)
        state = main / ".git" / "erp" / NEXT / "state.json"
        content = json.loads(state.read_text(encoding="utf-8"))
        content["integrated"] = ["K01"]
        state.write_text(json.dumps(content), encoding="utf-8")
        write_plan(main, NEXT, AWAITING)
        return main

    def test_a_failing_plan_is_left_awaiting_and_the_others_are_approved(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        for ticket in (NEXT, OTHER_AREA, SAME_AREA):
            write_plan(main, ticket, AWAITING)
        result = self._approve(main, tmp_path / "config", PHASE, check_plan=FAILS_FOR_OTHER_AREA)
        output = self._lines(result)
        assert result.returncode == 1
        assert len(output) == 3
        assert f"❌ {OTHER_AREA}: PLAN.md fails check_plan.py, left awaiting approval." in output
        assert sum(1 for line in output if line.startswith("🟢")) == 2
        assert AWAITING in (main / "docs" / "tickets" / OTHER_AREA / "PLAN.md").read_text(encoding="utf-8")
        for ticket in (NEXT, SAME_AREA):
            assert APPROVED in (main / "docs" / "tickets" / ticket / "PLAN.md").read_text(encoding="utf-8")

    def test_a_ticket_without_a_plan_fails_the_group_but_not_the_others(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        write_plan(main, NEXT, AWAITING)
        result = self._approve(main, tmp_path / "config", EPIC)
        output = self._lines(result)
        assert result.returncode == 1
        assert len(output) == 2
        assert f"❌ {OTHER_AREA}: no PLAN.md, nothing to approve." in output
        assert APPROVED in (main / "docs" / "tickets" / NEXT / "PLAN.md").read_text(encoding="utf-8")

    def test_an_approved_plan_is_reported_and_left_unchanged(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        plan = write_plan(main, NEXT, APPROVED)
        before = plan.read_text(encoding="utf-8")
        result = self._approve(main, tmp_path / "config", NEXT)
        assert result.returncode == 0
        assert self._lines(result) == [f"✅ {NEXT}: plan already approved."]
        assert plan.read_text(encoding="utf-8") == before

    def test_a_group_whose_every_ticket_is_done_prints_one_line(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        result = self._approve(main, tmp_path / "config", DONE)
        output = self._lines(result)
        assert result.returncode == 0
        assert len(output) == 1
        assert output[0].startswith("🏁")

    def test_a_stopped_ticket_takes_its_changed_plan_and_keeps_its_state(self, tmp_path: Path) -> None:
        main = self._stopped_ticket(tmp_path)
        state = main / ".git" / "erp" / NEXT / "state.json"
        before = state.read_bytes()
        result = self._approve(main, tmp_path / "config", NEXT)
        folder = main / "docs" / "tickets" / NEXT
        assert result.returncode == 0
        assert self._lines(result) == [f"🟢 {NEXT}: changed plan approved, the next run resumes with it"]
        assert APPROVED in (folder / "PLAN.md").read_text(encoding="utf-8")
        assert "Changed plan approved by the person (group approval)" in (folder / "PROGRESS.md").read_text(
            encoding="utf-8"
        )
        assert state.read_bytes() == before

    def test_a_stopped_ticket_with_a_live_run_is_not_approved(self, tmp_path: Path) -> None:
        main = self._stopped_ticket(tmp_path)
        config = tmp_path / "config"
        plan_run(config, main, NEXT, returned=False, age_s=0, workflow="ticket-run")
        a_session(config, "session", alive=True)
        result = self._approve(main, config, NEXT)
        output = self._lines(result)
        assert result.returncode == 1
        assert len(output) == 1
        assert output[0].startswith(f"❌ {NEXT}: ")
        assert AWAITING in (main / "docs" / "tickets" / NEXT / "PLAN.md").read_text(encoding="utf-8")

    def test_an_empty_group_gives_one_line_and_exit_code_zero(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        lines, code = PlanApprovals(TicketGroups()).approve_group(main, [])
        assert code == 0
        assert len(lines) == 1
        assert lines[0].startswith("🏁")
