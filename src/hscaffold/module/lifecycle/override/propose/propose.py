from __future__ import annotations

# Standard library imports
import re
from contextlib import chdir
from difflib import unified_diff
from importlib.metadata import PackageNotFoundError, metadata
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Callable, ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.config.company.company import CompanyLevelFile
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.model.module.lifecycle.override.proposal.proposal import OverrideProposal
from hscaffold.module.lifecycle.override.check.check import OverrideCheck
from hscaffold.module.lifecycle.override.exception import (
    SEProposeError,
    SEProposeNotExtendedError,
    SEProposeUnreadableError,
)
from hscaffold.module.lifecycle.override.figure.figure import OverrideFigures
from hscaffold.module.lifecycle.override.publish.publish import OverridePublish
from hscaffold.module.lifecycle.override.source.source import OverrideSource
from hscaffold.module.lifecycle.override.view.view import OverrideView


class OverrideProposer:
    """Propose an override to the project, the company or the engine (UC-F3-10).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the configuration file of the project.
        ANSWER_FROM (ClassVar[str]): What answers the confirmation.
        BRANCH (ClassVar[str]): The name of the branch of a proposal.
        ISSUE_SUFFIX (ClassVar[str]): What follows the address of the issues to open one.
        DISTRIBUTION (ClassVar[str]): The installed distribution of the engine, also the name of its repository.
        ISSUE_LABEL (ClassVar[str]): The label of the project address of the issues.
        root (Path): The project root.
        console (TerminalConsole): The console the preview is shown and confirmed through.
        source (OverrideSource): What reads the override.
        check (OverrideCheck): The checks at the target level.
        figures (OverrideFigures): The figures of the tickets.
        view (OverrideView): The preview.
        publish (OverridePublish): The publication.
        levels (CompanyLevelFile): The reader of the company configuration.
        hosts (Optional[Callable[[Path], GitHostAdapter]]): Gives the Git host adapter of a checkout.
        logger (Logger): The logger of the class.

    Notes:
        - **Nothing is pushed without a confirmation or** ``yes``.
        - **No URL, home path, override content or ticket content is logged.**
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    ANSWER_FROM: ClassVar[str] = "an answer in an interactive terminal"
    BRANCH: ClassVar[str] = "feature/override-{name}-{short}"
    ISSUE_SUFFIX: ClassVar[str] = "/new"
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    ISSUE_LABEL: ClassVar[str] = "Issues"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        source: Optional[OverrideSource] = None,
        check: Optional[OverrideCheck] = None,
        figures: Optional[OverrideFigures] = None,
        view: Optional[OverrideView] = None,
        publish: Optional[OverridePublish] = None,
        levels: Optional[CompanyLevelFile] = None,
        hosts: Optional[Callable[[Path], GitHostAdapter]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the proposer, reading nothing.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            source (Optional[OverrideSource]): What reads the override, one of ``root`` when ``None``.
            check (Optional[OverrideCheck]): The checks, new ones when ``None``.
            figures (Optional[OverrideFigures]): The figures, those of ``root`` when ``None``.
            view (Optional[OverrideView]): The preview, one on the console when ``None``.
            publish (Optional[OverridePublish]): The publication, a new one when ``None``.
            levels (Optional[CompanyLevelFile]): The reader of company configurations, one of ``root`` when ``None``.
            hosts (Optional[Callable[[Path], GitHostAdapter]]): Gives the adapter of a checkout, the configured one
                when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console if console else TerminalConsole()
        self.source = source if source else OverrideSource(root)
        self.check = check if check else OverrideCheck()
        self.figures = figures if figures else OverrideFigures(root)
        self.view = view if view else OverrideView(self.console)
        self.publish = publish if publish else OverridePublish()
        self.levels = levels if levels else CompanyLevelFile(root)
        self.hosts = hosts
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reference(self) -> Optional[CompanyReference]:
        """Read what the project extends.

        Returns:
            Optional[CompanyReference]: The company URL and version, ``None`` without ``extends``.

        Raises:
            SEHarnessFileError: When ``harness.yaml`` cannot be read (raised by the reader).
            SEInvalidCompanyReferenceException: When ``extends`` is invalid.
        """
        data = HarnessConfigFile().read_data(self.root / self.CONFIG_FILE)
        text = data.get("extends") if isinstance(data, dict) else None
        self.logger.debug("The project extends a company configuration: %s.", text is not None)
        return None if text is None else CompanyReference.model_validate(text)

    def _extended(self, reference: Optional[CompanyReference]) -> CompanyReference:
        """Require that the project extends a company configuration.

        Args:
            reference (Optional[CompanyReference]): What the project extends.

        Returns:
            CompanyReference: The reference.

        Raises:
            SEProposeNotExtendedError: When the project extends none.
        """
        if reference is None:
            self.logger.error("The project extends no company configuration.")
            raise SEProposeNotExtendedError(
                f"The {self.CONFIG_FILE} of the project has no extends.",
                "Add extends with the Git URL and the version of the shared configuration.",
            )
        self.logger.debug("The project extends a company configuration.")
        return reference

    def _text(self, path: Path, content: bytes) -> str:
        """Decode the content of an override.

        Args:
            path (Path): The override.
            content (bytes): Its bytes.

        Returns:
            str: The text.

        Raises:
            SEProposeUnreadableError: When the content is not UTF-8.
        """
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError as error:
            self.logger.error("The override %s is not UTF-8.", path.name)
            raise SEProposeUnreadableError(
                f"The override {path.name} is not UTF-8.", "Save it in UTF-8, then propose it again."
            ) from error
        self.logger.debug("Decoded the override %s.", path.name)
        return text

    def _difference(self, target: str, before: Optional[str], text: str) -> str:
        """Compare the override with what is at the target.

        Args:
            target (str): The POSIX path of the target.
            before (Optional[str]): What is at the target, ``None`` when nothing is.
            text (str): The content of the override.

        Returns:
            str: The unified difference.
        """
        lines = unified_diff(
            (before or "").splitlines(),
            text.splitlines(),
            "/dev/null" if before is None else f"a/{target}",
            f"b/{target}",
            lineterm="",
        )
        self.logger.debug("Compared %s with the target.", target)
        return "\n".join(lines)

    def _template_difference(self, target: str, text: str) -> str:
        """Compare the override with the packaged template at the target path.

        Args:
            target (str): The POSIX path of the target.
            text (str): The content of the override.

        Returns:
            str: The unified difference, empty without a template.
        """
        path = AppConfigFile().path.parent / AppConfigFile.TEMPLATES_FOLDER / target
        if not path.is_file():
            self.logger.debug("The engine has no template at %s.", target)
            return ""
        return self._difference(target, path.read_text(encoding="utf-8"), text)

    def _repository_of(self, url: str) -> str:
        """Give the repository a Git URL names, as ``git.repository`` writes it.

        Args:
            url (str): The Git URL.

        Returns:
            str: The path of the repository, without its host and ``.git`` suffix.
        """
        self.logger.debug("Reading the repository of an address.")
        return re.sub(r"^[a-z+]+://[^/]+/|^[^/]+:|(\.git)?/?$", "", url)

    def _host(self, checkout: Path, url: Optional[str]) -> GitHostAdapter:
        """Give the Git host adapter of a checkout.

        Args:
            checkout (Path): The target checkout.
            url (Optional[str]): The address of the company repository, ``None`` for the project.

        Returns:
            GitHostAdapter: The adapter.

        Raises:
            SEHarnessFileError: When ``harness.yaml`` cannot be read (raised by the reader).

        Notes:
            - The configured adapter works in the current folder, which is the checkout while it is used.
            - For the company, ``git.repository`` is the one of its address, on the host of the project.
        """
        if self.hosts is not None:
            self.logger.debug("Using the given Git host adapter.")
            return self.hosts(checkout)
        config = HarnessConfigFile().load(self.root / self.CONFIG_FILE)
        if url is not None:
            git = config.git.model_copy(update={"repository": self._repository_of(url)})
            config = config.model_copy(update={"git": git})
        self.logger.debug("Building the configured Git host adapter.")
        return AdapterLookup().git_host(config, GitCaller.PERSON)

    async def _at_target(self, checkout: Path, base: str, target: str) -> Optional[str]:
        """Read what the development branch of ``origin`` holds at the target.

        Args:
            checkout (Path): The target checkout.
            base (str): The development branch.
            target (str): The POSIX path of the target.

        Returns:
            Optional[str]: The content, ``None`` when nothing is there.

        Raises:
            SEProposeUnreadableError: When the branch is missing or Git cannot read it.
        """
        git = self.publish.git
        ref = f"refs/remotes/origin/{base}"
        action = "Run git fetch origin, then propose again."
        try:
            found, _ = await git.probe(["rev-parse", "--verify", "--quiet", ref], checkout)
            if found != 0:
                self.logger.error("The development branch of origin is missing.")
                raise SEProposeUnreadableError(f"The branch {base} of origin is not in the repository.", action)
            exists, _ = await git.probe(["cat-file", "-e", f"{ref}:{target}"], checkout)
            if exists != 0:
                self.logger.debug("Nothing is at %s.", target)
                return None
            content = await git.call_bytes(["cat-file", "blob", f"{ref}:{target}"], checkout)
        except SEGitError as error:
            self.logger.error("Cannot read %s: %s.", target, type(error).__name__)
            raise SEProposeUnreadableError(f"What is at {target} cannot be read.", action) from error
        self.logger.debug("Read what is at %s.", target)
        return content.decode("utf-8", errors="replace")

    async def _settle(
        self, proposal: OverrideProposal, checkout: Optional[Path], url: Optional[str], dry_run: bool, yes: bool
    ) -> ExitCode:
        """Show the preview and, once confirmed, publish the proposal.

        Args:
            proposal (OverrideProposal): The proposal.
            checkout (Optional[Path]): The target checkout, ``None`` for the engine.
            url (Optional[str]): The address of the company repository, if it is the target.
            dry_run (bool): Whether to stop after the preview.
            yes (bool): Whether the person already confirmed.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when nobody can confirm.

        Raises:
            SEException: When the publication fails.
        """
        self.view.show(proposal)
        if dry_run:
            self.logger.info("Stopped after the preview of a dry run.")
            return ExitCode.SUCCESS
        if checkout is None:
            self.console.line(LineKind.NEXT_STEP, f"Open an issue with this proposal: {proposal.issue_url}")
            self.logger.info("Printed the proposal to the engine.")
            return ExitCode.SUCCESS
        if not yes:
            answer = ConfirmPrompt(self.console, "Open this pull request?", self.ANSWER_FROM, default=False).ask()
            if answer != ConfirmAnswer.YES:
                self.logger.info("The proposal was not confirmed.")
                self.console.line(LineKind.INFORMATION, "Nothing was pushed.")
                return ExitCode.FAILURE if answer == ConfirmAnswer.UNATTENDED else ExitCode.SUCCESS
        with chdir(checkout):
            opened = await self.publish.publish(
                checkout, self._host(checkout, url), proposal, self.view.description(proposal)
            )
        self.console.line(LineKind.DONE, f"Opened the pull request {opened.address}")
        self.logger.info("Proposed %s.", proposal.target)
        return ExitCode.SUCCESS

    async def _flow(self, path: Path, level: OverrideLevel, dry_run: bool, yes: bool) -> ExitCode:
        """Read, check and describe an override, then settle it at its target.

        Args:
            path (Path): The override.
            level (OverrideLevel): The target level.
            dry_run (bool): Whether to stop after the preview.
            yes (bool): Whether the person already confirmed.

        Returns:
            ExitCode: The outcome of the proposal.

        Raises:
            SEException: When the override is refused or cannot be published.
        """
        kind = self.source.kind_of(path)
        relative = self.source.relative(path)
        content = self.source.read(path)
        text = self._text(path, content)
        hash = self.source.hash_of(content)
        figures = self.figures.figures(hash)
        reference = None if level == OverrideLevel.ENGINE else self._reference()
        if level == OverrideLevel.COMPANY:
            reference = self._extended(reference)
        company = None if reference is None else self.levels.read(reference)
        self.check.check_locked(relative, level, company)
        target = self.source.target_path(relative, kind, level)
        self.check.check(relative, target, text, level, company)
        common: Dict[str, JsonValue] = {
            "level": level.value,
            "source": relative,
            "target": target,
            "hash": hash,
            "text": text,
            "figures": figures.model_dump(),
        }
        self.logger.debug("Checked %s for the %s level.", relative, level.value)
        match level:
            case OverrideLevel.ENGINE:
                proposal = OverrideProposal.model_validate(
                    {
                        **common,
                        "repository": self.DISTRIBUTION,
                        "difference": self._template_difference(target, text),
                        "issue_url": self.issue_url(),
                    }
                )
                return await self._settle(proposal, None, None, dry_run, yes)
            case OverrideLevel.PROJECT:
                root = self.root.resolve()
                config = HarnessConfigFile().load(self.root / self.CONFIG_FILE)
                base = config.git.development_branch
                proposal = OverrideProposal.model_validate(
                    {
                        **common,
                        "repository": root.name,
                        "base": base,
                        "branch": self.branch_name(target, hash),
                        "difference": self._difference(target, await self._at_target(root, base, target), text),
                    }
                )
                return await self._settle(proposal, root, None, dry_run, yes)
            case OverrideLevel.COMPANY:
                extended = self._extended(reference)
                with TemporaryDirectory(prefix=OverridePublish.TEMP_PREFIX) as folder:
                    clone = Path(folder).resolve() / "company"
                    base = await self.publish.clone(extended.url, clone)
                    proposal = OverrideProposal.model_validate(
                        {
                            **common,
                            "repository": self.levels.pin(extended).name,
                            "base": base,
                            "branch": self.branch_name(target, hash),
                            "difference": self._difference(target, await self._at_target(clone, base, target), text),
                        }
                    )
                    return await self._settle(proposal, clone, extended.url, dry_run, yes)

    ############################
    # Publicly Exposed Methods #
    ############################

    def branch_name(self, target: str, hash: str) -> str:
        """Name the branch of a proposal.

        Args:
            target (str): The POSIX path of the target.
            hash (str): The prefixed hash of the override.

        Returns:
            str: The branch, from the target's stem and the first 8 hex digits of the hash.
        """
        name = re.sub(r"[^a-z0-9]+", "-", PurePosixPath(target).stem.lower()).strip("-")
        short = hash.removeprefix(OverrideSource.HASH_PREFIX)[:8]
        self.logger.debug("Named the branch of %s.", target)
        return self.BRANCH.format(name=name or "file", short=short)

    def issue_url(self) -> str:
        """Give the address that opens an issue on the engine.

        Returns:
            str: The address of the issues of the installed distribution, plus ``ISSUE_SUFFIX``.

        Raises:
            SEProposeError: When the distribution or its address of issues is missing.
        """
        try:
            entries = metadata(self.DISTRIBUTION).get_all("Project-URL") or []
        except PackageNotFoundError:
            self.logger.debug("The distribution of the engine is not installed.")
            entries = []
        for entry in entries:
            label, _, address = entry.partition(",")
            if label.strip() == self.ISSUE_LABEL:
                self.logger.debug("Found the address of the issues.")
                return f"{address.strip().rstrip('/')}{self.ISSUE_SUFFIX}"
        self.logger.error("The installed engine names no address of issues.")
        raise SEProposeError(
            f"The installed {self.DISTRIBUTION} names no address of issues.",
            f"Reinstall {self.DISTRIBUTION}, then propose again.",
        )

    async def propose(self, path: Path, level: OverrideLevel, dry_run: bool = False, yes: bool = False) -> ExitCode:
        """Propose an override to a level, after showing it and asking.

        Args:
            path (Path): The override, a personal variant file or a project override.
            level (OverrideLevel): The target level.
            dry_run (bool): Whether to stop after the preview.
            yes (bool): Whether the person already confirmed.

        Returns:
            ExitCode: ``SUCCESS``, ``FAILURE`` without a way to confirm, or the code of the refusal shown.
        """
        try:
            return await self._flow(path, level, dry_run, yes)
        except SEException as error:
            self.logger.warning("The override is not proposed: %s.", type(error).__name__)
            self.console.line(LineKind.FAILED, error.cause)
            self.console.line(LineKind.NEXT_STEP, error.action)
            return error.exit_code
