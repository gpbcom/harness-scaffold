from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

import pytest
import yaml
from pydantic import JsonValue

import hscaffold
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.setup.generation.pipeline.automerge.automerge import AutomergeJobRender
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestAutomergeJobRender:
    def _config(self, host: str = "github", label: Optional[str] = None, shards: Optional[int] = None) -> HarnessConfig:
        git: Dict[str, JsonValue] = {"host": host, "main-branch": "trunk", "development-branch": "integration"}
        if label is not None:
            git["automerge-label"] = label
        if shards is not None:
            git["test-shards"] = shards
        return HarnessConfigFile().validate(
            {
                "project": {"name": "generated-project"},
                "languages": ["python"],
                "git": git,
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _parts(self, host: str) -> Path:
        return Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "git" / host / "pipeline"

    def _jobs(self, host: str, label: Optional[str] = None) -> List[str]:
        return AutomergeJobRender().jobs(self._config(host, label), self._parts(host), ["zulu-one", "zulu-two"])

    def _render(self, host: str) -> str:
        step = CiStep(name="check", arguments=["make", "test"], tool_versions=[], working_folder=".")
        render = PipelineRender(AdapterLookup(), StandInPackSet([StepPack("alpha", [step])]))
        files = render.render(self._config(host))
        assert len(files) == 1
        return files[0].text

    def _mappings(self, node: JsonValue) -> List[Dict[str, JsonValue]]:
        if isinstance(node, dict):
            return [node] + [found for value in node.values() for found in self._mappings(value)]
        if isinstance(node, list):
            return [found for item in node for found in self._mappings(item)]
        return []

    def _strings(self, node: JsonValue) -> List[str]:
        if isinstance(node, str):
            return [node]
        if isinstance(node, list):
            return [text for item in node for text in self._strings(item)]
        return []

    def _expanded(self, text: str, values: Dict[str, str]) -> str:
        return re.sub(r"\$\{\{\s*([^}]+?)\s*\}\}", lambda match: values.get(match.group(1), ""), text)

    def _check(self, host: str, head: str, base: str, title: str, folder: Path) -> int:
        """Run the scripts of the pull request check as the host's runner does, and give the first failing code."""
        document = yaml.safe_load(self._jobs(host)[0])
        expressions = {
            "github.head_ref": head,
            "github.base_ref": base,
            "github.event.pull_request.head.ref": head,
            "github.event.pull_request.base.ref": base,
            "github.event.pull_request.title": title,
            "github.event_name": "pull_request",
        }
        variables = {
            "PATH": os.environ["PATH"],
            "HOME": str(folder),
            "GITHUB_EVENT_NAME": "pull_request",
            "GITHUB_HEAD_REF": head,
            "GITHUB_BASE_REF": base,
            "CI_PIPELINE_SOURCE": "merge_request_event",
            "CI_MERGE_REQUEST_SOURCE_BRANCH_NAME": head,
            "CI_MERGE_REQUEST_TARGET_BRANCH_NAME": base,
            "CI_MERGE_REQUEST_TITLE": title,
        }
        scripts: List[str] = []
        for mapping in self._mappings(document):
            environment = mapping.get("env", mapping.get("variables"))
            if isinstance(environment, dict):
                for name, value in environment.items():
                    variables[name] = self._expanded(str(value), expressions)
            if isinstance(mapping.get("run"), str):
                scripts.append(self._expanded(str(mapping["run"]), expressions))
            scripts.extend(self._strings(mapping.get("script", [])))
        assert scripts
        for script in scripts:
            done = subprocess.run(
                ["bash", "-e", "-o", "pipefail", "-c", script],
                cwd=folder,
                env=variables,
                capture_output=True,
                timeout=60,
                check=False,
            )
            if done.returncode != 0:
                return done.returncode
        return 0

    def test_the_parts_are_filled_with_the_values_in_order_without_trailing_line_feeds(self, tmp_path: Path) -> None:
        (tmp_path / "pull.yml").write_text("{{ main-branch }} {{ development-branch }}\n\n", encoding="utf-8")
        (tmp_path / "automerge.yml").write_text(
            "{{ automerge-label }} {{ person-label }} {{ needs }}\n\n", encoding="utf-8"
        )
        jobs = AutomergeJobRender().jobs(self._config(label="ship-it"), tmp_path, ["a", "b"])
        assert jobs == ["trunk integration", 'ship-it needs-person ["a", "b"]']

    def test_the_shard_gate_is_empty_when_no_check_is_given(self, tmp_path: Path) -> None:
        (tmp_path / "automerge.yml").write_text("[{{ shard-gate }}]\n", encoding="utf-8")
        assert AutomergeJobRender().jobs(self._config(), tmp_path, ["a"]) == ["[]"]

    @pytest.mark.parametrize(
        ("checks", "gate"),
        [
            (["python-shards"], " && python-shards"),
            (["python-shards", "python-2-shards"], " && python-shards && python-2-shards"),
        ],
        ids=["one-check", "two-checks"],
    )
    def test_the_shard_gate_is_filled_once_per_check(self, checks: List[str], gate: str, tmp_path: Path) -> None:
        (tmp_path / "automerge.yml").write_text("[{{ shard-gate }}]\n", encoding="utf-8")
        (tmp_path / "shard").mkdir()
        (tmp_path / "shard" / "gate.txt").write_text(" && {{ check }}\n", encoding="utf-8")
        jobs = AutomergeJobRender().jobs(self._config(shards=3), tmp_path, ["a"], checks=checks)
        assert jobs == [f"[{gate}]"]

    @pytest.mark.parametrize("part", ["pull.yml", "automerge.yml"])
    def test_a_parts_folder_with_one_part_gives_that_job_only(self, part: str, tmp_path: Path) -> None:
        (tmp_path / part).write_text("only\n", encoding="utf-8")
        assert AutomergeJobRender().jobs(self._config(), tmp_path, []) == ["only"]

    def test_a_parts_folder_with_neither_part_gives_no_job(self, tmp_path: Path) -> None:
        assert AutomergeJobRender().jobs(self._config(), tmp_path, ["a"]) == []

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_host_gives_the_pull_request_check_then_the_automerge_job(self, host: str) -> None:
        jobs = self._jobs(host)
        assert len(jobs) == 2
        assert "needs-person" not in jobs[0]
        assert "needs-person" in jobs[1]

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_automerge_job_waits_for_every_given_job(self, host: str) -> None:
        automerge = self._jobs(host)[1]
        assert "zulu-one" in automerge
        assert "zulu-two" in automerge

    @pytest.mark.parametrize("host", ["github", "gitlab"])
    def test_the_automerge_job_needs_every_given_job(self, host: str) -> None:
        mappings = self._mappings(yaml.safe_load(self._jobs(host)[1]))
        needed = [mapping["needs"] for mapping in mappings if "needs" in mapping]
        assert len(needed) == 1
        assert {"zulu-one", "zulu-two"} <= set(self._strings(needed[0]))

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_automerge_job_names_the_configured_label(self, host: str) -> None:
        assert "ship-it" in self._jobs(host, "ship-it")[1]

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_an_unset_label_is_automerge(self, host: str) -> None:
        unset = self._jobs(host)[1]
        assert "automerge" in unset
        assert unset == self._jobs(host, "automerge")[1]
        assert unset != self._jobs(host, "ship-it")[1]

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_automerge_job_skips_a_draft(self, host: str) -> None:
        assert "draft" in self._jobs(host)[1].lower()

    @pytest.mark.parametrize(
        ("host", "ci_file"),
        [
            ("github", ".github/workflows"),
            ("gitlab", ".gitlab-ci.yml"),
            ("bitbucket", "bitbucket-pipelines.yml"),
        ],
    )
    def test_a_change_of_the_ci_files_is_labelled_and_commented_on_for_a_person(self, host: str, ci_file: str) -> None:
        automerge = self._jobs(host)[1].replace("\\", "")
        assert ci_file in automerge
        assert "needs-person" in automerge
        assert "comment" in automerge.lower() or "/notes" in automerge

    @pytest.mark.parametrize("flag", ["gh pr merge", "--match-head-commit", "--delete-branch"])
    def test_the_github_job_merges_the_checked_commit_and_deletes_the_branch(self, flag: str) -> None:
        assert flag in self._jobs("github")[1]

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_pull_request_check_names_the_branches_it_judges(self, host: str) -> None:
        check = self._jobs(host)[0]
        assert "trunk" in check
        assert "feature/" in check
        assert "bugfix/" in check

    @pytest.mark.parametrize("host", ["github", "gitlab"])
    @pytest.mark.parametrize(
        ("head", "base", "title"),
        [
            ("feature/T1.02", "integration", "T1.02: Add the invoices"),
            ("bugfix/T2.05", "integration", "T2.05: Correct the totals"),
            ("release/1.2.0", "trunk", "Release 1.2.0"),
            ("hotfix/1.2.1-crash", "trunk", "Correct the crash"),
        ],
    )
    def test_the_pull_request_check_lets_a_gitflow_pull_request_pass(
        self, host: str, head: str, base: str, title: str, tmp_path: Path
    ) -> None:
        assert self._check(host, head, base, title, tmp_path) == 0

    @pytest.mark.parametrize("host", ["github", "gitlab"])
    @pytest.mark.parametrize(
        ("head", "base", "title"),
        [
            ("feature/T1.02", "trunk", "T1.02: Add the invoices"),
            ("bugfix/T2.05", "trunk", "T2.05: Correct the totals"),
            ("feature/T1.02", "integration", "Add the invoices"),
            ("bugfix/T2.05", "integration", "T1.02: Correct the totals"),
        ],
    )
    def test_the_pull_request_check_refuses_a_wrong_base_or_a_title_without_the_ticket(
        self, host: str, head: str, base: str, title: str, tmp_path: Path
    ) -> None:
        assert self._check(host, head, base, title, tmp_path) != 0

    def test_the_rendered_github_pipeline_merges_the_pull_request_after_its_other_jobs(self) -> None:
        text = self._render("github")
        assert "gh pr merge" in text
        jobs = yaml.safe_load(text)["jobs"]
        merging = [
            job for job in jobs.values() if any("gh pr merge" in str(step.get("run", "")) for step in job["steps"])
        ]
        assert any("alpha" in self._strings(job.get("needs", [])) for job in merging)

    @pytest.mark.parametrize("event", ["labeled", "edited", "ready_for_review"])
    def test_the_rendered_github_pipeline_runs_again_on_each_pull_request_change(self, event: str) -> None:
        document = yaml.safe_load(self._render("github"))
        triggers = document.get("on", document.get(True))
        assert event in triggers["pull_request"]["types"]
