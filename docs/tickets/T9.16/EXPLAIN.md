# 🎫 T9.16: Error and retry decorators of `core`

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A developer can decorate a function or a coroutine function so that the errors it raises become one engine error family, with the cause kept, and so that chosen errors are tried again after a bounded wait.
- The decorated function keeps its parameters and result type for mypy.
- The retry policies are data: the engine ships one default for agent calls and one for web requests, and a project's changes to them are read at the next call.
- No log written by a guard holds an argument, a result or the message of an error.
- No existing class uses the guards yet: T9.19 and T9.24 move the callers onto them.

## 🏗️ How it works

```mermaid
sequenceDiagram
    participant C as Caller
    participant G as SyncCallGuard or AsyncCallGuard
    participant P as RetryPolicyFile
    participant F as Decorated function
    C->>G: call
    G->>P: policy(key)
    P-->>G: RetryPolicy
    loop until success or failure for good
        G->>F: attempt
        F-->>G: result or error
        G->>G: retry and wait, or map the error
    end
    G-->>C: result, or the raised error
```

1. **A guard is made, and reads nothing:** it stores the target family, the policy or its key, the optional cause and action, the mapped types and the reader of the policies, in [`src/hscaffold/core/call/guard/guard.py:31-58`](../../../src/hscaffold/core/call/guard/guard.py#L31-L58). Both forms repeat this constructor to keep their own logger, in [`src/hscaffold/core/call/guard/blocking/guard.py:29-51`](../../../src/hscaffold/core/call/guard/blocking/guard.py#L29-L51) and [`src/hscaffold/core/call/guard/coroutine/guard.py:36-58`](../../../src/hscaffold/core/call/guard/coroutine/guard.py#L36-L58).
2. **The guard wraps the function:** `functools.wraps` keeps its names, in [`src/hscaffold/core/call/guard/blocking/guard.py:67`](../../../src/hscaffold/core/call/guard/blocking/guard.py#L67) for a function and [`src/hscaffold/core/call/guard/coroutine/guard.py:77`](../../../src/hscaffold/core/call/guard/coroutine/guard.py#L77) for a coroutine function.
3. **The policy is resolved once per call, before the first attempt:** a key is read through the reader, a `RetryPolicy` is used as given, and no policy means one attempt, in [`src/hscaffold/core/call/guard/guard.py:64-77`](../../../src/hscaffold/core/call/guard/guard.py#L64-L77).
4. **The file is read:** a new `AppConfigFile` gives the `call-retry` section, which is validated into a catalogue, in [`src/hscaffold/core/call/policy/file.py:53-66`](../../../src/hscaffold/core/call/policy/file.py#L53-L66). Any refusal becomes `SECallPolicyInvalid`, so the function is not called.
5. **The catalogue is validated:** each key must be `agent.<name>` or `http.<name>` and each entry a valid policy, in [`src/hscaffold/model/core/call/catalog/catalog.py:57-82`](../../../src/hscaffold/model/core/call/catalog/catalog.py#L57-L82). Both family defaults must be present, in [`src/hscaffold/model/core/call/catalog/catalog.py:94-100`](../../../src/hscaffold/model/core/call/catalog/catalog.py#L94-L100).
6. **A key with no entry takes its family's default,** in [`src/hscaffold/model/core/call/catalog/catalog.py:118-124`](../../../src/hscaffold/model/core/call/catalog/catalog.py#L118-L124). The shipped entries are in [`src/hscaffold/conf/app.yaml:8367-8380`](../../../src/hscaffold/conf/app.yaml#L8367-L8380).
7. **An attempt runs:** only an `Exception` is caught, so `KeyboardInterrupt`, `SystemExit` and `asyncio.CancelledError` pass through, in [`src/hscaffold/core/call/guard/blocking/guard.py:86-93`](../../../src/hscaffold/core/call/guard/blocking/guard.py#L86-L93) and [`src/hscaffold/core/call/guard/coroutine/guard.py:95-102`](../../../src/hscaffold/core/call/guard/coroutine/guard.py#L95-L102).
8. **The retry is decided:** there must be an attempt left and the policy must retry the error, in [`src/hscaffold/core/call/guard/guard.py:91-105`](../../../src/hscaffold/core/call/guard/guard.py#L91-L105). An error is retried when the name of its class, or of a base class, is listed, in [`src/hscaffold/model/core/call/policy/policy.py:233`](../../../src/hscaffold/model/core/call/policy/policy.py#L233).
9. **The wait is computed:** the `wait_s` the error carries, else the first wait times the factor raised to the retries already made, both capped at the longest wait, in [`src/hscaffold/model/core/call/policy/policy.py:245-247`](../../../src/hscaffold/model/core/call/policy/policy.py#L245-L247). No error class of the engine sets `wait_s` yet.
10. **The guard waits:** with `time.sleep` in [`src/hscaffold/core/call/guard/blocking/guard.py:94`](../../../src/hscaffold/core/call/guard/blocking/guard.py#L94), or with `await asyncio.sleep` in [`src/hscaffold/core/call/guard/coroutine/guard.py:103`](../../../src/hscaffold/core/call/guard/coroutine/guard.py#L103), so other coroutines run and a cancellation ends the call.
11. **A failure for good is raised:** an error of the target family, or one that is not mapped, is raised unchanged. Any other becomes the target error, raised from the caught one, with the guard's cause and action or else those of the caught error, in [`src/hscaffold/core/call/guard/guard.py:118-124`](../../../src/hscaffold/core/call/guard/guard.py#L118-L124).

A policy itself is a frozen model with bounded fields, in [`src/hscaffold/model/core/call/policy/policy.py:46-75`](../../../src/hscaffold/model/core/call/policy/policy.py#L46-L75), and refuses a first wait above the longest one, in [`src/hscaffold/model/core/call/policy/policy.py:203-218`](../../../src/hscaffold/model/core/call/policy/policy.py#L203-L218).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [122](../../../src/hscaffold/conf/README.md#L122), [179-191](../../../src/hscaffold/conf/README.md#L179) | +14 | −0 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [8459-8473](../../../src/hscaffold/conf/app.yaml#L8459) | +15 | −0 |
| [`src/hscaffold/core/call/README.md`](../../../src/hscaffold/core/call/README.md) | Added | [1-195](../../../src/hscaffold/core/call/README.md#L1) | +195 | −0 |
| [`src/hscaffold/core/call/__init__.py`](../../../src/hscaffold/core/call/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/call/exception/__init__.py`](../../../src/hscaffold/core/call/exception/__init__.py) | Added | [1-8](../../../src/hscaffold/core/call/exception/__init__.py#L1) | +8 | −0 |
| [`src/hscaffold/core/call/exception/call_errors.py`](../../../src/hscaffold/core/call/exception/call_errors.py) | Added | [1-12](../../../src/hscaffold/core/call/exception/call_errors.py#L1) | +12 | −0 |
| [`src/hscaffold/core/call/guard/__init__.py`](../../../src/hscaffold/core/call/guard/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/call/guard/blocking/__init__.py`](../../../src/hscaffold/core/call/guard/blocking/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/call/guard/blocking/guard.py`](../../../src/hscaffold/core/call/guard/blocking/guard.py) | Added | [1-98](../../../src/hscaffold/core/call/guard/blocking/guard.py#L1) | +98 | −0 |
| [`src/hscaffold/core/call/guard/coroutine/__init__.py`](../../../src/hscaffold/core/call/guard/coroutine/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/call/guard/coroutine/guard.py`](../../../src/hscaffold/core/call/guard/coroutine/guard.py) | Added | [1-106](../../../src/hscaffold/core/call/guard/coroutine/guard.py#L1) | +106 | −0 |
| [`src/hscaffold/core/call/guard/guard.py`](../../../src/hscaffold/core/call/guard/guard.py) | Added | [1-124](../../../src/hscaffold/core/call/guard/guard.py#L1) | +124 | −0 |
| [`src/hscaffold/core/call/policy/__init__.py`](../../../src/hscaffold/core/call/policy/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/call/policy/file.py`](../../../src/hscaffold/core/call/policy/file.py) | Added | [1-86](../../../src/hscaffold/core/call/policy/file.py#L1) | +86 | −0 |
| [`src/hscaffold/model/core/call/README.md`](../../../src/hscaffold/model/core/call/README.md) | Added | [1-167](../../../src/hscaffold/model/core/call/README.md#L1) | +167 | −0 |
| [`src/hscaffold/model/core/call/__init__.py`](../../../src/hscaffold/model/core/call/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/call/catalog/__init__.py`](../../../src/hscaffold/model/core/call/catalog/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/call/catalog/catalog.py`](../../../src/hscaffold/model/core/call/catalog/catalog.py) | Added | [1-124](../../../src/hscaffold/model/core/call/catalog/catalog.py#L1) | +124 | −0 |
| [`src/hscaffold/model/core/call/catalog/exception/__init__.py`](../../../src/hscaffold/model/core/call/catalog/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/core/call/catalog/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/core/call/catalog/exception/retry_policy_catalog_exceptions.py`](../../../src/hscaffold/model/core/call/catalog/exception/retry_policy_catalog_exceptions.py) | Added | [1-24](../../../src/hscaffold/model/core/call/catalog/exception/retry_policy_catalog_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/model/core/call/policy/__init__.py`](../../../src/hscaffold/model/core/call/policy/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/call/policy/exception/__init__.py`](../../../src/hscaffold/model/core/call/policy/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/core/call/policy/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/core/call/policy/exception/retry_policy_exceptions.py`](../../../src/hscaffold/model/core/call/policy/exception/retry_policy_exceptions.py) | Added | [1-32](../../../src/hscaffold/model/core/call/policy/exception/retry_policy_exceptions.py#L1) | +32 | −0 |
| [`src/hscaffold/model/core/call/policy/policy.py`](../../../src/hscaffold/model/core/call/policy/policy.py) | Added | [1-247](../../../src/hscaffold/model/core/call/policy/policy.py#L1) | +247 | −0 |
| [`tests/core/call/exception/test_call_errors.py`](../../../tests/core/call/exception/test_call_errors.py) | Added | [1-36](../../../tests/core/call/exception/test_call_errors.py#L1) | +36 | −0 |
| [`tests/core/call/guard/blocking/test_guard.py`](../../../tests/core/call/guard/blocking/test_guard.py) | Added | [1-248](../../../tests/core/call/guard/blocking/test_guard.py#L1) | +248 | −0 |
| [`tests/core/call/guard/coroutine/test_guard.py`](../../../tests/core/call/guard/coroutine/test_guard.py) | Added | [1-252](../../../tests/core/call/guard/coroutine/test_guard.py#L1) | +252 | −0 |
| [`tests/core/call/guard/test_guard.py`](../../../tests/core/call/guard/test_guard.py) | Added | [1-182](../../../tests/core/call/guard/test_guard.py#L1) | +182 | −0 |
| [`tests/core/call/policy/test_file.py`](../../../tests/core/call/policy/test_file.py) | Added | [1-98](../../../tests/core/call/policy/test_file.py#L1) | +98 | −0 |
| [`tests/model/core/call/catalog/test_catalog.py`](../../../tests/model/core/call/catalog/test_catalog.py) | Added | [1-150](../../../tests/model/core/call/catalog/test_catalog.py#L1) | +150 | −0 |
| [`tests/model/core/call/policy/test_policy.py`](../../../tests/model/core/call/policy/test_policy.py) | Added | [1-210](../../../tests/model/core/call/policy/test_policy.py#L1) | +210 | −0 |
| **31 files** | | | **+2466** | **−0** |
<!-- /changes -->

- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), lines [`8367-8380`](../../../src/hscaffold/conf/app.yaml#L8367-L8380): the new `call-retry` section. `agent.default` makes two calls with no wait, on an unreadable answer only. `http.default` makes four calls one second apart, at most 60 seconds, on the two rate-limit errors.
- [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md): the section's row on line [`122`](../../../src/hscaffold/conf/README.md#L122) and its subsection on lines [`152-167`](../../../src/hscaffold/conf/README.md#L152-L167).
- [`src/hscaffold/core/call/guard/guard.py`](../../../src/hscaffold/core/call/guard/guard.py): `CallGuard`, the shared resolution, retry decision and error mapping, lines [`64-124`](../../../src/hscaffold/core/call/guard/guard.py#L64-L124). It has no `__call__`.
- [`src/hscaffold/core/call/guard/blocking/guard.py`](../../../src/hscaffold/core/call/guard/blocking/guard.py) and [`src/hscaffold/core/call/guard/coroutine/guard.py`](../../../src/hscaffold/core/call/guard/coroutine/guard.py): `SyncCallGuard` and `AsyncCallGuard`, generic over `ParamsT` and `ResultT`, which differ only in their loop and their wait.
- [`src/hscaffold/core/call/policy/file.py`](../../../src/hscaffold/core/call/policy/file.py): `RetryPolicyFile`, the reader of the section, lines [`44-86`](../../../src/hscaffold/core/call/policy/file.py#L44-L86).
- [`src/hscaffold/core/call/exception/call_errors.py`](../../../src/hscaffold/core/call/exception/call_errors.py), lines [`7-12`](../../../src/hscaffold/core/call/exception/call_errors.py#L7-L12): `SECallError` and `SECallPolicyInvalid`, re-exported by [`src/hscaffold/core/call/exception/__init__.py`](../../../src/hscaffold/core/call/exception/__init__.py).
- [`src/hscaffold/model/core/call/policy/policy.py`](../../../src/hscaffold/model/core/call/policy/policy.py) and [`src/hscaffold/model/core/call/policy/exception/retry_policy_exceptions.py`](../../../src/hscaffold/model/core/call/policy/exception/retry_policy_exceptions.py): the `RetryPolicy` model, its validators on lines [`77-218`](../../../src/hscaffold/model/core/call/policy/policy.py#L77-L218) and its exceptions.
- [`src/hscaffold/model/core/call/catalog/catalog.py`](../../../src/hscaffold/model/core/call/catalog/catalog.py) and [`src/hscaffold/model/core/call/catalog/exception/retry_policy_catalog_exceptions.py`](../../../src/hscaffold/model/core/call/catalog/exception/retry_policy_catalog_exceptions.py): the `RetryPolicyCatalog` model of the whole section and its exceptions.
- [`src/hscaffold/core/call/README.md`](../../../src/hscaffold/core/call/README.md) and [`src/hscaffold/model/core/call/README.md`](../../../src/hscaffold/model/core/call/README.md): the READMEs of the two new folders. The other `__init__.py` files of the table only mark the new packages.
- [`tests/core/call/guard/test_guard.py`](../../../tests/core/call/guard/test_guard.py), [`tests/core/call/guard/blocking/test_guard.py`](../../../tests/core/call/guard/blocking/test_guard.py) and [`tests/core/call/guard/coroutine/test_guard.py`](../../../tests/core/call/guard/coroutine/test_guard.py): the guards, including a mypy run on lines [`53-91`](../../../tests/core/call/guard/test_guard.py#L53-L91) of the first.
- [`tests/core/call/exception/test_call_errors.py`](../../../tests/core/call/exception/test_call_errors.py), [`tests/core/call/policy/test_file.py`](../../../tests/core/call/policy/test_file.py), [`tests/model/core/call/policy/test_policy.py`](../../../tests/model/core/call/policy/test_policy.py) and [`tests/model/core/call/catalog/test_catalog.py`](../../../tests/model/core/call/catalog/test_catalog.py): the errors, the reader with the shipped defaults, and the two models.

## 🧪 How to test it

The tests of the guards, the reader and the errors, then of the two models, from the repository root:

```bash
uv run pytest tests/core/call -n 2
uv run pytest tests/model/core/call -n 2
```

The types, the lint and the repository's conventions:

```bash
uv run mypy src tests --exclude '^tests/(harness|ci)/'
uv run ruff check src/hscaffold/core/call src/hscaffold/model/core/call tests/core/call tests/model/core/call
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

The checks ran on the ticket's own changes merged onto `origin/develop`.

- [Verdict](tests-evidences/verdict.json): passed.
- [Onto develop](tests-evidences/onto-develop.txt): merged onto `a5425cb77f91`.
- [pytest](tests-evidences/pytest.txt): 47494 passed, 59 skipped, 72 xfailed, 2 warnings.
- [mypy](tests-evidences/mypy.txt): no issues found in 7521 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): passed.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Planner facts](tests-evidences/planner-facts.md): the facts the plan was built on.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/core/README.md`](../../../src/hscaffold/core/README.md) and [`src/hscaffold/model/README.md`](../../../src/hscaffold/model/README.md) | Owner: K13. The folder table and structure tree of the first do not list the new call/ folder (K09 reported this). The table of model/core/ folders in the second does not list model/core/call/ either. Add a row for each, linking [`src/hscaffold/core/call/README.md`](../../../src/hscaffold/core/call/README.md) and [`src/hscaffold/model/core/call/README.md`](../../../src/hscaffold/model/core/call/README.md). Neither README makes a false claim, so this does not hold the merge. |
| [`docs/tickets/T9.16/PLAN.md`](PLAN.md) | Owner: K07. The approved interface spells the field `Field(default=0.0, alias="wait-s-max", ...)`. The code uses validation_alias plus serialization_alias so that mypy accepts `RetryPolicy(max_wait_s=...)`. Recorded in [IMPLEMENTATION.md](IMPLEMENTATION.md#d4) so that a later ticket does not go back to alias=. Field name, type, default and file key are all as pinned. |
| [`src/hscaffold/core/call/guard/guard.py`](../../../src/hscaffold/core/call/guard/guard.py) | Owner: K10. `_raise_failure` logs at ERROR when it passes an error on unchanged, as raise-log requires. When guards of one family are nested, each one logs ERROR for the same error. When T9.19 or T9.24 nest guards, consider stating in the README that only the outermost guard should map. |
| [`src/hscaffold/conf/README.md:165`](../../../src/hscaffold/conf/README.md#L165) | The line holds two sentences. Split it after 'retries an unreadable answer only.' so each sentence sits on its own line, like the lines around it. Wording only. |
