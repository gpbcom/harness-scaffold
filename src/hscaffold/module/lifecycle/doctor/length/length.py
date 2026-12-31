from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.base_exceptions import SEError
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus


class InstructionLength:
    """The doctor's warning about an instruction or rule file longer than its tool asks for (REQ-T13-13).

    Attributes:
        DETAIL (ClassVar[str]): What was found, with the count, the limit and the tool.
        KINDS (ClassVar[Tuple[FileKind, ...]]): The kinds of generated file that are counted.
        text (TextFile): What reads the files.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written and no file content is logged.**
        - The limit is the answer of each tool's rule layout: no tool is named here.
    """

    DETAIL: ClassVar[str] = "{count} lines, more than the {limit} lines {tool} asks for"
    KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.RULE)

    def __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the check, reading nothing.

        Args:
            text (Optional[TextFile]): What reads the files, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _paths(
        self, config: HarnessConfig, adapter: AiToolAdapter, layout: RuleLayout, scope: AiToolScope
    ) -> List[str]:
        """List the files of one adapter that are counted, without reading any.

        Args:
            config (HarnessConfig): The configuration of the harness.
            adapter (AiToolAdapter): The adapter.
            layout (RuleLayout): The layout of the adapter's rules.
            scope (AiToolScope): The scope.

        Returns:
            List[str]: The generated instruction and rule files, then the file of the layout, each path once. Only the
                file of the layout when the adapter cannot list its files.
        """
        try:
            listed = [spec.path for spec in adapter.files(config, scope) if spec.kind in self.KINDS]
        except SEError as error:
            self.logger.warning("The files of %s cannot be listed: %s.", adapter.ID, type(error).__name__)
            listed = []
        self.logger.debug("Listed %d instruction and rule files of %s.", len(listed), adapter.ID)
        return list(dict.fromkeys([*listed, layout.PATH]))

    ############################
    # Publicly Exposed Methods #
    ############################

    def checks(
        self,
        config: HarnessConfig,
        adapters: Sequence[AiToolAdapter],
        scope: AiToolScope,
        root: Path,
        section: CheckSection,
    ) -> List[DoctorCheck]:
        """Warn about each file of a scope that is longer than its tool asks for.

        Args:
            config (HarnessConfig): The configuration of the harness.
            adapters (Sequence[AiToolAdapter]): The adapters of the scope.
            scope (AiToolScope): The scope.
            root (Path): The root of the scope.
            section (CheckSection): The section of the report the lines belong to.

        Returns:
            List[DoctorCheck]: One warning per file whose line count is above the limit of its tool.
        """
        checks: List[DoctorCheck] = []
        for adapter in adapters:
            layout = adapter.rule_layout()
            if layout is None or layout.INSTRUCTION_LINES_MAX is None:
                self.logger.debug("%s asks for no line limit.", adapter.ID)
                continue
            for path in self._paths(config, adapter, layout, scope):
                if not (root / path).is_file():
                    continue
                try:
                    count = len(self.text.read(root / path).splitlines())
                except SETextFileUnreadable as error:
                    self.logger.warning("The length of %s is not checked: %s.", path, type(error).__name__)
                    continue
                if count > layout.INSTRUCTION_LINES_MAX:
                    detail = self.DETAIL.format(count=count, limit=layout.INSTRUCTION_LINES_MAX, tool=adapter.ID)
                    checks.append(DoctorCheck(section=section, status=CheckStatus.WARN, subject=path, detail=detail))
        self.logger.info("Found %d instruction files that are too long.", len(checks))
        return checks
