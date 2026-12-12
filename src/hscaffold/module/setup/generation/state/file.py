from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.setup.state.exception import SEInvalidSetupStateException
from hscaffold.model.setup.state.state import SetupState
from hscaffold.model.setup.step.exception import SEInvalidSetupStepException
from hscaffold.module.setup.generation.state.atomic.exception import SEAtomicWriteUnwritable
from hscaffold.module.setup.generation.state.atomic.write import AtomicWrite
from hscaffold.module.setup.generation.state.exception import (
    SESetupStateFileInvalid,
    SESetupStateFileUnparsable,
    SESetupStateFileUnreadable,
    SESetupStateFileUnwritable,
)


class SetupStateFile:
    """The file setup.json of a project: read, validated, written and removed by this class only.

    Attributes:
        FOLDER_NAME (str): The folder of the file, below the project root.
        FILE_NAME (str): The name of the file.
        atomic_write (AtomicWrite): The writer, which goes through a temporary name and a rename.
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the file, no JSON text and no exception message is ever logged**, only paths and type names.
        - The file is removed at the end of a setup, so that two setups leave identical folders (BR-F1-05).
    """

    FOLDER_NAME: ClassVar[str] = ".hscaffold"
    FILE_NAME: ClassVar[str] = "setup.json"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the file's reader and writer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.atomic_write = AtomicWrite()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_text(self, path: Path) -> str:
        """Read the text of the file as UTF-8.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SESetupStateFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SESetupStateFileUnreadable(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error

    def _parse_json(self, path: Path, text: str) -> JsonValue:
        """Parse JSON text.

        Args:
            path (Path): The file the text comes from, named in the refusal.
            text (str): The JSON text.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SESetupStateFileUnparsable: If the text is not valid JSON.
        """
        self.logger.debug("Parsing %s.", path)
        try:
            data: JsonValue = json.loads(text)
        except json.JSONDecodeError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SESetupStateFileUnparsable(
                f"Cannot parse {path} at line {error.lineno}, column {error.colno}.",
                "Fix the JSON syntax of the file, or remove it and run the setup again.",
            ) from error
        return data

    def _to_model(self, path: Path, data: JsonValue) -> SetupState:
        """Validate parsed data as a setup state.

        Args:
            path (Path): The file the data comes from, named in the refusal.
            data (JsonValue): The parsed content of setup.json.

        Returns:
            SetupState: The validated state.

        Raises:
            SESetupStateFileInvalid: If the state or one of its steps is invalid.
        """
        self.logger.debug("Validating %s.", path)
        try:
            return SetupState.model_validate(data)
        except (SEInvalidSetupStateException, SEInvalidSetupStepException) as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise SESetupStateFileInvalid(f"{path}: {error.cause}", error.action) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or self.FILE_NAME
            self.logger.error("Refused %s at %s.", path, location)
            raise SESetupStateFileInvalid(
                f"{path}: Invalid {location}.",
                "Check the field against the setup state schema, or remove the file and run the setup again.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def location(self, project_root: Path) -> Path:
        """Give the place of the setup state of a project.

        Args:
            project_root (Path): The project folder.

        Returns:
            Path: The path of setup.json below the project root.
        """
        return project_root / self.FOLDER_NAME / self.FILE_NAME

    def exists(self, project_root: Path) -> bool:
        """Tell whether the project has a setup state.

        Args:
            project_root (Path): The project folder.

        Returns:
            bool: ``True`` when setup.json exists.
        """
        return self.location(project_root).exists()

    def read(self, project_root: Path) -> Optional[SetupState]:
        """Read the setup state of a project, if there is one.

        Args:
            project_root (Path): The project folder.

        Returns:
            Optional[SetupState]: The state, or ``None`` when its file does not exist.
        """
        path = self.location(project_root)
        if not path.exists():
            self.logger.debug("No setup state at %s.", path)
            return None
        return self.parse(path)

    def parse(self, path: Path) -> SetupState:
        """Read, parse and validate a setup.json file.

        Args:
            path (Path): The file to parse.

        Returns:
            SetupState: The validated state.
        """
        self.logger.debug("Parsing the setup state %s.", path)
        data = self._parse_json(path, self._read_text(path))
        state = self._to_model(path, data)
        self.logger.info("Parsed %s.", path)
        return state

    def to_json(self, state: SetupState) -> str:
        """Render a setup state as JSON text.

        Args:
            state (SetupState): The state to render.

        Returns:
            str: The JSON text, keys sorted and steps sorted by order, ending with one line end.
        """
        self.logger.debug("Rendering the setup state as JSON.")
        data = state.model_dump(mode="json", by_alias=True, exclude_none=True)
        data["steps"] = sorted(data["steps"], key=lambda step: step["order"])
        return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"

    def save(self, state: SetupState, project_root: Path) -> Path:
        """Write the setup state of a project through a temporary name and a rename.

        Args:
            state (SetupState): The state to write.
            project_root (Path): The project folder.

        Returns:
            Path: The path written.

        Raises:
            SESetupStateFileUnwritable: If the folder or the file cannot be written.
        """
        path = self.location(project_root)
        try:
            self.atomic_write.write(path, self.to_json(state).encode("utf-8"))
        except SEAtomicWriteUnwritable as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SESetupStateFileUnwritable(
                f"Cannot write {path}.",
                "Check that the folder can be created and that you may write to it.",
            ) from error
        self.logger.info("Saved %s.", path)
        return path

    def remove(self, project_root: Path) -> bool:
        """Remove the setup state, its leftover, and the folder when it is then empty.

        Args:
            project_root (Path): The project folder.

        Returns:
            bool: ``True`` when setup.json existed.

        Raises:
            SESetupStateFileUnwritable: If a file or the folder cannot be removed.
        """
        path = self.location(project_root)
        leftover = self.atomic_write.temporary_path(path)
        existed = path.is_file()
        try:
            path.unlink(missing_ok=True)
            leftover.unlink(missing_ok=True)
            if path.parent.is_dir() and not any(path.parent.iterdir()):
                path.parent.rmdir()
        except OSError as error:
            self.logger.error("Cannot remove %s: %s.", path, type(error).__name__)
            raise SESetupStateFileUnwritable(
                f"Cannot remove {path}.",
                "Check that you may write to the folder, then run the setup again.",
            ) from error
        self.logger.info("Removed the setup state %s (existed: %s).", path, existed)
        return existed
