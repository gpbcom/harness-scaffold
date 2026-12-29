# 🎫 T9.16: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Three guard classes generic over `ParamsT` and `ResultT`, each in its entity folder, made in a class body or a method ([TICKET.md](TICKET.md), criteria 1 to 3).
- The mapping, retry, wait and logging behaviour of criteria 4 to 8, and no argument, result or secret in a log (criterion 12 of [TICKET.md](TICKET.md)).
- The policies are data of one configuration file, with bounded fields and the key named in a refusal (criterion 9, [D56](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
- A project that sets nothing retries as today ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), criterion 11).
- Similar logic is written once, in a generic class ([D36](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md)).
- Layers: `core` uses `model`, never the engine or an extension; `model` never logs. One class per file, at most five Python files per folder, and the logger, raise-log and unit-names rules of [`AGENT.md`](../../../AGENT.md).
- [REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) is still proposed: its proposed names are taken as written.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Shape of the decorators | A base class and two forms in two folders | One class with a sync or async flag | Repeated constructor |
| [📜 D2](#d2) | How data names retried errors | Class names, matched along the class hierarchy | Importing the classes | A misspelt name is not detected |
| [📜 D3](#d3) | Values of the shipped defaults | Today's behaviour, today's error types only | Name error types that do not exist yet | T9.19 must extend the entry |
| [📜 D4](#d4) | Name and alias of the longest wait | `max_wait_s` with two one-way aliases | `alias="wait-s-max"` | `FieldInfo.alias` reads `max-wait-s` |
| [📜 D5](#d5) | Which errors are caught | `Exception`, unmapped ones raised again | `except self.mapped` | Catch wider than the mapping |
| [📜 D6](#d6) | How the target error is built | `target(cause, action)` | A factory for other constructors | Some families cannot be targets |
| [📜 D7](#d7) | Where the failure is raised | A `NoReturn` helper | The helper returns the error | One more traceback frame |
| [📜 D8](#d8) | Log of a passed-on error | `ERROR` | No log or `DEBUG` | Nested guards log twice |
| [📜 D9](#d9) | Constructor of the two forms | Each declares its own | Inherit the base one | Repeated signature |
| [📜 D10](#d10) | Shape of the attempt loop | `while True`, sleep after `except` | `for` over the attempts | Bound not in the loop header |
| [📜 D11](#d11) | The policy of no policy | `is None`, a new default per call | Build it once | A small model per call |
| [📜 D12](#d12) | State of the reader | The path only | Hold an `AppConfigFile` | One `stat` per read |
| [📜 D13](#d13) | Caching of the policies | None | Cache the catalogue | Validation at every call |
| [📜 D14](#d14) | Errors of the reader | Pass the model's cause and action on | One generic message | A second `except` branch |
| [📜 D15](#d15) | Cause of a refused entry | Key, then the field's cause | Key only | Two sentences in one cause |
| [📜 D16](#d16) | Entry that pydantic refuses | Own `except` with a fixed text | One generic clause | Unknown key only in `__cause__` |
| [📜 D17](#d17) | An entry already built | Always `model_validate` | `isinstance` branch | Relies on pydantic |
| [📜 D18](#d18) | Checking the keys | Shape only | Check against kinds and adapters | An unused entry is accepted |
| [📜 D19](#d19) | Numeric validators | Inline in each | A shared helper | Repetition |
| [📜 D20](#d20) | Validation of `retried` | Filter then compare lengths | Loop raising at the first bad name | Message quotes the whole list |
| [📜 D21](#d21) | ruff's `N804` on after validators | Per-line `noqa` | Change the ruff settings | A suppression per validator |
| [📜 D22](#d22) | How tests build a policy | `model_validate` | Constructor with `type: ignore` | Keys not checked by mypy |
| [📜 D23](#d23) | Testing that interruptions never retry | `model_construct` | A validated policy | Skips validation |
| [📜 D24](#d24) | Testing the signatures | mypy in process, `builtins.` stripped | Assert qualified names | Slightly weaker assertion |
| [📜 D25](#d25) | Typing the catalogue test helper | `Mapping` union and a local annotation | A `Dict` union | A longer annotation |
| [📜 D26](#d26) | Setting `wait_s` in a test | Assignment with `type: ignore` | `vars()` | A suppressed check |
| [📜 D27](#d27) | Re-runs after the field rename | Keep the test files, rename only | Rewrite them | None beyond the old shape |
| [📜 D28](#d28) | Which README holds what | Each layer its own | One README for all | Readers follow links |
| [📜 D29](#d29) | Defaults in the conf README | A table of the two entries | A link only | Values can drift |
| [📜 D30](#d30) | Claims not yet true | State today's behaviour only | Keep the future behaviour | Text to update in T9.19 |

## <a id="d1"></a>📜 D1: Shape of the decorators

**Chosen:** `CallGuard` with `SyncCallGuard` and `AsyncCallGuard` · **Where:** [`src/hscaffold/core/call/guard/guard.py:13`](../../../src/hscaffold/core/call/guard/guard.py#L13) · **Source:** plan, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Base class, `blocking/` and `coroutine/` folders | D36 and criterion 1; one class per file and per entity folder | A little constructor code repeated |
| One class with a flag for sync or async | One constructor | Not what criterion 1 asks |
| Both forms in one file | Fewer folders | Breaks the one-class-per-file rule |

**Trade-off:** some duplication for the layout the rules and criteria require. The folder is named `coroutine/` because `async` is a Python keyword.

**Revisit when:** a third form is needed, or the requirement changes before the owner confirms it.

## <a id="d2"></a>📜 D2: How data names the retried errors

**Chosen:** class names, matched against the class and its bases · **Where:** [`src/hscaffold/model/core/call/policy/policy.py:233`](../../../src/hscaffold/model/core/call/policy/policy.py#L233) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A list of class names | `core` imports no engine or extension error (layers, D54); listing a base covers its subclasses | A misspelt name matches nothing and is not reported |
| Import the error classes | A wrong name fails at once | `core` and `model` may not import the layers above |

**Trade-off:** no check that a name exists, the narrowest form that meets criterion 11.

**Revisit when:** a misspelt entry goes unnoticed, or a convention test is wanted that resolves each name.

## <a id="d3"></a>📜 D3: Values of the shipped defaults

**Chosen:** today's behaviour, with only error types that exist · **Where:** [`src/hscaffold/conf/app.yaml:8369-8380`](../../../src/hscaffold/conf/app.yaml#L8369-L8380) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ 2 calls, no wait, unreadable answers; 4 calls, 1 s, factor 1, 60 s cap, two rate-limit errors | Matches `ATTEMPTS_MAX` of [`src/hscaffold/engine/orchestrator/run/agent/retry/retry.py:52`](../../../src/hscaffold/engine/orchestrator/run/agent/retry/retry.py#L52) and the values of [`src/hscaffold/extension/adapter/http/client.py:56-58`](../../../src/hscaffold/extension/adapter/http/client.py#L56-L58) (D47) | A refused answer and an ending without result are not yet retried by this entry |
| Name error types for those two cases now | The entry would read like criterion 11 | No such type exists, and naming one would invent it (TKT-8) |

**Trade-off:** `agent.default` covers less than criterion 11 describes until T9.19 adds the types. The existing retry of an agent with no result stays in `AgentRetry`.

**Revisit when:** T9.19 adds the error types; T9.24 adds each client's `http.<adapter id>` entry.

## <a id="d4"></a>📜 D4: Name and alias of the longest wait

**Chosen:** the field `max_wait_s`, with `validation_alias` and `serialization_alias` set to `wait-s-max` · **Where:** [`src/hscaffold/model/core/call/policy/policy.py:69-74`](../../../src/hscaffold/model/core/call/policy/policy.py#L69-L74) · **Source:** person (plan change recorded in [PROGRESS.md](PROGRESS.md)), K07, K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Two one-way aliases | mypy accepts `RetryPolicy(max_wait_s=...)`; the file key is unchanged | `FieldInfo.alias` reads `max-wait-s`, from the alias generator |
| `alias="wait-s-max"`, as the plan spells it | As pinned | mypy takes the alias as the constructor's parameter, which is not a Python name |
| Enable the pydantic mypy plugin in [`pyproject.toml`](../../../pyproject.toml) | Might keep `alias=` | Outside the task's files and not tried |
| Hide it in the tests with `model_validate` or `type: ignore` (considered by K01, who left the test unchanged) | Model untouched | Every other caller stays rejected by mypy, which TKT-19 forbids working around |

**Trade-off:** code that reads `.alias` would see the generated name. **Do not go back to `alias=`** in a later ticket, although [PLAN.md](PLAN.md) still spells it. The field was first named `wait_s_max`: it was renamed so that the bounds `MAX_WAIT_S_MIN` and `MAX_WAIT_S_MAX` pass the unit-names rule.

**Revisit when:** the pydantic mypy plugin is enabled for the repository.

## <a id="d5"></a>📜 D5: Which errors are caught

**Chosen:** `except Exception`, then raise unchanged what is not mapped · **Where:** [`src/hscaffold/core/call/guard/blocking/guard.py:90`](../../../src/hscaffold/core/call/guard/blocking/guard.py#L90) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch `Exception` | The policy may retry an error outside `mapped`; interruptions and cancellations are `BaseException`s and are never caught | A broad `except`, which [`AGENT.md`](../../../AGENT.md) allows only where any failure must be reported |
| `except self.mapped` | Narrower catch | A retried error outside `mapped` would never be retried |

**Trade-off:** the plan reads "never catches broadly" as "never changes or swallows what it does not map".

**Revisit when:** the owner reads that criterion more strictly.

## <a id="d6"></a>📜 D6: How the target error is built

**Chosen:** `target(cause, action)` · **Where:** [`src/hscaffold/core/call/guard/guard.py:122-124`](../../../src/hscaffold/core/call/guard/guard.py#L122-L124) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The signature of `SEException` | One form for every family with that signature; simple for mypy | A family with more arguments, such as `SEAdapterError` with its `adapter_id`, cannot be a target |
| A factory that builds the target (read from the diff) | Any constructor works | No caller needs it yet |

**Trade-off:** adapter families cannot be targets.

**Revisit when:** T9.24 moves the HTTP client onto a guard and needs an adapter family as its target.

## <a id="d7"></a>📜 D7: Where the failure is raised

**Chosen:** `_raise_failure` raises the error itself · **Where:** [`src/hscaffold/core/call/guard/guard.py:107`](../../../src/hscaffold/core/call/guard/guard.py#L107) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ A `NoReturn` helper | The raise and its `ERROR` log are written once; the forms hold no `raise` | An error passed on unchanged gains one traceback frame |
| The helper returns the error and each form raises it | The raise is visible at the call | Each form's `raise` would fail the raise-log rule |
| Name it `_unsupported`, which raise-log exempts | Passes the scanner | The name would mislead |

**Trade-off:** one extra frame.

**Revisit when:** the raise-log rule learns to follow a returned error.

## <a id="d8"></a>📜 D8: Log of an error passed on unchanged

**Chosen:** log at `ERROR` · **Where:** [`src/hscaffold/core/call/guard/guard.py:118-120`](../../../src/hscaffold/core/call/guard/guard.py#L118-L120) · **Source:** K10, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ `ERROR` before raising | The raise-log rule is met | Nested guards of one family each log the same error |
| No log, or `DEBUG` | Less noise | Breaks the log-before-raise rule |

**Trade-off:** possible repeated lines; no guard is nested yet.

**Revisit when:** T9.19 or T9.24 nest guards (a follow-up of the review).

## <a id="d9"></a>📜 D9: Constructor of the two forms

**Chosen:** each declares its own `__init__` and stores its own logger · **Where:** [`src/hscaffold/core/call/guard/blocking/guard.py:50-51`](../../../src/hscaffold/core/call/guard/blocking/guard.py#L50-L51), [`src/hscaffold/core/call/guard/coroutine/guard.py:57-58`](../../../src/hscaffold/core/call/guard/coroutine/guard.py#L57-L58) · **Source:** K11, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own constructor, logger not passed to `super().__init__` | Meets the logger-argument and logger-not-passed rules; inherited helpers log under the form's module name | Signature and docstring repeated twice |
| Inherit the base constructor | No repetition | Fails the logger-argument test |
| Pass the logger to `super().__init__` | Shorter | Forbidden by logger-not-passed |
| Remove every log call from the form | No logger needed | Fails the silent-function rule on `__call__` |

**Trade-off:** duplication imposed by the logging rules.

**Revisit when:** those rules change.

## <a id="d10"></a>📜 D10: Shape of the attempt loop

**Chosen:** `while True` with a counter; the wait is after the `except` block · **Where:** [`src/hscaffold/core/call/guard/blocking/guard.py:86-95`](../../../src/hscaffold/core/call/guard/blocking/guard.py#L86-L95), [`src/hscaffold/core/call/guard/coroutine/guard.py:95-104`](../../../src/hscaffold/core/call/guard/coroutine/guard.py#L95-L104) · **Source:** K11, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `while True` | The base helpers alone decide when to stop; no unreachable statement for mypy | The bound is not visible in the loop header |
| `for` over `range(policy.attempts)` | Bound visible | Needs an unreachable return or raise for mypy |
| Recursion (async form) | No counter | No advantage named over the loop |
| Sleep inside the `except` block | Keeps the error chained to an interruption | Holds the handled error during the wait |

**Trade-off:** an interruption or cancellation during a wait is not chained to the retried error.

**Revisit when:** that chaining is needed to diagnose a run.

## <a id="d11"></a>📜 D11: The policy when none is given

**Chosen:** test `self.policy is None` and build `RetryPolicy()` at each call · **Where:** [`src/hscaffold/core/call/guard/guard.py:77`](../../../src/hscaffold/core/call/guard/guard.py#L77) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit test, built per call | `guard.policy` stays `None`, as the tests require | A small frozen model per call |
| `self.policy or RetryPolicy()` | Shorter | Relies on the truth value of a model |
| Build the default in `__init__` | Built once | `guard.policy` would no longer be `None` |

**Trade-off:** a negligible cost per call.

**Revisit when:** a measurement shows it matters.

## <a id="d12"></a>📜 D12: State of the reader

**Chosen:** keep the path, build a new `AppConfigFile` at each read · **Where:** [`src/hscaffold/core/call/policy/file.py:53`](../../../src/hscaffold/core/call/policy/file.py#L53) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ New instance per read | A change of the file is seen (criterion 10); `AppConfigFile.DOCUMENTS` avoids parsing an unchanged file again | One `stat` per read |
| Take an `AppConfigFile` in the constructor, as `HarnessCommandCatalogFile` does | Follows an existing class | Its cache per instance would hide a change |

**Trade-off:** one file system call per guarded call that names a key.

**Revisit when:** `AppConfigFile` stops caching per instance.

## <a id="d13"></a>📜 D13: Caching of the policies

**Chosen:** `policy()` reads and validates the whole catalogue each time · **Where:** [`src/hscaffold/core/call/policy/file.py:81`](../../../src/hscaffold/core/call/policy/file.py#L81) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ No cache | No second cache to invalidate | The section is validated for each guarded call |
| Cache the catalogue by file time and size | Less work | Invalidation to write and test |

**Trade-off:** work judged negligible beside the HTTP or agent call it guards; no measurement was made.

**Revisit when:** a guard wraps a cheap, frequent call.

## <a id="d14"></a>📜 D14: Errors of the reader

**Chosen:** catch `SEException` and pass its cause and action on, with a separate `ValidationError` branch · **Where:** [`src/hscaffold/core/call/policy/file.py:56-64`](../../../src/hscaffold/core/call/policy/file.py#L56-L64) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Two branches | The person sees the precise key or file | A second branch the models should rarely reach |
| One generic message | Shorter | Loses the key that criterion 9 asks to name |

**Trade-off:** a few more lines.

**Revisit when:** the models can no longer raise a bare `ValidationError`.

## <a id="d15"></a>📜 D15: Cause of a refused entry

**Chosen:** `Invalid call-retry.<key>.` then the field's cause on its own source line, with the inner action · **Where:** [`src/hscaffold/model/core/call/catalog/catalog.py:71-76`](../../../src/hscaffold/model/core/call/catalog/catalog.py#L71-L76) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Both sentences | The reader passes only the cause on, so the person sees which field is wrong | `SEException` describes a cause as one sentence |
| The key only, detail in `__cause__` | One sentence | The field is hidden from the message |
| Join both with a colon | One sentence | Longer and harder to read |

**Trade-off:** a two-sentence cause.

**Revisit when:** the exception gains a separate detail field.

## <a id="d16"></a>📜 D16: An entry that pydantic refuses

**Chosen:** its own `except ValidationError` with a fixed cause and the accepted keys · **Where:** [`src/hscaffold/model/core/call/catalog/catalog.py:77-81`](../../../src/hscaffold/model/core/call/catalog/catalog.py#L77-L81) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Own clause | Short, stable message that says what is accepted | The unknown key is only in `__cause__` |
| One clause for both errors | Less code | Generic action |
| Quote pydantic's text | Names the key | Long and changes with pydantic |

**Trade-off:** the unknown key is not in the message.

**Revisit when:** people cannot find the wrong key from the message.

## <a id="d17"></a>📜 D17: An entry that is already a `RetryPolicy`

**Chosen:** every entry goes through `model_validate` · **Where:** [`src/hscaffold/model/core/call/catalog/catalog.py:70`](../../../src/hscaffold/model/core/call/catalog/catalog.py#L70) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Always validate | One code path; the `JsonValue` annotation stays truthful to mypy | Relies on pydantic accepting an instance as it is |
| `isinstance` branch | Explicit | A second path to test |

**Trade-off:** one reliance on pydantic, covered by a test on [`tests/model/core/call/catalog/test_catalog.py:60`](../../../tests/model/core/call/catalog/test_catalog.py#L60).

**Revisit when:** pydantic's handling of instances changes.

## <a id="d18"></a>📜 D18: Checking the keys of `call-retry`

**Chosen:** check the shape only · **Where:** [`src/hscaffold/model/core/call/catalog/catalog.py:36`](../../../src/hscaffold/model/core/call/catalog/catalog.py#L36) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `agent.<name>` or `http.<name>` in kebab-case | T9.17 adds agent kinds and T9.24 the client entries without touching this model | An entry for a kind that does not exist is accepted and never used |
| Check against `AgentKind` and the adapter ids | Catches a misspelt key | Ties this model to lists other tickets are changing |

**Trade-off:** a misspelt key silently falls back to the family default.

**Revisit when:** T9.17 and T9.24 are merged.

## <a id="d19"></a>📜 D19: The numeric validators

**Chosen:** each checks its type and bounds inline · **Where:** [`src/hscaffold/model/core/call/policy/policy.py:91`](../../../src/hscaffold/model/core/call/policy/policy.py#L91) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline | One validator and one exception per field, as the interface names | Repetition |
| One validator for the float fields | Shorter | One exception per field is pinned |
| A shared private helper | Shorter | A helper called from a validator would need `@classmethod` or `@staticmethod`, not allowed |

**Trade-off:** three near-identical checks.

**Revisit when:** the repository gains a shared bounded-number type.

## <a id="d20"></a>📜 D20: Validation of `retried`

**Chosen:** keep the matching names and compare the three lengths · **Where:** [`src/hscaffold/model/core/call/policy/policy.py:192-197`](../../../src/hscaffold/model/core/call/policy/policy.py#L192-L197) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter then compare | One `raise` | The message quotes the whole list |
| Loop raising at the first bad or repeated name | Names the bad entry | Longer, several raises |

**Trade-off:** the person finds the bad name in the quoted list.

**Revisit when:** lists grow long.

## <a id="d21"></a>📜 D21: ruff's `N804` on the after validators

**Chosen:** `# noqa: N804` on the line, as other after validators of the models do · **Where:** [`src/hscaffold/model/core/call/policy/policy.py:204`](../../../src/hscaffold/model/core/call/policy/policy.py#L204), [`src/hscaffold/model/core/call/catalog/catalog.py:85`](../../../src/hscaffold/model/core/call/catalog/catalog.py#L85) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Per-line suppression | Follows existing code; stays in the task's files | Repeats a suppression of a false positive |
| Change the `pep8-naming` settings in [`pyproject.toml`](../../../pyproject.toml) | Fixes it once | Outside the task's files |

**Trade-off:** a comment per validator.

**Revisit when:** a ticket owns the ruff settings.

## <a id="d22"></a>📜 D22: How the guard tests build a policy

**Chosen:** `RetryPolicy.model_validate` · **Where:** [`tests/core/call/guard/blocking/test_guard.py:27`](../../../tests/core/call/guard/blocking/test_guard.py#L27), [`tests/core/call/guard/coroutine/test_guard.py:34`](../../../tests/core/call/guard/coroutine/test_guard.py#L34) · **Source:** K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | Type-clean whatever alias the model declares | A wrong key fails at run time (`extra="forbid"`), not in mypy |
| Constructor with `type: ignore[call-arg]` | Looks like real use | Silences a check |
| Change the alias or enable the plugin | Removes the problem | Outside these tasks' files; the alias was fixed later, see [D4](#d4) |

**Trade-off:** the workaround stays although [D4](#d4) made the constructor type-check.

**Revisit when:** these tests are next changed.

## <a id="d23"></a>📜 D23: Testing that an interruption is never retried

**Chosen:** build the policy with `model_construct` so that `KeyboardInterrupt` can be listed · **Where:** [`tests/model/core/call/policy/test_policy.py:187-188`](../../../tests/model/core/call/policy/test_policy.py#L187-L188), [`tests/core/call/guard/blocking/test_guard.py:110`](../../../tests/core/call/guard/blocking/test_guard.py#L110) · **Source:** K01, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_construct` | The only way to show the refusal holds even when the name is listed | Skips validation |
| A validated policy | Real construction | `retried` must match `SE[A-Za-z0-9]+`, so it cannot hold these names |

**Trade-off:** a state that real data cannot reach is tested on purpose.

**Revisit when:** `ERROR_PATTERN` accepts other names.

## <a id="d24"></a>📜 D24: Testing that the signatures are kept

**Chosen:** run mypy in process with the repository's settings, stripping `builtins.`, with the default 300 s timeout · **Where:** [`tests/core/call/guard/test_guard.py:59-73`](../../../tests/core/call/guard/test_guard.py#L59-L73) · **Source:** plan, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `mypy.api.run`, `builtins.` stripped | Works whether or not a mypy release prints the module; mypy is a dev dependency | Asserts slightly less than the full name |
| Assert the qualified names literally | Stricter | Breaks between mypy releases |
| A specific timeout or marker | Explicit | No need was shown |

**Trade-off:** slightly weaker names for stability. K06 also kept its test file unchanged on the re-run, to avoid churn.

**Revisit when:** the test becomes slow or flaky.

## <a id="d25"></a>📜 D25: Typing the catalogue test helper

**Chosen:** the helper takes `Union[JsonValue, Mapping[...]]`, and the one mixed mapping is annotated locally · **Where:** [`tests/model/core/call/catalog/test_catalog.py:42`](../../../tests/model/core/call/catalog/test_catalog.py#L42), [`tests/model/core/call/catalog/test_catalog.py:62`](../../../tests/model/core/call/catalog/test_catalog.py#L62) · **Source:** K02, K05, K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `Mapping` union and local annotation | `Mapping` is covariant in its values, so every caller type-checks; nothing silenced | A longer annotation and one local variable |
| `Dict` union | Shorter to explain | mypy rejects other callers, as `Dict` is invariant |
| Call `model_validate` directly in that test | Helper stays `JsonValue` | One test bypasses the helper |
| `type: ignore` | One comment | Silences a check |

**Trade-off:** a little typing detail in a test.

**Revisit when:** the helper is rewritten.

## <a id="d26"></a>📜 D26: Setting `wait_s` on an error in a test

**Chosen:** `error.wait_s = asked_s  # type: ignore[attr-defined]` · **Where:** [`tests/core/call/guard/coroutine/test_guard.py:47`](../../../tests/core/call/guard/coroutine/test_guard.py#L47), [`tests/core/call/guard/blocking/test_guard.py:170`](../../../tests/core/call/guard/blocking/test_guard.py#L170) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Assignment with a targeted ignore | Reads plainly; both forms' tests match | Suppresses one check |
| `vars(error)["wait_s"]` | No suppression | Less direct |
| `setattr` | No ignore | ruff's B010 refuses a constant name |
| A stand-in subclass with `wait_s` | Typed | Breaks one class per file and changes the logged type name |

**Trade-off:** one ignored line in each test.

**Revisit when:** an error class of the engine declares `wait_s`.

## <a id="d27"></a>📜 D27: Re-runs after the field rename

**Chosen:** keep the test files and rename only what the plan change required · **Where:** [`tests/model/core/call/catalog/test_catalog.py:57`](../../../tests/model/core/call/catalog/test_catalog.py#L57), [`tests/core/call/guard/coroutine/test_guard.py:31`](../../../tests/core/call/guard/coroutine/test_guard.py#L31) · **Source:** K02, K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Smallest change | No churn; one name for the field in each file | The assertion depends on the attribute name |
| Rewrite the files from the brief | Fresh | Churn in files that already met it |
| Assert on the dumped key | Independent of the attribute | The mappings in the file already cover the key |

**Trade-off:** none of weight.

**Revisit when:** not expected.

## <a id="d28"></a>📜 D28: Which README holds what

**Chosen:** the policy's bounds, keys and errors in the model README, the guard errors in the core README · **Where:** [`src/hscaffold/model/core/call/README.md:106`](../../../src/hscaffold/model/core/call/README.md#L106), [`src/hscaffold/core/call/README.md:118`](../../../src/hscaffold/core/call/README.md#L118) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Each layer its own | Each README stays with the code it describes; the conf README links both | Readers follow links |
| Everything in one README | One page | Describes code of another layer |
| The field table in the conf README only | Close to the data | The bounds belong to the model |

**Trade-off:** information split in two.

**Revisit when:** the layers merge or move.

## <a id="d29"></a>📜 D29: The defaults in the conf README

**Chosen:** a row in the section table and a subsection listing both entries · **Where:** [`src/hscaffold/conf/README.md:159-162`](../../../src/hscaffold/conf/README.md#L159-L162) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ List the values | Defaults seen without opening [`app.yaml`](../../../src/hscaffold/conf/app.yaml) | The values are written twice and may drift |
| A row only | Short | The subsection's facts are lost |
| A link to the model README without the entries | No duplication | Shipped values not shown |

**Trade-off:** duplication that no check guards.

**Revisit when:** T9.19 or T9.24 changes the entries.

## <a id="d30"></a>📜 D30: Claims not yet true in the READMEs

**Chosen:** remove the REQ-T06-11 row from the core README, and state in the conf README what `agent.default` does today, naming T9.19 · **Where:** [`src/hscaffold/core/call/README.md:46-52`](../../../src/hscaffold/core/call/README.md#L46-L52), [`src/hscaffold/conf/README.md:165`](../../../src/hscaffold/conf/README.md#L165) · **Source:** K13, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Today's behaviour only | Nothing claimed that the folder does not deliver; the retry of REQ-T06-11 is done by `AgentRetry` | Must be updated by T9.19 |
| Reword the row as an orchestrator concern | Keeps the pointer | It is documented by that folder already |
| Delete the sentence on the pending types | Shorter | The reader does not know a change is coming |

**Trade-off:** text to revisit in the next ticket.

**Revisit when:** T9.19 lands.

## 🧐 Assumptions behind the choices

None.
