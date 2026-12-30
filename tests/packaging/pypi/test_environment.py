from __future__ import annotations

# Standard library imports
import importlib.util
import json
import os
import stat
import subprocess
import sys
import time
from pathlib import Path
from types import ModuleType
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestToolEnvironment:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging/pypi/environment.py"
    NOT_WINDOWS = pytest.mark.skipif(sys.platform == "win32", reason="the stand-in interpreter is a shell script")

    def _load(self) -> ModuleType:
        assert self.SCRIPT.is_file(), f"{self.SCRIPT} does not exist yet."
        spec = importlib.util.spec_from_file_location("environment", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _stand_in(self, root: Path, body: Optional[str] = None) -> Path:
        site = root / "site"
        site.mkdir()
        package = ThrowAwayPackage(site, "throwaway-pack")
        package.declare(RegistryKind.LANGUAGE_PACK.group, "throwaway", "throwaway_pack:Pack").install()
        folder = root / "tool"
        (folder / "bin").mkdir(parents=True)
        python = folder / "bin" / "python"
        script = body if body is not None else f'#!/bin/sh\nPYTHONPATH="{site}" exec "{sys.executable}" "$@"\n'
        python.write_text(script, encoding="utf-8")
        python.chmod(python.stat().st_mode | stat.S_IXUSR)
        return folder

    def _run(self, folder: Optional[Path], expected: Optional[str] = None) -> subprocess.CompletedProcess[str]:
        env = {key: value for key, value in os.environ.items() if not key.startswith("HSCAFFOLD_")}
        if folder is not None:
            env["HSCAFFOLD_TOOL_FOLDER"] = str(folder)
        if expected is not None:
            env["HSCAFFOLD_EXPECTED_PACK"] = expected
        return subprocess.run([sys.executable, str(self.SCRIPT)], capture_output=True, text=True, env=env, timeout=120)

    def test_a_folder_with_a_bin_python_gives_it(self, tmp_path: Path) -> None:
        (tmp_path / "bin").mkdir()
        (tmp_path / "bin" / "python").write_text("", encoding="utf-8")
        assert self._load().ToolEnvironment(tmp_path).interpreter() == tmp_path / "bin" / "python"

    def test_a_folder_with_only_scripts_python_exe_gives_it(self, tmp_path: Path) -> None:
        (tmp_path / "Scripts").mkdir()
        (tmp_path / "Scripts" / "python.exe").write_text("", encoding="utf-8")
        assert self._load().ToolEnvironment(tmp_path).interpreter() == tmp_path / "Scripts" / "python.exe"

    def test_an_empty_folder_has_no_interpreter(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            self._load().ToolEnvironment(tmp_path).interpreter()

    @NOT_WINDOWS
    def test_the_listing_holds_the_third_party_pack_beside_the_first_party_ones(self, tmp_path: Path) -> None:
        listing = self._load().ToolEnvironment(self._stand_in(tmp_path)).listing()
        names = {entry.kind.value: entry.names for entry in listing}[RegistryKind.LANGUAGE_PACK.value]
        assert "throwaway" in names
        assert len(names) > 1
        assert names == sorted(names)
        assert [entry.kind.value for entry in listing] == sorted(kind.value for kind in RegistryKind)

    @NOT_WINDOWS
    def test_the_listing_is_sorted_by_kind_whatever_the_order_of_the_line(self, tmp_path: Path) -> None:
        line = '{"pm-tool": ["jira"], "language-pack": [], "ai-tool": ["zed", "amp"]}'
        folder = self._stand_in(tmp_path, body=f"#!/bin/sh\necho '{line}'\n")
        listing = self._load().ToolEnvironment(folder).listing()
        assert [(entry.kind.value, entry.names) for entry in listing] == [
            ("ai-tool", ["zed", "amp"]),
            ("language-pack", []),
            ("pm-tool", ["jira"]),
        ]

    @NOT_WINDOWS
    def test_lists_looks_only_in_the_kind_it_is_given(self, tmp_path: Path) -> None:
        environment = self._load().ToolEnvironment(self._stand_in(tmp_path))
        assert environment.lists("throwaway", RegistryKind.PM_TOOL.value) is False

    @NOT_WINDOWS
    @pytest.mark.parametrize(("name", "expected"), [("throwaway", True), ("absent", False)])
    def test_lists_tells_whether_the_pack_is_in_the_environment(
        self, tmp_path: Path, name: str, expected: bool
    ) -> None:
        assert self._load().ToolEnvironment(self._stand_in(tmp_path)).lists(name) is expected

    @NOT_WINDOWS
    def test_a_child_that_fails_raises_a_called_process_error(self, tmp_path: Path) -> None:
        folder = self._stand_in(tmp_path, body="#!/bin/sh\nexit 3\n")
        with pytest.raises(subprocess.CalledProcessError):
            self._load().ToolEnvironment(folder).listing()

    @NOT_WINDOWS
    def test_main_writes_one_sorted_json_line_and_returns_zero(self, tmp_path: Path) -> None:
        completed = self._run(self._stand_in(tmp_path))
        assert completed.returncode == 0
        lines = completed.stdout.splitlines()
        assert len(lines) == 1
        listing = json.loads(lines[0])
        assert "throwaway" in listing[RegistryKind.LANGUAGE_PACK.value]
        assert lines[0] == json.dumps(listing, sort_keys=True)

    @NOT_WINDOWS
    def test_main_returns_one_when_the_expected_pack_is_absent(self, tmp_path: Path) -> None:
        completed = self._run(self._stand_in(tmp_path), expected="absent")
        assert completed.returncode == 1
        assert "The pack absent is not listed." in completed.stdout

    @NOT_WINDOWS
    def test_main_returns_two_without_the_tool_folder(self) -> None:
        completed = self._run(None)
        assert completed.returncode == 2
        assert "HSCAFFOLD_TOOL_FOLDER is not set." in completed.stdout

    @NOT_WINDOWS
    def test_what_the_child_writes_to_stderr_is_never_read_as_json(self, tmp_path: Path) -> None:
        line = '{"pm-tool": ["jira"], "ai-tool": ["zed", "amp"]}'
        body = f"""#!/bin/sh\necho '{{"language-pack": ["noise"]}}' >&2\necho '{line}'\n"""
        listing = self._load().ToolEnvironment(self._stand_in(tmp_path, body=body)).listing()
        assert [(entry.kind.value, entry.names) for entry in listing] == [
            ("ai-tool", ["zed", "amp"]),
            ("pm-tool", ["jira"]),
        ]

    @NOT_WINDOWS
    def test_the_error_of_a_failing_child_carries_its_exit_code(self, tmp_path: Path) -> None:
        folder = self._stand_in(tmp_path, body="#!/bin/sh\nexit 3\n")
        with pytest.raises(subprocess.CalledProcessError) as raised:
            self._load().ToolEnvironment(folder).listing()
        assert raised.value.returncode == 3

    @NOT_WINDOWS
    def test_a_listing_longer_than_its_timeout_raises_a_timeout_error(self, tmp_path: Path) -> None:
        folder = self._stand_in(tmp_path, body="#!/bin/sh\nexec sleep 30\n")
        module = self._load()
        module.ToolEnvironment.TIMEOUT_S = 0.5
        started_s = time.monotonic()
        with pytest.raises(TimeoutError):
            module.ToolEnvironment(folder).listing()
        assert time.monotonic() - started_s < 10

    def test_the_listing_runs_through_the_registry_listing_runnable(self) -> None:
        source = self.SCRIPT.read_text(encoding="utf-8")
        assert "subprocess.run" not in source
        assert "RegistryListingFactory" in source
