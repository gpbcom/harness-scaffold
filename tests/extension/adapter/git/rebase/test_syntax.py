from __future__ import annotations

import json
import re
from typing import Dict, List

import pytest
from pydantic import JsonValue, TypeAdapter

from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.pipeline.host_schema import HostSchema
from tests.extension.adapter.git.rebase.helpers import config_of, job_of, jobs_of

HOSTS = pytest.mark.parametrize("host", ["github", "gitlab"], ids=["github", "gitlab"])


class TestRebaseSyntax:
    def _text(self, host: str) -> str:
        texts = {file.path: file.text for file in PipelineRender().render(config_of(host, rebase=True))}
        assert len(texts) == 1
        return next(iter(texts.values()))

    @HOSTS
    def test_the_pipeline_with_the_rebase_job_passes_the_schema_of_its_host(self, host: str) -> None:
        text = self._text(host)

        assert "rebase" in jobs_of(host, text)
        assert HostSchema(host).problems(text) == []

    @HOSTS
    def test_the_pipeline_holds_no_secret(self, host: str) -> None:
        text = self._text(host)

        job = json.dumps(job_of(host, text))
        for literal in ["ghp_", "github_pat_", "glpat-"]:
            assert literal not in text
        assert "oauth2:" not in job

    @HOSTS
    def test_the_rebase_job_never_forces(self, host: str) -> None:
        job = job_of(host, self._text(host))

        assert "--force" not in json.dumps(job)

    def test_the_github_job_takes_its_token_from_the_secrets(self) -> None:
        job = job_of("github", self._text("github"))
        env = TypeAdapter(Dict[str, str]).validate_python(job["env"])

        assert env["GH_TOKEN"] == "${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}"

    def test_the_gitlab_job_reads_its_token_from_the_environment(self) -> None:
        job = job_of("gitlab", self._text("gitlab"))

        read = r"""(?:environ|env)(?:\.get)?\s*[\[(]\s*["']REBASE_TOKEN|getenv\(\s*["']REBASE_TOKEN|\$\{?REBASE_TOKEN"""

        script = TypeAdapter(List[str]).validate_python(job["script"])
        variables = TypeAdapter(Dict[str, JsonValue]).validate_python(job.get("variables", {}))

        assert re.search(read, "\n".join(script))
        assert "REBASE_TOKEN" not in variables
