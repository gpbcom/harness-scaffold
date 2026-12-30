from __future__ import annotations

# Standard library imports
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# First-party imports
from tests.module.spec.check.helpers import CheckProject

ROADMAP_FOLDER = "00-vision/roadmap"
PHASES_FOLDER = f"{ROADMAP_FOLDER}/phases"
PAGE = f"{ROADMAP_FOLDER}/releases.md"
UNTIL_FIXED = "The page defines no release until it is fixed."
TWO_RELEASES: Tuple[str, ...] = (
    "| 1.0.0 | First public release | P1 |  |",
    "| 1.1.0 | Second release | P3 | none |",
)
UNKNOWN_STEP: Tuple[str, ...] = (TWO_RELEASES[0], "| 1.1.0 | Second release | P7 | none |")
PHASES: Dict[int, List[str]] = {1: ["T1.01", "T1.02"], 2: ["T2.01", "T2.02"], 3: ["T3.01", "T3.02"]}


def _phase_name(phase: int) -> str:
    return f"0{phase}-p{phase}-step.md"


def _page(crumb: str, title: str, body: str) -> str:
    return f"{crumb}\n\n# {title}\n\n**Status:** ✅ specified\n\n{body}\n---\n\n⬆️ [Up](README.md)\n"


def _readme(title: str, entries: Sequence[Tuple[str, str]]) -> str:
    rows = "".join(f"| [{name}]({target}) |\n" for name, target in entries)
    return f"# {title}\n\n**Status:** ✅ specified\n\n## Contents\n\n| Page |\n|---|\n{rows}"


def _phase_page(phase: int) -> str:
    tickets = PHASES[phase]
    rows = "".join(f"| {ticket} Work | Work | `src/a/` | Done |\n" for ticket in tickets)
    body = (
        "| Epic | Title | Goal | Done when | Tickets | Status |\n"
        "| --- | --- | --- | --- | --- | --- |\n"
        f"| E{phase}.1 | Core | Build | Built | {', '.join(tickets)} | open |\n\n"
        f'### <a id="s{phase}"></a>S{phase}: Sprint\n\n'
        "| Ticket | Delivers | Where | Done when |\n"
        "| --- | --- | --- | --- |\n" + rows
    )
    crumb = f"🏠 [Home](../../../README.md) › [Roadmap](../README.md) › [Phases](README.md) › P{phase}"
    return _page(crumb, f"P{phase}: Step {phase}", body)


def write_roadmap(project: CheckProject) -> None:
    for phase in PHASES:
        project.write(f"{PHASES_FOLDER}/{_phase_name(phase)}", _phase_page(phase))
    entries = [(f"Phase {phase}", _phase_name(phase)) for phase in PHASES]
    project.write(f"{PHASES_FOLDER}/README.md", _readme("Phases", entries))
    deps: Dict[str, List[str]] = {"deps": []}
    graph = {"tickets": {ticket: deps for tickets in PHASES.values() for ticket in tickets}}
    project.write(f"{PHASES_FOLDER}/gantt/ticket-graph.json", json.dumps(graph))


def releases_text(rows: Sequence[str]) -> str:
    table = "| Version | Name | Reached when | Artefacts |\n| --- | --- | --- | --- |\n"
    crumb = "🏠 [Home](../../README.md) › [Roadmap](README.md) › Releases"
    return _page(crumb, "Releases", table + "".join(f"{row}\n" for row in rows))


def a_project(
    tmp_path: Path, rows: Optional[Sequence[str]] = TWO_RELEASES, page: str = PAGE, configured: bool = False
) -> CheckProject:
    """A specifications folder with a roadmap of three phases, and with the releases page of ``rows``.

    ``configured`` names ``page`` in ``release.definitions-file``. ``rows`` of ``None`` writes no releases page.
    """
    tmp_path.mkdir(parents=True, exist_ok=True)
    project = CheckProject(tmp_path)
    write_roadmap(project)
    entries: List[Tuple[str, str]] = [("Phases", "phases/README.md")]
    if rows is not None:
        project.write(page, releases_text(rows))
        entries.append(("Releases", page.rsplit("/", 1)[1]))
    project.write(f"{ROADMAP_FOLDER}/README.md", _readme("Roadmap", entries))
    if configured:
        config = project.root / "harness.yaml"
        section = f"release:\n  definitions-file: {CheckProject.FOLDER}/{page}\n"
        config.write_text(config.read_text(encoding="utf-8") + section, encoding="utf-8")
    return project


def git(root: Path, *arguments: str) -> None:
    subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8")


def tag_repository(root: Path, tag: str) -> None:
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Sample Author")
    git(root, "config", "user.email", "sample@example.com")
    git(root, "config", "commit.gpgsign", "false")
    git(root, "config", "tag.gpgsign", "false")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Initial commit")
    git(root, "tag", tag)
