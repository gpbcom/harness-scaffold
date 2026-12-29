🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-10 Every class that does network input and output, or starts a thread or a process, is a runnable, in `src/` and `packaging/`

# 📌 REQ-T01-10 Every class that does network input and output, or starts a thread or a process, is a runnable, in `src/` and `packaging/`

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every class of `src/hscaffold/` and `packaging/` that opens a network connection, sends a request, listens on a socket
or starts a process must be an `AsyncRunnable` built by its factory, one instance per run, no class may start a thread
but the one runnable of telemetry, and a convention test must hold both.

## 💭 Why

[D59](../../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and
[D36](../../../06-decisions/technical/d36-runnables-and-generic-base-classes.md): a class that runs something has the
lifecycle of a runnable, so that it is initialised, run and closed the same way and built only by its factory. The
`process-runnable` rule of `AGENT.md` looks only for processes, and reads only `src/hscaffold/` and `tests/`. So the HTTP
client of the adapters, the screens' link check and the package index call the network outside a runnable, the QA
doctor opens a connection itself, the tool environment and the marketplace check start a process, three classes start a
thread or a thread pool to run a runnable in an event loop of its own, and nine classes move blocking calls to a thread
with `asyncio.to_thread`. The HTTP client waits between two retries with `time.sleep`, which blocks the thread.

## ☑️ Acceptance criteria

1. Given a class that calls `urllib.request.urlopen`, `http.client.HTTPConnection` or `HTTPSConnection`,
   `httpx.AsyncClient` or `httpx.Client`, `asyncio.open_connection`, `asyncio.start_server`, `socket.socket` or `socket.create_connection`, when
   `tests/convention` runs, then it fails, naming the file and the line, unless the class subclasses `AsyncRunnable`, as
   a process start does today; each form has its broken fixture.
2. Given `threading.Thread`, `concurrent.futures.ThreadPoolExecutor` or `ProcessPoolExecutor`, `asyncio.to_thread` or
   `run_in_executor` anywhere in `src/hscaffold/` or `packaging/`, when the conventions run, then each fails, but in the
   one class of criterion 9, which the rule names; each form has its broken fixture.
3. Given `packaging/`, when the conventions run, then the rule reads it as it reads `src/hscaffold/`, and a new folder of
   either is covered with no change to the tests ([REQ-T01-06](req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
4. Given an HTTP request, when the engine sends it, then one `AsyncRunnable` sends it once (Proposed: `HttpExchange`, in
   `src/hscaffold/core/http/`), built by its factory (`HttpExchangeFactory`, a `RunnableFactory[HttpExchange]`), from
   the method, the address, the headers, the body and the timeout in seconds given to the factory; after `execute()` its
   `status`, its headers with lower-case names and its body are read from its attributes. No connection, no name
   resolution, a timeout or a cut answer raise one error (Proposed: `SEHttpUnreachable`, of a family `SEHttpError` of
   `core`). It never logs or puts in an error the address, a header or the body
   ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
5. Given the HTTP client of the adapters, and through it the clients of GitHub, GitLab and Bitbucket and of GitHub
   Projects, GitLab, Jira, Linear, Notion, Shortcut and Trello, the link check of the screens (`ScreenLinks`), the probe
   of `RunningApplication` and the package index of `packaging/` (`PackageIndex`), when they send a request, then they
   run an `HttpExchange`, and the HTTP client's retry is the asynchronous decorator of
   [REQ-T01-09](req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), so that it waits by
   `asyncio.sleep`.
6. Given the transport of an exchange, when it sends, then it uses the asynchronous client of httpx
   (`httpx.AsyncClient`, a new dependency under the BSD 3-Clause licence, [httpx](https://www.python-httpx.org/)),
   opened in the exchange's `initialize` and closed in its `close`, so that the request never blocks the event loop:
   other coroutines run while it waits for the connection, the answer or a wait between two attempts (decided by the
   owner on 2026-12-29).
7. Given an adapter of a Git host ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
   or of a project-management tool ([I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)),
   when it is read, then every operation that calls the service or Git is a coroutine and the others (`describe`, the
   capability and branch-name checks, the degradations) stay synchronous; the adapter declares the interface version 2;
   every caller awaits it; no `asyncio.to_thread`, thread pool or `asyncio.run` is left in `src/hscaffold/extension/`
   or in those callers; and `PlainRepository` and `OwnRepositoryGuard` await each Git call as a `GitCommand` of
   `core/git/`, with no event loop of their own.
8. Given that no version of the engine was ever published, when it is first published, then it supports only version 2
   of those two interfaces (Proposed): the rule of [I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
   that the engine also supports the version before the current one applies from that release on.
9. Given telemetry, when a command ends, then the delivery of its events does not hold it: one runnable (Proposed:
   `TelemetryWorker`), built by its factory, owns the one daemon thread that runs `TelemetryDelivery`, and it is the only
   class the rule allows to start a thread ([REQ-T01-08](req-t01-08-telemetry-opt-in-and-off-by-default.md)).
10. Given the QA doctor, when it checks that the egress proxy lets a host through, then the `CONNECT` is sent by an
    `AsyncRunnable` built by its factory (Proposed: `ProxyProbe`), and `QaDoctor` only runs it.
11. Given the tool environment and the marketplace check of `packaging/` (`ToolEnvironment`, `PluginCheck`), when they
    run a program, then it is started by a runnable built by its factory (Proposed: the `FixedCommand` of
    [REQ-T06-03](../../../03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)
    where its options fit, else a runnable of their own).
12. Given a project that sets nothing, when any command runs, then its output, its messages and its exit codes are as
    today, and every existing test passes, but those that call an adapter operation, which now await it
    ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Breaches of the extended rule on the main branch: 0. Threads started outside telemetry's runnable: 0. Event loops
started inside an adapter: 0. Blocking HTTP calls left in an exchange: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T1 Engine core](../README.md), [T3 Git host adapters](../../../03-technical/t03-git-host-adapters/README.md),
[T4 Project-management adapters](../../../03-technical/t04-project-management-adapters/README.md),
[T10 Distribution](../../../03-technical/t10-distribution/README.md),
[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md),
[F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md),
[F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md).

## 🧪 Tests

The broken fixtures of the extended rule in `tests/convention/`, one per form. `tests/core/http/` sends exchanges to a
local test server (no mock): an answer, a timeout, a refused connection and a cut answer; a slow answer lets another
coroutine run while the exchange waits; a rate-limit answer with a `Retry-After` makes the client wait while another
coroutine runs. The contract tests of every Git host and project-tool adapter run against their stand-in servers with
the coroutines. On Windows, macOS and Linux (P9, the epic of the agent calls).

## ❓ Open questions

None.

---

⬅️ [REQ-T01-09 Errors and retries through ParamSpec decorators of `core`](req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-11 The pack index and pack licences](req-t01-11-the-pack-index-and-pack-licences.md)
