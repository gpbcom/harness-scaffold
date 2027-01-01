"""``next``, ``watch`` and ``check`` apply one start rule, so the coordinator never starts what ``next`` held back.

``next`` held T1.15 back while ``check --ticket T1.15`` let it start: ``check`` did not count a ticket whose
``ticket-run`` was live at its gate, and ``watch`` printed ``CAN START`` for two tickets of the same area where ``next``
returned one (TKT-16, TKT-20).
"""

from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import Callable, Dict, List, Set

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups
from bootstrap_harness.tickets.start.start_rule import StartRule
from bootstrap_harness.tickets.start.ticket_graph_file import TicketGraphFile
from tests.harness.tickets.helpers import (
    APPROVED,
    DONE,
    FIELD,
    GRAPH_ENV,
    NEXT,
    OTHER_AREA,
    PHASE,
    SAME_AREA,
    finish_on_shared_branch,
    git,
    lines,
    make_repo,
    open_ticket,
    plan_run,
    repo_root,
    run,
    write_plan,
)

TICKETS = (NEXT, SAME_AREA, OTHER_AREA, FIELD)
CONFIG_ENV = "CLAUDE_CONFIG_DIR"
CLOSED_ENV = "HS_CLOSED_ISSUES"
WAITS_FOR = re.compile(r"note: (T\d+\.\d{2}) waits for (T\d+\.\d{2}), which starts now")
ORCHESTRATOR = "src/hscaffold/model/core/config/orchestrator"
NOT_STARTING = "T9.06"


def nothing_runs(config: Path, main: Path) -> Set[str]:
    return set()


def a_ticket_is_open(config: Path, main: Path) -> Set[str]:
    open_ticket(main, NEXT)
    return {NEXT}


def a_run_is_at_its_gate(config: Path, main: Path) -> Set[str]:
    plan_run(config, main, NEXT, returned=False, age_s=0, workflow="ticket-run")
    return {NEXT}


def a_ticket_is_finished(config: Path, main: Path) -> Set[str]:
    finish_on_shared_branch(main, NEXT)
    return {NEXT}


def check_passes(main: Path, ticket: str) -> bool:
    return run(main, "check", "--ticket", ticket).returncode == 0


def real_graph_repo(base: Path, config: Path) -> List[str]:
    """Build a repository on the real ticket graph, read only, and return the tickets of P1.

    P0 is merged but for its last ticket (so no phase gate holds P1) and so is the first third of P1; the first P1
    ticket free to start is open, the next one that shares an area with a later free one is at its gate, and every
    other P1 ticket is approved.
    """
    tickets: Dict[str, JsonTypes.Object] = json.loads(
        (repo_root() / TicketGraphFile.GRAPH).read_text(encoding="utf-8")
    )["tickets"]
    first = sorted((t for t in tickets if t.startswith("T0.")), key=lambda t: int(t.split(".")[1]))
    phase = sorted((t for t in tickets if t.startswith("T1.")), key=lambda t: int(t.split(".")[1]))
    merged = set(first[:-1]) | set(phase[: len(phase) // 3])
    main = base / "main"
    for ticket in merged:
        (main / "docs" / "tickets" / ticket).mkdir(parents=True)
        (main / "docs" / "tickets" / ticket / "EXPLAIN.md").write_text("# Explain\n", encoding="utf-8")
    git(base, "init", "-q", "-b", "develop", str(main))
    git(main, "add", "-A")
    git(main, "commit", "-q", "-m", "P0 and a third of P1 merged")
    rule, graph = StartRule(), TicketGraphFile()
    free = [t for t in phase if t not in merged and all(d in merged for d in graph.deps_of(tickets, t))]
    for ticket in phase:
        if ticket not in merged:
            write_plan(main, ticket, APPROVED)
    if free:
        open_ticket(main, free[0])
    areas = {ticket: graph.area_of(tickets, ticket) for ticket in free}
    gate = [t for i, t in enumerate(free[1:], 1) if any(rule.shared_areas(areas[t], areas[o]) for o in free[i + 1 :])]
    if gate:
        plan_run(config, main, gate[0], returned=False, age_s=0, workflow="ticket-run")
    return [ticket for ticket in phase if ticket not in merged]


class TestTicketsNextAgreesWithCheck:
    @pytest.mark.parametrize(
        "situation",
        [nothing_runs, a_ticket_is_open, a_run_is_at_its_gate, a_ticket_is_finished],
        ids=["nothing runs", "a ticket is open", "a run is at its gate", "a ticket is finished"],
    )
    def test_next_offers_a_ticket_exactly_when_check_lets_it_start(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, situation: Callable[[Path, Path], Set[str]]
    ) -> None:
        main = make_repo(tmp_path)
        for ticket in TICKETS:
            write_plan(main, ticket, APPROVED)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        running = situation(tmp_path / "config", main)
        for ticket in TICKETS:
            if ticket in running:
                continue
            offered = lines(run(main, "next", ticket)) == [ticket]
            assert offered == check_passes(main, ticket), ticket

    def test_check_refuses_a_ticket_that_shares_its_area_with_a_run_at_its_gate(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = make_repo(tmp_path)
        write_plan(main, NEXT, APPROVED)
        write_plan(main, SAME_AREA, APPROVED)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        plan_run(tmp_path / "config", main, NEXT, returned=False, age_s=0, workflow="ticket-run")
        result = run(main, "check", "--ticket", SAME_AREA)
        assert result.returncode == 1
        assert lines(result) == [f"{NEXT} starts now and changes the same area: wait for it (area lock)."]
        assert lines(run(main, "next", SAME_AREA)) == []

    @pytest.mark.parametrize(("earlier", "later"), [("T9.50", "T9.71"), ("T9.99", "T10.01")])
    def test_of_two_runs_at_their_gate_on_one_area_only_the_later_one_waits(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, earlier: str, later: str
    ) -> None:
        main = make_repo(tmp_path)
        entry: JsonTypes.Object = {"deps": [], "external": [], "area": ORCHESTRATOR, "size": "S"}
        graph = {"tickets": {ticket: entry for ticket in (DONE, NOT_STARTING, earlier, later)}}
        (tmp_path / "graph.json").write_text(json.dumps(graph), encoding="utf-8")
        monkeypatch.setenv(GRAPH_ENV, str(tmp_path / "graph.json"))
        monkeypatch.setenv(CLOSED_ENV, "")
        rule, starting = StartRule(), {earlier, later}

        def problems(ticket: str) -> List[str]:
            return rule.problems(main, ticket, done={DONE}, merged={DONE}, finished={DONE}, starting=starting)

        assert problems(earlier) == []
        assert problems(later) == [f"{earlier} starts now and changes the same area: wait for it (area lock)."]
        assert problems(NOT_STARTING) == [
            f"{other} starts now and changes the same area: wait for it (area lock)." for other in sorted(starting)
        ]

    def test_watch_offers_only_the_tickets_next_returns(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = make_repo(tmp_path)
        for ticket in TICKETS:
            write_plan(main, ticket, APPROVED)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        offered = run(main, "next", PHASE)
        assert lines(offered) == [NEXT]
        assert WAITS_FOR.findall(offered.stderr) == [(SAME_AREA, NEXT)]
        report = run(main, "watch", PHASE, "--once").stdout
        assert re.findall(r"▶️ CAN START (\S+)", report) == [NEXT]
        assert f"✅ {SAME_AREA}" in report

    def test_a_ticket_next_holds_back_for_one_it_returns_waits_only_for_that_one(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = make_repo(tmp_path)
        for ticket in TICKETS:
            write_plan(main, ticket, APPROVED)
        monkeypatch.setenv(CONFIG_ENV, str(tmp_path / "config"))
        offered = run(main, "next", PHASE, FIELD)
        startable = lines(offered)
        held = dict(WAITS_FOR.findall(offered.stderr))
        for ticket in TICKETS:
            if ticket in startable:
                assert check_passes(main, ticket), ticket
            elif ticket in held:
                assert held[ticket] in startable
                assert check_passes(main, ticket), ticket
            else:
                assert not check_passes(main, ticket), ticket

    def test_the_real_graph_gives_one_answer_in_next_watch_and_check(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        config = tmp_path / "config"
        monkeypatch.setenv(CONFIG_ENV, str(config))
        monkeypatch.setenv(CLOSED_ENV, "")
        monkeypatch.setenv(GRAPH_ENV, str(repo_root() / TicketGraphFile.GRAPH))
        phase = real_graph_repo(tmp_path, config)
        main = tmp_path / "main"
        groups = TicketGroups()
        rows = groups.rows(main, groups.resolve(main, phase))
        startable = {row.ticket for row in rows if row.can_start}
        assert rows
        for row in rows:
            if row.state != "approved":
                continue
            passes = not groups.rule.problems(main, row.ticket)
            if row.can_start:
                assert passes, row.ticket
            elif passes:
                held_for = {found for problem in row.problems for found in re.findall(r"T\d+\.\d{2}", problem)}
                assert held_for, (row.ticket, row.problems)
                assert held_for <= startable, (row.ticket, row.problems)
