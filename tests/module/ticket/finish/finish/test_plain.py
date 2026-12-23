from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from tests.module.ticket.finish.finish.helpers import BRANCH, a_finish, a_project, origin_of
from tests.module.ticket.run.helpers import git


class TestTicketFinishPlain:
    def test_a_plain_git_host_gets_the_branch_and_no_pull_request(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root, config = a_project(tmp_path, host="plain")
        finish = a_finish(root, PlainGitAdapter(config.git, root=root))
        asyncio.run(finish.execute())
        out = " ".join(capsys.readouterr().out.split())
        assert git(origin_of(root), "rev-parse", BRANCH) == git(root, "rev-parse", BRANCH)
        assert finish.pushed is True
        assert finish.pull_request is None
        assert "no pull request was opened" in out
