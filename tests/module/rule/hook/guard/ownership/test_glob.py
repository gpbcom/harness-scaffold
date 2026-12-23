from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.guard.ownership.ownership import GuardOwnershipHook
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.rule.hook.guard.ownership.helpers import TICKET, Layout, a_layout, a_worktree, event, plan_folder
from tests.module.ticket.plan.helpers import a_task


def decide(cwd: Path, paths: List[str]) -> HookDecision:
    return asyncio.run(GuardOwnershipHook().decide(event(cwd, paths), RuleHooksConfig()))


def write_glob_plan(layout: Layout) -> None:
    """K01 owns brace groups, K02 owns a ``**`` glob and K03 owns a folder, all in one wave."""
    TicketPlanFile(plan_folder(layout)).write(
        "A title",
        [
            a_task("K01", agent="test-writer", files=["src/{a,b}.py", "docs/{one,two}/*.md"]),
            a_task("K02", agent="test-writer", files=["tests/**/test_*.py"]),
            a_task("K03", agent="test-writer", files=["pkg/data"]),
        ],
    )


class TestGlobOwnership:
    @pytest.mark.parametrize(
        ("task", "path"),
        [
            ("K01", "src/a.py"),
            ("K01", "src/b.py"),
            ("K01", "docs/two/page.md"),
            ("K02", "tests/test_top.py"),
            ("K02", "tests/unit/deep/test_deep.py"),
            ("K03", "pkg/data/file.bin"),
            ("K03", "pkg/data/deep/file.bin"),
        ],
    )
    def test_a_file_the_glob_of_its_own_task_matches_is_allowed(self, tmp_path: Path, task: str, path: str) -> None:
        layout = a_layout(tmp_path)
        write_glob_plan(layout)

        decision = decide(a_worktree(layout, task), [path])

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    @pytest.mark.parametrize(
        ("task", "path", "owner"),
        [
            ("K02", "src/a.py", "K01"),
            ("K03", "src/b.py", "K01"),
            ("K02", "docs/one/page.md", "K01"),
            ("K01", "tests/test_top.py", "K02"),
            ("K03", "tests/unit/deep/test_deep.py", "K02"),
            ("K01", "pkg/data/file.bin", "K03"),
            ("K02", "pkg/data/deep/file.bin", "K03"),
        ],
    )
    def test_a_file_the_glob_of_another_task_matches_is_refused_naming_that_task(
        self, tmp_path: Path, task: str, path: str, owner: str
    ) -> None:
        layout = a_layout(tmp_path)
        write_glob_plan(layout)

        decision = decide(a_worktree(layout, task), [path])

        assert decision.verdict == HookVerdict.REFUSE
        assert path in decision.messages[0]
        assert owner in decision.messages[0]

    @pytest.mark.parametrize(
        "path",
        ["src/c.py", "docs/three/page.md", "docs/one/page.txt", "tests/unit/helper.py", "pkg/other/file.bin"],
    )
    def test_a_file_no_glob_matches_is_allowed_to_every_task(self, tmp_path: Path, path: str) -> None:
        layout = a_layout(tmp_path)
        write_glob_plan(layout)

        for task in ("K01", "K02", "K03"):
            worktree = a_worktree(layout, task, TICKET)
            assert decide(worktree, [path]).verdict == HookVerdict.ALLOW
