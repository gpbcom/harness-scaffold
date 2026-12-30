from __future__ import annotations

# Standard library imports
import asyncio
import json
import os
import subprocess
import sys
from logging import WARNING, Logger, basicConfig, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.packaging.listing.factory.factory import RegistryListingFactory
from hscaffold.model.core.packaging.freeze.listing.listing import KindListing


class ToolEnvironment:
    """The environment that ``uv tool install`` or ``pipx install`` made for ``harness-scaffold``.

    Attributes:
        KIND (ClassVar[str]): Registry kind that the check looks in.
        LISTING (ClassVar[Path]): Script that prints the registry's entry points as one JSON line.
        TIMEOUT_S (ClassVar[float]): Seconds the listing may take.
        folder (Path): Folder of the installed tool's environment.
        logger (Logger): Logger of the environment.

    Notes:
        - The folder is ``$(uv tool dir)/harness-scaffold`` or
          ``$(pipx environment --value PIPX_LOCAL_VENVS)/harness-scaffold``.
        - It is a script loaded by path and runs with the project, outside the tool's environment, as it returns the
          models of ``hscaffold.model.core.packaging.freeze``.
        - The listing program is started by ``RegistryListing``, not ``FixedCommand``, which merges the standard
          error into the output: the JSON is read from the standard output alone.
    """

    KIND: ClassVar[str] = "language-pack"
    LISTING: ClassVar[Path] = Path(__file__).resolve().parents[1] / "freeze" / "registry_listing_entry.py"
    TIMEOUT_S: ClassVar[float] = 120.0

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the environment.

        Args:
            folder (Path): Folder of the installed tool's environment.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def interpreter(self) -> Path:
        """Find the interpreter of the environment.

        Returns:
            Path: ``bin/python``, else ``Scripts/python.exe``, whichever exists.

        Raises:
            FileNotFoundError: When the folder holds neither.
        """
        for candidate in (self.folder / "bin" / "python", self.folder / "Scripts" / "python.exe"):
            if candidate.exists():
                self.logger.debug("Found the interpreter %s.", candidate)
                return candidate
        self.logger.error("No interpreter in %s.", self.folder)
        raise FileNotFoundError(f"No interpreter in {self.folder}.")

    def listing(self) -> List[KindListing]:
        """List the names of every registry kind, as the environment's interpreter sees them.

        Returns:
            List[KindListing]: The names of each kind as the listing gives them, sorted by the kind's value.

        Raises:
            subprocess.CalledProcessError: When the listing script exits with a non-zero code.
            TimeoutError: When the listing takes longer than ``TIMEOUT_S``.
            FileNotFoundError: When the folder holds no interpreter.
        """
        process = RegistryListingFactory(self.interpreter(), self.LISTING).create()
        try:
            asyncio.run(asyncio.wait_for(process.execute(), self.TIMEOUT_S))
        except TimeoutError:
            self.logger.error("The listing took longer than %s seconds.", self.TIMEOUT_S)
            raise
        if process.exit_code:
            self.logger.error("The listing exited with code %d.", process.exit_code)
            raise subprocess.CalledProcessError(
                process.exit_code, process.arguments, output=process.output, stderr=process.error_output
            )
        parsed: Dict[str, List[str]] = json.loads(process.output)
        listing = [KindListing.model_validate({"kind": kind, "names": parsed[kind]}) for kind in sorted(parsed)]
        self.logger.info("Read the listing of %d kinds.", len(listing))
        return listing

    def lists(self, name: str, kind: Optional[str] = None) -> bool:
        """Tell whether a name is listed.

        Args:
            name (str): Name of the pack or adapter.
            kind (Optional[str]): Kind's value to look in, ``KIND`` when ``None``.

        Returns:
            bool: ``True`` when the kind holds the name.
        """
        wanted = kind or self.KIND
        return any(entry.kind.value == wanted and name in entry.names for entry in self.listing())

    @staticmethod
    def main() -> int:
        """Check that a third-party pack is listed in the installed tool's environment.

        Returns:
            int: ``0`` when listed, ``1`` when the pack is absent, ``2`` when the folder is not set.

        Notes:
            - ``HSCAFFOLD_TOOL_FOLDER`` is the environment's folder, ``HSCAFFOLD_EXPECTED_PACK`` the pack's name
              (``throwaway`` by default).
        """
        basicConfig(stream=sys.stderr, level=WARNING)
        folder = os.environ.get("HSCAFFOLD_TOOL_FOLDER", "")
        if not folder:
            sys.stdout.write("HSCAFFOLD_TOOL_FOLDER is not set.\n")
            return 2
        name = os.environ.get("HSCAFFOLD_EXPECTED_PACK", "throwaway")
        environment = ToolEnvironment(Path(folder))
        listing = environment.listing()
        sys.stdout.write(json.dumps({entry.kind.value: entry.names for entry in listing}, sort_keys=True) + "\n")
        if any(entry.kind.value == ToolEnvironment.KIND and name in entry.names for entry in listing):
            return 0
        sys.stdout.write(f"The pack {name} is not listed.\n")
        return 1


if __name__ == "__main__":
    sys.exit(ToolEnvironment.main())
