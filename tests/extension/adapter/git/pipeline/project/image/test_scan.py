from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.git.pipeline.exception import SEPipelineConfigNoImage
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.project.project import ProjectJobRender
from hscaffold.module.setup.generation.pipeline.render import PipelineRender

HOSTS = [
    pytest.param("github", id="github"),
    pytest.param("gitlab", id="gitlab"),
    pytest.param("bitbucket", id="bitbucket"),
]
SCAN_COMMAND = "trivy image --exit-code 1 $IMAGE"
IMAGES: List[JsonValue] = [
    {"name": "registry.example/api", "file": "docker/api.Dockerfile", "context": "backend"},
    {"name": "registry.example/web"},
]


def config_of(host: str, pipeline: Dict[str, JsonValue]) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": host, "pipeline": pipeline},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def render_text(host: str, pipeline: Dict[str, JsonValue]) -> str:
    (text,) = [file.text for file in PipelineRender().render(config_of(host, pipeline))]
    return text


class TestImageScan:
    @pytest.mark.parametrize("host", HOSTS)
    def test_a_scan_job_exists_when_images_and_a_scan_command_are_set(self, host: str) -> None:
        text = render_text(host, {"images": IMAGES, "scan-command": SCAN_COMMAND})

        assert ProjectJobRender.SCAN_JOB in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_each_image_is_built_afresh_without_cache(self, host: str) -> None:
        text = render_text(host, {"images": IMAGES, "scan-command": SCAN_COMMAND})

        assert text.count("docker build --pull --no-cache") == 2

    @pytest.mark.parametrize("host", HOSTS)
    def test_each_image_is_tagged_scan(self, host: str) -> None:
        text = render_text(host, {"images": IMAGES, "scan-command": SCAN_COMMAND})

        assert "registry.example/api:scan" in text
        assert "registry.example/web:scan" in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_image_variable_is_set_to_the_scan_reference(self, host: str) -> None:
        text = render_text(host, {"images": IMAGES, "scan-command": SCAN_COMMAND})

        assert "IMAGE=" in text
        assert text.count("registry.example/api:scan") >= 2
        assert text.count("registry.example/web:scan") >= 2

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_scan_command_runs_after_the_build(self, host: str) -> None:
        text = render_text(host, {"images": IMAGES, "scan-command": SCAN_COMMAND})
        scan_job = text[text.index(ProjectJobRender.SCAN_JOB) :]

        assert scan_job.index("docker build --pull --no-cache") < scan_job.index(SCAN_COMMAND)

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_image_dockerfile_and_context_are_used(self, host: str) -> None:
        text = render_text(host, {"images": IMAGES, "scan-command": SCAN_COMMAND})

        assert "docker/api.Dockerfile" in text
        assert "backend" in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_images_without_a_scan_command_have_no_scan_job(self, host: str) -> None:
        text = render_text(host, {"images": IMAGES})

        assert ProjectJobRender.SCAN_JOB not in text
        assert "--no-cache" not in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_scan_command_without_an_image_is_refused(self, host: str) -> None:
        with pytest.raises(SEPipelineConfigNoImage):
            config_of(host, {"scan-command": SCAN_COMMAND})
