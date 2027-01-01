from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.gitlab.protection.protection import GitLabProtectionReader
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.done.pack.pack import DonePack
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.ticket.push.pipeline.pipeline import MergePipeline

HOSTS = ["github", "gitlab", "bitbucket"]
PYTHON_TEST = ["uv", "run", "pytest"]
VUE_TEST = ["pnpm", "run", "test"]


def a_config(host: str) -> HarnessConfig:
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": host},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
    )


def a_pack(pack: str, arguments: List[str], name: str = "test") -> DonePack:
    step = DoneStep.model_validate({"pack": pack, "command": {"name": name, "arguments": arguments}})
    return DonePack(pack=pack, steps=[step])


def ci_path(host: str) -> str:
    paths = {"github": ".github/workflows/ci.yml", "gitlab": ".gitlab-ci.yml", "bitbucket": "bitbucket-pipelines.yml"}
    return paths[host]


def ci_text(host: str, commands: List[str]) -> str:
    if host == "github":
        steps = "".join(f"      - run: {command}\n" for command in commands)
        return f"on: pull_request\njobs:\n  check:\n    runs-on: ubuntu-latest\n    steps:\n{steps}"
    if host == "gitlab":
        lines = "".join(f"    - {command}\n" for command in commands)
        return f"check:\n  script:\n{lines}"
    lines = "".join(f"          - {command}\n" for command in commands)
    return f"pipelines:\n  default:\n    - step:\n        script:\n{lines}"


def write(tree: Path, path: str, text: str) -> None:
    target = tree / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def write_ci(tree: Path, host: str, commands: List[str]) -> None:
    write(tree, ci_path(host), ci_text(host, commands))


class TestMergePipeline:
    def test_the_step_that_runs_the_suite_is_named_test(self) -> None:
        assert MergePipeline.TEST == "test"

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_ci_job_running_the_test_command_covers_the_merge(self, tmp_path: Path, host: str) -> None:
        write_ci(tmp_path, host, ["uv sync", "uv run pytest -n 2"])

        assert MergePipeline().covers(a_config(host), tmp_path, [a_pack("python", PYTHON_TEST)]) is True

    def test_a_github_workflow_with_the_yaml_extension_is_read(self, tmp_path: Path) -> None:
        write(tmp_path, ".github/workflows/checks.yaml", ci_text("github", ["uv run pytest"]))

        assert MergePipeline().covers(a_config("github"), tmp_path, [a_pack("python", PYTHON_TEST)]) is True

    def test_a_plain_host_covers_nothing(self, tmp_path: Path) -> None:
        for host in HOSTS:
            write_ci(tmp_path, host, ["uv run pytest"])

        assert MergePipeline().covers(a_config("plain"), tmp_path, [a_pack("python", PYTHON_TEST)]) is False

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_tree_without_a_ci_file_covers_nothing(self, tmp_path: Path, host: str) -> None:
        assert MergePipeline().covers(a_config(host), tmp_path, [a_pack("python", PYTHON_TEST)]) is False

    def test_a_ci_file_of_another_host_covers_nothing(self, tmp_path: Path) -> None:
        write_ci(tmp_path, "gitlab", ["uv run pytest"])

        assert MergePipeline().covers(a_config("github"), tmp_path, [a_pack("python", PYTHON_TEST)]) is False

    def test_a_folder_with_the_name_of_a_ci_file_is_not_a_ci_file(self, tmp_path: Path) -> None:
        (tmp_path / ".gitlab-ci.yml").mkdir()

        assert MergePipeline().covers(a_config("gitlab"), tmp_path, []) is False

    def test_a_host_without_a_reader_covers_nothing(self, tmp_path: Path) -> None:
        write_ci(tmp_path, "github", ["uv run pytest"])
        pipeline = MergePipeline(readers=[GitLabProtectionReader()])

        assert pipeline.covers(a_config("github"), tmp_path, [a_pack("python", PYTHON_TEST)]) is False

    def test_a_host_that_cannot_give_its_pipeline_files_covers_nothing(self, tmp_path: Path) -> None:
        write_ci(tmp_path, "github", ["uv run pytest"])
        host = PlainGitAdapter(GitConfig.model_validate({"host": "plain"}), root=tmp_path)
        pipeline = MergePipeline(host=host)

        assert pipeline.covers(a_config("github"), tmp_path, [a_pack("python", PYTHON_TEST)]) is False

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_ci_file_with_no_job_running_the_test_command_covers_nothing(self, tmp_path: Path, host: str) -> None:
        write_ci(tmp_path, host, ["uv run ruff check"])

        assert MergePipeline().covers(a_config(host), tmp_path, [a_pack("python", PYTHON_TEST)]) is False

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("text", ["", "jobs: [unclosed\n", "- just\n- a list\n"])
    def test_an_empty_or_unparsable_ci_file_covers_nothing(self, tmp_path: Path, host: str, text: str) -> None:
        write(tmp_path, ci_path(host), text)

        assert MergePipeline().covers(a_config(host), tmp_path, []) is False
        assert MergePipeline().covers(a_config(host), tmp_path, [a_pack("python", PYTHON_TEST)]) is False

    def test_an_unreadable_ci_file_covers_nothing(self, tmp_path: Path) -> None:
        (tmp_path / ".gitlab-ci.yml").write_bytes(b"\xff\xfe\x00")

        assert MergePipeline().covers(a_config("gitlab"), tmp_path, []) is False

    def test_one_broken_workflow_among_good_ones_covers_nothing(self, tmp_path: Path) -> None:
        write_ci(tmp_path, "github", ["uv run pytest"])
        write(tmp_path, ".github/workflows/release.yml", "jobs: [unclosed\n")

        assert MergePipeline().covers(a_config("github"), tmp_path, [a_pack("python", PYTHON_TEST)]) is False

    def test_a_broken_ci_file_is_reported_as_a_warning(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        write(tmp_path, ".gitlab-ci.yml", "check: [unclosed\n")
        name = MergePipeline.__module__
        caplog.set_level(logging.DEBUG, logger=name)

        MergePipeline().covers(a_config("gitlab"), tmp_path, [])

        records = [record for record in caplog.records if record.name == name and record.levelno >= logging.WARNING]
        assert [record.levelno for record in records] == [logging.WARNING]

    @pytest.mark.parametrize("host", HOSTS)
    def test_two_packs_with_only_one_covered_cover_nothing(self, tmp_path: Path, host: str) -> None:
        write_ci(tmp_path, host, ["uv run pytest"])
        selected = [a_pack("python", PYTHON_TEST), a_pack("vue", VUE_TEST)]

        assert MergePipeline().covers(a_config(host), tmp_path, selected) is False

    @pytest.mark.parametrize("host", HOSTS)
    def test_two_packs_whose_test_commands_both_run_are_covered(self, tmp_path: Path, host: str) -> None:
        write_ci(tmp_path, host, ["uv run pytest", "pnpm run test"])
        selected = [a_pack("python", PYTHON_TEST), a_pack("vue", VUE_TEST)]

        assert MergePipeline().covers(a_config(host), tmp_path, selected) is True

    def test_the_packs_may_be_covered_by_different_workflows(self, tmp_path: Path) -> None:
        write_ci(tmp_path, "github", ["uv run pytest"])
        write(tmp_path, ".github/workflows/front.yml", ci_text("github", ["pnpm run test"]))
        selected = [a_pack("python", PYTHON_TEST), a_pack("vue", VUE_TEST)]

        assert MergePipeline().covers(a_config("github"), tmp_path, selected) is True

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_selection_without_a_test_step_is_covered_once_a_ci_file_exists(self, tmp_path: Path, host: str) -> None:
        write_ci(tmp_path, host, ["echo nothing"])
        selected = [a_pack("python", ["uv", "run", "ruff", "check"], name="lint")]

        assert MergePipeline().covers(a_config(host), tmp_path, selected) is True
