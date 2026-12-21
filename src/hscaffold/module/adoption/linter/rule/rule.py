from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from shutil import which
from typing import Callable, ClassVar, List, Optional

# First-party imports
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.secret.secret import SecretText
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource


class SettingRule:
    """Turn one setting a pack read into an extracted rule with its source (E-F2-01, E-F2-02, BR-F2-02, BR-F2-04).

    Attributes:
        ENFORCER_FORMAT (ClassVar[str]): The text of an enforcer, with ``path``, ``line`` and ``command``.
        NOT_INSTALLED (ClassVar[str]): The mark added to an enforcer whose program is not installed.
        HIDDEN_FORMAT (ClassVar[str]): The statement that replaces one holding a secret, with ``path`` and ``line``.
        which (Callable[[str], Optional[str]]): Finds a program on the path, ``None`` when it is missing.
        logger (Logger): Logger instance.

    Notes:
        - **A statement holding a secret is never kept or logged.**
        - No tool or pack name is written here: the setting and the pack's id say them.
    """

    ENFORCER_FORMAT: ClassVar[str] = "{path} line {line}: {command}"
    NOT_INSTALLED: ClassVar[str] = " (tool not installed)"
    HIDDEN_FORMAT: ClassVar[str] = "A setting at line {line} of {path} holds a secret and is hidden."

    def __init__(self, which: Callable[[str], Optional[str]] = which, logger: Optional[Logger] = None) -> None:
        """Create the converter.

        Args:
            which (Callable[[str], Optional[str]]): Finds a program on the path, ``shutil.which`` by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.which = which
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _statement(self, setting: PackSetting, path: str) -> str:
        """Give the statement of the rule, hidden when it holds a secret.

        Args:
            setting (PackSetting): The setting.
            path (str): The relative path of the file in the scan.

        Returns:
            str: The statement, or the hidden text.
        """
        if SecretText().holds_secret(setting.statement):
            self.logger.warning("Hid a statement that holds a secret at line %d of %s.", setting.line, path)
            return self.HIDDEN_FORMAT.format(line=setting.line, path=path)
        return setting.statement

    def _enforcers(self, setting: PackSetting, path: str) -> List[str]:
        """Give the enforcers of the rule.

        Args:
            setting (PackSetting): The setting.
            path (str): The relative path of the file in the scan.

        Returns:
            List[str]: One enforcer, marked when its program is not installed, or none without a command.
        """
        if setting.command is None:
            self.logger.debug("The setting at line %d of %s has no command.", setting.line, path)
            return []
        enforcer = self.ENFORCER_FORMAT.format(path=path, line=setting.line, command=setting.command)
        program = setting.command.split()[0]
        if self.which(program) is None:
            self.logger.debug("The program %s is not installed.", program)
            enforcer += self.NOT_INSTALLED
        return [enforcer]

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_rule(self, setting: PackSetting, path: str, pack_id: str, rule_id: str) -> ExtractedRule:
        """Build the rule of one setting.

        Args:
            setting (PackSetting): The setting a pack read.
            path (str): The relative path of the file in the scan.
            pack_id (str): The id of the pack that read the setting.
            rule_id (str): The id of the rule.

        Returns:
            ExtractedRule: The rule, extracted, cited at the file and line, enforced when a command enforces it.
        """
        enforcers = self._enforcers(setting, path)
        source = RuleSource(
            kind=RuleSourceKind.LINTER_CONFIG,
            path=path,
            line_start=setting.line,
            setting=setting.key,
            read_by=pack_id,
            tool=setting.tool,
        )
        rule = ExtractedRule(
            id=rule_id,
            statement=self._statement(setting, path),
            origin=ExtractedRuleOrigin.LINTER,
            status=ExtractedRuleStatus.EXTRACTED,
            sources=[source],
            enforcers=enforcers,
            enforced=bool(enforcers),
            language=pack_id,
        )
        self.logger.debug("Built the rule %s from line %d of %s.", rule_id, setting.line, path)
        return rule
