from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.module.board.babysit.qa.qa import RoundQa
from hscaffold.module.board.release.definition.exception import SEReleaseDefinitionPageUnreadable
from hscaffold.module.board.release.definition.page.page import ReleasePageFile
from hscaffold.module.qa.persona.flow import PersonaFlow
from hscaffold.module.qa.replay.replay import QaReplay
from hscaffold.module.qa.runner.commit.factory.factory import CommitRunFactory
from hscaffold.module.qa.runner.commit.rule.rule import CommitVerdictRule
from hscaffold.module.qa.runner.exception import SEQaRunnerSettingsUnreadable
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection


class FleetRoundQa(RoundQa):
    """Judge the fix of a round with a commit run of the QA fleet.

    Attributes:
        UNKNOWN_COMMIT (ClassVar[str]): The commit of the verdict of a pull request with no known head.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, relative to the root.
        TICKET_FILE (ClassVar[str]): The file of a ticket that names its specifications.
        root (Path): The folder of the project, which holds the uncommitted fix.
        logger (Logger): The logger of the QA part.

    Notes:
        - The build under test is made from ``root``, and the commit given to ``qa.build-environment`` is the head of
          the pull request before the fix, so nothing is committed before the code review.
        - **The delivered releases come from the releases page** (``release.definitions-file``): every release whose
          tag ``v<version>`` is a local tag is delivered, and the first one with no tag is the release being built.
          A release's scenarios are in the folder named after its version.
        - No baseline run is given, so every finding counts as new.
        - No command runs in the container before the scenario IDs, as no setting names one.
        - The version of the fleet is the version of the engine, and the seed of the run is the commit.
    """

    UNKNOWN_COMMIT: ClassVar[str] = "0" * 40
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    TICKET_FILE: ClassVar[str] = "TICKET.md"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the QA part.

        Args:
            root (Path): The folder of the project, which holds the uncommitted fix.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _not_set_up(self, commit: str, missing: str) -> CommitVerdict:
        """Give the verdict of a run that cannot be set up, and say what is missing.

        Args:
            commit (str): The commit.
            missing (str): The input that cannot be found.

        Returns:
            CommitVerdict: A verdict that does not pass.
        """
        self.logger.warning("The QA run of %s cannot start without %s.", commit, missing)
        return CommitVerdictRule().not_set_up(commit)

    async def _releases(self, config: HarnessConfig) -> Optional[Tuple[List[str], Optional[str]]]:
        """Read the delivered releases and the release being built from the releases page and the tags.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Optional[Tuple[List[str], Optional[str]]]: The delivered versions and the first version with no tag, or
            ``None`` when the page or the tags cannot be read, or the page holds no release or a bad version.
        """
        try:
            rows = ReleasePageFile(self.root, config).rows()
            tags = (await GitProcess().call(["tag", "--list", "v*"], self.root)).split()
        except (SEReleaseDefinitionPageUnreadable, SEGitError) as error:
            self.logger.warning("The delivered releases cannot be read: %s.", type(error).__name__)
            return None
        versions = [row.version for row in rows or []]
        if not versions or not all(re.fullmatch(ReleaseDefinition.VERSION_PATTERN, version) for version in versions):
            self.logger.warning("The releases page holds no release, or a version that is not x.y.z.")
            return None
        delivered = [version for version in versions if f"v{version}" in tags]
        current = next((version for version in versions if version not in delivered), None)
        self.logger.debug("%d releases are delivered.", len(delivered))
        return delivered, current

    ############################
    # Publicly Exposed Methods #
    ############################

    async def verdict(self, config: HarnessConfig, watch: PullRequestWatch, ticket_id: str) -> CommitVerdict:
        """Run the QA fleet on the build of the fix and give its verdict.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            watch (PullRequestWatch): The watched pull request of the round.
            ticket_id (str): The ticket of the pull request.

        Returns:
            CommitVerdict: The verdict of the commit run, ``not-set-up`` when an input is missing, and ``aborted``
            when the run fails.
        """
        commit = watch.head_sha
        if commit is None:
            return self._not_set_up(self.UNKNOWN_COMMIT, "the head commit of the pull request")
        if not config.modules.qa or config.qa is None or config.qa.build_environment is None:
            return self._not_set_up(commit, "modules.qa and qa.build-environment")
        specs = self.root / PersonaFlow.SPECS_FOLDER
        ticket = self.root / self.TICKETS_FOLDER / ticket_id / self.TICKET_FILE
        if not specs.is_dir():
            return self._not_set_up(commit, "the specification folder")
        if not ticket.is_file():
            return self._not_set_up(commit, "the TICKET.md of the ticket")
        releases = await self._releases(config)
        if releases is None:
            return self._not_set_up(commit, "the delivered releases")
        try:
            settings = RunnerSettingsSection().read()
        except SEQaRunnerSettingsUnreadable:
            return self._not_set_up(commit, "the qa-runner settings")
        delivered, current = releases
        run = CommitRunFactory(
            config,
            commit,
            project=self.root,
            specs=specs,
            code=self.root,
            runs=self.root / QaReplay.RUNS_FOLDER,
            scenarios=self.root / QaReplay.SCENARIOS_FOLDER,
            ledger=self.root / QaReplay.LEDGER_FOLDER,
            ticket=ticket,
            delivered=delivered,
            settings=settings,
            fleet_version=PackageVersion().read(),
            seed=commit,
            command=(),
            current=current,
            baseline_run=None,
        ).create()
        try:
            await run.execute()
        except (SEException, OSError) as error:
            self.logger.warning("The QA run of %s failed: %s.", commit, type(error).__name__)
            return CommitVerdictRule().judge(commit, None, [], None)
        result = run.verdict if run.verdict is not None else CommitVerdictRule().judge(commit, None, [], None)
        self.logger.info("The QA run of %s gave %s.", commit, result.reason.value)
        return result
