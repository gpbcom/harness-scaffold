from __future__ import annotations

# Standard library imports
import re
import shlex
from typing import Dict, List, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.pipeline.render import PipelineRender

HOSTS = ["github", "gitlab", "bitbucket"]


def config_of(host: str, languages: List[str], shards: Optional[int] = None) -> HarnessConfig:
    git: Dict[str, JsonValue] = {"host": host}
    if shards is not None:
        git["test-shards"] = shards
    entries: List[JsonValue] = list(languages)
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": entries,
        "git": git,
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


class TestShardedJobs:
    def _document(self, config: HarnessConfig) -> Dict[str, JsonValue]:
        (file,) = PipelineRender().render(config)
        return yaml.safe_load(file.text)

    def _mapping(self, node: JsonValue) -> Dict[str, JsonValue]:
        assert isinstance(node, dict)
        return node

    def _sequence(self, node: JsonValue) -> List[JsonValue]:
        assert isinstance(node, list)
        return node

    def _strings(self, node: JsonValue) -> List[str]:
        if isinstance(node, str):
            return [node]
        children: List[JsonValue] = []
        if isinstance(node, dict):
            children = list(node.values())
        elif isinstance(node, list):
            children = node
        return [text for child in children for text in self._strings(child)]

    def _times(self, node: JsonValue, command: str) -> int:
        return sum(text.count(command) for text in self._strings(node))

    def _commands(self, config: HarnessConfig, pack_id: str) -> Dict[str, str]:
        (pack,) = [pack for pack in PackSet().packs(config) if pack.describe().id == pack_id]
        return {step.name: shlex.join(step.arguments) for step in pack.ci_steps(config)}

    def _items(self, document: Dict[str, JsonValue]) -> List[JsonValue]:
        pipelines = self._mapping(document["pipelines"])
        return self._sequence(self._mapping(pipelines["pull-requests"])["**"])

    def _block(self, item: JsonValue) -> List[JsonValue]:
        block = self._mapping(item)["parallel"]
        return self._sequence(block["steps"] if isinstance(block, dict) else block)

    def _jobs(self, host: str, config: HarnessConfig) -> Dict[str, JsonValue]:
        """Give the jobs of the pull request pipeline by id, in order.

        A Bitbucket step has no id, so a pack's step is known by its name.
        """
        document = self._document(config)
        if host == "github":
            return self._mapping(document["jobs"])
        if host == "gitlab":
            return {key: body for key, body in document.items() if key not in ("workflow", "stages")}
        names: Dict[str, str] = {}
        for pack in PackSet().packs(config):
            identity = pack.describe()
            names[identity.name] = identity.id
            names[f"{identity.name} shards"] = f"{identity.id}-shards"
            for index in range(1, 10):
                for count in range(1, 10):
                    names[f"{identity.name} (shard {index} of {count})"] = f"{identity.id}-shard-{index}"
        jobs: Dict[str, JsonValue] = {}
        for item in self._items(document):
            entries = self._block(item) if "parallel" in self._mapping(item) else [item]
            for entry in entries:
                step = self._mapping(self._mapping(entry)["step"])
                name = str(step["name"])
                jobs[names.get(name, name)] = step
        return jobs

    def _variable(self, node: JsonValue, name: str) -> List[str]:
        """Give the values a job gives a variable, as a mapping key or as a shell assignment."""
        found: List[str] = []
        if isinstance(node, dict):
            for key, child in node.items():
                found.extend([str(child)] if key == name else self._variable(child, name))
        elif isinstance(node, list):
            for child in node:
                found.extend(self._variable(child, name))
        elif isinstance(node, str):
            pattern = rf"\b{name}=(?:\"\$\(cat <<'VALUE'\s+|[\"']?)(\d+)"
            found.extend(re.findall(pattern, node))
        return found

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("shards", [2, 3, 4])
    def test_the_test_step_runs_in_as_many_jobs_as_the_key_says_then_one_check(self, host: str, shards: int) -> None:
        jobs = self._jobs(host, config_of(host, ["python"], shards))

        ids = list(jobs)
        expected = [f"python-shard-{index}" for index in range(1, shards + 1)] + ["python-shards"]
        start = ids.index("python") + 1
        assert ids[start : start + len(expected)] == expected
        assert [job_id for job_id in ids if job_id.startswith("python-")] == expected

    @pytest.mark.parametrize("shards", [2, 3, 4])
    def test_bitbucket_runs_the_shards_in_one_parallel_block_then_the_check(self, shards: int) -> None:
        items = self._items(self._document(config_of("bitbucket", ["python"], shards)))

        ((position, item),) = [
            (position, item) for position, item in enumerate(items) if "parallel" in self._mapping(item)
        ]

        names = [self._mapping(self._mapping(entry)["step"])["name"] for entry in self._block(item)]
        assert names == [f"Python (shard {index} of {shards})" for index in range(1, shards + 1)]
        assert self._mapping(self._mapping(items[position + 1])["step"])["name"] == "Python shards"

    @pytest.mark.parametrize("host", HOSTS)
    def test_each_shard_job_is_told_its_index_and_the_count(self, host: str) -> None:
        jobs = self._jobs(host, config_of(host, ["python"], 3))

        for index in range(1, 4):
            job = jobs[f"python-shard-{index}"]
            assert set(self._variable(job, "HSCAFFOLD_SHARD_INDEX")) == {str(index)}
            assert set(self._variable(job, "HSCAFFOLD_SHARD_COUNT")) == {"3"}

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_other_steps_run_once_in_the_job_of_the_pack(self, host: str) -> None:
        config = config_of(host, ["python"], 3)
        commands = self._commands(config, "python")

        jobs = self._jobs(host, config)

        own = jobs["python"]
        assert self._times(own, commands["lint"]) == 1
        assert self._times(own, commands["typecheck"]) == 1
        assert self._times(own, commands["test"]) == 0
        for job_id in [f"python-shard-{index}" for index in range(1, 4)] + ["python-shards"]:
            assert self._times(jobs[job_id], commands["install"]) == 1
            assert self._times(jobs[job_id], commands["lint"]) == 0
            assert self._times(jobs[job_id], commands["typecheck"]) == 0

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_test_command_is_only_in_the_shard_and_check_jobs(self, host: str) -> None:
        config = config_of(host, ["python"], 3)
        command = self._commands(config, "python")["test"]
        split = [f"python-shard-{index}" for index in range(1, 4)] + ["python-shards"]

        document = self._document(config)
        jobs = self._jobs(host, config)

        inside = [self._times(jobs[job_id], command) for job_id in split]
        assert all(times > 0 for times in inside)
        assert [job_id for job_id, job in jobs.items() if job_id not in split and self._times(job, command)] == []
        if host == "bitbucket":
            custom = self._mapping(self._mapping(document["pipelines"])["custom"])
            for item in self._sequence(custom["release"]):
                assert self._times(item, command) == 0

    @pytest.mark.parametrize("host", HOSTS)
    def test_only_the_python_job_is_split_beside_typescript(self, host: str) -> None:
        languages = ["python", "typescript"]
        before = self._jobs(host, config_of(host, languages))

        jobs = self._jobs(host, config_of(host, languages, 3))

        assert [job_id for job_id in jobs if "-shard" in job_id] == [
            "python-shard-1",
            "python-shard-2",
            "python-shard-3",
            "python-shards",
        ]
        assert jobs["typescript"] == before["typescript"]
