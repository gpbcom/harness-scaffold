from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional, Tuple, Union

# Third-party imports
import yaml


class PeopleLine:
    """Find the line of a key or a list item of a YAML text from its location.

    Attributes:
        logger (Logger): The logger of the finder.

    Notes:
        - **No value of the text is ever logged.**
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the finder.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]:
        """Find the line, from 1, of the key or list item a location leads to.

        Args:
            text (str): The YAML text.
            location (Tuple[Union[str, int], ...]): The keys and item indexes from the root.

        Returns:
            Optional[int]: The line of the last step found, or ``None`` for an empty location, a first step that
                is missing or a text that holds no YAML node.
        """
        self.logger.debug("Looking for a line at a location of %d steps.", len(location))
        try:
            node = yaml.compose(text, Loader=yaml.SafeLoader)
        except yaml.YAMLError as error:
            self.logger.warning("The text holds no readable YAML: %s.", type(error).__name__)
            return None
        line: Optional[int] = None
        for step in location:
            if isinstance(step, str) and isinstance(node, yaml.MappingNode):
                found = [(key, value) for key, value in node.value if key.value == step]
                if not found:
                    break
                line = found[0][0].start_mark.line + 1
                node = found[0][1]
            elif isinstance(step, int) and isinstance(node, yaml.SequenceNode) and 0 <= step < len(node.value):
                node = node.value[step]
                line = node.start_mark.line + 1
            else:
                break
        self.logger.debug("Found the line %s.", line)
        return line
