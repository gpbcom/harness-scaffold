from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.pack.pack import PinnedPacks
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.registry.source.server.entry.entry import PackServerEntry
from hscaffold.model.extension.registry.source.server.enums import PackServerShape


class PackServerRender:
    """The MCP servers of the pinned server packs, written into a tool's MCP files (REQ-T01-12, REQ-T07-11).

    Attributes:
        TEMPLATE_PREFIX (ClassVar[str]): The first part of the template id of an MCP file only the packs write.
        SURFACES (ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]): By MCP file, the shape of an entry and the
            prefix and suffix of an environment reference.
        packs (PinnedPacks): The pinned packs.
        key_files (KeyManagedFile): The key-managed files.
        logger (Logger): The logger of the class.

    Notes:
        - **Only the name of an environment variable is written**, never its value.
        - **No content of a file is ever logged**, only paths and counts.
    """

    TEMPLATE_PREFIX: ClassVar[str] = "pack-server"
    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]] = {
        ".agents/mcp_config.json": (PackServerShape.STANDARD, "${", "}"),
        ".codex/config.toml": (PackServerShape.STANDARD, "${", "}"),
        ".cursor/mcp.json": (PackServerShape.STANDARD, "${", "}"),
        ".gemini/settings.json": (PackServerShape.STANDARD, "${", "}"),
        ".grok/config.toml": (PackServerShape.STANDARD, "${", "}"),
        ".mcp.json": (PackServerShape.STANDARD, "${", "}"),
        "opencode.json": (PackServerShape.COMBINED, "{env:", "}"),
    }

    def __init__(
        self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the render of the pack servers.

        Args:
            packs (PinnedPacks): The pinned packs.
            key_files (Optional[KeyManagedFile]): The key-managed files, a new reader by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.packs = packs
        self.key_files = key_files if key_files else KeyManagedFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entry(self, path: str, server: PackServerEntry) -> Dict[str, JsonValue]:
        """Build the entry of one server in the form of an MCP file.

        Args:
            path (str): The MCP file, a key of ``SURFACES``.
            server (PackServerEntry): The server.

        Returns:
            Dict[str, JsonValue]: The entry.
        """
        shape, prefix, suffix = self.SURFACES[path]
        environment: Dict[str, JsonValue] = {name: f"{prefix}{name}{suffix}" for name in server.env}
        entry: Dict[str, JsonValue] = {}
        self.logger.debug("Built the entry of the server %s for %s.", server.name, path)
        match shape:
            case PackServerShape.STANDARD:
                if server.command is None:
                    entry["url"] = server.url
                else:
                    entry["command"] = server.command
                    if server.args:
                        entry["args"] = list(server.args)
                if environment:
                    entry["env"] = environment
            case PackServerShape.COMBINED:
                if server.command is None:
                    entry.update({"type": "remote", "url": server.url})
                else:
                    entry.update({"type": "local", "command": [server.command, *server.args]})
                if environment:
                    entry["environment"] = environment
        return entry

    ############################
    # Publicly Exposed Methods #
    ############################

    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]:
        """List the files of a tool that hold MCP servers at a scope.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: The key-managed files of the tool with a servers key, sorted.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
            SESettingsSpecUnreadable: If the key-managed files cannot be read.
        """
        found: List[str] = []
        for path in adapter.key_managed_paths(scope):
            spec = self.key_files.spec(path)
            if spec is not None and spec.servers is not None:
                found.append(path)
        self.logger.debug("%d MCP files for %s at %s.", len(found), adapter.ID, scope.value)
        return sorted(found)

    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str:
        """Set each pinned server under the servers key of an MCP file of a tool.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.
            path (str): The path of the file, relative to the scope root.
            text (str): The rendered text.

        Returns:
            str: The text with the servers, or ``text`` unchanged for another file or no server.

        Raises:
            SEPackSourceError: When the pinned packs cannot be read.
            SESettingsSpecUnreadable: If the key-managed files cannot be read.
            SESettingsFileUnparsable: If the file cannot be parsed.
            SESettingsFileUnwritable: If the servers cannot be written as TOML.
        """
        spec = self.key_files.spec(path)
        owned = any(path in self.paths(adapter, scope.name) for scope in adapter.scopes())
        if spec is None or spec.servers is None or not owned or path not in self.SURFACES:
            self.logger.debug("%s takes no pack server.", path)
            return text
        servers = self.packs.servers()
        if not servers:
            self.logger.debug("No pack server is written to %s.", path)
            return text
        data = self.key_files.part(path, text.encode("utf-8")).model_dump()["data"]
        current = data.get(spec.servers)
        entries: Dict[str, JsonValue] = dict(current) if isinstance(current, dict) else {}
        for _, server in servers:
            entry = self._entry(path, server)
            if spec.tool_list is not None and server.tools:
                entry[spec.tool_list] = list(server.tools)
            entries[server.name] = entry
        data[spec.servers] = entries
        self.logger.info("Added %d pack servers to %s.", len(servers), path)
        return self.key_files.handler(path).to_text(data)
