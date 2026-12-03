from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.team_integration.helpers import (
    BACKEND_ENGINEER,
    BASE,
    FRONTEND_ENGINEER,
    INTEGRATION_BRANCH,
    git,
    integrate,
    integration_record,
    make_repo,
    read_json,
    role_commits,
    three_roles,
    worktree_paths,
    write_contract,
    write_handoff,
)

MESSAGES = ["test: add tests", "backend: add service", "backend: extend service", "frontend: add page"]


def branches(main: Path) -> Dict[str, str]:
    listing = git(main, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads")
    return {line.split(" ")[0]: line.split(" ")[1] for line in listing.splitlines()}


class TestTeamIntegrationClean:
    def test_commits_are_applied_in_dependency_order_from_the_starting_commit(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        contract, handoffs, _ = three_roles(main, tmp_path / "work", ["true"])
        start = git(main, "rev-parse", "HEAD")
        result = integrate(main, contract, handoffs)
        assert result.returncode == 0, result.stderr
        log = git(main, "log", "--reverse", "--format=%s", f"{start}..{INTEGRATION_BRANCH}")
        assert log.splitlines() == MESSAGES
        assert git(main, "rev-parse", f"{INTEGRATION_BRANCH}~4") == start
        order = json.loads(result.stdout)["order"]
        assert [place["place"] for place in order] == [1, 2, 3, 4]
        assert [place["message"] for place in order] == MESSAGES
        assert {place["result"] for place in order} == {"applied"}

    def test_a_clean_run_with_passing_checks_gives_a_candidate(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        contract, handoffs, _ = three_roles(main, tmp_path / "work", ["true"])
        result = integrate(main, contract, handoffs)
        assert result.returncode == 0, result.stderr
        report = json.loads(result.stdout)
        head = git(main, "rev-parse", INTEGRATION_BRANCH)
        assert report["result"] == "candidate"
        assert report["candidate"] == head
        assert report["branch"] == INTEGRATION_BRANCH
        assert [check["exit_code"] for check in report["checks"]] == [0]
        assert integration_record(main) == report
        for handoff in handoffs:
            assert read_json(handoff)["state"] == "Integrated"

    def test_roles_without_dependency_follow_their_task_number_as_a_number(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        start = git(main, "rev-parse", "HEAD")
        late = role_commits(main, "role/backend", start, [("backend: late", {"backend.txt": "b\n"})])
        early = role_commits(main, "role/frontend", start, [("frontend: early", {"frontend.txt": "f\n"})])
        tasks: List[Dict[str, JsonValue]] = [
            {"id": "T10", "role": BACKEND_ENGINEER, "depends_on": []},
            {"id": "T2", "role": FRONTEND_ENGINEER, "depends_on": []},
        ]
        folder = tmp_path / "work"
        contract = write_contract(folder, start, tasks, ["true"])
        handoffs = [
            write_handoff(folder, BACKEND_ENGINEER, "role/backend", start, late),
            write_handoff(folder, FRONTEND_ENGINEER, "role/frontend", start, early),
        ]
        result = integrate(main, contract, handoffs)
        assert result.returncode == 0, result.stderr
        log = git(main, "log", "--reverse", "--format=%s", f"{start}..{INTEGRATION_BRANCH}")
        assert log.splitlines() == ["frontend: early", "backend: late"]

    def test_a_commit_added_to_the_base_after_the_starting_commit_is_left_out(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        contract, handoffs, _ = three_roles(main, tmp_path / "work", ["true"])
        start = git(main, "rev-parse", "HEAD")
        (main / "later.txt").write_text("later\n", encoding="utf-8")
        git(main, "add", "-A")
        git(main, "commit", "-m", "later on develop")
        result = integrate(main, contract, handoffs)
        assert result.returncode == 0, result.stderr
        assert git(main, "merge-base", BASE, INTEGRATION_BRANCH) == start
        assert "later on develop" not in git(main, "log", "--format=%s", INTEGRATION_BRANCH)
        assert git(main, "rev-parse", f"{INTEGRATION_BRANCH}~4") == start

    def test_a_failing_check_rejects_the_candidate(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        contract, handoffs, _ = three_roles(main, tmp_path / "work", ["false"])
        result = integrate(main, contract, handoffs)
        assert result.returncode == 1
        report = json.loads(result.stdout)
        head = git(main, "rev-parse", INTEGRATION_BRANCH)
        assert report["result"] == "rejected"
        assert report["rejected_candidate"] == head
        assert report["candidate"] is None
        assert [check["exit_code"] for check in report["checks"]] == [1]

    def test_the_main_checkout_and_the_other_branches_are_left_alone(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        contract, handoffs, _ = three_roles(main, tmp_path / "work", ["true"])
        before_branches = branches(main)
        before_status = git(main, "status", "--porcelain")
        before_worktrees = worktree_paths(main)
        result = integrate(main, contract, handoffs)
        assert result.returncode == 0, result.stderr
        after_branches = branches(main)
        assert after_branches[BASE] == before_branches[BASE]
        changed = {name for name in after_branches if after_branches.get(name) != before_branches.get(name)}
        assert changed == {INTEGRATION_BRANCH}
        assert git(main, "status", "--porcelain") == before_status
        assert git(main, "rev-parse", "--abbrev-ref", "HEAD") == BASE
        assert worktree_paths(main) == before_worktrees

    def test_the_events_tell_each_step_with_its_place(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        contract, handoffs, _ = three_roles(main, tmp_path / "work", ["true"])
        result = integrate(main, contract, handoffs)
        assert result.returncode == 0, result.stderr
        events = json.loads(result.stdout)["events"]
        names = [event["event"] for event in events]
        assert names[0] == "branch_created"
        assert names.count("commit_applied") == 4
        last_applied = max(index for index, name in enumerate(names) if name == "commit_applied")
        assert names.index("checks_run") > last_applied
        assert names[-1] == "candidate_recorded"
        applied = [event for event in events if event["event"] == "commit_applied"]
        assert [event["place"] for event in applied] == [1, 2, 3, 4]
