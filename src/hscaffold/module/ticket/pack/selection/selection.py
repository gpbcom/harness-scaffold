from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.engine.orchestrator.pack.choice.choice import WorkflowPackChoice
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackError
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.module.ticket.pack.exception import SETicketPackRefused
from hscaffold.module.ticket.pack.proposal.proposal import WorkflowPackProposal
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.variant.variant import PersonalVariantResolver


class TicketPackSelection:
    """Selects the workflow pack of a ticket: named, proposed and confirmed, or kept (UC-F5-12).

    Attributes:
        ANSWER_FROM (ClassVar[str]): The option that answers the question without a terminal.
        QUESTION (ClassVar[str]): The question that proposes a pack, with its ticket and pack to fill in.
        PROPOSAL_WARNING (ClassVar[str]): The warning of a proposal nobody confirmed, with its ticket, pack and
            current pack to fill in.
        root (Path): The project root.
        console (TerminalConsole): The console that asks and warns.
        packs (WorkflowPackFile): The reader of the packs.
        proposal (WorkflowPackProposal): The proposal of a pack from the size of a ticket.
        personal (Optional[WorkflowPackFile]): The reader of the person's own packs, built from their settings when
            ``None``.
        logger (Logger): The logger of the selection.

    Notes:
        - **A ticket never changes pack without the person's confirmation** (BR-F5-12).
        - **The personal settings are read only for a plan that records a personal pack** (REQ-T01-14).
    """

    ANSWER_FROM: ClassVar[str] = "--workflow"
    QUESTION: ClassVar[str] = "{ticket} is sized for {pack}. Plan it with {pack}?"
    PROPOSAL_WARNING: ClassVar[str] = (
        "{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}."
    )

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        packs: Optional[WorkflowPackFile] = None,
        proposal: Optional[WorkflowPackProposal] = None,
        personal: Optional[WorkflowPackFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the selection.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            packs (Optional[WorkflowPackFile]): The reader of the packs, that of the shipped packs when ``None``.
            proposal (Optional[WorkflowPackProposal]): The proposal, one of ``root`` when ``None``.
            personal (Optional[WorkflowPackFile]): The reader of the person's own packs, built only when needed when
                ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console if console else TerminalConsole()
        self.packs = packs if packs else WorkflowPackFile()
        self.proposal = proposal if proposal else WorkflowPackProposal(root)
        self.personal = personal
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, name: str) -> WorkflowPack:
        """Read the pack chosen for a ticket.

        Args:
            name (str): The name of the pack.

        Returns:
            WorkflowPack: The checked pack.

        Raises:
            SETicketPackRefused: If the pack is missing, unreadable, invalid or excludes the engine.
        """
        try:
            pack = self.packs.read(name)
        except SEWorkflowPackError as error:
            self.logger.error("Refused the workflow pack %s: %s.", name, type(error).__name__)
            raise SETicketPackRefused(
                f"Cannot use the workflow pack {name}. "  # noqa: E501
                f"{error.cause}",
                error.action,
            ) from error
        self.logger.info("Chose the workflow pack %s.", pack.name)
        return pack

    def _personal_reader(self, name: str) -> WorkflowPackFile:
        """Give the reader of the person's own packs.

        Args:
            name (str): The name of the personal pack to read.

        Returns:
            WorkflowPackFile: The given reader, else one of the packs folder of the personal settings.

        Raises:
            SETicketPackRefused: If the settings name no folder of personal packs.
            SEPersonalSettingsUnreadable: If the personal settings cannot be read.
            SEPersonalSettingsInvalid: If the personal settings are refused.
        """
        if self.personal is not None:
            self.logger.debug("Using the given reader of the personal packs.")
            return self.personal
        folder = PersonalVariantResolver(self.root).packs_folder(PersonalSettingsFile().read().method)
        if folder is None:
            self.logger.error("Refused the workflow pack %s: no personal folder.", name)
            raise SETicketPackRefused(
                f"Cannot use the personal workflow pack {name}. "  # noqa: E501
                "No folder of personal packs is set.",
                "Set method.overrides-dir to the folder that holds the pack, or plan the ticket again.",
            )
        self.logger.debug("Reading the personal packs from the settings.")
        return WorkflowPackFile(folder=folder)

    def _read_personal(self, name: str) -> WorkflowPack:
        """Read the personal pack that a plan records.

        Args:
            name (str): The name of the pack.

        Returns:
            WorkflowPack: The checked pack.

        Raises:
            SETicketPackRefused: If there is no personal folder, or the pack is missing or refused.
            SEPersonalSettingsUnreadable: If the personal settings cannot be read.
            SEPersonalSettingsInvalid: If the personal settings are refused.

        Notes:
            - The message leaves out the cause of the reader, which may hold a path of the home folder.
        """
        reader = self._personal_reader(name)
        try:
            pack = reader.read(name)
        except SEWorkflowPackError as error:
            self.logger.error("Refused the workflow pack %s: %s.", name, type(error).__name__)
            raise SETicketPackRefused(
                f"Cannot use the personal workflow pack {name}. "  # noqa: E501
                "It is missing or refused.",
                error.action,
            ) from error
        self.logger.info("Chose the personal workflow pack %s.", pack.name)
        return pack

    def _keep(self, current: str, warning: str) -> WorkflowPack:
        """Keep the current pack of a ticket, telling the person why the proposed one is left.

        Args:
            current (str): The name of the current pack.
            warning (str): The console line that names the proposed pack.

        Returns:
            WorkflowPack: The current pack.

        Raises:
            SETicketPackRefused: If the current pack cannot be used.
        """
        self.logger.warning("The proposed workflow pack is not confirmed, so %s is kept.", current)
        self.console.line(LineKind.WARNING, warning)
        return self._read(current)

    ############################
    # Publicly Exposed Methods #
    ############################

    def select(
        self,
        ticket_id: str,
        config: Optional[OrchestratorConfig],
        named: Optional[str] = None,
        ask: bool = True,
    ) -> WorkflowPack:
        """Select the pack to plan a ticket with.

        Args:
            ticket_id (str): The ticket ID, as ``T5.06``.
            config (Optional[OrchestratorConfig]): The ``orchestrator`` section of the project, if it has one.
            named (Optional[str]): The pack the person names, ``None`` for none.
            ask (bool): Whether the person may be asked to confirm a proposed pack.

        Returns:
            WorkflowPack: The named pack, the confirmed one, or the current one of the project.

        Raises:
            SETicketPackRefused: If the named, current or answered pack cannot be used.
            SETicketRoadmapUnreadable: If the ticket graph is missing or not JSON.
            SEAppConfigUnreadable: If ``app.yaml`` cannot be read.
        """
        if named is not None:
            self.logger.debug("A pack is named for %s.", ticket_id)
            return self._read(named.strip())
        current = WorkflowPackChoice(self.packs).name_for(config)
        proposed = self.proposal.propose(ticket_id)
        if proposed is None or proposed == current:
            self.logger.debug("No other pack is proposed for %s.", ticket_id)
            return self._read(current)
        try:
            self.packs.read(proposed)
        except SEWorkflowPackError as error:
            return self._keep(
                current,
                f"The proposed pack {proposed} cannot be used, so {ticket_id} is planned with {current}. "  # noqa: E501
                f"{error.cause}",
            )
        warning = self.PROPOSAL_WARNING.format(ticket=ticket_id, pack=proposed, current=current)
        if not ask:
            return self._keep(current, warning)
        prompt = ChoicePrompt(
            self.console,
            self.QUESTION.format(ticket=ticket_id, pack=proposed),
            self.ANSWER_FROM,
            choices=[proposed, current],
            default=proposed,
        )
        try:
            answer = prompt.ask()
        except SETerminalNonInteractiveError:
            return self._keep(current, warning)
        return self._read(answer)

    def recorded(self, plan: TicketPlanFile) -> WorkflowPack:
        """Read the pack that the plan of a ticket records, as its run does (FL-F5-02).

        Args:
            plan (TicketPlanFile): The plan of the ticket.

        Returns:
            WorkflowPack: The recorded pack, or the default one when the plan records none.

        Raises:
            SETicketPackRefused: If the pack cannot be used.
            SETicketPlanUnreadable: If the plan exists but cannot be read.
            SEPersonalSettingsUnreadable: If a personal pack is recorded and the personal settings cannot be read.
            SEPersonalSettingsInvalid: If a personal pack is recorded and the personal settings are refused.
        """
        workflow = plan.workflow()
        self.logger.debug("Reading the pack that the plan records.")
        if workflow and plan.section.personal_workflow(plan.variant_lines()) == workflow[0]:
            return self._read_personal(workflow[0])
        return self._read(workflow[0] if workflow else WorkflowPackChoice.DEFAULT)
