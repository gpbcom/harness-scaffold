from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

TICKET = "T9.01"
ROLE = "Backend Engineer"
SLUG = "backend-engineer"
BRANCH = f"team/{TICKET}/{SLUG}"
OWNERSHIP: Dict[str, List[str]] = {
    "Backend Engineer": ["backend/orders/", "docs/notes.md"],
    "Frontend Engineer": ["frontend/backoffice/"],
}
GIT_ENV: Dict[str, str] = {
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def hook_path() -> Path:
    return repo_root() / ".claude" / "hooks" / "guard_ownership.py"


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True, env={**GIT_ENV, "PATH": "/usr/bin:/bin"}
    )
    return result.stdout.strip()


def make_main(base: Path) -> Path:
    """Create a repository with a main checkout and one commit."""
    main = base / "main"
    main.mkdir()
    git(main, "init", "-b", "develop")
    git(main, "commit", "--allow-empty", "-m", "initial")
    return main


def add_worktree(main: Path, base: Path, branch: str, name: str) -> Path:
    """Add a linked worktree on a new branch, by hand with git."""
    tree = base / name
    git(main, "worktree", "add", "-b", branch, str(tree))
    return tree


def common_dir(main: Path) -> Path:
    return (main / ".git").resolve()


def team_dir(main: Path) -> Path:
    return common_dir(main) / "erp" / TICKET / "team"


def blockers_file(main: Path, slug: str = SLUG) -> Path:
    return team_dir(main) / slug / "blockers.json"


def read_blockers(main: Path, slug: str = SLUG) -> List[Dict[str, Optional[str]]]:
    path = blockers_file(main, slug)
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def write_marker(tree: Path, ticket: str = TICKET, role: str = ROLE) -> Path:
    git_dir = Path(git(tree, "rev-parse", "--absolute-git-dir"))
    marker = git_dir / "erp-team-role.json"
    marker.write_text(json.dumps({"ticket": ticket, "role": role}), encoding="utf-8")
    return marker


def write_team_record(main: Path, tree: Path) -> Path:
    record = team_dir(main) / "team.json"
    record.parent.mkdir(parents=True, exist_ok=True)
    roles = {
        role: {
            "slug": role.lower().replace(" ", "-"),
            "worktree": str(tree),
            "branch": f"team/{TICKET}/{role.lower().replace(' ', '-')}",
            "tasks": [],
            "required_checks": [],
        }
        for role in OWNERSHIP
    }
    data = {
        "ticket": TICKET,
        "contract": {"path": "docs/tickets/T9.01/CONTRACT.md", "version": 1},
        "starting_commit": git(main, "rev-parse", "HEAD"),
        "ownership": OWNERSHIP,
        "roles": roles,
        "created_at": "2026-11-28T00:00:00Z",
    }
    record.write_text(json.dumps(data), encoding="utf-8")
    return record


def make_team(base: Path) -> Dict[str, Path]:
    """Build a team worktree by hand: main checkout, linked worktree, marker and team record."""
    main = make_main(base)
    tree = add_worktree(main, base, BRANCH, "backend")
    marker = write_marker(tree)
    record = write_team_record(main, tree)
    return {"main": main, "tree": tree, "marker": marker, "record": record}


def run_hook(payload: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [sys.executable, str(hook_path())], input=payload, cwd=cwd, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    return result


def guard(tool: str, path: Path, cwd: Path) -> JsonTypes.Object:
    """Run the hook on one write and return its decision (empty when it lets the write through)."""
    key = "notebook_path" if tool == "NotebookEdit" else "file_path"
    payload = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {key: str(path)}, "cwd": str(cwd)}
    result = run_hook(json.dumps(payload), cwd)
    return json.loads(result.stdout) if result.stdout.strip() else {}


def reason(decision: JsonTypes.Object) -> str:
    output = decision["hookSpecificOutput"]
    assert isinstance(output, dict)
    assert output["permissionDecision"] == "deny"
    return str(output["permissionDecisionReason"])
