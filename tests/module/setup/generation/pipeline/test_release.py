from __future__ import annotations

from pathlib import Path, PurePosixPath
from typing import Dict, List, Optional, Sequence, Union

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.setup.generation.raw.file.file import RawFile
from hscaffold.module.board.release.document.document import ReleaseDocuments
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet

Node = Union[JsonValue, Dict[Union[str, bool], JsonValue]]


class TestPipelineRelease:
    PATHS = {
        "github": ".github/workflows/ci.yml",
        "gitlab": ".gitlab-ci.yml",
        "bitbucket": "bitbucket-pipelines.yml",
    }

    def _config(self, host: str) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "generated-project"},
                "languages": ["python", "typescript"],
                "git": {"host": host, "main-branch": "trunk", "development-branch": "integration"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _tool_packs(self) -> Sequence[LanguagePack]:
        uv = CiStep(
            name="sync", arguments=["uv", "sync"], tool_versions=[TextEntry(key="uv", value="0.8")], working_folder="."
        )
        pnpm = CiStep(
            name="build",
            arguments=["pnpm", "build"],
            tool_versions=[TextEntry(key="pnpm", value="10")],
            working_folder=".",
        )
        return [StepPack("alpha", [uv]), StepPack("beta", [pnpm])]

    def _node_packs(self, with_uv: bool) -> Sequence[LanguagePack]:
        pnpm = CiStep(
            name="build",
            arguments=["pnpm", "build"],
            tool_versions=[TextEntry(key="pnpm", value="10")],
            working_folder=".",
        )
        uv = CiStep(
            name="sync", arguments=["uv", "sync"], tool_versions=[TextEntry(key="uv", value="0.8")], working_folder="."
        )
        return [StepPack("alpha", [uv, pnpm] if with_uv else [pnpm])]

    def _tool_lines(self, host: str, packs_list: Optional[Sequence[LanguagePack]] = None) -> List[str]:
        packs = StandInPackSet(packs_list if packs_list is not None else self._tool_packs())
        texts = {file.path: file.text for file in PipelineRender(AdapterLookup(), packs).render(self._config(host))}
        (text,) = texts.values()
        marker = {"github": "  release:", "gitlab": "\nrelease:", "bitbucket": "name: Release"}[host]
        return text[text.index(marker) :].splitlines()

    def _packs(self) -> Sequence[LanguagePack]:
        step = CiStep(name="check", arguments=["make", "test"], tool_versions=[], working_folder=".")
        return [StepPack("alpha", [step]), StepPack("beta", [step])]

    def _render(self, host: str) -> List[RawFile]:
        return PipelineRender(AdapterLookup(), StandInPackSet(self._packs())).render(self._config(host))

    def _variables(self, entry: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        found = entry.get("variables", [])
        if not isinstance(found, list):
            return []
        return [variable for variable in found if isinstance(variable, dict)]

    def _text(self, host: str) -> str:
        rendered = self._render(host)
        assert len(rendered) == 1
        return rendered[0].text

    def _document(self, host: str) -> Dict[Union[str, bool], JsonValue]:
        loaded = yaml.safe_load(self._text(host))
        assert isinstance(loaded, dict)
        return loaded

    def _values(self, node: Node) -> List[str]:
        if isinstance(node, str):
            return [node]
        if isinstance(node, dict):
            return [text for value in node.values() for text in self._values(value)]
        if isinstance(node, list):
            return [text for item in node for text in self._values(item)]
        return []

    def _release_job(self, host: str) -> Node:
        document = self._document(host)
        if host == "github":
            jobs = document["jobs"]
            assert isinstance(jobs, dict)
            assert "release" in jobs
            return jobs["release"]
        if host == "gitlab":
            found = [job for job in document.values() if isinstance(job, dict) and job.get("stage") == "release"]
            assert len(found) == 1
            return found[0]
        pipelines = document["pipelines"]
        assert isinstance(pipelines, dict)
        custom = pipelines["custom"]
        assert isinstance(custom, dict)
        assert "release" in custom
        return custom["release"]

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_each_host_still_gives_one_path_with_its_origin(self, host: str) -> None:
        rendered = self._render(host)
        origins = [(file.path, file.tool, file.template, file.kind) for file in rendered]
        assert origins == [(self.PATHS[host], host, "pipeline/ci.yml", ManagedFileKind.CI)]

    def test_the_github_release_job_needs_every_pack_job_and_runs_on_dispatch_only(self) -> None:
        document = self._document("github")
        jobs = document["jobs"]
        assert isinstance(jobs, dict)
        release = jobs["release"]
        assert isinstance(release, dict)
        others = sorted(name for name in jobs if name not in ("release", "pull-request", "automerge"))
        assert len(others) == 2
        needs = release["needs"]
        assert isinstance(needs, list)
        assert sorted(str(need) for need in needs) == others
        assert release["if"] == "github.event_name == 'workflow_dispatch'"

    def test_the_github_workflow_takes_a_version_input(self) -> None:
        document = self._document("github")
        trigger = document.get("on", document.get(True))
        assert isinstance(trigger, dict)
        dispatch = trigger["workflow_dispatch"]
        assert isinstance(dispatch, dict)
        inputs = dispatch["inputs"]
        assert isinstance(inputs, dict)
        assert "version" in inputs

    def test_the_gitlab_release_stage_follows_the_checks_and_its_job_has_a_version_rule(self) -> None:
        document = self._document("gitlab")
        stages = document["stages"]
        assert isinstance(stages, list)
        assert "checks" in stages
        assert "release" in stages
        assert stages.index("release") > stages.index("checks")
        job = self._release_job("gitlab")
        assert isinstance(job, dict)
        rules = job["rules"]
        assert isinstance(rules, list)
        assert any(isinstance(rule, dict) and "$version" in str(rule.get("if")) for rule in rules)

    def test_the_bitbucket_release_pipeline_has_a_version_variable(self) -> None:
        job = self._release_job("bitbucket")
        assert isinstance(job, list)
        names = [
            variable.get("name") for entry in job if isinstance(entry, dict) for variable in self._variables(entry)
        ]
        assert "version" in names

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_release_job_runs_the_release_command_locally(self, host: str) -> None:
        values = self._values(self._release_job(host))
        assert any("hscaffold release" in value and "--local" in value for value in values)

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_release_job_names_the_main_and_development_branches(self, host: str) -> None:
        joined = "\n".join(self._values(self._release_job(host)))
        assert "trunk" in joined
        assert "integration" in joined

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_two_renders_give_the_same_text_with_line_feeds_only(self, host: str) -> None:
        first = self._text(host)
        assert first == self._text(host)
        assert "\r" not in first
        assert first.endswith("\n")

    def test_the_github_notes_file_is_the_one_the_release_documents_write(self) -> None:
        notes = ReleaseDocuments(Path(".")).paths("1.2.3")[0]
        rendered = f'--notes-file "docs/releases/v$VERSION/{PurePosixPath(notes).name}"'
        assert rendered in self._text("github")

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_release_job_sets_the_tools_up_before_the_release_command(self, host: str) -> None:
        lines = self._tool_lines(host)
        release = next(i for i, line in enumerate(lines) if "hscaffold release" in line)
        before = "\n".join(lines[:release])
        assert "uv" in before
        assert "pnpm" in before

    def test_the_gitlab_release_job_creates_the_development_branch_before_the_release_command(self) -> None:
        lines = self._text("gitlab").splitlines()
        checkout = next(i for i, line in enumerate(lines) if 'git checkout -B "integration" "$CI_COMMIT_SHA"' in line)
        release = next(i for i, line in enumerate(lines) if "hscaffold release" in line)
        assert checkout < release

    @pytest.mark.parametrize("host", ["gitlab", "bitbucket"])
    @pytest.mark.parametrize("with_uv", [False, True])
    def test_the_release_job_uses_a_python_image_and_installs_node_before_pnpm_and_the_release(
        self, host: str, with_uv: bool
    ) -> None:
        lines = self._tool_lines(host, self._node_packs(with_uv))
        image = next(line for line in lines if "image:" in line)
        assert "python:" in image
        node = next(i for i, line in enumerate(lines) if "nodejs" in line and "install" in line)
        pnpm = next(i for i, line in enumerate(lines) if "pnpm@" in line)
        release = next(i for i, line in enumerate(lines) if "hscaffold release" in line)
        assert node < pnpm < release
