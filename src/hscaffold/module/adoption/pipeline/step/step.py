from __future__ import annotations

# Standard library imports
import asyncio
from importlib import import_module
from inspect import getmembers, isclass
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.base_exceptions import SEError, SEInvalidModelException
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.git.protection import ProtectionReader
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.pipeline.ci.ci import CiRuleReader
from hscaffold.module.adoption.pipeline.hook.hook import HookRuleReader
from hscaffold.module.adoption.pipeline.join.join import RuleJoin
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering
from hscaffold.module.adoption.pipeline.owner.owner import CodeOwnerRuleReader
from hscaffold.module.adoption.pipeline.protection.protection import ProtectionRuleReader
from hscaffold.module.adoption.step.step import AdoptStep


class PipelineStep(AdoptStep):
    """Step of ``adopt`` that reads what CI, hooks, CODEOWNERS and branch protection enforce.

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.PIPELINE``.
        NO_CI (ClassVar[str]): The sentence shown when the project has no CI.
        BRANCHES (ClassVar[Tuple[str, ...]]): The branches whose protection is read.
        READER_MODULE (ClassVar[str]): The module, below an adapter's package, that holds its protection reader.
        SOURCES_HEADERS (ClassVar[Tuple[str, str]]): The column headers of the table of sources.
        NOT_READ (ClassVar[str]): The words that tell a subject was not read.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing shown, stored or logged holds a secret**: the readers mask every command.
        - The protection readers are found from the registry, never named: the step knows no adapter.
        - A source that cannot be read is a gap, and never ends the run.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.PIPELINE
    NO_CI: ClassVar[str] = "No CI found."
    BRANCHES: ClassVar[Tuple[str, ...]] = ("main", "develop")
    READER_MODULE: ClassVar[str] = "protection.protection"
    SOURCES_HEADERS: ClassVar[Tuple[str, str]] = ("Source", "Rules")
    NOT_READ: ClassVar[str] = "not read"

    def __init__(
        self,
        state: AdoptState,
        console: TerminalConsole,
        registry: Registry,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            state (AdoptState): The state the steps of the flow share.
            console (TerminalConsole): The console the step talks to the person through.
            registry (Registry): The registry of packs and adapters.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__(state, console, registry)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _readers(self) -> List[ProtectionReader]:
        """Find the protection reader of every registered Git host adapter.

        Returns:
            List[ProtectionReader]: One reader per adapter that ships one, in the registry's order.
        """
        readers: List[ProtectionReader] = []
        for entry in self.registry.scan(RegistryKind.GIT_HOST):
            package = entry.target.split(entry.TARGET_SEPARATOR)[0].rpartition(".")[0]
            try:
                module = import_module(f"{package}.{self.READER_MODULE}")
            except ImportError:
                self.logger.debug("The adapter %s ships no protection reader.", entry.name)
                continue
            for _, found in getmembers(module, isclass):
                if issubclass(found, ProtectionReader) and found.__module__ == module.__name__:
                    readers.append(found())
        self.logger.debug("Found %d protection readers.", len(readers))
        return readers

    def _protection(
        self, numbering: RuleNumbering, readers: Sequence[ProtectionReader], host: Optional[HostFinding]
    ) -> ProtectionRuleReader:
        """Build the reader of the branch protection, with the adapter of the host when it can be built.

        Args:
            numbering (RuleNumbering): The counter of rule ids.
            readers (Sequence[ProtectionReader]): The protection readers.
            host (Optional[HostFinding]): The Git host the scan found.

        Returns:
            ProtectionRuleReader: A reader with the adapter, or one that lists each branch as not read.
        """
        if host is None or host.adapter_id is None or host.address is None or "/" not in host.address:
            self.logger.debug("No Git host adapter serves the project.")
            return ProtectionRuleReader(numbering)
        reader = next((item for item in readers if host.adapter_id == item.HOST_ID), None)
        if reader is None:
            self.logger.debug("No protection reader serves the host.")
            return ProtectionRuleReader(numbering)
        name, _, path = host.address.partition("/")
        known = {item.value: item for item in GitHost}
        try:
            adapter_class = self.registry.get(RegistryKind.GIT_HOST, host.adapter_id)
            adapter: GitHostAdapter = adapter_class(
                GitConfig(host=known.get(host.adapter_id, GitHost.PLAIN), repository=path), GitCaller.AGENT
            )
        except (SEError, SEInvalidModelException) as error:
            self.logger.warning("The Git host adapter cannot be built: %s.", type(error).__name__)
            return ProtectionRuleReader(numbering)
        self.logger.debug("Built the Git host adapter of %s.", name)
        return ProtectionRuleReader(numbering, reader, adapter)

    def _show(self, counts: Sequence[Tuple[str, int]], has_ci: bool, gaps: Sequence[ScanGap]) -> None:
        """Show the rules read per source kind, the missing CI and every gap.

        Args:
            counts (Sequence[Tuple[str, int]]): The label of each source kind and its number of rules.
            has_ci (bool): Whether the project has any CI.
            gaps (Sequence[ScanGap]): The gaps.
        """
        self.console.table([(label, str(count)) for label, count in counts], self.SOURCES_HEADERS)
        if not has_ci:
            self.console.line(LineKind.WARNING, self.NO_CI)
        for gap in gaps:
            self.console.line(LineKind.WARNING, f"{gap.subject}: {self.NOT_READ}: {gap.reason}")
        self.logger.debug("Showed %d sources and %d gaps.", len(counts), len(gaps))

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Read what the pipeline enforces, join it into the rules and keep every gap.

        Notes:
            - Nothing changes when the state holds no scan.
        """
        scan = self.state.scan
        if scan is None:
            self.logger.warning("The pipeline is not read: the state holds no scan.")
            return
        numbering = RuleNumbering([rule.id for rule in self.state.rules])
        readers = self._readers()
        ci_reader = CiRuleReader(self.state.root, readers, numbering)
        ci_rules, ci_gaps = ci_reader.read(scan.ci_files)
        hook_rules, hook_gaps = HookRuleReader(self.state.root, numbering).read(scan.hooks)
        owner_rules, owner_gaps = CodeOwnerRuleReader(self.state.root, numbering).read(scan.code_owners)
        protection = self._protection(numbering, readers, scan.host)
        self.logger.debug("Reading the branch protection off the event loop.")
        protection_rules, protection_gaps = await asyncio.to_thread(protection.read, self.BRANCHES)
        found: List[ExtractedRule] = [*ci_rules, *hook_rules, *owner_rules, *protection_rules]
        gaps = [*ci_gaps, *hook_gaps, *owner_gaps, *protection_gaps]
        self.state.rules = RuleJoin().join(self.state.rules, found)
        self.state.not_read = self.state.not_read + gaps
        counts = [
            ("CI", len(ci_rules)),
            ("Hooks", len(hook_rules)),
            ("Code owners", len(owner_rules)),
            ("Branch protection", len(protection_rules)),
        ]
        self._show(counts, ci_reader.found_ci(scan.ci_files), gaps)
        self.logger.info("Read %d rules and %d gaps of the pipeline.", len(found), len(gaps))
