from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, Coroutine, Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.module.board.view.view import BoardView
from tests.module.board.view.view.helpers import BoardViewProject
from tests.module.board.view.view.stand_in_host import PullRequestHost
from tests.module.board.view.view.stand_in_tool import ListingTool

NO_TOOL_LINE = "No project-management tool is configured. Columns are computed from the files."


class TestShow:
    def test_each_ticket_is_listed_under_its_column_with_the_counts_of_its_phase(
        self, make_project: Callable[..., BoardViewProject]
    ) -> None:
        project = make_project()
        project.commit("T1.01: Repository")
        project.plan("T1.02", finished=True)
        project.plan("T2.01")

        code = project.run(BoardView(project.root, console=project.console).show())

        assert code is ExitCode.SUCCESS
        assert project.columns() == {
            "T1.01": "done",
            "T1.02": "review",
            "T1.03": "backlog",
            "T1.04": "ready",
            "T2.01": "planned",
            "T2.02": "backlog",
        }
        assert project.counts() == {"P1": (1, 4), "P2": (0, 2)}
        assert "waits for T1.04" in project.ticket_line("T1.03")

    def test_a_claimed_ticket_shows_its_person(self, make_project: Callable[..., BoardViewProject]) -> None:
        project = make_project()
        project.claim("T1.04", "ada")

        project.run(BoardView(project.root, console=project.console).show())

        assert ", ada" in project.ticket_line("T1.04")

    def test_no_tool_says_so_and_ignores_the_cache(
        self, make_project: Callable[..., BoardViewProject], tool: ListingTool
    ) -> None:
        project = make_project()
        project.cache({"T1.04": TicketState.DONE})

        code = project.run(BoardView(project.root, console=project.console, adapter=tool).show(sync=True))

        assert code is ExitCode.SUCCESS
        assert NO_TOOL_LINE in project.output()
        assert project.columns()["T1.04"] == "ready"
        assert "Syncing the board" not in project.output()
        assert "list_items" not in tool.calls

    def test_the_cached_columns_are_shown_without_reading_the_tool(
        self, make_project: Callable[..., BoardViewProject], tool: ListingTool
    ) -> None:
        project = make_project(tool="github-projects")
        project.cache({"T1.04": TicketState.RUNNING})

        code = project.run(BoardView(project.root, console=project.console, adapter=tool).show())

        assert code is ExitCode.SUCCESS
        assert project.columns()["T1.04"] == "running"
        assert "list_items" not in tool.calls
        assert NO_TOOL_LINE not in project.output()

    def test_sync_reads_the_tool_and_the_screen_is_live(
        self, make_project: Callable[..., BoardViewProject], tool: ListingTool
    ) -> None:
        project = make_project(tool="github-projects")
        project.cache({"T1.04": TicketState.PLANNED})
        tool.add_card("T1.04", TicketState.RUNNING)

        code = project.run(BoardView(project.root, console=project.console, adapter=tool).show(sync=True))

        assert code is ExitCode.SUCCESS
        assert "Syncing the board with github-projects..." in project.output()
        assert "demo roadmap on github-projects, live, " in project.output()
        assert project.columns()["T1.04"] == "running"
        assert tool.calls.count("list_items") == 1

    def test_plain_git_says_there_is_no_pull_request_and_shows_the_branch(
        self, make_project: Callable[..., BoardViewProject], host: PullRequestHost
    ) -> None:
        project = make_project()
        project.git("branch", "feature/T1.04")

        project.run(BoardView(project.root, console=project.console, host=host).show())

        assert "PR none (plain Git), branch feature/T1.04" in project.ticket_line("T1.04")
        assert "find_pull_request" not in host.calls

    def test_a_ticket_shows_its_pull_request_and_its_failed_checks(
        self, make_project: Callable[..., BoardViewProject], host: PullRequestHost
    ) -> None:
        project = make_project(host="github")
        project.git("branch", "feature/T1.04")
        host.add_pull_request("feature/T1.04", 7)
        host.failed_checks = 1

        project.run(BoardView(project.root, console=project.console, host=host).show())

        assert "PR #7, checks: 1 failed" in project.ticket_line("T1.04")

    def test_a_ticket_without_a_pull_request_shows_its_worktree(
        self, make_project: Callable[..., BoardViewProject], host: PullRequestHost
    ) -> None:
        project = make_project(host="github")
        project.worktree("feature/T1.04", "tree-of-T1.04")

        project.run(BoardView(project.root, console=project.console, host=host).show())

        assert "worktree ../tree-of-T1.04" in project.ticket_line("T1.04")

    def test_one_phase_is_kept_when_asked_for(self, make_project: Callable[..., BoardViewProject]) -> None:
        project = make_project()

        code = project.run(BoardView(project.root, console=project.console).show(phase="P2"))

        assert code is ExitCode.SUCCESS
        assert list(project.counts()) == ["P2"]
        assert sorted(project.columns()) == ["T2.01", "T2.02"]

    def test_json_prints_the_screen_in_kebab_case_and_nothing_else(
        self, make_project: Callable[..., BoardViewProject]
    ) -> None:
        project = make_project()

        code = project.run(BoardView(project.root, console=project.console).show(as_json=True))

        data = json.loads(project.output())
        assert code is ExitCode.SUCCESS
        assert project.output() == json.dumps(data, indent=2, sort_keys=True) + "\n"
        assert set(data) == {
            "advice",
            "data-age-s",
            "phases",
            "project",
            "source",
            "tool",
            "tool-unread",
            "warnings",
        }
        assert data["source"] == "files"
        assert data["tool"] is None
        assert [phase["roadmap-id"] for phase in data["phases"]] == ["P1", "P2"]
        blocked = data["phases"][0]["tickets"][2]
        assert blocked["roadmap-id"] == "T1.03"
        assert blocked["blocked-by"] == ["T1.04"]
        assert blocked["link"]["pull-request"] is None
        assert blocked["link"]["checks-failed"] == 0

    @pytest.mark.parametrize(("subcommand", "codes"), [("create", []), (None, [0])])
    def test_the_entry_leaves_only_when_no_subcommand_is_given(
        self, make_project: Callable[..., BoardViewProject], subcommand: Optional[str], codes: List[int]
    ) -> None:
        project = make_project()
        left: List[int] = []
        before = project.porcelain()

        BoardView(project.root, console=project.console).entry(
            subcommand, left.append, sync=False, phase=None, as_json=False
        )

        assert left == codes
        assert bool(project.output()) is (subcommand is None)
        assert project.porcelain() == before

    def test_the_number_of_git_processes_does_not_grow_with_the_number_of_tickets(
        self, make_project: Callable[..., BoardViewProject], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = make_project(tool="github-projects")
        calls: List[str] = []
        run = GitProcess.call_bytes
        probe = GitProcess.probe

        def counting_call(
            git: GitProcess, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None
        ) -> Coroutine[None, None, bytes]:
            calls.append(arguments[0])
            return run(git, arguments, cwd, environment)

        def counting_probe(
            git: GitProcess, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None
        ) -> Coroutine[None, None, Tuple[int, str]]:
            calls.append(arguments[0])
            return probe(git, arguments, cwd, environment)

        def shown() -> int:
            calls.clear()
            project.run(BoardView(project.root, console=project.console).show())
            return len(calls)

        monkeypatch.setattr(GitProcess, "call_bytes", counting_call)
        monkeypatch.setattr(GitProcess, "probe", counting_probe)
        few = project.large_roadmap(1, 2)
        project.cache({few[0]: TicketState.READY})
        small = shown()
        many = project.large_roadmap(10, 50)
        project.cache({ticket: TicketState.READY for ticket in many[:250]})

        assert shown() == small
        assert "Ready now: " in project.output()
