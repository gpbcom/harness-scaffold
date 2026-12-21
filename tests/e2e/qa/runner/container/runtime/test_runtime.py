from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from hscaffold.module.qa.runner.container.runtime.runtime import ContainerRuntime
from hscaffold.module.qa.runner.exception import SEQaRunnerRuntimeMissing
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection


class TestContainerRuntime:
    @pytest.mark.skipif(sys.platform == "win32", reason="needs a POSIX executable")
    def test_a_docker_executable_on_the_search_path_is_found(self, tmp_path: Path) -> None:
        executable = tmp_path / "docker"
        executable.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        executable.chmod(0o755)
        runtime = ContainerRuntime(RunnerSettingsSection().read(), search_path=str(tmp_path))
        assert runtime.find() == [os.path.abspath(executable)]

    def test_an_empty_search_path_raises_the_missing_runtime_error(self, tmp_path: Path) -> None:
        runtime = ContainerRuntime(RunnerSettingsSection().read(), search_path=str(tmp_path))
        with pytest.raises(SEQaRunnerRuntimeMissing) as raised:
            runtime.find()
        assert "docker" in raised.value.cause
        assert "podman" in raised.value.cause
        assert "docker" in raised.value.action
