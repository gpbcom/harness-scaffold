# 🎫 T9.27: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every class that starts a thread or a process, or does network input and output, is a runnable built by its factory: criteria 9 to 11 of [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) ([TICKET.md](TICKET.md) criteria 1, 3, 4 and 5).
- A slow or unreachable collector changes neither the duration, the output nor the exit code of a command ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)).
- A project that sets nothing sees today's output, messages and exit codes ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)), and no passing test starts failing ([maintainability](../../specs/05-non-functional/maintainability.md#measure)).
- Runnables have one lifecycle, `initialize`, `run`, `close` ([D36](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md)).
- Layers import only downwards, at most five Python files per folder, tests use real things and no mocks ([`AGENT.md`](../../../AGENT.md)).
- The programs of `packaging/` are scripts loaded by path, run with the project ([`packaging/pypi/environment.py:28-34`](../../../packaging/pypi/environment.py#L28-L34)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the listing's child process is run | A runnable of its own | Reuse `FixedCommand` | Some repeated process code |
| [📜 D2](#d2) | Where that runnable lives | `core/packaging/listing/` | Inside `packaging/` | A new core feature folder |
| [📜 D3](#d3) | How the marketplace check runs the validator | `FixedCommandFactory` | A runnable of its own | Merged outputs, `stdin` closed |
| [📜 D4](#d4) | Kind of the telemetry worker | Synchronous `Runnable` | `AsyncRunnable` | The delivery runs its own loop in the thread |
| [📜 D5](#d5) | What `Telemetry` exposes | `worker` added, `delivery` kept | Replace `delivery` | Two attributes for one thread |
| [📜 D6](#d6) | Who bounds the listing | The caller, with `asyncio.wait_for` | A `timeout_s` argument | A caller can forget it |
| [📜 D7](#d7) | Shape of the probe's timeout | One `wait_for` in `run` | Connect in `initialize` | `initialize` only resets |
| [📜 D8](#d8) | Who closes the probe's stream | `close()` only | A `finally` in the exchange | Open until `close()` |
| [📜 D9](#d9) | How the doctor runs the probe | `execute()` and read `status` | Call the three steps | An extra DEBUG line on failure |
| [📜 D10](#d10) | `own_check` stays synchronous | `asyncio.run` inside | Make the callers async | One event loop per tool |
| [📜 D11](#d11) | Testing the exit code | Truthiness | `!= 0` | `None` would read as success |
| [📜 D12](#d12) | Name of the listing instance | `process` | `listing` | Differs from the plan's wording |
| [📜 D13](#d13) | Decoding and environment of the listing | UTF-8 with replacement, inherited environment | Text mode as before | Bad bytes are replaced |
| [📜 D14](#d14) | A thread that cannot start | Catch and log at INFO | Let it propagate | Contradictory 'Ran' line |
| [📜 D15](#d15) | `run()` without a thread | Log at DEBUG and return | Raise | Silent no-op |
| [📜 D16](#d16) | The 'Started' log line | Only when the thread started | Always | One more condition |
| [📜 D17](#d17) | When to set `worker` and `delivery` | After `execute()` | Before | Nothing exposed on failure |
| [📜 D18](#d18) | `close` and `initialize` logging | DEBUG lines | Exemption note | More DEBUG lines |
| [📜 D19](#d19) | A missing result and a failing code | One branch | Two messages | Missing result logs empty output |
| [📜 D20](#d20) | Forcing a delivery failure in a test | Address `not-an-address` | A queue folder that is a file | Depends on delivery internals |
| [📜 D21](#d21) | Testing the worker's thread | `execute()` and join | Call `_deliver` | Failure shows in logs |
| [📜 D22](#d22) | Asserting the worker's log | Exact sorted list | Filter the failure line | Depends on the base class's message |
| [📜 D23](#d23) | Checking the worker's class | Qualified name | `isinstance` | Subclasses refused |
| [📜 D24](#d24) | Slow-collector test | Also require a worker and join | Timing only | About 3 s more |
| [📜 D25](#d25) | Reading `telemetry.py` in a test | `inspect.getfile` | Path from parents | Reads the imported module |
| [📜 D26](#d26) | Narrowing the optional worker | `assert` | `cast` or ignore | None of note |
| [📜 D27](#d27) | A closed port for the probe test | Close a `StandInProxy` | Raw socket or fixed port | Small race |
| [📜 D28](#d28) | Name of the stand-in's start | `listen` | `open` | None of note |
| [📜 D29](#d29) | Silent stand-in proxy | Read until closed | Fixed sleep | Stand-in tracks writers |
| [📜 D30](#d30) | Status 0 in the doctor test | Port held, never listening | Freed port | Proxy not initialised |
| [📜 D31](#d31) | Allowed host in the doctor test | Reuse `StandInServer` | Bare socket | Imports from the e2e tree |
| [📜 D32](#d32) | Reading the doctor's source | `inspect.getfile` | Path from parents | Reads the imported module |
| [📜 D33](#d33) | Scripts for the listing tests | One per test | Shared script | A few more lines |
| [📜 D34](#d34) | Sleeping stand-in | `exec sleep 30` | Child `sleep` | No grandchild case |
| [📜 D35](#d35) | Setting `TIMEOUT_S` in the listing test | Assign on a fresh class | `monkeypatch` | Relies on fresh loading |
| [📜 D36](#d36) | Stderr stand-in | Valid but wrong JSON | A warning text | Less realistic |
| [📜 D37](#d37) | Validator stand-in | New `_validator` helper | Generalise `_stand_in` | Some repetition |
| [📜 D38](#d38) | Setting `TIMEOUT_S` in the check test | `monkeypatch` on one module | `_check` or assignment | Construction repeated |
| [📜 D39](#d39) | Diagram of the new README | Flowchart | Class or sequence diagram | No class hierarchy |
| [📜 D40](#d40) | Entry in the core README | Table row and tree | Also a diagram node | Diagram unchanged |
| [📜 D41](#d41) | Wording of the Delivers row | State what the listing delivers | Delete the row | Partial link to REQ-T06-03 |
| [📜 D42](#d42) | Telemetry README | Relabel the diagram node | A second diagram | Label carries the change |
| [📜 D43](#d43) | Requirement in the telemetry README | Delivers row and link | Mention in one step | A Proposed item listed |
| [📜 D44](#d44) | QA README | Prose and tree entry | A new subsection | A long paragraph |
| [📜 D45](#d45) | Marketplace README | Behaviour level | Class name only | Detail left to the code |
| [📜 D46](#d46) | Packaging README | Name the runnable | Earlier wording | Longer step |

## <a id="d1"></a>📜 D1: How the listing's child process is run

**Chosen:** a dedicated `RegistryListing` with two separate pipes, standard input and environment inherited · **Where:** [`src/hscaffold/core/packaging/listing/listing.py:69-73`](../../../src/hscaffold/core/packaging/listing/listing.py#L69-L73) · **Source:** K12, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A runnable of its own | Standard error cannot break the JSON on standard output | Start, communicate and kill logic is repeated |
| Reuse `FixedCommand` | No new class | It merges standard error into the output ([`src/hscaffold/engine/orchestrator/run/command/command.py:117`](../../../src/hscaffold/engine/orchestrator/run/command/command.py#L117)) |
| Add a separate-stderr option to `FixedCommand` | One process runner | Core would have to import engine, which the layers forbid |

**Trade-off:** duplicated process handling in exchange for correct parsing and respected layers.

**Revisit when:** a second caller needs separate outputs from a fixed command.

## <a id="d2"></a>📜 D2: Where the listing runnable lives

**Chosen:** `core/packaging/listing/`, mirroring the model folder of the listing · **Where:** [`src/hscaffold/core/packaging/listing/factory/factory.py:13`](../../../src/hscaffold/core/packaging/listing/factory/factory.py#L13) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A core feature folder | The listing's models already live under the matching model path, and the script can import it | A new feature folder and README |
| Inside `packaging/` | Beside its only caller | Scripts of `packaging/` are loaded by path, so they cannot hold a factory package |

**Trade-off:** a core feature with one caller.

**Revisit when:** `packaging/` becomes an importable package.

## <a id="d3"></a>📜 D3: How the marketplace check runs the validator

**Chosen:** `FixedCommandFactory` bounded by `asyncio.wait_for` · **Where:** [`packaging/marketplaces/check.py:440-442`](../../../packaging/marketplaces/check.py#L440-L442) · **Source:** plan, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `FixedCommand` | The requirement proposes it where its options fit; the outputs are only logged, so merging is harmless | Standard input becomes closed, and the plan assumes a validator does not read it |
| A runnable of its own | Behaviour exactly as before | A third process runner for no need |

**Trade-off:** `main()` logs to stderr at WARNING, so a failing or timed-out check now also prints `FixedCommand`'s own warnings. Standard output and exit codes are unchanged (follow-up of the review).

**Revisit when:** the CI log must stay exactly as before, or a validator needs standard input.

## <a id="d4"></a>📜 D4: Kind of the telemetry worker

**Chosen:** a synchronous `Runnable` · **Where:** [`src/hscaffold/module/telemetry/worker/worker.py:15`](../../../src/hscaffold/module/telemetry/worker/worker.py#L15) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `Runnable` | It is called from synchronous code and starts a thread, not a connection | The thread still runs `asyncio.run` for the delivery |
| `AsyncRunnable` | Matches the delivery it runs | The caller, `record_command`, is synchronous |

**Trade-off:** one event loop inside the thread, as before.

**Revisit when:** the command path becomes asynchronous.

## <a id="d5"></a>📜 D5: What `Telemetry` exposes

**Chosen:** a new `worker` attribute, `delivery` kept as the worker's thread · **Where:** [`src/hscaffold/module/telemetry/telemetry.py:235-236`](../../../src/hscaffold/module/telemetry/telemetry.py#L235-L236) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep `delivery` | The existing tests that join it pass unchanged | Two attributes describe one thread |
| Replace it by `worker.thread` | One attribute | Existing tests would change |

**Trade-off:** redundancy for zero broken tests.

**Revisit when:** those tests are rewritten for another reason.

## <a id="d6"></a>📜 D6: Who bounds the listing

**Chosen:** no timeout in the runnable; the caller uses `asyncio.wait_for` and `close()` kills on cancellation · **Where:** [`src/hscaffold/core/packaging/listing/listing.py:86-97`](../../../src/hscaffold/core/packaging/listing/listing.py#L86-L97), [`packaging/pypi/environment.py:84`](../../../packaging/pypi/environment.py#L84) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Caller bounds it | Same pattern as the marketplace check | A forgetful caller waits for ever; a grandchild holding the pipes could delay the wait in `close()` |
| A `timeout_s` argument, as `GitCommand` has | The bound cannot be forgotten | Another parameter to carry |

**Trade-off:** simplicity over safety by default. A timeout now raises `TimeoutError` where it raised `subprocess.TimeoutExpired`; the plan notes that both end `main()` with a traceback and code 1.

**Revisit when:** the listing gets a second caller.

## <a id="d7"></a>📜 D7: Shape of the probe's timeout

**Chosen:** one `wait_for` over connect, write and read, inside `run` · **Where:** [`src/hscaffold/module/qa/runner/doctor/probe/probe.py:100`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L100) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One timeout in `run` | Same timing and output as before | `initialize` only resets the status |
| Connect in `initialize` | Closer to the lifecycle's "acquire" | A second timeout and changed behaviour |

**Trade-off:** the lifecycle's acquire step stays empty.

**Revisit when:** the probe needs a separate connect limit.

## <a id="d8"></a>📜 D8: Who closes the probe's stream

**Chosen:** `close()` alone, the writer kept on the instance · **Where:** [`src/hscaffold/module/qa/runner/doctor/probe/probe.py:106-112`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L106-L112) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `close()` | One place releases, as the interface asks | A probe run without `execute()` keeps its stream open until `close()` |
| `finally` in `_exchange` | Closed at once | `close()` would do nothing |

**Trade-off:** relies on callers using `execute()`.

**Revisit when:** a caller runs the steps by hand.

## <a id="d9"></a>📜 D9: How the doctor runs the probe

**Chosen:** `execute()`, then read `probe.status` · **Where:** [`src/hscaffold/module/qa/runner/doctor/doctor.py:192-195`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L192-L195) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `execute()` | Closes whatever happens; the doctor handles no network errors | A failed probe also logs a DEBUG 'got 0' line, and the warning now comes from the probe's logger |
| Call `initialize`, `run`, `close` | Explicit | Repeats `execute()` |
| Keep a `try` in the doctor | As before | Duplicates the probe's handling |

**Trade-off:** slightly different debug logs; console output and exit codes unchanged.

**Revisit when:** the doctor must react to the kind of failure.

## <a id="d10"></a>📜 D10: `own_check` stays synchronous

**Chosen:** `asyncio.run` inside `own_check` · **Where:** [`packaging/marketplaces/check.py:442`](../../../packaging/marketplaces/check.py#L442) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `asyncio.run` inside | Public signatures unchanged | One loop per tool; not callable inside a running loop |
| Make `own_check`, `passes` and `main` async | One loop for all tools | Changes three signatures |

**Trade-off:** a small cost per tool.

**Revisit when:** a caller is already asynchronous.

## <a id="d11"></a>📜 D11: Testing the exit code

**Chosen:** `if process.exit_code:` · **Where:** [`packaging/pypi/environment.py:88`](../../../packaging/pypi/environment.py#L88) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Truthiness | Short and type-safe; signal exits are negative and still raise | `None` would read as success |
| `!= 0` with a `None` check | Explicit | Extra check for mypy |

**Trade-off:** relies on a completed `execute()` always setting the code.

**Revisit when:** the listing can finish without a code.

## <a id="d12"></a>📜 D12: Name of the listing instance

**Chosen:** `process`, keeping `listing` for the result list · **Where:** [`packaging/pypi/environment.py:82`](../../../packaging/pypi/environment.py#L82) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `process` | Smaller diff, no name reuse | Differs from the interface's wording |
| `listing`, and rename the list | Matches the plan | Larger diff |

**Trade-off:** wording only.

**Revisit when:** not expected.

## <a id="d13"></a>📜 D13: Decoding and environment of the listing

**Chosen:** UTF-8 with replacement characters, and the engine's environment inherited · **Where:** [`src/hscaffold/core/packaging/listing/listing.py:78-79`](../../../src/hscaffold/core/packaging/listing/listing.py#L78-L79) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ UTF-8 with replacement | Same decoding as `FixedCommand`; never raises on bad bytes | The old text mode used the locale's encoding and strict errors |
| Text decoding as before | Unchanged behaviour | Open point: no reason for the change is recorded |

The old call passed `env=dict(os.environ)`; passing none gives the child the same environment.

**Trade-off:** a bad byte is replaced instead of raising.

**Revisit when:** a platform prints the listing in a non-UTF-8 locale.

## <a id="d14"></a>📜 D14: A thread that cannot start

**Chosen:** catch `RuntimeError` and log at INFO · **Where:** [`src/hscaffold/module/telemetry/worker/worker.py:91-95`](../../../src/hscaffold/module/telemetry/worker/worker.py#L91-L95) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch and log | `run()` raises nothing | Visible only at INFO, and `execute()` then logs that the worker ran |
| Let it reach `Telemetry`'s broad `except` | One handler | Breaks the promise that `run()` raises nothing |

**Trade-off:** a contradictory log in a rare case (follow-up).

**Revisit when:** the follow-up is taken up.

## <a id="d15"></a>📜 D15: `run()` without a thread

**Chosen:** log at DEBUG and return · **Where:** [`src/hscaffold/module/telemetry/worker/worker.py:88-90`](../../../src/hscaffold/module/telemetry/worker/worker.py#L88-L90) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Return | `run()` never raises | A call without `initialize()` delivers nothing, silently |
| Raise an `SE` exception | Misuse shows | A new exception in a path that must not fail |
| Build the thread in `run()` | Forgiving | Blurs the lifecycle |

**Trade-off:** misuse is quiet.

**Revisit when:** the worker gets another caller.

## <a id="d16"></a>📜 D16: The 'Started' log line

**Chosen:** log it only when the thread's `ident` is set · **Where:** [`src/hscaffold/module/telemetry/telemetry.py:237-238`](../../../src/hscaffold/module/telemetry/telemetry.py#L237-L238) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Conditional | Same message, never logged for a failed start | One more condition |
| Always | Simpler | Could be false |
| Drop it | The worker logs its own line | Loses the event count |

**Trade-off:** a condition kept for an accurate log.

**Revisit when:** the worker exposes a started flag.

## <a id="d17"></a>📜 D17: When to set `worker` and `delivery`

**Chosen:** after `execute()` returns · **Where:** [`src/hscaffold/module/telemetry/telemetry.py:233-236`](../../../src/hscaffold/module/telemetry/telemetry.py#L233-L236) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ After | No half-built worker is exposed | Both stay `None` if `execute()` raises |
| Before | Visible during execution | Exposes a half-built worker |

**Trade-off:** none of weight; the broad `except` of `record_command` logs the failure.

**Revisit when:** something needs the worker during `execute()`.

## <a id="d18"></a>📜 D18: Logging of the probe's lifecycle

**Chosen:** DEBUG lines in `close()` and `initialize()`, even with no stream · **Where:** [`src/hscaffold/module/qa/runner/doctor/probe/probe.py:88-91`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L88-L91) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Log | Meets the silent-function rule with no exemption | More DEBUG lines |
| A `Notes:` exemption, or one guarded statement | Quieter | An exemption to keep |

**Trade-off:** one more line per probe.

**Revisit when:** DEBUG output becomes noisy.

## <a id="d19"></a>📜 D19: A missing result and a failing code

**Chosen:** one failure branch and one warning · **Where:** [`packaging/marketplaces/check.py:447-449`](../../../packaging/marketplaces/check.py#L447-L449) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One branch | Less code | A missing result is logged with empty output |
| Two messages | Clearer log | More code for a case not expected after a completed run |

**Trade-off:** brevity.

**Revisit when:** a missing result is ever seen.

## <a id="d20"></a>📜 D20: Forcing a delivery failure in a test

**Chosen:** the address `not-an-address`, which raises `ValueError` · **Where:** [`tests/module/telemetry/worker/test_worker.py:116`](../../../tests/module/telemetry/worker/test_worker.py#L116) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ A bad address | Real objects, no new file | Depends on the delivery building its request outside its own `try` |
| A queue whose folder is a file (the brief's example) | No internals used | It raises nothing |
| A queue subclass that raises | Direct | An extra helper file |

**Trade-off:** coupling to the delivery.

**Revisit when:** the delivery handles this error itself.

## <a id="d21"></a>📜 D21: Testing the worker's thread

**Chosen:** `execute()`, then join `worker.thread` · **Where:** [`tests/module/telemetry/worker/test_worker.py:34`](../../../tests/module/telemetry/worker/test_worker.py#L34) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ The public path | Tests the real thread | An escaping exception shows as a wrong log, not a direct raise |
| Call `_deliver()` | Direct assertion | Tests a private method outside the thread |

**Trade-off:** indirect failure signal.

**Revisit when:** not expected.

## <a id="d22"></a>📜 D22: Asserting the worker's log

**Chosen:** the exact sorted list of INFO and higher lines · **Where:** [`tests/module/telemetry/worker/test_worker.py:125`](../../../tests/module/telemetry/worker/test_worker.py#L125) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact list | Proves one failure line and nothing else; sorting covers either thread order | Depends on the base class's 'Ran' message |
| Keep only the failure lines | Less coupled | Weaker proof |
| Call the steps directly | No 'Ran' line | Not the public path |

**Trade-off:** coupling to the base class.

**Revisit when:** `execute()` changes its message.

## <a id="d23"></a>📜 D23: Checking the worker's class

**Chosen:** compare the qualified name · **Where:** [`tests/module/telemetry/telemetry/test_worker.py:70`](../../../tests/module/telemetry/telemetry/test_worker.py#L70) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Name | The test file collected before the implementation existed | Refuses a subclass; a rename fails an assertion, not an import |
| `isinstance` after an import | Usual | Fails at collection before the code exists |

**Trade-off:** stricter and string-based.

**Revisit when:** the test is next edited, now that the class exists.

## <a id="d24"></a>📜 D24: What the slow-collector test asserts

**Chosen:** also require a worker and join its thread · **Where:** [`tests/module/telemetry/telemetry/test_worker.py:93-95`](../../../tests/module/telemetry/telemetry/test_worker.py#L93-L95) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ With the worker | Shows a delivery really ran | About 3 s more |
| Duration, code and output only | Fast | Passed on the old code and proved nothing new |

**Trade-off:** test time for meaning.

**Revisit when:** the test suite's time budget is tight.

## <a id="d25"></a>📜 D25: Reading telemetry's source in a test

**Chosen:** `inspect.getfile(Telemetry)` · **Where:** [`tests/module/telemetry/telemetry/test_worker.py:115`](../../../tests/module/telemetry/telemetry/test_worker.py#L115) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `inspect` | Reads the imported module, whatever the folder depth | Source-text checks are brittle |
| Path from the test's parents | No import needed | Depends on the depth |

**Trade-off:** criterion 5 is checked by text until the convention rule of T9.28.

**Revisit when:** T9.28 enforces it.

## <a id="d26"></a>📜 D26: Narrowing the optional worker

**Chosen:** `assert worker is not None` · **Where:** [`tests/module/telemetry/telemetry/test_worker.py:69`](../../../tests/module/telemetry/telemetry/test_worker.py#L69) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `assert` | Fixes the mypy error and fails clearly | None noted |
| `cast`, a `type: ignore`, or `isinstance` | Also satisfy mypy | Hide the failure, or need the import |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d27"></a>📜 D27: A closed port for the probe test

**Chosen:** listen with a `StandInProxy` and close it first · **Where:** [`tests/module/qa/runner/doctor/probe/test_probe.py:110`](../../../tests/module/qa/runner/doctor/probe/test_probe.py#L110) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Close the stand-in | No socket code or fixed port | Another process could take the port |
| Bind a raw socket and close it | Simple | Socket code, same race |
| A fixed unused port | Simple | May be in use |

**Trade-off:** a tiny race.

**Revisit when:** the test flakes.

## <a id="d28"></a>📜 D28: Name of the stand-in's start method

**Chosen:** `listen` · **Where:** [`tests/module/qa/runner/doctor/probe/stand_in_proxy.py:31`](../../../tests/module/qa/runner/doctor/probe/stand_in_proxy.py#L31) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ `listen` | Says what it does | None noted |
| `open` | Short | The file-encoding convention reads it as opening a file |
| `initialize` | Lifecycle name | The stand-in is not a runnable |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d29"></a>📜 D29: How the silent stand-in waits

**Chosen:** read until the client closes; `close()` closes every connection · **Where:** [`tests/module/qa/runner/doctor/probe/stand_in_proxy.py:25`](../../../tests/module/qa/runner/doctor/probe/stand_in_proxy.py#L25) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Read until closed | No fixed delay, no hang if the probe leaves its writer open | The stand-in keeps a list of writers |
| Sleep a fixed time | Simple | Slows every run |

**Trade-off:** a few lines of bookkeeping.

**Revisit when:** not expected.

## <a id="d30"></a>📜 D30: A status of 0 in the doctor test

**Chosen:** a port bound by a socket that never listens · **Where:** [`tests/module/qa/runner/doctor/test_doctor.py:53-57`](../../../tests/module/qa/runner/doctor/test_doctor.py#L53-L57) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Held port | No other test can take it | The proxy is neither initialised nor closed |
| Probe a closed proxy's freed port | Realistic lifecycle | The port can be taken |
| A closed destination through a listening proxy | Real proxy | Answers 403 or 502, not 0 |

**Trade-off:** a less realistic proxy object.

**Revisit when:** `_probe` needs more of the proxy than its address.

## <a id="d31"></a>📜 D31: The allowed host in the doctor test

**Chosen:** reuse the threaded `StandInServer` of the e2e egress tests · **Where:** [`tests/module/qa/runner/doctor/test_doctor.py:17`](../../../tests/module/qa/runner/doctor/test_doctor.py#L17) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | No second stand-in server | A module test imports from the e2e tree |
| A bare listening socket, or an `asyncio` server | Local to the test | A second stand-in |

**Trade-off:** a cross-tree import (follow-up).

**Revisit when:** another module test needs it.

## <a id="d32"></a>📜 D32: Reading the doctor's source in a test

**Chosen:** `inspect.getfile(QaDoctor)` · **Where:** [`tests/module/qa/runner/doctor/test_doctor.py:29`](../../../tests/module/qa/runner/doctor/test_doctor.py#L29) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `inspect` | Reads the imported module, whatever the depth | Source-text checks are brittle |
| A path built from the test's parents | No import | Depends on the depth |

**Trade-off:** as in [D25](#d25).

**Revisit when:** T9.28 enforces the rule.

## <a id="d33"></a>📜 D33: Scripts for the listing tests

**Chosen:** each test writes its own small script and runs it with `sys.executable` · **Where:** [`tests/core/packaging/listing/test_listing.py:22`](../../../tests/core/packaging/listing/test_listing.py#L22) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ One per test | Each test shows its behaviour with a real child | A few more lines |
| One shared script with a mode variable | Less repetition | Behaviour is hidden |
| A stand-in process object | Fast | Not a real process |

**Trade-off:** verbosity.

**Revisit when:** not expected.

## <a id="d34"></a>📜 D34: The sleeping stand-in

**Chosen:** `exec sleep 30`, so the shell is replaced · **Where:** [`tests/packaging/pypi/test_environment.py:151`](../../../tests/packaging/pypi/test_environment.py#L151) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `exec` | Killing the process leaves no orphan holding the pipes | Grandchildren are not tested |
| A plain `sleep` child | Simple | The kill would leave it running |

**Trade-off:** the grandchild case of [D6](#d6) stays untested.

**Revisit when:** a listing script starts its own processes.

## <a id="d35"></a>📜 D35: Setting `TIMEOUT_S` in the listing test

**Chosen:** assign it on the class of a freshly loaded module · **Where:** [`tests/packaging/pypi/test_environment.py:153`](../../../tests/packaging/pypi/test_environment.py#L153) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Assign | Each load makes a new class, so nothing to restore | Wrong if the module were cached |
| `monkeypatch.setattr` | Restores | Not needed here |

**Trade-off:** relies on how the module is loaded.

**Revisit when:** loading becomes cached.

## <a id="d36"></a>📜 D36: The stderr stand-in

**Chosen:** write a valid but wrong JSON line to stderr before the real line · **Where:** [`tests/packaging/pypi/test_environment.py:133`](../../../tests/packaging/pypi/test_environment.py#L133) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrong JSON | Reading stderr, alone or merged, changes the result or fails the parse | Looks unlike a real warning |
| A non-JSON warning | Realistic | Catches fewer mistakes |

**Trade-off:** realism for strength.

**Revisit when:** not expected.

## <a id="d37"></a>📜 D37: The validator stand-in

**Chosen:** a new `_validator` helper taking the script's body · **Where:** [`tests/packaging/marketplace/test_check.py:159`](../../../tests/packaging/marketplace/test_check.py#L159) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ New helper | Existing helper and its tests unchanged, as the brief asked | Some chmod and path lines repeated |
| Generalise `_stand_in` | No repetition | Changes existing tests' helper |

**Trade-off:** small duplication.

**Revisit when:** a third variant appears.

## <a id="d38"></a>📜 D38: Setting `TIMEOUT_S` in the check test

**Chosen:** `monkeypatch` on one freshly loaded module, building the check from it · **Where:** [`tests/packaging/marketplace/test_check.py:540`](../../../tests/packaging/marketplace/test_check.py#L540) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One module | The change is seen by the check under test | Construction repeated |
| Use `_check` | Shorter | It loads another copy that would not see the change |
| Assign directly | Simple | No restore |

**Trade-off:** repetition.

**Revisit when:** `_check` accepts a module.

## <a id="d39"></a>📜 D39: The diagram of the new packaging README

**Chosen:** a flowchart of factory, initialise, run and close · **Where:** [`src/hscaffold/core/packaging/README.md:58-67`](../../../src/hscaffold/core/packaging/README.md#L58-L67) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart | Shows the steps and the two outputs directly | No class hierarchy, which the runnable README draws |
| Class or sequence diagram | Shows structure or order | Longer |

**Trade-off:** structure left out.

**Revisit when:** the feature holds more classes.

## <a id="d40"></a>📜 D40: The entry in the core README

**Chosen:** a row in the feature table and a line in the Structure tree · **Where:** [`src/hscaffold/core/README.md:43`](../../../src/hscaffold/core/README.md#L43) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Table and tree | A small edit that lists the feature | How it works diagram unchanged |
| Table row only | Smaller | Tree would be incomplete |
| Also a diagram node | Complete | Larger edit |

**Trade-off:** the row is not in alphabetical order (follow-up).

**Revisit when:** the follow-up is taken up.

## <a id="d41"></a>📜 D41: Wording of the Delivers row

**Chosen:** state that a non-zero exit raises nothing and the caller judges · **Where:** [`src/hscaffold/core/packaging/README.md:44`](../../../src/hscaffold/core/packaging/README.md#L44) · **Source:** fix of the review (K17 and K18)

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrite | True to the code, keeps the link to REQ-T06-03 | The folder serves that requirement only in part |
| Delete the row | No false claim | Drops the only link for the exit-code behaviour |
| Keep the wording with a caveat | Small edit | Keeps a claim that the engine decides |

**Trade-off:** a partial link (follow-up).

**Revisit when:** the README is next touched.

## <a id="d42"></a>📜 D42: The telemetry README diagram

**Chosen:** relabel the thread node and name the worker in step 4 · **Where:** [`src/hscaffold/module/telemetry/README.md:81`](../../../src/hscaffold/module/telemetry/README.md#L81) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Relabel | One diagram, same shape | The label alone carries the change |
| Generic node, prose only | No diagram change | Ownership not visible |
| A sequence diagram | Detailed | A second diagram |

**Trade-off:** little detail in the diagram.

**Revisit when:** the worker grows.

## <a id="d43"></a>📜 D43: The requirement in the telemetry README

**Chosen:** a Delivers row and a related-documentation link for REQ-T01-10 · **Where:** [`src/hscaffold/module/telemetry/README.md:49`](../../../src/hscaffold/module/telemetry/README.md#L49) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Row and link | The thread rule is visible in the overview, marked Proposed as in the specification | One more row |
| Only step 4 | Smaller | Easy to miss |

**Trade-off:** none of weight.

**Revisit when:** the requirement is confirmed.

## <a id="d44"></a>📜 D44: The QA README

**Chosen:** prose in step 9 and a tree entry for the probe folder · **Where:** [`src/hscaffold/module/qa/README.md:210-213`](../../../src/hscaffold/module/qa/README.md#L210-L213) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing list and tree | Keeps the shape | A long paragraph, and a D59 phrase to reword (follow-up) |
| A new subsection | Room to explain | Changes the shape |
| Tree entry only | Small | No explanation |

**Trade-off:** density.

**Revisit when:** the follow-up is taken up.

## <a id="d45"></a>📜 D45: The marketplace README

**Chosen:** describe the fixed command, the 120 s bound and the exit code, linking REQ-T06-03 and D47 · **Where:** [`packaging/marketplaces/README.md:131-135`](../../../packaging/marketplaces/README.md#L131-L135) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Behaviour level | What a reader needs | Its "orchestrator's fixed command" wording is inexact (follow-up) |
| Name the class only | Short | No bound or decision rule |
| Describe the code line by line | Complete | Duplicates the docstring |

**Trade-off:** detail stays in the code.

**Revisit when:** the follow-up is taken up.

## <a id="d46"></a>📜 D46: The packaging README

**Chosen:** name `RegistryListing` and its factory, say how the outputs are used, and link criterion 11 · **Where:** [`packaging/README.md:154-160`](../../../packaging/README.md#L154-L160) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the runnable | States what the requirement asks for | A longer step and table row |
| Keep the earlier wording | Short | Silent about the runnable |

**Trade-off:** length.

**Revisit when:** the listing moves.

## 🧐 Assumptions behind the choices

None.
