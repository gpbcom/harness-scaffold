from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.reports.progress.report.progress_report import ProgressReport
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups
from tests.harness.progress.report.helpers import (
    SECTIONS,
    a_repository,
    a_ticket_run,
    gate_done_verify_running,
    running_ticket,
)
from tests.harness.throttle.helpers import (
    finish,
    hook,
    kill_holders,
    payload,
    start_hook,
    throttle_env,
    wait_until_waiting,
)
from tests.harness.tickets.file_lock.helpers import write_plan_with_files
from tests.harness.tickets.helpers import APPROVED, FIELD, OTHER_AREA, PHASE, SAME_AREA, open_ticket, run

USAGE_LINE = "10:58 week 72 resets 2026-12-04T09:00 | five 31\n"
MANY_FILES = [f"backend/services/sales/src/erp_sales/storage/orders/order_repository_{n:02d}.py" for n in range(12)]


def render(main: Path, *refs: str) -> str:
    return ProgressReport(main).render(main, list(refs)).text


class TestProgressReport:
    def test_the_report_has_its_header_and_its_six_sections_in_order(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], ["K01", "K02"])
        a_ticket_run(tmp_path / "config", main, gate_done_verify_running())
        text = render(main, PHASE)
        assert text.splitlines()[0].startswith(f"# 📋 {PHASE} report · 🕒 ")
        positions = [text.index(heading) for heading in SECTIONS]
        assert positions == sorted(positions)
        assert "🏁 Milestone 🟦🟦🟦▫️▫️▫️▫️▫️▫️▫️ 25% · 1/4 tickets done · ⏳ 3 left" in text
        assert "- 🔄 T9.01" in text
        assert "### ⏳ T9.01 · ticket-run · run wf_ticket_run_probe" in text
        assert "| ✅ | T9.01 gate runner | 🟢 haiku | 4m05s | 42k | status: done |" in text
        assert "🔁 1 run(s) · 🤖 worked 4m05s in total" in text
        assert "⚠️" not in text

    def test_an_agent_waiting_for_the_api_throttle_shows_in_the_live_runs_with_why(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        env = throttle_env(tmp_path / "throttle", max_running=1)
        for name in ("HS_THROTTLE_DIR", "HS_THROTTLE_SETTINGS"):
            monkeypatch.setenv(name, env[name])
        assert hook(env, "start", payload("a1", "runner")).returncode == 0
        waiting = start_hook(env, "a2")
        try:
            wait_until_waiting(env, "a2")
            text = render(main, PHASE)
            assert hook(env, "stop", payload("a1")).returncode == 0
            finish(waiting)
        finally:
            kill_holders(tmp_path / "throttle")
        live = text.split(SECTIONS[2])[1].split(SECTIONS[3])[0]
        assert "- 🚦 API throttle (TKT-35): 🤖 1/1 agents running" in live
        assert "- ⏳ implementer a2 waits for the API throttle since " in live
        assert ": 1 of 1 agents running" in live

    def test_a_milestone_that_cannot_be_read_costs_one_line_and_the_rest_prints(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        text = render(a_repository(tmp_path, monkeypatch), "P42")
        milestone = text.split(SECTIONS[0])[1].split(SECTIONS[1])[0]
        shown = [line for line in milestone.splitlines() if line.strip()]
        assert len(shown) == 1
        assert shown[0].startswith("- ⚠️ milestone: could not be read (SETicketGroupError: P42 (P42) holds no ticket")
        assert "🧮 CPU" in text
        assert "💾 disk /:" in text

    def test_gh_offline_costs_one_line_and_the_machine_still_prints(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        text = render(a_repository(tmp_path, monkeypatch, gh_works=False), PHASE)
        assert "⚠️ pull requests: gh is missing, offline or has no GitHub remote here" in text
        assert "🧠 RAM" in text
        assert text.index("⚠️ pull requests") < text.index(SECTIONS[4]) < text.index(SECTIONS[5])

    def test_the_weekly_usage_shows_only_when_its_cache_is_named(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        assert "weekly usage" not in render(main, PHASE)
        cache = tmp_path / "usage.cache"
        cache.write_text(USAGE_LINE, encoding="utf-8")
        monkeypatch.setenv("HS_USAGE_CACHE", str(cache))
        assert "📊 weekly usage: 72% (read at 10:58, resets 2026-12-04T09:00)" in render(main, PHASE)

    def test_a_reason_that_lists_many_files_shows_three_and_how_many_more(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        write_plan_with_files(main, SAME_AREA, APPROVED, MANY_FILES)
        open_ticket(main, SAME_AREA)
        write_plan_with_files(main, OTHER_AREA, APPROVED, MANY_FILES)
        waiting = render(main, PHASE).split(SECTIONS[1])[1].split(SECTIONS[2])[0]
        shown = ", ".join(MANY_FILES[:3])
        assert f"  - ✋ {SAME_AREA} is open: wait for it · file lock on {shown} … and 9 more" in waiting.splitlines()
        assert str(main) not in waiting
        assert all(name in run(main, "check", "--ticket", OTHER_AREA).stdout for name in MANY_FILES)

    def test_no_line_of_the_report_is_longer_than_its_cap(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        write_plan_with_files(main, SAME_AREA, APPROVED, MANY_FILES)
        open_ticket(main, SAME_AREA)
        write_plan_with_files(main, OTHER_AREA, APPROVED, MANY_FILES)
        monkeypatch.setenv("HS_USAGE_CACHE", str(tmp_path / ("x" * 200) / ("y" * 200) / ("z" * 200)))
        shown = render(main, PHASE).splitlines()
        assert max(len(line) for line in shown) <= ProgressReport.LINE_MAX
        assert any(line.startswith("- ⚠️ weekly usage: ") and line.endswith("…") for line in shown)

    def test_the_milestone_counts_what_resolve_counts_and_names_the_roadmap_tickets_off_the_board(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        groups = TicketGroups()
        members = groups.members(main, [PHASE])
        left = len(groups.resolve(main, [PHASE]))
        done = len([ticket for ticket in members if ticket in groups.rule.done.done_tickets(main)])
        text = render(main, PHASE)
        assert (done, left) == (1, 3)
        assert f"· {done}/{len(members)} tickets done · ⏳ {left} left" in text
        assert (
            f"- 🗺️ {FIELD} is in the roadmap but not under {PHASE} on the board, so not counted: "
            "python3 .claude/scripts/github/board.py bootstrap adds it." in text
        )
