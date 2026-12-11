from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.managed.scans.scan_pattern_file import ScanPatternFile
from hscaffold.managed.texts.text_file import TextFile
from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.models.managed.managed_files.managed_file import ManagedFile
from hscaffold.models.managed.safety_scans.findings.safety_scan_finding import SafetyScanFinding
from hscaffold.models.managed.safety_scans.patterns.safety_scan_pattern import SafetyScanPattern


class SafetyScan:
    """The scan of skills, hooks and settings files for what looks risky: commands, network and secrets.

    Attributes:
        SCANNED_KINDS (ClassVar[Tuple[ManagedFileKind, ...]]): The kinds of managed file a batch scan reads.
        patterns (List[SafetyScanPattern]): The patterns looked for, in order.
        logger (Logger): The logger of the scan.

    Notes:
        - **Hooks of Claude Code and Gemini live in settings files** (kinds ``PERMISSIONS`` and ``CI``), so those
          are scanned with the skills and the hook files.
        - **The scan only reads the text it is given**: it never runs it, opens no file and starts no process.
        - **No line's content is ever logged or returned**, only paths, line numbers, check names and counts.
    """

    SCANNED_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (
        ManagedFileKind.CI,
        ManagedFileKind.HOOK,
        ManagedFileKind.PERMISSIONS,
        ManagedFileKind.SKILL,
    )

    def __init__(
        self,
        patterns: Optional[Sequence[SafetyScanPattern]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the scan.

        Args:
            patterns (Optional[Sequence[SafetyScanPattern]]): The patterns to look for, the packaged catalogue by
                default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.patterns: List[SafetyScanPattern] = list(patterns) if patterns is not None else ScanPatternFile().read()

    ############################
    # Publicly Exposed Methods #
    ############################

    def scan(self, path: str, text: str) -> List[SafetyScanFinding]:
        """Scan a text line by line against every pattern.

        Args:
            path (str): The path the text is reported under.
            text (str): The text of the skill or hook.

        Returns:
            List[SafetyScanFinding]: One finding per matching line and pattern, sorted by line then check.
        """
        if text.startswith(TextFile.BYTE_ORDER_MARK):
            text = text[len(TextFile.BYTE_ORDER_MARK) :]
        findings: List[SafetyScanFinding] = []
        for number, line in enumerate(text.splitlines(), start=1):
            for pattern in self.patterns:
                if pattern.matches(line):
                    findings.append(
                        SafetyScanFinding(
                            path=path,
                            line=number,
                            kind=pattern.kind,
                            check=pattern.name,
                            what=pattern.what,
                        )
                    )
        findings.sort(key=lambda finding: (finding.line, finding.check))
        self.logger.debug("Scanned %s: %d findings.", path, len(findings))
        return findings

    def scan_batch(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[SafetyScanFinding]:
        """Scan the skill, hook and settings files of a generation batch.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The files and their bytes.

        Returns:
            List[SafetyScanFinding]: The findings, sorted by path, line then check.
        """
        findings: List[SafetyScanFinding] = []
        for managed, data in files:
            if managed.kind not in self.SCANNED_KINDS:
                self.logger.debug("Skipping %s: not a skill, a hook or a settings file.", managed.path)
                continue
            findings.extend(self.scan(managed.path, data.decode(TextFile.ENCODING, errors="replace")))
        findings.sort(key=lambda finding: (finding.path, finding.line, finding.check))
        self.logger.info("Scanned a batch of %d files: %d findings.", len(files), len(findings))
        return findings
