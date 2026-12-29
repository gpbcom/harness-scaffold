🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-25 The notification sink

# 📌 REQ-T06-25 The notification sink

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must tell the person, once, through the sinks set in `orchestrator.notify` (Proposed), each moment that needs them: a plan or a fix plan to approve, code or a fix to review, a run failed, deadlocked, capped or stopped, a pull request whose checks fail, comments reported by the babysitting, a fix pushed. With no sink set, nothing is sent and today's behaviour is unchanged.

## 💭 Why

A scheduled babysitting round runs while nobody watches ([UC-F6-08](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)), and a round that waits at the person's gate is useless if the person does not know ([UC-F6-09](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md)). The engine knows these moments: the states of [REQ-T06-13](req-t06-13-the-progress-report-tells-every-agent-state-apart.md) and the gates of the ticket flow. The tools differ in how they notify: the Claude desktop app notifies when a session finishes and its `Notification` hook fires on a few events of a session ([hooks](https://code.claude.com/docs/en/hooks.md)), and Codex's `notify` runs a program on `agent-turn-complete` but is ignored in a project's `.codex/config.toml` ([advanced configuration](https://learn.chatgpt.com/docs/config-file/config-advanced)). A sink of the engine's own is the same everywhere.

## ☑️ Acceptance criteria

1. Given `orchestrator.notify.sinks` holds a `command` sink (Proposed: `{kind: command, command: [notify-send, "{summary}"], events: [...]}`), when a moment of its events happens, then the program runs once with the notification as one JSON argument, the engine waits at most 10 seconds for it (Proposed), and its exit code is logged.
2. Given a `webhook` sink (Proposed: `{kind: webhook, url-key: <keyring entry>, events: [...]}`), when a moment happens, then the notification is posted as JSON to the address the keyring holds; the address, which may carry a secret, is never in `harness.yaml`, a log or an error ([REQ-T08-03](../../t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
3. Given a notification, when it is built, then it holds an id, the event, the project, the ticket and the pull request when there is one, an address, a summary written by the engine and a time; it holds no comment text, no title body, no code and no secret ([REQ-T08-08](../../t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
4. Given the same moment met again (a round that still waits at the same gate), when a run sees it, then no second notification is sent: each id is sent once, recorded beside the journal (Proposed: `.git/hscaffold/notify/sent.json`).
5. Given a sink that fails or times out, when it is called, then the failure is logged at `WARNING`, the run or round goes on unchanged, and the notification is tried once more at the next moment, then dropped with a log line.
6. Given no `orchestrator.notify` key, when any run or round happens, then no program is started and no network call is made, shown by a test that fails on one ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
7. Given an AI coding tool whose adapter maps its own notification event to the engine's hook catalogue ([REQ-T13-01](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md); `Notification` for Claude Code), when the tool fires it, then `hscaffold hook notify` (Proposed) forwards it to the sinks as an event `tool-needs-input`; a tool without such an event lists the lack `notify` ([REQ-T05-13](../../t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).
8. Given Codex, when the harness is installed, then the engine writes no `notify` line into any configuration of the person; `hscaffold doctor` prints the line the person may add to their own `~/.codex/config.toml` to call `hscaffold hook notify` ([REQ-T13-04](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)).

## 📊 Measure

Moments that need the person and are notified, with a sink set: 100 % of the test corpus. Notifications sent twice for one moment: 0. Network calls with no sink set: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [T5 AI coding tool adapters](../../t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

A stand-in program records its arguments, and a local stand-in server records the posted bodies; each moment of a sample run and round is sent once, with the fields of criterion 3 and none of the forbidden ones. A failing stand-in leaves the run unchanged. With no key, a test that fails on any network call passes. On Windows, macOS and Linux.

## ❓ Open questions

None. The key names, the sink kinds and the event names are Proposed.

---

⬅️ [REQ-T06-24 The read-only `hscaffold` MCP server](req-t06-24-the-read-only-hscaffold-mcp-server.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-26 Layered packs that extend another, with a three-way merge](req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)
