from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
from pydantic import JsonValue

REPO_ROOT = Path(__file__).resolve().parents[4]
SCRIPT = REPO_ROOT / ".claude" / "scripts" / "verification" / "verification.py"
TICKET = "T9.01"
SOURCE_FILE = "src/mod.py"
TEST_FILE = "tests/test_mod.py"
TEST_BODY = "def test_one():\n    assert 1 == 1\n\n\ndef test_two():\n    assert 2 == 2\n"


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True, encoding="utf-8"
    )
    return result.stdout.strip()


def make_repo(tmp_path: Path) -> Tuple[Path, str]:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    (repo / "README.md").write_text("start\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "start")
    (repo / "src").mkdir()
    (repo / "tests").mkdir()
    (repo / SOURCE_FILE).write_text("VALUE = 1\n", encoding="utf-8")
    (repo / TEST_FILE).write_text(TEST_BODY, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "candidate")
    return repo, git(repo, "rev-parse", "HEAD")


def write_contract(tmp_path: Path, starting_commit: str, commands: List[str]) -> Path:
    contract: Dict[str, JsonValue] = {
        "version": 1,
        "state": "Approved",
        "starting_commit": starting_commit,
        "required_checks": [{"name": f"check-{index}", "command": command} for index, command in enumerate(commands)],
        "acceptance_criteria": [{"text": "It works.", "check": "check-0"}],
        "file_ownership": {"test engineer": ["tests/"]},
    }
    path = tmp_path / "contract.json"
    path.write_text(json.dumps(contract), encoding="utf-8")
    return path


def run_script(repo: Path, *args: str) -> Tuple[int, Dict[str, JsonValue]]:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=repo, capture_output=True, text=True, encoding="utf-8"
    )
    lines = [line for line in result.stdout.strip().split("\n") if line.strip()]
    payload: Dict[str, JsonValue] = json.loads(lines[-1]) if lines else {}
    return result.returncode, payload


def open_verification(tmp_path: Path, commands: List[str]) -> Tuple[Path, str, Path]:
    repo, commit = make_repo(tmp_path)
    contract = write_contract(tmp_path, commit, commands)
    code, payload = run_script(repo, "open", "--ticket", TICKET, "--commit", commit, "--contract", str(contract))
    assert code == 0, payload
    return repo, commit, contract


def read_record(repo: Path) -> Dict[str, JsonValue]:
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    path = common / "erp" / TICKET / "verifications" / "1.json"
    return json.loads(path.read_text(encoding="utf-8"))
