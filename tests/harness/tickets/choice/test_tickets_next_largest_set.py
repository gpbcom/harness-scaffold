"""``next`` offers the largest set of approved tickets that change nothing in common, not the greedy one.

With T3.24 open, ``next`` took the waiting tickets in roadmap order: T3.09, whose plan shared files with seven of
them, came first and held them all back, so two tickets started where four could (L-115, TKT-16, TKT-20).
"""

from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.tickets.choice.helpers import (
    FIRST,
    GROUP,
    SECOND,
    THIRD,
    WIDE,
    write_graph,
    write_wide_ticket_plans,
)
from tests.harness.tickets.file_lock.helpers import write_plan_with_files
from tests.harness.tickets.helpers import APPROVED, lines, make_repo, open_ticket, plan_run, run

CONFIG_ENV = "CLAUDE_CONFIG_DIR"
WAITS_FOR = re.compile(r"note: (T\d+\.\d{2}) waits for (T\d+\.\d{2}), which starts now")


def wide_ticket_repo(base: Path) -> Path:
    main = make_repo(base)
    write_wide_ticket_plans(base, main)
    return main


class TestTicketsNextLargestSet:
    def test_next_offers_the_largest_set_where_greedy_roadmap_order_offers_one(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = wide_ticket_repo(tmp_path)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        offered = run(main, "next", *GROUP)
        assert offered.returncode == 0, offered.stderr
        assert lines(offered) == [FIRST, SECOND, THIRD]
        assert WAITS_FOR.findall(offered.stderr) == [(WIDE, FIRST)]

    def test_next_as_json_offers_the_same_largest_set(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = wide_ticket_repo(tmp_path)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        assert json.loads(run(main, "next", *GROUP, "--json").stdout) == [FIRST, SECOND, THIRD]

    def test_watch_can_start_lines_and_held_back_reasons_agree_with_next(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = wide_ticket_repo(tmp_path)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        report = run(main, "watch", *GROUP, "--once").stdout
        assert re.findall(r"▶️ CAN START (\S+)", report) == [FIRST, SECOND, THIRD]
        assert re.findall(r"✋ (T\d+\.\d{2}) starts now", report) == [FIRST]

    def test_every_ticket_next_holds_back_still_passes_check_and_waits_for_one_it_offers(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = wide_ticket_repo(tmp_path)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        offered = run(main, "next", *GROUP)
        held = dict(WAITS_FOR.findall(offered.stderr))
        assert set(held) | set(lines(offered)) == set(GROUP)
        assert set(held.values()) <= set(lines(offered))
        for ticket in GROUP:
            assert run(main, "check", "--ticket", ticket).returncode == 0, ticket

    def test_of_two_largest_sets_next_offers_the_one_that_comes_first_in_roadmap_order(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = make_repo(tmp_path)
        chain = {
            WIDE: "infra/helm",
            FIRST: "infra/helm, packs/countries",
            SECOND: "packs/countries, infra/terraform",
            THIRD: "infra/terraform",
        }
        write_graph(tmp_path, chain)
        for ticket in GROUP:
            write_plan_with_files(main, ticket, APPROVED, [f"docs/tickets/{ticket}/notes.md"])
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        assert lines(run(main, "next", *GROUP)) == [WIDE, SECOND]

    def test_a_ticket_that_overlaps_an_open_ticket_is_left_out_of_the_set(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = wide_ticket_repo(tmp_path)
        open_ticket(main, FIRST)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        waiting: List[str] = [WIDE, SECOND, THIRD]
        offered = run(main, "next", *waiting)
        assert lines(offered) == [SECOND, THIRD]
        assert WAITS_FOR.findall(offered.stderr) == []

    def test_a_ticket_whose_run_is_live_at_its_gate_starts_nothing_it_overlaps(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = wide_ticket_repo(tmp_path)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        plan_run(tmp_path / "config", main, SECOND, returned=False, age_s=0, workflow="ticket-run")
        offered = run(main, "next", *GROUP)
        assert lines(offered) == [FIRST, THIRD]
        assert WAITS_FOR.findall(offered.stderr) == []
        report = run(main, "watch", *GROUP, "--once").stdout
        assert re.findall(r"▶️ CAN START (\S+)", report) == [FIRST, THIRD]
        assert re.findall(r"✋ (T\d+\.\d{2}) starts now", report) == [SECOND]
