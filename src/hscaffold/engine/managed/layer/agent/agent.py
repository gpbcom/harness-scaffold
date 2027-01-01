"""The layering of agent packs, which keeps the read-only tools of the planner and the reviewer (REQ-T05-15)."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.managed.layer.base import PackLayering
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError, SEPackLayerControlError
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy


class AgentPackLayering(PackLayering[AgentPack]):
    """The layering of agent packs: the items are the agent definitions, by kind.

    Attributes:
        OPERATIONS (ClassVar[Tuple[LayerOperation, ...]]): The operations an extension may use.
        SETTINGS (ClassVar[Tuple[str, ...]]): The settings of a definition a ``change`` may set.
        APPENDABLE (ClassVar[Tuple[str, ...]]): The settings an ``append`` may add text to.
        logger (Logger): The logger of the layering.

    Notes:
        - The read-only tools of the planner and the reviewer cannot be widened.
        - The resolved pack is validated whole, so that an added or changed definition stays valid.
    """

    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (
        LayerOperation.ADD,
        LayerOperation.CHANGE,
        LayerOperation.APPEND,
    )
    SETTINGS: ClassVar[Tuple[str, ...]] = ("description", "tools", "tier", "instructions")
    APPENDABLE: ClassVar[Tuple[str, ...]] = ("instructions",)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the layering of agent packs.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_reading_tools(self, item: PackItem) -> None:
        """Check that a definition of a read-only kind holds no tool that changes something.

        Args:
            item (PackItem): The resolved definition, not yet validated.

        Raises:
            SEPackLayerControlError: If a read-only kind holds a tool outside the reading tools.

        Notes:
            - A kind or tools of the wrong type are left to the validation of the pack.
        """
        fields = item.serialize_fields(item.fields)
        kind = fields.get("kind")
        tools = fields.get("tools")
        read_only_kinds = [member.value for member in AgentDefinition.READ_ONLY_KINDS]
        reading_tools = [member.value for member in AgentDefinition.READING_TOOLS]
        if kind in read_only_kinds and isinstance(tools, list) and any(tool not in reading_tools for tool in tools):
            self.logger.error("Refused the writing tools of the %s agent.", kind)
            raise SEPackLayerControlError(
                f"The {kind} agent is given a tool that changes something.",
                "Keep its tools among those that only read.",
            )
        self.logger.debug("The tools of the item %s widen no read-only agent.", item.key)

    ############################
    # Publicly Exposed Methods #
    ############################

    def items(self, pack: AgentPack, origin: str) -> List[PackItem]:
        """Split an agent pack into its definitions.

        Args:
            pack (AgentPack): The pack.
            origin (str): The name of the pack.

        Returns:
            List[PackItem]: One item for each definition, keyed by its kind, in pack order.
        """
        items = [
            PackItem.model_validate(
                {
                    "key": definition.kind.value,
                    "fields": definition.model_dump(mode="json", by_alias=True),
                    "origin": origin,
                }
            )
            for definition in pack.agents
        ]
        self.logger.debug("Split pack %s into %d agents.", origin, len(items))
        return items

    def policy(self, base: Sequence[PackItem]) -> LayerPolicy:
        """Say what an extension of these definitions may change.

        Args:
            base (Sequence[PackItem]): The definitions the extension applies to.

        Returns:
            LayerPolicy: The operations and settings of an agent pack, with no protected key.
        """
        self.logger.debug("Built the policy of %d agents.", len(base))
        return LayerPolicy(
            operations=list(self.OPERATIONS), settings=list(self.SETTINGS), appendable=list(self.APPENDABLE)
        )

    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> AgentPack:
        """Build the resolved agent pack of an extension from its definitions.

        Args:
            extension (PackExtension): The extension that names the pack.
            items (Sequence[PackItem]): The resolved definitions.

        Returns:
            AgentPack: The pack, validated whole.

        Raises:
            SEPackLayerChangeError: If the definitions make no valid pack.
            SEPackLayerControlError: If a read-only agent is given a tool that changes something.
        """
        for item in items:
            self._check_reading_tools(item)
        try:
            resolved = AgentPack.model_validate(
                {"name": extension.name, "agents": [item.serialize_fields(item.fields) for item in items]}
            )
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("Refused pack %s: %s.", extension.name, type(error).__name__)
            raise SEPackLayerChangeError(
                f"The resolved pack {extension.name!r} is no valid agent pack.",
                "Correct the settings and agents of its changes.",
            ) from error
        self.logger.debug("Built pack %s of %d agents.", extension.name, len(items))
        return resolved
