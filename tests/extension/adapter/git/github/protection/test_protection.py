from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.github.protection.protection import GitHubProtectionReader
from hscaffold.model.extension.adapter.git.exception import (
    SEPipelineReadUnparsableError,
    SEPipelineReadUnreadableError,
)
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob

WORKFLOW = ".github/workflows/ci.yml"


class TestGitHubProtectionReader:
    def _write(self, root: Path, text: str, path: str = WORKFLOW) -> None:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def _token(self) -> str:
        return "ghp_" + "a1B2" * 9

    def _read(self, root: Path, text: str) -> List[PipelineJob]:
        self._write(root, text)
        return GitHubProtectionReader().read_jobs(root, WORKFLOW)

    def test_the_host_id_is_github(self) -> None:
        assert GitHubProtectionReader.HOST_ID == "github"

    def test_the_ci_paths_are_the_workflow_files(self) -> None:
        assert GitHubProtectionReader.CI_PATHS == (".github/workflows/*.yml", ".github/workflows/*.yaml")

    def test_the_token_hint_is_the_pinned_text(self) -> None:
        assert GitHubProtectionReader.TOKEN_HINT == (
            "a classic token with the scope repo, or a fine-grained token with the permissions "
            "Administration: read and Metadata: read"
        )

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            (".github/workflows/ci.yml", True),
            (".github/workflows/release.yaml", True),
            (".github/workflows/nested/ci.yml", True),
            (".gitlab-ci.yml", False),
            ("docs/.github/workflows/ci.yml", False),
            (".github/workflows/readme.md", False),
        ],
    )
    def test_it_claims_only_the_workflow_files(self, path: str, expected: bool) -> None:
        assert GitHubProtectionReader().claims(path) is expected

    def test_the_resource_names_the_branch(self) -> None:
        assert GitHubProtectionReader().resource("main") == "github:branch-protection/main"

    def test_a_lint_job_gives_one_job_per_run_step(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "name: ci\n"
            "on: push\n"
            "jobs:\n"
            "  lint:\n"
            "    runs-on: ubuntu-latest\n"
            "    steps:\n"
            "      - uses: actions/checkout@v4\n"
            "      - name: Lint\n"
            "        run: ruff check .\n",
        )
        assert jobs == [
            PipelineJob(path=WORKFLOW, job="lint", step="Lint", command="ruff check .", line_start=9),
        ]

    def test_a_step_without_a_name_has_no_step(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "jobs:\n  lint:\n    steps:\n      - run: ruff check .\n",
        )
        assert [(job.job, job.step, job.line_start) for job in jobs] == [("lint", None, 4)]

    def test_a_multi_line_run_gives_its_first_and_last_lines(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "jobs:\n"
            "  build:\n"
            "    steps:\n"
            "      - name: Build\n"
            "        run: |\n"
            "          make deps\n"
            "          make build\n",
        )
        assert (jobs[0].command, jobs[0].line_start, jobs[0].line_end) == ("make deps\nmake build", 6, 7)

    def test_a_single_line_run_has_no_last_line(self, tmp_path: Path) -> None:
        jobs = self._read(tmp_path, "jobs:\n  lint:\n    steps:\n      - run: ruff check .\n")
        assert jobs[0].line_end is None

    def test_jobs_come_in_the_order_of_the_file(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "jobs:\n"
            "  zeta:\n"
            "    steps:\n"
            "      - run: one\n"
            "  alpha:\n"
            "    steps:\n"
            "      - run: two\n"
            "      - run: three\n",
        )
        assert [(job.job, job.command) for job in jobs] == [("zeta", "one"), ("alpha", "two"), ("alpha", "three")]

    def test_a_local_action_step_gives_a_call(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "jobs:\n  lint:\n    steps:\n      - uses: ./.github/actions/check\n",
        )
        assert (jobs[0].job, jobs[0].step, jobs[0].command, jobs[0].calls) == (
            "lint",
            None,
            "./.github/actions/check",
            ".github/actions/check",
        )

    def test_a_local_reusable_workflow_job_gives_a_call(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "jobs:\n  reuse:\n    uses: ./.github/workflows/reusable.yml\n",
        )
        assert (jobs[0].job, jobs[0].step, jobs[0].command, jobs[0].calls) == (
            "reuse",
            None,
            "./.github/workflows/reusable.yml",
            ".github/workflows/reusable.yml",
        )

    def test_a_remote_action_gives_nothing(self, tmp_path: Path) -> None:
        jobs = self._read(tmp_path, "jobs:\n  lint:\n    steps:\n      - uses: actions/checkout@v4\n")
        assert jobs == []

    @pytest.mark.parametrize("level", ["workflow", "job", "step"])
    def test_a_token_in_the_environment_is_masked_at_every_level(self, tmp_path: Path, level: str) -> None:
        token = self._token()
        env = f"GH_TOKEN: {token}"
        workflow_env = f"env:\n  {env}\n" if level == "workflow" else ""
        job_env = f"    env:\n      {env}\n" if level == "job" else ""
        step_env = f"        env:\n          {env}\n" if level == "step" else ""
        jobs = self._read(
            tmp_path,
            f"{workflow_env}jobs:\n  deploy:\n{job_env}    steps:\n      - run: deploy --token {token}\n{step_env}",
        )
        assert jobs[0].command == "deploy --token ${GH_TOKEN}"

    def test_no_job_holds_the_token(self, tmp_path: Path) -> None:
        token = self._token()
        jobs = self._read(
            tmp_path,
            f"env:\n  GH_TOKEN: {token}\njobs:\n  deploy:\n    steps:\n      - run: deploy {token}\n",
        )
        assert all(token not in job.command for job in jobs)

    def test_invalid_yaml_is_unparsable_and_names_the_path_and_line(self, tmp_path: Path) -> None:
        self._write(tmp_path, "jobs:\n  lint:\n    steps: [unclosed\n")
        with pytest.raises(SEPipelineReadUnparsableError) as raised:
            GitHubProtectionReader().read_jobs(tmp_path, WORKFLOW)
        assert WORKFLOW in raised.value.cause
        assert any(character.isdigit() for character in raised.value.cause)

    def test_a_list_at_the_top_is_unparsable(self, tmp_path: Path) -> None:
        self._write(tmp_path, "- one\n- two\n")
        with pytest.raises(SEPipelineReadUnparsableError):
            GitHubProtectionReader().read_jobs(tmp_path, WORKFLOW)

    def test_a_missing_file_is_unreadable_and_names_the_path(self, tmp_path: Path) -> None:
        with pytest.raises(SEPipelineReadUnreadableError) as raised:
            GitHubProtectionReader().read_jobs(tmp_path, WORKFLOW)
        assert WORKFLOW in raised.value.cause
