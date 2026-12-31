from __future__ import annotations

# Standard library imports
import re
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.project.project import ProjectJobRender
from hscaffold.module.setup.generation.pipeline.render import PipelineRender

HOSTS = ["github", "gitlab", "bitbucket"]
VARIABLES = {
    "github": ("github.sha", "github.run_number"),
    "gitlab": ("CI_COMMIT_SHA", "CI_PIPELINE_IID"),
    "bitbucket": ("BITBUCKET_COMMIT", "BITBUCKET_BUILD_NUMBER"),
}
IMAGES: List[JsonValue] = [
    {"name": "ghcr.io/acme/api", "file": "api/Dockerfile", "context": "api"},
    {"name": "ghcr.io/acme/web"},
]
SIGN_COMMAND = "cosign sign --yes $IMAGE"
PULL_REQUEST_JOBS = ("pull-request", "automerge", "Pull request check", "Automerge")


def config_of(host: str, pipeline: Dict[str, JsonValue]) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python", "typescript"],
        "git": {"host": host, "pipeline": pipeline},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def strings_of(value: JsonValue) -> List[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for item in value.values() for text in strings_of(item)]
    if isinstance(value, list):
        return [text for item in value for text in strings_of(item)]
    return []


def jobs_of(host: str, pipeline: Dict[str, JsonValue]) -> List[Tuple[str, str]]:
    """Give each job as its id (its name on Bitbucket) and all its text, in order."""
    (text,) = [file.text for file in PipelineRender().render(config_of(host, pipeline))]
    document = yaml.safe_load(text)
    if host == "github":
        return [(key, "\n".join(strings_of(job))) for key, job in document["jobs"].items()]
    if host == "gitlab":
        return [(key, "\n".join(strings_of(job))) for key, job in document.items() if key not in ("workflow", "stages")]
    steps = document["pipelines"]["pull-requests"]["**"]
    return [(step["step"]["name"], "\n".join(strings_of(step))) for step in steps]


def image_job(host: str, pipeline: Dict[str, JsonValue]) -> Tuple[List[Tuple[str, str]], Optional[str]]:
    jobs = jobs_of(host, pipeline)
    for name, text in jobs:
        if host == "bitbucket":
            if "image" in name.lower() and "scan" not in name.lower():
                return jobs, text
        elif name == ProjectJobRender.IMAGE_JOB:
            return jobs, text
    return jobs, None


class TestImageTag:
    @pytest.mark.parametrize("host", HOSTS)
    def test_a_project_with_images_gets_an_image_job(self, host: str) -> None:
        _, text = image_job(host, {"images": IMAGES})

        assert text is not None

    @pytest.mark.parametrize("host", HOSTS)
    def test_each_image_is_built_and_pushed_with_the_tag(self, host: str) -> None:
        _, text = image_job(host, {"images": IMAGES})

        assert text is not None
        for marker in ("docker build", "--file", "api/Dockerfile", "ghcr.io/acme/api:$TAG", "ghcr.io/acme/web:$TAG"):
            assert marker in text
        assert text.count("docker push") == 2
        assert re.search(r'docker push "?ghcr\.io/acme/web:\$TAG', text)

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_tag_holds_the_commit_and_the_run_number(self, host: str) -> None:
        _, text = image_job(host, {"images": IMAGES})

        assert text is not None
        assert "TAG" in text
        for variable in VARIABLES[host]:
            assert variable in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_signing_is_retried_before_the_run_fails(self, host: str) -> None:
        _, text = image_job(host, {"images": IMAGES, "sign-command": SIGN_COMMAND})

        assert text is not None
        assert re.search(r'IMAGE="?ghcr\.io/acme/api:\$TAG', text)
        assert re.search(r'IMAGE="?ghcr\.io/acme/web:\$TAG', text)
        assert SIGN_COMMAND in text
        attempts = " ".join(str(number) for number in range(1, ProjectJobRender.SIGN_ATTEMPTS + 1))
        assert f"seq 1 {ProjectJobRender.SIGN_ATTEMPTS}" in text or attempts in text
        assert "exit 1" in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_without_a_sign_command_there_is_no_signing_loop(self, host: str) -> None:
        _, text = image_job(host, {"images": IMAGES})

        assert text is not None
        assert "cosign" not in text
        assert "exit 1" not in text
        assert "seq 1" not in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_pack_jobs_stay_before_the_image_job(self, host: str) -> None:
        jobs, text = image_job(host, {"images": IMAGES})

        assert text is not None
        built = [job for name, job in jobs if name not in PULL_REQUEST_JOBS]
        assert len(built) > 1
        assert built[-1] == text
