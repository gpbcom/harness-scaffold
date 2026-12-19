from __future__ import annotations

import sys
from pathlib import Path

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.rule.hook.guard.branch.job.factory.factory import BranchSyncJobFactory
from hscaffold.module.rule.hook.guard.branch.job.job import BranchSyncJob


class TestBranchSyncJobFactory:
    def test_the_factory_is_a_runnable_factory(self, tmp_path: Path) -> None:
        assert isinstance(BranchSyncJobFactory([sys.executable], tmp_path), RunnableFactory)

    def test_create_builds_a_new_job_each_time_not_yet_started(self, tmp_path: Path) -> None:
        factory = BranchSyncJobFactory([sys.executable, "-c", "pass"], tmp_path)

        first, second = factory.create(), factory.create()

        assert isinstance(first, BranchSyncJob)
        assert first is not second
        assert first.started is False
