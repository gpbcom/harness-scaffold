# 🎫 T9.28: The rules of the agent calls and the runnables

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S33](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33), no fixed dates (sprints are ordering groups): The convention rules of the agent calls and the runnables, and the README's links with the release steps of promotion
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- The `process-runnable` rule extended to network calls, threads, `to_thread`, `run_in_executor` and `packaging/`, the telemetry worker allowed by name, as [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criteria 1 to 3 state.
- The `agent-run-path` rule, as [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 8 and [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criterion 7 state.
- The `async-sleep` rule, as [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criterion 8 states.
- The broken fixtures of the rules, their helpers and README in `tests/convention/`, and their rows of `AGENT.md`, as [D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-10: Every class that does network input and output, or starts a thread or a process, is a runnable, in `src/` and `packaging/`](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md): "no class may start a thread but the one runnable of telemetry, and a convention test must hold both"; the ticket delivers its criteria 1 to 3.
- [📌 REQ-T06-20: One-off agent calls go through one engine path with a typed answer](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md): "the rule lands once the 14 classes have moved, so that no new copy appears"; the ticket delivers its criterion 8.
- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): a class of `module/` "holds no `TIER` constant and names neither `AgentTier` nor `AgentTool`"; the ticket delivers its criterion 7.
- [📌 REQ-T01-09: Errors and retries through ParamSpec decorators of `core`](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md): "A convention test fails any `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/`"; the ticket delivers that rule of its criterion 8.
- [📌 REQ-T01-06: The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): `AGENT.md` "names every rule a test enforces and each test that enforces it".
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "`AGENT.md` gains the rows of the extended `process-runnable` rule, of the rule on agent runs and of the rule on `time.sleep` in asynchronous code, each with its scanner and its broken fixture".

## 🏗️ Technical pages it builds on

- [🏗️ Coding rules](../../technical/coding-rules.md#the-convention-tests): each rule has a scanner and "a broken fixture that the scanner must fail exactly once, naming the file".
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers that the rules name, `module/` and `engine/` among them, and the place of the tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes convention tests and `AGENT.md`, and no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** a class that calls `urllib.request.urlopen`, `http.client.HTTPConnection` or `HTTPSConnection`, `httpx.AsyncClient` or `httpx.Client`, `asyncio.open_connection`, `asyncio.start_server`, `socket.socket` or `socket.create_connection` and does not subclass `AsyncRunnable`, **when** `tests/convention` runs, **then** it fails, naming the file and the line, and each form has its broken fixture. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md))
2. **Given** `threading.Thread`, `ThreadPoolExecutor`, `ProcessPoolExecutor`, `asyncio.to_thread` or `run_in_executor` in `src/hscaffold/` or `packaging/`, **when** the conventions run, **then** each fails but in the one telemetry runnable, which the rule names, and each form has its broken fixture. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md))
3. **Given** `packaging/`, **when** the conventions run, **then** the rule reads it as it reads `src/hscaffold/`, and a new folder of either is covered with no change to the tests. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📌 REQ-T01-06](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md))
4. **Given** a class of `src/hscaffold/` outside `engine/` that calls `AgentRunFactory`, `AgentRun` or `AgentRequest`, or a file of `src/hscaffold/module/` that names `AgentTier` or `AgentTool`, **when** `tests/convention` runs, **then** the `agent-run-path` rule fails, naming the file and the line, and it has its broken fixture. ([📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md))
5. **Given** a class of `src/hscaffold/module/`, **when** it is read, **then** it holds no `TIER` constant and names neither `AgentTier` nor `AgentTool`, held by the `agent-run-path` rule. ([📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md))
6. **Given** a `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/`, **when** the conventions run, **then** the `async-sleep` rule fails it, and it has its broken fixture. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
7. **Given** the broken fixtures and the development branch, **when** the conventions run, **then** each broken fixture fails its rule exactly once and names the file, and the development branch passes every rule with no breach. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
8. **Given** `AGENT.md`, **when** it is read, **then** it names the extended `process-runnable` rule, the `agent-run-path` rule and the `async-sleep` rule, each with its scanner and its broken fixture. ([📌 REQ-T01-06](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))

## 🚫 Out of scope

- Moving the module classes onto the one-shot call and their own kinds, see [T9.21, T9.22 and T9.23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The project-management adapters as coroutines and the removal of the synchronous path of the HTTP client, see [T9.26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32).
- The other runnables (telemetry, the QA proxy probe and the packaging commands), see [T9.27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).

## 🧐 Assumptions

- REQ-T01-09, REQ-T01-10, REQ-T06-20 and REQ-T06-21 are "proposed, waiting for the owner's confirmation of its (Proposed) items": the rule names `agent-run-path` and `async-sleep` are taken as written there.
- The ticket graph makes T9.26 a prerequisite, and it has no ticket folder yet: the rules land once it is merged.
- The roadmap asks that the development branch pass every rule with no breach, but the ticket's areas hold no file of `src/` or `packaging/`. A text search of the current tree finds calls the rules as worded would refuse, some outside the areas of T9.26 (among them `asyncio.to_thread` in `module/ticket/` and `engine/orchestrator/`, `ThreadPoolExecutor` in `module/ticket/progress/status/`, `urlopen` in `packaging/marketplaces/wheel.py`, in the webhook sink and in the telemetry delivery). The specifications do not say which ticket fixes them or whether any is allowed: the most conservative option is that the rules add no exemption beyond the telemetry runnable, and the plan lists each breach for the person to decide.
- Criterion 2 of REQ-T01-10 allows only the class of criterion 9 to start a thread: the rule names that class as the code has it.
- REQ-T06-21 criterion 7 says the `TIER` constants are held by the rule of REQ-T06-20: the `agent-run-path` rule is taken to fail a `TIER` constant in `module/` too.
