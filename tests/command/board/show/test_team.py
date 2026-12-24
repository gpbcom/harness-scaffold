from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.board.show.show import ShowCommand
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.entry.entry import CacheEntry
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from tests.module.board.board.sample_roadmap import SampleRoadmap


class TestTeam:
    HARNESS_YAML: ClassVar[str] = (
        "project:\n"
        "  name: demo\n"
        "languages: [python]\n"
        "git:\n"
        "  host: plain\n"
        "project-management:\n"
        "  tool: github-projects\n"
        "ai-tools:\n"
        "  - {id: claude-code, scope: project}\n"
        "modules:\n"
        "  tickets: true\n"
        "  specs: true\n"
        "team:\n"
        "  people:\n"
        "    - {id: ana, name: Ana Martin, git-account: ana-martin, roles: [lead, developer]}\n"
        "    - {id: ben, name: Ben Roux, git-account: ben-roux, roles: [developer]}\n"
        "  roles:\n"
        "    - {name: lead}\n"
        "    - {name: developer}\n"
        "  approvers: {plan: [lead], push: [lead], release: [lead]}\n"
    )
    PEOPLE: ClassVar[Dict[str, str]] = {"ana": "Ana Martin", "ben": "Ben Roux"}
    CLAIMS: ClassVar[Dict[str, str]] = {"T1.01": "ana", "T1.02": "ben"}
    BOARD_HEADER: ClassVar[str] = "board: demo roadmap on github-projects"
    UNREADABLE_LINE: ClassVar[str] = "The board cannot be read: no cache and no tool."
    COLOUR_TERMINAL: ClassVar[Dict[str, Optional[str]]] = {"NO_COLOR": None, "COLUMNS": "200", "TERM": "xterm-256color"}

    @pytest.fixture
    def uncached(self, repository: Path, git: Callable[..., str]) -> Path:
        SampleRoadmap().write(repository)
        (repository / "harness.yaml").write_text(self.HARNESS_YAML, encoding="utf-8")
        git(repository, "add", "--all")
        git(repository, "commit", "-q", "-m", "Team project")
        return repository

    @pytest.fixture
    def project(self, uncached: Path) -> Path:
        now = datetime.now(UTC)
        records = [
            ClaimRecord(
                ticket=ticket,
                person=person,
                verified=ClaimVerification.STATED,
                claimed_at=now,
                last_activity_at=now,
            )
            for ticket, person in self.CLAIMS.items()
        ]
        ClaimFile(uncached).write(ClaimRegister(claims=records))
        entries = [CacheEntry(roadmap_id=ticket, column=TicketState.RUNNING) for ticket in self.CLAIMS]
        BoardCacheFile(uncached).write(BoardCache(entries=entries))
        return uncached

    @pytest.mark.parametrize(("option", "text"), [("--team", "TEAM_HELP"), ("--person", "PERSON_HELP")])
    def test_the_help_lists_the_team_options_with_their_help(
        self, repository: Path, invoke: Callable[[List[str]], Result], option: str, text: str
    ) -> None:
        result = invoke(["board", "--help"])

        assert result.exit_code == 0, result.output
        shown = " ".join(re.sub(r"\x1b\[[0-9;]*m|[│|]", " ", result.stdout).split())
        assert option in shown
        assert getattr(ShowCommand, text) in shown

    @pytest.mark.parametrize("text", ["TEAM_HELP", "PERSON_HELP"])
    def test_the_help_texts_are_written(self, text: str) -> None:
        assert getattr(ShowCommand, text)

    def test_the_team_option_prints_each_person_in_plain_text(self, project: Path) -> None:
        application = HscaffoldCommand().application()

        result = CliRunner().invoke(application, ["board", "--team", "--plain"], env=self.COLOUR_TERMINAL, color=True)

        assert result.exit_code == 0, result.output
        lines = result.stdout.splitlines()
        for person, name in self.PEOPLE.items():
            assert [line for line in lines if line.startswith(f"{person}  {name}")], result.stdout
        assert [ticket for ticket in self.CLAIMS if ticket not in result.stdout] == []
        assert b"\x1b" not in result.stdout_bytes

    def test_no_color_prints_the_team_screen_with_no_escape_byte(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--team"])

        assert result.exit_code == 0, result.output
        assert "Ana Martin" in result.stdout
        assert b"\x1b" not in result.stdout_bytes

    def test_the_json_option_prints_the_people_as_json(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--team", "--json"])

        assert result.exit_code == 0, result.output
        screen = json.loads(result.stdout)
        assert {"people", "unknown", "approvals", "may-start"} <= set(screen)
        assert [block["person-id"] for block in screen["people"]] == list(self.PEOPLE)

    def test_the_person_option_shows_only_that_person(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--team", "--person", "ben", "--json"])

        assert result.exit_code == 0, result.output
        assert [block["person-id"] for block in json.loads(result.stdout)["people"]] == ["ben"]

    def test_the_person_option_alone_shows_the_team_screen(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--person", "ben"])

        assert result.exit_code == 0, result.output
        assert "ben  Ben Roux" in result.stdout
        assert "Ana Martin" not in result.stdout
        assert self.BOARD_HEADER not in result.stdout

    def test_an_unknown_person_leaves_with_the_usage_code(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--team", "--person", "zoe"])

        assert result.exit_code == 2, result.output
        assert "zoe" in result.output

    def test_no_cache_and_no_tool_ends_with_the_unreadable_board(
        self, uncached: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--team"])

        assert result.exit_code != 0, result.output
        assert self.UNREADABLE_LINE in result.output

    def test_board_alone_still_prints_the_plain_board(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board"])

        assert result.exit_code == 0, result.output
        assert self.BOARD_HEADER in result.stdout
        assert [line for line in result.stdout.splitlines() if line.startswith("Team ")] == []

    @pytest.mark.parametrize(
        "arguments",
        [["board", "--team"], ["board", "--team", "--json"], ["board", "--team", "--person", "ana"]],
    )
    def test_a_team_run_changes_no_tracked_file(
        self,
        project: Path,
        invoke: Callable[[List[str]], Result],
        git: Callable[..., str],
        arguments: List[str],
    ) -> None:
        result = invoke(arguments)

        assert result.exit_code == 0, result.output
        assert git(project, "status", "--porcelain", "--untracked-files=all") == ""
