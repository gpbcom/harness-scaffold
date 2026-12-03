from __future__ import annotations

# Standard library imports
import json
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional, Tuple
from urllib.parse import unquote

# Third-party imports
import yaml

# First-party imports
from bootstrap_harness.layout.paths.retired_lines import RetiredLines
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.documents.document_links import DocumentLinks


class RepositoryPaths:
    """The dead-path check of the repository: a path a file names that no longer opens (D576).

    Attributes:
        SCANNED_FOLDERS (Tuple[str, ...]): The folders whose every file is scanned.
        SCANNED_FILES (Tuple[str, ...]): The files scanned by their path.
        SCANNED_NAMES (Tuple[str, ...]): The file names scanned anywhere outside a hidden folder.
        LEFT_OUT (Tuple[str, ...]): The path prefixes left out of the link and build checks.
        TICKETS_FOLDER (str): The folder of the tickets' documents, scanned for retired paths only.
        SKIPPED_PARTS (FrozenSet[str]): The folder names never entered.
        RETIRED_KEPT (Tuple[str, ...]): The files, or the folders when ending in ``/``, that may name a retired path,
            since they record the move: the D576 page, and the documents of T1.44, the ticket that makes the move.
        MARKDOWN_LINK_PATTERN (re.Pattern[str]): A Markdown link and its target.
        HTML_LINK_PATTERN (re.Pattern[str]): An ``href`` or ``src`` attribute and its target.
        COPY_PATTERN (re.Pattern[str]): A ``COPY`` or ``ADD`` instruction.
        INPUT_PATTERN (re.Pattern[str]): An ``--input`` option of a script.
        TAG_PATTERN (re.Pattern[str]): A Compose tag such as ``!override`` or ``!reset``, left out before parsing.
        GLOB_CHARACTERS (Tuple[str, ...]): The characters that make a path a pattern.
        MISSING_SUFFIX (str): The end of a link problem about a missing file.
        root (Path): The repository's root.
        links (DocumentLinks): The check of one link.
        retired (RetiredLines): The finder of retired paths.
        logger (Logger): Logger instance.

    Notes:
        - **Every problem starts with the POSIX path, relative to the root, of the file that names the dead path.**
        - Nothing is raised: a YAML or JSON file that cannot be parsed is one problem, ``<path>: cannot be read.``.
    """

    SCANNED_FOLDERS: ClassVar[Tuple[str, ...]] = (
        "docs/specs",
        "docs/technical",
        "infra",
        "bruno",
        ".github/workflows",
    )
    SCANNED_FILES: ClassVar[Tuple[str, ...]] = (
        "AGENT.md",
        "CLAUDE.md",
        "compose.e2e.yaml",
        ".github/dependabot.yml",
        "pyproject.toml",
    )
    SCANNED_NAMES: ClassVar[Tuple[str, ...]] = ("README.md", "Dockerfile", "package.json")
    LEFT_OUT: ClassVar[Tuple[str, ...]] = ("docs/tickets/",)
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    SKIPPED_PARTS: ClassVar[FrozenSet[str]] = frozenset(
        {"node_modules", ".git", ".venv", "__pycache__", "dist", ".graphify", ".terraform"}
    )
    RETIRED_KEPT: ClassVar[Tuple[str, ...]] = (
        "docs/specs/06-decisions/technical/d576-repository-layout-after-mega-trends.md",
        "docs/tickets/T1.44/",
    )
    MARKDOWN_LINK_PATTERN: ClassVar[re.Pattern[str]] = re.compile(
        r"\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)"
    )
    HTML_LINK_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"""\b(?:href|src)="([^"]*)\"""")
    COPY_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(?:COPY|ADD)\s+(.*)$", re.IGNORECASE | re.DOTALL)
    INPUT_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"--input(?:=|\s+)(\S+)")
    TAG_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"(?m)((?::|-)[ \t]+)![A-Za-z]+[ \t]*")
    GLOB_CHARACTERS: ClassVar[Tuple[str, ...]] = ("*", "?", "[")
    MISSING_SUFFIX: ClassVar[str] = "points at a file that does not exist."

    def __init__(
        self,
        root: Path,
        links: Optional[DocumentLinks] = None,
        retired: Optional[RetiredLines] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The repository's root.
            links (Optional[DocumentLinks]): The check of one link.
            retired (Optional[RetiredLines]): The finder of retired paths.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)
        self.links = links if links else DocumentLinks(self.logger)
        self.retired = retired if retired else RetiredLines(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _walk(self, folder: Path, skip_hidden: bool, left_out: Tuple[str, ...]) -> List[Path]:
        """List the files under a folder, without the folders never entered.

        Args:
            folder (Path): The folder.
            skip_hidden (bool): Whether a folder whose name starts with ``.`` is left out.
            left_out (Tuple[str, ...]): The path prefixes never entered.

        Returns:
            List[Path]: The files.
        """
        found: List[Path] = []
        for current, names, files in os.walk(folder):
            relative = Path(current).relative_to(self.root).as_posix() + "/"
            names[:] = [
                name
                for name in names
                if name not in self.SKIPPED_PARTS
                and not (skip_hidden and name.startswith("."))
                and not any(f"{relative}{name}/".startswith(left) for left in left_out)
            ]
            found.extend(Path(current) / name for name in files)
        self.logger.debug("Walked %s and found %d files.", folder, len(found))
        return found

    def _read(self, relative: str) -> Optional[str]:
        """Read a scanned file.

        Args:
            relative (str): Its path relative to the root.

        Returns:
            Optional[str]: Its text, or ``None`` when it cannot be read as UTF-8.
        """
        try:
            return (self.root / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            self.logger.debug("The file %s is left out.", relative)
            return None

    def _is_pattern(self, path: str) -> bool:
        """Tell whether a path holds a glob character.

        Args:
            path (str): The path.

        Returns:
            bool: ``True`` when it does.
        """
        return any(character in path for character in self.GLOB_CHARACTERS)

    def _is_variable_or_url(self, path: str) -> bool:
        """Tell whether a path is not a local path that can be checked.

        Args:
            path (str): The path.

        Returns:
            bool: ``True`` for a variable, a URL or an empty path.
        """
        return not path or "$" in path or self.links.SCHEME_PATTERN.match(path) is not None or path.startswith("git@")

    def _link_targets(self, text: str) -> List[Tuple[str, str]]:
        """List the link texts and targets of a Markdown document.

        Args:
            text (str): The prose of the document.

        Returns:
            List[Tuple[str, str]]: Each link text with its target.
        """
        targets = [(found.group(1), found.group(2)) for found in self.MARKDOWN_LINK_PATTERN.finditer(text)]
        targets.extend(("", found.group(1)) for found in self.HTML_LINK_PATTERN.finditer(text))
        self.logger.debug("Found %d links in a document.", len(targets))
        return targets

    def _is_relative(self, target: str) -> bool:
        """Tell whether a link target is a relative path.

        Args:
            target (str): The target.

        Returns:
            bool: ``True`` when it has no scheme and does not start with ``#``, ``/`` or ``<``.
        """
        if not target or self.links.SCHEME_PATTERN.match(target):
            self.logger.debug("The target %s is not a relative path.", target)
            return False
        relative = not target.startswith(("#", "/", "<"))
        self.logger.debug("The target %s is a relative path: %s.", target, relative)
        return relative

    def _copy_sources(self, arguments: str) -> List[str]:
        """Read the sources of a ``COPY`` or ``ADD`` instruction.

        Args:
            arguments (str): What follows the instruction.

        Returns:
            List[str]: The sources, or none for a copy from another stage or a here-document.
        """
        arguments = arguments.strip()
        if arguments.startswith("["):
            try:
                loaded = json.loads(arguments)
            except ValueError:
                self.logger.warning("A COPY instruction in JSON form cannot be read.")
                return []
            words = [word for word in loaded if isinstance(word, str)]
        else:
            words = arguments.split()
        if any(word.startswith("--from") or word.startswith("<<") for word in words):
            self.logger.debug("The copy comes from another stage or a here-document.")
            return []
        words = [word for word in words if not word.startswith("--")]
        sources = words[:-1] if len(words) >= 2 else []
        self.logger.debug("Read %d sources of a copy.", len(sources))
        return sources

    def _dockerfile_instructions(self, text: str) -> List[Tuple[int, str]]:
        """Join the continuation lines of a Dockerfile.

        Args:
            text (str): Its text.

        Returns:
            List[Tuple[int, str]]: Each instruction with the number of its first line.
        """
        joined: List[Tuple[int, str]] = []
        pending = ""
        start = 0
        for number, line in enumerate(text.splitlines(), start=1):
            if line.lstrip().startswith("#"):
                continue
            if not pending:
                start = number
            if line.rstrip().endswith("\\"):
                pending += line.rstrip()[:-1] + " "
                continue
            joined.append((start, pending + line))
            pending = ""
        self.logger.debug("Joined a Dockerfile into %d instructions.", len(joined))
        return joined

    def _dockerfile_problems(self, relative: str, text: str) -> List[str]:
        """Check the sources of the ``COPY`` and ``ADD`` instructions of a Dockerfile.

        Args:
            relative (str): The Dockerfile's path.
            text (str): Its text.

        Returns:
            List[str]: One problem per source that matches nothing.
        """
        problems: List[str] = []
        for number, instruction in self._dockerfile_instructions(text):
            found = self.COPY_PATTERN.match(instruction)
            if found is None:
                continue
            for source in self._copy_sources(found.group(1)):
                if self._is_variable_or_url(source):
                    continue
                relative_source = source.lstrip("/") or "."
                if self._is_pattern(relative_source):
                    exists = next(self.root.glob(relative_source), None) is not None
                else:
                    exists = (self.root / relative_source).exists()
                if not exists:
                    self.logger.debug("The source %s of %s matches nothing.", source, relative)
                    problems.append(f"{relative}:{number}: the source {source} matches nothing in the build context.")
        return problems

    def _compose_problems(self, relative: str, document: JsonTypes.Object) -> List[str]:
        """Check the build contexts and Dockerfiles of a Compose file.

        Args:
            relative (str): The Compose file's path.
            document (JsonTypes.Object): Its content.

        Returns:
            List[str]: One problem per context that is no folder and per Dockerfile that is no file.
        """
        problems: List[str] = []
        services = document.get("services")
        if not isinstance(services, dict):
            self.logger.debug("%s has no services.", relative)
            return problems
        folder = (self.root / relative).parent
        for name, service in services.items():
            build = service.get("build") if isinstance(service, dict) else None
            if isinstance(build, str):
                build = {"context": build}
            if not isinstance(build, dict):
                continue
            context = str(build.get("context", "."))
            if self._is_variable_or_url(context):
                continue
            if not (folder / context).is_dir():
                problems.append(f"{relative}: the build context {context} of {name} is not a folder.")
                continue
            dockerfile = build.get("dockerfile")
            if (
                isinstance(dockerfile, str)
                and not self._is_variable_or_url(dockerfile)
                and not (folder / context / dockerfile).is_file()
            ):
                problems.append(f"{relative}: the dockerfile {dockerfile} of {name} is not a file.")
        self.logger.debug("Checked the build contexts of %s: %d problems.", relative, len(problems))
        return problems

    def _dependabot_problems(self, relative: str, document: JsonTypes.Object) -> List[str]:
        """Check the directories of a Dependabot configuration.

        Args:
            relative (str): The configuration's path.
            document (JsonTypes.Object): Its content.

        Returns:
            List[str]: One problem per directory that is no folder.
        """
        problems: List[str] = []
        updates = document.get("updates")
        if not isinstance(updates, list):
            self.logger.debug("%s has no updates.", relative)
            return problems
        for update in updates:
            if not isinstance(update, dict):
                continue
            directories = [update.get("directory")]
            listed = update.get("directories")
            directories.extend(listed if isinstance(listed, list) else [])
            for directory in directories:
                if not isinstance(directory, str) or self._is_pattern(directory):
                    continue
                if not (self.root / directory.lstrip("/")).is_dir():
                    problems.append(f"{relative}: the directory {directory} is not a folder.")
        self.logger.debug("Checked the directories of %s: %d problems.", relative, len(problems))
        return problems

    def _package_problems(self, relative: str, text: str) -> List[str]:
        """Check the ``--input`` files of the scripts of a ``package.json``.

        Args:
            relative (str): The file's path.
            text (str): Its text.

        Returns:
            List[str]: One problem per input that does not exist.
        """
        try:
            scripts = json.loads(text).get("scripts", {})
        except (ValueError, AttributeError):
            self.logger.warning("The file %s cannot be read as a package manifest.", relative)
            return [f"{relative}: cannot be read."]
        if not isinstance(scripts, dict):
            self.logger.debug("%s has no scripts.", relative)
            return []
        folder = (self.root / relative).parent
        problems: List[str] = []
        for script in scripts.values():
            for found in self.INPUT_PATTERN.finditer(str(script)):
                path = found.group(1).strip("\"'")
                if not self._is_variable_or_url(path) and not (folder / path).exists():
                    problems.append(f"{relative}: the script input {path} does not exist.")
        self.logger.debug("Checked the scripts of %s: %d problems.", relative, len(problems))
        return problems

    def _yaml_problems(self, relative: str, text: str) -> List[str]:
        """Check a YAML file that is a Compose file or the Dependabot configuration.

        Args:
            relative (str): The file's path.
            text (str): Its text.

        Returns:
            List[str]: Its problems, or one when a Compose file or the configuration cannot be parsed.
        """
        try:
            document = yaml.safe_load(self.TAG_PATTERN.sub(r"\1", text))
        except yaml.YAMLError:
            if "compose" in relative.rsplit("/", 1)[-1] or relative == ".github/dependabot.yml":
                self.logger.warning("The file %s cannot be parsed as YAML.", relative)
                return [f"{relative}: cannot be read."]
            self.logger.debug("The file %s is not YAML and is left out.", relative)
            return []
        if not isinstance(document, dict):
            self.logger.debug("The file %s holds no mapping and is left out.", relative)
            return []
        if relative == ".github/dependabot.yml":
            return self._dependabot_problems(relative, document)
        if isinstance(document.get("services"), dict):
            return self._compose_problems(relative, document)
        self.logger.debug("The file %s is neither a Compose file nor the Dependabot configuration.", relative)
        return []

    ############################
    # Publicly Exposed Methods #
    ############################

    def scanned_files(self, with_tickets: bool = False) -> List[str]:
        """List the files the check reads.

        Args:
            with_tickets (bool): Whether the documents of ``docs/tickets/`` are listed too.

        Returns:
            List[str]: Their POSIX paths relative to the root, sorted.
        """
        left_out = () if with_tickets else self.LEFT_OUT
        found: List[Path] = []
        folders = self.SCANNED_FOLDERS + ((self.TICKETS_FOLDER,) if with_tickets else ())
        for folder in folders:
            if (self.root / folder).is_dir():
                found.extend(self._walk(self.root / folder, False, left_out))
        found.extend(self.root / name for name in self.SCANNED_FILES if (self.root / name).is_file())
        found.extend(path for path in self._walk(self.root, True, left_out) if path.name in self.SCANNED_NAMES)
        names = set()
        for path in found:
            relative = path.relative_to(self.root).as_posix()
            if relative.startswith(left_out) or self.SKIPPED_PARTS.intersection(relative.split("/")):
                continue
            if self._read(relative) is not None:
                names.add(relative)
        self.logger.debug("Scanned %d files under %s.", len(names), self.root)
        return sorted(names)

    def link_problems(self) -> List[str]:
        """List the relative links of the Markdown files that open no file.

        Returns:
            List[str]: One problem per link to a missing file.
        """
        problems: List[str] = []
        for relative in self.scanned_files():
            if not relative.endswith(".md"):
                continue
            text = self._read(relative)
            if text is None:
                continue
            folder = (self.root / relative).parent
            for link_text, target in self._link_targets(self.links.strip_non_prose(text)):
                target = unquote(target)
                if not self._is_relative(target) or not target.partition("#")[0]:
                    continue
                problems.extend(
                    problem
                    for problem in self.links.link_problems(folder, relative, link_text, target)
                    if problem.endswith(self.MISSING_SUFFIX)
                )
        self.logger.debug("Found %d dead links.", len(problems))
        return problems

    def build_path_problems(self) -> List[str]:
        """List the paths of the build files that open nothing.

        Returns:
            List[str]: One problem per dead Dockerfile source, Compose context or Dockerfile, Dependabot directory
            and script input.
        """
        problems: List[str] = []
        for relative in self.scanned_files():
            name = relative.rsplit("/", 1)[-1]
            text = self._read(relative)
            if text is None:
                continue
            if name == "Dockerfile" or name.endswith(".Dockerfile"):
                problems.extend(self._dockerfile_problems(relative, text))
            elif name == "package.json":
                problems.extend(self._package_problems(relative, text))
            elif name.endswith((".yaml", ".yml")):
                problems.extend(self._yaml_problems(relative, text))
        self.logger.debug("Found %d dead build paths.", len(problems))
        return problems

    def retired_path_problems(self) -> List[str]:
        """List the lines that name a retired path, in the documents of the tickets too.

        Returns:
            List[str]: One problem per such line, except in the files that record the move.
        """
        problems: List[str] = []
        for relative in self.scanned_files(with_tickets=True):
            text = self._read(relative)
            if text is None or any(
                relative == kept or (kept.endswith("/") and relative.startswith(kept)) for kept in self.RETIRED_KEPT
            ):
                continue
            for number, line in enumerate(text.splitlines(), start=1):
                if self.retired.names_retired(line) and not self.retired.records_move(line):
                    named = next(path for path in self.retired.RETIRED_PATHS if path in line)
                    problems.append(f"{relative}:{number}: names the retired path {named}.")
        self.logger.debug("Found %d retired paths.", len(problems))
        return problems

    def problems(self) -> List[str]:
        """List every dead path.

        Returns:
            List[str]: The dead links, then the dead build paths, then the retired paths.
        """
        return self.link_problems() + self.build_path_problems() + self.retired_path_problems()
