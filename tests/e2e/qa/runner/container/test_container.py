from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.container.container import RunnerContainer
from hscaffold.module.qa.runner.container.factory.factory import RunnerContainerFactory
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection

STAND_IN = Path(__file__).resolve().parents[1] / "stand_in_runtime.py"


class TestRunnerContainer:
    def _container(self, tmp_path: Path) -> Tuple[RunnerContainer, RunnerSettings, List[str], Path, Path, Path]:
        settings = RunnerSettingsSection().read()
        spec = tmp_path / "spec"
        rules = tmp_path / "rules"
        spec.mkdir()
        rules.mkdir()
        runtime = [sys.executable, str(STAND_IN)]
        output = tmp_path / "out"
        container = RunnerContainerFactory(
            runtime, settings, spec, rules, output, "http://proxy:3128", "qa-net-1"
        ).create()
        return container, settings, runtime, spec, rules, output

    def test_the_command_line_is_exactly_the_pinned_list(self, tmp_path: Path) -> None:
        container, settings, runtime, spec, rules, output = self._container(tmp_path)
        proxy = "http://proxy:3128"
        assert container.command_line() == [
            *runtime, "run", "--rm", "--user", settings.user, "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--network", "qa-net-1",
            "--env", f"HTTP_PROXY={proxy}", "--env", f"HTTPS_PROXY={proxy}",
            "--volume", f"{spec}:/spec:ro", "--volume", f"{rules}:/rules:ro",
            "--volume", f"{output}:/out", settings.image,
        ]  # fmt: skip

    def test_no_argument_holds_a_credential_name_or_the_home_folder(self, tmp_path: Path) -> None:
        container, settings, runtime, spec, rules, output = self._container(tmp_path)
        for argument in container.command_line()[len(runtime) :]:
            for folder in (spec, rules, output):
                argument = argument.replace(str(folder), "")
            assert str(Path.home()) not in argument
            for name in settings.credential_variables:
                assert name not in argument

    def test_the_arguments_are_written_to_the_output(self, tmp_path: Path) -> None:
        container, _, runtime, *_, output = self._container(tmp_path)
        asyncio.run(container.execute())
        written: List[str] = json.loads((output / "arguments.json").read_text(encoding="utf-8"))
        assert written == container.command_line()[len(runtime) :]

    def test_the_credentials_never_reach_the_child_environment(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("GITHUB_TOKEN", "secret")
        monkeypatch.setenv("GH_TOKEN", "secret")
        container, *_, output = self._container(tmp_path)
        asyncio.run(container.execute())
        names = json.loads((output / "environment.json").read_text(encoding="utf-8"))
        assert "GITHUB_TOKEN" not in names
        assert "GH_TOKEN" not in names

    @pytest.mark.parametrize("code", [None, 3])
    def test_the_exit_code_is_stored_and_a_failure_raises_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int
    ) -> None:
        if code is not None:
            monkeypatch.setenv("HSCAFFOLD_STAND_IN_EXIT", str(code))
        container, *_ = self._container(tmp_path)
        asyncio.run(container.execute())
        assert container.exit_code == (code or 0)

    def test_the_runner_log_exists_in_the_output(self, tmp_path: Path) -> None:
        container, *_, output = self._container(tmp_path)
        asyncio.run(container.execute())
        assert (output / "runner.log").exists()

    def test_close_before_initialize_is_safe(self, tmp_path: Path) -> None:
        container, *_ = self._container(tmp_path)
        asyncio.run(container.close())
