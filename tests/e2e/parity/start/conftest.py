from __future__ import annotations

import shutil
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import pytest
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.group.group import TicketGroup
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.assignee.helpers import write_harness, write_settings
from tests.module.ticket.group.planning.helpers import init_repository
from tests.module.ticket.group.run.helpers import a_project
from tests.module.ticket.run.helpers import a_config, a_limit, git

ProjectFactory = Callable[..., Tuple[Path, List[PlanTask]]]
RoadmapFactory = Callable[[Dict[str, List[str]]], Path]
CommandRunner = Callable[..., Tuple[int, str]]
RowReader = Callable[[Path, str], RoadmapTicketRow]
RuleFactory = Callable[[Path], StartRule]


@pytest.fixture(autouse=True)
def an_isolated_machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Skip without Git, and keep the home folder inside ``tmp_path``, run by a person."""
    if shutil.which("git") is None:
        pytest.skip("git is not on the PATH of this machine.")
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)


@pytest.fixture
def planned_project(tmp_path: Path) -> ProjectFactory:
    """Build a repository whose tickets have an approved plan, from the files of each ticket."""

    def build(
        files: Dict[str, List[str]], prerequisites: Optional[Dict[str, List[str]]] = None
    ) -> Tuple[Path, List[PlanTask]]:
        return a_project(tmp_path, files, prerequisites)

    return build


@pytest.fixture
def roadmap_project(tmp_path: Path) -> RoadmapFactory:
    """Build a repository with a roadmap and no plan, from the prerequisites of each ticket."""

    def build(tickets: Dict[str, List[str]]) -> Path:
        root = tmp_path / "project"
        init_repository(root, tickets)
        return root

    return build


@pytest.fixture
def team_project(tmp_path: Path, roadmap_project: RoadmapFactory) -> RoadmapFactory:
    """Build a roadmap repository whose team is Ana and Ben, on plain Git with no tool to reach."""

    def build(tickets: Dict[str, List[str]]) -> Path:
        root = roadmap_project(tickets)
        write_harness(root, ["ana", "ben"])
        harness = root / "harness.yaml"
        text = harness.read_text(encoding="utf-8")
        tool = "  tool: jira\n  site: https://demo.atlassian.net\n  project: DEMO\n"
        harness.write_text(text.replace(tool, "  tool: none\n"), encoding="utf-8")
        write_settings(tmp_path / "home")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "Add the team")
        return root

    return build


@pytest.fixture
def ticket_row() -> RowReader:
    """Read the roadmap row of one ticket."""

    def read(root: Path, ticket_id: str) -> RoadmapTicketRow:
        return TicketGroup(root).members([ticket_id])[0]

    return read


@pytest.fixture
def start_rule() -> RuleFactory:
    """Build the start rule of a sample project, on a machine within its limits."""

    def build(root: Path) -> StartRule:
        return StartRule(root, a_config(["python"]), limit=a_limit())

    return build


@pytest.fixture
def command_line(monkeypatch: pytest.MonkeyPatch) -> CommandRunner:
    """Run ``hscaffold`` in a sample project, and give its exit code and output."""

    def run(root: Path, *arguments: str, answers: str = "") -> Tuple[int, str]:
        monkeypatch.chdir(root)
        result = CliRunner().invoke(HscaffoldCommand().application(), list(arguments), input=answers)
        return result.exit_code, result.output

    return run
