from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.tickets.helpers import APPROVED, NEXT, PHASE, make_repo, open_ticket, run, write_plan
from tests.harness.tickets.live_run.helpers import a_run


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


class TestJustStartedRun:
    def test_a_run_with_no_agent_yet_counts_for_the_ticket_of_its_arguments(self, main: Path, config: Path) -> None:
        a_run(config, main, "wf_before", [(f"gate {NEXT}", "Gate", True)], age_s=600, arguments="same")
        a_run(config, main, "wf_new", [], arguments="same")
        report = run(main, "watch", PHASE, "--once").stdout
        assert f"🔄 {NEXT}" in report
        assert "no run of it is live" not in report
        assert "(wf_new)" in run(main, "check", "--ticket", NEXT).stdout

    @pytest.mark.parametrize(
        ("arguments", "age_s"),
        [("other", 0), ("", 0), ("same", 200)],
        ids=["other arguments", "none recorded", "quiet since its launch"],
    )
    def test_a_run_with_no_agent_that_shares_nothing_holds_no_ticket(
        self, main: Path, config: Path, arguments: str, age_s: float
    ) -> None:
        a_run(config, main, "wf_before", [(f"gate {NEXT}", "Gate", True)], age_s=600, arguments="same")
        a_run(config, main, "wf_new", [], age_s=age_s, arguments=arguments)
        assert run(main, "check", "--ticket", NEXT).returncode == 0
