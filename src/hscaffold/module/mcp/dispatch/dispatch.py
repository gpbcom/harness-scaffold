from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.mcp.answer.answer import McpAnswer
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.argument.exception import SEInvalidMcpToolArgumentsException
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from hscaffold.model.module.mcp.catalog.entry.entry import McpToolEntry
from hscaffold.model.module.mcp.description.description import McpToolDescription
from hscaffold.model.module.mcp.schema.schema import McpJsonSchema
from hscaffold.module.mcp.answer.answer import McpAnswerBuilder
from hscaffold.module.mcp.exception import SEMcpCatalogMismatch, SEMcpToolArgumentsInvalid, SEMcpToolUnknown
from hscaffold.module.mcp.tool.tool import McpTool


class McpDispatch:
    """List the tools of the catalogue and call them.

    Attributes:
        catalog(McpCatalog): The catalogue of the tools.
        tools (List[McpTool]): The tools that answer the operations.
        builder (McpAnswerBuilder): The builder of the answers.
        logger (Logger): The logger of the dispatch.

    Notes:
        - **No name and no argument given by a client is logged.**
    """

    def __init__(
        self,
        catalog: McpCatalog,
        tools: List[McpTool],
        builder: Optional[McpAnswerBuilder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the dispatch.

        Args:
            catalog(McpCatalog): The catalogue of the tools.
            tools (List[McpTool]): The tools that answer the operations.
            builder (Optional[McpAnswerBuilder]): The builder of the answers, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.catalog = catalog
        self.tools = tools
        self.builder = builder if builder else McpAnswerBuilder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _tool(self, entry: McpToolEntry) -> McpTool:
        """Find the tool of one entry of the catalogue.

        Args:
            entry (McpToolEntry): The entry.

        Returns:
            McpTool: The tool of its operation.

        Raises:
            SEMcpCatalogMismatch: If no tool has the operation, or the tool answers another model.
        """
        for tool in self.tools:
            if tool.OPERATION is entry.operation and tool.OUTPUT_MODEL.__name__ == entry.output_model:
                self.logger.debug("Found the tool of %s.", entry.name)
                return tool
        self.logger.error("The catalogue entry %s matches no tool.", entry.name)
        raise SEMcpCatalogMismatch(
            f"The catalogue entry {entry.name} matches no tool of the server.",
            "Check the operation and the output model of the mcp section of app.yaml.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> List[McpToolDescription]:
        """Describe every tool of the catalogue, in its order.

        Returns:
            List[McpToolDescription]: One description per entry.

        Raises:
            SEMcpCatalogMismatch: If an entry matches no tool.
        """
        descriptions: List[McpToolDescription] = []
        schema = McpJsonSchema.model_validate(McpAnswer.model_json_schema(by_alias=True))
        for entry in self.catalog.tools:
            self._tool(entry)
            descriptions.append(
                McpToolDescription.model_validate(
                    {
                        "name": entry.name,
                        "description": entry.description,
                        "input-schema": entry.input_schema,
                        "output-model": entry.output_model,
                        "output-schema": schema,
                    }
                )
            )
        self.logger.info("Described %d tools.", len(descriptions))
        return descriptions

    async def call(self, name: str, arguments: Dict[str, JsonValue]) -> McpAnswer:
        """Call one tool and build its answer.

        Args:
            name (str): The name of the tool.
            arguments (Dict[str, JsonValue]): The arguments as the client gave them.

        Returns:
            McpAnswer: The answer, with the untrusted texts set apart.

        Raises:
            SEMcpToolUnknown: If no entry holds the name.
            SEMcpToolArgumentsInvalid: If the arguments are refused.
            SEMcpCatalogMismatch: If the entry matches no tool.
        """
        entry = self.catalog.entry(name)
        if entry is None:
            self.logger.error("A tool that is not in the catalogue was called.")
            raise SEMcpToolUnknown("The catalogue has no such tool.", "Call one of the tools the server lists.")
        try:
            validated = McpToolArguments.model_validate(arguments)
        except (SEInvalidMcpToolArgumentsException, ValidationError) as error:
            self.logger.error("The arguments of %s are refused: %s.", entry.name, type(error).__name__)
            raise SEMcpToolArgumentsInvalid(
                f"The arguments of {entry.name} are refused.",
                "Give only the arguments of its input schema, such as ticket T1.01, phase P1 or scope project.",
            ) from error
        output = await self._tool(entry).answer(validated)
        answer = self.builder.build(entry, output)
        self.logger.info("Answered a call of %s.", entry.name)
        return answer
