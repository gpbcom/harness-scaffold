"""Real repositories and the verification script, for the tests of the verdict and of the supersede."""

from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

TICKET = "T9.01"
BRANCH = "main"
MOCKS_ONLY_SPEC = (
    "import { test } from '@playwright/test'\n"
    "test('the app', async ({ page }) => {\n"
    "  await page.route('**/api/**', (route) => route.fulfill({ status: 200, body: '[]' }))\n"
    "})\n"
)
REAL_FLOW_SPEC = (
    "import { test } from '@playwright/test'\ntest('the app', async ({ page }) => {\n  await page.goto('/')\n})\n"
)


def repo_root() -> Path:
    """Return the root of the repository that holds these tests."""
    return Path(__file__).resolve().parents[4]


def git(cwd: Path, *args: str) -> str:
    """Run one git command in ``cwd`` and return its output."""
    result = subprocess.run(
        ["git", "-c", "user.email=t@example.org", "-c", "user.name=T", "-c", "commit.gpgsign=false", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def commit_files(repo: Path, files: Dict[str, str], message: str) -> str:
    """Write ``files`` in ``repo``, commit them and return the full identifier of the new commit."""
    for name, content in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def a_repository(tmp_path: Path, files: Optional[Dict[str, str]] = None) -> Tuple[Path, str]:
    """Return a git repository with an initial commit and a candidate commit holding ``files``, and that commit."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", BRANCH)
    commit_files(repo, {"README.md": "initial\n"}, "initial")
    candidate = commit_files(repo, files or {"work.txt": "work\n"}, "the candidate")
    return repo, candidate


def write_contract(tmp_path: Path, starting_commit: str, commands: Dict[str, str]) -> Path:
    """Write an approved contract whose required checks are ``commands``, by name, and return its path."""
    contract = {
        "version": 1,
        "state": "Approved",
        "starting_commit": starting_commit,
        "required_checks": [{"name": name, "command": command} for name, command in commands.items()],
        "acceptance_criteria": [{"text": "The work is delivered.", "check": "unit"}],
        "file_ownership": {"backend engineer": ["work.txt"], "frontend engineer": ["frontend/"]},
    }
    path = tmp_path / "contract.json"
    path.write_text(json.dumps(contract), encoding="utf-8")
    return path


def write_findings(tmp_path: Path, findings: List[JsonTypes.Object]) -> Path:
    """Write the reviewer's findings as a JSON list and return its path."""
    path = tmp_path / "findings.json"
    path.write_text(json.dumps(findings), encoding="utf-8")
    return path


def a_finding() -> JsonTypes.Object:
    """Return one complete finding of the code reviewer."""
    return {
        "file": "work.txt",
        "line": 1,
        "consequence": "The work file is empty of the promised rule.",
        "correction": "Write the rule in the file.",
    }


def verification(repo: Path, *args: str) -> Tuple[int, JsonTypes.Object]:
    """Run the verification script in ``repo`` and return its exit code and the JSON of its last stdout line."""
    script = repo_root() / ".claude" / "scripts" / "verification" / "verification.py"
    result = subprocess.run(
        [sys.executable, str(script), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    payload: JsonTypes.Object = json.loads(lines[-1]) if lines else {}
    return result.returncode, payload


def a_checked_record(
    tmp_path: Path, files: Optional[Dict[str, str]] = None, commands: Optional[Dict[str, str]] = None
) -> Tuple[Path, str, Path]:
    """Open and run a verification, and return the repository, the candidate commit and the contract."""
    repo, candidate = a_repository(tmp_path, files)
    contract = write_contract(tmp_path, git(repo, "rev-parse", "HEAD~1"), commands or {"unit": "true"})
    code, _ = verification(repo, "open", "--ticket", TICKET, "--commit", candidate, "--contract", str(contract))
    assert code == 0
    code, _ = verification(repo, "run", "--ticket", TICKET, "--contract", str(contract))
    assert code == 0
    return repo, candidate, contract


def records(repo: Path) -> List[JsonTypes.Object]:
    """Return every record of the ticket in the store of the git common directory, in opening order."""
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    folder = common / "erp" / TICKET / "verifications"
    files = sorted(folder.glob("*.json"), key=lambda path: int(path.stem))
    return [json.loads(path.read_text(encoding="utf-8")) for path in files]


def latest_record(repo: Path) -> JsonTypes.Object:
    """Return the latest record of the ticket, read from the store."""
    return records(repo)[-1]
