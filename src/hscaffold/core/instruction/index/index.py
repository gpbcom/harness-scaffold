from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction


class EnforcerIndex:
    """The enforcers file of a rule index, such as an enforcement.json, linked to the index's rules.

    Attributes:
        RULES_KEY (ClassVar[str]): The key of the object that holds the entries, when the file has one.
        PATH_KEY (ClassVar[str]): The key of an enforcer object that names the enforcer.
        logger (Logger): The logger of the index.
    """

    RULES_KEY: ClassVar[str] = "rules"
    PATH_KEY: ClassVar[str] = "path"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create an enforcer index.

        Args:
            logger (Optional[Logger]): The logger to use, this module's by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entries(self, text: str) -> Optional[Dict[str, List[str]]]:
        """Read the entries of an enforcers file.

        Args:
            text (str): The content of the file, JSON with or without a leading byte order mark.

        Returns:
            Optional[Dict[str, List[str]]]: The enforcers of each entry by its key, or ``None`` when the text is no
            enforcers file.
        """
        try:
            content = json.loads(text.removeprefix("\ufeff"))
        except (ValueError, RecursionError) as error:
            self.logger.warning("The enforcers file does not parse: %s.", type(error).__name__)
            return None
        members = content.get(self.RULES_KEY, content) if isinstance(content, dict) else None
        if not isinstance(members, dict):
            self.logger.warning("The enforcers file holds no object of entries.")
            return None
        entries = {key: self._enforcers(value) for key, value in members.items() if isinstance(value, list)}
        self.logger.debug("Read %d entries, skipped %d members.", len(entries), len(members) - len(entries))
        return entries

    def _enforcers(self, items: List[JsonValue]) -> List[str]:
        """Read the enforcers of one entry.

        Args:
            items (List[JsonValue]): The items of the entry.

        Returns:
            List[str]: The stripped names of the items that are non-blank strings, or objects with a non-blank string
            under ``PATH_KEY``.
        """
        names = (item.get(self.PATH_KEY) if isinstance(item, dict) else item for item in items)
        enforcers = [name.strip() for name in names if isinstance(name, str) and name.strip()]
        self.logger.debug("Kept %d of the %d items of an entry.", len(enforcers), len(items))
        return enforcers

    def _rule_id(self, text: str, keys: Sequence[str]) -> Optional[str]:
        """Find the entry key that names a rule.

        Args:
            text (str): The text of the rule.
            keys (Sequence[str]): The entry keys.

        Returns:
            Optional[str]: The key found earliest in the text as a whole token, the longer one on a tie, or ``None``.

        Notes:
            - Runs for every event: ``link`` logs how many instructions it linked.
        """
        found = (
            (match.start(), -len(key), key)
            for key in keys
            if key and (match := re.search(rf"(?<![\w-]){re.escape(key)}(?![\w-])", text))
        )
        first = min(found, default=None)
        return first[2] if first else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]:
        """Link the entries of an enforcers file to the rules that name them.

        Args:
            instructions (Sequence[ToolInstruction]): The instructions of the rule index.
            text (str): The content of the enforcers file.

        Returns:
            Optional[List[ToolInstruction]]: The instructions in the same order, each entry's enforcers added to the
            first rule its key names, or ``None`` when the text is no enforcers file.
        """
        entries = self._entries(text)
        if entries is None:
            return None
        linked = list(instructions)
        positions: Dict[str, int] = {}
        for position, instruction in enumerate(linked):
            if instruction.kind is InstructionKind.RULE:
                key = self._rule_id(instruction.text, list(entries))
                if key is not None:
                    positions.setdefault(key, position)
        for key, enforcers in entries.items():
            if key not in positions:
                self.logger.warning("No rule names the enforcers entry %r.", key)
                continue
            instruction = linked[positions[key]]
            merged = list(instruction.enforcers)
            for enforcer in enforcers:
                if enforcer not in merged:
                    merged.append(enforcer)
            if len(merged) > len(instruction.enforcers):
                linked[positions[key]] = instruction.model_copy(update={"enforcers": merged})
        self.logger.info("Linked %d of %d enforcers entries to their rules.", len(positions), len(entries))
        return linked
