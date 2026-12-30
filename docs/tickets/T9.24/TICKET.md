# 🎫 T9.24: The HTTP exchange runnable, asynchronous on httpx

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27), no fixed dates (sprints are ordering groups): One path for one-off agent calls, the HTTP exchange on httpx, the other runnables, the neutral agent pack, the blocker claims, Git calls and hooks, and no model field a dictionary
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- `HttpExchange`, the one `AsyncRunnable` that sends an HTTP request once, and its factory `HttpExchangeFactory`, in `src/hscaffold/core/http/`, as [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 4 states.
- The transport on `httpx.AsyncClient`, opened in `initialize` and closed in `close`, with httpx added to `pyproject.toml`, as [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 6 states.
- The asynchronous path of the adapters' HTTP client on `AsyncCallGuard`, and the screen links, the probe of a running application, the screen steps and the package index moved onto the exchange, as [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 5 states.
- No hand-written retry loop or HTTP error mapping in the HTTP client, as [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criterion 12 states.
- Each client's retry values written as its `http.<adapter id>` entry of the `call-retry` section of `conf/app.yaml`, as [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criteria 9 and 11 state.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-10: Every class that does network input and output, or starts a thread or a process, is a runnable](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md): "Given an HTTP request, when the engine sends it, then one `AsyncRunnable` sends it once"; the ticket delivers its criteria 4 to 6.
- [📌 REQ-T01-09: Errors and retries through ParamSpec decorators of `core`](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md): "none holds a retry loop or a `try`/`except` that maps an agent run's error or an HTTP error"; the ticket delivers criterion 12 for the HTTP client, and the `http.<adapter id>` entries of criteria 9 and 11.
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "One `HttpExchange` `AsyncRunnable`, built by its factory, sends every HTTP request with httpx's asynchronous client, so that no request blocks the event loop".
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): each client retries as it does today.
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): the exchange never logs or puts in an error the address, a header or the body.

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `core/http/` holds "HttpExchange, the one runnable that sends an HTTP request, on httpx (D59)".

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine, its packaging scripts and its configuration data, and changes no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0; every field with a good-value and a bad-value test.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).
- [🔐 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command: 0.
- [📜 Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure): dependencies of the lock file not on the allow-list: 0, httpx and what it brings included.

## ☑️ Acceptance criteria

1. **Given** an HTTP request, **when** the engine sends it, **then** one `HttpExchange`, built by `HttpExchangeFactory` (a `RunnableFactory[HttpExchange]`) from the method, the address, the headers, the body and the timeout in seconds, sends it once, and after `execute()` its `status`, its headers with lower-case names and its body are read from its attributes. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md))
2. **Given** a local test server, **when** there is no connection, no name resolution, a timeout or a cut answer, **then** the exchange raises `SEHttpUnreachable`, of the family `SEHttpError` of `core`. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md))
3. **Given** a request with a secret in its address, a header or its body, **when** the exchange logs or fails, **then** no log and no error holds the address, a header or the body. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))
4. **Given** the transport of an exchange, **when** it sends, **then** it uses `httpx.AsyncClient`, opened in `initialize` and closed in `close`, and another coroutine runs while it waits for the connection or the answer. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
5. **Given** the HTTP client of the adapters, the link check of the screens, the probe of a running application, the screen steps and the package index of `packaging/`, **when** they send a request, **then** they run an `HttpExchange`. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md))
6. **Given** a rate-limit answer with a `Retry-After`, **when** the asynchronous path of the HTTP client retries it, **then** `AsyncCallGuard` waits with `asyncio.sleep` while another coroutine runs. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
7. **Given** the HTTP client of the adapters, **when** it is read, **then** it holds no retry loop and no `try`/`except` that maps an HTTP error: its asynchronous path is decorated. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
8. **Given** a project that sets nothing, **when** a client's request is answered with a rate limit, **then** it is sent again as many times and after the waits that client uses today, each client's values being its `http.<adapter id>` entry of `call-retry`, and the client still tells which answer is a rate limit and the wait it asks for. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The methods of the Git host adapters as coroutines, see [T9.25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The methods of the project-management adapters as coroutines, see [T9.26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32).
- The telemetry worker, the QA doctor's proxy probe and the commands of the packaging checks, see [T9.27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The extended `process-runnable` rule and the `async-sleep` rule, with their broken fixtures, see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).

## 🧐 Assumptions

- REQ-T01-09 and REQ-T01-10 are "proposed, waiting for the owner's confirmation of its (Proposed) items": the names `HttpExchange`, `HttpExchangeFactory`, `SEHttpUnreachable`, `SEHttpError`, `wait_s` and `call-retry` are taken as written there.
- The roadmap row names only the asynchronous path of the HTTP client, while the Git host and project-tool adapters become coroutines in T9.25 and T9.26: until then their synchronous callers must keep working. The specifications do not say how, nor whether criteria 7 and 8 cover a synchronous path that stays: the plan takes the smallest change that keeps today's behaviour and records it.
- The Git host client and the project tool client of GitLab share the adapter id `gitlab` but wait differently today (`RETRY_WAIT_S` 1 and 2 seconds): the specifications do not say how one `http.gitlab` entry holds both.
- REQ-T01-09 criterion 11 says a request is sent again only on a rate-limit answer, but the Notion adapter's README says it also retries a 5xx: today's behaviour is kept (D47).
- The row's areas hold `extension/adapter/http/client.py` but not the client subclasses of `extension/adapter/git/` and `extension/adapter/pm/`, which set retry values and rate-limit readings today: whether they are edited here is left to the plan, within the start rule.
- The row's areas name neither `uv.lock` nor `tests/packaging/pypi/` nor tests of the screen folders, which adding httpx and moving the callers are likely to change: the plan lists the files it needs.
- T9.16's ticket is done and gave `AsyncCallGuard` and `call-retry`: the ticket graph names it as the only prerequisite. Other tickets also change `conf/app.yaml`: the start rule decides what runs at once.
