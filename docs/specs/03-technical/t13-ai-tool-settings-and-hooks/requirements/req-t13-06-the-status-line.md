🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-06 The status line

# 📌 REQ-T13-06 The status line

**Status:** ✅ specified

## 🗣️ Statement

Where the tool has a status line in its project settings, the adapter must set it to `hscaffold status-line`, for each supported tool and not Claude Code alone, which shows the branch, the tickets running and the board's counts, read from the engine's local state, never from the network.

## 💭 Why

The person watches several tickets at once ([UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)). The source project's status line shows the branch and the board, so the state is seen without a command. Read from the network, it would slow every prompt.

## ☑️ Acceptance criteria

1. Given a project with two tickets running, when the status line is drawn, then it shows the branch, the two tickets and the board's counts.
2. Given no network, when the status line is drawn, then it shows the same, from the local state.
3. Given colours or icons off, when it is drawn, then it uses the plain fallbacks ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).
4. Given a tool with no status line in its project settings, when the harness is installed, then the lack is reported and the same line reaches the person another way: where the tool has the setting only in the person's own settings, `hscaffold doctor` prints the one line to add there; where it has none, each progress report of a run starts with the line ([REQ-T05-16](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md), [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 📊 Measure

Time to draw the status line: under 200 ms in 95 % of the runs.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md).

## 🧪 Tests

The status line drawn on a fixture state, with the network cut, colours on and off; the time measured on the three systems.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-05 Settings of the agents in CI](req-t13-05-settings-of-the-agents-in-ci.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-07 Settings and hooks are checked](req-t13-07-settings-and-hooks-are-checked.md)
