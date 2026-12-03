from __future__ import annotations

# Standard library imports
import json
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.specs.spec_id_index import SpecIdIndex
from bootstrap_harness.specs.spec_id_scanner import SpecIdScanner


class SpecIdsCommand(HarnessCommand):
    """The command ``spec_ids.py``: print the specification page of each ID given.

    Attributes:
        ROOT_OPTION (str): The option that names the repository.
        JSON_OPTION (str): The option that prints JSON.
        SCAN_OPTION (str): The option that lists the IDs written in files.
        USAGE (str): The usage printed on a refusal.
        root (Path): The root of the repository whose pages are read.
        logger (Logger): Logger instance.

    Notes:
        Resolve the IDs of SimpleERP's specification pages to their files, and back.

        An ID is written as the page titles write it: ``UC-F6-01``, ``S-F6-L01``, ``BR-F6-01``, ``E-F6-01``,
        ``FL-F6-01`` (feature number not padded), ``REQ-T01-01``, ``S-T01-01``, ``UC-SC01-01`` (padded), ``D438``,
        ``D9``. Its page file name starts with the same parts in lower case, the feature number padded to two digits:
        ``uc-f06-01-<slug>.md``, ``req-t01-01-<slug>.md``, ``d09-<slug>.md``.

        Usage, from the repository root: ``python3 .claude/skills/ticket/scripts/spec_ids.py <ID>...`` prints the page
        of each ID, or ``unknown`` and exits 1. The options stand anywhere among the arguments:

        - ``--root <repo>``: the repository whose ``docs/specs/`` is read, the harness's own by default.
        - ``--json``: print one JSON object, ``{"<ID as given>": "<page>" or null}``, and exit 0 whatever is unknown.
        - ``--scan <file>...``: print ``{"files": [{"path", "id", "citations": [{"line", "column", "text", "id",
          "page"}]}]}``, one entry per file, and exit 0. A relative file is read from the root.

        Exit 2, with the reason on stderr and nothing on stdout, when ``--root`` has no value or names no folder, when
        ``--scan`` has no file, or when a file cannot be read as utf-8.

        Without ``--json`` and ``--scan``, each ID prints one line, ``<ID>: <page>`` with the page relative to the root,
        or ``<ID>: unknown``; the command exits 1 when one ID is unknown, and 0 otherwise, with no ID too.
    """

    ROOT_OPTION: ClassVar[str] = "--root"
    JSON_OPTION: ClassVar[str] = "--json"
    SCAN_OPTION: ClassVar[str] = "--scan"
    USAGE: ClassVar[str] = (
        "usage: spec_ids.py [--root <repo>] [--json] <ID>...\n"
        "       spec_ids.py [--root <repo>] [--json] --scan <file>..."
    )

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            root (Optional[Path]): The root of the repository. Defaults to the one that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.root = root if root else self.REPOSITORY

    ############################
    # Internal Helpers Methods #
    ############################

    def _split(self, argv: List[str]) -> Tuple[Optional[str], bool, bool, List[str], bool]:
        """Separate the options from the other arguments, wherever the options stand.

        Args:
            argv (List[str]): The arguments.

        Returns:
            Tuple[Optional[str], bool, bool, List[str], bool]: The root, whether ``--json`` and ``--scan`` are
            given, the other arguments, and whether ``--root`` lacks its value.
        """
        root: Optional[str] = None
        as_json = False
        scan = False
        rest: List[str] = []
        missing = False
        position = 0
        while position < len(argv):
            argument = argv[position]
            if argument == self.ROOT_OPTION:
                if position + 1 < len(argv):
                    root = argv[position + 1]
                    position += 1
                else:
                    missing = True
            elif argument == self.JSON_OPTION:
                as_json = True
            elif argument == self.SCAN_OPTION:
                scan = True
            else:
                rest.append(argument)
            position += 1
        self.logger.debug("Split %d arguments: %d left, root lacks its value: %s.", len(argv), len(rest), missing)
        return root, as_json, scan, rest, missing

    def _refuse(self, reason: str) -> int:
        """Print the reason of a refusal and the usage on stderr.

        Args:
            reason (str): Why the command refuses.

        Returns:
            int: 2.
        """
        self.logger.info("Refused: %s", reason)
        print(f"spec_ids.py: {reason}\n{self.USAGE}", file=sys.stderr)
        return 2

    def _scan(self, root: Path, index: SpecIdIndex, files: List[str]) -> int:
        """Print the citations of each file.

        Args:
            root (Path): The resolved root.
            index (SpecIdIndex): Resolves the IDs.
            files (List[str]): The files, relative ones read from the root.

        Returns:
            int: 0, or 2 when a file cannot be read.
        """
        scanner = SpecIdScanner(index)
        entries: List[JsonTypes.Object] = []
        for name in files:
            target = Path(name)
            try:
                found = scanner.scan(target if target.is_absolute() else root / target)
            except (OSError, UnicodeDecodeError) as error:
                return self._refuse(f"cannot read {name}: {type(error).__name__}.")
            entries.append(
                {
                    "path": found.path,
                    "id": found.spec_id,
                    "citations": [
                        {"line": c.line, "column": c.column, "text": c.text, "id": c.spec_id, "page": c.page}
                        for c in found.citations
                    ],
                }
            )
        print(json.dumps({"files": entries}, ensure_ascii=False))
        self.logger.info("Scanned %d files.", len(files))
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Print the page of each ID given, or the IDs written in the files given.

        Args:
            argv (List[str]): The IDs, or the files with ``--scan``, and the options.

        Returns:
            int: 1 when an ID is unknown without ``--json``, 2 on a refusal, 0 otherwise.
        """
        given, as_json, scan, rest, missing = self._split(argv)
        if missing:
            return self._refuse("--root needs a folder.")
        root = Path(given) if given is not None else self.root
        if given is not None and not root.is_dir():
            return self._refuse(f"--root names no folder: {given}.")
        root = root.resolve()
        index = SpecIdIndex(root)
        if scan:
            if not rest:
                return self._refuse("--scan needs a file.")
            return self._scan(root, index, rest)
        if as_json:
            pages: Dict[str, Optional[str]] = {}
            for spec_id in rest:
                page = index.resolve(spec_id)
                pages[spec_id] = page.relative_to(root).as_posix() if page else None
            print(json.dumps(pages, ensure_ascii=False))
            self.logger.info("Resolved %d IDs as JSON.", len(pages))
            return 0
        unknown = 0
        for spec_id in rest:
            page = index.resolve(spec_id)
            print(f"{spec_id}: {page.relative_to(root).as_posix() if page else 'unknown'}")
            unknown += page is None
        self.logger.info("Resolved %d IDs, %d unknown.", len(rest), unknown)
        return 1 if unknown else 0
