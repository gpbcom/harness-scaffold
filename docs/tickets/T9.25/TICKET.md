# 🎫 T9.25: The Git host adapters as coroutines

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28), no fixed dates (sprints are ordering groups): The agent classes of adoption, the QA fleet, the specifications, the interview, the tickets and the rules on the one-shot call; the Git hosts as coroutines; the waves' credit share; the desktop capabilities; layered packs and step records
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable, the adapters' methods coroutines

## 🔭 What it delivers

- Version 2 of [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): every operation of a Git host adapter that calls the host or Git is a coroutine, as [📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 7 states, on the adapters of [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations).
- The plain repository and the guard of the engine's own repository await each Git call as a `GitCommand` of `core/git/`, with no thread pool and no event loop of their own, as [📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 7 states.
- Every caller awaits the adapter, with no `asyncio.run` or `asyncio.to_thread` left in the callers, as [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) decides.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-10: Every class that does network input and output, or starts a thread or a process, is a runnable](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md): "every operation that calls the service or Git is a coroutine"; the ticket delivers criteria 7, 8 and 12 for the Git hosts.
- [🔌 I-T03-01: Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): "Version 2 makes every operation that calls the host or Git a coroutine".
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "the methods of the Git host and project-tool adapters become coroutines, so the `asyncio.to_thread` calls and the thread pools go".
- [📜 D65: The first published release is 1.0.0, with every P9 epic](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md): the roadmap row names it: nothing is published before this change is merged.
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): REQ-T01-10 criterion 12 cites it: a project that sets nothing sees the same output, messages and exit codes.

## 🏗️ Technical pages it builds on

- [🏗️ Git host interface](../../technical/interfaces/git-host.md#signatures): the class `GitHostAdapter`, its operations, its guards and its contract tests, whose operations this ticket turns into coroutines.
- [🏗️ GitHub adapter](../../technical/adapters/github.md): one of the adapters that implement the interface.
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md): one of the adapters that implement the interface.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's Git host adapters and their callers, and changes no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the Git host contract tests run on the three systems (Windows, macOS, Linux).
- [🔧 Maintainability](../../specs/05-non-functional/maintainability.md#measure): adapters passing their contract suite: all, on the three systems; exit codes changed: none, as the roadmap row states.

## ☑️ Acceptance criteria

1. **Given** an adapter of a Git host (GitHub, GitLab, Bitbucket or plain Git), **when** it is read, **then** every operation that calls the service or Git is a coroutine, while `describe`, the capability and branch-name checks and the degradations stay synchronous, and it declares interface version 2. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
2. **Given** the callers of the Git host adapters, **when** they use an operation, **then** they await it, and no `asyncio.to_thread`, thread pool or `asyncio.run` is left for it in the Git host adapters or in those callers. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
3. **Given** `PlainRepository` or `OwnRepositoryGuard`, **when** it calls Git, **then** it awaits a `GitCommand` of `core/git/`, with no event loop of its own. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md))
4. **Given** an adapter that declares version 1 of the Git host interface, **when** the registry loads it, **then** it is refused with the versions needed. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
5. **Given** every registered Git host adapter, **when** the contract suite of `tests/contract/git/` runs on Windows, macOS and Linux, **then** it passes: an unsupported operation returns a `Degradation`, a reserved one raises `SEGitHostReservedError` for an agent, and no token appears in an answer, a log line or an error. ([🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
6. **Given** a project that sets nothing, **when** any command runs, **then** its output, its messages and its exit codes are as today, and every existing test passes, but those that call an adapter operation, which now await it. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The project-management adapters as coroutines and the removal of the synchronous path of the HTTP client, see [T9.26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32).
- The convention rules that fail a thread, a thread pool, `asyncio.to_thread` or a network call outside a runnable, see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).
- The HTTP exchange on httpx that the clients send through, delivered by [T9.24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).

## 🧐 Assumptions

- REQ-T01-10 is "proposed, waiting for the owner's confirmation of its (Proposed) items", among them support for version 2 only (criterion 8): it is taken as written.
- The synchronous path of the HTTP client (`asyncio.run` in `extension/adapter/http/client.py`) is shared with the project-management adapters, and the roadmap gives its removal to T9.26: it stays for them, so criterion 7's "none left in `src/hscaffold/extension/`" is met here for the Git hosts only.
- "Callers" means the callers of the Git host adapters, the plain repository and the own-repository guard. An `asyncio.run` or `asyncio.to_thread` that serves something else (files, locks, project tools, agents) stays.
- Some code that uses these classes is outside the row's areas (for example `module/lifecycle/upgrade/`, `uninstall/`, `own/` and `approval/change/` name the guard or the plain repository, and `module/ticket/start/rule/rule.py` calls the team check in a thread): the plan lists any such file it needs, within the start rule.
- Criterion 4 needs the engine to refuse version 1 of this interface only. Where the supported versions are kept is not among the row's areas: the plan lists the file it needs, within the start rule, and leaves the other interfaces' versions as they are.
- The roadmap does not name `docs/technical/interfaces/git-host.md`, whose signatures block is compared with `host.py`: it is taken to be updated with the code.
