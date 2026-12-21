from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.graph_verifier import GraphVerifier
from bootstrap_harness.docs.readme_checker import ReadmeChecker
from bootstrap_harness.docs.readme_sources import ReadmeSources


class ReadmesCommand(HarnessCommand):
    """The command ``readmes.py folders|graph|check|verify [--folder <path>]...``: the READMEs of the folders (TKT-29).

    Attributes:
        USAGE (str): What the command prints to stderr when its arguments are wrong, and to stdout for ``--help``.
        FLAGS (Dict[str, Tuple[str, ...]]): The options without a value that each action accepts.
        OPTIONS (Dict[str, Tuple[str, ...]]): The options with a value that each action accepts, the actions.
        sources (ReadmeSources): The folders and the code files of the tree.
        logger (Logger): Logger instance.

    Notes:
        Check and draw the README of every folder of SimpleERP (TKT-29).

        Every ``README.md`` of the repository, but the root one and those of ``docs/``, ``.claude/`` and ``.github/``,
        is written in the shape of the root ``README.md`` and has, in this order of sections:

        - ``Table of contents``;
        - ``Overview``: what the folder is, and which specifications it delivers;
        - ``Business logic``: the rules it enforces, in business terms;
        - ``How it works``: the technical mechanism, step by step, with at least one Mermaid diagram;
        - ``Code graph``: the graphify graph of the folder's code, ``.graphify/graph.svg``, drawn by this script;
        - ``Structure``: the tree of the folder, in a fenced block, one line per entry.

        A folder whose graph would be empty (no code yet, or only code graphify draws no symbol of, such as Terraform)
        says why in its ``Code graph`` section, on a line starting ``> No code graph:``, instead of the image.

        Commands:

        - ``folders`` prints every folder that has such a README.
        - ``graph [--folder <path>]...`` draws the graph of each folder (every folder without ``--folder``), with the
          pinned graphify, from the folder's code without its tests: ``<folder>/.graphify/graph.svg``, which
          carries the digest of the sources it was drawn from, and prints its most connected nodes for the README.
        - ``check [--folder <path>]...`` prints one line per problem (a missing section or diagram, a missing or stale
          graph) and exits 1 when there is one. It never runs graphify: a graph is stale when the digest of its folder's
          sources differs from the one it carries.
        - ``verify [--folder <path>]... [--changed] [--keep <folder>]`` redraws the graph of each folder with the
          pinned graphify, compares it byte for byte with the committed one, writes the committed one back, and prints
          one line per graph that differs or is missing, exiting 1 when there is one. With ``--changed``, the folders
          are those above the changed paths read from stdin, one per line (``git diff --name-only <base> <head>``).
          CI runs it on every pull request (``ci.yml``, job ``graphs``). With ``--keep``, each drawn file that
          differs is also written under that folder, which CI uploads when the job fails.

        - ``folders`` prints every folder that has a README of the shape, ``graph`` draws their graphs with the pinned
          graphify, and ``check`` prints one line per problem and exits 1 when there is one.
        - ``--folder`` may repeat and names the folders to work on, every folder without it.
        - **No argument is ever ignored**: ``--help`` or ``-h`` anywhere prints the usage on stdout and exits 0, and
          an argument the action does not accept (an unknown option, ``--folder`` without a value, a stray word)
          prints the usage and a line naming it on stderr and exits 2, before any graph is drawn.
    """

    USAGE: ClassVar[str] = (
        "usage: readmes.py folders | graph [--folder <path>]... | check [--folder <path>]..."
        " | verify [--folder <path>]... [--changed] [--keep <folder>]"
    )
    FLAGS: ClassVar[Dict[str, Tuple[str, ...]]] = {"folders": (), "graph": (), "check": (), "verify": ("--changed",)}
    OPTIONS: ClassVar[Dict[str, Tuple[str, ...]]] = {
        "folders": ("--folder",),
        "graph": ("--folder",),
        "check": ("--folder",),
        "verify": ("--folder", "--keep"),
    }

    def __init__(self, sources: Optional[ReadmeSources] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            sources (Optional[ReadmeSources]): The tree to work on. Defaults to the repository that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.sources = sources if sources else ReadmeSources(logger=self.logger)

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the action the arguments name.

        Args:
            argv (List[str]): ``folders``, ``graph``, ``check`` or ``verify``, then its ``--folder`` options, and
                ``--changed`` and ``--keep <folder>`` for ``verify``.

        Returns:
            int: 0 when done or the usage was asked for, 1 when ``check`` or ``verify`` found problems, 2 when the
                arguments are wrong.
        """
        action = argv[0] if argv and argv[0] in self.OPTIONS else ""
        arguments = argv[1:] if action else argv
        refusal = self._refusal(arguments, self.USAGE, self.FLAGS.get(action, ()), self.OPTIONS.get(action, ()))
        if refusal is not None:
            return refusal
        if not action:
            self.logger.info("Refused the arguments of readmes.py.")
            print(self.USAGE, file=sys.stderr)
            return 2
        chosen = [argv[index + 1].rstrip("/") for index, value in enumerate(argv) if value == "--folder"]
        folders = chosen or self.sources.readme_folders()
        if argv[0] == "folders":
            print("\n".join(folders))
            return 0
        if argv[0] == "graph":
            drawer = GraphDrawer(self.sources, logger=self.logger)
            for folder in folders:
                svg = drawer.draw(folder)
                print(f"{folder}: {svg.relative_to(self.sources.root) if svg else 'no code, no graph'}")
                if svg and drawer.most_connected:
                    print(f"  most connected: {', '.join(drawer.most_connected)}")
            return 0
        if argv[0] == "verify":
            keep = [Path(argv[index + 1]) for index, value in enumerate(argv) if value == "--keep"]
            verifier = GraphVerifier(self.sources, keep=keep[0] if keep else None, logger=self.logger)
            if "--changed" in argv:
                folders = verifier.folders_reached([line for line in sys.stdin.read().splitlines() if line.strip()])
            problems = verifier.verify(folders)
            if problems:
                print("\n".join(problems))
            return 1 if problems else 0
        problems = ReadmeChecker(self.sources, logger=self.logger).check(folders)
        if problems:
            print("\n".join(problems))
        return 1 if problems else 0
