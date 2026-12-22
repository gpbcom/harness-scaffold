from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from tests.e2e.packaging.install.helpers import POWERSHELL_SCRIPT, SHELL_SCRIPT, powershell


class TestInstallLint:
    @pytest.mark.parametrize(
        "script", [pytest.param(SHELL_SCRIPT, id="posix"), pytest.param(POWERSHELL_SCRIPT, id="windows")]
    )
    def test_the_script_exists(self, script: Path) -> None:
        assert script.is_file()

    @pytest.mark.parametrize(
        "script", [pytest.param(SHELL_SCRIPT, id="posix"), pytest.param(POWERSHELL_SCRIPT, id="windows")]
    )
    def test_the_script_has_at_most_200_lines(self, script: Path) -> None:
        lines = script.read_text(encoding="utf-8").splitlines()
        assert len(lines) <= 200

    @pytest.mark.parametrize(
        "script", [pytest.param(SHELL_SCRIPT, id="posix"), pytest.param(POWERSHELL_SCRIPT, id="windows")]
    )
    @pytest.mark.parametrize("word", ["python", "GITHUB_TOKEN", "GH_TOKEN", "Authorization", "netrc"])
    def test_the_script_holds_no_python_and_no_credential_word(self, script: Path, word: str) -> None:
        text = script.read_text(encoding="utf-8").lower()
        assert word.lower() not in text

    @pytest.mark.parametrize("script", [pytest.param(SHELL_SCRIPT, id="posix")])
    def test_the_shell_script_starts_with_the_posix_shebang(self, script: Path) -> None:
        first_line = script.read_text(encoding="utf-8").splitlines()[0]
        assert first_line == "#!/bin/sh"

    @pytest.mark.parametrize("script", [pytest.param(SHELL_SCRIPT, id="posix")])
    def test_the_shell_script_stops_on_errors_and_unset_variables(self, script: Path) -> None:
        lines = [line.strip() for line in script.read_text(encoding="utf-8").splitlines()]
        assert "set -eu" in lines

    @pytest.mark.parametrize("script", [pytest.param(SHELL_SCRIPT, id="posix")])
    def test_shellcheck_finds_nothing_in_the_shell_script(self, script: Path) -> None:
        if shutil.which("shellcheck") is None:
            pytest.skip("shellcheck is not on the PATH.")
        result = subprocess.run(
            ["shellcheck", "--shell=sh", str(script)],
            capture_output=True,
            text=True,
            check=False,
            timeout=300,
        )
        assert (result.returncode, result.stdout, result.stderr) == (0, "", "")

    @pytest.mark.parametrize("script", [pytest.param(POWERSHELL_SCRIPT, id="windows")])
    def test_script_analyzer_finds_nothing_in_the_powershell_script(self, script: Path) -> None:
        shell = powershell()
        if shell is None:
            pytest.skip("There is no PowerShell on this machine.")
        probe = subprocess.run(
            [
                shell,
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "if (Get-Module -ListAvailable PSScriptAnalyzer) { 'yes' }",
            ],
            capture_output=True,
            text=True,
            check=False,
            timeout=300,
        )
        if "yes" not in probe.stdout:
            pytest.skip("The PSScriptAnalyzer module is not available.")
        command = (
            f"Invoke-ScriptAnalyzer -Path '{script}' -Severity Warning,Error | "
            "ForEach-Object { '{0}:{1} {2}' -f $_.RuleName, $_.Line, $_.Message }"
        )
        result = subprocess.run(
            [shell, "-NoProfile", "-NonInteractive", "-Command", command],
            capture_output=True,
            text=True,
            check=False,
            timeout=300,
        )
        assert (result.returncode, result.stdout.strip()) == (0, "")

    @pytest.mark.parametrize("script", [pytest.param(POWERSHELL_SCRIPT, id="windows")])
    def test_the_powershell_script_declares_the_add_to_path_switch(self, script: Path) -> None:
        assert "param([switch]$AddToPath)" in script.read_text(encoding="utf-8")
