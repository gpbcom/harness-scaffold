from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PackKind(StrEnum):
    """Kind of content a pack installed from a Git repository holds.

    Attributes:
        AGENT: A pack of agent definitions.
        CATALOGUE: A pack of catalogues.
        COMPANY: A company configuration that harness.yaml extends.
        HOOK: A pack of hooks.
        LANGUAGE: A pack of language data.
        MCP_SERVER: A pack of MCP servers.
        RULE: A pack of rules.
        SKILL: A pack of skills.
        WORKFLOW: A pack of workflows.
    """

    AGENT = "agent"
    CATALOGUE = "catalogue"
    COMPANY = "company"
    HOOK = "hook"
    LANGUAGE = "language"
    MCP_SERVER = "mcp-server"
    RULE = "rule"
    SKILL = "skill"
    WORKFLOW = "workflow"
