from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Set

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap
from hscaffold.module.adoption.instruction.file.file import InstructionFile


class SettingDocument:
    """Reader of one AI coding tool's settings and hook files with its setting reader.

    Attributes:
        root (Path): The resolved root of the project.
        reader (SettingReader): The setting reader of the tool.
        seen (Set[str]): The relative paths already read, possibly shared between documents.
        files_read (List[str]): The relative paths read and parsed, in reading order.
        gaps (List[InstructionGap]): The files not read and the files that do not parse.
        files (InstructionFile): The safe reader of one file.
        logger (Logger): The logger of the document.

    Notes:
        - **Nothing is executed, and only paths and counts are logged, never the text of a file.**
    """

    def __init__(
        self,
        root: Path,
        reader: SettingReader,
        seen: Optional[Set[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the document reader.

        Args:
            root (Path): The root of the project.
            reader (SettingReader): The setting reader of the tool.
            seen (Optional[Set[str]]): The paths already read, shared between documents, or ``None`` for a new set.
            logger (Optional[Logger]): The logger of the document.
        """
        self.root = root.resolve()
        self.reader = reader
        self.seen: Set[str] = seen if seen is not None else set()
        self.files_read: List[str] = []
        self.gaps: List[InstructionGap] = []
        self.files = InstructionFile(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, path: Path) -> List[ToolInstruction]:
        """Read one settings or hook file.

        Args:
            path (Path): The file, under the root.

        Returns:
            List[ToolInstruction]: Its rules, empty when it was already read, is not read or does not parse.
        """
        relative = self.files.relative(path)
        if relative is None:
            self.logger.warning("The settings file %s is outside the project.", path.name)
            self.gaps.append(
                InstructionGap(path=path.name, reason=InstructionGapReason.UNREADABLE, read_by=self.reader.TOOL_ID)
            )
            return []
        if relative in self.seen:
            self.logger.debug("Skipped a file already read.")
            return []
        self.seen.add(relative)
        text = self.files.read(path, self.reader.TOOL_ID)
        if isinstance(text, InstructionGap):
            self.gaps.append(text)
            return []
        found = self.reader.setting_instructions(relative, text)
        if found is None:
            self.logger.warning("The settings file %s does not parse.", relative)
            self.gaps.append(
                InstructionGap(path=relative, reason=InstructionGapReason.UNPARSABLE, read_by=self.reader.TOOL_ID)
            )
            return []
        self.files_read.append(relative)
        self.logger.debug("Read %d instructions from %s.", len(found), relative)
        return found
