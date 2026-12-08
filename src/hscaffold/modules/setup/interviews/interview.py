from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.config.ai_tools.enums import AiToolId
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.interviews.findings.finding import ScanFinding
from hscaffold.models.interviews.records.record import InterviewRecord
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.lifecycle.toolsets.toolset import Toolset
from hscaffold.modules.setup.interviews.answers.interview_answer_recorder import AnswerRecorder
from hscaffold.modules.setup.interviews.exceptions import SEInterviewOptionsConflict, SEInterviewToolMissing
from hscaffold.modules.setup.interviews.proposals.interview_proposal_scan import ProposalScan
from hscaffold.modules.setup.interviews.records.interview_record_file import InterviewRecordFile
from hscaffold.modules.setup.interviews.reports.interview_report import InterviewReport
from hscaffold.modules.setup.interviews.resumes.interview_resume import InterviewResume
from hscaffold.modules.setup.interviews.reviews.interview_review import InterviewReview
from hscaffold.modules.setup.interviews.revisits.interview_revisit import InterviewRevisit
from hscaffold.modules.setup.interviews.skills.interview_skill_install import InterviewSkillInstall
from hscaffold.modules.setup.interviews.sources.interview_source import QuestionSource
from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.exceptions import SETerminalNonInteractiveError


class Interview:
    """Start the requirements interview on an empty or an existing project (UC-F11-01).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file of the project.
        PROPOSED_BY (ClassVar[str]): Who proposes what the scan finds.
        NO_CATALOGUE_VERSION (ClassVar[str]): The catalogue version of a record with no catalogue.
        NO_TOOL (ClassVar[str]): The AI tool of a record when none is configured.
        NON_INTERACTIVE (ClassVar[str]): The refusal when there is no terminal.
        NO_CONFIG (ClassVar[str]): The line printed when there is no ``harness.yaml``.
        NO_CATALOGUE (ClassVar[str]): The line printed when there is no question source.
        RECORD_KEPT (ClassVar[str]): The line printed when the record exists.
        RESUME_OFFER (ClassVar[str]): The line printed after ``RECORD_KEPT``, to resume or review the interview.
        RECORD_CREATED (ClassVar[str]): The line printed when the record is created.
        SKILL_WRITTEN (ClassVar[str]): The line printed for each skill file written.
        NOTHING_FOUND (ClassVar[str]): The line printed when the scan of a project finds nothing.
        PROPOSAL (ClassVar[str]): The line printed for each finding.
        NEXT_STEP (ClassVar[str]): The line printed for each tool interviewed.
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the engine.
        tool (Optional[AiToolId]): The only tool to interview with, every tool when ``None``.
        source (Optional[QuestionSource]): The question catalogue, none when ``None``.
        today (date): The date written in the record.
        toolset (Toolset): The adapters.
        console (TerminalConsole): The console the lines are printed through.
        logger (Logger): Logger instance.

    Notes:
        - **A proposal stays a proposal until the person chooses it** (BR-F11-03).
        - No tool's interactive session is started: the flow prints which skill to start (D30).
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    PROPOSED_BY: ClassVar[str] = "scan"
    NO_CATALOGUE_VERSION: ClassVar[str] = "none"
    NO_TOOL: ClassVar[str] = "none"
    NON_INTERACTIVE: ClassVar[str] = "The interview needs a person: run hscaffold interview in a terminal."
    NO_CONFIG: ClassVar[str] = (
        "No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill."
    )
    NO_CATALOGUE: ClassVar[str] = "The question catalogue is not shipped yet, so the record lists no topic."
    RECORD_KEPT: ClassVar[str] = "{path} already exists and is kept as it is."
    RESUME_OFFER: ClassVar[str] = (
        "Resume it with hscaffold interview --resume, or review it with hscaffold interview --review."
    )
    RECORD_CREATED: ClassVar[str] = "Created {path}."
    SKILL_WRITTEN: ClassVar[str] = "Wrote {path}."
    NOTHING_FOUND: ClassVar[str] = "The scan found nothing it recognises."
    PROPOSAL: ClassVar[str] = "{key}: {value} (Proposed, from {source})"
    NEXT_STEP: ClassVar[str] = "Next: start the interview skill in {tool}."

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        tool: Optional[AiToolId] = None,
        source: Optional[QuestionSource] = None,
        today: Optional[date] = None,
        toolset: Optional[Toolset] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the interview flow.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            engine_version (str): The version of the engine, written in the manifests.
            tool (Optional[AiToolId]): The only tool to interview with, every tool when ``None``.
            source (Optional[QuestionSource]): The question catalogue, none when ``None``.
            today (Optional[date]): The date of the record, today when ``None``.
            toolset (Optional[Toolset]): The adapters, a new toolset when ``None``.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.roots = roots
        self.engine_version = engine_version
        self.tool = tool
        self.source = source
        self.today = today if today else date.today()
        self.toolset = toolset if toolset else Toolset()
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _tools(self, config: HarnessConfig) -> List[AiToolId]:
        """Pick the tools to interview with.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[AiToolId]: The tool asked for, else every tool of the configuration.

        Raises:
            SEInterviewToolMissing: If there is no tool, or the tool asked for is not configured.
        """
        configured = [item.id for item in config.ai_tools]
        if not configured or (self.tool is not None and self.tool not in configured):
            names = ", ".join(item.value for item in AiToolId)
            self.logger.error("No AI tool to interview with among %d configured.", len(configured))
            raise SEInterviewToolMissing(
                "No AI coding tool to interview with.",
                f"Add one of {names} to the ai-tools of harness.yaml, or choose one of them.",
            )
        chosen = [self.tool] if self.tool is not None else configured
        self.logger.debug("Interviewing with %d tools.", len(chosen))
        return chosen

    def _record(self, config: Optional[HarnessConfig], findings: List[ScanFinding]) -> InterviewRecord:
        """Build the new record, with the findings proposed.

        Args:
            config (Optional[HarnessConfig]): The configuration, if any.
            findings (List[ScanFinding]): What the scan found.

        Returns:
            InterviewRecord: A draft record.
        """
        if self.tool is not None:
            ai_tool = self.tool.value
        elif config is not None and config.ai_tools:
            ai_tool = config.ai_tools[0].id.value
        else:
            ai_tool = self.NO_TOOL
        self.logger.debug("Building the record for the tool %s.", ai_tool)
        recorder = AnswerRecorder()
        record = recorder.begin(
            config.project.name if config is not None else self.roots.project.name,
            self.source.catalogue_version() if self.source else self.NO_CATALOGUE_VERSION,
            ai_tool,
            self.today,
            self.source.topics() if self.source else [],
        )
        if self.source is None:
            return record
        for finding in findings:
            for topic in self.source.topics():
                for question in self.source.questions(topic.id):
                    if question.harness_key == finding.harness_key:
                        record = recorder.propose(
                            record, question, finding.value, self.PROPOSED_BY, finding.source, self.today
                        )
        return record

    def _write_record(self, config: Optional[HarnessConfig], findings: List[ScanFinding]) -> None:
        """Create the record, or keep the existing one.

        Args:
            config (Optional[HarnessConfig]): The configuration, if any.
            findings (List[ScanFinding]): What the scan found.
        """
        path = InterviewRecordFile.RECORD_PATH
        target = self.roots.project / path
        if target.exists():
            self.logger.debug("The record %s exists and is kept.", path)
            self.console.write(self.RECORD_KEPT.format(path=path))
            self.console.write(self.RESUME_OFFER)
            return
        InterviewRecordFile().write(target, self._record(config, findings))
        self.logger.info("Created the record %s.", path)
        self.console.write(self.RECORD_CREATED.format(path=path))
        if self.source is None:
            self.console.write(self.NO_CATALOGUE)

    ############################
    # Publicly Exposed Methods #
    ############################

    def interview(self) -> ExitCode:
        """Start the interview: install its skill, create the record and print the proposals.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SETerminalNonInteractiveError: If there is no terminal.
            SEInterviewToolMissing: If there is no AI coding tool to interview with.

        Notes:
            - With no terminal nothing is read or written.
        """
        if not self.console.probe.is_interactive():
            self.logger.error("The interview needs a terminal.")
            raise SETerminalNonInteractiveError(self.NON_INTERACTIVE, "Run it again from a terminal.")
        config_path = self.roots.project / self.CONFIG_FILE
        config = HarnessConfigFile().load(config_path) if config_path.exists() else None
        scan = ProposalScan(self.roots.project)
        findings = scan.findings()
        holds_project = scan.holds_project()
        tools: List[AiToolId] = []
        if config is not None:
            tools = self._tools(config)
            for path in InterviewSkillInstall(self.roots, self.engine_version, self.toolset).install(config, self.tool):
                self.console.write(self.SKILL_WRITTEN.format(path=path))
        else:
            self.logger.debug("There is no %s, so no skill is written.", self.CONFIG_FILE)
            self.console.write(self.NO_CONFIG)
        self._write_record(config, findings)
        for finding in findings:
            self.console.write(
                self.PROPOSAL.format(key=finding.harness_key, value=finding.value, source=finding.source)
            )
        if holds_project and not findings:
            self.console.write(self.NOTHING_FOUND)
        for item in tools:
            self.console.write(self.NEXT_STEP.format(tool=item.value))
        self.logger.info("Started the interview with %d tools.", len(tools))
        return ExitCode.SUCCESS

    def dispatch(
        self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None
    ) -> ExitCode:
        """Run the mode asked for, or start the interview when none is.

        Args:
            report (bool): Print the coverage report.
            resume (bool): Resume the interview.
            review (bool): Review and confirm the record.
            topic (Optional[str]): The topic to revisit, none when ``None``.

        Returns:
            ExitCode: The exit code of the mode run.

        Raises:
            SEInterviewOptionsConflict: If more than one mode is given.

        Notes:
            - With conflicting modes nothing is read or written.
        """
        given = sum([report, resume, review, topic is not None])
        if given > 1:
            self.logger.error("%d interview modes were given at once.", given)
            raise SEInterviewOptionsConflict(
                "Only one of --report, --resume, --review and --topic can be given.",
                "Run hscaffold interview again with one of them.",
            )
        if report:
            self.logger.debug("Printing the coverage report.")
            return InterviewReport(self.roots, self.console).report()
        if resume:
            self.logger.debug("Resuming the interview.")
            return InterviewResume(self.roots, self.source, self.tool, self.console).resume()
        if review:
            self.logger.debug("Reviewing the record.")
            return InterviewReview(self.roots, self.today, self.console).review()
        if topic is not None:
            self.logger.debug("Revisiting the topic %s.", topic)
            return InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic)
        self.logger.debug("No mode given, starting the interview.")
        return self.interview()
