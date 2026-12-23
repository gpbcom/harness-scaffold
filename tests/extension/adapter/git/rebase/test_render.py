from __future__ import annotations

import json
import re
from typing import Dict, List, Optional, Tuple

import pytest
import yaml
from pydantic import TypeAdapter

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.rebase.helpers import config_of, job_of

HOSTS = pytest.mark.parametrize("host", ["github", "gitlab"], ids=["github", "gitlab"])


class TestRebaseRender:
    PATHS = {"github": ".github/workflows/ci.yml", "gitlab": ".gitlab-ci.yml"}
    INDENTS = {"github": "  ", "gitlab": ""}

    def _render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]:
        return PipelineRender().render(config)

    def _text(self, host: str, development_branch: str = "develop") -> str:
        texts, _ = self._render(config_of(host, rebase=True, development_branch=development_branch))
        return texts[self.PATHS[host]]

    @HOSTS
    def test_the_ci_file_stays_the_only_path(self, host: str) -> None:
        texts, origins = self._render(config_of(host, rebase=True))

        assert list(texts) == [self.PATHS[host]]
        assert list(origins) == [self.PATHS[host]]

    @HOSTS
    def test_the_pipeline_has_exactly_one_rebase_job_with_no_matrix(self, host: str) -> None:
        text = self._text(host)

        headers = re.findall(rf"^{self.INDENTS[host]}rebase:\s*$", text, flags=re.MULTILINE)
        job = job_of(host, text)

        assert len(headers) == 1
        assert "strategy" not in job
        assert "parallel" not in job
        assert "matrix" not in job

    def test_the_github_job_runs_only_on_a_push_to_the_development_branch(self) -> None:
        job = job_of("github", self._text("github", "dev/next"))
        condition = TypeAdapter(str).validate_python(job["if"])

        assert "push" in condition
        assert "refs/heads/dev/next" in condition

    def test_the_gitlab_job_runs_only_on_a_push_to_the_development_branch(self) -> None:
        job = job_of("gitlab", self._text("gitlab", "dev/next"))
        rules = TypeAdapter(List[Dict[str, str]]).validate_python(job["rules"])

        assert len(rules) == 1
        assert "push" in rules[0]["if"]
        assert "dev/next" in rules[0]["if"]

    def test_the_gitlab_stages_are_those_of_the_pipeline_without_the_rebase(self) -> None:
        without, _ = self._render(config_of("gitlab", rebase=False))

        stages = yaml.safe_load(self._text("gitlab"))["stages"]

        assert stages == yaml.safe_load(without[self.PATHS["gitlab"]])["stages"]

    @HOSTS
    def test_the_release_job_never_waits_for_the_rebase(self, host: str) -> None:
        needs = job_of(host, self._text(host), "release")["needs"]

        assert needs
        assert "rebase" not in json.dumps(needs)

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    @pytest.mark.parametrize(
        "languages",
        [["python"], ["typescript"], ["python", "typescript"]],
        ids=["python", "typescript", "python-typescript"],
    )
    def test_a_key_off_or_absent_renders_the_same_pipeline_with_no_rebase_job(
        self, host: str, languages: List[str]
    ) -> None:
        keys: List[Optional[bool]] = [False, None]

        off, absent = [self._render(config_of(host, rebase=key, languages=languages)) for key in keys]

        assert off == absent
        assert off[0]
        for text in off[0].values():
            assert re.search(r"^\s*rebase:\s*$", text, flags=re.MULTILINE) is None
            assert "REBASE_TOKEN" not in text
