from __future__ import annotations

import asyncio
from typing import Optional

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from hscaffold.model.module.mcp.catalog.entry.entry import McpToolEntry
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.mcp.dispatch.dispatch import McpDispatch
from hscaffold.module.mcp.exception import SEMcpLibraryMissing
from hscaffold.module.mcp.library.library import McpLibrary
from hscaffold.module.mcp.server.server import McpServer


class TestMcpServer:
    ABSENT = "hscaffold_absent_library"

    def _dispatch(self) -> McpDispatch:
        entry = McpToolEntry.model_validate(
            {
                "name": "board-show",
                "description": "Reads the board and changes nothing.",
                "operation": McpOperation.BOARD_SHOW,
                "input-schema": {"type": "object"},
                "output-model": "BoardScreen",
            }
        )
        return McpDispatch(McpCatalog(tools=[entry]), [])

    def _server(self, library: Optional[McpLibrary] = None) -> McpServer:
        return McpServer(self._dispatch(), "1.2.3", library=library)

    def _absent(self) -> McpServer:
        return self._server(McpLibrary(module=self.ABSENT))

    def _assert_nothing_is_loaded(self, server: McpServer) -> None:
        assert server.lowlevel is None
        assert server.stdio is None
        assert server.types is None

    def test_the_server_is_an_asynchronous_runnable_named_hscaffold(self) -> None:
        assert isinstance(self._server(), AsyncRunnable)
        assert McpServer.NAME == "hscaffold"

    def test_a_new_server_keeps_its_inputs_and_has_loaded_and_served_nothing(self) -> None:
        dispatch = self._dispatch()
        library = McpLibrary()
        server = McpServer(dispatch, "1.2.3", library=library)
        assert server.dispatch is dispatch
        assert server.version == "1.2.3"
        assert server.library is library
        assert server.served_calls == 0
        self._assert_nothing_is_loaded(server)

    def test_a_server_given_no_library_probes_the_default_one(self) -> None:
        assert isinstance(self._server().library, McpLibrary)

    def test_initialising_without_the_library_is_refused_and_closing_after_it_is_safe(self) -> None:
        server = self._absent()
        with pytest.raises(SEMcpLibraryMissing):
            asyncio.run(server.initialize())
        asyncio.run(server.close())
        self._assert_nothing_is_loaded(server)

    def test_executing_without_the_library_is_refused(self) -> None:
        server = self._absent()
        with pytest.raises(SEMcpLibraryMissing):
            asyncio.run(server.execute())
        self._assert_nothing_is_loaded(server)
        assert server.served_calls == 0

    def test_closing_a_server_never_initialised_twice_is_safe(self) -> None:
        server = self._server()
        asyncio.run(server.close())
        asyncio.run(server.close())
        self._assert_nothing_is_loaded(server)

    def test_initialising_with_the_installed_library_loads_its_modules_and_closing_releases_them(self) -> None:
        server = self._server()
        asyncio.run(server.initialize())
        modules = [server.lowlevel, server.stdio, server.types]
        assert [module.__name__ for module in modules if module] == [
            "mcp.server.lowlevel",
            "mcp.server.stdio",
            "mcp.types",
        ]
        asyncio.run(server.close())
        self._assert_nothing_is_loaded(server)
