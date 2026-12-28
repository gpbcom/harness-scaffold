from __future__ import annotations

# Standard library imports
import importlib.util
import re
import shutil
import subprocess
import sys
import sysconfig
import tomllib
from pathlib import Path
from types import ModuleType
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue


class TestQuickStart:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    README: ClassVar[Path] = ROOT / "README.md"
    HOMEBREW: ClassVar[Path] = ROOT / "packaging" / "homebrew" / "README.md"
    INSTALL: ClassVar[Path] = ROOT / "packaging" / "install" / "README.md"
    SUMMARY: ClassVar[Path] = ROOT / "packaging" / "release" / "summary.py"
    TIMEOUT_S: ClassVar[int] = 60

    def _project(self) -> Dict[str, JsonValue]:
        with open(self.ROOT / "pyproject.toml", "rb") as stream:
            return tomllib.load(stream)["project"]

    def _section(self, lines: List[str], marker: str, title: str) -> List[str]:
        """Give the lines under the heading of this level that ends with the title, up to the next one as high."""
        found: List[str] = []
        fenced = False
        inside = False
        for line in lines:
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced and re.match(rf"#{{1,{len(marker)}}} ", line):
                inside = line.startswith(f"{marker} ") and line.rstrip().endswith(title)
                continue
            if inside:
                found.append(line)
        assert found, f"No section named {title!r}."
        return found

    def _quick_start(self) -> List[str]:
        return self._section(self.README.read_text(encoding="utf-8").splitlines(), "##", "Quick start")

    def _blocks(self, lines: List[str]) -> List[Tuple[str, List[str]]]:
        """Give the language and the lines of each fenced code block."""
        blocks: List[Tuple[str, List[str]]] = []
        fenced = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("```"):
                fenced = not fenced
                if fenced:
                    blocks.append((stripped.removeprefix("```").strip(), []))
            elif fenced:
                blocks[-1][1].append(stripped)
        return blocks

    def _commands(self, lines: List[str], languages: Tuple[str, ...] = ()) -> List[str]:
        """Give the commands of the code blocks, of these languages or of every one but ``text``."""
        commands: List[str] = []
        for language, block in self._blocks(lines):
            if language == "text" or (languages and language not in languages):
                continue
            for line in block:
                command = re.split(r"\s+#\s", line)[0].strip().removeprefix("uv run ")
                if command and not command.startswith("#"):
                    commands.append(command)
        return commands

    def _source_command(self, readme: Path, language: str, pattern: str) -> str:
        commands = self._commands(readme.read_text(encoding="utf-8").splitlines(), (language,))
        found = [command for command in commands if re.fullmatch(pattern, command)]
        assert len(found) == 1, f"Expected one line matching {pattern!r} in {readme}, found {found}."
        return found[0]

    def _run(self, arguments: List[str], folder: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            arguments, cwd=folder, capture_output=True, encoding="utf-8", timeout=self.TIMEOUT_S, check=False
        )

    @pytest.fixture
    def release_summary(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("summary", self.SUMMARY)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    @pytest.fixture
    def channel_commands(self, release_summary: ModuleType) -> Dict[str, List[str]]:
        name = self._project()["name"]
        summary_class = release_summary.ReleaseSummary
        summary = summary_class(
            "1.2.3", False, "https://github.com", "gpbcom/harness-scaffold", {"scoop": "gpbcom/scoop-bucket"}
        )
        return {
            "pypi": [f"uv tool install {name}", f"pipx install {name}"],
            "homebrew": [self._source_command(self.HOMEBREW, "bash", r"brew install \S+")],
            "winget": [f"winget install --id {summary_class.IDENTIFIER}"],
            "scoop": [summary.install("scoop").split("; ")[-1]],
            "install-shell": [self._source_command(self.INSTALL, "bash", r"curl -fsSL \S+ \| sh")],
            "install-powershell": [self._source_command(self.INSTALL, "powershell", r"irm \S+ \| iex")],
        }

    @pytest.fixture
    def console_script(self) -> str:
        found = shutil.which("hscaffold", path=str(Path(sys.executable).parent))
        if found is None:
            found = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        if found is None:
            pytest.skip("The console script hscaffold is not installed.")
        return found

    @pytest.mark.parametrize("channel", ["pypi", "homebrew", "winget", "scoop", "install-shell", "install-powershell"])
    def test_the_install_commands_of_a_channel_are_shown(
        self, channel: str, channel_commands: Dict[str, List[str]]
    ) -> None:
        shown = self._commands(self._quick_start())
        assert [command for command in channel_commands[channel] if command not in shown] == []

    def test_the_scoop_bucket_is_added_under_the_name_of_the_program(self) -> None:
        shown = self._commands(self._quick_start())
        assert any(command.startswith("scoop bucket add hscaffold ") for command in shown)

    def test_the_frozen_binaries_link_to_the_releases_page(self) -> None:
        urls = self._project()["urls"]
        assert isinstance(urls, dict)
        releases = f"{urls['Repository']}/releases"
        links = re.findall(r"https://[^\s)<>\"'`\]]+", "\n".join(self._quick_start()))
        assert {link.rstrip(".,;:/") for link in links} & {releases, f"{releases}/latest"}

    @pytest.mark.parametrize("command", ["hscaffold --version", "hscaffold init"])
    def test_the_first_run_step_shows_the_command(self, command: str) -> None:
        assert command in self._commands(self._section(self._quick_start(), "###", "First run"))

    def test_the_version_command_prints_the_version_of_the_project(self, console_script: str, tmp_path: Path) -> None:
        result = self._run([console_script, "--version"], tmp_path)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == f"hscaffold {self._project()['version']}"

    def test_a_version_shown_as_output_is_that_of_the_project(self) -> None:
        shown = [
            line
            for language, block in self._blocks(self._quick_start())
            if language == "text"
            for line in block
            if re.match(r"hscaffold \d", line)
        ]
        assert [line for line in shown if line != f"hscaffold {self._project()['version']}"] == []

    def test_every_command_of_the_quick_start_exists(self, console_script: str, tmp_path: Path) -> None:
        matches = [re.match(r"hscaffold ([a-z][\w-]*)", command) for command in self._commands(self._quick_start())]
        words = sorted({match.group(1) for match in matches if match})
        assert words, "The Quick start shows no hscaffold command."
        unknown = [word for word in words if self._run([console_script, word, "--help"], tmp_path).returncode != 0]
        assert unknown == []
