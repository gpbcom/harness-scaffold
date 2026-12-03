from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

ROOT = Path(__file__).resolve().parents[4]
REPAIR = ROOT / ".claude" / "scripts" / "repair" / "repair.py"
VERIFICATION = ROOT / ".claude" / "scripts" / "verification" / "verification.py"
TICKET = "T9.20"
BACKEND = "Backend Engineer"
TESTER = "Test Engineer"
FINDING = "F1"
SOURCE_FILE = "src/calc.py"
TEST_FILE = "tests/test_calc.py"
BROKEN_SOURCE = "def add(a, b):\n    return a - b\n"
FIXED_SOURCE = "def add(a, b):\n    return a + b\n"
STRICT_TEST = "from src.calc import add\n\n\ndef test_add():\n    assert add(1, 2) == 3\n    assert add(0, 0) == 0\n"
WEAKENED_TEST = "from src.calc import add\n\n\ndef test_add():\n    assert add(0, 0) == 0\n"
SKIPPED_TEST = (
    "import pytest\nfrom src.calc import add\n\n\n@pytest.mark.skip\n"
    "def test_add():\n    assert add(1, 2) == 3\n    assert add(0, 0) == 0\n"
)
LOOSENED_TEST = STRICT_TEST.replace("add(1, 2) == 3", "add(1, 2) == -1")


def git(cwd: Path, *args: str) -> str:
    """Run a git command in ``cwd`` and return its output, stripped."""
    done = subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    return done.stdout.strip()


def commit_files(repo: Path, files: Dict[str, str], message: str) -> str:
    """Write the files, commit them and return the new commit."""
    for relative, text in files.items():
        target = repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        git(repo, "add", relative)
    git(repo, "commit", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def run_script(script: Path, repo: Path, *args: str) -> Tuple[int, JsonTypes.Object]:
    """Run a harness script in ``repo`` and return its exit code and its last JSON line."""
    done = subprocess.run(
        [sys.executable, str(script), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=120,
    )
    lines = [line for line in done.stdout.splitlines() if line.strip()]
    return done.returncode, json.loads(lines[-1]) if lines else {}


def repairs_text(repo: Path) -> str:
    """Return the text of ``repairs.json`` of the ticket."""
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    return (common / "erp" / TICKET / "repairs.json").read_text(encoding="utf-8")


def a_started_cycle(tmp_path: Path) -> Tuple[Path, str]:
    """Return a repository and its rejected candidate, with one open and started repair cycle.

    The candidate holds a broken source and a strict test. The reviewer rejects it with finding ``F1`` on the source.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    start = commit_files(repo, {"README.md": "# demo\n"}, "Initial commit")
    candidate = commit_files(repo, {SOURCE_FILE: BROKEN_SOURCE, TEST_FILE: STRICT_TEST}, "Candidate")
    contract = tmp_path / "contract.json"
    contract.write_text(
        json.dumps(
            {
                "version": 1,
                "state": "Approved",
                "starting_commit": start,
                "required_checks": [{"name": "build", "command": "true"}],
                "acceptance_criteria": [{"text": "add adds", "check": "build"}],
                "file_ownership": {BACKEND: ["src/"], TESTER: ["tests/"]},
            }
        ),
        encoding="utf-8",
    )
    findings: List[JsonTypes.Object] = [
        {
            "file": SOURCE_FILE,
            "line": 2,
            "consequence": "add subtracts instead of adding.",
            "correction": "Return the sum of the two numbers.",
        }
    ]
    findings_path = tmp_path / "findings.json"
    findings_path.write_text(json.dumps(findings), encoding="utf-8")
    ticket = ["--ticket", TICKET]
    steps = [
        (VERIFICATION, ["open", *ticket, "--commit", candidate, "--contract", str(contract)]),
        (VERIFICATION, ["run", *ticket, "--contract", str(contract)]),
        (
            VERIFICATION,
            [
                "verdict",
                *ticket,
                "--commit",
                candidate,
                "--verdict",
                "CHANGES_REQUESTED",
                "--findings",
                str(findings_path),
            ],
        ),
        (REPAIR, ["open", *ticket, "--contract", str(contract)]),
        (REPAIR, ["start", *ticket, "--contract", str(contract)]),
    ]
    for script, args in steps:
        code, output = run_script(script, repo, *args)
        assert code == 0, output
    return repo, candidate


def hand_off(repo: Path, role: str, base: str) -> Tuple[int, JsonTypes.Object]:
    """Hand off the role's repair commits, from ``base`` to the current head."""
    head = git(repo, "rev-parse", "HEAD")
    return run_script(REPAIR, repo, "handoff", "--ticket", TICKET, "--role", role, "--base", base, "--head", head)


def show_status(repo: Path) -> Tuple[int, JsonTypes.Object]:
    """Return the output of ``repair.py status`` for the ticket."""
    return run_script(REPAIR, repo, "status", "--ticket", TICKET)
