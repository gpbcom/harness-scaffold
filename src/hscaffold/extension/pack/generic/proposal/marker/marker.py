from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.extension.pack.generic.proposal.source import ProposalSource
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class MarkerProposalSource(ProposalSource):
    """The source that proposes the usual commands of an ecosystem from its marker file.

    Attributes:
        MARKERS (ClassVar[Tuple[Tuple[str, str], ...]]): The marker file names and their managers, in order.
        COMMANDS (ClassVar[Dict[str, Tuple[Tuple[LanguageCommand, str], ...]]]): The commands of each manager.
        SOLUTION_MARKER (ClassVar[str]): The marker whose name is a pattern, ``*.sln``.
        logger (Logger): Logger instance.

    Notes:
        - It looks at the top of the folder only, and cites line 1 of the marker file.
    """

    SOLUTION_MARKER: ClassVar[str] = "*.sln"
    MARKERS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("go.mod", "go"),
        ("Cargo.toml", "cargo"),
        ("pom.xml", "maven"),
        ("build.gradle", "gradle"),
        ("build.gradle.kts", "gradle"),
        ("Gemfile", "bundler"),
        ("composer.json", "composer"),
        ("mix.exs", "mix"),
        (SOLUTION_MARKER, "dotnet"),
    )
    COMMANDS: ClassVar[Dict[str, Tuple[Tuple[LanguageCommand, str], ...]]] = {
        "go": (
            (LanguageCommand.INSTALL, "go mod download"),
            (LanguageCommand.FORMAT, "gofmt -w ."),
            (LanguageCommand.LINT, "go vet ./..."),
            (LanguageCommand.TYPECHECK, "go build ./..."),
            (LanguageCommand.TEST, "go test ./..."),
        ),
        "cargo": (
            (LanguageCommand.INSTALL, "cargo fetch"),
            (LanguageCommand.FORMAT, "cargo fmt"),
            (LanguageCommand.LINT, "cargo clippy"),
            (LanguageCommand.TYPECHECK, "cargo check"),
            (LanguageCommand.TEST, "cargo test"),
        ),
        "maven": ((LanguageCommand.TYPECHECK, "mvn compile"), (LanguageCommand.TEST, "mvn test")),
        "gradle": ((LanguageCommand.TYPECHECK, "gradle classes"), (LanguageCommand.TEST, "gradle test")),
        "bundler": ((LanguageCommand.INSTALL, "bundle install"),),
        "composer": ((LanguageCommand.INSTALL, "composer install"),),
        "mix": (
            (LanguageCommand.INSTALL, "mix deps.get"),
            (LanguageCommand.FORMAT, "mix format"),
            (LanguageCommand.TYPECHECK, "mix compile"),
            (LanguageCommand.TEST, "mix test"),
        ),
        "dotnet": (
            (LanguageCommand.INSTALL, "dotnet restore"),
            (LanguageCommand.FORMAT, "dotnet format"),
            (LanguageCommand.TYPECHECK, "dotnet build"),
            (LanguageCommand.TEST, "dotnet test"),
        ),
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the source.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _found(self, folder: Path) -> List[Tuple[str, str]]:
        """List the markers of the folder, in the order of the table.

        Args:
            folder (Path): The project folder.

        Returns:
            List[Tuple[str, str]]: The relative path of each marker found and its manager.
        """
        found: List[Tuple[str, str]] = []
        for name, manager in self.MARKERS:
            if name == self.SOLUTION_MARKER:
                names = sorted(path.name for path in folder.glob(name)) if folder.is_dir() else []
            else:
                names = [name]
            for candidate in names:
                if self._file(folder, candidate) is not None:
                    found.append((candidate, manager))
                    break
        self.logger.debug("Found %d marker files.", len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def manager(self, folder: Path) -> Optional[str]:
        """Name the manager of the first marker found.

        Args:
            folder (Path): The project folder.

        Returns:
            Optional[str]: The manager, or ``None`` when the folder holds no marker.
        """
        found = self._found(folder)
        manager = found[0][1] if found else None
        self.logger.debug("The manager of the folder is %s.", manager)
        return manager

    def find(self, folder: Path) -> List[CommandProposal]:
        """Find the usual commands of each marker file of the folder.

        Args:
            folder (Path): The project folder.

        Returns:
            List[CommandProposal]: The proposals, marker by marker, each citing line 1 of its marker file.
        """
        proposals: List[CommandProposal] = []
        for file, manager in self._found(folder):
            for name, command in self.COMMANDS[manager]:
                proposal = self._proposal(name, command, ".", file, 1)
                if proposal is not None:
                    proposals.append(proposal)
        self.logger.info("Found %d commands from marker files.", len(proposals))
        return proposals
