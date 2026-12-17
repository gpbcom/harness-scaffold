from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import yaml

# First-party imports
from hscaffold.model.extension.pack.rule.rule import PackRule


class TypeScriptRuleCatalog:
    """The rules of the TypeScript pack, read from its YAML catalogue.

    Attributes:
        CATALOG_FILE (ClassVar[str]): The catalogue file, beside this module.
        logger (Logger): Logger instance.
    """

    CATALOG_FILE: ClassVar[str] = "rules.yaml"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the catalogue reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def rules(self) -> List[PackRule]:
        """Read the rules of the catalogue, in file order.

        Returns:
            List[PackRule]: One rule per entry.

        Raises:
            SEPackRuleInvalidName: When an entry has an invalid name.
            SEPackRuleInvalidStatement: When an entry has an invalid statement.
            SEPackRuleInvalidEnforcers: When an entry has invalid enforcers.
        """
        path = Path(__file__).with_name(self.CATALOG_FILE)
        with path.open(encoding="utf-8") as stream:
            data = yaml.safe_load(stream)
        entries = data["rules"] if isinstance(data, dict) else []
        rules = [PackRule.model_validate(entry) for entry in entries]
        self.logger.debug("Read %d rules from %s.", len(rules), path.name)
        return rules
