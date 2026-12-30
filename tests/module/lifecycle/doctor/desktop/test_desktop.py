from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, VERSION, held_registry
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe

DESKTOP = ("plugin-bundle", "mcp-client", "notify", "scheduled-run", "conversation")


def _report(roots: ScopeRoots, adapter_class: Type[AiToolAdapter]) -> Tuple[List[Lack], str]:
    """Print the report of a project set up for one real adapter, and give its desktop lacks."""
    text = HARNESS_YAML.replace("- id: claude-code\n", f"- id: {adapter_class.ID}\n")
    (roots.project / "harness.yaml").write_text(text, encoding="utf-8")
    absent = Path(roots.project.parent / "absent" / adapter_class.EXECUTABLE)
    adapter = adapter_class(executable=str(absent))
    probe = TtyProbe(interactive=False)
    lookup = FixedLookup(
        {adapter_class.ID: adapter},
        roots.project / "templates",
        held_registry(roots.project.parent / "git-site"),
    )
    doctor = Doctor(roots, VERSION, lookup=lookup, console=TerminalConsole(probe=probe))
    doctor.display(asyncio.run(doctor.diagnose()))
    lacks = [lack for lack in adapter.lacks() if lack.capability.value in DESKTOP]
    return lacks, " ".join(probe.output.getvalue().split())


class TestDoctorDesktopLacks:
    @pytest.mark.parametrize(
        ("adapter_class", "capabilities"),
        [
            (ClaudeCodeAdapter, ["scheduled-run", "conversation"]),
            (CodexAdapter, ["notify", "scheduled-run", "conversation"]),
            (CursorAdapter, list(DESKTOP)),
        ],
    )
    def test_each_desktop_lack_is_printed_with_its_replacement(
        self, healthy: ScopeRoots, adapter_class: Type[AiToolAdapter], capabilities: List[str]
    ) -> None:
        lacks, printed = _report(healthy, adapter_class)

        assert [lack.capability.value for lack in lacks] == capabilities
        for lack in lacks:
            assert " ".join(lack.message.split()) in printed
            assert " ".join(lack.replacement.split()) in printed

    def test_the_report_of_codex_prints_the_line_for_the_person_s_own_configuration(self, healthy: ScopeRoots) -> None:
        _, printed = _report(healthy, CodexAdapter)

        assert CodexAdapter.NOTIFY_LINE in printed
        assert "~/.codex/config.toml" in printed
