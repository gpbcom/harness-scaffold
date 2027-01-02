from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Dict, Iterator, Optional

import pytest

from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.instruction.extraction.extraction import InstructionExtraction
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.module.adoption.instruction.extraction.extraction import InstructionExtractor
from hscaffold.module.adoption.scan.scan import ProjectScan
from tests.extension.registry.throw_away_package import ThrowAwayPackage

UNREADING_ADAPTER = (
    "from typing import Optional\n"
    "from hscaffold.core.instruction.reader import InstructionReader\n"
    "from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter\n"
    "\n"
    "class UnreadingAdapter(ClaudeCodeAdapter):\n"
    '    ID = "unreading"\n'
    '    INSTRUCTION_PATHS = ("UNREADING.md",)\n'
    "    INSTRUCTION_GLOBS = ()\n"
    "\n"
    "    def instruction_reader(self) -> Optional[InstructionReader]:\n"
    "        return None\n"
)


def a_project(root: Path, files: Dict[str, str]) -> Path:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def scanned(root: Path) -> Optional[ScanResult]:
    return asyncio.run(ProjectScan(root, Registry()).scan())


def snapshot(root: Path) -> Dict[str, bytes]:
    return {str(path.relative_to(root)): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}


@pytest.fixture
def unreading(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    site = tmp_path / "site"
    site.mkdir()
    monkeypatch.syspath_prepend(str(site))
    module = f"{tmp_path.name}_unreading"
    package = ThrowAwayPackage(site, "third-party-unreading").module(module, UNREADING_ADAPTER)
    package.declare(RegistryKind.AI_TOOL.group, "unreading", f"{module}:UnreadingAdapter")
    package.install()
    yield "unreading"
    sys.modules.pop(module, None)


class TestInstructionExtractor:
    def test_a_scan_of_none_gives_an_empty_extraction(self, tmp_path: Path) -> None:
        extraction = InstructionExtractor(tmp_path, Registry()).extract(None, [])
        assert extraction == InstructionExtraction()

    def test_a_scan_without_an_ai_tool_gives_an_empty_extraction(self, tmp_path: Path) -> None:
        extraction = InstructionExtractor(tmp_path, Registry()).extract(ScanResult(root=tmp_path), [])
        assert extraction == InstructionExtraction()

    def test_a_file_claimed_by_two_adapters_is_read_once(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, {"AGENTS.md": "- Run the tests before every commit.\n"})
        scan = scanned(root)
        assert scan is not None
        assert {tool.id for tool in scan.ai_tools} >= {"codex", "cursor"}
        extraction = InstructionExtractor(root, Registry()).extract(scan, [])
        assert extraction.files_read.count("AGENTS.md") == 1
        assert len(extraction.rules) == 1
        assert len(extraction.rules[0].sources) == 1

    def test_an_adapter_without_a_reader_leaves_an_unclaimed_gap_with_its_id(
        self, tmp_path: Path, unreading: str
    ) -> None:
        root = a_project(tmp_path / "project", {"UNREADING.md": "- Prefer small functions.\n"})
        scan = scanned(root)
        assert scan is not None
        extraction = InstructionExtractor(root, Registry()).extract(scan, [])
        unclaimed = [gap for gap in extraction.gaps if gap.reason == InstructionGapReason.UNCLAIMED]
        assert [(gap.path, gap.read_by) for gap in unclaimed] == [("UNREADING.md", unreading)]
        assert extraction.rules == []

    @pytest.mark.parametrize(("path", "tool"), [(".agents/rules/x.md", "antigravity"), ("AGENTS.md", "opencode")])
    def test_antigravity_and_opencode_read_their_files(self, tmp_path: Path, path: str, tool: str) -> None:
        root = a_project(tmp_path, {path: "- Prefer small functions.\n"})
        scan = scanned(root)
        assert scan is not None
        only = scan.model_copy(update={"ai_tools": [found for found in scan.ai_tools if found.id == tool]})
        extraction = InstructionExtractor(root, Registry()).extract(only, [])
        assert extraction.files_read == [path]
        assert [(source.path, source.read_by) for rule in extraction.rules for source in rule.sources] == [(path, tool)]
        assert extraction.gaps == []

    def test_unclaimed_gaps_come_after_the_gaps_of_the_documents(self, tmp_path: Path, unreading: str) -> None:
        root = a_project(tmp_path / "project", {"UNREADING.md": "- Prefer small functions.\n"})
        (root / "CLAUDE.md").write_bytes(b"- Use tabs.\n\xff\xfe\xfa\n")
        scan = scanned(root)
        extraction = InstructionExtractor(root, Registry()).extract(scan, [])
        reasons = [gap.reason for gap in extraction.gaps]
        assert InstructionGapReason.ENCODING in reasons
        assert reasons[-1] == InstructionGapReason.UNCLAIMED

    def test_files_read_lists_what_was_read(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, {"CLAUDE.md": "- Keep functions short.\n", "GEMINI.md": "- Avoid global state.\n"})
        extraction = InstructionExtractor(root, Registry()).extract(scanned(root), [])
        assert sorted(extraction.files_read) == ["CLAUDE.md", "GEMINI.md"]

    def test_nothing_is_written_in_the_project(self, tmp_path: Path) -> None:
        root = a_project(
            tmp_path,
            {"CLAUDE.md": "@AGENT.md\n", "AGENT.md": "- Keep functions short.\n", ".agents/rules/x.md": "- A.\n"},
        )
        before = snapshot(root)
        InstructionExtractor(root, Registry()).extract(scanned(root), [])
        assert snapshot(root) == before

    def test_a_symlinked_file_outside_the_project_is_a_gap_and_the_step_goes_on(self, tmp_path: Path) -> None:
        outside = tmp_path / "outside"
        root = tmp_path / "project"
        outside.mkdir()
        root.mkdir()
        (outside / "AGENTS.md").write_text("- Run the tests before every commit.\n", encoding="utf-8")
        (root / "AGENTS.md").symlink_to(outside / "AGENTS.md")
        (root / ".agents" / "rules").mkdir(parents=True)
        (root / ".agents" / "rules" / "x.md").write_text("- Prefer small functions.\n", encoding="utf-8")
        scan = scanned(root)
        assert scan is not None
        extraction = InstructionExtractor(root, Registry()).extract(scan, [])
        assert "AGENTS.md" not in extraction.files_read
        assert [source.path for rule in extraction.rules for source in rule.sources] == [".agents/rules/x.md"]
        assert ("AGENTS.md", InstructionGapReason.UNREADABLE) in [(gap.path, gap.reason) for gap in extraction.gaps]
