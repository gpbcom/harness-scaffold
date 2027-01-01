from __future__ import annotations

# Standard library imports
import getpass
import re
import socket
from typing import ClassVar, List, Optional, Tuple


class RecordScan:
    """Search a text of the screencast for what it must not show (REQ-T11-09, REQ-T08-03).

    Attributes:
        TOKENS (Tuple[Tuple[str, str], ...]): The kind and the pattern of each credential.
        MACHINE_PATHS (Tuple[str, ...]): The starts of the folders of a machine.
        PLACEHOLDERS (Tuple[str, ...]): The masked folders, which the video would show as machine paths.
        ALLOWED_DOMAIN (str): The one domain an address may have.
        NAME_CHARS_MIN (int): The length from which a user or host name is searched.
        EMAIL (str): The pattern of an address, its domain in the group.
        user (str): The user name searched.
        host (str): The host name searched.

    Notes:
        - **A finding never quotes the text found**, so that it can be logged.
    """

    TOKENS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("private-key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
        ("github-token", r"gh[pousr]_[A-Za-z0-9]{20,}"),
        ("github-token", r"github_pat_[A-Za-z0-9_]{20,}"),
        ("gitlab-token", r"glpat-[A-Za-z0-9_-]{20,}"),
        ("pypi-token", r"pypi-[A-Za-z0-9_-]{50,}"),
        ("aws-key", r"AKIA[0-9A-Z]{16}"),
        ("api-key", r"sk-[A-Za-z0-9]{20,}"),
        ("slack-token", r"xox[abp]-[A-Za-z0-9-]{10,}"),
    )
    MACHINE_PATHS: ClassVar[Tuple[str, ...]] = (
        "/home/",
        "/Users/",
        "/root/",
        "/tmp/",
        "/var/folders/",
        "/runner/",
        "C:\\Users\\",
        "C:/Users/",
    )
    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("<project>", "<home>")
    ALLOWED_DOMAIN: ClassVar[str] = "example.invalid"
    NAME_CHARS_MIN: ClassVar[int] = 4
    EMAIL: ClassVar[str] = r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)"

    def __init__(self, user: Optional[str] = None, host: Optional[str] = None) -> None:
        self.user = getpass.getuser() if user is None else user
        self.host = socket.gethostname() if host is None else host

    ############################
    # Internal Helpers Methods #
    ############################

    def _named(self, name: str, line: str) -> bool:
        """Tell whether a line holds a name as a whole word, whatever its case.

        Args:
            name (str): The user or host name.
            line (str): The line searched.

        Returns:
            bool: ``True`` when it does, ``False`` too for a name too short to be searched.
        """
        if len(name) < self.NAME_CHARS_MIN:
            return False
        return re.search(rf"(?<!\w){re.escape(name)}(?!\w)", line, re.IGNORECASE) is not None

    def _kinds(self, line: str) -> List[str]:
        """List the kinds of what a line must not show.

        Args:
            line (str): The line searched.

        Returns:
            List[str]: Each kind found, once.
        """
        kinds = [kind for kind, pattern in self.TOKENS if re.search(pattern, line)]
        if any(path in line for path in self.MACHINE_PATHS):
            kinds.append("machine-path")
        if any(placeholder in line for placeholder in self.PLACEHOLDERS):
            kinds.append("placeholder")
        if self._named(self.user, line):
            kinds.append("user-name")
        if self._named(self.host, line):
            kinds.append("host-name")
        if any(found.group(1).lower() != self.ALLOWED_DOMAIN for found in re.finditer(self.EMAIL, line)):
            kinds.append("e-mail")
        return list(dict.fromkeys(kinds))

    ############################
    # Publicly Exposed Methods #
    ############################

    def findings(self, name: str, text: str) -> List[str]:
        """Search a text line by line.

        Args:
            name (str): The name of the text, for the findings.
            text (str): The text.

        Returns:
            List[str]: ``<name>:<line>: <kind>`` for each finding, the lines counted from 1.
        """
        return [
            f"{name}:{number}: {kind}" for number, line in enumerate(text.split("\n"), 1) for kind in self._kinds(line)
        ]
