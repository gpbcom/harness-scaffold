from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, Tuple

import pytest

from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.finish.exception import SETicketFinishCheckFailed
from hscaffold.module.ticket.finish.finish import TicketFinish
from tests.module.ticket.done.check.fixed_pack_set import FixedPackSet
from tests.module.ticket.done.check.helpers import write
from tests.module.ticket.done.check.push.helpers import CI_FILE, a_pack, a_workflow, pack_test_command
from tests.module.ticket.done.check.reuse.helpers import PACK_CHECKS, mark_evidence, rewritten
from tests.module.ticket.finish.finish.check import test_check
from tests.module.ticket.finish.finish.helpers import BRANCH, a_project, a_stand_in, committed_files, events
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.run.helpers import TICKET, a_console, git

SUITE_CHECKS = [name for name in PACK_CHECKS if name != "python-install"]
CONVENTION = "python-convention"
BROKEN = "broken convention"


class TestTicketFinishReuse:
    def _packs(self) -> FixedPackSet:
        return FixedPackSet([a_pack()])

    def _passed(self, tmp_path: Path) -> Tuple[Path, HarnessConfig, Dict[str, Path]]:
        """Build an approved ticket with a passing verdict, its evidence files marked."""
        root, config = a_project(tmp_path)
        assert asyncio.run(DoneCheck(root, a_console(), self._packs()).check(TICKET)).passed
        return root, config, mark_evidence(root)

    def _move_base(self, root: Path, ci: bool = True, convention: str = "kept convention") -> None:
        """Push one unrelated commit to ``develop`` from the checkout, so the commit the tree starts at moves too."""
        files = {"docs/unrelated.md": "# Unrelated\n", "tests/convention/test_rule.py": f"# {convention}\n"}
        if ci:
            files[CI_FILE] = a_workflow(pack_test_command())
        for name, text in files.items():
            write(root, name, text)
        git(root, "add", *files)
        git(root, "commit", "-q", "-m", "Move develop")
        git(root, "push", "-q", "origin", "HEAD:develop")

    def _host(self, root: Path, config: HarnessConfig, monkeypatch: pytest.MonkeyPatch) -> StandInHost:
        """Give the stand-in host with the CI file of the real GitHub adapter, its hosting pipeline on."""
        host = a_stand_in(root, config)
        monkeypatch.setattr(host, "pipeline_files", GitHubAdapter(config.git).pipeline_files)
        return host

    def _finish(self, root: Path, host: StandInHost) -> TicketFinish:
        return TicketFinish(root, TICKET, a_console(), host, StandInMergeable([]), packs=self._packs())

    def test_a_moved_base_that_ci_covers_reuses_the_verdict_then_commits_and_pushes(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root, config, marked = self._passed(tmp_path)
        self._move_base(root)
        host = self._host(root, config, monkeypatch)
        finish = self._finish(root, host)

        asyncio.run(finish.execute())

        assert finish.report is not None
        assert finish.report.passed
        assert finish.report.reused
        assert {verdict.name: verdict.status for verdict in finish.report.verdicts}[CONVENTION] == DoneStatus.PASSED
        assert {name: rewritten(marked)[name] for name in SUITE_CHECKS} == dict.fromkeys(SUITE_CHECKS, False)
        assert "src/new.py" in committed_files(root, BRANCH)
        assert host.pushes == [BRANCH]
        assert any(event.startswith("Done check: verdict reused") for event in events(root))

    def test_a_convention_test_that_fails_on_the_merged_tree_commits_and_pushes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root, config, _ = self._passed(tmp_path)
        self._move_base(root, convention=BROKEN)
        head = git(root, "rev-parse", "HEAD")
        host = self._host(root, config, monkeypatch)
        finish = self._finish(root, host)

        with pytest.raises(SETicketFinishCheckFailed):
            asyncio.run(finish.execute())

        assert finish.report is not None
        assert finish.report.reused
        assert not finish.report.passed
        assert {verdict.name: verdict.status for verdict in finish.report.verdicts}[CONVENTION] == DoneStatus.FAILED
        test_check.TestTicketFinishCheck()._nothing_published(root, host, head)

    def test_a_moved_base_with_no_ci_file_runs_every_check_again(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root, config, marked = self._passed(tmp_path)
        self._move_base(root, ci=False)
        host = self._host(root, config, monkeypatch)
        finish = self._finish(root, host)

        asyncio.run(finish.execute())

        assert finish.report is not None
        assert finish.report.passed
        assert not finish.report.reused
        assert rewritten(marked) == dict.fromkeys(PACK_CHECKS, True)
        assert host.pushes == [BRANCH]
