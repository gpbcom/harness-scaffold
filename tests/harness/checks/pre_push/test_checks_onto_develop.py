"""The checks judge a ticket's own changes merged onto ``origin/develop``, as CI does, never on a stale shared branch.

The shared branch cannot follow ``develop`` while it holds ticket commits whose pull request is open (TKT-16), so a
rule merged on ``develop`` meanwhile used to reach only CI, after the push: T1.15 and T1.17 passed ``checks.py`` and
failed ``tests/convention/harness`` on GitHub (2026-11-28). Here ``origin/develop`` gains a scanner that refuses a
pattern after the shared branch left it, and ``uv`` is a stand-in that runs that scanner, when the tree has it, for
the pytest check.
"""

from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.checks.pre_push.helpers import copy_checks, git, read_log

TICKET = "T9.08"
CODE = "tests/test_sample.py"
SCANNER = "tests/convention/scanner.py"
OTHER_TICKET = "docs/other-ticket.md"
PROGRESS = f"docs/tickets/{TICKET}/PROGRESS.md"
SCANNER_TEXT = (
    "import pathlib, sys\n"
    "bad = [str(p) for p in sorted(pathlib.Path('tests').rglob('*.py'))\n"
    "       if p.name != 'scanner.py' and 'FORBIDDEN' in p.read_text(encoding='utf-8')]\n"
    "for name in bad:\n"
    "    print(f'{name}: the pattern FORBIDDEN is refused')\n"
    "sys.exit(1 if bad else 0)\n"
)
UV_STAND_IN = (
    "import json, os, pathlib, subprocess, sys\n"
    "here = pathlib.Path.cwd()\n"
    "present = [name for name in ({scanner!r}, {other!r}) if (here / name).is_file()]\n"
    "with open({log!r}, 'a', encoding='utf-8') as log:\n"
    "    log.write(json.dumps({{'argv': ['uv', *sys.argv[1:]], 'present': present}}) + '\\n')\n"
    "if 'pytest' in sys.argv[1:] and (here / {scanner!r}).is_file():\n"
    "    sys.exit(subprocess.run([sys.executable, str(here / {scanner!r})], check=False).returncode)\n"
)


def commit(repo: Path, files: Dict[str, str], message: str) -> None:
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def a_ticket_on_a_stale_shared_branch(tmp_path: Path, remote: bool = True) -> Tuple[Path, Path, Path, Path]:
    """Return the ``origin`` repository, a clone on ``feature/tickets`` holding a commit ``develop`` lacks, with a
    ticket at work, its stand-in tools folder and their log."""
    upstream = tmp_path / "origin"
    upstream.mkdir()
    git(upstream, "init", "-q", "-b", "develop")
    copy_checks(upstream, {".claude/scripts/tickets/ticket_refs.py": "import sys\n", CODE: "VALUE = 1\n"})
    commit(upstream, {}, "base")
    main = tmp_path / "main"
    git(tmp_path, "clone", "-q", "-b", "develop", str(upstream), str(main))
    if not remote:
        git(main, "remote", "remove", "origin")
    git(main, "checkout", "-q", "-b", "feature/tickets")
    commit(main, {OTHER_TICKET: "Another ticket, committed, its pull request open.\n"}, "T9.01: another ticket")
    state = main / ".git" / "erp" / TICKET
    state.mkdir(parents=True)
    (state / "state.json").write_text(
        json.dumps({"ticket": TICKET, "paths": ["tests/", f"docs/tickets/{TICKET}/"]}), encoding="utf-8"
    )
    (main / PROGRESS).parent.mkdir(parents=True)
    (main / PROGRESS).write_text("# Progress\n", encoding="utf-8")
    tools = tmp_path / "bin"
    tools.mkdir()
    log = tmp_path / "tools.log"
    uv = tools / "uv"
    uv.write_text(
        f"#!{sys.executable}\n" + UV_STAND_IN.format(scanner=SCANNER, other=OTHER_TICKET, log=str(log)),
        encoding="utf-8",
    )
    uv.chmod(0o755)
    return upstream, main, tools, log


def verify(repo: Path, tools: Path, *args: str) -> Tuple[int, JsonTypes.Object]:
    env: Dict[str, str] = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
    script = repo / ".claude" / "scripts" / "tickets" / "checks.py"
    result = subprocess.run(
        [sys.executable, str(script), "--ticket", TICKET, *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=120,
    )
    verdict: JsonTypes.Object = json.loads(result.stdout.splitlines()[-1])
    return result.returncode, verdict


def failures(verdict: JsonTypes.Object) -> List[Tuple[str, str]]:
    listed = verdict["failures"]
    assert isinstance(listed, list)
    return [(str(failure["check"]), str(failure["file"])) for failure in listed]


def leftover_trees(tmp_path: Path) -> List[str]:
    folder = tmp_path / ".main-erp-checks"
    return sorted(path.name for path in folder.glob("erp-checks-*")) if folder.is_dir() else []


class TestChecksOntoDevelop:
    def test_a_rule_merged_on_develop_after_the_shared_branch_left_it_fails_the_ticket_before_its_push(
        self, tmp_path: Path
    ) -> None:
        upstream, main, tools, _ = a_ticket_on_a_stale_shared_branch(tmp_path)
        commit(upstream, {SCANNER: SCANNER_TEXT}, "A rule merged while the tickets run")
        (main / CODE).write_text("VALUE = 'FORBIDDEN'\n", encoding="utf-8")
        code, verdict = verify(main, tools)
        assert code == 1, verdict
        assert failures(verdict) == [("pytest", CODE)]
        assert leftover_trees(tmp_path) == []

    def test_a_clean_change_is_checked_onto_develop_with_the_shared_branch_s_own_commits(self, tmp_path: Path) -> None:
        upstream, main, tools, log = a_ticket_on_a_stale_shared_branch(tmp_path)
        commit(upstream, {SCANNER: SCANNER_TEXT}, "A rule merged while the tickets run")
        (main / CODE).write_text("VALUE = 2\n", encoding="utf-8")
        code, verdict = verify(main, tools)
        assert code == 0, verdict
        assert "onto develop" in verdict["passed_checks"]  # type: ignore[operator]
        pytest_runs = [entry for entry in read_log(log) if "pytest" in entry["argv"]]  # type: ignore[operator]
        assert pytest_runs
        assert pytest_runs[0]["present"] == [SCANNER, OTHER_TICKET]

    def test_a_change_that_does_not_merge_onto_develop_fails_on_the_file_that_conflicts(self, tmp_path: Path) -> None:
        upstream, main, tools, log = a_ticket_on_a_stale_shared_branch(tmp_path)
        commit(upstream, {CODE: "VALUE = 3\n"}, "develop changes the same line")
        (main / CODE).write_text("VALUE = 2\n", encoding="utf-8")
        code, verdict = verify(main, tools)
        assert code == 1, verdict
        assert failures(verdict) == [("onto develop", CODE)]
        listed = verdict["failures"]
        assert isinstance(listed, list)
        assert "does not merge" in str(listed[0]["detail"])
        assert read_log(log) == []
        assert leftover_trees(tmp_path) == []

    def test_lines_the_ticket_and_develop_both_added_to_a_manifest_are_checked_together(self, tmp_path: Path) -> None:
        upstream, main, tools, _ = a_ticket_on_a_stale_shared_branch(tmp_path)
        commit(upstream, {"tests/README.md": "# Tests\n\n- theirs\n"}, "develop adds its line")
        (main / "tests" / "README.md").write_text("# Tests\n\n- mine\n", encoding="utf-8")
        _, verdict = verify(main, tools)
        assert ("onto develop", "tests/README.md") not in failures(verdict)
        assert leftover_trees(tmp_path) == []

    def test_a_verdict_made_on_an_older_develop_is_not_reused_once_develop_moves(self, tmp_path: Path) -> None:
        upstream, main, tools, log = a_ticket_on_a_stale_shared_branch(tmp_path)
        commit(upstream, {"README.md": "# Upstream\n"}, "develop moves")
        (main / CODE).write_text("VALUE = 2\n", encoding="utf-8")
        code, first = verify(main, tools)
        assert code == 0, first
        code, second = verify(main, tools)
        assert code == 0, second
        assert "reused" in second
        commit(upstream, {"docs/later.md": "Later.\n"}, "develop moves again")
        log.unlink()
        code, third = verify(main, tools)
        assert code == 0, third
        assert "reused" not in third
        assert read_log(log)

    def test_without_a_remote_the_checks_run_on_the_shared_branch_and_say_so(self, tmp_path: Path) -> None:
        _, main, tools, _ = a_ticket_on_a_stale_shared_branch(tmp_path, remote=False)
        (main / CODE).write_text("VALUE = 2\n", encoding="utf-8")
        code, verdict = verify(main, tools)
        assert code == 0, verdict
        skipped = verdict["not_applicable"]
        assert isinstance(skipped, list)
        assert any(str(reason).startswith("onto develop: no remote origin") for reason in skipped), skipped
