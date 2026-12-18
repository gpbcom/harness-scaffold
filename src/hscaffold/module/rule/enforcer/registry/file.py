from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, NoReturn, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.module.rule.exception import SERuleRegistryUnreadableError


class EnforcementRegistryFile:
    """The enforcement registry file: read, rendered and saved as JSON.

    Attributes:
        TOP_KEY (ClassVar[str]): The key of the top-level object that holds the rules.
        INDENT (ClassVar[int]): The number of spaces of each level of the JSON.
        text (TextFile): The reader and writer of the files.
        logger (Logger): The logger of the class.

    Notes:
        - **No enforcer text is logged**, only paths, rule IDs, lines and counts.
        - The text rendered is the same for the same registry, so a second save changes no byte.
    """

    TOP_KEY: ClassVar[str] = "rules"
    INDENT: ClassVar[int] = 2

    def __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the registry file.

        Args:
            text (Optional[TextFile]): The reader and writer to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, cause: str, source: str, error: Optional[BaseException] = None) -> NoReturn:
        """Log an unreadable registry and raise its error.

        Args:
            cause (str): The sentence that says what is wrong.
            source (str): The registry, named in the log.
            error (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SERuleRegistryUnreadableError: Always.
        """
        self.logger.error("The registry %s is unreadable.", source)
        raise SERuleRegistryUnreadableError(cause, "Fix the registry file.") from error

    def _check_rule(self, rule_id: str, items: JsonValue, source: str) -> None:
        """Validate the enforcers of one rule, so that a refusal names the rule.

        Args:
            rule_id (str): The rule ID, as written in the file.
            items (JsonValue): The raw enforcers of the rule.
            source (str): The registry, named in a refusal.

        Raises:
            SERuleRegistryUnreadableError: If the ID, an enforcer or its kind is invalid.
        """
        self.logger.debug("Checking the enforcers of %s.", rule_id)
        allowed = [kind.value for kind in EnforcerKind]
        if isinstance(items, list):
            for item in items:
                kind = item.get("kind") if isinstance(item, dict) else None
                if isinstance(kind, str) and kind not in allowed:
                    self._refuse(f"Registry {source} holds an unknown kind {kind!r} for {rule_id}.", source)
        try:
            EnforcementRegistry.model_validate({self.TOP_KEY: {rule_id: items}})
        except (SEInvalidModelException, ValidationError) as error:
            self._refuse(f"Registry {source} holds invalid enforcers for {rule_id}.", source, error)

    def _enforcer_data(self, enforcer: Enforcer) -> Dict[str, JsonValue]:
        """Build the saved mapping of one enforcer.

        Args:
            enforcer (Enforcer): The enforcer.

        Returns:
            Dict[str, JsonValue]: Its kind, path and what, then its command and its pattern when it has them.
        """
        self.logger.debug("Building the mapping of a %s enforcer.", enforcer.kind.value)
        data: Dict[str, JsonValue] = {"kind": enforcer.kind.value, "path": enforcer.path, "what": enforcer.what}
        if enforcer.command is not None:
            data["command"] = enforcer.command.model_dump(mode="json", exclude_none=True)
        if enforcer.pattern is not None:
            data["pattern"] = enforcer.pattern.model_dump(mode="json")
        return data

    ############################
    # Publicly Exposed Methods #
    ############################

    def parse(self, text: str, source: str) -> EnforcementRegistry:
        """Parse the text of a registry.

        Args:
            text (str): The JSON text.
            source (str): The registry, named in a refusal.

        Returns:
            EnforcementRegistry: The registry.

        Raises:
            SERuleRegistryUnreadableError: If the text is not valid JSON, or holds an invalid rule ID, enforcer or
                kind.
        """
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            self._refuse(f"Registry {source} is not valid JSON at line {error.lineno}.", source, error)
        if not isinstance(data, dict) or set(data) != {self.TOP_KEY} or not isinstance(data[self.TOP_KEY], dict):
            self._refuse(f"Registry {source} must be an object with a {self.TOP_KEY!r} mapping.", source)
        for rule_id, items in data[self.TOP_KEY].items():
            self._check_rule(rule_id, items, source)
        registry = EnforcementRegistry.model_validate(data)
        self.logger.debug("Parsed %d rules of %s.", len(registry.rules), source)
        return registry

    def load(self, path: Path) -> EnforcementRegistry:
        """Read the registry file.

        Args:
            path (Path): The registry file.

        Returns:
            EnforcementRegistry: The registry, empty when the file does not exist.

        Raises:
            SETextFileUnreadable: If the file cannot be read.
            SERuleRegistryUnreadableError: If the file holds an invalid registry.
        """
        if not path.exists():
            self.logger.debug("The registry %s does not exist.", path)
            return EnforcementRegistry()
        return self.parse(self.text.read(path), str(path))

    def render(self, registry: EnforcementRegistry) -> str:
        """Render a registry as JSON.

        Args:
            registry (EnforcementRegistry): The registry.

        Returns:
            str: The JSON, rule IDs sorted by number, ending with a line end.
        """
        rules = {
            rule_id: [self._enforcer_data(item) for item in registry.enforcers(rule_id)]
            for rule_id in registry.rule_ids
        }
        self.logger.debug("Rendering %d rules.", len(rules))
        return json.dumps({self.TOP_KEY: rules}, indent=self.INDENT, ensure_ascii=False) + "\n"

    def save(self, path: Path, registry: EnforcementRegistry) -> bool:
        """Write the registry file, unless it already holds the text.

        Args:
            path (Path): The registry file.
            registry (EnforcementRegistry): The registry.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the text.

        Raises:
            SETextFileUnwritable: If the file cannot be written.
        """
        return self.text.replace_text(path, self.render(registry))
