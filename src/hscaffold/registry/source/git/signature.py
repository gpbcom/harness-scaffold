from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.registry.source.pin.pin import PackPin
from hscaffold.orchestrator.worktree.exception import SEWorktreeGitFailedError
from hscaffold.orchestrator.worktree.process.command.command import GitCommand
from hscaffold.orchestrator.worktree.process.command.factory.factory import GitCommandFactory
from hscaffold.registry.source.exception import SEPackSourceSignatureError, SEPackSourceUnreachableError


class TagSignature:
    """Reads the signature of a pack's tag and checks it against the keys the person's Git trusts.

    Attributes:
        EXECUTABLE (ClassVar[str]): The Git executable to run.
        TIMEOUT_S (ClassVar[int]): The time one Git invocation may take, in seconds.
        MARKERS (ClassVar[Tuple[str, ...]]): The lines that open a signature in a tag.
        executable (str): The Git executable in use.
        timeout_s (int): The time one Git invocation may take, in seconds.
        logger (Logger): The logger of the class.

    Notes:
        - **Git's output and the source URL are never logged.**
        - The GnuPG keyring or ``gpg.ssh.allowedSignersFile`` of the person's own Git configuration decide the trust.
    """

    EXECUTABLE: ClassVar[str] = "git"
    TIMEOUT_S: ClassVar[int] = 60
    MARKERS: ClassVar[Tuple[str, ...]] = ("-----BEGIN PGP SIGNATURE-----", "-----BEGIN SSH SIGNATURE-----")

    def __init__(
        self, executable: Optional[str] = None, timeout_s: Optional[int] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the signature reader.

        Args:
            executable (Optional[str]): The Git executable, ``git`` by default.
            timeout_s (Optional[int]): The time one invocation may take, ``TIMEOUT_S`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.executable = executable if executable else self.EXECUTABLE
        self.timeout_s = timeout_s if timeout_s is not None else self.TIMEOUT_S
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fingerprint(self, command: GitCommand, source: str, version: str) -> str:
        """Read the signer's key from the output of a successful ``git verify-tag --raw``.

        Args:
            command (GitCommand): The finished verification.
            source (str): The Git source of the pack.
            version (str): The tag.

        Returns:
            str: ``gpg:<fingerprint>`` or ``ssh:SHA256:...``.

        Raises:
            SEPackSourceSignatureError: If Git prints no key.
        """
        text = (command.stderr + b"\n" + command.stdout).decode("utf-8", errors="replace")
        valid = re.search(r"\[GNUPG:\] VALIDSIG ([0-9A-Fa-f]+)", text)
        if valid:
            return f"gpg:{valid.group(1)}"
        ssh = re.search(r"\bkey (SHA256:\S+)", text)
        if ssh:
            return f"ssh:{ssh.group(1)}"
        self.logger.error("Git verified a tag but printed no key.")
        raise SEPackSourceSignatureError(
            f"The signature of the version {version} of the source {source} names no key.",
            "Check the signing key of the tag, then install the pack again.",
        )

    async def _run(self, arguments: List[str], cwd: Path, source: str) -> GitCommand:
        """Run one Git invocation and return it, finished.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            source (str): The Git source of the pack, named in the error.

        Returns:
            GitCommand: The command, with its ``exit_code``, ``stdout`` and ``stderr`` read.

        Raises:
            SEPackSourceUnreachableError: If Git cannot run.
        """
        self.logger.debug("Running git %s.", arguments[0])
        command = GitCommandFactory(self.executable, arguments, cwd, self.timeout_s).create()
        try:
            await command.execute()
        except SEWorktreeGitFailedError as error:
            self.logger.error("Git %s could not run.", arguments[0])
            raise SEPackSourceUnreachableError(
                f"Git could not run to read the signature of the source {source}.",
                "Check that Git is installed, then try again.",
            ) from error
        return command

    ############################
    # Publicly Exposed Methods #
    ############################

    async def signature_of(self, source: str, checkout: Path, version: str) -> str:
        """Read the signature of a tag and verify it.

        Args:
            source (str): The Git source of the pack, named in an error.
            checkout (Path): The clone of the version.
            version (str): The tag.

        Returns:
            str: ``PackPin.UNSIGNED`` for a lightweight or unsigned tag, else the signer's key as ``gpg:<fingerprint>``
                or ``ssh:SHA256:...``.

        Raises:
            SEPackSourceSignatureError: If a signed tag does not verify against the trusted keys.
            SEPackSourceUnreachableError: If Git cannot run.
        """
        read = await self._run(["cat-file", "tag", version], checkout, source)
        text = read.stdout.decode("utf-8", errors="replace")
        if read.exit_code != 0 or not any(marker in text for marker in self.MARKERS):
            self.logger.info("The version %s is not signed.", version)
            return PackPin.UNSIGNED
        verified = await self._run(["verify-tag", "--raw", version], checkout, source)
        if verified.exit_code != 0:
            self.logger.error("Git does not trust the signature of version %s.", version)
            raise SEPackSourceSignatureError(
                f"The signature of the version {version} of the source {source} does not verify.",
                "Trust the signer's key in your Git configuration, or install another version.",
            )
        signature = self._fingerprint(verified, source, version)
        self.logger.info("Verified the signature of version %s.", version)
        return signature
