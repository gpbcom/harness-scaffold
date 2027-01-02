from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.extension.adapter.ai.output import AgentOutputReader
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.instruction.extraction.extraction import InstructionExtraction
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.module.adoption.instruction.document.document import InstructionDocument
from hscaffold.module.adoption.instruction.rule.rule import InstructionRules
from hscaffold.module.adoption.instruction.setting.setting import SettingDocument


class InstructionExtractor:
    """Extract the rules of the AI coding tool instructions and settings of one project (UC-F2-02).

    Attributes:
        root (Path): The resolved root of the project.
        registry (Registry): The registry of packs and adapters.
        logger (Logger): The logger of the extractor.

    Notes:
        - **Only counts and paths are logged, never the text of an instruction or a setting.**
        - Nothing is written in the project, and an unreadable file raises nothing.
    """

    def __init__(self, root: Path, registry: Registry, logger: Optional[Logger] = None) -> None:
        """Create the extractor.

        Args:
            root (Path): The root of the project.
            registry (Registry): The registry of packs and adapters.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root.resolve()
        self.registry = registry
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, path: Path) -> Optional[str]:
        """Word a path relative to the root.

        Args:
            path (Path): The path of an instruction file.

        Returns:
            Optional[str]: The relative POSIX path, ``None`` when the file resolves outside the project.
        """
        try:
            return path.resolve().relative_to(self.root).as_posix()
        except ValueError:
            self.logger.debug("A path is outside the project.")
            return None

    def _adapter(self, tool_id: str) -> Optional[AiToolAdapter[AgentOutputReader]]:
        """Build the adapter of a tool.

        Args:
            tool_id (str): The id of the tool.

        Returns:
            Optional[AiToolAdapter[AgentOutputReader]]: The adapter, ``None`` when the registry cannot give it.
        """
        try:
            return self.registry.get(RegistryKind.AI_TOOL, tool_id)()
        except SEException as error:
            self.logger.warning("No adapter for %s: %s.", tool_id, type(error).__name__)
            return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def extract(self, scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction:
        """Read the instruction files the scan found and the settings files of their tools, and build the rules.

        Args:
            scan (Optional[ScanResult]): The scan of the project.
            existing (Sequence[ExtractedRule]): The rules already extracted, whose numbers are not reused.

        Returns:
            InstructionExtraction: The files read, the rules, the context and the gaps.
        """
        if scan is None or not scan.ai_tools:
            self.logger.debug("No AI tool to read instructions of.")
            return InstructionExtraction()
        seen: Set[str] = set()
        files_read: List[str] = []
        gaps: List[InstructionGap] = []
        instructions: List[ToolInstruction] = []
        kept: List[Tuple[str, Path]] = []
        for finding in scan.ai_tools:
            adapter = self._adapter(finding.id)
            reader = adapter.instruction_reader() if adapter is not None else None
            paths = adapter.instruction_files(self.root) if adapter is not None else []
            if reader is None:
                kept.extend((finding.id, path) for path in paths)
                continue
            document = InstructionDocument(self.root, reader, seen)
            for path in reader.files(self.root, paths):
                instructions.extend(document.read(path))
            files_read.extend(document.files_read)
            gaps.extend(document.gaps)
            setting_reader = reader.setting_reader()
            if setting_reader is None:
                continue
            settings = SettingDocument(self.root, setting_reader, seen)
            for path in setting_reader.setting_files(self.root):
                instructions.extend(settings.read(path))
            files_read.extend(settings.files_read)
            gaps.extend(settings.gaps)
        for tool_id, path in kept:
            relative = self._relative(path)
            if relative is None:
                outside = InstructionGap(path=path.name, reason=InstructionGapReason.UNREADABLE, read_by=tool_id)
                if outside not in gaps:
                    gaps.append(outside)
            elif relative not in seen:
                gaps.append(InstructionGap(path=relative, reason=InstructionGapReason.UNCLAIMED, read_by=tool_id))
        rules_builder = InstructionRules()
        rules = rules_builder.build(instructions, rules_builder.next_number(existing))
        context = rules_builder.context(instructions)
        self.logger.info(
            "Read %d instruction and settings files: %d rules, %d gaps.", len(files_read), len(rules), len(gaps)
        )
        return InstructionExtraction(files_read=files_read, rules=rules, context=context, gaps=gaps)
