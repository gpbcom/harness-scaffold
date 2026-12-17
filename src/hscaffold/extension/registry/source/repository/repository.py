from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.git.command.command import GitCommand
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.extension.registry.source.exception import SEPackSourceSignatureError, SEPackSourceUnreachableError
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class PackRepository:
    """Lists the versions of a pack source, fetches one of them and checks its signature, through Git.

    Attributes:
        EXECUTABLE (ClassVar[str]): The Git executable to run.
        TIMEOUT_S (ClassVar[int]): The time one Git invocation may take, in seconds.
        SIGNATURE_TIMEOUT_S (ClassVar[int]): The time a Git invocation that reads a signature may take, in seconds.
        MARKERS (ClassVar[Tuple[str, ...]]): The lines that open a signature in a tag.
        VERSION_PATTERN (ClassVar[str]): The tag names that are versions.
        executable (str): The Git executable in use.
        timeout_s (int): The time one Git invocation may take, in seconds.
        logger (Logger): The logger of the class.

    Notes:
        - **Git's output and the source URL are never logged.**
        - The person's own Git credentials and configuration are used, and no code of a pack runs.
        - The GnuPG keyring or ``gpg.ssh.allowedSignersFile`` of that configuration decide which signature is trusted.
    """

    EXECUTABLE: ClassVar[str] = "git"
    TIMEOUT_S: ClassVar[int] = 120
    SIGNATURE_TIMEOUT_S: ClassVar[int] = 60
    MARKERS: ClassVar[Tuple[str, ...]] = ("-----BEGIN PGP SIGNATURE-----", "-----BEGIN SSH SIGNATURE-----")
    VERSION_PATTERN: ClassVar[str] = r"^v?[0-9]+([.][0-9]+)*$"

    def __init__(
        self, executable: Optional[str] = None, timeout_s: Optional[int] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the repository reader.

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

    def _order(self, version: str) -> Tuple[int, ...]:
        """Return the sort key of a version.

        Args:
            version (str): A tag that matches ``VERSION_PATTERN``.

        Returns:
            Tuple[int, ...]: The dotted parts as numbers, a leading ``v`` ignored.
        """
        return tuple(int(part) for part in version.lstrip("v").split("."))

    def _parse(self, output: bytes) -> List[str]:
        """Read the version tags of a ``git ls-remote --tags --refs`` output.

        Args:
            output (bytes): Git's standard output.

        Returns:
            List[str]: The version tags, newest first.
        """
        prefix = "refs/tags/"
        names: List[str] = []
        for line in output.decode("utf-8", errors="replace").splitlines():
            reference = line.split("\t", 1)[-1].strip()
            if reference.startswith(prefix) and re.match(self.VERSION_PATTERN, reference[len(prefix) :]):
                names.append(reference[len(prefix) :])
        self.logger.debug("Kept %d version tags.", len(names))
        return sorted(set(names), key=lambda name: (self._order(name), name), reverse=True)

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

    async def _run(self, arguments: List[str], cwd: Path, timeout_s: int, purpose: str, action: str) -> GitCommand:
        """Run one Git invocation and return it, finished.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            timeout_s (int): The time the invocation may take, in seconds.
            purpose (str): What Git runs for, named in the error.
            action (str): What the person can do when Git cannot run.

        Returns:
            GitCommand: The command, with its ``exit_code``, ``stdout`` and ``stderr`` read.

        Raises:
            SEPackSourceUnreachableError: If Git cannot run.
        """
        self.logger.debug("Running git %s.", arguments[0])
        command = GitCommandFactory(self.executable, arguments, cwd, timeout_s).create()
        try:
            await command.execute()
        except SEGitError as error:
            self.logger.error("Git %s could not run.", arguments[0])
            raise SEPackSourceUnreachableError(f"Git could not run to {purpose}.", action) from error
        return command

    async def _reach(self, arguments: List[str], cwd: Path, what: str) -> GitCommand:
        """Run one Git invocation and return it, finished and successful.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            what (str): What is reached, named in the error, such as the source and the version.

        Returns:
            GitCommand: The command, with its ``exit_code``, ``stdout`` and ``stderr`` read.

        Raises:
            SEPackSourceUnreachableError: If Git cannot run or exits non-zero.
        """
        command = await self._run(
            arguments,
            cwd,
            self.timeout_s,
            f"reach {what}",
            "Check that Git is installed and that the source answers, then try again.",
        )
        if command.exit_code != 0:
            self.logger.error("Git %s exited with %s.", arguments[0], command.exit_code)
            raise SEPackSourceUnreachableError(
                f"Git cannot reach {what}.",
                "Check the source, the version and your Git credentials, then try again.",
            )
        return command

    async def _read_signature(self, arguments: List[str], checkout: Path, source: str) -> GitCommand:
        """Run one Git invocation that reads the signature of a tag.

        Args:
            arguments (List[str]): The arguments given to Git.
            checkout (Path): The folder Git runs in.
            source (str): The Git source of the pack, named in the error.

        Returns:
            GitCommand: The command, finished, whatever its exit code.
        """
        return await self._run(
            arguments,
            checkout,
            min(self.timeout_s, self.SIGNATURE_TIMEOUT_S),
            f"read the signature of the source {source}",
            "Check that Git is installed, then try again.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def versions(self, source: str, cwd: Path) -> List[str]:
        """List the version tags of a source, newest first.

        Args:
            source (str): The Git source of the pack.
            cwd (Path): The folder Git runs in.

        Returns:
            List[str]: The tags that are versions, newest first, a leading ``v`` ignored when comparing.

        Raises:
            SEPackSourceUnreachableError: If Git cannot run or exits non-zero.
        """
        command = await self._reach(["ls-remote", "--tags", "--refs", source], cwd, f"the source {source}")
        found = self._parse(command.stdout)
        self.logger.info("Found %d versions.", len(found))
        return found

    async def clone(self, source: str, version: str, target: Path) -> None:
        """Clone one version of a source, without its history.

        Args:
            source (str): The Git source of the pack.
            version (str): The tag to fetch.
            target (Path): The folder to clone into, absent or empty.

        Raises:
            SEPackSourceUnreachableError: If Git cannot run or exits non-zero.
        """
        arguments = [
            "clone",
            "--quiet",
            "--depth",
            "1",
            "--branch",
            version,
            "--config",
            "core.autocrlf=false",
            "--",
            source,
            str(target),
        ]
        await self._reach(arguments, target.parent, f"the version {version} of the source {source}")
        self.logger.info("Cloned version %s.", version)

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
        read = await self._read_signature(["cat-file", "tag", version], checkout, source)
        text = read.stdout.decode("utf-8", errors="replace")
        if read.exit_code != 0 or not any(marker in text for marker in self.MARKERS):
            self.logger.info("The version %s is not signed.", version)
            return PackPin.UNSIGNED
        verified = await self._read_signature(["verify-tag", "--raw", version], checkout, source)
        if verified.exit_code != 0:
            self.logger.error("Git does not trust the signature of version %s.", version)
            raise SEPackSourceSignatureError(
                f"The signature of the version {version} of the source {source} does not verify.",
                "Trust the signer's key in your Git configuration, or install another version.",
            )
        signature = self._fingerprint(verified, source, version)
        self.logger.info("Verified the signature of version %s.", version)
        return signature
