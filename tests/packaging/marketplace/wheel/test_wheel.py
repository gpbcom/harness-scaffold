from __future__ import annotations

import ast
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, List
from urllib.error import URLError

import pytest
from pydantic import JsonValue

from tests.packaging.marketplace.wheel.installer.stand_in_installer import StandInInstaller
from tests.packaging.marketplace.wheel.stand_in_server import StandInServer


class TestWheelInstall:
    KEYS = ("distribution", "sha256", "url", "version", "wheel")
    NOT_WINDOWS = pytest.mark.skipif(sys.platform == "win32", reason="the stand-in program is a script with a shebang")

    def _rewrite(self, settings: Path, values: Dict[str, str], **changes: str) -> None:
        settings.write_text(json.dumps({**values, **changes}), encoding="utf-8")

    def _spoil(self, settings: Path, values: Dict[str, str], case: str) -> None:
        contents: Dict[str, JsonValue] = {
            "a-list": ["harness-scaffold"],
            "a-blank-value": {**values, "version": "  "},
            "a-number": {**values, "version": 1},
            "a-file-url": {**values, "url": (settings.parent / "wheel.py").as_uri()},
            "a-bare-path": {**values, "url": str(settings.parent / "wheel.py")},
            **{f"no-{key}": {name: value for name, value in values.items() if name != key} for key in self.KEYS},
        }
        if case == "no-file":
            settings.unlink()
        elif case == "not-json":
            settings.write_text("{", encoding="utf-8")
        else:
            settings.write_text(json.dumps(contents[case]), encoding="utf-8")

    def _run(self, script: Path, *options: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, *options, str(script)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=60,
        )

    def _imports(self, script: Path) -> List[str]:
        tree = ast.parse(script.read_text(encoding="utf-8"))
        names: List[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.append("." if node.level else str(node.module))
        return names

    def _module_name(self, file: Path, folder: Path) -> str:
        parts = file.relative_to(folder).with_suffix("").parts
        return ".".join(part for part in parts if part != "__init__")

    @NOT_WINDOWS
    @pytest.mark.parametrize(
        ("present", "used", "arguments"),
        [
            (["uv"], "uv", ["tool", "install"]),
            (["pipx"], "pipx", ["install"]),
            (["uv", "pipx"], "uv", ["tool", "install"]),
        ],
    )
    def test_a_matching_wheel_is_installed_by_the_first_tool_found(
        self,
        module: ModuleType,
        settings: Path,
        values: Dict[str, str],
        installers: StandInInstaller,
        server: StandInServer,
        capsys: pytest.CaptureFixture[str],
        present: List[str],
        used: str,
        arguments: List[str],
    ) -> None:
        for name in present:
            installers.add(name)

        assert module.WheelInstall(settings).install() == 0

        [call] = installers.calls()
        assert call["program"] == used
        argv = call["argv"]
        assert isinstance(argv, list)
        assert argv[:-1] == arguments
        assert Path(str(argv[-1])).name == values["wheel"]
        assert call["found"] is True
        assert call["digest"] == values["sha256"]
        assert capsys.readouterr().out == f"Installed harness-scaffold 1.2.3 with {used}.\n"
        assert len(server.paths) == 1

    @NOT_WINDOWS
    def test_an_expected_digest_in_capitals_is_the_same_digest(
        self, module: ModuleType, settings: Path, values: Dict[str, str], installers: StandInInstaller
    ) -> None:
        installers.add("uv")
        self._rewrite(settings, values, sha256=values["sha256"].upper())

        assert module.WheelInstall(settings).install() == 0
        assert len(installers.calls()) == 1

    @NOT_WINDOWS
    def test_a_tampered_wheel_is_never_installed_and_both_digests_are_written(
        self,
        module: ModuleType,
        settings: Path,
        values: Dict[str, str],
        installers: StandInInstaller,
        server: StandInServer,
        temporary: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        installers.add("uv")
        installers.add("pipx")
        server.content = server.content + b"tampered"
        actual = hashlib.sha256(server.content).hexdigest()

        assert module.WheelInstall(settings).install() == 2

        assert capsys.readouterr().out == (
            f"The SHA-256 of the downloaded wheel is {actual}, but the plugin carries {values['sha256']}. "
            "Nothing was installed.\n"
        )
        assert installers.calls() == []
        assert list(temporary.iterdir()) == []

    def test_with_neither_tool_the_other_channels_are_named_and_nothing_is_downloaded(
        self,
        module: ModuleType,
        settings: Path,
        installers: StandInInstaller,
        server: StandInServer,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        assert module.WheelInstall(settings).install() == 3

        assert capsys.readouterr().out == (
            f"Neither uv nor pipx is on the path, so nothing was installed.\n{module.WheelInstall.CHANNELS}\n"
        )
        assert "https://github.com/gpbcom/harness-scaffold/releases" in module.WheelInstall.CHANNELS
        assert server.paths == []

    @pytest.mark.parametrize(
        "case",
        [
            "no-file",
            "not-json",
            "a-list",
            "a-blank-value",
            "a-number",
            "a-file-url",
            "a-bare-path",
            *[f"no-{key}" for key in KEYS],
        ],
    )
    def test_missing_or_invalid_settings_download_nothing(
        self,
        module: ModuleType,
        settings: Path,
        values: Dict[str, str],
        installers: StandInInstaller,
        server: StandInServer,
        temporary: Path,
        capsys: pytest.CaptureFixture[str],
        case: str,
    ) -> None:
        self._spoil(settings, values, case)
        error = FileNotFoundError if case == "no-file" else ValueError

        with pytest.raises(error):
            module.WheelInstall(settings).download(temporary)
        assert module.WheelInstall(settings).install() == 1

        assert capsys.readouterr().out == f"The install settings {settings} are missing or invalid.\n"
        assert server.paths == []
        assert installers.calls() == []
        assert list(temporary.iterdir()) == []

    def test_the_wheel_is_downloaded_under_its_name_into_the_folder(
        self, module: ModuleType, settings: Path, values: Dict[str, str], server: StandInServer, temporary: Path
    ) -> None:
        path = module.WheelInstall(settings).download(temporary)

        assert path == temporary / values["wheel"]
        assert path.read_bytes() == server.content

    def test_a_download_that_fails_is_a_url_error(
        self, module: ModuleType, settings: Path, values: Dict[str, str], temporary: Path
    ) -> None:
        self._rewrite(settings, values, url=f"{values['url']}.absent")

        with pytest.raises(URLError):
            module.WheelInstall(settings).download(temporary)

    @NOT_WINDOWS
    def test_a_download_that_fails_runs_no_installer(
        self,
        module: ModuleType,
        settings: Path,
        values: Dict[str, str],
        installers: StandInInstaller,
        temporary: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        installers.add("uv")
        url = f"{values['url']}.absent"
        self._rewrite(settings, values, url=url)

        assert module.WheelInstall(settings).install() == 1

        assert capsys.readouterr().out == f"The wheel {url} could not be downloaded.\n"
        assert installers.calls() == []
        assert list(temporary.iterdir()) == []

    @NOT_WINDOWS
    @pytest.mark.parametrize("code", [1, 7])
    def test_a_failing_install_command_is_named_with_its_exit_code(
        self,
        module: ModuleType,
        settings: Path,
        installers: StandInInstaller,
        temporary: Path,
        capsys: pytest.CaptureFixture[str],
        code: int,
    ) -> None:
        installers.add("uv", code=code)

        assert module.WheelInstall(settings).install() == 1

        assert capsys.readouterr().out == f"The install command failed with exit code {code}.\n"
        assert list(temporary.iterdir()) == []

    @NOT_WINDOWS
    def test_an_installer_that_cannot_start_fails_with_the_exit_code_minus_one(
        self,
        module: ModuleType,
        settings: Path,
        installers: StandInInstaller,
        temporary: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        installers.add_broken("uv")

        assert module.WheelInstall(settings).install() == 1

        assert capsys.readouterr().out == "The install command failed with exit code -1.\n"
        assert list(temporary.iterdir()) == []

    @NOT_WINDOWS
    def test_the_output_of_the_installer_is_written_as_it_is(
        self,
        module: ModuleType,
        settings: Path,
        installers: StandInInstaller,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        installers.add("pipx", output="installed package été\n  done", errors="warning: {path} %s\n")

        assert module.WheelInstall(settings).install() == 0

        assert capsys.readouterr().out == (
            "installed package été\n  donewarning: {path} %s\nInstalled harness-scaffold 1.2.3 with pipx.\n"
        )

    @NOT_WINDOWS
    def test_the_temporary_folder_of_the_wheel_is_gone_afterwards(
        self, module: ModuleType, settings: Path, installers: StandInInstaller, temporary: Path
    ) -> None:
        installers.add("uv")

        assert module.WheelInstall(settings).install() == 0

        [call] = installers.calls()
        argv = call["argv"]
        assert isinstance(argv, list)
        folder = Path(str(argv[-1])).parent
        assert folder.parent == temporary
        assert not folder.exists()
        assert list(temporary.iterdir()) == []

    @NOT_WINDOWS
    @pytest.mark.parametrize(
        ("present", "arguments"),
        [(["uv", "pipx"], ["uv", "tool", "install"]), (["pipx"], ["pipx", "install"])],
    )
    def test_the_installer_is_the_command_of_the_tool_found(
        self,
        module: ModuleType,
        settings: Path,
        installers: StandInInstaller,
        present: List[str],
        arguments: List[str],
    ) -> None:
        for name in present:
            installers.add(name)

        program = shutil.which(arguments[0])

        assert module.WheelInstall(settings).installer() == [program, *arguments[1:]]

    def test_there_is_no_installer_without_either_tool(
        self, module: ModuleType, settings: Path, installers: StandInInstaller
    ) -> None:
        assert module.WheelInstall(settings).installer() is None

    @pytest.mark.parametrize("content", [b"", b"harness", b"x" * 200000])
    def test_the_digest_is_the_lowercase_hex_sha256_of_the_file(
        self, module: ModuleType, settings: Path, tmp_path: Path, content: bytes
    ) -> None:
        path = tmp_path / "file"
        path.write_bytes(content)

        assert module.WheelInstall(settings).digest(path) == hashlib.sha256(content).hexdigest()

    def test_the_digest_of_a_file_that_cannot_be_read_is_an_os_error(
        self, module: ModuleType, settings: Path, tmp_path: Path
    ) -> None:
        with pytest.raises(FileNotFoundError):
            module.WheelInstall(settings).digest(tmp_path / "absent")

    def test_the_script_and_the_engine_files_it_carries_import_only_the_standard_library_and_one_another(
        self, script: Path
    ) -> None:
        carried = sorted((script.parent / "hscaffold").rglob("*.py"))
        assert carried
        modules = {self._module_name(file, script.parent) for file in carried}
        allowed = set(sys.stdlib_module_names) | {"__future__"}

        foreign: List[str] = []
        for file in [script, *carried]:
            for name in self._imports(file):
                root = name.split(".")[0]
                if root not in allowed and not (root == "hscaffold" and name in modules):
                    foreign.append(f"{file.relative_to(script.parent).as_posix()}: {name}")

        assert self._imports(script)
        assert foreign == []

    @NOT_WINDOWS
    def test_the_script_run_as_a_program_installs_with_the_settings_beside_it(
        self, script: Path, settings: Path, installers: StandInInstaller
    ) -> None:
        installers.add("uv")

        completed = self._run(script)

        assert completed.returncode == 0, completed.stderr
        assert completed.stdout == "Installed harness-scaffold 1.2.3 with uv.\n"
        assert len(installers.calls()) == 1

    @NOT_WINDOWS
    def test_the_script_installs_with_no_engine_installed(
        self, script: Path, settings: Path, installers: StandInInstaller
    ) -> None:
        installers.add("uv")

        completed = self._run(script, "-S")

        assert completed.returncode == 0, completed.stderr
        assert completed.stdout == "Installed harness-scaffold 1.2.3 with uv.\n"
        assert len(installers.calls()) == 1

    def test_the_script_run_as_a_program_without_either_tool_returns_three(
        self, script: Path, settings: Path, installers: StandInInstaller, server: StandInServer
    ) -> None:
        completed = self._run(script)

        assert completed.returncode == 3, completed.stderr
        assert "Neither uv nor pipx is on the path" in completed.stdout
        assert server.paths == []

    def test_the_script_run_as_a_program_without_settings_returns_one(
        self, script: Path, installers: StandInInstaller
    ) -> None:
        completed = self._run(script)

        assert completed.returncode == 1, completed.stderr
        assert "are missing or invalid." in completed.stdout
