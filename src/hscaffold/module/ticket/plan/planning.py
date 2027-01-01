from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.orchestrator.pack.choice.choice import WorkflowPackChoice
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.plan.answer.answer import PlanAnswer
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.assignee.assignee import TicketAssignee
from hscaffold.module.ticket.exception import (
    SETicketAgentAnswerInvalid,
    SETicketCheckFailed,
    SETicketPlanApproved,
    SETicketPlanInvalid,
)
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.notify.notify import TicketMomentNotifier
from hscaffold.module.ticket.opening.check.check import TicketCheck
from hscaffold.module.ticket.opening.opening import TicketOpening
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from hscaffold.module.ticket.pack.selection.selection import TicketPackSelection
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts
from hscaffold.module.ticket.plan.importer.importer import PlanImporters
from hscaffold.module.ticket.plan.question.review.review import PlanQuestionReview
from hscaffold.module.ticket.plan.variant.variant import PersonalVariantResolver
from hscaffold.module.ticket.plan.wait.wait import PlanWaitCheck
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.area.area import StartArea
from hscaffold.module.ticket.start.rule.done.done import DoneTickets


class TicketPlanning(TicketFlow):
    """The flow of ``hscaffold ticket plan``: the plan of a ticket, written for the person to approve (UC-F5-02).

    Attributes:
        PROMPT_FILE (ClassVar[str]): The prompt of the planner, in ``conf/templates/ticket``.
        ANSWERS_MAX (ClassVar[int]): The answers asked for, so that an invalid one is sent back once.
        WRITTEN_EVENT (ClassVar[str]): The event written once the plan is.
        TICKET_FILE (ClassVar[str]): The page of the ticket, in its folder.
        PLAN_FILE (ClassVar[str]): The plan, in the ticket's folder.
        NO_PROBLEM (ClassVar[str]): The ``problem`` of the first prompt.
        KEPT_PACK_LINE (ClassVar[str]): The warning of a plan that keeps its pack when another one is named.
        adapter (Optional[AiToolAdapter]): The adapter of the agent, or ``None`` for the configured tool.
        assignee (TicketAssignee): Claims the ticket for the verified person before it is planned (BR-F5-11).
        variants (PersonalVariantResolver): Gives the personal variant of the person's own ticket (REQ-T01-14).
        logger (Logger): The logger of the flow.

    Notes:
        - The order is: the ID, the configuration, the roadmap row, the page of the ticket, its claim, its check, the
          plan already there, the personal variant, its workflow pack, the facts, the planner, the answer, its
          arrangement, its importer check, the plan, its progress, then its view, its warnings and its questions.
        - An importer of a changed name inside the ticket's areas with no owner task refuses the answer
          (REQ-T06-35).
        - The warnings follow every view: they never refuse the plan and never change the exit code.
        - The personal variant applies to the person's own claimed ticket only: its brief additions reach the planner,
          its pack is used when none is named, and ``PLAN.md`` lists every part, or that there is none (BR-F3-11).
        - **A refused variant writes nothing and costs no call of the planner.**
        - **A refused pack writes nothing and costs no call of the planner**, and a plan already there keeps its pack
          (BR-F5-12).
        - **Nothing is written to ``PLAN.md`` before the graph is valid**, and no task of the plan is run.
        - The questions come after the view: they never refuse the plan and never change the exit code.
        - A plan just written is then sent as ``plan-to-approve`` through the sinks of ``orchestrator.notify``.
        - **No ticket text, brief text or answer is logged**, only the ID, paths and counts.
    """

    PROMPT_FILE: ClassVar[str] = "planner.md"
    ANSWERS_MAX: ClassVar[int] = 2
    WRITTEN_EVENT: ClassVar[str] = "Plan written: {tasks} tasks, {waves} waves"
    TICKET_FILE: ClassVar[str] = "TICKET.md"
    PLAN_FILE: ClassVar[str] = "PLAN.md"
    NO_PROBLEM: ClassVar[str] = "none"
    KEPT_PACK_LINE: ClassVar[str] = "{ticket}: the plan keeps its workflow pack {kept}, not {named}."

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        assignee: Optional[TicketAssignee] = None,
        variants: Optional[PersonalVariantResolver] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter of the agent, the first configured tool when ``None``.
            assignee (Optional[TicketAssignee]): The claim of the ticket, one of ``root`` when ``None``.
            variants (Optional[PersonalVariantResolver]): The personal variants, those of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.adapter = adapter
        self.assignee = assignee if assignee else TicketAssignee(root, self.console)
        self.variants = variants if variants else PersonalVariantResolver(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check(self, config: HarnessConfig, ticket_id: str, folder: Path) -> None:
        """Check the page of the ticket.

        Args:
            config (HarnessConfig): The configuration.
            ticket_id (str): The ticket.
            folder (Path): The ticket's folder.

        Raises:
            SETicketCheckFailed: When the page has a problem.
        """
        specs = self.root.joinpath(*self.SPECS_FOLDER.split("/"))
        text = (folder / self.TICKET_FILE).read_text(encoding="utf-8")
        problems = TicketCheck(specs).problems(text, folder, config.modules.specs)
        if problems:
            self.logger.error("The page of %s fails its check with %d problems.", ticket_id, len(problems))
            raise SETicketCheckFailed(
                f"The page of {ticket_id} fails its check: {' '.join(problems)}",
                f"Correct {self.relative(folder / self.TICKET_FILE)}, then plan the ticket again.",
            )
        self.logger.debug("The page of %s passes its check.", ticket_id)

    def _values(self, row: RoadmapTicketRow, facts: Path, problem: str) -> Dict[str, str]:
        """Give the placeholders of the planner's prompt.

        Args:
            row (RoadmapTicketRow): The roadmap row.
            facts (Path): The facts file.
            problem (str): The refusal of the previous answer, or ``none``.

        Returns:
            Dict[str, str]: The value of each placeholder.
        """
        self.logger.debug("Built the prompt values of %s.", row.id)
        return {
            "ticket": row.id,
            "title": row.title,
            "ticket-file": self.relative(self.folder(row.id) / self.TICKET_FILE),
            "facts-file": self.relative(facts),
            "agents": ", ".join(sorted(PlanArrangement.AGENT_ROLES)),
            "problem": problem,
        }

    def _importers(self, config: HarnessConfig) -> PlanImporters:
        """Give the importer check of the configuration's languages.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            PlanImporters: The check of the project.
        """
        pack_ids = [pack_id for pack_id, _ in PackSet().entries(config)]
        self.logger.debug("Checking the importers of %d languages.", len(pack_ids))
        return PlanImporters(self.root, pack_ids)

    def _arrange(
        self, answer: PlanAnswer, importers: PlanImporters, areas: List[str]
    ) -> Tuple[List[PlanTask], List[str], List[str]]:
        """Arrange the tasks of an answer, then check that their changed names have owners.

        Args:
            answer (PlanAnswer): The validated answer of the planner.
            importers (PlanImporters): The importer check.
            areas (List[str]): The areas of the ticket.

        Returns:
            Tuple[List[PlanTask], List[str], List[str]]: The tasks, one sentence per move and the assumptions.

        Raises:
            SEPlanImporterUnownedError: When a file inside the areas imports a changed name and no task owns it.
        """
        tasks, moves = PlanArrangement().arrange(answer.tasks)
        importers.check(tasks, areas)
        self.logger.debug("Arranged %d tasks with %d moves.", len(tasks), len(moves))
        return tasks, moves, answer.assumptions

    def _warn_kept_pack(self, ticket_id: str, plan: TicketPlanFile, workflow: Optional[str]) -> None:
        """Warn that a plan already there keeps its pack, when another one is named.

        Args:
            ticket_id (str): The ticket.
            plan (TicketPlanFile): The plan file.
            workflow (Optional[str]): The pack the person names, ``None`` for none.

        Raises:
            SETicketPlanUnreadable: When the plan cannot be read.
        """
        if workflow is None:
            return
        recorded = plan.workflow()
        kept = recorded[0] if recorded else WorkflowPackChoice.DEFAULT
        if workflow.strip() == kept:
            self.logger.debug("The plan of %s already has the named pack.", ticket_id)
            return
        self.logger.warning("The plan of %s keeps its workflow pack %s.", ticket_id, kept)
        self.console.line(
            LineKind.WARNING, self.KEPT_PACK_LINE.format(ticket=ticket_id, kept=kept, named=workflow.strip())
        )

    async def _show(self, config: HarnessConfig, row: RoadmapTicketRow, folder: Path, plan: TicketPlanFile) -> None:
        """Print the plan view, then its warnings.

        Args:
            config (HarnessConfig): The configuration.
            row (RoadmapTicketRow): The roadmap row.
            folder (Path): The ticket's folder.
            plan (TicketPlanFile): The plan file.
        """
        tasks = plan.tasks()
        files = sorted({path for task in tasks for path in task.files})
        holders = PlannerFacts(self.root, self.root.joinpath(*self.TICKETS_FOLDER.split("/"))).holders(row.id, files)
        assumptions = TicketProgressFile(folder).assumptions()
        self.logger.debug("Showing the plan of %s held by %d tickets.", row.id, len(holders))
        plan.show(row.title, self.relative(folder / self.PLAN_FILE), holders, assumptions)
        warnings = self._importers(config).warnings(tasks, StartArea(self.root).paths(row))
        done = await DoneTickets(self.root, config.git.development_branch).done()
        warnings += PlanWaitCheck().warnings(row.id, tasks, done)
        self.logger.debug("Showing %d warnings of %s.", len(warnings), row.id)
        for warning in warnings:
            self.console.line(LineKind.WARNING, warning)

    async def _present(self, config: HarnessConfig, row: RoadmapTicketRow, folder: Path, plan: TicketPlanFile) -> None:
        """Print the plan view and its warnings, then ask what the plan seems to miss.

        Args:
            config (HarnessConfig): The configuration.
            row (RoadmapTicketRow): The roadmap row.
            folder (Path): The ticket's folder.
            plan (TicketPlanFile): The plan file.

        Notes:
            - An answer writes the plan again, and that write keeps the recorded personal variant (REQ-T01-14).
        """
        await self._show(config, row, folder, plan)
        review = PlanQuestionReview(self.root, folder, self.console)
        review.plan = TicketPlanFile(folder, keeps_variant=True)
        if review.review(row.title):
            self.logger.debug("The plan of %s was written again, showing it again.", row.id)
            await self._show(config, row, folder, plan)

    async def _plan(
        self, config: HarnessConfig, row: RoadmapTicketRow, facts: Path, variant: Optional[PersonalVariant]
    ) -> Tuple[List[PlanTask], List[str], List[str]]:
        """Ask the planner, sending back an answer that is refused once.

        Args:
            config (HarnessConfig): The configuration.
            row (RoadmapTicketRow): The roadmap row.
            facts (Path): The facts file.
            variant (Optional[PersonalVariant]): The personal variant that applies, ``None`` for none.

        Returns:
            Tuple[List[PlanTask], List[str], List[str]]: The tasks, one sentence per move and the assumptions.

        Raises:
            SETicketPlanInvalid: When the last answer is refused.

        Notes:
            - The errors of the AI tool itself are not caught here.
        """
        agent = TicketAgent(self.root, self.adapter)
        if variant:
            self.logger.debug("Adding %d personal briefs for %s.", len(variant.briefs), row.id)
            agent.requests.apply_briefs({brief.kind: brief.text for brief in variant.briefs})
        template = AppConfigFile().templates(TicketOpening.TEMPLATE_OWNER) / self.PROMPT_FILE
        importers = self._importers(config)
        areas = StartArea(self.root).paths(row)
        problem = self.NO_PROBLEM
        refusal: Optional[Exception] = None
        for attempt in range(1, self.ANSWERS_MAX + 1):
            self.logger.debug("Asking the planner of %s, answer %d.", row.id, attempt)
            try:
                answer = await agent.ask(
                    config, AgentKind.PLANNER, row.id, template, self._values(row, facts, problem), PlanAnswer
                )
                return self._arrange(answer, importers, areas)
            except (SETicketAgentAnswerInvalid, SEGraphError) as error:
                problem = error.cause
                refusal = error
            self.logger.warning("The answer %d of the planner of %s is refused.", attempt, row.id)
        self.logger.error("The planner of %s gave no valid plan.", row.id)
        raise SETicketPlanInvalid(
            f"The planner gave no valid plan for {row.id}: {problem}",
            "Run the command again.",
        ) from refusal

    ############################
    # Publicly Exposed Methods #
    ############################

    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode:
        """Write the ``PLAN.md`` of a ticket and print its view.

        Args:
            ticket_id (str): The ticket ID, as ``T5.06``.
            workflow (Optional[str]): The workflow pack the person names, ``None`` for none (UC-F5-12).
            ask (bool): Whether the person may be asked to confirm a proposed pack.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``, once the plan view is printed.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketUnknown: When the roadmap has no row for the ticket.
            SETicketAssigneeHeld: When the ticket is someone else's.
            SETicketAssigneeUnverified: When the account is not the one of an active person.
            SETicketAssigneeUnattended: When a question is needed and nobody can answer.
            SETicketAssigneeDeclined: When the person does not confirm the claim.
            SETicketCheckFailed: When ``TICKET.md`` fails its check.
            SETicketPlanApproved: When the plan is approved, which is never replaced.
            SETicketPlanInvalid: When the last answer of the planner is refused.
            SEClaimFileInvalid: When the claims file cannot be read or does not validate.
            SEPersonalSettingsUnreadable: When the personal settings cannot be read.
            SEPersonalSettingsInvalid: When the personal settings are refused.
            SEPersonalVariantInsideRepository: When a file of the personal variant is inside the repository.
            SEPersonalVariantRefused: When a part of the variant would change what a variant may not change.
            SEPersonalVariantUnreadable: When a file of the personal variant cannot be read.
            SETicketPackRefused: When the pack that is named, set or confirmed cannot be used.
        """
        identifier = self.ticket_id(ticket_id)
        config = self.harness()
        row = Roadmap(self.root).find(identifier)
        folder = self.folder(identifier)
        self.logger.debug("Checking the assignee.")
        await self.assignee.require(identifier)
        if not (folder / self.TICKET_FILE).is_file():
            self.logger.info("%s has no page, opening it first.", identifier)
            await TicketOpening(self.root, self.console, self.adapter).open_ticket(identifier)
        self.assignee.write_line(identifier)
        self._check(config, identifier, folder)
        plan = TicketPlanFile(folder, console=self.console)
        if plan.exists():
            if plan.approved():
                self.logger.error("The plan of %s is approved.", identifier)
                raise SETicketPlanApproved(
                    f"The plan of {identifier} is approved and is never replaced.",
                    "Run the plan with hscaffold ticket run.",
                )
            self.logger.info("The plan of %s awaits approval, showing it.", identifier)
            await self._present(config, row, folder, plan)
            self._warn_kept_pack(identifier, plan, workflow)
            return ExitCode.SUCCESS
        variant = self.variants.for_ticket(identifier, config)
        if workflow is None and variant and variant.pack:
            self.logger.debug("Using the personal workflow pack of %s.", identifier)
            pack = variant.pack
        else:
            pack = TicketPackSelection(self.root, self.console).select(identifier, config.orchestrator, workflow, ask)
        tickets = self.root.joinpath(*self.TICKETS_FOLDER.split("/"))
        facts = PlannerFacts(self.root, tickets, importers=self._importers(config)).write(row)
        tasks, moves, assumptions = await self._plan(config, row, facts, variant)
        plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None, variant)
        progress = TicketProgressFile(folder)
        progress.create()
        progress.add_assumptions(assumptions)
        for move in moves:
            progress.add_event(move)
        progress.add_event(self.WRITTEN_EVENT.format(tasks=len(tasks), waves=len(plan.waves())))
        await self._present(config, row, folder, plan)
        profile = self.adapter.desktop_profile() if self.adapter else None
        await TicketMomentNotifier(self.root).notify(
            NotifyEvent.PLAN_TO_APPROVE, identifier, profile, moment=plan.digest()
        )
        self.logger.info("Planned %s with %d tasks.", identifier, len(tasks))
        return ExitCode.SUCCESS
