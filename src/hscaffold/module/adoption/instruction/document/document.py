from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.instruction.index.index import EnforcerIndex
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.model.extension.adapter.ai.instruction.include.include import InstructionInclude
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap
from hscaffold.module.adoption.instruction.file.file import InstructionFile
from hscaffold.module.adoption.instruction.secret.secret import SecretRemoval


class InstructionDocument:
    """Reader of instruction files with one tool's reader, following their includes and linking their enforcers.

    Attributes:
        INCLUDE_DEPTH_MAX (ClassVar[int]): The deepest include followed, the file asked being at depth 0.
        root (Path): The resolved root of the project.
        reader (InstructionReader): The reader of the tool.
        seen (Set[str]): The relative paths already read, possibly shared between documents.
        files_read (List[str]): The relative paths read, in reading order.
        gaps (List[InstructionGap]): The files not read and the includes not followed.
        files (InstructionFile): The safe reader of one file.
        removal (SecretRemoval): The remover of secrets.
        index (EnforcerIndex): The linker of an enforcers file to the rules beside it.
        enforcers_texts (Dict[Path, Optional[str]]): The text of each enforcers file met, by resolved path, or
            ``None`` for one recorded as a gap.
        logger (Logger): The logger of the document.

    Notes:
        - **Only paths and counts are logged, never an instruction's text.**
    """

    INCLUDE_DEPTH_MAX: ClassVar[int] = 5

    def __init__(
        self,
        root: Path,
        reader: InstructionReader,
        seen: Optional[Set[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the document reader.

        Args:
            root (Path): The root of the project.
            reader (InstructionReader): The reader of the tool.
            seen (Optional[Set[str]]): The paths already read, shared between documents, or ``None`` for a new set.
            logger (Optional[Logger]): The logger of the document.
        """
        self.root = root.resolve()
        self.reader = reader
        self.seen: Set[str] = seen if seen is not None else set()
        self.files_read: List[str] = []
        self.gaps: List[InstructionGap] = []
        self.files = InstructionFile(root)
        self.removal = SecretRemoval()
        self.index = EnforcerIndex()
        self.enforcers_texts: Dict[Path, Optional[str]] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _gap(self, relative: str, include: InstructionInclude, reason: InstructionGapReason) -> None:
        """Record an include that is not followed.

        Args:
            relative (str): The relative path of the including file.
            include (InstructionInclude): The include.
            reason (InstructionGapReason): Why it is not followed.
        """
        self.gaps.append(
            InstructionGap(
                path=relative,
                reason=reason,
                read_by=self.reader.TOOL_ID,
                line=include.line,
                target=self.removal.remove(include.target),
            )
        )
        self.logger.warning("The include at line %d of %s is not followed: %s.", include.line, relative, reason.value)

    def _is_outside(self, path: Path, target: str) -> bool:
        """Tell whether an include leaves the project.

        Args:
            path (Path): The including file.
            target (str): The include as written.

        Returns:
            bool: ``True`` when the target starts with ``~``, is absolute or resolves outside the root.
        """
        if target.startswith("~") or Path(target).is_absolute():
            self.logger.debug("An include is a home or absolute path.")
            return True
        return self.files.relative(path.parent / target) is None

    def _enforcers_text(self, path: Path) -> Optional[str]:
        """Read one enforcers file, once per document.

        Args:
            path (Path): The enforcers file.

        Returns:
            Optional[str]: Its text, or ``None`` when it is recorded as a gap.
        """
        key = path.resolve()
        if key in self.enforcers_texts:
            self.logger.debug("Reused an enforcers file already met.")
            return self.enforcers_texts[key]
        self.enforcers_texts[key] = None
        relative = self.files.relative(path)
        if relative is None:
            self.logger.warning("The enforcers file %s is outside the project.", path.name)
            self.gaps.append(
                InstructionGap(path=path.name, reason=InstructionGapReason.UNREADABLE, read_by=self.reader.TOOL_ID)
            )
            return None
        text = self.files.read(path, self.reader.TOOL_ID)
        if isinstance(text, InstructionGap):
            self.gaps.append(text)
            return None
        self.files_read.append(relative)
        self.enforcers_texts[key] = text
        self.logger.debug("Read the enforcers file %s.", relative)
        return text

    def _link(self, path: Path, instructions: List[ToolInstruction]) -> List[ToolInstruction]:
        """Link the enforcers files beside an instruction file to its rules.

        Args:
            path (Path): The instruction file.
            instructions (List[ToolInstruction]): Its own instructions, without those of its includes.

        Returns:
            List[ToolInstruction]: The instructions with their enforcers, unchanged when no enforcers file is read.
        """
        for name in self.reader.ENFORCER_INDEX_NAMES:
            candidate = path.parent / name
            if not candidate.is_file():
                continue
            text = self._enforcers_text(candidate)
            if text is None:
                continue
            linked = self.index.link(instructions, text)
            if linked is None:
                relative = self.files.relative(candidate) or name
                self.enforcers_texts[candidate.resolve()] = None
                self.gaps.append(
                    InstructionGap(path=relative, reason=InstructionGapReason.UNPARSABLE, read_by=self.reader.TOOL_ID)
                )
                self.logger.warning("The enforcers file %s does not parse.", relative)
                continue
            instructions = linked
        self.logger.debug("Linked the enforcers of %d instructions.", len(instructions))
        return instructions

    def _read(self, path: Path, depth: int) -> List[ToolInstruction]:
        """Read one file and, recursively, its includes.

        Args:
            path (Path): The file, under the root.
            depth (int): The include depth, 0 for the file asked.

        Returns:
            List[ToolInstruction]: The instructions of the file with those of its includes.
        """
        relative = self.files.relative(path)
        if relative is None:
            self.logger.warning("The instruction file %s is outside the project.", path.name)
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
        self.files_read.append(relative)
        own = self._link(path, self.reader.split(relative, text))
        pending: List[Tuple[int, List[ToolInstruction]]] = []
        for include in self.reader.includes(text):
            children = self._follow(path, relative, include, depth)
            if children:
                pending.append((include.line, children))
        result: List[ToolInstruction] = []
        for instruction in own:
            while pending and pending[0][0] <= instruction.line_start:
                result.extend(pending.pop(0)[1])
            result.append(instruction)
        for _, children in pending:
            result.extend(children)
        self.logger.debug("Read %d instructions from %s.", len(result), relative)
        return result

    def _follow(self, path: Path, relative: str, include: InstructionInclude, depth: int) -> List[ToolInstruction]:
        """Follow one include, or record why it is not.

        Args:
            path (Path): The including file.
            relative (str): Its relative path.
            include (InstructionInclude): The include.
            depth (int): The depth of the including file.

        Returns:
            List[ToolInstruction]: The instructions of the included file, empty when it is not followed.
        """
        if self._is_outside(path, include.target):
            self._gap(relative, include, InstructionGapReason.OUTSIDE_PROJECT)
            return []
        target = path.parent / include.target
        if not target.is_file():
            self._gap(relative, include, InstructionGapReason.MISSING_INCLUDE)
            return []
        if depth + 1 > self.INCLUDE_DEPTH_MAX:
            self.logger.debug("The include at line %d of %s is too deep to follow.", include.line, relative)
            return []
        return self._read(target, depth + 1)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, path: Path) -> List[ToolInstruction]:
        """Read one instruction file and its includes.

        Args:
            path (Path): The file, under the root.

        Returns:
            List[ToolInstruction]: The instructions, each include placed after the instructions before it.
        """
        return self._read(path, 0)
