from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.safety.scan.finding.finding import SafetyScanFinding


class OwnedFileReview:
    """Review the team-owned files of a manifest that changed since their last scan.

    Attributes:
        RECORD_QUESTION (ClassVar[str]): The question asked about a changed file with findings.
        root (Path): The scope's root folder.
        scan (SafetyScan): The scan for commands, network and secrets.
        console (TerminalConsole): The console the question is asked through.
        text_file (TextFile): The hasher of the files.
        logger (Logger): The logger of the class.

    Notes:
        - **The review writes no file**: it returns the manifest to save.
        - **No file content is ever logged** (NFR-SEC-02).
        - **A new hash is recorded only once the findings of its file are answered with yes**, and it is the hash of
          the bytes that were scanned, so that a later edit is reviewed again.
    """

    RECORD_QUESTION: ClassVar[str] = "Keep {path} team-owned with its new content?"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        scan: Optional[SafetyScan] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the review.

        Args:
            root (Path): The scope's root folder.
            console (Optional[TerminalConsole]): The console to ask through, the scan's one by default.
            scan (Optional[SafetyScan]): The scan to use, a new one on the console by default.
            text_file (Optional[TextFile]): The hasher of the files, a new one by default.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.root = root
        self.scan = scan if scan else SafetyScan(console)
        self.console = console if console else self.scan.console
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, path: str) -> Optional[bytes]:
        """Read the bytes of one team-owned file.

        Args:
            path (str): The path relative to the root, with ``/``.

        Returns:
            Optional[bytes]: The bytes, or ``None`` when the file is missing or unreadable.
        """
        try:
            data = self.root.joinpath(*path.split("/")).read_bytes()
        except OSError as error:
            self.logger.warning("Skipping the team-owned file %s: %s.", path, type(error).__name__)
            return None
        self.logger.debug("Read the team-owned file %s.", path)
        return data

    def _with_hashes(self, manifest: Manifest, hashes: Dict[str, str]) -> Manifest:
        """Copy a manifest with new hashes for some of its team-owned entries.

        Args:
            manifest (Manifest): The manifest to copy.
            hashes (Dict[str, str]): The new hash of each path.

        Returns:
            Manifest: The copy, its other entries unchanged.
        """
        files = [
            entry.model_copy(update={"hash": hashes[entry.path]})
            if entry.is_team_owned and entry.path in hashes
            else entry
            for entry in manifest.files
        ]
        self.logger.debug("Copied the manifest with %d new hashes.", len(hashes))
        return manifest.model_copy(update={"files": files})

    ############################
    # Publicly Exposed Methods #
    ############################

    def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]:
        """List the team-owned files that changed since their recorded hash.

        Args:
            manifest (Manifest): The manifest that lists the files.

        Returns:
            List[Tuple[ManifestEntry, bytes]]: Each changed entry with its bytes, sorted by path.
        """
        result: List[Tuple[ManifestEntry, bytes]] = []
        for entry in sorted(manifest.team_files, key=lambda item: item.path):
            data = self._read(entry.path)
            if data is not None and self.text_file.digest(data) != entry.hash:
                result.append((entry, data))
        self.logger.info("Found %d changed team-owned files.", len(result))
        return result

    def findings(self, manifest: Manifest) -> List[SafetyScanFinding]:
        """Scan the changed team-owned files.

        Args:
            manifest (Manifest): The manifest that lists the files.

        Returns:
            List[SafetyScanFinding]: The findings, sorted by path, line then check.
        """
        findings = self.scan.scan_batch(self.changed(manifest))
        self.logger.debug("Found %d findings in team-owned files.", len(findings))
        return findings

    def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest:
        """Record the hash of the files now on disk for some team-owned entries.

        Args:
            manifest (Manifest): The manifest to copy.
            paths (Sequence[str]): The paths to record.

        Returns:
            Manifest: The copy, where a missing or unreadable file keeps its old hash.
        """
        hashes: Dict[str, str] = {}
        for entry in manifest.team_files:
            if entry.path not in paths:
                continue
            data = self._read(entry.path)
            if data is not None:
                hashes[entry.path] = self.text_file.digest(data)
        self.logger.info("Recorded the hash of %d team-owned files.", len(hashes))
        return self._with_hashes(manifest, hashes)

    def review(self, manifest: Manifest) -> Manifest:
        """Ask about the findings of each changed team-owned file and record the answered ones.

        Args:
            manifest (Manifest): The manifest that lists the files.

        Returns:
            Manifest: The manifest to save.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompt).
        """
        hashes: Dict[str, str] = {}
        for entry, data in self.changed(manifest):
            questions = self.scan.questions([(entry, data)])
            if not questions:
                hashes[entry.path] = self.text_file.digest(data)
                continue
            if self.console.probe.is_interactive():
                for question in questions:
                    self.scan.display(question)
            prompt = ConfirmPrompt(self.console, self.RECORD_QUESTION.format(path=entry.path), "--yes", default=False)
            match prompt.ask():
                case ConfirmAnswer.YES:
                    hashes[entry.path] = self.text_file.digest(data)
                case ConfirmAnswer.NO:
                    self.logger.info("Kept the old hash of %s.", entry.path)
                case ConfirmAnswer.UNATTENDED:
                    for question in questions:
                        self.scan.display_warning(question)
                    self.logger.warning("Nobody could answer about %s: its old hash is kept.", entry.path)
        self.logger.info("Reviewed the team-owned files: %d hashes recorded.", len(hashes))
        return self._with_hashes(manifest, hashes)
