from __future__ import annotations

# Standard library imports
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.rebase.run.stand_in_gh import StandInGhCli


@pytest.mark.skipif(shutil.which("bash") is None, reason="The rebase script is bash, and there is no bash here.")
class TestGitHubRebaseRun:
    REPOSITORY: ClassVar[str] = "acme/demo"
    BASE: ClassVar[str] = "develop"

    def _job(self) -> Tuple[str, Dict[str, str]]:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github", "rebase-after-merge": True, "development-branch": self.BASE},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        texts = {file.path: file.text for file in PipelineRender().render(HarnessConfig.model_validate(data))}
        job = yaml.safe_load(texts[".github/workflows/ci.yml"])["jobs"]["rebase"]
        (step,) = job["steps"]
        return step["run"], job["env"]

    def _pull(
        self, number: int, mergeable: str = "MERGEABLE", behind_by: int = 2, update_fails: bool = False
    ) -> Dict[str, JsonValue]:
        return {
            "number": number,
            "sha": f"sha{number}",
            "mergeable": mergeable,
            "behind_by": behind_by,
            "update_fails": update_fails,
        }

    def _run(
        self, folder: Path, pulls: List[Dict[str, JsonValue]]
    ) -> Tuple[subprocess.CompletedProcess[str], List[List[str]]]:
        script, job_env = self._job()
        gh = StandInGhCli(folder / "bin", pulls)
        stand_ins = {"GH_TOKEN": "stand-in", "GH_REPO": self.REPOSITORY}
        env = dict(os.environ)
        env.update({name: stand_ins[name] if "${{" in value else value for name, value in job_env.items()})
        env["PATH"] = os.pathsep.join([str(gh.folder), env["PATH"]])
        bash = str(shutil.which("bash"))
        completed = subprocess.run(
            [bash, "-e", "-c", script], cwd=folder, env=env, capture_output=True, text=True, timeout=60, check=False
        )
        return completed, gh.calls()

    def _actions(self, calls: List[List[str]], action: str) -> List[List[str]]:
        return [call for call in calls if call[:2] == ["pr", action]]

    def _update(self, number: int) -> List[str]:
        return ["pr", "update-branch", str(number), "--repo", self.REPOSITORY, "--rebase"]

    def _assert_one_conflict_comment(self, calls: List[List[str]], number: int) -> None:
        (comment,) = self._actions(calls, "comment")
        assert comment[:6] == ["pr", "comment", str(number), "--repo", self.REPOSITORY, "--body"]
        assert len(comment) == 7
        assert "conflicts with" in comment[6]
        assert self.BASE in comment[6]

    @pytest.mark.parametrize("mergeable", ["MERGEABLE", "UNKNOWN"])
    def test_two_open_pull_requests_that_are_behind_are_rebased_in_one_run(
        self, mergeable: str, tmp_path: Path
    ) -> None:
        completed, calls = self._run(tmp_path, [self._pull(7, mergeable), self._pull(8, mergeable)])

        assert completed.returncode == 0, completed.stderr
        assert len(self._actions(calls, "list")) == 1
        assert self._actions(calls, "update-branch") == [self._update(7), self._update(8)]
        assert self._actions(calls, "comment") == []

    def test_a_pull_request_that_is_up_to_date_is_skipped(self, tmp_path: Path) -> None:
        completed, calls = self._run(tmp_path, [self._pull(7, behind_by=0), self._pull(8)])

        assert completed.returncode == 0, completed.stderr
        assert self._actions(calls, "update-branch") == [self._update(8)]
        assert self._actions(calls, "comment") == []
        assert any("skipped" in line and "7" in line for line in completed.stdout.splitlines())

    def test_a_conflicting_pull_request_gets_a_comment_and_is_not_rebased(self, tmp_path: Path) -> None:
        completed, calls = self._run(tmp_path, [self._pull(7, "CONFLICTING"), self._pull(8)])

        assert completed.returncode == 0, completed.stderr
        self._assert_one_conflict_comment(calls, 7)
        assert self._actions(calls, "update-branch") == [self._update(8)]
        assert [call for call in calls if call[0] == "api" and "sha7" in call[1]] == []

    def test_a_refused_rebase_is_reported_and_the_next_pull_request_is_still_handled(self, tmp_path: Path) -> None:
        completed, calls = self._run(tmp_path, [self._pull(7, update_fails=True), self._pull(8)])

        assert completed.returncode == 0, completed.stderr
        assert self._actions(calls, "update-branch") == [self._update(7), self._update(8)]
        self._assert_one_conflict_comment(calls, 7)

    def test_the_script_holds_no_git_command_and_forces_nothing(self) -> None:
        script, _ = self._job()

        assert re.search(r"(?m)(^|[;&|(]|\b(then|do|else)\b)\s*git\s", script) is None
        assert "--force" not in script
