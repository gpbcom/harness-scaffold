from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
import hscaffold
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.module.adoption.scan.tool.tool import ToolFinder
from hscaffold.module.adoption.scan.tree.tree import ProjectTree

TEMPLATES = Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "ai"
SAMPLES: Dict[str, Dict[str, str]] = {
    "claude-code": {"CLAUDE.md": "claude/instructions.md", ".claude/settings.json": "claude/settings.json"},
    "codex": {
        "AGENTS.md": "codex/AGENTS.md",
        ".codex/config.toml": "codex/config.toml",
        ".codex/hooks.json": "codex/hooks.json",
    },
    "gemini": {"GEMINI.md": "gemini/GEMINI.md", ".gemini/settings.json": "gemini/settings.json"},
    "antigravity": {"AGENTS.md": "antigravity/AGENTS.md", ".agents/hooks.json": "antigravity/hooks.json"},
    "cursor": {
        "AGENTS.md": "cursor/AGENTS.md",
        ".cursor/hooks.json": "cursor/cursor/hooks.json",
        ".grok/hooks/hscaffold.json": "cursor/grok/hooks/hscaffold.json",
        ".grok/config.toml": "cursor/grok/config.toml",
    },
    "opencode": {"AGENTS.md": "opencode/AGENTS.md", "opencode.json": "opencode/opencode.json"},
}
LISTED: Dict[str, Dict[str, int]] = {
    "claude-code": {"CLAUDE.md": 1, ".claude/": 1, ".claude/settings.json": 1},
    "codex": {"AGENTS.md": 1, ".codex/": 2},
    "gemini": {"GEMINI.md": 1, ".gemini/settings.json": 1},
    "antigravity": {"AGENTS.md": 1, ".agents/hooks.json": 1},
    "cursor": {"AGENTS.md": 1, ".cursor/hooks.json": 1, ".grok/hooks/hscaffold.json": 1, ".grok/config.toml": 1},
    "opencode": {"AGENTS.md": 1, "opencode.json": 1},
}


def write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def files_of(root: Path, tool: str) -> List[FileFinding]:
    finder = ToolFinder(Registry(), ProjectTree(root))
    findings = finder.find()
    assert finder.gaps == []
    return next((finding.files for finding in findings if finding.id == tool), [])


class TestToolFinderSetting:
    @pytest.mark.parametrize("tool", list(SAMPLES))
    def test_the_instruction_settings_and_hook_files_of_a_tool_are_listed(self, tmp_path: Path, tool: str) -> None:
        for target, template in SAMPLES[tool].items():
            write(tmp_path, target, (TEMPLATES / template).read_text(encoding="utf-8"))

        files = files_of(tmp_path, tool)

        assert {file.path: file.file_count for file in files} == LISTED[tool]
        assert len(files) == len(LISTED[tool])

    def test_two_settings_files_of_one_sub_folder_are_shown_as_that_folder(self, tmp_path: Path) -> None:
        write(tmp_path, "AGENTS.md", "# Rules\n")
        write(tmp_path, ".grok/hooks/first.json", "{}\n")
        write(tmp_path, ".grok/hooks/second.json", "{}\n")

        files = files_of(tmp_path, "cursor")

        assert {file.path: file.file_count for file in files} == {"AGENTS.md": 1, ".grok/hooks/": 2}

    @pytest.mark.parametrize(
        ("tool", "relative"),
        [
            ("claude-code", ".claude/settings.json"),
            ("gemini", ".gemini/settings.json"),
            ("antigravity", ".agents/hooks.json"),
            ("cursor", ".cursor/hooks.json"),
            ("opencode", "opencode.json"),
        ],
    )
    def test_a_settings_file_that_is_not_json_is_listed_without_being_parsed(
        self, tmp_path: Path, tool: str, relative: str
    ) -> None:
        write(tmp_path, relative, "{not json")

        assert relative in [file.path for file in files_of(tmp_path, tool)]
