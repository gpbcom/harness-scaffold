from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.gitlab.protection.protection import GitLabProtectionReader
from hscaffold.model.extension.adapter.git.exception import (
    SEPipelineReadUnparsableError,
    SEPipelineReadUnreadableError,
)
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob

PIPELINE = ".gitlab-ci.yml"


class TestGitLabProtectionReader:
    def _write(self, root: Path, text: str) -> None:
        (root / PIPELINE).write_text(text, encoding="utf-8")

    def _token(self) -> str:
        return "glpat-" + "x9Y8" * 5

    def _read(self, root: Path, text: str) -> List[PipelineJob]:
        self._write(root, text)
        return GitLabProtectionReader().read_jobs(root, PIPELINE)

    def test_the_host_id_is_gitlab(self) -> None:
        assert GitLabProtectionReader.HOST_ID == "gitlab"

    def test_the_ci_paths_are_the_pipeline_file(self) -> None:
        assert GitLabProtectionReader.CI_PATHS == (".gitlab-ci.yml",)

    def test_the_token_hint_is_the_pinned_text(self) -> None:
        assert GitLabProtectionReader.TOKEN_HINT == "a token with the scope api and the Maintainer role on the project"

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            (".gitlab-ci.yml", True),
            ("sub/.gitlab-ci.yml", False),
            (".github/workflows/ci.yml", False),
            (".gitlab-ci.yaml", False),
        ],
    )
    def test_it_claims_only_the_pipeline_file(self, path: str, expected: bool) -> None:
        assert GitLabProtectionReader().claims(path) is expected

    def test_the_resource_names_the_branch(self) -> None:
        assert GitLabProtectionReader().resource("main") == "gitlab:branch-protection/main"

    def test_a_lint_job_gives_one_job_per_script_line_and_skips_the_rest(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "stages:\n"
            "  - test\n"
            "variables:\n"
            "  LEVEL: strict\n"
            ".template:\n"
            "  script:\n"
            "    - echo hidden\n"
            "lint:\n"
            "  stage: test\n"
            "  script:\n"
            "    - ruff check .\n"
            "    - ruff format --check .\n",
        )
        assert jobs == [
            PipelineJob(path=PIPELINE, job="lint", command="ruff check .", line_start=11),
            PipelineJob(path=PIPELINE, job="lint", command="ruff format --check .", line_start=12),
        ]

    @pytest.mark.parametrize("key", ["default", "include", "stages", "variables", "workflow", "image", "cache"])
    def test_a_reserved_key_is_never_a_job(self, tmp_path: Path, key: str) -> None:
        jobs = self._read(tmp_path, f"{key}:\n  script:\n    - echo reserved\n")
        assert jobs == []

    def test_a_job_without_a_script_gives_nothing(self, tmp_path: Path) -> None:
        jobs = self._read(tmp_path, "trigger-child:\n  trigger: other/project\n")
        assert jobs == []

    def test_jobs_come_in_the_order_of_the_file(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "zeta:\n  script:\n    - one\nalpha:\n  script:\n    - two\n",
        )
        assert [job.job for job in jobs] == ["zeta", "alpha"]

    @pytest.mark.parametrize("level", ["global", "job"])
    def test_a_token_in_the_variables_is_masked(self, tmp_path: Path, level: str) -> None:
        token = self._token()
        global_variables = f"variables:\n  DEPLOY_TOKEN: {token}\n" if level == "global" else ""
        job_variables = f"  variables:\n    DEPLOY_TOKEN: {token}\n" if level == "job" else ""
        jobs = self._read(
            tmp_path,
            f"{global_variables}deploy:\n{job_variables}  script:\n    - deploy --token {token}\n",
        )
        assert jobs[0].command == "deploy --token ${DEPLOY_TOKEN}"

    def test_no_job_holds_the_token(self, tmp_path: Path) -> None:
        token = self._token()
        jobs = self._read(
            tmp_path,
            f"variables:\n  DEPLOY_TOKEN: {token}\ndeploy:\n  script:\n    - deploy {token}\n",
        )
        assert all(token not in job.command for job in jobs)

    def test_invalid_yaml_is_unparsable_and_names_the_path_and_line(self, tmp_path: Path) -> None:
        self._write(tmp_path, "lint:\n  script: [unclosed\n")
        with pytest.raises(SEPipelineReadUnparsableError) as raised:
            GitLabProtectionReader().read_jobs(tmp_path, PIPELINE)
        assert PIPELINE in raised.value.cause
        assert any(character.isdigit() for character in raised.value.cause)

    def test_a_list_at_the_top_is_unparsable(self, tmp_path: Path) -> None:
        self._write(tmp_path, "- one\n- two\n")
        with pytest.raises(SEPipelineReadUnparsableError):
            GitLabProtectionReader().read_jobs(tmp_path, PIPELINE)

    def test_a_missing_file_is_unreadable_and_names_the_path(self, tmp_path: Path) -> None:
        with pytest.raises(SEPipelineReadUnreadableError) as raised:
            GitLabProtectionReader().read_jobs(tmp_path, PIPELINE)
        assert PIPELINE in raised.value.cause
