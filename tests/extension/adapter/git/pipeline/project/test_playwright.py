from __future__ import annotations

# Standard library imports
import shlex
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.git.pipeline.exception import SEPipelineConfigNoPlaywright
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender

HOSTS = [
    pytest.param("github", id="github"),
    pytest.param("gitlab", id="gitlab"),
    pytest.param("bitbucket", id="bitbucket"),
]
PATHS = ["frontend/web/**", "api/openapi.json", "compose.e2e.yaml"]
COMMAND = "pnpm --filter ./frontend/web exec playwright test"


def config_of(host: str, pipeline: Dict[str, JsonValue]) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python", "typescript"],
        "git": {"host": host, "pipeline": pipeline},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def full_pipeline() -> Dict[str, JsonValue]:
    return {
        "front-ends": ["frontend/web"],
        "api-documents": [{"path": "api/openapi.json", "export-command": "uv run python -m api.export"}],
        "stack-files": ["compose.e2e.yaml"],
        "playwright-command": COMMAND,
    }


def rendered(host: str, pipeline: Dict[str, JsonValue]) -> str:
    (text,) = [file.text for file in PipelineRender().render(config_of(host, pipeline))]
    return text


def find_steps(node: JsonValue, found: List[Dict[str, JsonValue]]) -> None:
    if isinstance(node, dict):
        if "script" in node and "name" in node and not any(node is step for step in found):
            found.append(node)
        for child in node.values():
            find_steps(child, found)
    elif isinstance(node, list):
        for child in node:
            find_steps(child, found)


def bitbucket_step(document: JsonValue) -> Dict[str, JsonValue]:
    steps: List[Dict[str, JsonValue]] = []
    find_steps(document, steps)
    named = [step for step in steps if "playwright" in str(step["name"]).lower()]
    assert len(named) == 1
    return named[0]


def include_paths(step: Dict[str, JsonValue]) -> List[str]:
    condition = step["condition"]
    assert isinstance(condition, dict)
    changesets = condition["changesets"]
    assert isinstance(changesets, dict)
    paths = changesets["includePaths"]
    assert isinstance(paths, list)
    assert all(isinstance(path, str) for path in paths)
    return [str(path) for path in paths]


class TestPlaywrightJob:
    def test_the_gitlab_job_runs_only_when_a_watched_path_changes(self) -> None:
        document = yaml.safe_load(rendered("gitlab", full_pipeline()))

        rules = document["playwright"]["rules"]

        assert [path for rule in rules for path in rule["changes"]] == PATHS

    def test_the_bitbucket_step_runs_only_when_a_watched_path_changes(self) -> None:
        document = yaml.safe_load(rendered("bitbucket", full_pipeline()))

        step = bitbucket_step(document)

        assert include_paths(step) == PATHS

    def test_the_github_job_waits_for_a_changes_job_and_reads_its_output(self) -> None:
        jobs = yaml.safe_load(rendered("github", full_pipeline()))["jobs"]

        script = str(jobs["changes"])
        needs = jobs["playwright"]["needs"]

        for path in PATHS:
            assert path in script
        assert "changes" in ([needs] if isinstance(needs, str) else needs)
        assert "changes" in jobs["playwright"]["if"]
        assert "outputs" in jobs["playwright"]["if"]

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_playwright_command_is_in_the_job(self, host: str) -> None:
        text = rendered(host, full_pipeline())

        assert COMMAND in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_no_path_outside_the_three_is_watched(self, host: str) -> None:
        text = rendered(host, full_pipeline())
        document = yaml.safe_load(text)
        watched: List[str] = []
        if host == "gitlab":
            watched = [path for rule in document["playwright"]["rules"] for path in rule["changes"]]
        elif host == "bitbucket":
            watched = include_paths(bitbucket_step(document))
        else:
            words = shlex.split(str(document["jobs"]["changes"]).replace("\\n", " ").replace("'", " "), posix=True)
            watched = [word.strip(',;:{}[]()"') for word in words if "**" in word]
            assert all(word in PATHS for word in watched)
            assert text.count("frontend/web/**") >= 1
            return

        assert watched == PATHS

    @pytest.mark.parametrize("host", HOSTS)
    def test_without_front_ends_there_is_no_playwright_job(self, host: str) -> None:
        pipeline = full_pipeline()
        del pipeline["front-ends"]
        del pipeline["playwright-command"]

        document = yaml.safe_load(rendered(host, pipeline))

        if host == "gitlab":
            assert "playwright" not in document
        elif host == "github":
            assert "playwright" not in document["jobs"]
            assert "changes" not in document["jobs"]
        else:
            steps: List[Dict[str, JsonValue]] = []
            find_steps(document, steps)
            assert [step for step in steps if "playwright" in str(step["name"]).lower()] == []

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("missing", ["front-ends", "playwright-command"])
    def test_one_of_front_ends_and_playwright_command_without_the_other_is_refused(
        self, host: str, missing: str
    ) -> None:
        pipeline = full_pipeline()
        del pipeline[missing]

        with pytest.raises(SEPipelineConfigNoPlaywright):
            config_of(host, pipeline)
