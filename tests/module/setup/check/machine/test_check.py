from __future__ import annotations

# Standard library imports
import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.result import CheckResult
from hscaffold.module.setup.check.machine.machine import MachineCheck
from hscaffold.module.setup.exception import SESetupFolderUnwritableError, SESetupGitMissingError
from tests.module.lifecycle.tty import TtyProbe

NAMES = ["Operating system", "Terminal", "Git", "Write access"]
NOT_ROOT = pytest.mark.skipif(
    sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
    reason="needs a non-root POSIX user",
)


def snapshot(folder: Path) -> List[str]:
    return sorted(str(path.relative_to(folder)) for path in folder.rglob("*"))


def checked(folder: Path, environment: Optional[Dict[str, str]] = None, interactive: bool = True) -> List[CheckResult]:
    return asyncio.run(MachineCheck(folder, TtyProbe(interactive=interactive), environment=environment).check())


def by_name(results: List[CheckResult], name: str) -> CheckResult:
    return next(result for result in results if result.name == name)


class TestMachineCheck:
    def test_four_required_results_come_in_order(self, tmp_path: Path) -> None:
        results = checked(tmp_path)
        assert [result.name for result in results] == NAMES
        assert all(result.required for result in results)

    def test_the_operating_system_names_the_system(self, tmp_path: Path) -> None:
        result = by_name(checked(tmp_path), "Operating system")
        assert result.status == CheckStatus.OK
        assert result.detail

    def test_the_terminal_reports_the_width_and_plain_colour_from_the_probe(self, tmp_path: Path) -> None:
        result = by_name(checked(tmp_path), "Terminal")
        assert result.status == CheckStatus.OK
        assert "120" in result.detail
        assert "interactive" in result.detail
        assert "plain" in result.detail

    def test_a_terminal_that_is_not_interactive_is_reported(self, tmp_path: Path) -> None:
        result = by_name(checked(tmp_path, interactive=False), "Terminal")
        assert "not interactive" in result.detail or "non-interactive" in result.detail

    def test_git_is_found_with_its_version(self, tmp_path: Path) -> None:
        result = by_name(checked(tmp_path), "Git")
        assert result.status == CheckStatus.OK
        assert any(char.isdigit() for char in result.detail)

    def test_git_missing_from_the_path_fails_with_not_found(self, tmp_path: Path) -> None:
        result = by_name(checked(tmp_path, environment={"PATH": ""}), "Git")
        assert result.status == CheckStatus.FAIL
        assert result.detail == "not found"

    def test_a_writable_folder_passes_and_is_named(self, tmp_path: Path) -> None:
        result = by_name(checked(tmp_path), "Write access")
        assert result.status == CheckStatus.OK
        assert str(tmp_path) in result.detail

    def test_a_folder_that_does_not_exist_uses_its_nearest_existing_parent(self, tmp_path: Path) -> None:
        folder = tmp_path / "a" / "b"
        assert by_name(checked(folder), "Write access").status == CheckStatus.OK
        assert not (tmp_path / "a").exists()

    @NOT_ROOT
    def test_an_unwritable_folder_fails(self, tmp_path: Path) -> None:
        folder = tmp_path / "locked"
        folder.mkdir()
        folder.chmod(0o500)
        try:
            assert by_name(checked(folder), "Write access").status == CheckStatus.FAIL
        finally:
            folder.chmod(0o700)

    def test_the_check_writes_nothing(self, tmp_path: Path) -> None:
        before = snapshot(tmp_path)
        checked(tmp_path)
        assert snapshot(tmp_path) == before

    def test_require_returns_when_nothing_required_failed(self, tmp_path: Path) -> None:
        check = MachineCheck(tmp_path, TtyProbe())
        check.require(asyncio.run(check.check()))

    def test_require_raises_when_git_is_missing(self, tmp_path: Path) -> None:
        check = MachineCheck(tmp_path, TtyProbe(), environment={"PATH": ""})
        with pytest.raises(SESetupGitMissingError) as caught:
            check.require(asyncio.run(check.check()))
        assert caught.value.cause == "Git was not found."
        assert caught.value.action == "Install Git, then run `hscaffold init` again."

    @NOT_ROOT
    def test_require_raises_naming_an_unwritable_folder(self, tmp_path: Path) -> None:
        folder = tmp_path / "locked"
        folder.mkdir()
        folder.chmod(0o500)
        try:
            check = MachineCheck(folder, TtyProbe())
            with pytest.raises(SESetupFolderUnwritableError) as caught:
                check.require(asyncio.run(check.check()))
            assert str(folder) in caught.value.cause
        finally:
            folder.chmod(0o700)
