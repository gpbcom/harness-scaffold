from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from types import ModuleType
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
from pydantic import BaseModel, JsonValue

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.mcp.description.description import McpToolDescription
from hscaffold.module.mcp.dispatch.dispatch import McpDispatch
from hscaffold.module.mcp.exception import SEMcpError
from hscaffold.module.mcp.library.library import McpLibrary


class McpServer(AsyncRunnable):
    """Serve the read-only tools over MCP on standard input and output.

    Attributes:
        NAME (ClassVar[str]): The name of the server, as a client sees it.
        LOWLEVEL_MODULE (ClassVar[str]): The module of the library that holds the low-level server.
        STDIO_MODULE (ClassVar[str]): The module of the library that holds the stdio transport.
        TYPES_MODULE (ClassVar[str]): The module of the library that holds the protocol's types.
        dispatch (McpDispatch): The dispatch that lists and calls the tools.
        version (str): The version the server announces.
        library (McpLibrary): The probe and loader of the MCP library.
        lowlevel (Optional[ModuleType]): The low-level server module, ``None`` until ``initialize``.
        stdio (Optional[ModuleType]): The stdio transport module, ``None`` until ``initialize``.
        types (Optional[ModuleType]): The protocol types module, ``None`` until ``initialize``.
        served_calls (int): The number of tool calls answered without an error.
        logger (Logger): The logger of the server.

    Notes:
        - **Standard output carries the protocol only,** and no network port is opened.
        - **No argument of a client and no text from outside the engine is logged.**
    """

    NAME: ClassVar[str] = "hscaffold"
    LOWLEVEL_MODULE: ClassVar[str] = "mcp.server.lowlevel"
    STDIO_MODULE: ClassVar[str] = "mcp.server.stdio"
    TYPES_MODULE: ClassVar[str] = "mcp.types"

    def __init__(
        self,
        dispatch: McpDispatch,
        version: str,
        library: Optional[McpLibrary] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the server.

        Args:
            dispatch (McpDispatch): The dispatch that lists and calls the tools.
            version (str): The version the server announces.
            library (Optional[McpLibrary]): The loader of the MCP library, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.dispatch = dispatch
        self.version = version
        self.library = library if library else McpLibrary()
        self.lowlevel: Optional[ModuleType] = None
        self.stdio: Optional[ModuleType] = None
        self.types: Optional[ModuleType] = None
        self.served_calls: int = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _module(self, module: Optional[ModuleType], name: str) -> ModuleType:
        """Give a module of the library, loading it when it is not held.

        Args:
            module (Optional[ModuleType]): The module held by the server.
            name (str): The full name of the module.

        Returns:
            ModuleType: The module.

        Raises:
            SEMcpLibraryMissing: If the module must be loaded and cannot be.
        """
        return module if module else self.library.load(name)

    def _tool(self, types: ModuleType, description: McpToolDescription) -> BaseModel:
        """Turn the description of a tool into the protocol's tool, marked as read-only.

        Args:
            types (ModuleType): The protocol types module.
            description (McpToolDescription): The description of the tool.

        Returns:
            BaseModel: The ``Tool`` of the library.
        """
        self.logger.debug("Listing the tool %s.", description.name)
        annotations = types.ToolAnnotations(
            readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
        )
        tool: BaseModel = types.Tool(
            name=description.name,
            description=description.description,
            inputSchema=description.input_schema.model_dump(by_alias=True),
            outputSchema=description.output_schema.model_dump(by_alias=True),
            annotations=annotations,
            _meta={"output-model": description.output_model},
        )
        return tool

    async def _list_tools(self) -> List[BaseModel]:
        """Answer ``tools/list``.

        Returns:
            List[BaseModel]: The ``Tool`` of each entry of the catalogue.

        Raises:
            SEMcpCatalogMismatch: If an entry matches no tool.
        """
        types = self._module(self.types, self.TYPES_MODULE)
        tools = [self._tool(types, description) for description in self.dispatch.describe()]
        self.logger.info("Listed %d tools.", len(tools))
        return tools

    async def _call_tool(
        self, name: str, arguments: Dict[str, JsonValue]
    ) -> Union[BaseModel, Tuple[List[BaseModel], Dict[str, JsonValue]]]:
        """Answer ``tools/call``.

        Args:
            name (str): The name of the tool.
            arguments (Dict[str, JsonValue]): The arguments as the client gave them.

        Returns:
            Union[BaseModel, Tuple[List[BaseModel], Dict[str, JsonValue]]]: The answer as one text and as structured
                content, or the ``CallToolResult`` of an error.
        """
        types = self._module(self.types, self.TYPES_MODULE)
        try:
            answer = await self.dispatch.call(name, arguments)
        except SEMcpError as error:
            self.logger.warning("Answered a call with the error %s.", type(error).__name__)
            refusal: BaseModel = types.CallToolResult(
                content=[types.TextContent(type="text", text=error.message)], isError=True
            )
            return refusal
        self.served_calls += 1
        self.logger.info("Served %d calls.", self.served_calls)
        content: BaseModel = types.TextContent(type="text", text=answer.model_dump_json(by_alias=True))
        return [content], answer.model_dump(mode="json", by_alias=True)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Load the MCP library.

        Raises:
            SEMcpLibraryMissing: If the library is not installed or a module cannot be imported.
        """
        self.library.require()
        self.lowlevel = self.library.load(self.LOWLEVEL_MODULE)
        self.stdio = self.library.load(self.STDIO_MODULE)
        self.types = self.library.load(self.TYPES_MODULE)
        self.logger.debug("Initialised the MCP server.")

    async def run(self) -> None:
        """Serve the tools until standard input closes.

        Raises:
            SEMcpLibraryMissing: If the library is not installed.

        Notes:
            The arguments are not validated by the library: the dispatch validates them, and its refusal quotes none.
        """
        lowlevel = self._module(self.lowlevel, self.LOWLEVEL_MODULE)
        stdio = self._module(self.stdio, self.STDIO_MODULE)
        server = lowlevel.Server(self.NAME, self.version)
        server.list_tools()(self._list_tools)
        server.call_tool(validate_input=False)(self._call_tool)
        self.logger.info("Serving the tools over standard input and output.")
        async with stdio.stdio_server() as (reader, writer):
            await server.run(reader, writer, server.create_initialization_options())
        self.logger.info("Standard input closed after %d calls.", self.served_calls)

    async def close(self) -> None:
        """Release the modules of the library, safely after a failed or partial ``initialize``."""
        self.lowlevel = None
        self.stdio = None
        self.types = None
        self.logger.debug("Closed the MCP server.")
