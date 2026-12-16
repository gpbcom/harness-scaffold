from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# First-party imports
from tests.harness.board.test_board_move import board_state
from tests.harness.roadmap_gantt.helpers import ROADMAP, git, make_roadmap_repo

GRAPH = ROADMAP / "gantt" / "ticket-graph.json"
THROTTLE_FREE_ERROR = "error connecting to api.github.com"


def cache_path(repo: Path) -> Path:
    return repo / ".git" / "erp" / "board-items.json"


def write_items(repo: Path, columns: Dict[str, str], pending: Optional[Dict[str, str]] = None) -> None:
    """Write the local cache of the cards' columns, with the card moves kept pending."""
    cache_path(repo).parent.mkdir(parents=True, exist_ok=True)
    content = {"items": columns, "closed": [], "pending": pending or {}}
    cache_path(repo).write_text(json.dumps(content, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def set_deps(repo: Path, ticket: str, deps: List[str]) -> None:
    """Rewrite the dependencies of one ticket in the fixture's ticket graph."""
    path = repo / GRAPH
    graph = json.loads(path.read_text(encoding="utf-8"))
    graph["tickets"][ticket]["deps"] = deps
    path.write_text(json.dumps(graph, indent=1), encoding="utf-8")


def merge_ticket(repo: Path, ticket: str) -> None:
    """Merge a ticket on ``develop``, so that it is done."""
    folder = repo / "docs" / "tickets" / ticket
    folder.mkdir(parents=True)
    (folder / "EXPLAIN.md").write_text("# Explain\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", f"{ticket}: done")


def prepare(
    tmp_path: Path,
    columns: Optional[Dict[str, str]] = None,
    pending: Optional[Dict[str, str]] = None,
    deps: Optional[Dict[str, List[str]]] = None,
) -> Path:
    """Make the fixture repository with a bootstrapped board, its cached columns and graph changes, all committed."""
    repo = make_roadmap_repo(tmp_path)
    for ticket, wanted in (deps or {}).items():
        set_deps(repo, ticket, wanted)
    board_state(repo, {})
    write_items(repo, columns or {}, pending)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "board")
    return repo


def recording_gh(tmp_path: Path, name: str = "bin") -> Tuple[str, Path]:
    """Write a ``gh`` stand-in that logs the time and stdin of each request, one line each, and answers ``data``."""
    folder = tmp_path / name
    folder.mkdir()
    calls = tmp_path / f"{name}.log"
    gh = folder / "gh"
    gh.write_text(
        f'#!/bin/sh\nbody=$(cat)\nprintf \'%s %s\\n\' "$(date +%s.%N)" "$body" >> {calls}\necho \'{{"data": {{}}}}\'\n',
        encoding="utf-8",
    )
    gh.chmod(0o755)
    return str(folder), calls


def failing_gh(tmp_path: Path, name: str = "bin", refused: Sequence[str] = ()) -> Tuple[str, Path, Path]:
    """Write a ``gh`` stand-in that refuses card moves, with an error that is no throttle.

    It refuses every move once the returned flag file exists, and always those of the ``refused`` item IDs. It logs the
    moves it accepts like ``recording_gh``, and those it refuses to ``<log>.refused``.
    """
    folder = tmp_path / name
    folder.mkdir()
    calls = tmp_path / f"{name}.log"
    flag = tmp_path / f"{name}.flag"
    ids = " ".join(f"item-{ident}" for ident in refused)
    script = f"""#!/bin/sh
body=$(cat)
case "$body" in
*updateProjectV2ItemFieldValue*)
  refuse=0
  if [ -e {flag} ]; then refuse=1; fi
  for id in {ids}; do
    case "$body" in *"\\"$id\\""*) refuse=1;; esac
  done
  if [ $refuse = 1 ]; then
    printf '%s\\n' "$body" >> {calls}.refused
    echo "{THROTTLE_FREE_ERROR}" >&2
    exit 1
  fi;;
esac
printf '%s %s\\n' "$(date +%s.%N)" "$body" >> {calls}
echo '{{"data": {{}}}}'
"""
    gh = folder / "gh"
    gh.write_text(script, encoding="utf-8")
    gh.chmod(0o755)
    return str(folder), calls, flag


def _requests(calls: Path) -> List[Tuple[float, Dict[str, Dict[str, str]]]]:
    """Return the time and body of each request, those without a body (a list of pull requests) left out."""
    if not calls.is_file():
        return []
    lines = [line for line in calls.read_text(encoding="utf-8").splitlines() if "{" in line]
    return [(float(line.split(" ", 1)[0]), json.loads(line.split(" ", 1)[1])) for line in lines]


def timed_moves(calls: Path) -> List[Tuple[str, str, float]]:
    """Return the card moves a stand-in accepted: ticket (or epic, phase), column and time, in order."""
    return [
        (body["variables"]["i"].removeprefix("item-"), body["variables"]["o"].removeprefix("option-"), moment)
        for moment, body in _requests(calls)
        if "updateProjectV2ItemFieldValue" in str(body.get("query", ""))
    ]


def card_moves(calls: Path) -> List[Tuple[str, str]]:
    """Return the card moves a stand-in accepted: ticket (or epic, phase) and column, in order."""
    return [(ident, column) for ident, column, _ in timed_moves(calls)]


def refused_moves(calls: Path) -> List[str]:
    """Return the item IDs of the card moves a ``failing_gh`` stand-in refused."""
    refused = calls.with_name(calls.name + ".refused")
    if not refused.is_file():
        return []
    return [json.loads(line)["variables"]["i"] for line in refused.read_text(encoding="utf-8").splitlines() if line]


def moved_cards(calls: Path) -> List[str]:
    """Return the IDs of the cards a stand-in moved, in order."""
    return [ident for ident, _ in card_moves(calls)]


def cached_items(repo: Path) -> Dict[str, str]:
    """Return the columns of the local cache of the cards."""
    return dict(json.loads(cache_path(repo).read_text(encoding="utf-8"))["items"])


def cached_pending(repo: Path) -> Dict[str, str]:
    """Return the card moves the local cache keeps pending."""
    return dict(json.loads(cache_path(repo).read_text(encoding="utf-8")).get("pending", {}))


def board_columns(repo: Path) -> Dict[str, str]:
    """Return the column of every card in the status line's cache, ``board.json``."""
    path = repo / ".git" / "erp" / "board.json"
    return dict(json.loads(path.read_text(encoding="utf-8"))["status"])
