from __future__ import annotations

import asyncio
import json
from typing import Dict, List, Tuple

from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.safety.mcp.enums import McpFindingKind, McpServerOwner
from hscaffold.model.engine.managed.safety.mcp.finding.finding import McpFinding
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.module.lifecycle.doctor.helpers import VERSION, held_registry, install
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe

MCP_PATH = ".mcp.json"
HARNESS_SERVER: Dict[str, JsonValue] = {"command": "npx", "args": ["@acme/tools@1.2.3"]}
UNPINNED: Dict[str, JsonValue] = {"command": "npx", "args": ["team-tools"]}
PLAIN_HTTP: Dict[str, JsonValue] = {"url": "http://mcp.example.com/mcp"}
TOKEN = "ghp_abcdefghijklmnopqrstuvwxyzabcdefghij"
CREDENTIAL: Dict[str, JsonValue] = {"command": "npx", "args": ["@team/tools@1.2.3"], "env": {"GITHUB_TOKEN": TOKEN}}


def _install_mcp(roots: ScopeRoots) -> None:
    """Install the harness's part of ``.mcp.json`` with a real generation."""
    content = json.dumps({"mcpServers": {"acme": HARNESS_SERVER}}, indent=2) + "\n"
    install(roots.project, AiToolScope.PROJECT, {MCP_PATH: content.encode("utf-8")})


def _add_team_servers(roots: ScopeRoots, servers: Dict[str, JsonValue]) -> None:
    """Add the team's servers to ``.mcp.json``, beside the harness's."""
    file = roots.project / MCP_PATH
    data = json.loads(file.read_text(encoding="utf-8"))
    data["mcpServers"].update(servers)
    file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _doctor(roots: ScopeRoots) -> Tuple[Doctor, TtyProbe]:
    """Build a doctor on real folders, whose MCP check has no terminal, as in CI."""
    probe = TtyProbe(interactive=False)
    console = TerminalConsole(probe=probe)
    lookup = FixedLookup(
        {"claude-code": EchoAdapter((), None, ())},
        roots.project / "templates",
        held_registry(roots.project.parent / "git-site"),
    )
    doctor = Doctor(roots, VERSION, lookup=lookup, console=console, mcp_check=McpServerCheck(console=console))
    return doctor, probe


def _diagnose(roots: ScopeRoots) -> Diagnostic:
    """Diagnose the project."""
    return asyncio.run(_doctor(roots)[0].diagnose())


def _findings(roots: ScopeRoots, names: List[str]) -> List[McpFinding]:
    """Return the findings the real MCP check gives for the named team servers."""
    check = McpServerCheck(console=TerminalConsole(probe=TtyProbe(interactive=False)))
    text = (roots.project / MCP_PATH).read_text(encoding="utf-8")
    servers = check.servers(MCP_PATH, text, McpServerOwner.TEAM)
    return [finding for server in servers if server.name in names for finding in check.check(server)]


def _warnings(diagnostic: Diagnostic) -> List[DoctorCheck]:
    """Return the warnings of the drift section, where the MCP findings are listed."""
    return [
        check for check in diagnostic.checks if check.section == CheckSection.DRIFT and check.status == CheckStatus.WARN
    ]


def _drifted(diagnostic: Diagnostic) -> List[DoctorCheck]:
    """Return the drift failures of ``.mcp.json``."""
    return [
        check
        for check in diagnostic.checks
        if check.section == CheckSection.DRIFT and check.status == CheckStatus.FAIL and check.subject == MCP_PATH
    ]


class TestDoctorMcp:
    def test_each_finding_of_a_team_server_is_one_warning_naming_the_server(self, healthy: ScopeRoots) -> None:
        _install_mcp(healthy)
        _add_team_servers(healthy, {"team-runner": UNPINNED, "team-web": PLAIN_HTTP})
        findings = _findings(healthy, ["team-runner", "team-web"])
        warnings = _warnings(_diagnose(healthy))
        assert {McpFindingKind.UNPINNED_PACKAGE, McpFindingKind.NOT_HTTPS} <= {finding.kind for finding in findings}
        assert len(warnings) == len(findings)
        for finding in findings:
            assert any(finding.what in check.detail and finding.server in check.detail for check in warnings)

    def test_the_fix_names_the_pin_and_the_https_address(self, healthy: ScopeRoots) -> None:
        _install_mcp(healthy)
        _add_team_servers(healthy, {"team-runner": UNPINNED, "team-web": PLAIN_HTTP})
        warnings = _warnings(_diagnose(healthy))
        assert any("team-runner" in check.detail and "pin" in (check.fix or "").lower() for check in warnings)
        assert any("team-web" in check.detail and "https" in (check.fix or "").lower() for check in warnings)

    def test_a_literal_credential_is_fixed_by_a_reference_and_never_printed(self, healthy: ScopeRoots) -> None:
        _install_mcp(healthy)
        _add_team_servers(healthy, {"team-secret": CREDENTIAL})
        doctor, probe = _doctor(healthy)
        diagnostic = asyncio.run(doctor.diagnose())
        doctor.display(diagnostic)
        warnings = _warnings(diagnostic)
        assert any("team-secret" in check.detail and "environment" in (check.fix or "").lower() for check in warnings)
        assert TOKEN not in probe.output.getvalue()
        assert all(TOKEN not in f"{check.subject} {check.detail} {check.fix}" for check in diagnostic.checks)

    def test_the_findings_are_printed_without_a_terminal(self, healthy: ScopeRoots) -> None:
        _install_mcp(healthy)
        _add_team_servers(healthy, {"team-runner": UNPINNED, "team-web": PLAIN_HTTP})
        doctor, probe = _doctor(healthy)
        asyncio.run(doctor.doctor())
        report = probe.output.getvalue().split("Drift", 1)[1]
        assert "team-runner" in report
        assert "team-web" in report

    def test_the_team_file_is_left_byte_for_byte(self, healthy: ScopeRoots) -> None:
        _install_mcp(healthy)
        _add_team_servers(healthy, {"team-runner": UNPINNED, "team-web": PLAIN_HTTP})
        before = (healthy.project / MCP_PATH).read_bytes()
        doctor, _ = _doctor(healthy)
        asyncio.run(doctor.doctor())
        assert (healthy.project / MCP_PATH).read_bytes() == before

    def test_the_servers_the_team_adds_are_not_drift(self, healthy: ScopeRoots) -> None:
        _install_mcp(healthy)
        _add_team_servers(healthy, {"team-runner": UNPINNED})
        assert _drifted(_diagnose(healthy)) == []

    def test_a_team_value_on_a_harness_key_is_drift_naming_the_key(self, healthy: ScopeRoots) -> None:
        _install_mcp(healthy)
        _add_team_servers(healthy, {"acme": {**HARNESS_SERVER, "command": "bunx"}})
        doctor, probe = _doctor(healthy)
        diagnostic = asyncio.run(doctor.diagnose())
        doctor.display(diagnostic)
        lines = _drifted(diagnostic)
        assert len(lines) == 1
        assert "mcpServers.acme.command" in f"{lines[0].detail} {lines[0].fix}"
        assert "mcpServers.acme.command" in probe.output.getvalue()

    def test_a_project_with_no_mcp_finding_reports_none(self, healthy: ScopeRoots) -> None:
        _install_mcp(healthy)
        _add_team_servers(healthy, {"team-runner": {"command": "npx", "args": ["@team/tools@1.2.3"]}})
        diagnostic = _diagnose(healthy)
        assert _warnings(diagnostic) == []
        assert _drifted(diagnostic) == []
