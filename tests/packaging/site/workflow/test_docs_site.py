from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

from tests.extension.adapter.git.pipeline.host_schema import HostSchema

Data = Dict[str, JsonValue]


class TestDocsSiteWorkflow:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[4] / ".github/workflows/docs-site.yml"
    PATHS: ClassVar[List[str]] = [
        "docs/**",
        "mkdocs.yml",
        "assets/**",
        "packaging/site/**",
        ".github/workflows/docs-site.yml",
    ]
    JOB_KEYS: ClassVar[List[str]] = ["name", "permissions", "runs-on", "steps", "timeout-minutes"]
    STEPS: ClassVar[List[Data]] = [
        {"uses": "actions/checkout@v5"},
        {"uses": "astral-sh/setup-uv@v6", "with": {"python-version": "3.11", "enable-cache": True}},
        {
            "name": "Screencast",
            "if": "inputs.video",
            "uses": "actions/download-artifact@v4",
            "with": {"name": "screencast", "path": "build/demo"},
        },
        {
            "name": "Video",
            "if": "inputs.video",
            "run": (
                "cp build/demo/hscaffold-demo.mp4 docs/demo/hscaffold-demo.mp4\n"
                "cp packaging/demo/hscaffold-demo.vtt docs/demo/hscaffold-demo.vtt\n"
            ),
        },
        {
            "name": "Build",
            "env": {"HSCAFFOLD_SITE_COPYRIGHT": "Harness-Scaffold ${{ inputs.version || 'development version' }}"},
            "run": "uv run --locked mkdocs build --strict --site-dir site",
        },
        {
            "name": "Links",
            "env": {"HSCAFFOLD_SITE_FOLDER": "site"},
            "run": "uv run --no-project python packaging/site/link.py",
        },
        {
            "name": "Upload",
            "uses": "actions/upload-artifact@v4",
            "with": {
                "name": "documentation-site",
                "path": "site",
                "if-no-files-found": "error",
                "retention-days": 7,
            },
        },
        {"name": "Pages", "if": "inputs.pages", "uses": "actions/upload-pages-artifact@v3", "with": {"path": "site"}},
    ]

    @pytest.fixture
    def text(self) -> str:
        return self.WORKFLOW.read_text(encoding="utf-8")

    @pytest.fixture
    def workflow(self, text: str) -> Data:
        data = yaml.safe_load(text)
        assert isinstance(data, dict)
        return cast(Data, data)

    @pytest.fixture
    def triggers(self, workflow: Data) -> Data:
        block = workflow.get("on", workflow.get(cast(str, True)))
        assert isinstance(block, dict)
        return cast(Data, block)

    @pytest.fixture
    def inputs(self, triggers: Data) -> Dict[str, Data]:
        return cast(Dict[str, Data], cast(Data, triggers["workflow_call"])["inputs"])

    @pytest.fixture
    def build(self, workflow: Data) -> Data:
        return cast(Data, cast(Data, workflow["jobs"])["build"])

    @pytest.fixture
    def steps(self, build: Data) -> List[Data]:
        return cast(List[Data], build["steps"])

    def test_the_workflow_is_named_documentation_site(self, workflow: Data) -> None:
        assert workflow["name"] == "Documentation site"

    def test_the_workflow_holds_only_its_name_triggers_permissions_and_jobs(self, workflow: Data) -> None:
        keys = sorted("on" if key is True else str(key) for key in workflow)
        assert keys == ["jobs", "name", "on", "permissions"]

    def test_only_a_pull_request_and_a_call_start_the_workflow(self, triggers: Data) -> None:
        assert sorted(triggers) == ["pull_request", "workflow_call"]

    def test_a_pull_request_starts_it_only_when_it_changes_the_site(self, triggers: Data) -> None:
        assert triggers["pull_request"] == {"paths": self.PATHS}

    def test_a_call_takes_only_the_pages_version_and_video_inputs(self, triggers: Data) -> None:
        assert list(cast(Data, triggers["workflow_call"])) == ["inputs"]
        assert sorted(cast(Data, cast(Data, triggers["workflow_call"])["inputs"])) == ["pages", "version", "video"]

    @pytest.mark.parametrize(
        ("name", "kind", "default"),
        [("version", "string", ""), ("pages", "boolean", False), ("video", "boolean", False)],
    )
    def test_an_input_is_optional_with_its_type_and_default(
        self, inputs: Dict[str, Data], name: str, kind: str, default: JsonValue
    ) -> None:
        declared = dict(inputs[name])
        del declared["description"]
        assert declared == {"type": kind, "required": False, "default": default}
        assert type(declared["default"]) is type(default)

    @pytest.mark.parametrize("name", ["version", "pages", "video"])
    def test_an_input_is_described_in_one_sentence(self, inputs: Dict[str, Data], name: str) -> None:
        description = str(inputs[name]["description"])
        assert re.fullmatch(r"[A-Z].*\.", description) is not None
        assert re.search(r"[.!?]\s", description) is None

    def test_the_workflow_only_reads_the_contents_at_the_top(self, workflow: Data) -> None:
        assert workflow["permissions"] == {"contents": "read"}

    def test_the_workflow_has_a_single_build_job(self, workflow: Data) -> None:
        assert list(cast(Data, workflow["jobs"])) == ["build"]

    def test_the_build_job_has_no_other_keys(self, build: Data) -> None:
        assert sorted(build) == self.JOB_KEYS

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("name", "Build"),
            ("runs-on", "ubuntu-latest"),
            ("timeout-minutes", 15),
            ("permissions", {"contents": "read"}),
        ],
    )
    def test_the_build_job_sets_its_key(self, build: Data, key: str, value: JsonValue) -> None:
        assert build[key] == value

    def test_the_build_job_has_eight_steps(self, steps: List[Data]) -> None:
        assert len(steps) == len(self.STEPS)

    @pytest.mark.parametrize(
        "position", range(8), ids=["checkout", "uv", "screencast", "video", "build", "links", "upload", "pages"]
    )
    def test_each_step_is_exactly_as_agreed(self, steps: List[Data], position: int) -> None:
        assert steps[position] == self.STEPS[position]

    def test_the_file_passes_the_github_workflow_schema(self, text: str) -> None:
        assert HostSchema("github").problems(text) == []

    def test_the_workflow_reads_no_secret(self, text: str) -> None:
        assert "secrets." not in text

    def test_no_call_inherits_every_secret(self, text: str) -> None:
        assert "secrets: inherit" not in text

    def test_no_shell_traces_its_commands(self, text: str) -> None:
        assert re.search(r"\bset\s+-[a-zA-Z]*x|\bset\s+-o\s+xtrace", text) is None
