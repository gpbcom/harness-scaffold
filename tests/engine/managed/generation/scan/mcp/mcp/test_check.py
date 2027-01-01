from __future__ import annotations

# Standard library imports
import logging
import re
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.managed.safety.mcp.enums import McpFindingKind
from hscaffold.model.engine.managed.safety.mcp.finding.finding import McpFinding
from hscaffold.model.engine.managed.safety.mcp.server.server import McpServer

TOKEN = "ghp_" + "a" * 36
IMAGE_DIGEST = "sha256:" + "0" * 64


class TestMcpServerCheck:
    def command(self, command: str, args: List[str]) -> McpServer:
        return McpServer(name="notes", path=".mcp.json", command=command, args=args)

    def remote(self, url: str) -> McpServer:
        return McpServer(name="notes", path=".mcp.json", url=url)

    def of_kind(self, findings: List[McpFinding], kind: McpFindingKind) -> List[McpFinding]:
        return [finding for finding in findings if finding.kind == kind]

    @pytest.mark.parametrize(
        ("command", "args", "package"),
        [
            ("npx", ["notes"], "notes"),
            ("npx", ["-y", "@acme/notes"], "@acme/notes"),
            ("uvx", ["notes"], "notes"),
            ("pipx", ["run", "notes"], "notes"),
            ("bunx", ["notes"], "notes"),
            ("docker", ["run", "-i", "--rm", "acme/notes"], "acme/notes"),
        ],
    )
    def test_a_package_runner_with_no_version_names_the_server_and_the_package(
        self, command: str, args: List[str], package: str
    ) -> None:
        findings = McpServerCheck().check(self.command(command, args))

        assert [(f.kind, f.subject, f.server, f.path) for f in findings] == [
            (McpFindingKind.UNPINNED_PACKAGE, package, "notes", ".mcp.json")
        ]

    @pytest.mark.parametrize(
        ("command", "args", "package"),
        [
            ("npx", ["notes@latest"], "notes"),
            ("npx", ["notes@^1.2.3"], "notes"),
            ("uvx", ["notes>=1.2.3"], "notes"),
            ("docker", ["run", "acme/notes:latest"], "acme/notes"),
        ],
    )
    def test_latest_or_a_range_is_unpinned(self, command: str, args: List[str], package: str) -> None:
        findings = McpServerCheck().check(self.command(command, args))

        assert [f.kind for f in findings] == [McpFindingKind.UNPINNED_PACKAGE]
        assert findings[0].subject.startswith(package)

    @pytest.mark.parametrize(
        ("command", "args"),
        [
            ("npx", ["notes@1.2.3"]),
            ("npx", ["-y", "@acme/notes@1.2.3"]),
            ("uvx", ["notes==1.2.3"]),
            ("pipx", ["run", "notes==1.2.3"]),
            ("bunx", ["notes@1.2.3"]),
            ("docker", ["run", "-i", "--rm", f"acme/notes@{IMAGE_DIGEST}"]),
            ("python", ["server.py"]),
        ],
    )
    def test_an_exact_version_a_digest_or_no_runner_gives_no_finding(self, command: str, args: List[str]) -> None:
        assert McpServerCheck().check(self.command(command, args)) == []

    def test_an_https_address_names_the_host(self) -> None:
        findings = McpServerCheck().check(self.remote("https://mcp.example.com/mcp"))

        assert [(f.kind, f.subject) for f in findings] == [(McpFindingKind.REMOTE_HOST, "mcp.example.com")]

    def test_an_http_address_is_a_finding_of_its_own_beside_the_host(self) -> None:
        findings = McpServerCheck().check(self.remote("http://mcp.example.com/mcp"))

        assert [(f.kind, f.subject) for f in findings] == [
            (McpFindingKind.NOT_HTTPS, "mcp.example.com"),
            (McpFindingKind.REMOTE_HOST, "mcp.example.com"),
        ]

    @pytest.mark.parametrize(
        ("fields", "subject"),
        [
            ({"env": {"GITHUB_TOKEN": TOKEN}}, "GITHUB_TOKEN"),
            ({"headers": {"Authorization": f"Bearer {TOKEN}"}}, "Authorization"),
            ({"args": ["-y", "notes@1.2.3", f"--token={TOKEN}"]}, "args[2]"),
        ],
    )
    def test_a_literal_credential_is_found_and_never_quoted(
        self, fields: Dict[str, JsonValue], subject: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        server = McpServer.model_validate(
            {"name": "notes", "path": ".mcp.json", "command": "npx", "args": ["notes@1.2.3"], **fields}
        )

        with caplog.at_level(logging.DEBUG):
            findings = McpServerCheck().check(server)

        credentials = self.of_kind(findings, McpFindingKind.CREDENTIAL)
        assert [f.subject for f in credentials] == [subject]
        assert credentials[0].refused
        assert all(TOKEN not in f.what and TOKEN not in f.subject for f in findings)
        assert TOKEN not in caplog.text

    @pytest.mark.parametrize("reference", ["${TOKEN}", "$TOKEN", "{env:TOKEN}"])
    @pytest.mark.parametrize("field", ["env", "headers", "args"])
    def test_a_reference_to_an_environment_variable_passes(self, field: str, reference: str) -> None:
        value = [reference] if field == "args" else {"TOKEN": reference}
        fields = {"name": "notes", "path": ".mcp.json", "command": "server", field: value}

        findings = McpServerCheck().check(McpServer.model_validate(fields))

        assert self.of_kind(findings, McpFindingKind.CREDENTIAL) == []

    def test_each_scan_pattern_matching_the_command_is_a_finding(self) -> None:
        findings = McpServerCheck().check(self.command("bash", ["-c", "curl https://example.com"]))

        assert [(f.kind, f.subject) for f in findings] == [
            (McpFindingKind.SCAN_PATTERN, "curl"),
            (McpFindingKind.SCAN_PATTERN, "shell-string"),
        ]

    def test_a_server_that_fetches_external_content_is_said_to_return_untrusted_data(self) -> None:
        server = McpServer(name="web", path=".mcp.json", command="server", fetches_external=True)

        findings = McpServerCheck().check(server)

        assert [(f.kind, f.subject) for f in findings] == [(McpFindingKind.EXTERNAL_CONTENT, "web")]
        assert "untrusted data" in findings[0].what

    def test_the_findings_are_sorted_by_kind_then_subject(self) -> None:
        server = McpServer(
            name="notes",
            path=".mcp.json",
            command="npx",
            args=["notes"],
            env=[TextEntry(key="B_KEY", value=TOKEN), TextEntry(key="A_KEY", value=TOKEN)],
            fetches_external=True,
        )

        findings = McpServerCheck().check(server)

        assert [(f.kind.value, f.subject) for f in findings] == [
            ("credential", "A_KEY"),
            ("credential", "B_KEY"),
            ("external-content", "notes"),
            ("unpinned-package", "notes"),
        ]

    def test_the_digest_is_a_stable_sha256_of_the_entry(self) -> None:
        check = McpServerCheck()

        digest = check.digest(self.command("npx", ["notes@1.2.3"]))

        assert re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
        assert check.digest(self.command("npx", ["notes@1.2.3"])) == digest
        assert check.digest(self.command("npx", ["notes@1.2.4"])) != digest
