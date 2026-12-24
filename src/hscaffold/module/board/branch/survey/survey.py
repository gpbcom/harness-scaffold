from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.credential.exception import SECredentialError
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.module.board.branch.enums import BranchLocation
from hscaffold.model.module.board.branch.report.report import BranchReport
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.exception import SEBranchBaseMissing, SEBranchRepositoryMissing
from hscaffold.module.board.branch.judge.judge import BranchJudge
from hscaffold.module.board.branch.repository.repository import BranchRepository
from hscaffold.module.board.branch.ticket.ticket import BranchTicket


class BranchSurvey:
    """Survey the local and the host's branches and judge each one (UC-F6-05).

    Attributes:
        NO_DEVELOPMENT (ClassVar[str]): The note when the base is the main branch.
        NOT_READ (ClassVar[str]): The note when the remote's branches were not read.
        NO_PULL_REQUEST (ClassVar[str]): The note when the host has no pull request.
        SHALLOW (ClassVar[str]): The note for a shallow clone.
        SKIPPED (ClassVar[str]): The note for a branch whose name is refused.
        BASE_ACTION (ClassVar[str]): The action when no base branch exists.
        root (Path): A folder of the repository.
        config (HarnessConfig): The harness configuration.
        host (Optional[GitHostAdapter]): The host given, ``None`` until asked for.
        repository (BranchRepository): The repository the branches are read in.
        logger (Logger): The logger of the survey.

    Notes:
        - **Nothing is written in the repository** but the tracking references of the fetch.
        - The host is never asked when there is no remote or the fetch failed.
    """

    NO_DEVELOPMENT: ClassVar[str] = "The repository has no branch {development}: the verdicts are given against {main}."
    NOT_READ: ClassVar[str] = "The branches of the remote {remote} were not read: only the local branches are judged."
    NO_PULL_REQUEST: ClassVar[str] = "The host has no pull request to consult: the branches are read through Git alone."
    SHALLOW: ClassVar[str] = "The clone is shallow: a branch that cannot be compared is left as live."
    SKIPPED: ClassVar[str] = "The branch {branch} was skipped: its name holds characters that are not allowed."
    BASE_ACTION: ClassVar[str] = "Create the branch or set git.main-branch of harness.yaml to one that exists."

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        host: Optional[GitHostAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the survey.

        Args:
            root (Path): A folder of the repository.
            config (HarnessConfig): The harness configuration.
            host (Optional[GitHostAdapter]): The Git host, built from the configuration when asked and ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.config = config
        self.host = host
        self.repository = BranchRepository(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _base(self, remote: Optional[str], heads: Set[str], tracked: Set[str]) -> Tuple[str, str]:
        """Choose the base branch and the reference to compare with.

        Args:
            remote (Optional[str]): The remote read, if any.
            heads (Set[str]): The names of the local branches.
            tracked (Set[str]): The names of the tracking references of the remote.

        Returns:
            Tuple[str, str]: The base name and its reference.

        Raises:
            SEBranchBaseMissing: If neither the development nor the main branch exists.
        """
        git = self.config.git
        for name in (git.development_branch, git.main_branch):
            if remote and name in tracked:
                self.logger.debug("The base is %s on %s.", name, remote)
                return name, f"{remote}/{name}"
            if name in heads:
                self.logger.debug("The base is the local %s.", name)
                return name, name
        self.logger.error("Neither %s nor %s exists.", git.development_branch, git.main_branch)
        raise SEBranchBaseMissing(
            f"Neither {git.development_branch} nor {git.main_branch} exists.",
            self.BASE_ACTION,
        )

    def _skipped(self, names: List[str], notes: List[str]) -> List[str]:
        """Drop the names that are refused and note each.

        Args:
            names (List[str]): The sorted names.
            notes (List[str]): The notes, completed.

        Returns:
            List[str]: The names that are accepted.
        """
        kept: List[str] = []
        for name in names:
            if BranchVerdict.accepts(name):
                kept.append(name)
            else:
                self.logger.warning("The branch %r has a name that is not allowed.", name)
                notes.append(self.SKIPPED.format(branch=name))
        return kept

    async def _listed(self, remote: str, notes: List[str]) -> Optional[Dict[str, Optional[str]]]:
        """Fetch the remote, then ask the host for its branches.

        Args:
            remote (str): The remote name.
            notes (List[str]): The notes, completed.

        Returns:
            Optional[Dict[str, Optional[str]]]: Each host branch to its commit, ``None`` when it was not read.
        """
        not_read = self.NOT_READ.format(remote=remote)
        if not await self.repository.fetch(remote):
            notes.append(not_read)
            return None
        adapter = self.adapter()
        try:
            outcome = await asyncio.to_thread(adapter.list_branches)
        except (SEGitHostError, SECredentialError) as error:
            self.logger.warning("The host did not list its branches (%s).", type(error).__name__)
            notes.append(not_read)
            return None
        if isinstance(outcome, Degradation):
            self.logger.warning("The host degraded %s: %s", outcome.operation, outcome.reason)
            notes.append(not_read)
            return None
        if GitHostCapability.PULL_REQUESTS not in adapter.CAPABILITIES:
            notes.append(self.NO_PULL_REQUEST)
        self.logger.info("The host listed %d branches.", len(outcome))
        return {branch.name: branch.commit for branch in outcome}

    ############################
    # Publicly Exposed Methods #
    ############################

    def adapter(self) -> GitHostAdapter:
        """Give the Git host, built once and only when asked.

        Returns:
            GitHostAdapter: The host given, else the one the configuration names.

        Notes:
            - The plain adapter is built on the project root, as it reads the repository in it.
        """
        if self.host is None:
            lookup = AdapterLookup()
            adapter_class = lookup.git_host_class(self.config)
            if issubclass(adapter_class, PlainGitAdapter):
                self.host = adapter_class(self.config.git, GitCaller.AGENT, root=self.root)
            else:
                self.host = lookup.git_host(self.config)
            self.logger.debug("Built the adapter of the host %s.", self.config.git.host.value)
        return self.host

    async def survey(self) -> BranchReport:
        """List every branch, choose the base, and judge each one.

        Returns:
            BranchReport: The report, its verdicts sorted by branch name.

        Raises:
            SEBranchRepositoryMissing: If the folder is in no Git repository.
            SEBranchBaseMissing: If neither the development nor the main branch exists.
        """
        if not self.root.is_dir():
            self.logger.error("The folder %s does not exist.", self.root)
            raise SEBranchRepositoryMissing(f"The folder {self.root} is in no Git repository.", BranchRepository.ACTION)
        await self.repository.check()
        notes: List[str] = []
        remote = await self.repository.remote()
        listed: Dict[str, Optional[str]] = {}
        if remote:
            read = await self._listed(remote, notes)
            if read is None:
                remote = None
            else:
                listed = read
        if await self.repository.shallow():
            notes.append(self.SHALLOW)
        heads: Set[str] = {reference.name for reference in await self.repository.heads()}
        tracked: Set[str] = set()
        if remote:
            tracked = {reference.name for reference in await self.repository.tracked(remote)}
        base, base_reference = self._base(remote, heads, tracked)
        if base == self.config.git.main_branch:
            notes.append(self.NO_DEVELOPMENT.format(development=self.config.git.development_branch, main=base))
        done = BranchTicket().done(await self.repository.subjects(base_reference))
        in_use: Set[str] = await self.repository.in_use()
        worktrees: Dict[str, Path] = {linked.branch: linked.path for linked in await self.repository.worktrees()}
        judge = BranchJudge(self.repository, self.config.git, base, base_reference)
        verdicts: List[BranchVerdict] = []
        for name in self._skipped(sorted(heads | set(listed)), notes):
            references: List[str] = []
            if name in heads:
                references.append(f"{BranchRepository.HEADS}{name}")
            if name in listed:
                tracking = f"{BranchRepository.REMOTES}{remote}/{name}"
                references.append(listed[name] or tracking)
            location = BranchLocation.LOCAL
            if name in listed:
                location = BranchLocation.BOTH if name in heads else BranchLocation.REMOTE
            verdicts.append(await judge.judge(name, references, location, done, in_use, worktrees.get(name)))
        self.logger.info("Judged %d branches against %s.", len(verdicts), base_reference)
        return BranchReport(base=base, base_reference=base_reference, remote=remote, notes=notes, verdicts=verdicts)
