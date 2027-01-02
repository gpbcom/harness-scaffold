from __future__ import annotations

# Standard library imports
import logging
import os
import sys
from pathlib import Path
from typing import Iterator, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding
from hscaffold.module.adoption.scan.tool.tool import ToolFinder
from hscaffold.module.adoption.scan.tree.tree import ProjectTree
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestToolFinder:
    SECRET = "sk-ant-api03-Zq8vT1mN4xR7bW2kL9pD5sH3"
    ADAPTER_SOURCE = (
        "from pathlib import Path\n"
        "from typing import List\n"
        "from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter\n"
        "\n"
        "class MineAdapter(ClaudeCodeAdapter):\n"
        '    ID = "mine"\n'
        '    DISPLAY_NAME = "Mine"\n'
        "\n"
        "    def instruction_files(self, root: Path) -> List[Path]:\n"
        '        return [path for path in [root / "MINE.md"] if path.exists()]\n'
        "\n"
        "class NamelessAdapter(MineAdapter):\n"
        '    ID = "nameless"\n'
        '    DISPLAY_NAME = ""\n'
        "\n"
        "    def instruction_files(self, root: Path) -> List[Path]:\n"
        '        return [path for path in [root / "NAMELESS.md"] if path.exists()]\n'
        "\n"
        "class BrokenAdapter(MineAdapter):\n"
        '    ID = "broken"\n'
        '    DISPLAY_NAME = "Broken"\n'
        "\n"
        "    def instruction_files(self, root: Path) -> List[Path]:\n"
        '        raise RuntimeError("the adapter is broken")\n'
    )

    @pytest.fixture
    def site(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
        site = tmp_path / "site"
        site.mkdir()
        monkeypatch.syspath_prepend(str(site))
        yield site
        root = str(site.resolve())
        for name, module in list(sys.modules.items()):
            file = getattr(module, "__file__", None)
            if file and str(Path(file).resolve()).startswith(root):
                del sys.modules[name]

    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        project = tmp_path / "project"
        project.mkdir()
        return project

    def _install(self, site: Path) -> None:
        module = f"{site.parent.name}_adapters"
        group = RegistryKind.AI_TOOL.group
        package = ThrowAwayPackage(site, "third-party-adapters").module(module, self.ADAPTER_SOURCE)
        package.declare(group, "mine", f"{module}:MineAdapter")
        package.declare(group, "nameless", f"{module}:NamelessAdapter")
        package.declare(group, "broken", f"{module}:BrokenAdapter")
        package.install()

    def _by_id(self, findings: List[ToolFinding], tool: str) -> ToolFinding:
        return next(finding for finding in findings if finding.id == tool)

    def test_claude_md_and_the_claude_folder_are_found_with_their_file_count(self, project: Path) -> None:
        (project / "CLAUDE.md").write_text("# Rules\n", encoding="utf-8")
        (project / ".claude").mkdir()
        (project / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
        (project / ".claude" / "notes.md").write_text("notes", encoding="utf-8")
        finding = self._by_id(ToolFinder(Registry(), ProjectTree(project)).find(), "claude-code")
        assert finding.name == "Claude Code"
        counts = {file.path: file.file_count for file in finding.files}
        assert counts == {"CLAUDE.md": 1, ".claude/": 2, ".claude/settings.json": 1}
        assert {file.found_by for file in finding.files} == {"Claude Code"}

    def test_a_project_without_instruction_files_has_no_tool(self, project: Path) -> None:
        finder = ToolFinder(Registry(), ProjectTree(project))
        assert "claude-code" not in [finding.id for finding in finder.find()]
        assert finder.gaps == []

    def test_a_third_party_adapter_is_found_like_a_shipped_one(self, site: Path, project: Path) -> None:
        self._install(site)
        (project / "MINE.md").write_text("# Mine\n", encoding="utf-8")
        finding = self._by_id(ToolFinder(Registry(), ProjectTree(project)).find(), "mine")
        assert finding.name == "Mine"
        assert [file.path for file in finding.files] == ["MINE.md"]

    def test_an_adapter_with_no_display_name_is_named_by_its_registered_name(self, site: Path, project: Path) -> None:
        self._install(site)
        (project / "NAMELESS.md").write_text("# Nameless\n", encoding="utf-8")
        finding = self._by_id(ToolFinder(Registry(), ProjectTree(project)).find(), "nameless")
        assert finding.name == "nameless"

    def test_an_adapter_that_raises_is_a_gap_and_the_others_are_still_listed(self, site: Path, project: Path) -> None:
        self._install(site)
        (project / "MINE.md").write_text("# Mine\n", encoding="utf-8")
        finder = ToolFinder(Registry(), ProjectTree(project))
        findings = finder.find()
        assert "mine" in [finding.id for finding in findings]
        assert "broken" not in [finding.id for finding in findings]
        assert [(gap.kind, gap.part, gap.subject) for gap in finder.gaps] == [
            (GapKind.NOT_SCANNED, ScanPart.AI_TOOL, "broken")
        ]

    @pytest.mark.skipif(sys.platform == "win32" or os.geteuid() == 0, reason="Windows or root reads every file")
    def test_an_unreadable_instruction_file_is_a_gap_of_the_tree(self, project: Path) -> None:
        file = project / "CLAUDE.md"
        file.write_text("# Rules\n", encoding="utf-8")
        file.chmod(0o000)
        try:
            tree = ProjectTree(project)
            ToolFinder(Registry(), tree).find()
            gaps = [gap for gap in tree.gaps if "CLAUDE.md" in gap.subject]
        finally:
            file.chmod(0o644)
        assert [(gap.kind, gap.part) for gap in gaps] == [(GapKind.NOT_READ, ScanPart.FILE)]

    def test_a_secret_in_an_instruction_file_is_in_neither_the_finding_nor_the_log(
        self, project: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        (project / "CLAUDE.md").write_text(f"# Rules\nANTHROPIC_API_KEY={self.SECRET}\n", encoding="utf-8")
        caplog.set_level(logging.DEBUG)
        finder = ToolFinder(Registry(), ProjectTree(project))
        findings = finder.find()
        assert "claude-code" in [finding.id for finding in findings]
        dumped = "".join(finding.model_dump_json() for finding in findings)
        dumped += "".join(gap.model_dump_json() for gap in finder.gaps)
        assert self.SECRET not in dumped
        assert self.SECRET not in caplog.text
