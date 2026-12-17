from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.check.report_screen import RuleReportScreen
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.exception import (
    SERuleEnforcerKindUnknownError,
    SERuleEnforcerPathMissingError,
    SERuleInputMissingError,
    SERuleRegistryOrphanError,
    SERuleUnknownError,
)
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.rule.index.index import RuleIndexFile


class RuleEnforcement(RulesFlow):
    """The flow of ``hscaffold rule enforce``: name the enforcers of a rule, then report the rule.

    Attributes:
        COMMAND (ClassVar[str]): The command the flow runs.
        index (RuleIndexFile): The reader of the index.
        registry (EnforcementRegistryFile): The reader and writer of the registry.
        checker (RuleCheck): The check that reports the rule.
        screen (RuleReportScreen): The screen that prints the report.
        logger (Logger): The logger of the class.

    Notes:
        - **Nothing is written when an input is refused**, so the registry stays as it was.
        - A second run with the same input changes no byte.
    """

    COMMAND: ClassVar[str] = "rule enforce"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        index: Optional[RuleIndexFile] = None,
        registry: Optional[EnforcementRegistryFile] = None,
        check: Optional[RuleCheck] = None,
        screen: Optional[RuleReportScreen] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            index (Optional[RuleIndexFile]): The index reader, a new one when ``None``.
            registry (Optional[EnforcementRegistryFile]): The registry file, a new one when ``None``.
            check (Optional[RuleCheck]): The check to use, a new one when ``None``.
            screen (Optional[RuleReportScreen]): The screen to use, one on the console when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.index = index if index else RuleIndexFile()
        self.registry = registry if registry else EnforcementRegistryFile()
        self.checker = check if check else RuleCheck()
        self.screen = screen if screen else RuleReportScreen(self.console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _enforcer(self, kind: Optional[str], path: Optional[str], what: Optional[str]) -> Enforcer:
        """Validate the inputs of an enforcer, before anything is written.

        Args:
            kind (Optional[str]): The kind of the enforcer.
            path (Optional[str]): The path of the enforcer, below the project root.
            what (Optional[str]): What the enforcer does.

        Returns:
            Enforcer: The enforcer, its path written with ``/``.

        Raises:
            SERuleEnforcerKindUnknownError: If the kind is missing or unknown.
            SERuleInputMissingError: If ``path`` or ``what`` is missing.
            SERuleEnforcerPathMissingError: If the path does not exist.
        """
        kinds = [item.value for item in EnforcerKind]
        if kind is None or kind not in kinds:
            self.logger.error("The enforcer kind %r is unknown.", kind)
            raise SERuleEnforcerKindUnknownError(
                f"The enforcer kind {kind!r} is unknown.",
                f"Use one of: {', '.join(kinds)}.",
            )
        if not EnforcerKind(kind).needs_path:
            self.logger.error("The enforcer kind %s is written in a rule file.", kind)
            allowed = [item.value for item in EnforcerKind if item.needs_path]
            raise SERuleEnforcerKindUnknownError(
                f"The enforcer kind {kind!r} is written in a rule file.",
                f"Write it in the rule file beside the page, or use one of: {', '.join(allowed)}.",
            )
        if path is None or not path.strip():
            self.logger.error("The option --path is missing.")
            raise SERuleInputMissingError("The option --path is missing.", "Give the path of the enforcer.")
        relative = path.strip().replace("\\", "/")
        if not self.project_path(relative).exists():
            self.logger.error("The enforcer path %s does not exist.", relative)
            raise SERuleEnforcerPathMissingError(
                f"The enforcer path {relative} does not exist.",
                "Give a path that exists below the project root.",
            )
        if what is None or not what.strip():
            self.logger.error("The option --what is missing.")
            raise SERuleInputMissingError("The option --what is missing.", "Say what the enforcer does.")
        return Enforcer(kind=EnforcerKind(kind), path=relative, what=what.strip())

    ############################
    # Publicly Exposed Methods #
    ############################

    def enforce(
        self,
        rule_id: str,
        kind: Optional[str] = None,
        path: Optional[str] = None,
        what: Optional[str] = None,
        remove: Optional[str] = None,
    ) -> ExitCode:
        """Add an enforcer to a rule, or remove the enforcers of a path, then report the rule.

        Args:
            rule_id (str): The rule to enforce.
            kind (Optional[str]): The kind of the enforcer to add.
            path (Optional[str]): The path of the enforcer to add.
            what (Optional[str]): What the enforcer to add does.
            remove (Optional[str]): The path whose enforcers are dropped, instead of adding one.

        Returns:
            ExitCode: ``SUCCESS`` when the rule passes, else ``FAILURE``.

        Raises:
            SERuleUnknownError: If the rule is not in the index.
            SERuleRegistryOrphanError: If the registry holds a rule that is not in the index.
            SERuleEnforcerKindUnknownError: If the kind is missing or unknown.
            SERuleInputMissingError: If ``path`` or ``what`` is missing.
            SERuleEnforcerPathMissingError: If the path does not exist.
        """
        config = self.harness()
        settings = self.settings(config)
        known = [entry.id for entry in self.index.entries(self.project_path(settings.index_path))]
        if rule_id not in known:
            self.logger.error("The rule %s is not in the index.", rule_id)
            raise SERuleUnknownError(f"The rule {rule_id} is not in the index.", "Choose a rule of the index.")
        registry_file = self.project_path(settings.registry_path)
        registry: EnforcementRegistry = self.registry.load(registry_file)
        for orphan in registry.rule_ids:
            if orphan not in known:
                self.logger.error("The registry holds %s, which is not in the index.", orphan)
                raise SERuleRegistryOrphanError(
                    f"The registry holds {orphan}, which is not in the index.",
                    "Remove the entry from the registry.",
                )
        if remove is not None:
            registry = registry.without_path(rule_id, remove)
            self.logger.debug("Dropped the enforcers of %s at %s.", rule_id, remove)
        else:
            registry = registry.with_enforcer(rule_id, self._enforcer(kind, path, what))
        written = self.registry.save(registry_file, registry)
        self.logger.info("Enforcers of %s: registry %s.", rule_id, "written" if written else "unchanged")
        report = self.checker.inspect(self.root, settings, only=rule_id)
        self.screen.show(report, config.project.name)
        return ExitCode.SUCCESS if report.passed else ExitCode.FAILURE
