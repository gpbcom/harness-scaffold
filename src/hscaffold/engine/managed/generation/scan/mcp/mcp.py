from __future__ import annotations

# Standard library imports
import hashlib
import json
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple
from urllib.parse import SplitResult, urlsplit

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.exception import SESettingsFileUnparsable
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.generation.scan.mcp.answer.answer import McpAnswerFile
from hscaffold.engine.managed.generation.scan.mcp.exception import (
    SEMcpServerCredentialRefused,
    SEMcpServerFileUnparsable,
)
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.safety.mcp.answer.answer import McpAnswerRecord
from hscaffold.model.engine.managed.safety.mcp.enums import McpAnswer, McpFindingKind, McpServerOwner
from hscaffold.model.engine.managed.safety.mcp.finding.finding import McpFinding
from hscaffold.model.engine.managed.safety.mcp.server.exception import SEInvalidMcpServerException
from hscaffold.model.engine.managed.safety.mcp.server.server import McpServer
from hscaffold.model.engine.managed.safety.mcp.tool.tool import McpToolList
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanKind
from hscaffold.model.engine.managed.settings.part.exception import SEInvalidSettingsPartException


class McpServerCheck(TerminalView[McpServer]):
    """The check of MCP server entries before they are written, and the questions it asks about each finding.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the runners, field names and reference.
        ANSWER_FROM (ClassVar[str]): Where the answers come from, as the prompts word it.
        QUESTION (ClassVar[str]): The question of a prompt.
        CONFIRM (ClassVar[str]): The question that confirms the servers written.
        LABELS (ClassVar[Dict[McpAnswer, str]]): The label of each option in a question.
        BOOLEAN_OPTIONS (ClassVar[Tuple[str, ...]]): The options of a package runner that take no value.
        PACKAGE_OPTIONS (ClassVar[Tuple[str, ...]]): The options of a package runner whose value is the package.
        EXACT_VERSION (ClassVar[str]): The pattern of a package with an exact version or an image digest.
        VERSION_SUFFIX (ClassVar[str]): The pattern of the version, tag or range that ends a package.
        console (TerminalConsole): The console that writes and reads.
        scan (SafetyScan): The safety scan whose patterns are looked for.
        key_files (KeyManagedFile): The catalogue and the parsers of the key-managed files.
        answers (McpAnswerFile): The recorded answers.
        app_config (AppConfigFile): The reader of ``app.yaml``.
        text_file (TextFile): The reader of the team's files.
        logger (Logger): The logger of the check.

    Notes:
        - **No value of env, headers or args is logged, put in a finding or in an error** (NFR-SEC): only names, hosts
          and package names.
        - **A literal credential refuses the whole batch**, before anything is shown or returned (REQ-T08-03).
        - **A command or address that holds a literal credential is withheld from the display.**
        - The argument after an unknown option of a runner is taken as its value, so it is never reported.
        - The team's files are only read.
    """

    SECTION: ClassVar[str] = "mcp-check"
    ANSWER_FROM: ClassVar[str] = "a terminal"
    QUESTION: ClassVar[str] = "Your answer"
    CONFIRM: ClassVar[str] = "Write these MCP servers?"
    LABELS: ClassVar[Dict[McpAnswer, str]] = {
        McpAnswer.ACCEPT: "Write the server as it is",
        McpAnswer.SKIP: "Leave the file out of this write",
    }
    BOOLEAN_OPTIONS: ClassVar[Tuple[str, ...]] = (
        "--",
        "-d",
        "-i",
        "-it",
        "-q",
        "-t",
        "-y",
        "--bun",
        "--detach",
        "--init",
        "--interactive",
        "--isolated",
        "--no-cache",
        "--no-install",
        "--offline",
        "--prefer-offline",
        "--prefer-online",
        "--privileged",
        "--quiet",
        "--read-only",
        "--refresh",
        "--rm",
        "--silent",
        "--tty",
        "--yes",
    )
    PACKAGE_OPTIONS: ClassVar[Tuple[str, ...]] = ("--from", "--package")
    EXACT_VERSION: ClassVar[str] = (
        r"(?:(?:@[^/@]+/)?[^@=<>~!]+(?:@v?|==)\d+\.\d+\.\d+(?:[-+.]?[0-9A-Za-z][0-9A-Za-z.+-]*)?"
        r"|[^@]+@sha256:[0-9a-f]{64})"
    )
    VERSION_SUFFIX: ClassVar[str] = r"(?:@[^/]*|(?:==|>=|<=|~=|!=|>|<).*|:[^/]*)$"

    def __init__(
        self,
        console: Optional[TerminalConsole] = None,
        scan: Optional[SafetyScan] = None,
        key_files: Optional[KeyManagedFile] = None,
        answers: Optional[McpAnswerFile] = None,
        app_config: Optional[AppConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            console (Optional[TerminalConsole]): The console to use, a new one by default.
            scan (Optional[SafetyScan]): The safety scan, a new one by default.
            key_files (Optional[KeyManagedFile]): The key-managed files, a new one by default.
            answers (Optional[McpAnswerFile]): The answers file, a new one by default.
            app_config (Optional[AppConfigFile]): The reader of ``app.yaml``, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)
        self.scan = scan if scan else SafetyScan()
        self.key_files = key_files if key_files else KeyManagedFile()
        self.answers = answers if answers else McpAnswerFile()
        self.app_config = app_config if app_config else AppConfigFile()
        self.text_file = TextFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _strings(self, *keys: str) -> List[str]:
        """Read a list of the section of ``app.yaml``.

        Args:
            *keys (str): The keys below the section.

        Returns:
            List[str]: The strings of the list, none when it is no list.
        """
        value = self.app_config.section(self.SECTION, *keys)
        self.logger.debug("Read the setting %s.", " / ".join(keys))
        return [str(item) for item in value] if isinstance(value, list) else []

    def _field(self, entry: Dict[str, JsonValue], name: str) -> Optional[JsonValue]:
        """Give the value of a field of an entry, under any of the keys the tools use for it.

        Args:
            entry (Dict[str, JsonValue]): The entry of the server.
            name (str): The name of the field in ``mcp-check.fields``.

        Returns:
            Optional[JsonValue]: The value, or ``None`` when the entry holds none of the keys.
        """
        found = next((entry[key] for key in self._strings("fields", name) if key in entry), None)
        self.logger.debug("The field %s is %s.", name, "absent" if found is None else "present")
        return found

    def _unparsable(self, path: str, problem: str) -> SEMcpServerFileUnparsable:
        """Build the error of a file whose servers cannot be read.

        Args:
            path (str): The path of the file.
            problem (str): What is wrong with it, as a sentence that quotes no value.

        Returns:
            SEMcpServerFileUnparsable: The error to raise.
        """
        return SEMcpServerFileUnparsable(
            f"The MCP servers of {path} are unreadable: {problem}",
            "Fix the file, then run the command again.",
        )

    def _server(self, path: str, name: str, entry: JsonValue, owner: McpServerOwner) -> McpServer:
        """Build one server from its entry.

        Args:
            path (str): The path of the file.
            name (str): The name of the server.
            entry (JsonValue): The entry of the server.
            owner (McpServerOwner): Who the entry comes from.

        Returns:
            McpServer: The server.

        Raises:
            SEMcpServerFileUnparsable: If the entry is no mapping with a command or an address.
        """
        if not isinstance(entry, dict):
            self.logger.error("A server of %s is no mapping.", path)
            raise self._unparsable(path, f"the server {name} is not a mapping.")
        command, args = self._field(entry, "command"), self._field(entry, "args")
        if isinstance(command, list) and command:
            rest = command[1:]
            command = command[0]
            args = rest + args if isinstance(args, list) else rest if args is None else args
        fields = {
            "name": name,
            "path": path,
            "owner": owner,
            "command": command,
            "args": args,
            "env": self._field(entry, "env"),
            "url": self._field(entry, "url"),
            "headers": self._field(entry, "headers"),
            "enabled_tools": self._field(entry, "enabled-tools"),
        }
        try:
            server = McpServer.model_validate(fields)
        except (SEInvalidMcpServerException, ValidationError) as error:
            self.logger.error("A server of %s is refused: %s.", path, type(error).__name__)
            raise self._unparsable(path, f"the server {name} is not a valid command or address entry.") from error
        self.logger.debug("Read the server %s of %s.", server.name, path)
        return server

    def _literal(self, value: str) -> str:
        """Remove the references to environment variables of a value.

        Args:
            value (str): The value.

        Returns:
            str: The value without its words and ``=`` parts that are a whole environment reference.
        """
        reference = str(self.app_config.section(self.SECTION, "environment-reference"))
        parts = re.split(r"(\s+|=)", value)
        self.logger.debug("Split a value into %d parts.", len(parts))
        return "".join(part for part in parts if not re.fullmatch(reference, part))

    def _secret(self, value: str) -> bool:
        """Tell whether a value holds what looks like a literal credential.

        Args:
            value (str): The value.

        Returns:
            bool: ``True`` when a secret pattern of the scan matches a value that is no environment reference.
        """
        literal = self._literal(value)
        self.logger.debug("Looked for a credential.")
        return any(pattern.kind == SafetyScanKind.SECRET and pattern.matches(literal) for pattern in self.scan.patterns)

    def _finding(self, server: McpServer, kind: McpFindingKind, subject: str, what: str) -> McpFinding:
        """Build a finding of a server.

        Args:
            server (McpServer): The server.
            kind (McpFindingKind): What it warns about.
            subject (str): What in the entry it is about.
            what (str): The sentence that describes it.

        Returns:
            McpFinding: The finding.
        """
        return McpFinding(server=server.name, path=server.path, kind=kind, subject=subject, what=what)

    def _package(self, args: Sequence[str]) -> Optional[str]:
        """Find the package among the arguments of a runner.

        Args:
            args (Sequence[str]): The arguments after the runner.

        Returns:
            Optional[str]: The package, or ``None`` when it cannot be told apart from the options.
        """
        position = 0
        while position < len(args):
            argument = args[position]
            if argument in self.PACKAGE_OPTIONS and position + 1 < len(args):
                self.logger.debug("Found the package after an option.")
                return args[position + 1]
            option, separator, value = argument.partition("=")
            if option in self.PACKAGE_OPTIONS and separator:
                return value or None
            if not argument.startswith("-"):
                return argument
            position += 1 if argument in self.BOOLEAN_OPTIONS or separator else 2
        self.logger.debug("Found no package among %d arguments.", len(args))
        return None

    def _split(self, url: str) -> Optional[SplitResult]:
        """Split an address.

        Args:
            url (str): The address.

        Returns:
            Optional[SplitResult]: Its parts, or ``None`` when it cannot be split.
        """
        try:
            return urlsplit(url)
        except ValueError:
            self.logger.warning("An address cannot be split.")
            return None

    def _bare(self, package: str) -> str:
        """Remove the version of a package, and the credentials and query of a package given as an address.

        Args:
            package (str): The package argument.

        Returns:
            str: The name of the package.
        """
        if "://" in package:
            parts = self._split(package)
            self.logger.debug("The package is an address.")
            return f"{parts.scheme}://{parts.hostname or ''}{parts.path}" if parts else "address"
        self.logger.debug("Removed the version of a package.")
        return re.sub(self.VERSION_SUFFIX, "", package) or package

    def _unpinned(self, server: McpServer) -> List[McpFinding]:
        """Find the package a runner fetches without an exact version or digest.

        Args:
            server (McpServer): The server.

        Returns:
            List[McpFinding]: At most one finding.
        """
        if server.command is None:
            return []
        words = [PurePosixPath(server.command.replace("\\", "/")).name, *server.args]
        for runner in self._strings("package-runners"):
            size = len(runner.split())
            if words[:size] != runner.split():
                continue
            package = self._package(words[size:])
            if package is not None and (re.fullmatch(self.EXACT_VERSION, package) or self._secret(package)):
                self.logger.debug("The package of %s needs no warning.", server.name)
                return []
            subject = runner if package is None else self._bare(package)
            what = (
                f"The package of {runner} cannot be told apart from its options, so no exact version is seen."
                if package is None
                else f"The package {subject} has no exact version or image digest, so what it runs can change."
            )
            return [self._finding(server, McpFindingKind.UNPINNED_PACKAGE, subject, what)]
        self.logger.debug("%s runs no package runner.", server.name)
        return []

    def _remote(self, server: McpServer) -> List[McpFinding]:
        """Find the host of a remote server, and an address that is not ``https``.

        Args:
            server (McpServer): The server.

        Returns:
            List[McpFinding]: The findings, none for a local server.
        """
        if server.url is None:
            return []
        parts = self._split(server.url)
        schemeless = self._split(f"//{server.url}")
        host = (parts and parts.hostname) or (schemeless and schemeless.hostname) or server.name
        findings = [
            self._finding(server, McpFindingKind.REMOTE_HOST, host, f"The server reaches the remote host {host}.")
        ]
        if parts is None or parts.scheme != "https":
            what = f"The connection to {host} does not use https."
            findings.append(self._finding(server, McpFindingKind.NOT_HTTPS, host, what))
        self.logger.debug("%s is remote.", server.name)
        return findings

    def _credentials(self, server: McpServer) -> List[McpFinding]:
        """Find the literal credentials of the environment, headers and arguments.

        Args:
            server (McpServer): The server.

        Returns:
            List[McpFinding]: One finding per value, named and never quoted.
        """
        values = [(entry.key, entry.value) for entry in [*server.env, *server.headers]]
        values.extend((f"args[{number}]", argument) for number, argument in enumerate(server.args))
        subjects = [name for name, value in values if self._secret(value)]
        self.logger.debug("%s holds %d literal credentials.", server.name, len(subjects))
        return [
            self._finding(
                server,
                McpFindingKind.CREDENTIAL,
                subject,
                f"A literal credential is held by {subject}, where a reference to an environment variable belongs.",
            )
            for subject in dict.fromkeys(subjects)
        ]

    def _warn(self, finding: McpFinding) -> None:
        """Print a finding as one warning line.

        Args:
            finding (McpFinding): The finding.
        """
        options = "no answer accepts it" if finding.refused else "Options: leave the file out (recommended), write it"
        self.console.line(
            LineKind.WARNING,
            f"clarification (mcp) {finding.path}, server {finding.server}: {finding.what} {options}.",
        )
        self.logger.info("Printed a warning about %s of %s.", finding.kind.value, finding.path)

    def _ask(self, finding: McpFinding, digest: str) -> McpAnswerRecord:
        """Ask the person about one finding.

        Args:
            finding (McpFinding): The finding.
            digest (str): The digest of the server entry.

        Returns:
            McpAnswerRecord: The answer, to be recorded.
        """
        self.console.text(f"Clarification (mcp) in {finding.path}, server {finding.server}")
        self.console.text(finding.what)
        for answer, label in self.LABELS.items():
            self.console.text(f"  {answer.value}: {label}")
        options = [answer.value for answer in McpAnswer]
        typed = ChoicePrompt(self.console, self.QUESTION, self.ANSWER_FROM, options).ask()
        self.logger.info("Answered a finding of %s with %s.", finding.path, typed)
        return McpAnswerRecord(
            server=finding.server,
            path=finding.path,
            digest=digest,
            kind=finding.kind,
            subject=finding.subject,
            answer=McpAnswer(typed),
        )

    def _settle(self, root: Path, checked: Sequence[Tuple[McpServer, List[McpFinding]]]) -> List[str]:
        """Ask or warn about each unanswered finding, record the answers and give the paths to leave out.

        Args:
            root (Path): The root of the scope.
            checked (Sequence[Tuple[McpServer, List[McpFinding]]]): Each server with its findings.

        Returns:
            List[str]: The paths of the files with a finding answered ``SKIP`` or left unanswered.
        """
        records = self.answers.read(root)
        interactive = self.console.probe.is_interactive()
        fresh: List[McpAnswerRecord] = []
        left_out: List[str] = []
        for server, findings in checked:
            digest = self.digest(server)
            for finding in findings:
                answer = None if finding.refused else self.answers.answered(records, digest, finding)
                if answer is None and interactive and not finding.refused:
                    fresh.append(self._ask(finding, digest))
                    answer = fresh[-1].answer
                elif answer is None:
                    self._warn(finding)
                if answer != McpAnswer.ACCEPT:
                    left_out.append(finding.path)
        if fresh:
            replaced = {(item.path, item.server, item.kind, item.subject) for item in fresh}
            kept = [item for item in records if (item.path, item.server, item.kind, item.subject) not in replaced]
            self.answers.save(root, [*kept, *fresh])
        self.logger.info("Settled %d servers, %d new answers.", len(checked), len(fresh))
        return left_out

    ############################
    # Publicly Exposed Methods #
    ############################

    def servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]:
        """Read the server entries of a key-managed file.

        Args:
            path (str): The path of the file relative to the root, with ``/``.
            text (str): The text of the file.
            owner (McpServerOwner): Who the entries come from.

        Returns:
            List[McpServer]: The servers sorted by name, none for a file with no servers key.

        Raises:
            SEMcpServerFileUnparsable: If the text cannot be parsed or an entry is no server.
        """
        spec = self.key_files.spec(path)
        if spec is None or spec.servers is None:
            self.logger.debug("%s declares no MCP server.", path)
            return []
        try:
            part = self.key_files.part(spec.path, text.encode(TextFile.ENCODING))
        except (SESettingsFileUnparsable, SEInvalidSettingsPartException, ValidationError) as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise self._unparsable(path, "the file cannot be parsed.") from error
        entries = part.value(spec.servers)
        if entries is None:
            entries = {}
        if not isinstance(entries, dict):
            self.logger.error("The servers of %s are no mapping.", path)
            raise self._unparsable(path, f"{spec.servers} is not a mapping.")
        servers = [self._server(spec.path, name, entries[name], owner) for name in sorted(entries)]
        self.logger.info("Read %d MCP servers of %s.", len(servers), path)
        return servers

    def check(self, server: McpServer) -> List[McpFinding]:
        """Check one server entry.

        Args:
            server (McpServer): The server.

        Returns:
            List[McpFinding]: The findings, sorted by kind then subject, none quoting a value.
        """
        findings = [*self._unpinned(server), *self._remote(server), *self._credentials(server)]
        findings.extend(
            self._finding(server, McpFindingKind.SCAN_PATTERN, pattern.name, f"{pattern.what} ({pattern.name}).")
            for pattern in self.scan.patterns
            if pattern.matches(server.shown)
        )
        if server.fetches_external:
            what = f"The results of the server {server.name} reach agents as untrusted data."
            findings.append(self._finding(server, McpFindingKind.EXTERNAL_CONTENT, server.name, what))
        findings.sort(key=lambda finding: (finding.kind.value, finding.subject))
        self.logger.info("Checked %s of %s: %d findings.", server.name, server.path, len(findings))
        return findings

    def digest(self, server: McpServer) -> str:
        """Compute the digest of a server entry.

        Args:
            server (McpServer): The server.

        Returns:
            str: ``sha256:`` and the SHA-256 of the canonical JSON of its fields.
        """
        canonical = json.dumps(server.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
        self.logger.debug("Digested the server %s.", server.name)
        return TextFile.DIGEST_PREFIX + hashlib.sha256(canonical.encode(TextFile.ENCODING)).hexdigest()

    def tool_list(self, server: McpServer) -> McpToolList:
        """Give the per-server tool list of a server, or what its AI coding tool lacks.

        Args:
            server (McpServer): The server.

        Returns:
            McpToolList: The key and tools of the list, or the sentence that reports the lack.
        """
        if not server.enabled_tools:
            return McpToolList(server=server.name)
        spec = self.key_files.spec(server.path)
        key = spec.tool_list if spec else None
        lack = None
        if key is None:
            lack = (
                f"The AI coding tool of {server.path} has no per-server tool list, "
                f"so every tool of the server {server.name} is enabled."
            )
            self.logger.warning("%s has no per-server tool list.", server.path)
        self.logger.debug("Listed the tools of %s.", server.name)
        return McpToolList(server=server.name, key=key, tools=server.enabled_tools, lack=lack)

    def display(self, server: McpServer) -> None:
        """Print what a server runs, its findings and what its AI coding tool lacks.

        Args:
            server (McpServer): The server.
        """
        self.console.text(f"MCP server {server.name} in {server.path}")
        if self._secret(server.shown):
            self.console.text("Its command or address is withheld, as it holds a literal credential.")
        else:
            self.console.text(server.shown)
        for finding in self.check(server):
            self.console.text(finding.what)
        lack = self.tool_list(server).lack
        if lack:
            self.console.text(lack)
        self.logger.info("Printed the server %s of %s.", server.name, server.path)

    def review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]:
        """Show every server of a batch, ask about its findings and confirm the write.

        Args:
            root (Path): The root of the scope.
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch about to be written.

        Returns:
            List[Tuple[ManagedFile, bytes]]: The batch without the files left out.

        Raises:
            SEMcpServerCredentialRefused: If a server holds a literal credential.
            SEMcpServerFileUnparsable: If a file of the batch cannot be read as servers.
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        servers: List[McpServer] = []
        for managed, data in files:
            text = data.decode(TextFile.ENCODING, errors="replace")
            servers.extend(self.servers(managed.path, text, McpServerOwner.HARNESS))
        if not servers:
            self.logger.debug("No MCP server: the batch is written as it is.")
            return list(files)
        checked = [(server, self.check(server)) for server in servers]
        refused = [finding for _, findings in checked for finding in findings if finding.refused]
        if refused:
            places = ", ".join(f"{item.subject} of the server {item.server} in {item.path}" for item in refused)
            self.logger.error("Refused %d literal credentials.", len(refused))
            raise SEMcpServerCredentialRefused(
                f"A literal credential is held by {places}.",
                "Replace it with a reference to an environment variable, then run the command again.",
            )
        for server in servers:
            self.display(server)
        left_out = set(self._settle(root, checked))
        if self.console.probe.is_interactive():
            confirm = ConfirmPrompt(self.console, self.CONFIRM, self.ANSWER_FROM, default=False).ask()
            if confirm != ConfirmAnswer.YES:
                left_out.update(server.path for server in servers)
        if left_out:
            self.console.line(LineKind.INFORMATION, f"Left out of this write: {', '.join(sorted(left_out))}.")
        self.logger.info("Reviewed %d servers, left out %d files.", len(servers), len(left_out))
        return [item for item in files if item[0].path not in left_out]

    def review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]:
        """Check the team's servers found on disk, without ever writing their files.

        Args:
            root (Path): The root of the scope.
            paths (Sequence[str]): The paths of the files, relative to the root.

        Returns:
            List[McpFinding]: Every finding, answered or not.

        Raises:
            SEMcpServerFileUnparsable: If a file cannot be read as servers.
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        checked: List[Tuple[McpServer, List[McpFinding]]] = []
        for path in paths:
            location = root / path
            if not location.is_file():
                self.logger.debug("%s is not on disk.", path)
                continue
            try:
                text = self.text_file.read(location)
            except SETextFileUnreadable as error:
                self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
                raise self._unparsable(path, "the file cannot be read.") from error
            checked.extend((server, self.check(server)) for server in self.servers(path, text, McpServerOwner.TEAM))
        records = self.answers.read(root) if checked else []
        for server, findings in checked:
            digest = self.digest(server)
            if any(self.answers.answered(records, digest, finding) is None for finding in findings):
                self.display(server)
        if checked:
            self._settle(root, checked)
        self.logger.info("Reviewed %d team servers.", len(checked))
        return [finding for _, findings in checked for finding in findings]
