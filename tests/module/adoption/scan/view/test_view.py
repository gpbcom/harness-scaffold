from __future__ import annotations

# Standard library imports
import io
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding
from hscaffold.module.adoption.scan.view.view import ScanView

ROOT = Path("/work/acme-api")


def terminal() -> Tuple[TerminalConsole, io.StringIO]:
    out = io.StringIO()
    environment = {"TERM": "dumb", "COLUMNS": "200", "NO_COLOR": "1"}
    probe = ModeProbe(environment=environment, stdout=out, stdin=io.StringIO())
    return TerminalConsole(probe=probe), out


def shown(result: ScanResult) -> List[str]:
    console, out = terminal()
    ScanView(console).display(result)
    return [line.rstrip() for line in out.getvalue().splitlines()]


def row(lines: List[str], label: str) -> str:
    matching = [line for line in lines if line.startswith(f"{label}:")]
    assert len(matching) == 1, f"expected one row {label!r} in {lines}"
    return matching[0][len(label) + 1 :].strip()


def an_empty_result() -> ScanResult:
    return ScanResult(root=ROOT)


def a_full_result() -> ScanResult:
    python = LanguageFinding(
        id="python", name="Python", folders=["."], package_manager="uv", config_files=["pyproject.toml"]
    )
    typescript = LanguageFinding(
        id="typescript", name="TypeScript", folders=["web"], package_manager="pnpm", config_files=["tsconfig.json"]
    )
    return ScanResult(
        root=ROOT,
        duration_s=1.44,
        languages=[python, typescript],
        host=HostFinding(
            adapter_id="github", adapter_name="GitHub", remote="origin", address="github.com/acme/acme-api"
        ),
        ci_files=[FileFinding(path=".github/workflows/ci.yml"), FileFinding(path=".github/workflows/release.yml")],
        hooks=[FileFinding(path=".pre-commit-config.yaml")],
        code_owners=[FileFinding(path=".github/CODEOWNERS")],
        ai_tools=[
            ToolFinding(id="claude", name="Claude Code", files=[FileFinding(path="CLAUDE.md")]),
            ToolFinding(id="cursor", name="Cursor", files=[FileFinding(path=".cursor/rules", file_count=3)]),
        ],
    )


class TestScanView:
    def test_a_scan_view_is_a_terminal_view(self) -> None:
        assert issubclass(ScanView, TerminalView)

    def test_a_full_result_prints_the_header_then_the_scanned_line(self) -> None:
        lines = shown(a_full_result())
        assert lines[0] == "adopt: acme-api  [1/4 Scan]"
        assert "Scanned /work/acme-api in 1.4 s. Nothing was written." in lines

    def test_a_full_result_prints_every_row(self) -> None:
        lines = shown(a_full_result())
        assert row(lines, "Languages") == "Python (uv), TypeScript (pnpm)"
        assert row(lines, "Git host") == "GitHub (origin: github.com/acme/acme-api)"
        assert row(lines, "CI") == ".github/workflows/ci.yml, .github/workflows/release.yml"
        assert row(lines, "Hooks") == ".pre-commit-config.yaml"
        assert row(lines, "Code owners") == ".github/CODEOWNERS"
        assert row(lines, "AI tool files") == "CLAUDE.md, .cursor/rules/ (3 files)"
        assert row(lines, "Specifications") == "none"

    def test_a_language_without_a_manager_prints_its_name_alone(self) -> None:
        result = ScanResult(root=ROOT, languages=[LanguageFinding(id="go", name="Go", folders=["."])])
        assert row(shown(result), "Languages") == "Go"

    def test_a_result_with_no_front_end_has_no_gui_row(self) -> None:
        lines = shown(a_full_result())
        assert not [line for line in lines if line.startswith("GUI")]

    @pytest.mark.parametrize(
        "label", ["Languages", "Git host", "CI", "Hooks", "Code owners", "AI tool files", "Specifications"]
    )
    def test_a_part_with_nothing_prints_none(self, label: str) -> None:
        assert row(shown(an_empty_result()), label) == "none"

    def test_a_host_with_no_remote_prints_plain_git(self) -> None:
        result = ScanResult(root=ROOT, host=HostFinding())
        assert row(shown(result), "Git host") == "plain Git"

    def test_a_remote_no_adapter_claims_prints_plain_git_with_its_address(self) -> None:
        host = HostFinding(remote="origin", address="git.example.org/team/app")
        result = ScanResult(root=ROOT, host=host)
        assert row(shown(result), "Git host") == "plain Git (origin: git.example.org/team/app)"

    def test_a_part_that_failed_and_found_nothing_prints_not_scanned(self) -> None:
        gaps = [
            ScanGap(kind=GapKind.NOT_SCANNED, part=ScanPart.GIT_HOST, subject="github", reason="no adapter answered"),
            ScanGap(kind=GapKind.NOT_SCANNED, part=ScanPart.HOOK, subject="hooks", reason="the reader failed"),
        ]
        lines = shown(ScanResult(root=ROOT, gaps=gaps))
        assert row(lines, "Git host") == "not scanned"
        assert row(lines, "CI") == "not scanned"
        assert row(lines, "Hooks") == "not scanned"
        assert row(lines, "Languages") == "none"

    def test_a_not_scanned_gap_is_listed_under_not_read_with_its_adapter_and_reason(self) -> None:
        gap = ScanGap(kind=GapKind.NOT_SCANNED, part=ScanPart.GIT_HOST, subject="github", reason="no adapter answered")
        lines = shown(ScanResult(root=ROOT, gaps=[gap]))
        assert "Not read" in " ".join(lines)
        warnings = [line for line in lines if "warning" in line]
        assert len(warnings) == 1
        assert warnings[0].endswith("github: not scanned: no adapter answered")

    def test_an_unreadable_file_is_listed_under_not_read_with_its_reason(self) -> None:
        gap = ScanGap(kind=GapKind.NOT_READ, part=ScanPart.FILE, subject="CLAUDE.md", reason="permission denied")
        lines = shown(ScanResult(root=ROOT, gaps=[gap]))
        index = next(number for number, line in enumerate(lines) if "Not read" in line)
        assert lines[index + 1].endswith("CLAUDE.md: permission denied")
        assert "not scanned" not in lines[index + 1]

    def test_a_result_without_a_gap_has_no_not_read_section(self) -> None:
        lines = shown(a_full_result())
        assert not [line for line in lines if line.strip() == "Not read"]
        assert not [line for line in lines if "warning" in line]

    def test_the_rules_section_lists_what_will_be_read(self) -> None:
        text = "\n".join(shown(a_full_result()))
        assert "Will be read for rules" in text
        for label in ("AI tool instructions", "Linter and formatter", "CI, hooks, owners", "Branch protection"):
            assert label in text
        assert "pyproject.toml" in text
        assert "tsconfig.json" in text

    def test_branch_protection_is_skipped_as_the_scan_makes_no_network_call(self) -> None:
        lines = shown(a_full_result())
        protection = [line for line in lines if "Branch protection" in line]
        assert len(protection) == 1
        assert "skipped, the scan makes no network call" in protection[0]

    def test_a_file_shared_by_two_tools_is_printed_once(self) -> None:
        shared = FileFinding(path="AGENTS.md")
        tools = [
            ToolFinding(id="codex", name="Codex", files=[shared]),
            ToolFinding(id="cursor", name="Cursor", files=[shared]),
        ]
        lines = shown(ScanResult(root=ROOT, ai_tools=tools))
        assert row(lines, "AI tool files") == "AGENTS.md"

    def test_paths_are_printed_with_forward_slashes_only(self) -> None:
        result = ScanResult(
            root=ROOT,
            ci_files=[FileFinding(path=".github/workflows/ci.yml")],
            ai_tools=[ToolFinding(id="cursor", name="Cursor", files=[FileFinding(path=".cursor/rules", file_count=2)])],
        )
        lines = shown(result)
        assert "\\" not in "\n".join(lines)
        assert "Scanned /work/acme-api in 0.0 s. Nothing was written." in lines
        assert row(lines, "CI") == ".github/workflows/ci.yml"
        assert row(lines, "AI tool files") == ".cursor/rules/ (2 files)"
