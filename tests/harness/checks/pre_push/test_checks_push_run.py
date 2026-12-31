"""The push run reuses the verdict while the ticket's own tree is unchanged, even if ``develop`` moved (TKT-18).

The reuse key held the commit of ``origin/develop`` and the other open tickets' files, so it nearly always differed by
the push run, which ran the whole suite again: only 3 of 40 tickets reused a verdict
(``docs/tickets/HARNESS-EFFICIENCY-P3.md`` to ``-P9.md``). ``uv`` is a stand-in on the ``PATH`` that logs each command.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Tuple

# First-party imports
from tests.harness.checks.pre_push.helpers import git, read_log, stand_in
from tests.harness.checks.pre_push.test_checks_reuse import CODE, TICKET, a_ticket_at_work, verify

CONVENTION = "tests/convention/test_sample_rule.py"


def commit(repo: Path, files: Dict[str, str], message: str) -> None:
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
        git(repo, "add", "-f", name)
    git(repo, "commit", "-q", "-m", message)


def a_passed_ticket(tmp_path: Path) -> Tuple[Path, Path, Path, Path]:
    """Return the ticket's checkout, a second clone of its remote, the tools folder and their log, once it passed."""
    repo, tools, log = a_ticket_at_work(tmp_path)
    git(repo, "stash", "-q", "--include-untracked")
    commit(repo, {CONVENTION: "def test_rule() -> None:\n    pass\n"}, "a convention test")
    git(repo, "stash", "pop", "-q")
    upstream = tmp_path / "origin.git"
    git(tmp_path, "clone", "-q", "--bare", str(repo), str(upstream))
    git(repo, "remote", "add", "origin", str(upstream))
    git(repo, "fetch", "-q", "origin")
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", str(upstream), str(other))
    code, verdict = verify(repo, tools)
    assert code == 0, verdict
    log.unlink()
    return repo, other, tools, log


def move_develop(other: Path, files: Dict[str, str]) -> None:
    commit(other, files, "develop moves")
    git(other, "push", "-q", "origin", "develop")


def open_another_ticket(repo: Path) -> None:
    state = repo / ".git" / "erp" / "T9.99"
    state.mkdir(parents=True)
    (state / "state.json").write_text(json.dumps({"ticket": "T9.99", "paths": ["docs/other.md"]}), encoding="utf-8")


def commands(log: Path) -> List[str]:
    return [" ".join(str(part) for part in entry["argv"]) for entry in read_log(log)]  # type: ignore[union-attr]


def suite_ran(log: Path) -> bool:
    return any(line.startswith("uv run") and "ruff check" in line for line in commands(log))


class TestChecksPushRun:
    def test_a_develop_and_other_tickets_that_moved_do_not_run_the_suite_again(self, tmp_path: Path) -> None:
        repo, other, tools, log = a_passed_ticket(tmp_path)
        move_develop(other, {"docs/merged.md": "Another ticket, merged.\n"})
        open_another_ticket(repo)
        code, verdict = verify(repo, tools, "--push")
        assert code == 0, verdict
        assert verdict["mode"] == "push"
        assert not suite_ran(log)
        tests = [line for line in commands(log) if "pytest" in line]
        assert len(tests) == 1
        assert "tests/convention" in tests[0]
        assert any(line.startswith("ticket_refs check") for line in commands(log))
        passed = verdict["passed_checks"]
        assert isinstance(passed, list)
        assert {"ruff check", "pytest", "pytest conventions", "onto develop", "ticket refs"} <= set(map(str, passed))
        written = repo / "docs" / "tickets" / TICKET / "tests-evidences" / "verdict.json"
        assert json.loads(written.read_text(encoding="utf-8"))["mode"] == "push"

    def test_the_same_move_without_the_push_option_runs_every_check(self, tmp_path: Path) -> None:
        repo, other, tools, log = a_passed_ticket(tmp_path)
        move_develop(other, {"docs/merged.md": "Another ticket, merged.\n"})
        _, verdict = verify(repo, tools)
        assert verdict["mode"] == "full"
        assert suite_ran(log)

    def test_a_commit_of_another_ticket_on_the_shared_branch_keeps_the_own_tree(self, tmp_path: Path) -> None:
        repo, _, tools, log = a_passed_ticket(tmp_path)
        commit(repo, {"docs/shared.md": "Another ticket, committed on the shared branch.\n"}, "T9.01")
        _, verdict = verify(repo, tools, "--push")
        assert verdict["mode"] == "push"
        assert not suite_ran(log)

    def test_a_changed_file_of_the_ticket_runs_the_whole_suite(self, tmp_path: Path) -> None:
        repo, other, tools, log = a_passed_ticket(tmp_path)
        move_develop(other, {"docs/merged.md": "Another ticket, merged.\n"})
        (repo / CODE).write_text("VALUE = 3\n", encoding="utf-8")
        _, verdict = verify(repo, tools, "--push")
        assert verdict["mode"] == "full"
        assert suite_ran(log)

    def test_changed_code_of_the_checks_runs_the_whole_suite(self, tmp_path: Path) -> None:
        repo, _, tools, log = a_passed_ticket(tmp_path)
        checks = repo / ".claude" / "scripts" / "bootstrap_harness" / "checks" / "check_commands.py"
        checks.write_text(checks.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        _, verdict = verify(repo, tools, "--push")
        assert verdict["mode"] == "full"
        assert suite_ran(log)

    def test_a_change_that_no_longer_merges_onto_develop_fails_the_push_run(self, tmp_path: Path) -> None:
        repo, other, tools, _ = a_passed_ticket(tmp_path)
        move_develop(other, {CODE: "VALUE = 99\n"})
        code, verdict = verify(repo, tools, "--push")
        assert code == 1
        failures = verdict["failures"]
        assert isinstance(failures, list)
        assert {str(failure["check"]) for failure in failures if isinstance(failure, dict)} == {"onto develop"}

    def test_a_convention_that_fails_on_the_merge_fails_the_push_run(self, tmp_path: Path) -> None:
        repo, other, tools, log = a_passed_ticket(tmp_path)
        move_develop(other, {"docs/merged.md": "Another ticket, merged.\n"})
        stand_in(tools, "uv", log, fail_on="tests/convention")
        code, verdict = verify(repo, tools, "--push")
        assert code == 1, verdict
        assert verdict["mode"] == "push"
