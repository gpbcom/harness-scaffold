from __future__ import annotations

# Standard library imports
import json
import os
import time
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.tickets.helpers import APPROVED, NEXT, a_session, make_repo, open_ticket, run, write_plan
from tests.harness.tickets.live_run.helpers import SESSION, a_run

GATE = (f"gate {NEXT}", "Gate", False)
WORKING = (f"verifier {NEXT}", "Verify", False)


@pytest.fixture
def config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "config"
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(folder))
    return folder


@pytest.fixture
def main(tmp_path: Path) -> Path:
    repo = make_repo(tmp_path)
    write_plan(repo, NEXT, APPROVED)
    open_ticket(repo, NEXT)
    return repo


class TestCheckLiveRun:
    @pytest.mark.parametrize("force", [[], ["--force"]], ids=["plain", "forced"])
    def test_an_open_ticket_whose_journal_is_still_written_is_refused(
        self, main: Path, config: Path, force: List[str]
    ) -> None:
        a_run(config, main, "wf_live", [WORKING])
        a_session(config, SESSION, alive=True)
        result = run(main, "check", "--ticket", NEXT, *force)
        assert result.returncode == 1
        assert f"{NEXT} has a live ticket-run (wf_live)" in result.stdout

    @pytest.mark.parametrize(
        ("returned", "age_s", "end", "alive"),
        [
            (True, 200, None, True),
            (False, 0, "stopped-by-hand", True),
            (False, 0, None, False),
        ],
        ids=["every agent returned", "stopped by hand", "its session exited"],
    )
    def test_an_open_ticket_whose_run_ended_may_continue(
        self, main: Path, config: Path, returned: bool, age_s: float, end: str, alive: bool
    ) -> None:
        a_run(config, main, "wf_over", [(f"verifier {NEXT}", "Verify", returned)], age_s=age_s, end=end)
        a_session(config, SESSION, alive)
        result = run(main, "check", "--ticket", NEXT)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_run_that_retries_after_a_failed_agent_is_still_live(self, main: Path, config: Path) -> None:
        journal = a_run(config, main, "wf_retry", [(f"verdict page 0 {NEXT}", "Verify", False)]) / "journal.jsonl"
        with journal.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"type": "failed", "key": "k0", "marksFollowers": True}) + "\n")
            handle.write(json.dumps({"type": "started", "key": "k1", "label": f"K01 test-writer {NEXT}"}) + "\n")
        a_session(config, SESSION, alive=True)
        result = run(main, "check", "--ticket", NEXT)
        assert result.returncode == 1
        assert f"{NEXT} has a live ticket-run (wf_retry)" in result.stdout

    def test_a_run_whose_last_agent_failed_long_ago_has_ended(self, main: Path, config: Path) -> None:
        journal = a_run(config, main, "wf_failed", [(f"verifier {NEXT}", "Verify", False)]) / "journal.jsonl"
        with journal.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"type": "failed", "key": "k0", "marksFollowers": True}) + "\n")
        moment = time.time() - 200
        os.utime(journal, (moment, moment))
        a_session(config, SESSION, alive=True)
        result = run(main, "check", "--ticket", NEXT)
        assert (result.returncode, result.stdout) == (0, "")

    def test_the_gate_of_the_only_run_lets_itself_through(self, main: Path, config: Path) -> None:
        a_run(config, main, "wf_own", [GATE])
        result = run(main, "check", "--ticket", NEXT, "--gate")
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_gate_is_refused_while_a_run_past_its_gate_works(self, main: Path, config: Path) -> None:
        a_run(config, main, "wf_own", [GATE])
        a_run(config, main, "wf_other", [(f"gate {NEXT}", "Gate", True), WORKING])
        result = run(main, "check", "--ticket", NEXT, "--gate")
        assert result.returncode == 1
        assert "(wf_other)" in result.stdout

    def test_two_runs_at_their_gate_hold_each_other(self, main: Path, config: Path) -> None:
        a_run(config, main, "wf_one", [GATE])
        a_run(config, main, "wf_two", [GATE])
        result = run(main, "check", "--ticket", NEXT, "--gate")
        assert result.returncode == 1
        assert "(wf_one, wf_two)" in result.stdout
