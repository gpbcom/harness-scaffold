from __future__ import annotations

import logging
from typing import Optional

import pytest

from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.rebase.helpers import config_of


class TestRebaseLack:
    LOGGER = "hscaffold.module.setup.generation.pipeline.render"

    def test_bitbucket_says_what_a_person_does_instead_and_warns(self, caplog: pytest.LogCaptureFixture) -> None:
        config = config_of("bitbucket", rebase=True, development_branch="dev/next")

        with caplog.at_level(logging.WARNING, logger=self.LOGGER):
            lack = PipelineRender().rebase_lack(config)

        assert isinstance(lack, Degradation)
        assert lack.operation == "rebase-after-merge"
        assert "Bitbucket" in lack.reason
        assert "dev/next" in lack.instead
        assert any(record.name == self.LOGGER and record.levelno == logging.WARNING for record in caplog.records)

    def test_bitbucket_renders_the_same_pipeline_with_the_key_on_as_off(self) -> None:
        on = PipelineRender().render(config_of("bitbucket", rebase=True))

        assert on == PipelineRender().render(config_of("bitbucket", rebase=False))

    def test_plain_git_says_it_lacks_the_rebase_and_renders_nothing(self) -> None:
        config = config_of("plain", rebase=True)

        assert isinstance(PipelineRender().rebase_lack(config), Degradation)
        assert PipelineRender().render(config) == ({}, {})

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket", "plain"])
    @pytest.mark.parametrize("rebase", [False, None], ids=["off", "absent"])
    def test_a_key_off_or_absent_lacks_nothing(self, host: str, rebase: Optional[bool]) -> None:
        assert PipelineRender().rebase_lack(config_of(host, rebase=rebase)) is None

    @pytest.mark.parametrize("host", ["github", "gitlab"], ids=["github", "gitlab"])
    def test_a_host_with_a_rebase_job_lacks_nothing(self, host: str) -> None:
        assert PipelineRender().rebase_lack(config_of(host, rebase=True)) is None
