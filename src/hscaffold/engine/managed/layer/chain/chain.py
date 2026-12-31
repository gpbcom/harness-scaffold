from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Mapping, Optional

# First-party imports
from hscaffold.engine.managed.layer.exception import (
    SEPackLayerBaseMissingError,
    SEPackLayerLoopError,
    SEPackLayerTooDeepError,
)


class PackChain:
    """The chain of a pack and the packs it extends, ordered from the deepest base up.

    Attributes:
        DEPTH_MAX (ClassVar[int]): The most extensions a chain may hold above its full pack.
        logger (Logger): The logger of the chain.
    """

    DEPTH_MAX: ClassVar[int] = 3

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the chain.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def order(self, name: str, bases: Mapping[str, Optional[str]]) -> List[str]:
        """Order the chain of one pack from its deepest base up.

        Args:
            name (str): The key of the pack whose chain is wanted.
            bases (Mapping[str, Optional[str]]): Each pack known and the key of the pack it extends, ``None`` for a full
                pack.

        Returns:
            List[str]: The keys from the full pack up to ``name``.

        Raises:
            SEPackLayerBaseMissingError: When ``name`` or a base is no key of ``bases``.
            SEPackLayerLoopError: When the chain comes back to a pack.
            SEPackLayerTooDeepError: When more than ``DEPTH_MAX`` extensions lie above the full pack.
        """
        chain: List[str] = []
        current: Optional[str] = name
        while current is not None:
            if current not in bases:
                self.logger.error("No pack named %s is known.", current)
                raise SEPackLayerBaseMissingError(
                    f"No pack named {current!r} is known.",
                    "Add that pack, or name a known pack in extends.",
                )
            if current in chain:
                self.logger.error("The chain of pack %s comes back to %s.", name, current)
                raise SEPackLayerLoopError(
                    f"The chain of pack {name!r} comes back to {current!r}.",
                    "Change extends so that the chain ends on a full pack.",
                )
            chain.append(current)
            current = bases[current]
        if len(chain) - 1 > self.DEPTH_MAX:
            self.logger.error("The chain of pack %s holds %d extensions.", name, len(chain) - 1)
            raise SEPackLayerTooDeepError(
                f"The chain of pack {name!r} holds more than {self.DEPTH_MAX} extensions.",
                "Extend a pack that is closer to the full pack.",
            )
        chain.reverse()
        self.logger.debug("Ordered the chain of pack %s: %s.", name, ", ".join(chain))
        return chain
