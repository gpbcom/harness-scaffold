# 🎫 T9.30: The desktop capabilities of the adapters and the notification sink

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28), no fixed dates (sprints are ordering groups): every agent call on one path, the Git hosts as coroutines, the desktop capabilities among them
- **Epic:** [E9.5 Claude Desktop and ChatGPT Desktop](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the desktop capabilities, the notification sink, the read-only MCP server, one plugin bundle with its setup skill, and the open pull requests babysat on a schedule

## 🔭 What it delivers

- The five desktop capabilities of the AI tool adapters, `plugin-bundle`, `mcp-client`, `notify`, `scheduled-run` and `conversation`, and their profile, each adapter implementing each one or listing it as lacking with what replaces it, as [REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md) states.
- A conversation per ticket, or its lack, the reports naming the ticket and its next skill, as [REQ-T05-14](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md) states.
- The notification sink `orchestrator.notify`, with its `command` and `webhook` sinks, as [REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md) states.
- The `notify` hook, `hscaffold hook notify`, which forwards a tool's notification event to the sinks, as [REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-13: The desktop capabilities of the adapters, each lack reported](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md): "The interface of the AI coding tool adapters must gain five capabilities [...] and each adapter must implement each one or list it as lacking, with what replaces it".
- [📌 REQ-T05-14: A conversation per ticket in the desktop apps](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md): "where it does not, the adapter must list the lack `conversation`, and the engine must keep every ticket reachable by its ID from any conversation instead".
- [📌 REQ-T06-25: The notification sink](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md): "The engine must tell the person, once, through the sinks set in `orchestrator.notify` [...], each moment that needs them".
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): the way each of the five lacks is reported, "as for every other capability".
- [📜 D60: Claude Desktop and ChatGPT Desktop](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md): "What each app lacks is reported [...], with what replaces it, and the person is told when a moment needs them".
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): the webhook's address "is never in `harness.yaml`, a log or an error" (REQ-T06-25 criterion 2).
- [📌 REQ-T08-08: Scheduled runs take no person-only action and comments are untrusted data](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md): a notification "holds no comment text" (REQ-T06-25 criterion 3).
- [📌 REQ-T13-04: Personal settings are never written into the project](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md): the engine writes no `notify` line into a configuration of the person (REQ-T06-25 criterion 8).
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): with no `orchestrator.notify` key, nothing changes.

## 🏗️ Technical pages it builds on

- [🔌 I-T05-01: AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): `desktop_profile()` (Proposed) returns the `DesktopProfile`, "The default lacks all five".
- [📌 REQ-T13-01: One catalogue of hooks run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md): each hook is "run as `hscaffold hook <name>`" and wired by each adapter to its tool's event, which the `notify` hook follows.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layout of the engine's, the model's and the tests' folders.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.

## 🖥️ Screens touched

- [🖥️ S-F3-02: Doctor report](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)
- [🖥️ S-F5-01: Progress report](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.
- [🔒 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command, 0.

## ☑️ Acceptance criteria

1. **Given** `AdapterCapability`, **when** it is read, **then** it holds `plugin-bundle`, `mcp-client`, `notify`, `scheduled-run` and `conversation` beside its twelve existing values. ([REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md))
2. **Given** a registered adapter, **when** the contract suite runs, **then** it passes, and for an adapter that neither implements nor lacks one of the five capabilities it fails, naming the adapter and the capability. ([REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md))
3. **Given** an adapter, **when** it is asked for its desktop profile, **then** it returns, for each capability it has, the plugin manifest's layout, the MCP file and its key, the tool event mapped to `hscaffold hook notify`, the scheduler's name and the steps of its form, or the commands that name and resume a conversation, and an adapter that gives no profile lacks all five. ([REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), [I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
4. **Given** the Claude Code adapter, **when** its capabilities are read, **then** it has `plugin-bundle`, `mcp-client` and `notify` (the `Notification` event), and lacks `scheduled-run` and `conversation`, each with its replacement. ([REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), [REQ-T05-14](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md))
5. **Given** the Codex adapter, **when** its capabilities are read, **then** it has `plugin-bundle` and `mcp-client`, and lacks `notify`, `scheduled-run` and `conversation`, each with its replacement. ([REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md))
6. **Given** the Gemini CLI, Cursor, Antigravity CLI, open agent and common-layer adapters, **when** their capabilities are read, **then** each lacks all five, each lack with its replacement (the command skills, the progress report, a round called by hand). ([REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md))
7. **Given** a fact the vendor's pages do not state, and the `conversation` lack of Claude Code and Codex, **when** the lacks are read, **then** each says "not documented" and nothing is assumed. ([REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), [REQ-T05-14](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md))
8. **Given** an adapter that lists one of the five lacks, **when** `hscaffold doctor` runs, **then** the report prints it with its replacement. ([REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), [S-F3-02](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md))
9. **Given** the lack `conversation`, **when** a ticket's moment is reported (a progress report or a notification), **then** it names the ticket's ID, its pull request's address when it has one, and the skill to call with the ID, and for Claude Code with a pull request also `claude --from-pr <number>`. ([REQ-T05-14](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md), [S-F5-01](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md))
10. **Given** an adapter that lacks `conversation`, **when** any command runs, **then** the engine creates no session or thread for it. ([REQ-T05-14](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
11. **Given** a `command` sink in `orchestrator.notify.sinks`, **when** a moment of its events happens (a plan or a fix plan to approve, code or a fix to review, a run failed, deadlocked, capped or stopped, a pull request whose checks fail), **then** the program runs once with the notification as one JSON argument, the engine waits at most 10 seconds for it, and its exit code is logged. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md))
12. **Given** a `webhook` sink, **when** a moment happens, **then** the notification is posted as JSON to the address the keyring holds, which is never in `harness.yaml`, a log or an error. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))
13. **Given** a notification, **when** it is built, **then** it holds an id, the event, the project, the ticket and the pull request when there is one, an address, a summary written by the engine and a time, and no comment text, title body, code or secret. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md))
14. **Given** a moment already notified, **when** a run sees it again, **then** no second notification is sent, each id being recorded beside the journal. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md))
15. **Given** a sink that fails or times out, **when** it is called, **then** the failure is logged at `WARNING`, the run goes on unchanged, and the notification is tried once more at the next moment, then dropped with a log line. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md))
16. **Given** no `orchestrator.notify` key, **when** any run happens, **then** no program is started and no network call is made, shown by a test that fails on one. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
17. **Given** an AI coding tool whose adapter maps a notification event (`Notification` for Claude Code), **when** the tool fires it, **then** `hscaffold hook notify` forwards it to the sinks as the event `tool-needs-input`. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md))
18. **Given** Codex, **when** the harness is installed, **then** the engine writes no `notify` line into any configuration of the person, and `hscaffold doctor` prints the line the person may add to their own `~/.codex/config.toml`. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T13-04](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md))
19. **Given** Windows, macOS and Linux, **when** the contract tests and the sink tests run with a stand-in program and a stand-in server, **then** they pass on each, each moment being received once. ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md))

## 🚫 Out of scope

- The pull request watch, the babysitting table, the reported comments sent to the sink and the lacks printed at the start of a babysitting round, see [T9.32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The comment fixer, whose moments are a fix plan, a fix to review and a fix pushed, see [T9.33](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31).
- The plugin bundle for both desktop apps and the setup skill, see [T9.36](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The skills of the apps' scheduled tasks and `board-schedule`, see [T9.37](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- The read-only MCP server, see [T9.35](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).

## 🧐 Assumptions

- REQ-T05-13, REQ-T05-14 and REQ-T06-25 are proposed, and D60's details are "(Proposed)": the capability names, `desktop_profile()`, the key `orchestrator.notify`, the sink kinds, the event names, `hscaffold hook notify`, the 10 second limit and `.git/hscaffold/notify/sent.json` are taken as written.
- The hook catalogue of REQ-T13-01 does not list `notify`, although REQ-T06-25 adds it. The ticket adds it to the catalogue and changes no other hook. Whether the count of local hooks in REQ-T13-01 criterion 1 changes is not stated.
- The reports naming the ticket and its next skill need the progress report's module, and wiring the `Notification` event may need the Claude Code settings template. The roadmap row's paths name neither. The plan lists any file it changes outside those paths.
- The specifications do not say which module sends each moment of criterion 11. The moments of the babysitting and of the fixer are left to T9.32 and T9.33, whose features do not exist yet.
- REQ-T05-14 criterion 4 (naming and archiving conversations) applies to no adapter today, since none has a documented route. The ticket builds the profile's place for it and keeps no `conversations.json`; criterion 6 waits for a vendor's route.
- The specifications do not name the next skill for each moment. The plan takes the existing command skills, and the person approves it.
- Q14 (which Google and Cursor tools the adapters keep) is open and bears on criterion 6: the existing adapters are kept and each lacks all five.
- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the requirements and the pages they cite.
