from __future__ import annotations

import logging
import shlex
from pathlib import Path
from typing import Dict, List, Optional, Sequence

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
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestPipelineRender:
    def _config(self, host: str = "github", languages: Sequence[str] = ("python",)) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "generated-project"},
                "languages": list(languages),
                "git": {"host": host, "main-branch": "trunk", "development-branch": "integration"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _step(
        self, *arguments: str, name: str = "check", folder: str = ".", tools: Optional[Dict[str, str]] = None
    ) -> CiStep:
        return CiStep(
            name=name,
            arguments=list(arguments),
            tool_versions=[TextEntry(key=key, value=value) for key, value in (tools or {}).items()],
            working_folder=folder,
        )

    def _render(
        self,
        packs: Sequence[LanguagePack],
        host: str = "github",
        languages: Sequence[str] = ("python",),
        logger: Optional[logging.Logger] = None,
    ) -> List[RawFile]:
        return PipelineRender(AdapterLookup(), StandInPackSet(packs), logger).render(self._config(host, languages))

    def _text(self, packs: Sequence[LanguagePack], host: str = "github", languages: Sequence[str] = ("python",)) -> str:
        files = self._render(packs, host, languages)
        assert len(files) == 1
        return files[0].text

    def _values(self, node: JsonValue) -> List[str]:
        if isinstance(node, str):
            return [node]
        if isinstance(node, dict):
            return [text for value in node.values() for text in self._values(value)]
        if isinstance(node, list):
            return [text for item in node for text in self._values(item)]
        return []

    def _labels(self, node: JsonValue) -> List[str]:
        if isinstance(node, dict):
            keys = [key for key in node if isinstance(key, str)]
            return keys + [text for value in node.values() for text in self._labels(value)]
        if isinstance(node, list):
            return [text for item in node for text in self._labels(item)]
        return [node] if isinstance(node, str) else []

    def _document(self, text: str) -> JsonValue:
        return yaml.safe_load(text)

    def _tree(self, root: Path) -> Dict[str, bytes]:
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}

    @pytest.mark.parametrize(
        ("host", "path"),
        [
            ("github", ".github/workflows/ci.yml"),
            ("gitlab", ".gitlab-ci.yml"),
            ("bitbucket", "bitbucket-pipelines.yml"),
        ],
    )
    def test_each_host_gives_its_one_path_with_its_origin(self, host: str, path: str) -> None:
        files = self._render([StepPack("alpha", [self._step("echo", "one")])], host)
        origins = [(file.path, file.tool, file.template, file.kind) for file in files]
        assert origins == [(path, host, "pipeline/ci.yml", ManagedFileKind.CI)]

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_rendered_text_is_valid_yaml(self, host: str) -> None:
        text = self._text([StepPack("alpha", [self._step("echo", "one")])], host)
        assert isinstance(self._document(text), dict)

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_pack_with_steps_gives_a_job_and_a_pack_without_steps_gives_none(self, host: str) -> None:
        packs = [StepPack("alpha", [self._step("echo", "one")]), StepPack("beta", [])]
        labels = self._labels(self._document(self._text(packs, host)))
        assert "alpha" in labels or "Alpha" in labels
        assert "beta" not in labels
        assert "Beta" not in labels

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_every_command_is_present_in_order(self, host: str) -> None:
        packs = [
            StepPack("alpha", [self._step("tool-a", "install", name="one"), self._step("tool-a", "lint", name="two")]),
            StepPack("beta", [self._step("tool-b", "test", name="three")]),
        ]
        values = self._values(self._document(self._text(packs, host, ("python", "typescript"))))
        commands = ["tool-a install", "tool-a lint", "tool-b test"]
        positions = [next(i for i, value in enumerate(values) if command in value) for command in commands]
        assert positions == sorted(positions)

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_arguments_with_spaces_and_quotes_survive(self, host: str) -> None:
        arguments = ["echo", "hello world", "it's", 'say "hi"']
        values = self._values(self._document(self._text([StepPack("alpha", [self._step(*arguments)])], host)))
        assert shlex.join(arguments) in values
        assert shlex.split(shlex.join(arguments)) == arguments

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_step_in_a_sub_folder_runs_there(self, host: str) -> None:
        step = self._step("make", "test", folder="web/app")
        values = self._values(self._document(self._text([StepPack("alpha", [step])], host)))
        assert "(cd web/app && make test)" in values

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_step_at_the_root_runs_without_a_folder_change(self, host: str) -> None:
        values = self._values(self._document(self._text([StepPack("alpha", [self._step("make", "test")])], host)))
        assert "make test" in values

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_tool_is_set_up_once_for_several_steps_with_its_version(self, host: str) -> None:
        tools = {"uv": "9.8.7"}
        one = self._step("uv", "sync", name="one", tools=tools)
        two = self._step("uv", "run", "pytest", name="two", tools=tools)
        single = self._values(self._document(self._text([StepPack("alpha", [one])], host)))
        double = self._values(self._document(self._text([StepPack("alpha", [one, two])], host)))
        with_version = [value for value in double if "9.8.7" in value]
        assert with_version
        assert len(with_version) == len([value for value in single if "9.8.7" in value])

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_an_unknown_tool_logs_one_warning_and_the_pipeline_is_still_rendered(
        self, host: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        step = self._step("make", "test", tools={"zzz-unknown": "1.0"})
        logger = logging.getLogger("tests.pipeline.render")
        with caplog.at_level(logging.WARNING, logger=logger.name):
            text = self._text_with_logger([StepPack("alpha", [step])], host, logger)
        warnings = [r for r in caplog.records if r.levelno == logging.WARNING and "zzz-unknown" in r.getMessage()]
        assert len(warnings) == 1
        assert "make test" in self._values(self._document(text))

    def _text_with_logger(self, packs: Sequence[LanguagePack], host: str, logger: logging.Logger) -> str:
        return self._render(packs, host, logger=logger)[0].text

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_branches_of_the_configuration_are_named(self, host: str) -> None:
        text = self._text([StepPack("alpha", [self._step("make", "test")])], host)
        assert "trunk" in text
        assert "integration" in text

    def test_plain_gives_no_file_and_no_path(self) -> None:
        config = self._config("plain")
        render = PipelineRender(AdapterLookup(), StandInPackSet([StepPack("alpha", [self._step("make", "test")])]))
        assert render.render(config) == []
        assert render.paths(config) == []

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_packs_that_give_no_step_give_no_file_and_no_path(self, host: str) -> None:
        config = self._config(host)
        render = PipelineRender(AdapterLookup(), StandInPackSet([StepPack("alpha", [])]))
        assert render.render(config) == []
        assert render.paths(config) == []

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_paths_are_the_sorted_paths_of_the_render(self, host: str) -> None:
        config = self._config(host)
        render = PipelineRender(AdapterLookup(), StandInPackSet([StepPack("alpha", [self._step("make", "test")])]))
        files = render.render(config)
        assert render.paths(config) == sorted(file.path for file in files)

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_two_renders_give_the_same_text_with_line_feeds_only(self, host: str) -> None:
        packs = [StepPack("alpha", [self._step("make", "test", tools={"uv": "9.8.7"})])]
        first = self._text(packs, host)
        assert first == self._text(packs, host)
        assert "\r" not in first
        assert first.endswith("\n")
        assert not first.endswith("\n\n")

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_nothing_is_written_to_the_disk(self, host: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        before = self._tree(tmp_path)
        self._render([StepPack("alpha", [self._step("make", "test")])], host)
        PipelineRender(AdapterLookup(), StandInPackSet([StepPack("alpha", [])])).paths(self._config(host))
        assert self._tree(tmp_path) == before
