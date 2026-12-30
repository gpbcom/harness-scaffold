from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Sequence

# First-party imports
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.module.board.move.cache.cache import BoardCacheFile

PAGE_PATH = "docs/specs/00-vision/roadmap/releases.md"
PHASES_FOLDER = "docs/specs/00-vision/roadmap/phases"
VERSION_WORD = re.compile(r"^\d+\.\d+\.\d+$")
PHASES: Dict[int, List[str]] = {1: ["T1.01", "T1.02"], 2: ["T2.01", "T2.02"], 3: ["T3.01", "T3.02"]}
HARNESS_YAML = (
    "project:\n  name: demo\n"
    "languages: [python]\n"
    "git:\n  host: plain\n  main-branch: main\n  development-branch: develop\n"
    "project-management:\n  tool: none\n"
    "ai-tools:\n  - {id: claude-code, scope: project}\n"
    "release:\n  artefacts:\n"
    "    - {name: pypi-package, kind: package, pack: python}\n"
    "    - {name: binaries, kind: binary, command: make, outputs: [dist/demo]}\n"
)


def git(root: Path, *arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8")
    return done.stdout.strip()


def write_harness(root: Path) -> None:
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")


def write_roadmap(root: Path) -> None:
    folder = root / PHASES_FOLDER
    (folder / "gantt").mkdir(parents=True, exist_ok=True)
    for phase, tickets in PHASES.items():
        rows = "".join(f"| {ticket} Work | Work | `src/a/` | Done |\n" for ticket in tickets)
        (folder / f"0{phase}-p{phase}-step.md").write_text(
            f"# P{phase}: Step {phase}\n\n"
            "| Epic | Title | Goal | Done when | Tickets | Status |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| E{phase}.1 | Core | Build | Built | {', '.join(tickets)} | open |\n\n"
            f'### <a id="s{phase}"></a>S{phase}: Sprint\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n" + rows,
            encoding="utf-8",
        )
    graph: Dict[str, Dict[str, Dict[str, List[str]]]] = {
        "tickets": {ticket: {"deps": []} for tickets in PHASES.values() for ticket in tickets}
    }
    (folder / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")


def merge_ticket(root: Path, ticket: str) -> None:
    branch = f"feature/{ticket}"
    git(root, "checkout", "-q", "-b", branch, "develop")
    (root / f"{ticket}.txt").write_text(ticket + "\n", encoding="utf-8")
    git(root, "add", f"{ticket}.txt")
    git(root, "commit", "-q", "-m", f"Work on {ticket}")
    git(root, "checkout", "-q", "develop")
    git(root, "merge", "-q", "--no-ff", "-m", f"{ticket}: merge {branch} into develop (#1)", branch)


def a_project(tmp_path: Path, merged: Sequence[str] = ()) -> Path:
    root = tmp_path / "release-project"
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Sample Author")
    git(root, "config", "user.email", "sample@example.com")
    git(root, "config", "commit.gpgsign", "false")
    write_harness(root)
    write_roadmap(root)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Initial commit")
    git(root, "branch", "develop")
    git(root, "checkout", "-q", "develop")
    for ticket in merged:
        merge_ticket(root, ticket)
    return root.resolve()


def write_page(root: Path, rows: Sequence[str]) -> Path:
    path = root / PAGE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    table = "| Version | Name | Reached when | Artefacts |\n| --- | --- | --- | --- |\n"
    path.write_text("# Releases\n\n" + table + "".join(row + "\n" for row in rows), encoding="utf-8")
    return path


def line_of(path: Path, start: str) -> int:
    lines = path.read_text(encoding="utf-8").splitlines()
    return next(number for number, line in enumerate(lines, start=1) if line.startswith(start))


def finish_without_merging(root: Path, ticket: str) -> None:
    """Leave the ticket's work on its own branch, with its push approved in its plan."""
    git(root, "checkout", "-q", "-b", f"feature/{ticket}", "develop")
    (root / f"{ticket}.txt").write_text(ticket + "\n", encoding="utf-8")
    git(root, "add", f"{ticket}.txt")
    git(root, "commit", "-q", "-m", f"{ticket}: work")
    git(root, "checkout", "-q", "develop")
    folder = root / "docs" / "tickets" / ticket
    folder.mkdir(parents=True)
    (folder / "PLAN.md").write_text("**Plan:** 🟢 Approved\n\n**Push:** 🟢 Approved\n", encoding="utf-8")


def close_in_cache(root: Path, ticket: str) -> None:
    BoardCacheFile(root).write(BoardCache().closed_item(ticket))


def repository_state(root: Path) -> Dict[str, str]:
    """What a list must never change: the tags, the branches, every commit and the working tree."""
    return {
        "tags": git(root, "tag"),
        "branches": git(root, "branch", "--format=%(refname:short) %(objectname)"),
        "log": git(root, "log", "--all", "--format=%H"),
        "status": git(root, "status", "--porcelain"),
    }


def flat(output: str) -> str:
    return " ".join(output.split())


def entry_of(output: str, version: str) -> str:
    """The text of one release: from its version to the next version in the output."""
    words = output.split()
    start = words.index(version)
    end = next((i for i in range(start + 1, len(words)) if VERSION_WORD.match(words[i])), len(words))
    return " ".join(words[start:end])
