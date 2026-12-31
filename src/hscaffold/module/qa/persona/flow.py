from __future__ import annotations

# Standard library imports
import asyncio
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.qa.persona.draw.draw import PersonaDraw
from hscaffold.model.module.qa.persona.inventory.inventory import PersonaInventory
from hscaffold.module.lifecycle.flow import LifecycleFlow
from hscaffold.module.qa.persona.agent.agent import PersonaAgent
from hscaffold.module.qa.persona.bundle.bundle import SpecBundle
from hscaffold.module.qa.persona.exception import SEPersonaModuleOff, SEPersonaToolMissing
from hscaffold.module.qa.persona.roster.roster import PersonaRoster
from hscaffold.module.qa.persona.store.store import PersonaStore
from hscaffold.module.qa.persona.table.table import PersonaTable


class PersonaFlow(LifecycleFlow):
    """The flow that draws, validates, writes and prints the QA personas from the specifications.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        MODULE_KEY (ClassVar[str]): The key of ``harness.yaml`` that switches the module on.
        MODULE_LINE (ClassVar[str]): The line to add under ``modules`` to switch the module on.
        SPECS_FOLDER (ClassVar[str]): The specifications folder, relative to the project root.
        PERSONAS_FOLDER (ClassVar[str]): The personas folder, relative to the project root.
        root (Path): The project root.
        dry_run (bool): Whether nothing is written.
        adapter (Optional[AiToolAdapter]): The adapter given, or ``None`` to take the first of the configuration.
        lookup (AdapterLookup): The lookup of the adapters.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the flow.

    Notes:
        - **No record value and no prompt is logged**, only counts and ids.
    """

    COMMAND: ClassVar[str] = "qa personas"
    MODULE_KEY: ClassVar[str] = "modules.qa"
    MODULE_LINE: ClassVar[str] = "qa: true"
    SPECS_FOLDER: ClassVar[str] = "docs/specs"
    PERSONAS_FOLDER: ClassVar[str] = "qa/personas"

    def __init__(
        self,
        roots: ScopeRoots,
        dry_run: bool = False,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            dry_run (bool): Whether to write nothing.
            adapter (Optional[AiToolAdapter]): The adapter to run the agent with, the configured one when ``None``.
            lookup (Optional[AdapterLookup]): The adapter lookup, a new one when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, AiToolScope.PROJECT, console)
        self.logger = logger if logger else getLogger(__name__)
        self.root = roots.project
        self.dry_run = dry_run
        self.adapter = adapter
        self.lookup = lookup if lookup else AdapterLookup()

    ############################
    # Internal Helpers Methods #
    ############################

    def _adapter_for(self, config: HarnessConfig) -> AiToolAdapter:
        """Find the adapter to run the agent with.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AiToolAdapter: The adapter given, else the first of the configured tools.

        Raises:
            SEPersonaToolMissing: When none was given and the configuration lists no tool.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        if not adapters:
            self.logger.error("The configuration lists no AI tool.")
            raise SEPersonaToolMissing(
                "The configuration lists no AI tool.",
                f"Add an AI tool to ai-tools in {self.CONFIG_FILE}.",
            )
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

    def _draw(self, bundle: SpecBundle, config: HarnessConfig, roster: PersonaRoster) -> PersonaDraw:
        """Export the specifications outside the project and run the agent on them.

        Args:
            bundle (SpecBundle): The specifications.
            config (HarnessConfig): The validated ``harness.yaml``.
            roster (PersonaRoster): The roster that validates the records.

        Returns:
            PersonaDraw: What the agent drew.
        """
        if self.adapter is not None:
            tool = AgentRouting(config).tool_for(AgentKind.PERSONA_WRITER)
            routing = AgentRouting(config, adapters={tool: self.adapter})
        else:
            routing = AgentRouting(config, lookup=self.lookup)
        with tempfile.TemporaryDirectory(prefix="hscaffold-personas-") as folder:
            export = bundle.export(Path(folder))
            self.logger.debug("Exported the specifications for the agent.")
            agent = PersonaAgent(roster, routing=routing, journal=CallJournal(self.root))
            return asyncio.run(agent.draw(config, export))

    ############################
    # Publicly Exposed Methods #
    ############################

    def personas(self) -> ExitCode:
        """Draw, validate, write and print the personas.

        Returns:
            ExitCode: ``FAILURE`` when a record was refused, else ``SUCCESS``.

        Raises:
            SEPersonaModuleOff: When ``modules.qa`` is false.
        """
        config = self._load_config()
        if not config.modules.qa:
            self.logger.error("The module %s is off.", self.MODULE_KEY)
            raise SEPersonaModuleOff(
                f"The module {self.MODULE_KEY} is false in {self.CONFIG_FILE}.",
                f"Add the line {self.MODULE_LINE} under modules in {self.CONFIG_FILE}.",
            )
        bundle = SpecBundle(self.root / self.SPECS_FOLDER)
        ids = bundle.ids()
        checksum = bundle.checksum()
        store = PersonaStore(self.root / self.PERSONAS_FOLDER)
        previous = store.records()
        index = store.inventory()
        if index is not None and index.checksum == checksum and previous:
            self.logger.debug("The specifications are unchanged.")
            for line in PersonaTable().lines(previous):
                self.console.write(line)
            self.console.write("The specifications are unchanged: no persona was drawn and nothing was written.")
            return ExitCode.SUCCESS
        self._adapter_for(config)
        roster = PersonaRoster(ids)
        drawn = self._draw(bundle, config, roster)
        refusals = drawn.refusals
        personas, added, retired = roster.merge(drawn.personas, previous)
        for line in PersonaTable().lines(personas):
            self.console.write(line)
        self.console.write(f"Added: {', '.join(added) if added else 'none'}.")
        self.console.write(f"Retired: {', '.join(retired) if retired else 'none'}.")
        if self.dry_run:
            self.logger.debug("Dry run: nothing is written.")
            self.console.write("Dry run: nothing was written.")
        else:
            written = store.write(personas, PersonaInventory(checksum=checksum, personas=[p.id for p in personas]))
            self.logger.info("Wrote %d persona files.", len(written))
            self.console.write(f"Wrote {len(written)} files to {self.PERSONAS_FOLDER}.")
        for refusal in refusals:
            self.console.write(refusal)
        return ExitCode.FAILURE if refusals else ExitCode.SUCCESS
