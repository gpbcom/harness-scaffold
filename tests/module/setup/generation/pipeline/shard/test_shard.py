from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.setup.generation.pipeline.shard.shard import ShardJobRender


class TestShardJobRender:
    JOB: ClassVar[str] = (
        "{{ id }}:\n"
        "  name: {{ name }}\n"
        "  image: {{ image }}\n"
        "  index: {{ index }}\n"
        "  shards: {{ shards }}\n"
        "  collect: {{ collect }}\n"
        "  run: {{ run }}\n"
        "  folder: {{ folder }}\n"
        "  report: {{ report }}\n"
        "{{ steps }}\n"
    )
    CHECK: ClassVar[str] = (
        "{{ id }}:\n"
        "  name: {{ name }}\n"
        "  image: {{ image }}\n"
        "  needs: {{ needs }}\n"
        "  shards: {{ shards }}\n"
        "  collect: {{ collect }}\n"
        "  folder: {{ folder }}\n"
        "  report: {{ report }}\n"
        "{{ steps }}\n"
    )
    GATE: ClassVar[str] = " && needs.{{ check }}.result == 'success'\n"
    STEPS: ClassVar[List[str]] = ["  - set up", "  - install"]

    def _config(self, shards: Optional[int] = None) -> HarnessConfig:
        git: Dict[str, JsonValue] = {"host": "github"}
        if shards is not None:
            git["test-shards"] = shards
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": git,
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    def _step(self, name: str, arguments: Optional[List[str]] = None) -> CiStep:
        return CiStep(name=name, arguments=arguments if arguments else ["uv", "run", "pytest"])

    def _write(self, parts: Path, relative: str, text: str) -> None:
        path = parts / "shard" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _parts(self, tmp_path: Path) -> Path:
        parts = tmp_path / "parts"
        self._write(parts, "job.yml", self.JOB)
        self._write(parts, "check.yml", self.CHECK)
        self._write(parts, "runner/pytest-collect.txt", "{{ command }} --collect-only -q\n")
        self._write(parts, "runner/pytest-run.txt", "  {{ command }}\n")
        return parts

    def _job(self, index: int) -> str:
        return (
            f"python-shard-{index}:\n"
            f'  name: "Python (shard {index} of 3)"\n'
            '  image: "python:3.13"\n'
            f"  index: {index}\n"
            "  shards: 3\n"
            "  collect: \"uv run pytest -k 'a b' --collect-only -q\"\n"
            "  run: \"uv run pytest -k 'a b'\"\n"
            '  folder: "backend"\n'
            '  report: "test-shard-python"\n'
            "  - set up\n"
            "  - install"
        )

    def _jobs(self, parts: Path) -> List[str]:
        step = self._step("test", ["uv", "run", "pytest", "-k", "a b"])
        return ShardJobRender().jobs(
            self._config(3), parts, "python", "Python", "python:3.13", self.STEPS, "backend", step, "pytest"
        )

    @pytest.mark.parametrize(
        ("shards", "count", "enabled"),
        [
            pytest.param(1, 1, False, id="one"),
            pytest.param(None, 1, False, id="no-key"),
            pytest.param(3, 3, True, id="three"),
        ],
    )
    def test_the_shard_count_is_read_from_the_configuration(
        self, shards: Optional[int], count: int, enabled: bool
    ) -> None:
        config = self._config(shards)

        assert ShardJobRender().count(config) == count
        assert ShardJobRender().enabled(config) is enabled

    def test_the_test_step_is_the_step_named_test(self) -> None:
        test = self._step("test")

        assert ShardJobRender().test_step([self._step("install"), test, self._step("lint")]) == test

    def test_there_is_no_test_step_without_a_step_named_test(self) -> None:
        assert ShardJobRender().test_step([self._step("install"), self._step("lint")]) is None

    def test_the_steps_run_once_are_all_but_the_test_step(self) -> None:
        install, lint, build = self._step("install"), self._step("lint"), self._step("build")

        assert ShardJobRender().once([install, self._step("test"), lint, build]) == [install, lint, build]

    def test_only_the_install_steps_are_repeated_in_their_order(self) -> None:
        first = self._step("install", ["uv", "sync"])
        second = self._step("install", ["uv", "pip", "check"])
        steps = [first, self._step("lint"), second, self._step("test")]

        assert ShardJobRender().repeated(steps) == [first, second]

    def test_the_runner_is_the_argument_that_has_both_runner_parts(self, tmp_path: Path) -> None:
        steps = [self._step("install"), self._step("test")]

        assert ShardJobRender().runner(self._parts(tmp_path), steps) == "pytest"

    @pytest.mark.parametrize("present", ["collect", "run"])
    def test_there_is_no_runner_when_one_runner_part_is_missing(self, tmp_path: Path, present: str) -> None:
        self._write(tmp_path, f"runner/pytest-{present}.txt", "{{ command }}\n")

        assert ShardJobRender().runner(tmp_path, [self._step("test")]) is None

    def test_there_is_no_runner_without_a_test_step(self, tmp_path: Path) -> None:
        assert ShardJobRender().runner(self._parts(tmp_path), [self._step("install")]) is None

    def test_there_is_no_runner_for_a_command_that_runs_no_known_one(self, tmp_path: Path) -> None:
        steps = [self._step("test", ["make", "test"])]

        assert ShardJobRender().runner(self._parts(tmp_path), steps) is None

    @pytest.mark.parametrize(
        "argument",
        [pytest.param("tools/wrapper", id="slash"), pytest.param("WRAPPER", id="upper-case")],
    )
    def test_an_argument_that_is_no_runner_name_is_skipped(self, tmp_path: Path, argument: str) -> None:
        parts = self._parts(tmp_path)
        self._write(parts, f"runner/{argument}-collect.txt", "{{ command }}\n")
        self._write(parts, f"runner/{argument}-run.txt", "{{ command }}\n")
        steps = [self._step("test", [argument, "pytest"])]

        assert ShardJobRender().runner(parts, steps) == "pytest"

    def test_the_job_ids_are_numbered_from_one(self) -> None:
        ids = ShardJobRender().job_ids(self._config(3), "python")

        assert ids == ["python-shard-1", "python-shard-2", "python-shard-3"]

    def test_the_check_id_and_the_report_name_follow_the_job_id(self) -> None:
        assert ShardJobRender().check_id("python") == "python-shards"
        assert ShardJobRender().report("python") == "test-shard-python"

    def test_the_job_part_is_filled_once_per_shard(self, tmp_path: Path) -> None:
        assert self._jobs(self._parts(tmp_path)) == [self._job(1), self._job(2), self._job(3)]

    def test_a_group_part_gathers_the_shard_jobs_into_one_text(self, tmp_path: Path) -> None:
        parts = self._parts(tmp_path)
        self._write(parts, "group.yml", "parallel:\n{{ jobs }}\n")
        shards = "\n".join([self._job(1), self._job(2), self._job(3)])

        assert self._jobs(parts) == [f"parallel:\n{shards}"]

    def test_the_check_part_is_filled_with_the_shard_jobs_it_needs(self, tmp_path: Path) -> None:
        step = self._step("test")

        text = ShardJobRender().check(
            self._config(3), self._parts(tmp_path), "python", "Python", "", self.STEPS, ".", step, "pytest"
        )

        assert text == (
            "python-shards:\n"
            '  name: "Python shards"\n'
            '  image: ""\n'
            '  needs: ["python-shard-1", "python-shard-2", "python-shard-3"]\n'
            "  shards: 3\n"
            '  collect: "uv run pytest --collect-only -q"\n'
            '  folder: "."\n'
            '  report: "test-shard-python"\n'
            "  - set up\n"
            "  - install"
        )

    def test_the_gate_is_filled_once_per_check(self, tmp_path: Path) -> None:
        self._write(tmp_path, "gate.txt", self.GATE)

        gate = ShardJobRender().gate(self._config(3), tmp_path, ["python-shards", "typescript-shards"])

        assert gate == (" && needs.python-shards.result == 'success' && needs.typescript-shards.result == 'success'")

    @pytest.mark.parametrize(
        ("shards", "checks", "has_part"),
        [
            pytest.param(1, ["python-shards"], True, id="one-shard"),
            pytest.param(3, [], True, id="no-checks"),
            pytest.param(3, ["python-shards"], False, id="no-gate-part"),
        ],
    )
    def test_the_gate_is_empty_when_there_is_nothing_to_wait_for(
        self, tmp_path: Path, shards: int, checks: List[str], has_part: bool
    ) -> None:
        if has_part:
            self._write(tmp_path, "gate.txt", self.GATE)

        assert ShardJobRender().gate(self._config(shards), tmp_path, checks) == ""

    def test_a_lack_names_the_pack_and_the_host_and_is_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.WARNING):
            lack = ShardJobRender().lack("GitHub", "Python")

        assert lack == Degradation(
            operation="test-shards",
            reason="The language pack Python cannot split its tests on GitHub.",
            instead="Its test step runs in one job.",
            off=False,
        )
        assert any(record.levelno == logging.WARNING for record in caplog.records)
