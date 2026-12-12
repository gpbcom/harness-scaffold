from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List

import pytest

from tests.harness.tickets.helpers import GITHUB_STATE, NEXT, environment, make_repo, repo_root, run

REPO = "owner/name"
ISSUE = 4
FAKE_GH = """#!{python}
import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
state_file = folder / "gh-state.json"
state = json.loads(state_file.read_text(encoding="utf-8"))
args = sys.argv[1:]
with (folder / "gh-calls.log").open("a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\\n")
if state["fail"]:
    sys.stderr.write("gh: not logged in\\n")
    sys.exit(1)
if args == ["api", "user", "--jq", ".login"]:
    print(state["login"])
elif args == ["api", "{endpoint}", "--jq", ".assignees[].login"]:
    for login in state["assignees"]:
        print(login)
elif args == ["api", "-X", "POST", "{endpoint}/assignees", "-f", "assignees[]=" + state["login"]]:
    state["assignees"].append(state["login"])
    state_file.write_text(json.dumps(state), encoding="utf-8")
else:
    sys.stderr.write("unexpected gh call\\n")
    sys.exit(2)
"""


def setup(tmp_path: Path, assignees: List[str], fail: bool = False) -> Path:
    main = make_repo(tmp_path)
    github = {**GITHUB_STATE, "repo": REPO}
    (main / ".claude" / "github.json").write_text(json.dumps(github), encoding="utf-8")
    fake = tmp_path / "bin"
    fake.mkdir()
    gh = fake / "gh"
    gh.write_text(FAKE_GH.format(python=sys.executable, endpoint=f"repos/{REPO}/issues/{ISSUE}"), encoding="utf-8")
    gh.chmod(0o755)
    state = {"login": "me", "assignees": assignees, "fail": fail}
    (fake / "gh-state.json").write_text(json.dumps(state), encoding="utf-8")
    return main


def tickets(main: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = environment(main.parent / "graph.json")
    env["PATH"] = str(main.parent / "bin") + os.pathsep + os.environ["PATH"]
    return subprocess.run(
        [sys.executable, str(repo_root() / ".claude" / "scripts" / "tickets" / "tickets.py"), *args],
        cwd=main,
        check=False,
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )


def posts(main: Path) -> List[str]:
    log = main.parent / "bin" / "gh-calls.log"
    if not log.is_file():
        return []
    return [line for line in log.read_text(encoding="utf-8").splitlines() if '"POST"' in line]


def assignees(main: Path) -> List[str]:
    state = json.loads((main.parent / "bin" / "gh-state.json").read_text(encoding="utf-8"))
    return state["assignees"]


class TestTicketsClaimCommand:
    def test_an_unassigned_ticket_asks_before_it_is_assigned(self, tmp_path: Path) -> None:
        main = setup(tmp_path, [])
        result = tickets(main, "claim", "--ticket", NEXT)
        assert result.returncode == 1
        assert "❓" in result.stdout
        assert "will be assigned to you (@me)" in result.stdout
        assert posts(main) == []

    def test_an_unassigned_ticket_is_assigned_with_yes(self, tmp_path: Path) -> None:
        main = setup(tmp_path, [])
        result = tickets(main, "claim", "--ticket", NEXT, "--yes")
        assert result.returncode == 0
        assert f"✅ {NEXT} is assigned to you (@me) on the tracker: it may start." in result.stdout
        assert len(posts(main)) == 1
        assert assignees(main) == ["me"]

    def test_a_ticket_already_mine_starts_without_a_question_or_a_write(self, tmp_path: Path) -> None:
        main = setup(tmp_path, ["me"])
        result = tickets(main, "claim", "--ticket", NEXT)
        assert result.returncode == 0
        assert f"✅ {NEXT} is assigned to you (@me) on the tracker: it may start." in result.stdout
        assert "❓" not in result.stdout
        assert posts(main) == []

    @pytest.mark.parametrize("flags", [[], ["--yes"]])
    def test_a_ticket_assigned_to_someone_else_is_left_to_them(self, tmp_path: Path, flags: List[str]) -> None:
        main = setup(tmp_path, ["other"])
        result = tickets(main, "claim", "--ticket", NEXT, *flags)
        assert result.returncode == 1
        assert f"✋ {NEXT} is assigned to @other." in result.stdout
        assert posts(main) == []
        assert assignees(main) == ["other"]

    def test_a_failing_gh_never_falls_back_to_git_config(self, tmp_path: Path) -> None:
        main = setup(tmp_path, [], fail=True)
        result = tickets(main, "claim", "--ticket", NEXT, "--yes")
        assert result.returncode == 1
        assert "❌ Your account cannot be verified (gh api user failed)" in result.stdout
        assert "Test" not in result.stdout
        assert "test@example.com" not in result.stdout
        assert posts(main) == []

    def test_a_ticket_without_an_issue_cannot_start(self, tmp_path: Path) -> None:
        main = setup(tmp_path, [])
        result = tickets(main, "claim", "--ticket", "T9.50")
        assert result.returncode == 1
        assert "❌ T9.50 has no issue on the tracker (.claude/github.json)" in result.stdout
        assert posts(main) == []

    def test_the_start_rule_check_is_unchanged(self, tmp_path: Path) -> None:
        main = setup(tmp_path, ["other"])
        before = run(main, "check", "--ticket", NEXT)
        after = tickets(main, "check", "--ticket", NEXT)
        assert after.returncode == before.returncode
        assert after.stdout == before.stdout
        assert after.returncode == 0
