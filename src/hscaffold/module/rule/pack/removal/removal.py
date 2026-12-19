from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.module.rule.pack.off.off import RuleOff
from hscaffold.model.module.rule.pack.pack import RulePack
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.rule.pack.exception import SERulePackRuleUnknownError, SERulePackUnknownError
from hscaffold.module.rule.pack.file.file import RulePackFiles
from hscaffold.module.rule.pack.language.language import LanguageRuleFiles


class RulePackRemoval(RulesFlow):
    """Turn a rule off with its reason, and remove a whole rule pack.

    Attributes:
        OFF_COMMAND (ClassVar[str]): The name of the command that turns a rule off.
        REMOVE_COMMAND (ClassVar[str]): The name of the command that removes a pack.
        YES_OPTION (ClassVar[str]): The option that approves without a question.
        REASON_OPTION (ClassVar[str]): The option that gives the reason.
        QUESTION (ClassVar[str]): The question asked once, before a pack is removed.
        source (PackSource): The pack source.
        files (RulePackFiles): The files of the packs.
        languages (LanguageRuleFiles): The enforcer files of the language packs.
        logger (Logger): The logger of the flow.

    Notes:
        - **Nothing is turned off before the reason is known**, and any failure gives every file back.
        - **The reason is a person's text and is never logged.**
    """

    OFF_COMMAND: ClassVar[str] = "rule pack off"
    REMOVE_COMMAND: ClassVar[str] = "rule pack remove"
    YES_OPTION: ClassVar[str] = "--yes"
    REASON_OPTION: ClassVar[str] = "--reason"
    QUESTION: ClassVar[str] = "Remove this pack from the project?"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        source: Optional[PackSource] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            source (Optional[PackSource]): The pack source, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.logger = logger if logger else getLogger(__name__)
        self.source = source if source else PackSource(root)
        self.files = RulePackFiles(root)
        self.languages = LanguageRuleFiles(root)

    ############################
    # Internal Helpers Methods #
    ############################

    def _name_of(self, rule: str) -> str:
        """Give the name of a rule, without the pack of a ``<pack>:<rule>`` key.

        Args:
            rule (str): The rule or its key.

        Returns:
            str: The rule name.
        """
        return rule.split(LanguageRuleFiles.SEPARATOR, 1)[-1]

    def _already_off(self, settings: RulesConfig, rule: str) -> bool:
        """Tell whether a pack already turns a rule off.

        Args:
            settings (RulesConfig): The rules settings.
            rule (str): The rule asked.

        Returns:
            bool: ``True`` when a pack lists the rule among its off rules.
        """
        name = self._name_of(rule)
        self.logger.debug("Looking for a pack that turns the rule %s off.", name)
        return any(pack.reason_of(name) is not None for pack in settings.packs or [])

    def _owner(self, settings: RulesConfig, rule: str) -> Optional[RulePack]:
        """Find the pack from Git that has a rule on.

        Args:
            settings (RulesConfig): The rules settings.
            rule (str): The rule ID.

        Returns:
            Optional[RulePack]: The pack, ``None`` when no such pack has it.
        """
        return next((pack for pack in settings.packs or [] if not pack.is_language and rule in pack.rules), None)

    def _reason(self, rule: str, reason: Optional[str]) -> Optional[str]:
        """Give the reason a rule is turned off, asking for it when it was not given.

        Args:
            rule (str): The rule.
            reason (Optional[str]): The reason given, if any.

        Returns:
            Optional[str]: The stripped reason, ``None`` when none was given or typed.
        """
        text = reason.strip() if reason else ""
        if not text:
            typed = self.console.read(f"Why is {rule} turned off?")
            text = typed.strip() if typed else ""
        if not text:
            self.console.line(
                LineKind.REFUSED, f"Nothing turned off. Pass {self.REASON_OPTION} to give the reason of {rule}."
            )
            self.logger.warning("No reason was given for turning a rule off.")
            return None
        return text

    def _replaced(self, settings: RulesConfig, pack: RulePack) -> List[RulePack]:
        """Give the packs of the project with one replaced or added.

        Args:
            settings (RulesConfig): The rules settings.
            pack (RulePack): The pack to record.

        Returns:
            List[RulePack]: The other packs, then this one.
        """
        return [*[item for item in settings.packs or [] if item.name != pack.name], pack]

    def _language_entry(self, settings: RulesConfig, language: str, name: str, reason: str) -> RulePack:
        """Build the entry of a language pack with one more rule off.

        Args:
            settings (RulesConfig): The rules settings.
            language (str): The ID of the language pack.
            name (str): The rule name.
            reason (str): Why it is off.

        Returns:
            RulePack: The entry, created at the first rule turned off.
        """
        current = settings.pack(language)
        if current is None:
            current = RulePack(name=language, version=PackageVersion().read(), source=RulePack.REGISTRY, off=[])
        off = [*current.off, RuleOff(rule=name, reason=reason)]
        self.logger.debug("The language pack %s turns off %d rules.", language, len(off))
        return RulePack(
            name=current.name,
            version=current.version,
            source=current.source,
            signature=current.signature,
            rules=current.rules,
            off=off,
        )

    def _off_git(self, settings: RulesConfig, pack: RulePack, rule: str, reason: str) -> None:
        """Turn off a rule of a pack from Git, giving every file back on a failure.

        Args:
            settings (RulesConfig): The rules settings.
            pack (RulePack): The pack that has the rule.
            rule (str): The rule ID.
            reason (str): Why it is off.

        Raises:
            SEException: The error of a step, once the files are back.
            OSError: The error of a step, once the files are back.
        """
        saved = self.files.saved(self.files.paths(settings, pack.name, [rule]))
        changed = RulePack(
            name=pack.name,
            version=pack.version,
            source=pack.source,
            signature=pack.signature,
            rules=[item for item in pack.rules if item != rule],
            off=[*pack.off, RuleOff(rule=rule, reason=reason)],
        )
        try:
            self.files.remove(settings, pack.name, [rule])
            self.files.record(self._replaced(settings, changed))
        except (SEException, OSError) as error:
            self.logger.error("Turning a rule off failed with %s, so the files are given back.", type(error).__name__)
            self.files.restore(settings, pack.name, saved)
            raise

    def _off_language(self, config: HarnessConfig, settings: RulesConfig, found: Tuple[str, str], reason: str) -> None:
        """Turn off a rule of a language pack, giving every file back on a failure.

        Args:
            config (HarnessConfig): The configuration of the project.
            settings (RulesConfig): The rules settings.
            found (Tuple[str, str]): The language ID and the rule name.
            reason (str): Why it is off.

        Raises:
            SEException: The error of a step, once the files are back.
            OSError: The error of a step, once the files are back.
        """
        language, name = found
        paths = [*self.files.paths(settings, language, []), *self.languages.paths(config, language, name)]
        saved = self.files.saved(list(dict.fromkeys(paths)))
        try:
            self.languages.remove(config, language, name)
            self.files.record(self._replaced(settings, self._language_entry(settings, language, name, reason)))
        except (SEException, OSError) as error:
            self.logger.error("Turning a rule off failed with %s, so the files are given back.", type(error).__name__)
            self.files.restore(settings, language, saved)
            raise

    def _approved(self, assume_yes: bool) -> Optional[ExitCode]:
        """Ask once whether to remove, unless ``--yes`` answered.

        Args:
            assume_yes (bool): Whether the removal is approved without a question.

        Returns:
            Optional[ExitCode]: ``None`` to go on, or the exit code that ends the flow.
        """
        if assume_yes:
            return None
        answer = ConfirmPrompt(self.console, self.QUESTION, self.YES_OPTION, default=False).ask()
        match answer:
            case ConfirmAnswer.YES:
                return None
            case ConfirmAnswer.NO:
                self.console.line(LineKind.INFORMATION, "Nothing removed.")
                self.logger.info("The person declined the removal.")
                return ExitCode.SUCCESS
            case ConfirmAnswer.UNATTENDED:
                self.console.line(
                    LineKind.REFUSED, f"Nothing removed. Pass {self.YES_OPTION} to remove without asking."
                )
                self.logger.warning("No terminal to ask, and %s was not given.", self.YES_OPTION)
                return ExitCode.FAILURE

    ############################
    # Publicly Exposed Methods #
    ############################

    def off(self, rule: str, reason: Optional[str] = None) -> ExitCode:
        """Turn one rule of a pack off, with its reason.

        Args:
            rule (str): The rule ID, or the name of a language pack's rule, or its key ``<pack>:<rule>``.
            reason (Optional[str]): Why the rule is off, asked when ``None`` or blank.

        Returns:
            ExitCode: ``SUCCESS`` when the rule is off, ``FAILURE`` when no reason was given.

        Raises:
            SERulePackRuleUnknownError: If no pack of the project has the rule.
        """
        config = self.harness()
        settings = self.settings(config)
        if self._already_off(settings, rule):
            self.console.line(LineKind.INFORMATION, f"The rule {rule} is already off.")
            self.logger.info("A rule is already off.")
            return ExitCode.SUCCESS
        owner = self._owner(settings, rule)
        found = None if owner else self.languages.find(config, rule)
        if owner is None and found is None:
            self.logger.error("No pack of the project has the rule asked.")
            raise SERulePackRuleUnknownError(
                f"No pack of the project has the rule {rule}.",
                "Name a rule of a pack added with rule pack add, or of a language pack.",
            )
        text = self._reason(rule, reason)
        if text is None:
            return ExitCode.FAILURE
        if owner is not None:
            self._off_git(settings, owner, rule, text)
        elif found is not None:
            self._off_language(config, settings, found, text)
        self.console.line(LineKind.DONE, f"Turned {rule} off.")
        self.console.line(LineKind.NEXT_STEP, "Run hscaffold upgrade to render the rules for each AI tool.")
        self.logger.info("Turned a rule off.")
        return ExitCode.SUCCESS

    def remove(self, name: str, assume_yes: bool = False) -> ExitCode:
        """Remove a whole pack: its rules, its files, its entry and its stored copy.

        Args:
            name (str): The pack.
            assume_yes (bool): Whether to remove without asking.

        Returns:
            ExitCode: ``SUCCESS`` when the pack is removed or the person declined, ``FAILURE`` when nobody could
                answer.

        Raises:
            SERulePackUnknownError: If no pack of that name was added, or it is a language's.
        """
        config = self.harness()
        settings = self.settings(config)
        pack = settings.pack(name)
        if pack is None or pack.is_language:
            self.logger.error("No pack of the name asked can be removed.")
            raise SERulePackUnknownError(
                f"No pack named {name} was added to the project.",
                "Name a pack added with rule pack add.",
            )
        for rule_id in pack.rules:
            self.console.line(LineKind.INFORMATION, f"The rule {rule_id} leaves.")
        stop = self._approved(assume_yes)
        if stop is not None:
            return stop
        saved = self.files.saved(self.files.paths(settings, name, pack.rules))
        try:
            self.files.remove(settings, name, pack.rules, whole=True)
            self.files.record([item for item in settings.packs or [] if item.name != name])
            self.source.remove(PackKind.RULE, name)
        except (SEException, OSError) as error:
            self.logger.error("Removing the pack failed with %s, so the files are given back.", type(error).__name__)
            self.files.restore(settings, name, saved)
            raise
        self.console.line(LineKind.DONE, f"Removed the pack {name}.")
        self.console.line(LineKind.NEXT_STEP, "Run hscaffold upgrade to render the rules for each AI tool.")
        self.logger.info("Removed a pack with %d rules.", len(pack.rules))
        return ExitCode.SUCCESS
