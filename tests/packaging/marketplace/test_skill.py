from __future__ import annotations

import hashlib
import importlib.util
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Pattern, Set

import pytest


class TestSkill:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]
    SCRIPT: ClassVar[Path] = ROOT / "packaging" / "marketplaces" / "plugin.py"
    VERSION: ClassVar[str] = "1.2.3"
    SHA256: ClassVar[str] = hashlib.sha256(b"the stand-in wheel").hexdigest()
    WHEEL: ClassVar[str] = f"harness_scaffold-{VERSION}-py3-none-any.whl"
    URL: ClassVar[str] = f"https://github.com/gpbcom/harness-scaffold/releases/download/v{VERSION}/{WHEEL}"
    INSTALL: ClassVar[str] = "hscaffold-install"
    SETUP: ClassVar[str] = "hscaffold-setup"
    BLOCK_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"^[ \t]*```shell[ \t]*\n(.*?)^[ \t]*```[ \t]*$", re.MULTILINE | re.DOTALL
    )
    INSTALL_PHRASES: ClassVar[List[str]] = [
        "hscaffold --version",
        f"older than {VERSION}",
        URL,
        f"The SHA-256 checksum of the wheel is `{SHA256}`.",
        "uv tool install",
        "pipx install",
        "In one message",
        "ask the person",
        "wait for their answer",
        "never take silence or an earlier message as a yes",
        "install nothing",
        "both values",
        "the binaries of each GitHub release, the Homebrew tap, winget, Scoop",
        "show its output as it is",
        "scripts/wheel.py",
    ]
    SETUP_PHRASES: ClassVar[List[str]] = [
        "hscaffold --version",
        f"older than {VERSION}",
        "hscaffold-install",
        "In one message",
        "one confirmation",
        "wait for their answer",
        "never take silence or an earlier message as a yes",
        "hscaffold doctor",
        "show both outputs as they are",
        "reload the app's MCP servers",
        "harness.yaml",
        "no source file",
        "hscaffold adopt --scan-only",
        "one summary",
        "one question at a time",
        "the recommended answer first",
        "the preview",
        "hscaffold init --config <answers>",
        "outside the project's folder",
        "Never ask for a token, a password or any other credential in the chat",
        "keyring",
        "`hscaffold credentials set <name>`",
        "in a terminal",
        "the sign-in of the host's own tool",
        "hscaffold upgrade",
        "nothing without the person's approval",
    ]
    INSTALL_LINES: ClassVar[Set[str]] = {
        "hscaffold --version",
        "uv tool dir",
        "pipx environment --value PIPX_HOME",
        "uv run --no-project python <skill folder>/scripts/wheel.py",
        "python3 <skill folder>/scripts/wheel.py",
    }
    SETUP_LINES: ClassVar[Set[str]] = {
        "hscaffold --version",
        "hscaffold doctor",
        "hscaffold adopt --scan-only",
        "hscaffold init --config <answers>",
        "hscaffold adopt",
        "hscaffold upgrade",
    }

    def _texts(self, tmp_path: Path) -> Dict[str, str]:
        """Return the filled text of each skill of the bundle, by name, built from the real templates."""
        spec = importlib.util.spec_from_file_location("marketplace_plugin", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        checksums = tmp_path / "SHA256SUMS"
        checksums.write_text(f"{self.SHA256}  {self.WHEEL}\n", encoding="utf-8")
        plugin = module.MarketplacePlugin(self.VERSION, checksums)
        return {skill.name: skill.text for skill in plugin.skills()}

    def _shell_lines(self, text: str) -> List[str]:
        """Return the lines inside the ``shell`` fences of a skill, indented fences included."""
        blocks = self.BLOCK_PATTERN.findall(text)
        return [line.strip() for block in blocks for line in block.splitlines() if line.strip()]

    @pytest.mark.parametrize("phrase", INSTALL_PHRASES)
    def test_the_install_skill_says(self, phrase: str, tmp_path: Path) -> None:
        assert phrase in " ".join(self._texts(tmp_path)[self.INSTALL].split())

    @pytest.mark.parametrize("phrase", SETUP_PHRASES)
    def test_the_setup_skill_says(self, phrase: str, tmp_path: Path) -> None:
        assert phrase in " ".join(self._texts(tmp_path)[self.SETUP].split())

    def test_the_install_skill_runs_exactly_the_pinned_lines(self, tmp_path: Path) -> None:
        assert set(self._shell_lines(self._texts(tmp_path)[self.INSTALL])) == self.INSTALL_LINES

    def test_the_setup_skill_runs_exactly_the_pinned_hscaffold_lines(self, tmp_path: Path) -> None:
        lines = self._shell_lines(self._texts(tmp_path)[self.SETUP])

        assert {line for line in lines if line.startswith("hscaffold")} == self.SETUP_LINES

    @pytest.mark.parametrize("name", [INSTALL, SETUP])
    def test_no_line_of_a_skill_skips_a_confirmation(self, name: str, tmp_path: Path) -> None:
        lines = self._texts(tmp_path)[name].splitlines()

        assert [line for line in lines if "--yes" in line] == []
