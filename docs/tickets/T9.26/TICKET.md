# 🎫 T9.26: The project-management adapters as coroutines

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32), no fixed dates (sprints are ordering groups): The project-management adapters as coroutines, and the promotional screencast once the commands are final
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable, the adapters' methods coroutines

## 🔭 What it delivers

- Version 2 of the project-management adapter interface, every operation that calls the tool a coroutine, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) states under Versioning.
- The project-tool adapters and their callers awaiting the coroutines, with no `asyncio.to_thread`, thread pool or `asyncio.run` left in them, as [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 7 states.
- The bug sink's retry moved onto the asynchronous decorator of `core`, as [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criterion 12 states.
- The synchronous path of the adapters' HTTP client removed, as [D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) makes every request go through the asynchronous exchange and the adapters' methods coroutines.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-10: Every class that does network input and output, or starts a thread or a process, is a runnable, in `src/` and `packaging/`](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md): "every operation that calls the service or Git is a coroutine and the others (`describe`, the capability and branch-name checks, the degradations) stay synchronous"; the ticket delivers criteria 7, 8 and 12 for the project tools.
- [📌 REQ-T01-09: Errors and retries through ParamSpec decorators of `core`](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md): "the HTTP client of the adapters and the bug sink of the project tools", "none holds a retry loop or a `try`/`except` that maps an agent run's error or an HTTP error".
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "the methods of the Git host and project-tool adapters become coroutines".
- [📜 D65](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md): the asynchronous adapters change the interface a third-party adapter implements, and they are merged before 1.0.0, so no published interface breaks.
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets nothing sees today's output, messages and exit codes.

## 🏗️ Technical pages it builds on

- [🔌 I-T04-01: Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): "Version 2 makes every operation that calls the tool a coroutine", and the contract suite in `tests/contract/pm/` runs on every registered adapter.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#tree): the project tools are in `extension/adapter/pm/{github,gitlab,jira,linear,notion,shortcut,trello,none}/`, and `core/http/` holds "HttpExchange, the one runnable that sends an HTTP request, on httpx (D59)".

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's adapters and their callers, and changes no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): network calls without a time limit: 0; silent degradations of an adapter: 0.

## ☑️ Acceptance criteria

1. **Given** an adapter of a project-management tool, **when** it is read, **then** every operation that calls the tool is a coroutine, `describe`, the checks that call nothing and the degradations stay synchronous, and the adapter declares the interface version 2. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md))
2. **Given** a caller of a project-tool operation, **when** it calls it, **then** it awaits it, and no `asyncio.to_thread`, thread pool or `asyncio.run` is left in the project-tool code of `src/hscaffold/extension/` or in those callers. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md))
3. **Given** that no version of the engine was ever published, **when** it is first published, **then** it supports only version 2 of the project-management adapter interface. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D65](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md))
4. **Given** the bug sink of the project tools, **when** it is read, **then** it holds no retry loop and no `try`/`except` that maps an HTTP error: it is decorated by the asynchronous guard, which waits with `asyncio.sleep`. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
5. **Given** a project that sets nothing and a tool that is unreachable or rate limits, **when** the bug sink or an adapter calls it, **then** the call is made as many times and after the waits used today. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
6. **Given** the adapters' HTTP client, **when** it is read, **then** its synchronous path is gone and every request of it runs an `HttpExchange` on its asynchronous path. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
7. **Given** every registered project-tool adapter, **when** the contract suite of `tests/contract/pm/` runs with the coroutines on Windows, macOS and Linux, **then** it passes, and no token appears in an answer, a log line or an error. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md))
8. **Given** a project that sets nothing, **when** any command runs, **then** its output, its messages and its exit codes are as today, and every existing test passes, those that call an adapter operation now awaiting it. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The Git host adapters as coroutines, see [T9.25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- `HttpExchange` itself and the asynchronous path of the HTTP client, see [T9.24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The convention rules of the runnables and of `async-sleep`, with their broken fixtures, see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).

## 🧐 Assumptions

- REQ-T01-09 and REQ-T01-10 are "proposed, waiting for the owner's confirmation of its (Proposed) items": their names and criteria are taken as written there.
- The ticket graph names T9.25 as the only prerequisite: the synchronous path of the HTTP client, which the Git hosts also use, can be removed only once T9.25 is merged.
- The bug sink retries an unreachable or rate-limited tool three times in all, waiting longer each time, while REQ-T01-09 criterion 11 sends an HTTP request again only on a rate limit and names no `call-retry` entry for the sink: today's behaviour is kept (D47), and the plan names the entry or gives the policy.
- The roadmap row's areas hold `module/board/`, `module/qa/bug/sink/`, `module/qa/replay/` and `module/qa/report/`, but project-tool operations also seem to be called from `module/lifecycle/doctor/`, `module/ticket/assignee/` and `module/ticket/start/rule/team/`: REQ-T01-10 criterion 7 says every caller awaits, so the plan lists the files it needs, within the start rule.
- The specifications do not list which operations of I-T04-01 "call the tool" one by one: the plan decides each from what the adapters do today.
