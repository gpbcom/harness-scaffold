from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class HookKind(StrEnum):
    """Kind of moment a hook runs at.

    Attributes:
        AFTER_WRITE: After a file is written.
        AGENT_STOP: When an agent stops.
        BEFORE_SHELL: Before a shell command runs.
        BEFORE_TOOL: Before any tool runs.
        BEFORE_WRITE: Before a file is written.
        NOTIFICATION: When the tool sends a notification.
        SESSION_START: When a session starts.
    """

    AFTER_WRITE = "after-write"
    AGENT_STOP = "agent-stop"
    BEFORE_SHELL = "before-shell"
    BEFORE_TOOL = "before-tool"
    BEFORE_WRITE = "before-write"
    NOTIFICATION = "notification"
    SESSION_START = "session-start"


@unique
class HookMode(StrEnum):
    """Mode a hook runs in.

    Attributes:
        CI: Runs in the continuous integration.
        LOCAL: Runs on a person's machine.
    """

    CI = "ci"
    LOCAL = "local"


@unique
class HookName(StrEnum):
    """Name of a hook of the contract.

    Attributes:
        CHECK_TOUCHED: Checks the files an agent touched, when it stops.
        FORMAT_EDITED: Formats each file an agent edited.
        GUARD_CONFIRM: Guards an agent's --yes on a command of hscaffold.
        GUARD_GIT: Guards the git commands of a shell.
        GUARD_OWNERSHIP: Guards the files a task owns.
        GUARD_ROLE: Guards the tools a role may use.
        NOTIFY: Forwards a notification event of the tool to the sinks.
        SYNC_BRANCHES: Syncs the branches when a session starts.
    """

    CHECK_TOUCHED = "check-touched"
    FORMAT_EDITED = "format-edited"
    GUARD_CONFIRM = "guard-confirm"
    GUARD_GIT = "guard-git"
    GUARD_OWNERSHIP = "guard-ownership"
    GUARD_ROLE = "guard-role"
    NOTIFY = "notify"
    SYNC_BRANCHES = "sync-branches"


@unique
class HookVerdict(StrEnum):
    """Verdict the engine gives a hook event.

    Attributes:
        ALLOW: Nothing to say, the tool goes on.
        REFUSE: The tool is sent back with the messages.
        REPORT: The messages are shown and the tool goes on.
    """

    ALLOW = "allow"
    REFUSE = "refuse"
    REPORT = "report"
