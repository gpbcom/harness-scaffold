from __future__ import annotations

# Standard library imports
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, Iterator, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.rebase.run.stand_in_gitlab import MergeRequestT, StandInGitLabServer

ServeT = Callable[[List[MergeRequestT]], StandInGitLabServer]


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash is not installed")
class TestGitLabRebaseRun:
    @pytest.fixture
    def serve(self) -> Iterator[ServeT]:
        started: List[StandInGitLabServer] = []

        def build(merge_requests: List[MergeRequestT]) -> StandInGitLabServer:
            server = StandInGitLabServer(merge_requests)
            server.listen()
            started.append(server)
            return server

        yield build
        for server in started:
            server.close()

    def _job(self) -> Dict[str, JsonValue]:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "gitlab", "development-branch": "develop", "rebase-after-merge": True},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        texts = {file.path: file.text for file in PipelineRender().render(HarnessConfig.model_validate(data))}
        return yaml.safe_load(texts[".gitlab-ci.yml"])["rebase"]

    def _script(self) -> str:
        script = self._job()["script"]
        assert isinstance(script, list)
        return "\n".join(str(line) for line in script)

    def _run(self, server: StandInGitLabServer, folder: Path) -> None:
        tools = folder / "bin"
        tools.mkdir()
        (tools / "python3").symlink_to(sys.executable)
        variables = self._job()["variables"]
        assert isinstance(variables, dict)
        environment = {
            **{name: str(value) for name, value in variables.items()},
            "CI_API_V4_URL": f"{server.url}/api/v4",
            "CI_PROJECT_ID": "7",
            "REBASE_TOKEN": "stand-in",
            "PATH": f"{tools}:/usr/bin:/bin",
        }
        done = subprocess.run(
            [str(shutil.which("bash")), "-e", "-c", self._script()],
            env=environment,
            cwd=folder,
            capture_output=True,
            encoding="utf-8",
            timeout=60,
            check=False,
        )
        assert done.returncode == 0, done.stdout + done.stderr

    def _writes(self, server: StandInGitLabServer) -> List[str]:
        return [f"{method} {path}" for method, path, _, _ in server.requests if method != "GET"]

    def _asked(self, server: StandInGitLabServer, iid: int) -> bool:
        wanted = f"/api/v4/projects/7/merge_requests/{iid}?include_diverged_commits_count=true"
        return any(path == wanted for _, path, _, _ in server.requests)

    def _assert_conflict_note(self, server: StandInGitLabServer, iid: int) -> None:
        path = f"/api/v4/projects/7/merge_requests/{iid}/notes"
        (body,) = [sent for method, where, _, sent in server.requests if method == "POST" and where == path]
        assert isinstance(body, dict)
        assert "conflicts with" in str(body["body"])
        assert "develop" in str(body["body"])

    def test_two_merge_requests_behind_are_rebased_in_one_run(self, serve: ServeT, tmp_path: Path) -> None:
        server = serve([{"iid": 1, "diverged_commits_count": 2}, {"iid": 2, "diverged_commits_count": 1}])

        self._run(server, tmp_path)

        assert self._writes(server) == [
            "PUT /api/v4/projects/7/merge_requests/1/rebase",
            "PUT /api/v4/projects/7/merge_requests/2/rebase",
        ]

    def test_an_up_to_date_merge_request_is_skipped(self, serve: ServeT, tmp_path: Path) -> None:
        server = serve([{"iid": 3, "diverged_commits_count": 0}])

        self._run(server, tmp_path)

        assert self._asked(server, 3)
        assert self._writes(server) == []

    def test_a_conflict_is_reported_on_the_merge_request_without_a_rebase(self, serve: ServeT, tmp_path: Path) -> None:
        server = serve([{"iid": 4, "has_conflicts": True, "diverged_commits_count": 3}])

        self._run(server, tmp_path)

        assert self._writes(server) == ["POST /api/v4/projects/7/merge_requests/4/notes"]
        self._assert_conflict_note(server, 4)

    def test_a_refused_rebase_is_reported_and_the_next_merge_request_is_handled(
        self, serve: ServeT, tmp_path: Path
    ) -> None:
        server = serve(
            [
                {"iid": 5, "diverged_commits_count": 1, "rebase_fails": True},
                {"iid": 6, "diverged_commits_count": 1},
            ]
        )

        self._run(server, tmp_path)

        assert self._writes(server) == [
            "PUT /api/v4/projects/7/merge_requests/5/rebase",
            "POST /api/v4/projects/7/merge_requests/5/notes",
            "PUT /api/v4/projects/7/merge_requests/6/rebase",
        ]
        self._assert_conflict_note(server, 5)

    def test_every_request_carries_the_token(self, serve: ServeT, tmp_path: Path) -> None:
        server = serve(
            [
                {"iid": 7, "has_conflicts": True},
                {"iid": 8, "diverged_commits_count": 1},
                {"iid": 9, "diverged_commits_count": 0},
            ]
        )

        self._run(server, tmp_path)

        assert len(server.requests) >= 6
        assert {token for _, _, token, _ in server.requests} == {"stand-in"}

    def test_the_script_never_pushes_nor_forces(self) -> None:
        script = self._script()

        assert "git push" not in script
        assert "--force" not in script
