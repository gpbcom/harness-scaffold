from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Type

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.module.adoption.scan.host.remote.remote import RemoteReader
from hscaffold.module.adoption.scan.plugin.plugin import PluginRoll
from hscaffold.module.adoption.scan.tree.tree import ProjectTree


class HostFinder:
    """Find the Git host of a project and the CI files the Git host adapters know.

    Attributes:
        tree (ProjectTree): The files of the project.
        reader (RemoteReader): Reads the remote.
        roll (PluginRoll[GitHostAdapter]): Asks every registered Git host adapter.
        remote_gaps (List[ScanGap]): The gaps of the remote and of the claims.
        logger (Logger): The logger of the finder.

    Notes:
        - **An adapter is given the host name only, never the address.**
        - A host is never guessed: what cannot be decided is a gap.
    """

    def __init__(
        self,
        registry: Registry,
        tree: ProjectTree,
        reader: Optional[RemoteReader] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the finder.

        Args:
            registry (Registry): The registry the adapters come from.
            tree (ProjectTree): The files of the project.
            reader (Optional[RemoteReader]): Reads the remote, a default one on the tree's root when ``None``.
            logger (Optional[Logger]): The logger of the finder.
        """
        self.tree = tree
        self.reader = reader if reader else RemoteReader(tree.root)
        self.roll: PluginRoll[GitHostAdapter] = PluginRoll(
            registry, RegistryKind.GIT_HOST, ScanPart.GIT_HOST, self._build
        )
        self.remote_gaps: List[ScanGap] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _build(self, name: str, adapter: Type[GitHostAdapter]) -> GitHostAdapter:
        """Build an adapter for the host it is registered under.

        Args:
            name (str): The registered name.
            adapter (Type[GitHostAdapter]): The adapter class.

        Returns:
            GitHostAdapter: The adapter, called by an agent.
        """
        known = {host.value: host for host in GitHost}
        host = known.get(name, GitHost.PLAIN)
        self.logger.debug("Building a Git host adapter for the host %s.", host.value)
        return adapter(GitConfig(host=host), GitCaller.AGENT)

    def _display(self, name: str, adapter: GitHostAdapter) -> str:
        """Give the name of an adapter as a person reads it.

        Args:
            name (str): The registered name.
            adapter (GitHostAdapter): The adapter.

        Returns:
            str: The display name, or the registered name when it is empty.
        """
        return str(adapter.DISPLAY_NAME).strip() or name

    def _gap(self, subject: str, reason: str) -> None:
        """Add one gap of the Git host.

        Args:
            subject (str): What could not be decided.
            reason (str): Why.
        """
        self.remote_gaps.append(
            ScanGap(kind=GapKind.NOT_SCANNED, part=ScanPart.GIT_HOST, subject=subject, reason=reason)
        )
        self.logger.warning("The Git host is undecided: %s.", subject)

    def _claim(self, host: str, name: str, adapter: GitHostAdapter) -> Tuple[bool, str]:
        """Ask one adapter whether it claims a host.

        Args:
            host (str): The host name of the remote.
            name (str): The registered name.
            adapter (GitHostAdapter): The adapter.

        Returns:
            Tuple[bool, str]: Whether it claims the host, and its display name.
        """
        return bool(adapter.claims_remote(host)), self._display(name, adapter)

    def _ci(self, name: str, adapter: GitHostAdapter) -> Tuple[str, List[Path]]:
        """Ask one adapter for its CI files.

        Args:
            name (str): The registered name.
            adapter (GitHostAdapter): The adapter.

        Returns:
            Tuple[str, List[Path]]: Its display name and its CI files.
        """
        return self._display(name, adapter), list(adapter.ci_files(self.tree.root))

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def gaps(self) -> List[ScanGap]:
        """List the gaps of the adapters and of the remote.

        Returns:
            List[ScanGap]: The gaps, all of the part ``GIT_HOST``.
        """
        return list(self.roll.gaps) + list(self.remote_gaps)

    def ci_files(self) -> List[FileFinding]:
        """List the CI files every adapter knows.

        Returns:
            List[FileFinding]: One finding per path, found by the adapter that named it first, sorted by path.
        """
        found: Dict[str, FileFinding] = {}
        for _, (display, paths) in self.roll.ask(self._ci):
            for path in paths:
                finding = self.tree.finding(path, display)
                if finding is not None and finding.path not in found:
                    found[finding.path] = finding
        self.logger.info("Found %d CI files.", len(found))
        return [found[path] for path in sorted(found)]

    async def host(self) -> Optional[HostFinding]:
        """Find the Git host of the remote.

        Returns:
            Optional[HostFinding]: The remote with the adapter that claims it, or with none when nobody does.
                ``None``, with a gap, when Git fails, when two adapters claim it, or when nobody claims it and an
                adapter failed.
        """
        try:
            finding = await self.reader.read()
        except SEGitError:
            self._gap("remote", "Git could not read the remote.")
            return None
        if finding.address is None:
            return finding
        host = finding.address.split("/", 1)[0]
        answers = self.roll.ask(lambda name, adapter: self._claim(host, name, adapter))
        claimed = [(name, display) for name, (yes, display) in answers if yes]
        if len(claimed) > 1:
            self._gap("git-host", "Claimed by several adapters: " + ", ".join(name for name, _ in claimed) + ".")
            return None
        if not claimed:
            if self.roll.gaps:
                self.logger.warning("No adapter claims the host and %d failed.", len(self.roll.failed))
                return None
            self.logger.info("No adapter claims the host.")
            return finding
        name, display = claimed[0]
        self.logger.info("The adapter %s claims the host.", name)
        return HostFinding(adapter_id=name, adapter_name=display, remote=finding.remote, address=finding.address)
