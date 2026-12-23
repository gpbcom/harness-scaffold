from __future__ import annotations

import asyncio
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Set

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from tests.module.ticket.finish.finish.helpers import (
    BRANCH,
    GENERATED,
    TITLE,
    a_finish,
    a_project,
    a_stand_in,
    committed_files,
    events,
    origin_of,
)
from tests.module.ticket.run.helpers import TICKET, a_console, git


class TestTicketFinishCommit:
    def _own(self) -> Set[str]:
        return {
            f"docs/tickets/{TICKET}/PLAN.md",
            f"docs/tickets/{TICKET}/TICKET.md",
            "src/new.py",
            "tests/test_new.py",
        }

    def test_one_commit_holds_exactly_the_files_of_the_ticket(self, tmp_path: Path) -> None:
        root, config = a_project(tmp_path)
        host = a_stand_in(root, config)
        finish = a_finish(root, host)
        asyncio.run(finish.execute())
        files = committed_files(root, BRANCH)
        assert self._own() <= set(files)
        assert all(name in self._own() or name.startswith(f"docs/tickets/{TICKET}/") for name in files)
        assert git(root, "log", "-1", "--format=%s", BRANCH) == f"{TICKET}: {TITLE}"
        assert git(root, "rev-list", "--count", "origin/develop.." + BRANCH) == "1"
        assert git(root, "rev-parse", BRANCH + "~1") == git(root, "rev-parse", "origin/develop")
        assert finish.exit_code == ExitCode.SUCCESS
        assert finish.pushed is True
        assert git(origin_of(root), "rev-parse", BRANCH) == git(root, "rev-parse", BRANCH)

    def test_the_pull_request_is_opened_once_on_the_development_branch(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root, config = a_project(tmp_path)
        host = a_stand_in(root, config)
        finish = a_finish(root, host)
        asyncio.run(finish.execute())
        out = " ".join(capsys.readouterr().out.split())
        assert len(host.opened) == 1
        assert host.opened[0][0] == BRANCH
        assert host.opened[0][1] == "develop"
        assert finish.pull_request is not None
        url = f"https://host.example/pull/{finish.pull_request.number}"
        assert f"Pull request: {url}" in events(root)
        assert url in out

    def test_a_file_outside_the_list_is_not_committed_and_is_reported(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root, config = a_project(tmp_path)
        (root / "other.py").write_text("OTHER = 2\n", encoding="utf-8")
        finish = a_finish(root, a_stand_in(root, config))
        asyncio.run(finish.execute())
        out = " ".join(capsys.readouterr().out.split())
        assert "other.py" not in committed_files(root, BRANCH)
        assert finish.foreign == ["other.py"]
        assert "other.py" in out
        assert (root / "other.py").read_text(encoding="utf-8") == "OTHER = 2\n"
        assert git(root, "diff", "--name-only", "--", "other.py") == "other.py"
        assert git(root, "diff", "--cached", "--name-only", "--", "other.py") == ""

    def test_a_branch_that_moved_on_origin_is_the_parent_and_a_generated_file_is_regenerated(
        self, tmp_path: Path
    ) -> None:
        root, config = a_project(tmp_path, extra_files=[GENERATED])
        clone = tmp_path / "clone"
        subprocess.run(["git", "clone", "-q", str(origin_of(root)), str(clone)], check=True, capture_output=True)
        for arguments in (["config", "user.name", "Other"], ["config", "user.email", "other@example.com"]):
            git(clone, *arguments)
        (clone / "later.txt").write_text("later\n", encoding="utf-8")
        git(clone, "add", "-A")
        git(clone, "commit", "-q", "-m", "Later")
        git(clone, "push", "-q", "origin", "develop")
        tip = git(clone, "rev-parse", "HEAD")
        code = "open('generated.txt', 'w').write('regenerated')"
        command = f"{shlex.quote(sys.executable)} -c {shlex.quote(code)}"
        entries = [MergeableFile(pattern=GENERATED, kind=MergeKind.GENERATED, command=command)]
        finish = a_finish(root, a_stand_in(root, config), a_console(), entries)
        asyncio.run(finish.execute())
        assert git(root, "rev-parse", BRANCH + "~1") == tip
        assert git(root, "show", f"{BRANCH}:{GENERATED}") == "regenerated"
        assert git(root, "rev-list", "--count", "origin/develop.." + BRANCH) == "1"
