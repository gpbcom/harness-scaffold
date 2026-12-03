"""``finish`` signs the ticket's commit off (DCO, D376) and ends it with the co-author line (TKT-5).

Until 2026-11-29 the ticket commits merged into ``develop`` (``T1.39``, ``T1.24``...) held only their title and their
``Tasks:`` line: no ``Signed-off-by:`` line, which ``CONTRIBUTING.md`` asks of every commit, and no ``Co-Authored-By:``
line, which the owner asks of every commit an agent makes.
"""

from __future__ import annotations

# Standard library imports
import os
from pathlib import Path
from typing import Dict

# First-party imports
from tests.harness.ticket_tree.helpers import (
    COMMIT_KEY,
    GIT_ENV,
    MERGE_KEY,
    SHARED_BRANCH,
    TICKET_TITLE,
    commit_count,
    documents_problems,
    git,
    make_repo,
    run,
    run_json,
    worker_writes,
)

CO_AUTHOR = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
NAME = "Jane Doe"
EMAIL = "jane.doe@example.org"
IDENTITY_VARIABLES = (*GIT_ENV, "EMAIL")


def without_identity_variables() -> Dict[str, str]:
    """Return the environment without the variables that set git's identity, so that its config alone sets it."""
    return {key: value for key, value in os.environ.items() if key not in IDENTITY_VARIABLES}


def without_any_identity(base: Path) -> Dict[str, str]:
    """Return an environment where git has no identity: no variable, no global or system config, no guess."""
    return {
        **without_identity_variables(),
        "GIT_CONFIG_GLOBAL": str(base / "no-global-config"),
        "GIT_CONFIG_NOSYSTEM": "1",
    }


def ready_to_finish(base: Path) -> Path:
    """Return a checkout whose ticket integrated one task and wrote its documents, ready for ``finish``."""
    main = make_repo(base)
    run_json(main, "prepare")
    worker_writes(main, "w1", "K01", {"src/new.py": "x = 1\n"})
    run_json(main, "integrate", "--task", "K01")
    assert documents_problems(main, "In [`src/new.py:1`](../../../src/new.py#L1).", "") == ""
    return main


class TestTicketTreeFinishTrailers:
    def test_the_ticket_s_commit_ends_with_its_sign_off_then_the_co_author_line(self, tmp_path: Path) -> None:
        main = ready_to_finish(tmp_path)
        git(main, "config", "user.name", NAME)
        git(main, "config", "user.email", EMAIL)
        result = run(main, "finish", env=without_identity_variables())
        assert result.returncode == 0, result.stderr
        commit = git(main, "rev-parse", SHARED_BRANCH)
        lines = git(main, "log", "-1", "--format=%B", commit).splitlines()
        assert lines == [TICKET_TITLE, "", "Tasks: K01.", "", f"Signed-off-by: {NAME} <{EMAIL}>", CO_AUTHOR]

    def test_the_sign_off_names_the_identity_that_made_the_commit(self, tmp_path: Path) -> None:
        main = ready_to_finish(tmp_path)
        commit = str(run_json(main, "finish")[COMMIT_KEY])
        committer = git(main, "log", "-1", "--format=%cn <%ce>", commit)
        trailers = git(main, "log", "-1", "--format=%(trailers:only)", commit).splitlines()
        assert trailers == [f"Signed-off-by: {committer}", CO_AUTHOR]

    def test_the_local_merge_into_develop_ends_with_the_same_lines(self, tmp_path: Path) -> None:
        main = ready_to_finish(tmp_path)
        merge = str(run_json(main, "finish")[MERGE_KEY])
        committer = git(main, "log", "-1", "--format=%cn <%ce>", merge)
        lines = git(main, "log", "-1", "--format=%B", merge).splitlines()
        assert lines[-3:] == ["", f"Signed-off-by: {committer}", CO_AUTHOR]

    def test_finish_without_a_git_identity_refuses_and_commits_nothing(self, tmp_path: Path) -> None:
        main = ready_to_finish(tmp_path)
        git(main, "config", "user.useConfigOnly", "true")
        result = run(main, "finish", env=without_any_identity(tmp_path))
        assert result.returncode == 1
        assert "user.name" in result.stderr
        assert "Signed-off-by" not in git(main, "log", "--format=%B", SHARED_BRANCH)
        assert commit_count(main, SHARED_BRANCH) == 1
