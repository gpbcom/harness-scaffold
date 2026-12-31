from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from hscaffold.model.module.mcp.catalog.entry.entry import McpToolEntry
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.mcp.exception import SEMcpCatalogUnreadable
from hscaffold.module.mcp.library.library import McpLibrary
from hscaffold.module.mcp.server.factory.factory import McpServerFactory
from hscaffold.module.mcp.server.server import McpServer

REFUSED_CATALOGUE = """\
mcp:
  tools:
    - name: ticket-approve
      description: Approves a ticket.
      operation: ticket-approve
      input-schema: {type: object}
      output-model: BoardTicketLine
"""


class TestMcpServerFactory:
    TOOLS = ["board-show", "doctor", "progress-report", "pull-request-watch", "ticket-status"]

    @pytest.fixture
    def roots(self, tmp_path: Path) -> ScopeRoots:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        return ScopeRoots(project=project, home=home)

    def test_create_gives_a_server_that_lists_the_tools_of_the_shipped_catalogue(self, roots: ScopeRoots) -> None:
        server = McpServerFactory(roots, "1.2.3").create()
        assert isinstance(server, McpServer)
        assert sorted(tool.name for tool in server.dispatch.describe()) == self.TOOLS

    def test_create_gives_a_new_server_each_time(self, roots: ScopeRoots) -> None:
        factory = McpServerFactory(roots, "1.2.3")
        assert factory.create() is not factory.create()

    def test_a_created_server_has_the_given_version_and_library_and_has_loaded_nothing(self, roots: ScopeRoots) -> None:
        library = McpLibrary(module="hscaffold_absent_library")
        server = McpServerFactory(roots, "1.2.3", library=library).create()
        assert server.version == "1.2.3"
        assert server.library is library
        assert server.lowlevel is None
        assert server.served_calls == 0

    def test_a_given_catalogue_replaces_the_shipped_one(self, roots: ScopeRoots) -> None:
        entry = McpToolEntry.model_validate(
            {
                "name": "only-board",
                "description": "Reads the board and changes nothing.",
                "operation": McpOperation.BOARD_SHOW,
                "input-schema": {"type": "object"},
                "output-model": "BoardScreen",
            }
        )
        server = McpServerFactory(roots, "1.2.3", catalog=McpCatalog(tools=[entry])).create()
        assert [tool.name for tool in server.dispatch.describe()] == ["only-board"]

    def test_a_refused_catalogue_is_reported_as_unreadable(
        self, roots: ScopeRoots, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        refused = tmp_path / "app.yaml"
        refused.write_text(REFUSED_CATALOGUE, encoding="utf-8")
        monkeypatch.setattr(AppConfigFile, "FILE_NAME", str(refused))
        with pytest.raises(SEMcpCatalogUnreadable):
            McpServerFactory(roots, "1.2.3").create()
