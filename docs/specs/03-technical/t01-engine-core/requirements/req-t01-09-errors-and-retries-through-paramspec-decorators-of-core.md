🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-09 Errors and retries through ParamSpec decorators of `core`

# 📌 REQ-T01-09 Errors and retries through ParamSpec decorators of `core`

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must map the errors of a call to its error family, and retry the call, through decorators of the `core`
layer built on `ParamSpec`, in a synchronous and an asynchronous form, with the retry policy read from
`conf/app.yaml`, so that no class writes its own `try`/`except` mapping or its own retry loop around an agent call or
an HTTP request.

## 💭 Why

[D59](../../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): the 14 classes that ask an agent
once each catch the run's errors their own way, three of them retry in a loop written by hand, and the HTTP client of the
adapters retries in a loop of its own that waits with `time.sleep`, which blocks the thread. `AGENT.md` asks for similar
logic to be written once, in a generic class (`TypeVar`, `TypeVarTuple` or `ParamSpec`,
[D36](../../../06-decisions/technical/d36-runnables-and-generic-base-classes.md)), and for data to live in
`conf/app.yaml` rather than in Python ([D56](../../../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).

## ☑️ Acceptance criteria

1. Given the engine, when its `core` layer is read, then a utility feature folder of one singular word (Proposed:
   `src/hscaffold/core/call/`) holds a generic base class that maps the errors and applies the policy once (Proposed:
   `CallGuard`), and two classes built on it, each in its own entity folder: one that decorates a function (Proposed:
   `SyncCallGuard`) and one that decorates a coroutine function (Proposed: `AsyncCallGuard`).
2. Given a decorated function or method, when mypy checks its callers, then it keeps its parameters and its result type:
   each decorator is generic over a `ParamSpec` and a `TypeVar` of the result, declared at module level as the
   `module-level-code` rule allows (`ParamsT`, `ResultT`).
3. Given that nothing but classes sits at module level, when a decorator is used, then it is an instance of one of those
   classes, made in a class body or in a method and never at module level (for example
   `@AsyncCallGuard(SEDrawingAgentFailedError, policy="agent.screen-drawer")` above a method).
4. Given a decorated call that raises one of the errors the decorator maps (Proposed default: every `SEException` that is
   not already of the target family), when it fails for good, then the decorator logs at `ERROR` the call's qualified
   name and the error's type, then raises the target family's error `from error`, with the cause and the action the
   decorator is given, or else those of the caught error.
5. Given an error already of the target family, a `KeyboardInterrupt`, an `asyncio.CancelledError`, or any error the
   decorator does not map, when it is raised, then it passes unchanged: the decorator never catches broadly.
6. Given a policy with its number of attempts, its first wait, its factor and its longest wait, and the error types it
   retries, when a call raises a retried error, then the call is made again until the attempts are spent, waiting the
   first wait times the factor raised to the number of retries already made, never longer than the longest wait, and
   each retry is logged at `WARNING` with the attempt, the number of attempts and the wait. An error the policy does not
   retry is mapped at once.
7. Given a retried error that carries the wait the service asked for (Proposed: a `wait_s` attribute, as a `Retry-After`
   header gives it), when the call is retried, then the wait is that one, never longer than the longest wait.
8. Given the asynchronous form, when it waits, then it awaits `asyncio.sleep`, and a cancellation during the wait ends
   the call at once with no retry. The synchronous form waits with `time.sleep`. A convention test fails any
   `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/` (Proposed rule `async-sleep`), with its broken
   fixture.
9. Given the policies, when the engine starts, then they are the section `call-retry` of `conf/app.yaml` (Proposed), one
   entry per agent kind (`agent.<kind>`) and per HTTP client (`http.<adapter id>`), with `agent.default` and
   `http.default` for the ones it does not name; each entry is a Pydantic model (Proposed: `RetryPolicy`, in
   `model/core/call/`) whose fields have their bounds as `<FIELD>_MIN` and `<FIELD>_MAX` and their unit in their name
   (`wait-s`, `wait-s-max`); an invalid entry is refused with its key named ([REQ-T01-02](req-t01-02-harness-yaml-validated-with-clear-errors.md)
   says how a refusal reads).
10. Given a decorator that names its policy by key, when the call is made, then the policy is read then, so that a change
    of the data needs no change of code; a test may give a `RetryPolicy` instead of a key.
11. Given a project that sets nothing, when the engine runs, then it retries as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)):
    an HTTP request is sent again only on an answer its client reads as a rate limit, as many times and after the
    waits its client uses today (by default three times after the first, after the wait the service names or one
    second, never more than 60 seconds; each client's own values, such as Trello's two retries after two seconds,
    become its `http.<adapter id>` entry), and the client still tells which answer is a rate limit and the wait it
    asks for; an agent call is made twice at most, again only after an
    answer it cannot read, an answer its model refuses or an ending without its result
    ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md),
    [REQ-T06-11](../../../03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)),
    and never after a missing tool or a timeout.
12. Given the 14 classes that ask an agent once, the HTTP client of the adapters and the bug sink of the project tools,
    when they are read, then none holds a retry loop or a `try`/`except` that maps an agent run's error or an HTTP error:
    each is decorated, or relies on the decorated one-off call
    ([REQ-T06-20](../../../03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
13. Given a decorated call, when it logs, then it logs with lazy arguments and never its arguments, its result, a prompt,
    an answer or a secret ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📊 Measure

Retry loops and hand-written error mappings around an agent call or an HTTP request left in `src/hscaffold/`: 0.
`time.sleep` calls inside an `async def`: 0. Retries made beyond a policy's attempts in the tests: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T1 Engine core](../README.md), [T3 Git host adapters](../../../03-technical/t03-git-host-adapters/README.md),
[T4 Project-management adapters](../../../03-technical/t04-project-management-adapters/README.md),
[T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md), and through them every functional capability that
asks an agent or calls a service.

## 🧪 Tests

`tests/core/call/` decorates stand-in functions and coroutine functions that fail a set number of times: the mapping
keeps the cause, an unmapped error and a cancellation pass, the waits follow the policy and an asked wait, the
asynchronous form lets another coroutine run while it waits, and mypy keeps the signatures. The section of
`conf/app.yaml` is loaded with an invalid entry. The `async-sleep` rule has its broken fixture in `tests/convention/`.
On Windows, macOS and Linux (P9, the epic of the agent calls).

## ❓ Open questions

None.

---

⬅️ [REQ-T01-08 Telemetry, opt-in and off by default](req-t01-08-telemetry-opt-in-and-off-by-default.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-10 Every class that does network input and output, or starts a thread or a process, is a runnable, in `src/` and `packaging/`](req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)
