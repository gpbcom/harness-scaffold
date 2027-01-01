from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Union

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue


class TestDemoWorkflow:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    WORKFLOW: ClassVar[Path] = ROOT / ".github" / "workflows" / "demo.yml"
    SCRIPT: ClassVar[Path] = ROOT / "packaging" / "demo" / "render.sh"
    VERSIONS: ClassVar[List[str]] = ["VHS_VERSION", "TTYD_VERSION", "FFMPEG_VERSION", "FONT_VERSION"]
    PATHS: ClassVar[List[str]] = [
        "packaging/demo/**",
        "docs/manual/**",
        "docs/demo/**",
        "assets/logo.svg",
        "assets/demo/**",
        "src/hscaffold/command/**",
        "tests/layout/documentation/demo/**",
        ".github/workflows/demo.yml",
    ]
    ARTEFACTS: ClassVar[List[str]] = ["build/demo/hscaffold-demo.mp4", "build/demo/hscaffold-demo.gif"]

    def _workflow(self) -> Dict[Union[str, bool], JsonValue]:
        with open(self.WORKFLOW, encoding="utf-8") as handle:
            workflow: Dict[Union[str, bool], JsonValue] = yaml.safe_load(handle)
        return workflow

    def _section(self, key: Union[str, bool]) -> Dict[str, JsonValue]:
        section = self._workflow()[key]
        assert isinstance(section, dict), key
        return section

    def _job(self) -> Dict[str, JsonValue]:
        job = self._section("jobs")["render"]
        assert isinstance(job, dict)
        return job

    def _steps(self) -> List[Dict[str, JsonValue]]:
        steps = self._job()["steps"]
        assert isinstance(steps, list)
        return [step for step in steps if isinstance(step, dict)]

    def _script(self) -> str:
        with open(self.SCRIPT, encoding="utf-8") as handle:
            return handle.read()

    @pytest.mark.parametrize("name", VERSIONS)
    def test_each_tool_of_the_render_is_pinned_by_version(self, name: str) -> None:
        version = self._section("env")[name]

        assert isinstance(version, str), version
        assert re.search(r"\d", version), version
        assert "latest" not in version.lower()
        assert "*" not in version

    @pytest.mark.parametrize("path", PATHS)
    def test_a_pull_request_that_changes_a_source_of_the_video_renders_it(self, path: str) -> None:
        pull_request = self._section(True)["pull_request"]

        assert isinstance(pull_request, dict)
        paths = pull_request["paths"]
        assert isinstance(paths, list)
        assert path in paths

    @pytest.mark.parametrize("trigger", ["workflow_call", "workflow_dispatch"])
    def test_the_workflow_can_be_called_and_started_by_hand(self, trigger: str) -> None:
        assert trigger in self._section(True)

    def test_the_workflow_only_reads_the_repository(self) -> None:
        assert self._section("permissions") == {"contents": "read"}

    def test_the_workflow_uses_no_secret(self) -> None:
        with open(self.WORKFLOW, encoding="utf-8") as handle:
            assert "secrets." not in handle.read()

    def test_the_one_job_renders_on_a_pinned_linux_with_a_time_limit(self) -> None:
        assert list(self._section("jobs")) == ["render"]
        assert self._job()["runs-on"] == "ubuntu-24.04"
        assert "timeout-minutes" in self._job()

    def test_a_step_runs_the_render_script_into_the_build_folder(self) -> None:
        steps = [step for step in self._steps() if "bash packaging/demo/render.sh" in str(step.get("run", ""))]

        assert steps
        job_env = self._job().get("env", {})
        step_env = steps[0].get("env", {})
        assert isinstance(job_env, dict)
        assert isinstance(step_env, dict)
        assert {**job_env, **step_env}.get("HSCAFFOLD_DEMO_RENDER") == "build/demo"

    def test_the_two_cuts_are_uploaded_as_artefacts_of_the_run(self) -> None:
        steps = [step for step in self._steps() if step.get("uses") == "actions/upload-artifact@v4"]

        assert steps
        inputs = steps[0]["with"]
        assert isinstance(inputs, dict)
        uploaded = str(inputs["path"]).split()
        assert [path for path in self.ARTEFACTS if path not in uploaded] == []
        assert inputs["if-no-files-found"] == "error"

    def test_the_render_script_is_a_strict_bash_script(self) -> None:
        script = self._script()

        assert script.splitlines()[0] == "#!/usr/bin/env bash"
        assert "set -euo pipefail" in script

    @pytest.mark.parametrize("clause", ["${HSCAFFOLD_DEMO_RENDER:-build/demo}", "--update"])
    def test_the_render_script_takes_its_folder_and_its_update_flag(self, clause: str) -> None:
        assert clause in self._script()
