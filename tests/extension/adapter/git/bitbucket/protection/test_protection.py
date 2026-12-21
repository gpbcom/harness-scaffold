from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.protection.protection import BitbucketProtectionReader
from hscaffold.model.extension.adapter.git.exception import (
    SEPipelineReadUnparsableError,
    SEPipelineReadUnreadableError,
)
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob

PIPELINE = "bitbucket-pipelines.yml"


class TestBitbucketProtectionReader:
    def _write(self, root: Path, text: str) -> None:
        (root / PIPELINE).write_text(text, encoding="utf-8")

    def _token(self) -> str:
        return "ATBB" + "q7Z3" * 8

    def _read(self, root: Path, text: str) -> List[PipelineJob]:
        self._write(root, text)
        return BitbucketProtectionReader().read_jobs(root, PIPELINE)

    def test_the_host_id_is_bitbucket(self) -> None:
        assert BitbucketProtectionReader.HOST_ID == "bitbucket"

    def test_the_ci_paths_are_the_pipeline_file(self) -> None:
        assert BitbucketProtectionReader.CI_PATHS == ("bitbucket-pipelines.yml",)

    def test_the_token_hint_is_the_pinned_text(self) -> None:
        assert BitbucketProtectionReader.TOKEN_HINT == "an access token with the scope repository:admin"

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ("bitbucket-pipelines.yml", True),
            ("sub/bitbucket-pipelines.yml", False),
            (".gitlab-ci.yml", False),
        ],
    )
    def test_it_claims_only_the_pipeline_file(self, path: str, expected: bool) -> None:
        assert BitbucketProtectionReader().claims(path) is expected

    def test_the_resource_names_the_branch(self) -> None:
        assert BitbucketProtectionReader().resource("main") == "bitbucket:branch-protection/main"

    def test_default_and_branch_steps_give_one_job_per_script_line(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "pipelines:\n"
            "  default:\n"
            "    - step:\n"
            "        name: Test\n"
            "        script:\n"
            "          - pytest\n"
            "          - ruff check .\n"
            "  branches:\n"
            "    main:\n"
            "      - step:\n"
            "          name: Deploy\n"
            "          script:\n"
            "            - ./deploy.sh\n",
        )
        assert jobs == [
            PipelineJob(path=PIPELINE, job="default", step="Test", command="pytest", line_start=6),
            PipelineJob(path=PIPELINE, job="default", step="Test", command="ruff check .", line_start=7),
            PipelineJob(path=PIPELINE, job="branches.main", step="Deploy", command="./deploy.sh", line_start=13),
        ]

    def test_a_parallel_step_gives_its_script_lines(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "pipelines:\n"
            "  branches:\n"
            "    main:\n"
            "      - parallel:\n"
            "          - step:\n"
            "              name: Unit\n"
            "              script:\n"
            "                - pytest tests/unit\n"
            "          - step:\n"
            "              name: Lint\n"
            "              script:\n"
            "                - ruff check .\n",
        )
        assert [(job.job, job.step, job.command, job.line_start) for job in jobs] == [
            ("branches.main", "Unit", "pytest tests/unit", 8),
            ("branches.main", "Lint", "ruff check .", 12),
        ]

    def test_a_step_without_a_name_has_no_step(self, tmp_path: Path) -> None:
        jobs = self._read(
            tmp_path,
            "pipelines:\n  default:\n    - step:\n        script:\n          - pytest\n",
        )
        assert [(job.job, job.step) for job in jobs] == [("default", None)]

    @pytest.mark.parametrize(
        ("section", "name", "expected"),
        [
            ("pull-requests", "'**'", "pull-requests.**"),
            ("tags", "v1", "tags.v1"),
            ("custom", "nightly", "custom.nightly"),
        ],
    )
    def test_each_kind_of_pipeline_has_its_dotted_job(
        self, tmp_path: Path, section: str, name: str, expected: str
    ) -> None:
        jobs = self._read(
            tmp_path,
            f"pipelines:\n  {section}:\n    {name}:\n      - step:\n          script:\n            - echo hi\n",
        )
        assert [job.job for job in jobs] == [expected]

    def test_a_token_in_a_script_line_is_masked(self, tmp_path: Path) -> None:
        token = self._token()
        jobs = self._read(
            tmp_path,
            f"pipelines:\n  default:\n    - step:\n        script:\n          - deploy --token {token}\n",
        )
        assert token not in jobs[0].command

    def test_invalid_yaml_is_unparsable_and_names_the_path_and_line(self, tmp_path: Path) -> None:
        self._write(tmp_path, "pipelines:\n  default: [unclosed\n")
        with pytest.raises(SEPipelineReadUnparsableError) as raised:
            BitbucketProtectionReader().read_jobs(tmp_path, PIPELINE)
        assert PIPELINE in raised.value.cause
        assert any(character.isdigit() for character in raised.value.cause)

    def test_a_list_at_the_top_is_unparsable(self, tmp_path: Path) -> None:
        self._write(tmp_path, "- one\n- two\n")
        with pytest.raises(SEPipelineReadUnparsableError):
            BitbucketProtectionReader().read_jobs(tmp_path, PIPELINE)

    def test_a_missing_file_is_unreadable_and_names_the_path(self, tmp_path: Path) -> None:
        with pytest.raises(SEPipelineReadUnreadableError) as raised:
            BitbucketProtectionReader().read_jobs(tmp_path, PIPELINE)
        assert PIPELINE in raised.value.cause
