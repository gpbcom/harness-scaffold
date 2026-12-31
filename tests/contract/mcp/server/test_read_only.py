from __future__ import annotations

import asyncio
import hashlib
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.mcp.server.factory.factory import McpServerFactory
from tests.contract.mcp.server.client import McpStdioClient
from tests.contract.mcp.server.fake.lookup import RecordingLookup


class TestReadOnly:
    def _status(self, project: Path) -> str:
        done = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=project,
            check=True,
            capture_output=True,
            text=True,
        )
        return done.stdout

    def _hashes(self, project: Path) -> Dict[str, str]:
        # Of the Git folder, only the engine's own files: ``git status`` itself may rewrite the index.
        hashes: Dict[str, str] = {}
        for path in sorted(project.rglob("*")):
            parts = path.relative_to(project).parts
            if path.is_file() and (parts[0] != ".git" or parts[:2] == (".git", "hscaffold")):
                hashes["/".join(parts)] = hashlib.sha256(path.read_bytes()).hexdigest()
        return hashes

    def test_no_tool_called_over_stdio_changes_a_file(
        self, client: McpStdioClient, project: Path, tool_calls: List[Tuple[str, Dict[str, JsonValue]]]
    ) -> None:
        before = self._hashes(project)

        results = asyncio.run(client.converse(tool_calls))

        assert [result for result in results if result.get("isError")] == []
        assert self._status(project) == ""
        assert ".git/hscaffold/claims.json" in before
        assert self._hashes(project) == before

    def test_no_tool_calls_a_writing_operation_of_an_adapter(
        self,
        project: Path,
        home: Path,
        monkeypatch: pytest.MonkeyPatch,
        tool_calls: List[Tuple[str, Dict[str, JsonValue]]],
    ) -> None:
        monkeypatch.chdir(project)
        lookup = RecordingLookup()
        factory = McpServerFactory(ScopeRoots(project=project, home=home), "0.0.0", lookup=lookup)
        dispatch = factory.create().dispatch

        for name, arguments in tool_calls:
            asyncio.run(dispatch.call(name, arguments))

        assert lookup.hosts, "The doctor never asked the stand-in for its Git host."
        assert lookup.writes() == []

    def test_the_stand_ins_record_a_writing_call(self, project: Path) -> None:
        lookup = RecordingLookup()

        asyncio.run(lookup.tool.ensure_labels(["bug"]))

        assert lookup.writes() == ["ensure_labels"]
