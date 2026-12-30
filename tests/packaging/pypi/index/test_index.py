from __future__ import annotations

import ast
import asyncio
import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional

import pytest

from hscaffold.core.http.exception import SEHttpError, SEHttpUnreachable
from tests.packaging.pypi.index.stand_in_index import StandInIndex


class TestPackageIndex:
    ROOT = Path(__file__).resolve().parents[4]
    SCRIPT = ROOT / "packaging" / "pypi" / "index.py"

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("index", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _run(self, index_url: str, version: Optional[str], tmp_path: Path) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process with the environment variables of its interface."""
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env["HSCAFFOLD_PACKAGE_INDEX"] = index_url
        env["GITHUB_OUTPUT"] = str(tmp_path / "output.txt")
        env["GITHUB_STEP_SUMMARY"] = str(tmp_path / "summary.md")
        if version is not None:
            env["HSCAFFOLD_RELEASE_VERSION"] = version
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)], env=env, capture_output=True, text=True, check=False, timeout=60
        )

    def test_the_release_url_is_joined_without_a_doubled_slash(self) -> None:
        index = self._module().PackageIndex("https://example.org/")
        assert index.release_url("1.2.3") == "https://example.org/pypi/harness-scaffold/1.2.3/json"

    def test_the_default_name_and_timeout_are_kept(self) -> None:
        index = self._module().PackageIndex("https://example.org")
        assert index.name == "harness-scaffold"
        assert index.timeout_s == 10.0

    def test_a_name_and_a_timeout_can_be_given(self) -> None:
        index = self._module().PackageIndex("https://example.org", name="other", timeout_s=2.5)
        assert index.name == "other"
        assert index.timeout_s == 2.5

    def test_a_version_answered_with_200_is_on_the_index(self) -> None:
        with StandInIndex({"/pypi/harness-scaffold/1.0.0/json": 200}) as stand_in:
            assert asyncio.run(self._module().PackageIndex(stand_in.url).has("1.0.0")) is True

    def test_a_version_answered_with_404_is_not_on_the_index(self) -> None:
        with StandInIndex({}) as stand_in:
            assert asyncio.run(self._module().PackageIndex(stand_in.url).has("1.0.0")) is False

    def test_has_asks_the_exact_path(self) -> None:
        with StandInIndex({}) as stand_in:
            asyncio.run(self._module().PackageIndex(stand_in.url).has("1.0.0"))
            assert stand_in.paths == ["/pypi/harness-scaffold/1.0.0/json"]

    def test_a_server_error_is_raised_with_its_cause_and_action(self) -> None:
        with StandInIndex({"/pypi/harness-scaffold/1.0.0/json": 500}) as stand_in:
            index = self._module().PackageIndex(stand_in.url)
            with pytest.raises(SEHttpError) as raised:
                asyncio.run(index.has("1.0.0"))
        assert not isinstance(raised.value, SEHttpUnreachable)
        assert raised.value.cause == f"The index {index.url} answered 500."
        assert raised.value.action == "Try again later."

    def test_a_closed_port_is_unreachable(self) -> None:
        stand_in = StandInIndex()
        stand_in.start()
        url = stand_in.url
        stand_in.close()
        with pytest.raises(SEHttpUnreachable):
            asyncio.run(self._module().PackageIndex(url, timeout_s=2.0).has("1.0.0"))

    def test_the_script_imports_no_urllib(self) -> None:
        imported: List[str] = []
        for node in ast.walk(ast.parse(self.SCRIPT.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                imported.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.append(node.module or "")
        assert [name for name in imported if name.split(".")[0] == "urllib"] == []

    @pytest.mark.parametrize(
        ("exists", "sentence"),
        [
            (True, "Version 1.0.0 of harness-scaffold already exists on https://x.org: nothing is published."),
            (False, "Version 1.0.0 of harness-scaffold is not on https://x.org yet: it is published."),
        ],
    )
    def test_the_report_sentences_are_exact(self, exists: bool, sentence: str) -> None:
        assert self._module().PackageIndex("https://x.org").report("1.0.0", exists) == sentence

    def test_an_unset_version_gives_2_and_its_sentence(self, tmp_path: Path) -> None:
        result = self._run("http://127.0.0.1:1", None, tmp_path)
        assert result.returncode == 2
        assert result.stdout.strip() == "HSCAFFOLD_RELEASE_VERSION is not set."

    def test_a_version_present_gives_0_and_is_written_to_both_files(self, tmp_path: Path) -> None:
        with StandInIndex({"/pypi/harness-scaffold/1.0.0/json": 200}) as stand_in:
            result = self._run(stand_in.url, "1.0.0", tmp_path)
            report = f"Version 1.0.0 of harness-scaffold already exists on {stand_in.url}: nothing is published."
        assert result.returncode == 0
        assert result.stdout == report + "\n"
        assert (tmp_path / "output.txt").read_text(encoding="utf-8") == "exists=true\n"
        assert (tmp_path / "summary.md").read_text(encoding="utf-8") == report + "\n"

    def test_a_version_absent_gives_exists_false(self, tmp_path: Path) -> None:
        with StandInIndex({}) as stand_in:
            result = self._run(stand_in.url, "1.0.0", tmp_path)
        assert result.returncode == 0
        assert (tmp_path / "output.txt").read_text(encoding="utf-8") == "exists=false\n"

    def test_an_index_answering_500_gives_1_and_its_sentence(self, tmp_path: Path) -> None:
        with StandInIndex({"/pypi/harness-scaffold/1.0.0/json": 500}) as stand_in:
            result = self._run(stand_in.url, "1.0.0", tmp_path)
            url = stand_in.url
        assert result.returncode == 1
        assert result.stdout.strip() == f"The index {url} could not be read."

    def test_an_index_that_cannot_be_reached_gives_1_and_its_sentence(self, tmp_path: Path) -> None:
        stand_in = StandInIndex()
        stand_in.start()
        url = stand_in.url
        stand_in.close()
        result = self._run(url, "1.0.0", tmp_path)
        assert result.returncode == 1
        assert result.stdout.strip() == f"The index {url} could not be read."

    def test_two_runs_on_the_same_input_write_the_same_stdout(self, tmp_path: Path) -> None:
        statuses: Dict[str, int] = {"/pypi/harness-scaffold/1.0.0/json": 200}
        with StandInIndex(statuses) as stand_in:
            first = self._run(stand_in.url, "1.0.0", tmp_path)
            second = self._run(stand_in.url, "1.0.0", tmp_path)
        assert first.returncode == second.returncode == 0
        assert first.stdout == second.stdout
