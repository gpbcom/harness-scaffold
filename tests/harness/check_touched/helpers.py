from __future__ import annotations

# Standard library imports
import copy
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

GIT_IDENTITY = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
MAX_BLOCKS_KEY = "max_blocks"
RULES_KEY = "rules"
CWD_KEY = "cwd"
SUBAGENT_STOP_PAYLOAD: Dict[str, JsonValue] = {"hook_event_name": "SubagentStop"}
COUNTER_NAME = "erp-check-touched-blocks"
FAIL_CODE = (
    "import sys, pathlib\n"
    "bad = [f for f in sys.argv[1:] if 'FAIL' in pathlib.Path(f).read_text()]\n"
    "sys.exit(1 if bad else 0)"
)
FAILING_RULE: Dict[str, JsonValue] = {
    "name": "no-fail",
    "match": r"\.txt$",
    "run": [sys.executable, "-c", FAIL_CODE, "{files}"],
}
ECHO_RULE: Dict[str, JsonValue] = {"name": "seen", "match": r"\.txt$", "run": ["echo", "{files}"]}
CATALOGUE = ".claude/hooks/layer-checks.json"
TICKET = "T9.99"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def script_path() -> Path:
    return repo_root() / ".claude" / "hooks" / "check_touched.py"


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *GIT_IDENTITY, *args], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
    )
    return result.stdout.strip()


def catalogue_text(rules: List[Dict[str, JsonValue]], max_blocks: int = 2) -> str:
    return json.dumps({MAX_BLOCKS_KEY: max_blocks, RULES_KEY: rules})


def failing_rule() -> Dict[str, JsonValue]:
    return copy.deepcopy(FAILING_RULE)


def echo_rule() -> Dict[str, JsonValue]:
    return copy.deepcopy(ECHO_RULE)


def make_repo(base: Path, catalogue: Optional[str], committed: Optional[Dict[str, str]] = None) -> Path:
    """Create a repository on ``develop`` with one commit, holding ``committed`` too, and return its path."""
    main = base / "main"
    main.mkdir()
    git(main, "init", "-b", "develop")
    (main / "old.txt").write_text("old\n", encoding="utf-8")
    if catalogue is not None:
        hooks = main / ".claude" / "hooks"
        hooks.mkdir(parents=True)
        (hooks / "layer-checks.json").write_text(catalogue, encoding="utf-8")
    for relative, text in (committed or {}).items():
        path = main / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    git(main, "add", "-A")
    git(main, "commit", "-m", "initial")
    return main


def repository_file(relative: str) -> str:
    """Return the text of a file of this repository, to commit in a test repository as it is."""
    return (repo_root() / relative).read_text(encoding="utf-8")


def real_catalogue() -> str:
    """Return the catalogue of this repository."""
    return repository_file(CATALOGUE)


def write(root: Path, files: Dict[str, str]) -> None:
    """Write ``files`` under ``root``, their folders made."""
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def start_ticket_worker(main: Path, base: Path, earlier: Dict[str, str]) -> Path:
    """Return a worker of ``TICKET`` started from a home whose uncommitted work (earlier waves) is ``earlier``."""
    home = base / "main-tickets" / TICKET
    git(main, "worktree", "add", "-b", f"feature/{TICKET}", str(home), "develop")
    write(home, earlier)
    worker = add_worktree(main, base)
    started = run_ticket_tree(worker, "start", "--ticket", TICKET)
    assert started.returncode == 0, started.stderr
    return worker


def add_worktree(main: Path, base: Path) -> Path:
    path = base / "worker"
    git(main, "worktree", "add", "-b", "task", str(path), "develop")
    return path


def git_dir(cwd: Path) -> Path:
    return Path(git(cwd, "rev-parse", "--absolute-git-dir"))


def run_hook(cwd: Path, *args: str, env: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess[str]:
    payload = json.dumps({**SUBAGENT_STOP_PAYLOAD, CWD_KEY: str(cwd)})
    return subprocess.run(
        [sys.executable, str(script_path()), *args],
        cwd=cwd,
        check=False,
        input=payload,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        env=env,
    )


def ticket_tree_path() -> Path:
    return repo_root() / ".claude" / "scripts" / "tickets" / "ticket_tree.py"


def run_ticket_tree(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ticket_tree_path()), *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
