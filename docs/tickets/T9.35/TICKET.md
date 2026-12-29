# 🎫 T9.35: The read-only `hscaffold` MCP server

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.35](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, the MCP server and the plugin bundle among them
- **Epic:** [E9.5 Claude Desktop and ChatGPT Desktop](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the desktop capabilities, the notification sink, the read-only MCP server, one plugin bundle with its setup skill, and the open pull requests babysat on a schedule

## 🔭 What it delivers

- An MCP server, `hscaffold mcp serve` (Proposed name), that the AI coding tool starts as a child process and speaks to over its standard input and output, with no network port, as [REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md) states.
- A catalogue of tools in `conf/app.yaml` (Proposed key `mcp.tools`), each with its input schema, output model and description: the board, ticket status, progress report and doctor tools, as the [roadmap row](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) states.
- Tools that only read and call existing modules, the server being an `AsyncRunnable` built by its factory, in `module/mcp/` behind `command/mcp/`, as [REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md) states.
- The optional extra `harness-scaffold[mcp]`, without which the server stops with one message, as [REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md) states.
- A contract test in `tests/contract/mcp/`, as [REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-24: The read-only `hscaffold` MCP server](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md): "an MCP server [...] whose every tool only reads: it must change no file, call no writing operation of an adapter, and offer no action reserved to a person".
- [📜 D60: Claude Desktop and ChatGPT Desktop](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md): "A read-only MCP server [...]: no tool writes, and no person-only action is ever a tool".
- [📌 REQ-T01-10: Every class that does network input and output, or starts a thread or a process, is a runnable](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md): the rule behind the server being an `AsyncRunnable` (REQ-T06-24 criterion 8).
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): no answer of a tool holds a credential or a token (REQ-T06-24 criterion 5).
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): the reason the server holds no tool that writes or approves.
- [📌 REQ-T08-08: Scheduled runs take no person-only action and comments are untrusted data](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md): text from outside the engine is returned in a field marked untrusted (REQ-T06-24 criterion 5).
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that does not use the server sees no change (REQ-T06-24 criterion 9).
- [📜 D54: The engine's code in layers and one class per entity or action](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md): the layout of `command/mcp/` and `module/mcp/`.

## 🏗️ Technical pages it builds on

- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): "one command class per command", its streams and its exit codes, which `mcp serve` follows.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): "`command/` holds no logic: each command class calls a module", and `model/` and `tests/` mirror the code.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a server that speaks over standard input and output, and changes no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.
- [🔒 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command, 0; actions reserved to a person that an agent credential can take, 0.

## ☑️ Acceptance criteria

1. **Given** `hscaffold mcp serve` started in a project, **when** a client lists its tools, **then** it gets the catalogue of `conf/app.yaml`, each tool with its input schema, output model and description, among them `board-show`, `ticket-status`, `progress-report` and `doctor` (Proposed names), each calling the module that the command of the same name calls. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md))
2. **Given** a sample project with stand-in Git host and project-management tool, **when** every tool of the catalogue is called, **then** `git status` shows no change, no file under the project or `.git/hscaffold/` changes, and the stand-ins receive no writing call. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md))
3. **Given** the catalogue, **when** it is read, **then** it holds no tool that approves, pushes, merges, releases, claims, moves a card, starts a run or a babysitting round, posts a comment or sets a credential. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md), [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md))
4. **Given** a copy of the catalogue with a writing tool added, **when** the contract test runs, **then** it fails and names that entry. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md))
5. **Given** a tool's answer that holds text from outside the engine (a pull request's title, a person's name), **when** it is returned, **then** that text is in a field marked untrusted, and the answer holds no credential, token or comment body. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md), [REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))
6. **Given** the running server, **when** it serves a client, **then** it opens no network port, speaks over the standard input and output of its process only, logs to the standard error, and ends when its input closes. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md))
7. **Given** the MCP library is not installed, **when** `hscaffold mcp serve` starts, **then** it exits non-zero with one message that names the extra and how to install it, and `hscaffold doctor` reports the lack. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md))
8. **Given** the server, **when** it is built, **then** it is an `AsyncRunnable` built by its factory, in `module/mcp/` behind `command/mcp/`, and each tool calls an existing module and holds no logic of its own. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md), [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [D54](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md))
9. **Given** a project that does not use the server, **when** it upgrades, **then** nothing changes, the server being declared only by the plugin bundle. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
10. **Given** Windows, macOS and Linux, **when** the contract test drives the server with a stand-in client over its standard input and output, **then** it passes on each. ([REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md))

## 🚫 Out of scope

- The `pull-request-watch` tool and the watch it reads (REQ-T06-24 criterion 4), see [T9.32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The plugin bundle that declares the server, and the setup skill, see [T9.36](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The desktop capabilities of the adapters and the notification sink, see [T9.30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).

## 🧐 Assumptions

- REQ-T06-24 is proposed: the command `hscaffold mcp serve`, the key `mcp.tools`, the tool names, the extra `harness-scaffold[mcp]` and the layout are Proposed. The ticket takes them as written.
- The roadmap row names four tools (board, ticket status, progress report, doctor) and REQ-T06-24 names five. The `pull-request-watch` tool is left to T9.32, whose row delivers it, so criterion 4 of the requirement is not accepted here.
- No command is named `board-show`: the tool is read as calling the module of `hscaffold board` with no argument, and `ticket-status` and `progress-report` the modules behind `hscaffold ticket status` and its watch. The specifications do not settle this mapping.
- I-T01-01 lists no `mcp` command, and its contract test fails on an undocumented command of `--help`. The ticket adds `mcp serve` to that page, the smallest change that keeps the test passing.
- Criterion 7 needs `hscaffold doctor` to report the missing library, but the roadmap row's paths name neither `module/lifecycle/doctor/` nor the registration of the command in the command line application. The plan lists any file it changes outside those paths.
- The specifications name no MCP library and no version of it. The plan proposes one, and the person approves it.
- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the requirement and the pages it cites.
