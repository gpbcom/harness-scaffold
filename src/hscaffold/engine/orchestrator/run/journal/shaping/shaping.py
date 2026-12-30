from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.engine.orchestrator.run.shaping.input.input import ShapingInput
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class StepShapingBuilder:
    """Build the record of what shaped the agent of one step (REQ-T06-27).

    Attributes:
        PACK_KINDS (ClassVar[Dict[PackKind, ShapingInputKind]]): The kind of input of each kind of pack recorded.
        root (Path): The folder the paths of the files are written relative to.
        logger (Logger): The logger of the builder.

    Notes:
        - **The content of a file is never stored or logged**, only its path and the hash of its bytes.
        - A language or a rule pack is not an input of the record.
    """

    PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]] = {
        PackKind.WORKFLOW: ShapingInputKind.WORKFLOW_PACK,
        PackKind.AGENT: ShapingInputKind.AGENT_PACK,
        PackKind.CATALOGUE: ShapingInputKind.CATALOGUE,
    }

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            root (Path): The folder the paths of the files are written relative to.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _written_path(self, path: Path) -> str:
        """Write a path as the record holds it.

        Args:
            path (Path): The path of the file.

        Returns:
            str: The POSIX path, relative to the root when inside it, else as given, made absolute.
        """
        absolute = path.absolute()
        root = self.root.absolute()
        inside = absolute.is_relative_to(root)
        self.logger.debug("The file %s is inside the root: %s.", absolute, inside)
        return absolute.relative_to(root).as_posix() if inside else absolute.as_posix()

    def _digest(self, path: Path) -> Optional[str]:
        """Hash the bytes of a file.

        Args:
            path (Path): The file to hash.

        Returns:
            Optional[str]: ``sha256:`` and the hex digest, or ``None`` when the file cannot be read.
        """
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError as error:
            self.logger.warning("Cannot read %s: %s, its hash is not known.", path, type(error).__name__)
            return None
        self.logger.debug("Hashed %s.", path)
        return f"sha256:{digest}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def pack_input(self, pin: PackPin) -> Optional[ShapingInput]:
        """Give the input of a pinned pack.

        Args:
            pin (PackPin): The pin of the pack.

        Returns:
            Optional[ShapingInput]: The name, version and hash of the pin, or ``None`` for a kind not recorded.
        """
        kind = self.PACK_KINDS.get(pin.kind)
        if kind is None:
            self.logger.debug("The %s pack %s is not an input of the record.", pin.kind.value, pin.name)
            return None
        self.logger.debug("Recording the pack %s as %s.", pin.name, kind.value)
        return ShapingInput(kind=kind, name=pin.name, version=pin.version, hash=pin.hash)

    def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput:
        """Give the input of an override or a personal variant.

        Args:
            kind (ShapingInputKind): The kind of input.
            path (Path): The file.

        Returns:
            ShapingInput: The path of the file and the hash of its bytes, no hash when it cannot be read.

        Raises:
            SEInvalidShapingInputException: If the model refuses the path.
        """
        self.logger.debug("Recording the file %s as %s.", path, kind.value)
        return ShapingInput(kind=kind, path=self._written_path(path), hash=self._digest(path))

    def build(
        self,
        pins: Sequence[PackPin],
        overrides: Sequence[Path],
        variants: Sequence[Path],
        output: Optional[AgentOutput] = None,
        company_source: Optional[str] = None,
        company_version: Optional[str] = None,
    ) -> StepShaping:
        """Build the record of one step.

        Args:
            pins (Sequence[PackPin]): The pinned packs.
            overrides (Sequence[Path]): The override files.
            variants (Sequence[Path]): The personal variant files.
            output (Optional[AgentOutput]): The output of the agent, its tool calls and refusals not known when
                ``None``.
            company_source (Optional[str]): The source of the company configuration.
            company_version (Optional[str]): The version of the company configuration.

        Returns:
            StepShaping: The packs in pin order, then the overrides, then the personal variants.

        Raises:
            SEInvalidShapingInputException: If the model refuses an input.
            SEInvalidStepShapingException: If the model refuses the record.
        """
        inputs: List[ShapingInput] = [item for item in (self.pack_input(pin) for pin in pins) if item is not None]
        inputs.extend(self.file_input(ShapingInputKind.OVERRIDE, path) for path in overrides)
        inputs.extend(self.file_input(ShapingInputKind.PERSONAL_VARIANT, path) for path in variants)
        record = StepShaping.model_validate(
            {
                "inputs": inputs,
                "company-source": company_source,
                "company-version": company_version,
                "tool-calls": output.tool_calls if output else None,
                "refusals": output.refusals if output else None,
            }
        )
        self.logger.info("Built the record of a step with %d inputs.", len(record.inputs))
        return record
