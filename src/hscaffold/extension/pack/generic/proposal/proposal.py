from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.extension.pack.generic.proposal.marker.marker import MarkerProposalSource
from hscaffold.extension.pack.generic.proposal.script.script import ScriptProposalSource
from hscaffold.extension.pack.generic.proposal.source import ProposalSource
from hscaffold.extension.pack.generic.proposal.step.step import StepProposalSource
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class CommandProposer:
    """Propose the commands of an existing project, each with where it was found.

    Attributes:
        ORDER (ClassVar[List[LanguageCommand]]): The order of the proposals, the five command names.
        sources (List[ProposalSource]): The sources, the one that wins first: scripts, CI steps, marker files.
        logger (Logger): Logger instance.

    Notes:
        - It reads the folder and writes nothing.
    """

    ORDER: ClassVar[List[LanguageCommand]] = list(LanguageCommand)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the proposer.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.sources: List[ProposalSource] = [ScriptProposalSource(), StepProposalSource(), MarkerProposalSource()]
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def propose(self, folder: Path) -> List[CommandProposal]:
        """Propose at most one command per name, the first one found winning.

        Args:
            folder (Path): The project folder.

        Returns:
            List[CommandProposal]: The proposals, in the order install, format, lint, typecheck, test.
        """
        chosen: Dict[LanguageCommand, CommandProposal] = {}
        for source in self.sources:
            for proposal in source.find(folder):
                chosen.setdefault(proposal.name, proposal)
        proposals = [chosen[name] for name in self.ORDER if name in chosen]
        self.logger.info("Proposed %d commands.", len(proposals))
        return proposals
