from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.milestone_graphs import MilestoneGraphs
from bootstrap_harness.docs.readme_checker import ReadmeChecker
from bootstrap_harness.docs.readme_sources import ReadmeSources


class ReadmesCommand(HarnessCommand):
    """The command ``readmes.py folders|graph|check``: the READMEs of the folders and their graphs (TKT-29).

    Attributes:
        USAGE (str): What the command prints to stderr when its arguments are wrong, and to stdout for ``--help``.
        FLAGS (Dict[str, Tuple[str, ...]]): The options without a value that each action accepts.
        OPTIONS (Dict[str, Tuple[str, ...]]): The options with a value that each action accepts, the actions.
        sources (ReadmeSources): The folders and the code files of the tree.
        logger (Logger): Logger instance.

    Notes:
        Check the README of every folder, and draw their graphs when a phase ends (TKT-29).

        Every ``README.md`` of the repository, but the root one and those of ``docs/``, ``.claude/`` and ``.github/``,
        is written in the shape of the root ``README.md`` and has, in this order of sections:

        - ``Table of contents``;
        - ``Overview``: what the folder is, and which specifications it delivers;
        - ``Business logic``: the rules it enforces, in business terms;
        - ``How it works``: the technical mechanism, step by step, with at least one Mermaid diagram;
        - ``Code graph``: the graphify graph of the folder's code, ``.graphify/graph.svg``, drawn by this script
          when a phase ends;
        - ``Structure``: the tree of the folder, in a fenced block, one line per entry.

        A folder whose graph is empty (no code, or only code graphify draws no symbol of, such as Terraform) or not
        drawn yet says why in its ``Code graph`` section, on a line starting ``> No code graph:``, instead of the
        image.

        Commands:

        - ``folders`` prints every folder that has such a README.
        - ``graph --all`` draws, when a phase ends and never during a ticket (L-144), every missing or stale graph of
          the repository with the pinned graphify, removes the graphs no README shows, and prints one line per folder,
          with the most connected nodes of each graph drawn for its README paragraph (``MilestoneGraphs``). It exits
          1 when a graph could not be drawn.
        - ``graph --folder <path>...`` draws the graph of each folder named, from its code without its tests:
          ``<folder>/.graphify/graph.svg``, which carries the digest of the sources it was drawn from, and prints its
          most connected nodes for the README.
        - ``check [--folder <path>]...`` prints one line per problem of shape (a missing section, diagram, graph
          image or reason for no graph) and exits 1 when there is one. It never runs graphify, and never asks for a
          fresh graph: a ticket leaves the graphs stale until its phase ends.
        - ``--folder`` may repeat and names the folders to work on, every folder without it for ``folders`` and
          ``check``. ``graph`` needs ``--all`` or ``--folder``, never both: it never draws every graph unasked.
        - **No argument is ever ignored**: ``--help`` or ``-h`` anywhere prints the usage on stdout and exits 0, and
          an argument the action does not accept (an unknown option, ``--folder`` without a value, a stray word)
          prints the usage and a line naming it on stderr and exits 2, before any graph is drawn.
    """

    USAGE: ClassVar[str] = "usage: readmes.py folders | graph (--all | --folder <path>...) | check [--folder <path>]..."
    FLAGS: ClassVar[Dict[str, Tuple[str, ...]]] = {"folders": (), "graph": ("--all",), "check": ()}
    OPTIONS: ClassVar[Dict[str, Tuple[str, ...]]] = {
        "folders": ("--folder",),
        "graph": ("--folder",),
        "check": ("--folder",),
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
            argv (List[str]): ``folders``, ``graph`` or ``check``, then its ``--folder`` options, or ``--all`` for
                ``graph``.

        Returns:
            int: 0 when done or the usage was asked for, 1 when ``check`` found problems or ``graph`` could not draw
                a graph, 2 when the arguments are wrong.
        """
        action = argv[0] if argv and argv[0] in self.OPTIONS else ""
        arguments = argv[1:] if action else argv
        refusal = self._refusal(arguments, self.USAGE, self.FLAGS.get(action, ()), self.OPTIONS.get(action, ()))
        if refusal is not None:
            return refusal
        chosen = [argv[index + 1].rstrip("/") for index, value in enumerate(argv) if value == "--folder"]
        every = "--all" in arguments
        if not action or (action == "graph" and every == bool(chosen)):
            self.logger.info("Refused the arguments of readmes.py.")
            print(self.USAGE, file=sys.stderr)
            return 2
        if every:
            lines, failures = MilestoneGraphs(self.sources, logger=self.logger).draw()
            print("\n".join([*lines, *failures]))
            return 1 if failures else 0
        folders = chosen or self.sources.readme_folders()
        if action == "folders":
            print("\n".join(folders))
            return 0
        if action == "graph":
            drawer = GraphDrawer(self.sources, logger=self.logger)
            for folder in folders:
                svg = drawer.draw(folder)
                print(f"{folder}: {svg.relative_to(self.sources.root) if svg else 'no code, no graph'}")
                if svg and drawer.most_connected:
                    print(f"  most connected: {', '.join(drawer.most_connected)}")
            return 0
        problems = ReadmeChecker(self.sources, logger=self.logger).check(folders)
        if problems:
            print("\n".join(problems))
        return 1 if problems else 0
