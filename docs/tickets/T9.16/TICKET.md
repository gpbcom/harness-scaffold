# 🎫 T9.16: Error and retry decorators of `core`

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.16](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): Every new epic starts: the decorators, the agent kinds and the throwaway worktree, among the first tickets of the other new epics
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- `CallGuard`, the generic base class that maps the errors and applies the retry policy once, with `SyncCallGuard` for a function and `AsyncCallGuard` for a coroutine function, built on `ParamSpec` and `TypeVar` in `src/hscaffold/core/call/`, as [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criteria 1 to 3 state.
- The mapping of errors to the target family, with its cause kept and its log at `ERROR`, as [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criteria 4, 5 and 13 state.
- The retries, their waits and their logs, with `asyncio.sleep` in the asynchronous form, as [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criteria 6 to 8 state.
- `RetryPolicy` in `src/hscaffold/model/core/call/` and the section `call-retry` of `conf/app.yaml`, with `agent.default` and `http.default`, as [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criteria 9 to 11 state.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-09: Errors and retries through ParamSpec decorators of `core`](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md): "The engine must map the errors of a call to its error family, and retry the call, through decorators of the `core` layer built on `ParamSpec`"; the ticket delivers its criteria 1 to 11 and 13.
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "decorators built on `ParamSpec`, with a `TypeVar` for the result, in a utility folder of `core`, in a synchronous and an asynchronous form".
- [📜 D36: The source project's runnables, generic base classes and boxed banners in the engine](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): similar logic is written once, in a generic class.
- [📜 D56: The engine's data and templates in one conf folder](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md): the retry policies are data of `conf/app.yaml`.
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets nothing retries as today.
- [📌 REQ-T06-02: Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md): cited by criterion 11 of REQ-T01-09 for today's retry of an agent call.
- [📌 REQ-T06-11: An agent that ends without its result is retried once](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md): "The orchestrator must retry once an agent that ends without its result".
- [📌 REQ-T01-02: harness.yaml validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md): how the refusal of an invalid `call-retry` entry reads.
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): a decorated call never logs a secret.

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `core/call/` holds "the decorators that map errors and retry, their policies in conf/app.yaml (D59)", and `model/` and `tests/` have the same folders as the code.

## 🖥️ Screens touched

- ➖ No screen: the ticket adds decorators, a model and configuration data to the engine, and changes no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0; every field with a good-value and a bad-value test.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** the engine, **when** its `core` layer is read, **then** `core/call/` holds `CallGuard`, which maps the errors and applies the policy once, and `SyncCallGuard` and `AsyncCallGuard` built on it, each in its own entity folder. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
2. **Given** a decorated function or method, **when** mypy checks its callers, **then** it keeps its parameters and its result type, the decorator being generic over `ParamsT` and `ResultT`. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
3. **Given** that nothing but classes sits at module level, **when** a decorator is used, **then** it is an instance of one of those classes, made in a class body or in a method and never at module level. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
4. **Given** a decorated call that raises an error the decorator maps, **when** it fails for good, **then** the call's qualified name and the error's type are logged at `ERROR`, and the target family's error is raised `from` the caught one, with the cause and the action the decorator is given, or else those of the caught error. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
5. **Given** an error already of the target family, a `KeyboardInterrupt`, an `asyncio.CancelledError` or an error the decorator does not map, **when** it is raised, **then** it passes unchanged, the decorator never catching broadly. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
6. **Given** a policy with its attempts, first wait, factor, longest wait and retried error types, **when** a call raises a retried error, **then** it is made again until the attempts are spent, waiting the first wait times the factor raised to the retries already made, never longer than the longest wait, each retry logged at `WARNING` with the attempt, the number of attempts and the wait; an error the policy does not retry is mapped at once. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
7. **Given** a retried error that carries the wait the service asked for (`wait_s`), **when** the call is retried, **then** the wait is that one, never longer than the longest wait. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
8. **Given** the asynchronous form, **when** it waits, **then** it awaits `asyncio.sleep`, another coroutine runs meanwhile, and a cancellation during the wait ends the call at once with no retry; the synchronous form waits with `time.sleep`. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
9. **Given** the section `call-retry` of `conf/app.yaml`, **when** the engine starts, **then** it holds one entry per agent kind (`agent.<kind>`) and per HTTP client (`http.<adapter id>`), with `agent.default` and `http.default` for the ones it does not name, each a `RetryPolicy` whose fields have `<FIELD>_MIN` and `<FIELD>_MAX` bounds and their unit in their name, and an invalid entry is refused with its key named. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), [📌 REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md))
10. **Given** a decorator that names its policy by key, **when** the call is made, **then** the policy is read then, so that a change of the data needs no change of code, and a test may give a `RetryPolicy` instead of a key. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md))
11. **Given** a project that sets nothing, **when** the default policies apply, **then** an HTTP request is sent again only on a rate-limit answer, by default three times after the first, after the wait the service names or one second, never more than 60 seconds; an agent call is made twice at most, again only after an answer it cannot read, an answer its model refuses or an ending without its result, and never after a missing tool or a timeout. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md))
12. **Given** a decorated call, **when** it logs, **then** it logs with lazy arguments and never its arguments, its result, a prompt, an answer or a secret. ([📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))

## 🚫 Out of scope

- The convention rule `async-sleep` of criterion 8 of REQ-T01-09, with its broken fixture and its row of `AGENT.md`, see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).
- The one-off agent call that relies on the decorators, see [T9.19](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The HTTP client of the adapters moved onto `AsyncCallGuard`, and each client's `http.<adapter id>` entry, see [T9.24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The new agent kinds and the `agent-kinds` section of `conf/app.yaml`, see [T9.17](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).

## 🧐 Assumptions

- REQ-T01-09 is "proposed, waiting for the owner's confirmation of its (Proposed) items": the folder `core/call/`, the class names, the default of the mapped errors (every `SEException` not already of the target family), `wait_s`, `RetryPolicy` and `call-retry` are taken as written there.
- The roadmap gives the ticket criterion 8 but its areas hold no `tests/convention/`, and the row of T9.28 takes the `async-sleep` rule: the ticket delivers only the waits of the two forms.
- Criterion 12 of REQ-T01-09 (no hand-written loop or mapping left) is not in the roadmap row: the ticket moves no existing class onto the decorators.
- The specifications do not give the factor of `http.default` or the first wait, factor and longest wait of `agent.default`: the plan takes the values that keep the behaviour of the code of today, and records each one.
- The specifications do not name the error types that `agent.default` and `http.default` retry, nor how a data entry names them: the plan takes the narrowest form that meets criterion 11, on the errors that exist today.
- T9.17 and T9.24 also change `conf/app.yaml`: the start rule decides what runs at once.
