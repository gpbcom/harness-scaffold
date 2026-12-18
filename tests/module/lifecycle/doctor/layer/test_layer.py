from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Tuple

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, VERSION, a_doctor, held_registry, install
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe

PATHS = ["AGENTS.md", "docs/agents.md", "docs/rules.md"]


def a_layer_doctor(roots: ScopeRoots) -> Tuple[Doctor, TtyProbe]:
    """Build a doctor whose only tool is the common layer, with its managed files installed."""
    (roots.project / "harness.yaml").write_text(
        HARNESS_YAML.replace("- id: claude-code", "- id: agents-md"), encoding="utf-8"
    )
    roots.project.mkdir(parents=True, exist_ok=True)
    batch = [
        (
            ManagedFile.model_validate(
                {"path": path, "tool": "agents-md", "kind": ManagedFileKind("rule"), "template": f"rule/{path}.j2"}
            ),
            f"# {path}\n".encode(),
        )
        for path in PATHS
    ]
    Generation(roots.project, AiToolScope.PROJECT, VERSION).generate(batch)
    probe = TtyProbe(interactive=False)
    lookup = FixedLookup(
        {"agents-md": AgentsMdAdapter()},
        roots.project / "templates",
        held_registry(roots.project.parent / "git-site"),
    )
    doctor = Doctor(roots, VERSION, lookup=lookup, console=TerminalConsole(probe=probe))
    return doctor, probe


def collapse(text: str) -> str:
    """Collapse the white space of a text, as the console may wrap lines."""
    return " ".join(text.split())


class TestDoctorCommonLayer:
    def test_the_layer_has_one_ok_line_counting_its_managed_files(self, roots: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_layer_doctor(roots)[0].diagnose())
        line = [check for check in diagnostic.checks if check.subject == "agents-md" and check.status == CheckStatus.OK]
        assert len(line) == 1
        assert line[0].section == CheckSection.PROJECT_SCOPE
        assert line[0].detail == f"common layer, {len(PATHS)} managed files"

    def test_the_layer_is_never_said_not_installed(self, roots: ScopeRoots) -> None:
        doctor, probe = a_layer_doctor(roots)
        diagnostic = asyncio.run(doctor.diagnose())
        assert not [check for check in diagnostic.checks if "not installed on this machine" in check.detail]
        asyncio.run(doctor.doctor())
        assert "not installed on this machine" not in collapse(probe.output.getvalue())

    def test_each_lack_is_one_warning_in_the_order_of_lacks(self, roots: ScopeRoots) -> None:
        doctor, _ = a_layer_doctor(roots)
        lacks = AgentsMdAdapter().lacks()
        diagnostic = asyncio.run(doctor.diagnose())
        warnings = [check for check in diagnostic.checks if check.status == CheckStatus.WARN]
        assert len(lacks) == 10
        assert [(check.subject, check.detail) for check in warnings] == [("agents-md", lack.message) for lack in lacks]

    def test_each_replacement_is_in_the_printed_report(self, roots: ScopeRoots) -> None:
        doctor, probe = a_layer_doctor(roots)
        asyncio.run(doctor.doctor())
        report = collapse(probe.output.getvalue())
        for lack in AgentsMdAdapter().lacks():
            assert collapse(lack.replacement) in report

    def test_the_exit_code_is_the_one_of_a_full_adapter_with_as_many_lacks(
        self, roots: ScopeRoots, tmp_path: Path
    ) -> None:
        lacks: List[Lack] = AgentsMdAdapter().lacks()
        layer_doctor, _ = a_layer_doctor(roots)
        other = ScopeRoots(project=tmp_path / "other-project", home=tmp_path / "other-home")
        other.home.mkdir()
        (other.project).mkdir()
        (other.project / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        install(other.project, AiToolScope.PROJECT)
        full_doctor, _ = a_doctor(other, lacks=lacks)
        layer = asyncio.run(layer_doctor.diagnose())
        full = asyncio.run(full_doctor.diagnose())
        assert layer.warnings == full.warnings == len(lacks)
        assert layer.exit_code == full.exit_code
        assert asyncio.run(layer_doctor.doctor()) == ExitCode.SUCCESS

    def test_a_claude_code_tool_is_reported_as_before(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        tool = [check for check in diagnostic.checks if check.subject == "claude-code"]
        assert [check.detail for check in tool] == ["installed 1.0.0, 2 managed files"]
