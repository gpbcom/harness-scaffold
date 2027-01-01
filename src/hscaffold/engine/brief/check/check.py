from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.brief.render.render import BriefRenderer
from hscaffold.engine.brief.untrusted.untrusted import UntrustedBlock
from hscaffold.model.engine.brief.violation.enums import BriefViolationKind
from hscaffold.model.engine.brief.violation.violation import BriefViolation


class BriefTemplateCheck:
    """Check that every untrusted field of a brief template sits in an untrusted block, after the instruction line.

    Attributes:
        renderer (BriefRenderer): The renderer whose catalogue and templates folder are checked.
        text_file (TextFile): The reader of the templates.
        logger (Logger): The logger of the check.
    """

    def __init__(
        self,
        renderer: Optional[BriefRenderer] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            renderer (Optional[BriefRenderer]): The renderer of the briefs, a new one by default.
            text_file (Optional[TextFile]): The reader of text files, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.renderer = renderer if renderer else BriefRenderer()
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _blocks(self, text: str) -> List[Tuple[int, int, bool]]:
        """Find the untrusted blocks of a text.

        Args:
            text (str): The text of a template.

        Returns:
            List[Tuple[int, int, bool]]: For each opening tag, where its content starts and ends, and whether it is
                closed. An unclosed block ends at the next opening tag or at the end of the text.
        """
        opens = list(UntrustedBlock.OPEN_PATTERN.finditer(text))
        limits = [match.start() for match in opens[1:]] + [len(text)]
        blocks: List[Tuple[int, int, bool]] = []
        for match, limit in zip(opens, limits, strict=False):
            close = text.find(UntrustedBlock.CLOSE, match.end(), limit)
            blocks.append((match.end(), limit if close < 0 else close, close >= 0))
        self.logger.debug("Found %d untrusted blocks.", len(blocks))
        return blocks

    def _positions(self, text: str, field: str) -> List[int]:
        """Find the placeholders of a field.

        Args:
            text (str): The text of a template.
            field (str): The name of the field.

        Returns:
            List[int]: Where each placeholder starts.
        """
        positions = [match.start() for match in re.finditer(rf"\{{\{{\s*{re.escape(field)}\s*\}}\}}", text)]
        self.logger.debug("Found %d placeholders of %s.", len(positions), field)
        return positions

    def _instructed(self, text: str) -> bool:
        """Tell whether the instruction line comes before the first untrusted block.

        Args:
            text (str): The text of a template.

        Returns:
            bool: ``True`` when a line before the first opening tag is the instruction.
        """
        first = UntrustedBlock.OPEN_PATTERN.search(text)
        before = text[: first.start()] if first else text
        found = any(line.strip() == UntrustedBlock.INSTRUCTION for line in before.splitlines())
        self.logger.debug("Instruction line before the first block: %s.", found)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, template: str, text: str, fields: Sequence[str]) -> List[BriefViolation]:
        """Check the untrusted fields of the text of one template.

        Args:
            template (str): The template's path below ``conf/templates``.
            text (str): The text of the template.
            fields (Sequence[str]): The names of its untrusted fields.

        Returns:
            List[BriefViolation]: The faults found, empty when the template is sound or has no untrusted field.
        """
        if not fields:
            return []
        blocks = self._blocks(text)
        positions = {field: self._positions(text, field) for field in fields}
        faults: List[Tuple[str, BriefViolationKind]] = []
        inside: List[str] = []
        for field, found in positions.items():
            held = [any(start <= position < end for start, end, _ in blocks) for position in found]
            if not found:
                faults.append((field, BriefViolationKind.MISSING_FIELD))
            if not all(held):
                faults.append((field, BriefViolationKind.OUTSIDE_BLOCK))
            if any(held):
                inside.append(field)
        for start, _, closed in blocks:
            if not closed:
                after = (field for field, found in positions.items() if any(position >= start for position in found))
                faults.append((next(after, fields[0]), BriefViolationKind.UNCLOSED_BLOCK))
        if inside and not self._instructed(text):
            faults.append((inside[0], BriefViolationKind.NO_INSTRUCTION))
        self.logger.debug("Checked %d fields of %s: %d faults.", len(positions), template, len(faults))
        return [BriefViolation(template=template, placeholder=field, kind=kind) for field, kind in faults]

    def check_all(self) -> List[BriefViolation]:
        """Check every template of the catalogue.

        Returns:
            List[BriefViolation]: The faults of all the templates, empty when each one is sound.

        Raises:
            SEAppConfigUnreadable: If ``app.yaml`` is missing, cannot be read or is not YAML.
            SEAppConfigSectionMissing: If the section is absent.
            SEInvalidUntrustedBriefsException: If the section is invalid.
            SETextFileUnreadable: If a template cannot be read or is not UTF-8.
        """
        catalog = self.renderer.catalog()
        violations: List[BriefViolation] = []
        for entry in catalog.templates:
            name, fields = entry.path, entry.fields
            path = self.renderer.app.templates().joinpath(*name.split("/"))
            if path.is_file():
                violations.extend(self.check(name, self.text_file.read(path), fields))
            else:
                missing = BriefViolation(template=name, placeholder=fields[0], kind=BriefViolationKind.NO_TEMPLATE)
                violations.append(missing)
        for violation in violations:
            self.logger.warning("Brief template fault: %s.", violation.message)
        self.logger.info("Checked %d brief templates: %d faults.", len(catalog.templates), len(violations))
        return violations
