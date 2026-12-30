from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AdapterCapability(StrEnum):
    """What an AI tool may offer, and what a lack of it is reported against.

    Attributes:
        INSTRUCTIONS: The instructions file.
        AGENTS: The agents.
        SKILLS: The skills.
        COMMANDS: The commands.
        HOOKS: The hooks.
        PERMISSIONS: The permissions.
        HEADLESS: The headless run.
        TIERS: The model tiers.
        TOOL_LIMITS: The limits on the tools of an agent.
        STRUCTURED_OUTPUT: The structured output.
        REASONING_LEVELS: The levels of reasoning.
        TURN_LIMIT: The limit on the turns of a run.
        SKILL_INVOCATION: The setting that leaves a skill for the person to start.
    """

    INSTRUCTIONS = "instructions"
    AGENTS = "agents"
    SKILLS = "skills"
    COMMANDS = "commands"
    HOOKS = "hooks"
    PERMISSIONS = "permissions"
    HEADLESS = "headless"
    TIERS = "tiers"
    TOOL_LIMITS = "tool-limits"
    STRUCTURED_OUTPUT = "structured-output"
    REASONING_LEVELS = "reasoning-levels"
    TURN_LIMIT = "turn-limit"
    SKILL_INVOCATION = "skill-invocation"


@unique
class FileKind(StrEnum):
    """Kind of file an adapter writes for its AI tool.

    Attributes:
        INSTRUCTIONS: An instructions file.
        AGENT: An agent file.
        SKILL: A skill file.
        COMMAND: A command file.
        HOOK: A hook file.
        PERMISSIONS: A permissions file.
        RULE: A rule file.
        CI: A continuous integration file.
        SKELETON: A skeleton file.
    """

    INSTRUCTIONS = "instructions"
    AGENT = "agent"
    SKILL = "skill"
    COMMAND = "command"
    HOOK = "hook"
    PERMISSIONS = "permissions"
    RULE = "rule"
    CI = "ci"
    SKELETON = "skeleton"
