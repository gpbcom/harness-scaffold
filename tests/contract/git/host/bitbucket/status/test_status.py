from __future__ import annotations

# Standard library imports
import asyncio
from datetime import datetime
from typing import Callable, Dict, List

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer


class TestBitbucketStatus:
    def _checks(self, host: RecordedBitbucketHost, ref: str) -> List[CheckRun]:
        runs = asyncio.run(host.check_status(ref))
        assert isinstance(runs, list)
        return runs

    def _by_name(self, runs: List[CheckRun]) -> Dict[str, CheckRun]:
        return {run.name: run for run in runs}

    def test_each_build_is_one_check_named_and_sorted(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("check-status")
        runs = self._checks(RecordedBitbucketHost(git_config), "feature")
        names = [run.name for run in runs]
        assert names == sorted(names)
        assert names == ["Build", "Deploy", "lint", "unit"]

    def test_the_latest_status_of_a_build_is_its_check(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("check-status")
        unit = self._by_name(self._checks(RecordedBitbucketHost(git_config), "feature"))["unit"]
        assert unit.state == CheckState.SUCCESS
        assert unit.run_at == datetime.fromisoformat("2024-05-01T11:00:00.000000+00:00")
        assert unit.address == "https://ci.example.com/builds/unit-2"

    def test_in_progress_is_pending_and_stopped_is_failure(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("check-status")
        runs = self._by_name(self._checks(RecordedBitbucketHost(git_config), "feature"))
        assert runs["Build"].state == CheckState.PENDING
        assert runs["Deploy"].state == CheckState.FAILURE

    def test_each_check_address_is_the_status_url(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("check-status")
        runs = self._by_name(self._checks(RecordedBitbucketHost(git_config), "feature"))
        assert runs["Build"].address == "https://ci.example.com/builds/build-1"
        assert runs["Deploy"].address == "https://ci.example.com/builds/deploy-1"

    def test_both_pages_of_statuses_are_read(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("check-status")
        self._checks(RecordedBitbucketHost(git_config), "feature")
        pages = [call["query"] for call in server.received if str(call["path"]).endswith("/statuses")]
        assert len(pages) == 2
        assert pages[1] == {"page": "2"}

    def test_a_status_with_an_empty_name_is_named_by_its_key(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("check-status")
        runs = self._by_name(self._checks(RecordedBitbucketHost(git_config), "feature"))
        assert "lint" in runs
        assert runs["lint"].state == CheckState.SUCCESS

    def test_a_ref_that_is_no_branch_falls_back_to_the_commit_statuses(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("check-status")
        runs = self._checks(RecordedBitbucketHost(git_config), "deadbeef")
        assert [run.name for run in runs] == ["unit"]
        assert runs[0].state == CheckState.SUCCESS
        assert any(call["path"] == "/repositories/acme/demo/commit/deadbeef/statuses" for call in server.received)
