from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.engine.managed.generation.scan.mcp.exception import SEMcpServerCredentialRefused
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.engine.managed.safety.mcp.enums import McpAnswer
from hscaffold.model.engine.managed.safety.mcp.finding.finding import McpFinding
from hscaffold.model.engine.managed.safety.mcp.server.server import McpServer
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanAnswer
from hscaffold.model.engine.managed.safety.scan.finding.finding import SafetyScanFinding
from hscaffold.model.engine.managed.safety.scan.question.question import SafetyScanQuestion
from hscaffold.model.extension.registry.source.content.content import PackContent


class PackScan:
    """The scan of a pack's skills, hooks and MCP servers, shown and asked about before anything is written.

    Attributes:
        HOOK_FILE (ClassVar[str]): The file the findings of hooks are reported under.
        SERVER_FILE (ClassVar[str]): The file the findings of servers are reported under.
        QUESTION (ClassVar[str]): The question asked about each finding.
        ANSWER_FROM (ClassVar[str]): Where the answers come from, as the prompts word it.
        console (TerminalConsole): The console that writes and reads.
        scan (SafetyScan): The scan of the skills and hooks.
        mcp_check (McpServerCheck): The check of the MCP servers.
        logger (Logger): The logger of the scan.

    Notes:
        - **Only an explicit acceptance passes a finding**: ``skip``, ``other`` and a run with no terminal refuse the
          pack (BR-F3-08).
        - **No line's content, env value or secret is logged or shown** (NFR-SEC-02).
        - **A literal credential of a server refuses the pack** before anything is shown (REQ-T08-03).
        - The scan writes no file and records no answer.
    """

    HOOK_FILE: ClassVar[str] = "hooks.yaml"
    SERVER_FILE: ClassVar[str] = "servers.yaml"
    QUESTION: ClassVar[str] = "Accept this finding of the pack?"
    ANSWER_FROM: ClassVar[str] = "a terminal"

    def __init__(
        self,
        console: Optional[TerminalConsole] = None,
        scan: Optional[SafetyScan] = None,
        mcp_check: Optional[McpServerCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the scan of packs.

        Args:
            console (Optional[TerminalConsole]): The console to use, a new one by default.
            scan (Optional[SafetyScan]): The scan of skills and hooks, one on the same console by default.
            mcp_check (Optional[McpServerCheck]): The check of servers, one on the same console and scan by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.console = console if console else TerminalConsole()
        self.scan = scan if scan else SafetyScan(self.console)
        self.mcp_check = mcp_check if mcp_check else McpServerCheck(self.console, self.scan)

    ############################
    # Internal Helpers Methods #
    ############################

    def _skill_text(self, skill: SkillDefinition) -> str:
        """Build the text of a skill's ``SKILL.md``, so that its description is scanned with its body.

        Args:
            skill (SkillDefinition): The skill.

        Returns:
            str: The front matter with the name and description, then the body.
        """
        self.logger.debug("Built the text of the skill %s.", skill.name)
        return f"---\nname: {skill.name}\ndescription: {skill.description}\n---\n{skill.body}"

    def _servers(self, content: PackContent) -> List[Tuple[McpServer, List[McpFinding]]]:
        """Check every server of a pack.

        Args:
            content (PackContent): The content of the pack.

        Returns:
            List[Tuple[McpServer, List[McpFinding]]]: Each server with its findings.

        Raises:
            SEMcpServerCredentialRefused: If a server holds a literal credential.
        """
        checked: List[Tuple[McpServer, List[McpFinding]]] = []
        for entry in content.servers:
            fields = {
                "name": entry.name,
                "path": self.SERVER_FILE,
                "command": entry.command,
                "args": entry.args,
                "env": {name: f"${{{name}}}" for name in entry.env},
                "url": entry.url,
                "enabled_tools": entry.tools,
            }
            server = McpServer.model_validate(fields)
            checked.append((server, self.mcp_check.check(server)))
        refused = [finding for _, findings in checked for finding in findings if finding.refused]
        if refused:
            places = ", ".join(f"{item.subject} of the server {item.server} in {item.path}" for item in refused)
            self.logger.error("Refused %d literal credentials.", len(refused))
            raise SEMcpServerCredentialRefused(
                f"A literal credential is held by {places}.",
                "Replace it with a reference to an environment variable, then run the command again.",
            )
        self.logger.debug("Checked %d servers.", len(checked))
        return checked

    def _answer(self, options: Sequence[str]) -> str:
        """Ask the question about one finding.

        Args:
            options (Sequence[str]): The answers offered.

        Returns:
            str: The answer chosen.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        answer = ChoicePrompt(self.console, self.QUESTION, self.ANSWER_FROM, options).ask()
        self.logger.info("Answered a finding of the pack with %s.", answer)
        return answer

    def _ask_scan(self, finding: SafetyScanFinding) -> bool:
        """Show a finding of a skill or hook and ask about it.

        Args:
            finding (SafetyScanFinding): The finding.

        Returns:
            bool: ``True`` when the person accepts it.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        question = SafetyScanQuestion(finding=finding)
        self.scan.display(question)
        answer = self._answer([option.value for option in question.options])
        if answer == SafetyScanAnswer.OTHER.value:
            TextPrompt(self.console, "Your answer", self.ANSWER_FROM).ask()
            self.console.line(LineKind.INFORMATION, "A typed answer accepts nothing, so the finding is declined.")
        self.logger.debug("Asked about a finding of %s.", finding.location)
        return answer == SafetyScanAnswer.WRITE.value

    def _ask_server(self, finding: McpFinding) -> bool:
        """Show a finding of a server and ask about it.

        Args:
            finding (McpFinding): The finding.

        Returns:
            bool: ``True`` when the person accepts it.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        self.console.text(f"Clarification (mcp) in {finding.path}, server {finding.server}")
        self.console.text(finding.what)
        for answer, label in self.mcp_check.LABELS.items():
            self.console.text(f"  {answer.value}: {label}")
        accepted = self._answer([answer.value for answer in McpAnswer]) == McpAnswer.ACCEPT.value
        self.logger.debug("Asked about a finding of the server %s.", finding.server)
        return accepted

    ############################
    # Publicly Exposed Methods #
    ############################

    def findings(self, content: PackContent) -> List[SafetyScanFinding]:
        """Scan the skills and hooks of a pack for commands, network access and secrets.

        Args:
            content (PackContent): The content of the pack.

        Returns:
            List[SafetyScanFinding]: The findings of the skills, then of the hooks.
        """
        found: List[SafetyScanFinding] = []
        for skill in content.skills:
            found.extend(self.scan.scan(f"skills/{skill.name}/SKILL.md", self._skill_text(skill)))
        for hook in content.hooks:
            found.extend(self.scan.scan(f"{self.HOOK_FILE}#{hook.name}", hook.command))
        self.logger.info("Scanned the skills and hooks of a pack: %d findings.", len(found))
        return found

    def server_findings(self, content: PackContent) -> List[McpFinding]:
        """Check the MCP servers of a pack.

        Args:
            content (PackContent): The content of the pack.

        Returns:
            List[McpFinding]: The findings, server by server.

        Raises:
            SEMcpServerCredentialRefused: If a server holds a literal credential.
        """
        found = [finding for _, findings in self._servers(content) for finding in findings]
        self.logger.info("Checked the servers of a pack: %d findings.", len(found))
        return found

    def review(self, content: PackContent) -> bool:
        """Show every finding of a pack and ask about each one.

        Args:
            content (PackContent): The content of the pack.

        Returns:
            bool: ``True`` when there is no finding or each one is accepted, ``False`` when one is declined or
                there is no terminal to ask, so that nothing is written.

        Raises:
            SEMcpServerCredentialRefused: If a server holds a literal credential.
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        servers = [(server, findings) for server, findings in self._servers(content) if findings]
        scanned = self.findings(content)
        if not scanned and not servers:
            self.logger.debug("No finding: the pack is accepted.")
            return True
        if not self.console.probe.is_interactive():
            for finding in scanned:
                self.scan.display(SafetyScanQuestion(finding=finding))
            for server, _ in servers:
                self.mcp_check.display(server)
            self.console.line(LineKind.WARNING, "Nothing is written: there is no terminal to ask about these findings.")
            self.logger.warning("Refused a pack with findings: there is no terminal to ask.")
            return False
        answers = [self._ask_scan(finding) for finding in scanned]
        for server, findings in servers:
            self.mcp_check.display(server)
            answers.extend(self._ask_server(finding) for finding in findings)
        accepted = all(answers)
        if not accepted:
            self.console.line(LineKind.INFORMATION, "Nothing is written: a finding of the pack is declined.")
        self.logger.info("Reviewed %d findings of a pack, declined %d.", len(answers), answers.count(False))
        return accepted
