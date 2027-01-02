"""The push run reuses the last verdict that passed while the ticket's code is unchanged (TKT-18).

In P0 every one of the 28 push approvals was followed by a verify of the same code a minute after the one that had
passed (LV-P0-13). ``checks.py`` records the key of what it checked when it passes, and a later run with the same key
reuses the verdict of the code checks; the ticket's documents are checked again every time. ``uv`` is a stand-in on
the ``PATH`` that logs each check it is asked to run.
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
from tests.harness.checks.pre_push.helpers import copy_checks, git, read_log, stand_in

TICKET = "T9.07"
CODE = "tests/test_sample.py"
PROGRESS = f"docs/tickets/{TICKET}/PROGRESS.md"
REFS_STUB = (
    "import json, sys\n"
    "with open({log!r}, 'a', encoding='utf-8') as log:\n"
    "    log.write(json.dumps({{'argv': ['ticket_refs', *sys.argv[1:]], 'env': {{}}}}) + '\\n')\n"
)


def a_ticket_at_work(tmp_path: Path) -> Tuple[Path, Path, Path]:
    """Return a repository with a ticket changing one test file, its stand-in tools folder and their log."""
    repo = tmp_path / "main"
    log = tmp_path / "tools.log"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "develop")
    copy_checks(repo, {".claude/scripts/tickets/ticket_refs.py": REFS_STUB.format(log=str(log)), CODE: "VALUE = 1\n"})
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    (repo / CODE).write_text("VALUE = 2\n", encoding="utf-8")
    (repo / PROGRESS).parent.mkdir(parents=True)
    (repo / PROGRESS).write_text("# Progress\n", encoding="utf-8")
    state = repo / ".git" / "erp" / TICKET
    state.mkdir(parents=True)
    (state / "state.json").write_text(
        json.dumps({"ticket": TICKET, "paths": ["tests/", f"docs/tickets/{TICKET}/"]}), encoding="utf-8"
    )
    tools = tmp_path / "bin"
    tools.mkdir()
    stand_in(tools, "uv", log)
    return repo, tools, log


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


def ran(log: Path) -> List[str]:
    return [" ".join(str(part) for part in entry["argv"][:3]) for entry in read_log(log)]  # type: ignore[index]


class TestChecksReuse:
    def test_an_unchanged_ticket_reuses_the_verdict_that_passed_and_checks_its_documents_again(
        self, tmp_path: Path
    ) -> None:
        repo, tools, log = a_ticket_at_work(tmp_path)
        code, first = verify(repo, tools)
        assert code == 0, first
        # The ticket's own docs/tickets/<ID>/ files are under docs/, so docs-site.yml builds the site (L-225).
        site = ["uv run --locked", "uv run --no-project"]
        assert ran(log) == ["uv run ruff", "uv run ruff", "uv run pytest", *site, "ticket_refs check --ticket"]
        log.unlink()
        code, second = verify(repo, tools)
        assert code == 0, second
        assert ran(log) == ["ticket_refs check --ticket"]
        assert second["passed_checks"] == first["passed_checks"]
        assert second["not_applicable"] == first["not_applicable"]
        reused = second["reused"]
        assert isinstance(reused, dict)
        assert reused["tree"]

    def test_one_byte_changed_in_the_code_runs_every_check_again(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket_at_work(tmp_path)
        verify(repo, tools)
        (repo / CODE).write_text("VALUE = 3\n", encoding="utf-8")
        log.unlink()
        code, verdict = verify(repo, tools)
        assert code == 0, verdict
        assert "reused" not in verdict
        assert ran(log)[0] == "uv run ruff"

    def test_a_change_to_the_ticket_s_own_documents_does_not_run_the_code_checks_again(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket_at_work(tmp_path)
        verify(repo, tools)
        (repo / PROGRESS).write_text("# Progress\n\n| a | b | c | d |\n", encoding="utf-8")
        log.unlink()
        _, verdict = verify(repo, tools)
        assert "reused" in verdict
        assert ran(log) == ["ticket_refs check --ticket"]

    def test_no_reuse_runs_every_check(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket_at_work(tmp_path)
        verify(repo, tools)
        log.unlink()
        _, verdict = verify(repo, tools, "--no-reuse")
        assert "reused" not in verdict
        assert ran(log)[0] == "uv run ruff"

    def test_a_verdict_that_failed_is_never_reused(self, tmp_path: Path) -> None:
        repo, tools, log = a_ticket_at_work(tmp_path)
        stand_in(tools, "uv", log, fail_on="ruff")
        code, verdict = verify(repo, tools)
        assert code == 1, verdict
        assert not (repo / ".git" / "erp" / TICKET / "verified.json").exists()
        log.unlink()
        _, again = verify(repo, tools)
        assert "reused" not in again
        assert ran(log)[0] == "uv run ruff"
