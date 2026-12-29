<p align="center">
  <h1 align="center">🛡️ <code>call/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The call guards</b> wrap one function or one coroutine: they <b>map</b> the errors it raises to one engine error,
  and <b>retry</b> it under a <b>named policy</b> read from <code>app.yaml</code>, with a wait between the attempts.
  The one-off agent calls and the web requests of the engine are to go through them, so that <b>a failure is reported the
  same way everywhere</b>.
</p>

> [!NOTE]
> **Status:** T9.16 writes the two guards, `SyncCallGuard` for a function and `AsyncCallGuard` for a coroutine, the reader of
> the `call-retry` section, `RetryPolicyFile`, and the errors of the folder. The existing classes are not yet moved onto the
> guards: T9.19 and T9.24 do it, and T9.28 adds the `async-sleep` rule that keeps a coroutine from blocking on `time.sleep`.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder is the one place where a call that may fail is retried. A caller decorates the function, and the guard decides
what a failure means: which error is raised for good, how many attempts are made, and how long each wait lasts. The
one-off agent calls and the web requests of the engine are moved onto it by T9.19 and T9.24, and it reads its policies from the
`call-retry` section of [`conf/app.yaml`](../../conf/app.yaml), through [`RetryPolicyFile`](policy/file.py).

The folder sits in the `hscaffold` package of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md),
in the `core` layer: it imports the models of [`model/core/call/`](../../model/core/call/README.md) and the root exception of
[`core/exception/`](../exception/), and nothing above it. It delivers the following specifications:

| Delivers | Specification |
| --- | --- |
| A failure of a call is mapped to one engine error, and retried under its policy | [REQ-T01-09](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) |
| One path for every one-off agent call, guarded in the same way | [D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) |
| The defaults keep today's behaviour | [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |
| The policies are data in the one configuration file | [D56](../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) |
| A guard never logs a credential, an argument or a result | [REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |

## 💼 Business logic

- **A failure is reported in one way.** A call that fails for good raises the error of its family, with its cause and its
  action, so that a person reads the same kind of message whichever call failed
  ([REQ-T01-09](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).
- **A temporary failure is tried again, a permanent one is not.** Only the errors that a policy names in its `retried` list
  are retried, such as a rate limit of a Git host, so that an invalid request fails at once.
- **The waits are bounded.** A policy never waits longer than its `wait-s-max`, even when the error asks for more, so that a
  run cannot stall for an hour on one call.
- **The policy is read when the call is made.** A change to `call-retry` in `app.yaml` applies to the next call, without a
  restart of the engine.
- **Nothing sensitive is logged.** The guards log the name of a function, the attempt and the type of an error, never the
  arguments, the result or the message of the error ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    caller[Decorated function] -->|call| guard[SyncCallGuard or AsyncCallGuard]
    guard -->|policy key| reader[RetryPolicyFile]
    reader -->|section call-retry| app[(conf/app.yaml)]
    guard -->|attempt| caller
    caller -->|error| decide{retried and attempts left?}
    decide -->|yes, wait| guard
    decide -->|no| target[target error, from the caught one]
```

1. **The policy is resolved.** Before the first attempt, the guard gives its [`RetryPolicy`](../../model/core/call/policy/policy.py):
   the one it was made with, one attempt when it has none, or the entry of its key read by [`RetryPolicyFile`](policy/file.py),
   which falls back to the family default (`agent.default` or `http.default`) for a key with no entry of its own.
2. **The attempts run.** The function is called. A success returns its result, and the loop ends.
3. **A failure is decided.** The error is retried when the attempts are not used up and the policy names its class or one
   of its parents in `retried`. The wait is `wait-s` multiplied by `factor` for each retry already made, or the wait the error
   asks for in its `wait_s` attribute, and never more than `wait-s-max`. The decision is made in
   [`CallGuard`](guard/guard.py).
4. **The wait is taken.** [`SyncCallGuard`](guard/blocking/guard.py) waits with `time.sleep`, which blocks the calling thread.
   [`AsyncCallGuard`](guard/coroutine/guard.py) waits with `asyncio.sleep`, so the other coroutines run meanwhile. A
   cancellation during an attempt or a wait ends the call at once.
5. **A failure for good is mapped.** When the attempts are used up or the error is not retried, an error of the `mapped`
   types becomes the `target` error, with the `cause` and the `action` given to the guard or those of the caught error. An
   error of the target family, or one that is not mapped, passes on unchanged ([`CallGuard`](guard/guard.py)).

### The two entity folders of the guard

The guard has two forms, each in its own folder of the entity `guard`:

| Folder | Class | Decorates | Waits with |
| --- | --- | --- | --- |
| [`guard/blocking/`](guard/blocking/guard.py) | `SyncCallGuard` | a function or a method that is not a coroutine | `time.sleep` |
| [`guard/coroutine/`](guard/coroutine/guard.py) | `AsyncCallGuard` | a coroutine function or method | `asyncio.sleep` |

Both extend `CallGuard` in [`guard/guard.py`](guard/guard.py), which holds the logic they share: the resolution of the
policy, the decision to retry and the mapping of the failure.

### The reader of the policies

[`RetryPolicyFile`](policy/file.py) reads the `call-retry` section of [`app.yaml`](../../conf/app.yaml) through
`AppConfigFile`, validates it into a [`RetryPolicyCatalog`](../../model/core/call/catalog/catalog.py), and gives the policy of a
key. The section is read at each call that names a key, so a change to the file applies to the next call. A section that is
missing, unreadable or invalid raises `SECallPolicyInvalid`, and it is raised at the first attempt, before the function runs.

The two entries every catalogue holds are `agent.default`, for the one-off agent calls, and `http.default`, for the web
requests. Their values are in [`conf/`](../../conf/README.md#the-call-retry-section).

### The errors

The errors of the folder are in [`exception/call_errors.py`](exception/call_errors.py), under one family:

| Error | Raised when |
| --- | --- |
| `SECallError` | The base class of every error of the call guards. A guard raises its `target` error, which is of its family, when a call fails for good |
| `SECallPolicyInvalid` | The `call-retry` section is missing, unreadable or invalid, or a key names no policy |

The errors of the policies themselves are in [`model/core/call/`](../../model/core/call/README.md), where each field is checked.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
src/hscaffold/core/call/
├── __init__.py              # The package of the call guards
├── exception/               # The SECallError family: the errors of the guards
│   └── call_errors.py       # SECallError and SECallPolicyInvalid
├── guard/                   # The call guards
│   ├── guard.py             # CallGuard, the logic both guards share
│   ├── blocking/            # SyncCallGuard, for a function that is not a coroutine
│   │   └── guard.py         # SyncCallGuard, which waits with time.sleep
│   └── coroutine/           # AsyncCallGuard, for a coroutine
│       └── guard.py         # AsyncCallGuard, which waits with asyncio.sleep
└── policy/                  # The reader of the policies
    └── file.py              # RetryPolicyFile, the reader of the call-retry section
```

## 🚀 Usage

A guard decorates a method as it decorates a function. The first argument of the guarded method is still ``self``:

```python
from hscaffold.core.call.exception import SECallError
from hscaffold.core.call.guard.blocking.guard import SyncCallGuard


class Client:
    @SyncCallGuard(SECallError, policy="http.default", cause="The request failed.", action="Try again later.")
    def fetch(self, url: str) -> str: ...
```

A coroutine method takes the same arguments, with `AsyncCallGuard` from [`guard/coroutine/`](guard/coroutine/guard.py):

```python
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard


class Agent:
    @AsyncCallGuard(SECallError, policy="agent.default")
    async def run(self, prompt: str) -> str: ...
```

Without a `policy`, the call is made once, and its failure is mapped as above.

## ✅ Testing

```bash
uv run pytest tests/core/call -n 2
```

The tests are in [`tests/core/call/`](../../../../tests/core/call/): one file for the errors, one for the reader of the policies,
and one folder for the guard, with its blocking and coroutine forms.

## 📖 Related documentation

- [`model/core/call/`, the retry policy and its catalogue](../../model/core/call/README.md).
- [`conf/`, the configuration folder with the `call-retry` section](../../conf/README.md).
- [`core/config/`, the reader of `app.yaml`](../config/README.md).
- [REQ-T01-09, the errors and retries through the ParamSpec decorators of core](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md).
- [D59, one path for every one-off agent call](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).
- [D36, runnables and generic base classes](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
