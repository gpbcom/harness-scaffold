# 🎫 T9.24: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One `AsyncRunnable` on `httpx.AsyncClient` sends every HTTP request once ([D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)).
- The HTTP client holds no hand-written retry loop and no HTTP error mapping, and its retry values are data ([REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).
- Each client retries as it did before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- No log or error holds an address, a header or a body ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- The Git host and project-tool adapters stay synchronous until T9.25 and T9.26 ([TICKET.md](TICKET.md)).
- Log at ERROR before each raise, lazy log arguments, no dataclass or nested function workaround ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How synchronous adapters keep working | `_send` runs `asyncio.run` | Make every adapter a coroutine now | `_send` cannot run inside a loop |
| [📜 D2](#d2) | How coroutines call those adapters | `asyncio.to_thread` | Call them directly | Many call sites change |
| [📜 D3](#d3) | Where the error mapping lives | `AdapterCallGuard` subclass | Change `core/call` | One more class |
| [📜 D4](#d4) | How the asked wait reaches the guard | `wait_s` on the error families | A wait in the client | Two model files change |
| [📜 D5](#d5) | Where retry values live | One entry per adapter id, constants kept | Edit every client subclass | Values held twice |
| [📜 D6](#d6) | How a retried rate limit is logged | ERROR, then raise | Change the `raise-log` scanner | An ERROR line per recovered limit |
| [📜 D7](#d7) | How library logs are silenced | A per-task filter | Set the library log levels | A filter class of our own |
| [📜 D8](#d8) | Proxy variables | A `trust_env` input | One fixed behaviour | An input the specifications do not list |
| [📜 D9](#d9) | How the package index imports the exchange | Run with the project installed | Stay on the standard library | The publish jobs install dependencies |
| [📜 D10](#d10) | How `_overrides` becomes safe | Make it and `_apply` async | Thread the whole of `_apply` | Two signatures change |
| [📜 D11](#d11) | The guard's failure callable | `functools.partial` | A lambda | One more import |
| [📜 D12](#d12) | Typed tests of coercion | `model_validate` | `# type: ignore` | Tests skip the constructor |
| [📜 D13](#d13) | Callers in the `core/http` README | Links and method names | Links only | Names can go stale |
| [📜 D14](#d14) | The `call-retry` table | One row per adapter | A prose paragraph | A repeated link |
| [📜 D15](#d15) | Where the wait is explained in `conf` | A paragraph after the table | A column | The reader reads the paragraph |
| [📜 D16](#d16) | Adapter calls in module READMEs | A sentence in existing passages | A new section | A short sentence |
| [📜 D17](#d17) | Board move steps | State the direct call | Move the thread claim to the sync passage | The sync threads are not described |
| [📜 D18](#d18) | The adapter README's two entry points | Describe both | Describe the async one only | One more sentence |
| [📜 D19](#d19) | Making the guard findable | A class table row | Prose only | One more row |
| [📜 D20](#d20) | The `wait_s` paragraph of the `pm` README | Edit the paragraph | A new sub-section | No diagram |
| [📜 D21](#d21) | Depth of the `client.py` link | Four parent steps | Five parent steps | None |
| [📜 D22](#d22) | The "It installs nothing" sentence | Say what is installed | Keep the sentence | A longer sentence |

## <a id="d1"></a>📜 D1: How synchronous adapters keep working

**Chosen:** keep `_send` with the same signature, running the asynchronous path with `asyncio.run` · **Where:** [`src/hscaffold/extension/adapter/http/client.py:323`](../../../src/hscaffold/extension/adapter/http/client.py#L323) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `_send` over `_send_async` | One path for transport and retries, and no client subclass changes | It raises inside a running event loop |
| Make the adapter methods coroutines now | No nested event loop | It is the work of T9.25 and T9.26 |

**Trade-off:** a synchronous call from a coroutine must go through a thread ([D2](#d2)).

**Revisit when:** T9.25 and T9.26 make the adapter methods coroutines.

## <a id="d2"></a>📜 D2: How coroutines call synchronous adapter methods

**Chosen:** every coroutine calls them through `asyncio.to_thread` · **Where:** [`src/hscaffold/module/ticket/start/rule/team/team.py:246`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L246) · **Source:** the person's plan change, in [PROGRESS.md](PROGRESS.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ `asyncio.to_thread` at each coroutine caller | `_send` never runs inside a loop, and the loop is not blocked | Callers in many modules change, several files outside the first plan |
| Call the methods directly | No change to the callers | `asyncio.run` fails inside a running event loop |

**Trade-off:** a wider diff, and thread calls that later tickets remove.

**Revisit when:** T9.25 and T9.26 are done.

## <a id="d3"></a>📜 D3: Where the adapter error mapping lives

**Chosen:** `AdapterCallGuard`, a small `AsyncCallGuard` subclass given a callable that builds the error · **Where:** [`src/hscaffold/extension/adapter/http/guard.py:15`](../../../src/hscaffold/extension/adapter/http/guard.py#L15) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass in `extension/adapter/http/` | Leaves T9.16's `core/call` unchanged and takes the mapping out of the client, as REQ-T01-09 asks | One more class |
| Use `AsyncCallGuard` as it is | No new class | It builds its target from `(cause, action)`, but adapter errors also need the adapter id and operation |

**Trade-off:** a class of one override.

**Revisit when:** the guard of `core` can take an error builder itself.

## <a id="d4"></a>📜 D4: How the wait a service asks for reaches the guard

**Chosen:** a `wait_s` attribute, `None` by default, on `SEGitHostError` and `SEProjectToolError`; each client still computes its own wait · **Where:** [`src/hscaffold/extension/adapter/http/client.py:301`](../../../src/hscaffold/extension/adapter/http/client.py#L301) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `wait_s` on the families | REQ-T01-09 criterion 7 proposes it, and Retry-After, GitHub's reset and Trello's growing wait are kept | Two model files outside the ticket's areas change |
| Let the policy's `wait-s` and `factor` compute every wait | No attribute | The waits the services ask for would be lost, against D47 |

**Trade-off:** only the entry's attempts and longest wait act on the retries, since the client always passes a wait.

**Revisit when:** a client can express its wait entirely as policy data.

## <a id="d5"></a>📜 D5: Where each client's retry values live

**Chosen:** one `http.<adapter id>` entry per id, with the subclasses and their `ClassVar`s unedited and a test that checks they agree; GitLab's two clients share `http.gitlab` · **Where:** [`src/hscaffold/conf/app.yaml:8548`](../../../src/hscaffold/conf/app.yaml#L8548) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Entries plus unchanged subclasses | Small change, existing tests still read the constants | The values are held twice |
| Edit the Git host and project-tool subclasses to drop their constants | One source for each value | Widens the ticket into files its areas do not name |

**Trade-off:** duplication held by [`tests/extension/adapter/http/test_client.py:194`](../../../tests/extension/adapter/http/test_client.py#L194). The GitLab project-tool client keeps its own 2 s wait through `retry_wait_s`, while the shared entry says 1.0.

**Revisit when:** T9.25 and T9.26 rewrite the subclasses.

## <a id="d6"></a>📜 D6: How a retried rate limit is logged

**Chosen:** `_attempt` logs at ERROR and then raises `self._limited(...)`; `_limited` logs only at DEBUG · **Where:** [`src/hscaffold/extension/adapter/http/client.py:428-429`](../../../src/hscaffold/extension/adapter/http/client.py#L428-L429) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ ERROR in `_attempt` | The `raise-log` rule holds with one ERROR per raise | A recovered rate limit writes an ERROR line beside the guard's WARNING |
| Build through `_unsupported` | The existing helper logs | A log is still needed at the raise for the rule |
| Change the `raise-log` scanner to accept `_limited` | No noisy line | Not allowed |

**Trade-off:** noisier logs for a rule that stays simple.

**Revisit when:** the follow-up on recovered rate limits is taken ([EXPLAIN.md](EXPLAIN.md)).

## <a id="d7"></a>📜 D7: How the logs of the HTTP library are silenced

**Chosen:** a filter on the `httpx` and `httpcore` loggers that drops only the records of the sending task, through a context variable · **Where:** [`src/hscaffold/core/http/exchange/filter/filter.py:81`](../../../src/hscaffold/core/http/exchange/filter/filter.py#L81) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Per-task filter | Those libraries log addresses and headers, and another user of `httpx` keeps its own records | A class of our own, added and removed around each send |
| Raise the level of the library loggers | Less code | It would silence every user of `httpx` in the process |

**Trade-off:** more code for REQ-T08-03 without a global side effect. A record a library writes from another logger than the six listed would not be dropped.

**Revisit when:** `httpx` or `httpcore` changes its logger names.

## <a id="d8"></a>📜 D8: Whether the proxy variables apply

**Chosen:** a `trust_env` input, `False` by default, `True` for the adapter client and the package index · **Where:** [`src/hscaffold/core/http/exchange/exchange.py:55`](../../../src/hscaffold/core/http/exchange/exchange.py#L55) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ An input per request | Keeps today's behaviour: `urllib` honoured the proxy variables and `http.client` read none | The specifications list no such input |
| Always trust the environment | No input | The screen links and probe would start using a proxy |
| Never trust the environment | No input | Adapters behind a proxy would stop working |

**Trade-off:** one extra field on the model.

**Revisit when:** the specifications say one behaviour for every request.

## <a id="d9"></a>📜 D9: How the package index uses the exchange

**Chosen:** the three `Exists` steps run the script with `uv run --locked --no-dev python` · **Where:** [`.github/workflows/release.yml:244`](../../../.github/workflows/release.yml#L244) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Install the project | The script imports `HttpExchange`, as REQ-T01-10 criterion 5 asks, and the metadata step already runs this way | Jobs that hold `id-token: write` now install locked dependencies |
| Keep `--no-project` and `urllib` | The job installs nothing | The package index would not send through the exchange |

**Trade-off:** more installed code in a publishing job, hash-checked by [`uv.lock`](../../../uv.lock). An unexpected status raises the family base `SEHttpError` ([`packaging/pypi/index.py:148`](../../../packaging/pypi/index.py#L148)).

**Revisit when:** publication needs a job that installs nothing.

## <a id="d10"></a>📜 D10: How `_overrides` moves off the event loop

**Chosen:** `_overrides` and `_apply` become async and only `rule.force` runs in a thread · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:319`](../../../src/hscaffold/module/ticket/group/run/run.py#L319) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Two private methods async | `StartRule.force` stays synchronous for its callers and tests | Two private signatures change |
| Run the whole of `_apply` in a thread | One change | It breaks `asyncio.ensure_future` in `_start` |
| Make `StartRule.force` async | Async all the way | Changes its tests and the interface of `rule.py` |

**Trade-off:** small signature changes inside one class.

**Revisit when:** `StartRule.force` becomes a coroutine with the adapters.

## <a id="d11"></a>📜 D11: What the guard calls on a failed exchange

**Chosen:** `functools.partial(self._unreachable, operation)` · **Where:** [`src/hscaffold/extension/adapter/http/client.py:448`](../../../src/hscaffold/extension/adapter/http/client.py#L448) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `partial` | No nested callable in the client | One more import |
| A lambda | No import | A nested callable |
| A nested function | Readable | Forbidden |

**Trade-off:** one import.

**Revisit when:** the guard passes the operation to its failure callable.

## <a id="d12"></a>📜 D12: How the tests pass raw input to the model

**Chosen:** the coercion cases go through `HttpRequest.model_validate`, and direct constructor calls use `HttpMethod` members · **Where:** [`tests/model/core/http/request/test_request.py:66`](../../../tests/model/core/http/request/test_request.py#L66) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | Runs the same validators and suppresses no type error | Those cases do not go through the constructor |
| `# type: ignore` on each call | Tests the constructor | Suppresses type errors |
| Widen the field types | No trick in the test | Outside the task's files and differs from the planned interface |

**Trade-off:** constructor coverage of coercion for clean type checking.

**Revisit when:** the model's field types change.

## <a id="d13"></a>📜 D13: How the `core/http` README names its callers

**Chosen:** each caller with a link to its file and, where there is one, the method that builds the exchange · **Where:** [`src/hscaffold/core/http/README.md:49-50`](../../../src/hscaffold/core/http/README.md#L49-L50) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Links and method names | A reader reaches the call site and can confirm the claim | Method names go stale on a refactor |
| Links only | Less to maintain | Less precise |
| A list without links | Shortest | Nothing to follow |

**Trade-off:** upkeep for precision.

**Revisit when:** a method named there is renamed.

## <a id="d14"></a>📜 D14: The shape of the `call-retry` table in `conf`

**Chosen:** one row per `http.<adapter id>` entry, each with the same REQ-T01-09 link in "Used by" · **Where:** [`src/hscaffold/conf/README.md:193`](../../../src/hscaffold/conf/README.md#L193) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ One row per entry | Keeps the section's table and each row can be checked against [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Repeats the link nine times |
| One prose paragraph | Shorter | Cannot be checked line by line |
| A second table per family | Groups by family | Breaks the one table of the section |

**Trade-off:** repetition.

**Revisit when:** the entries grow enough to need a generated table.

## <a id="d15"></a>📜 D15: Where the rate-limit wait is explained in `conf`

**Chosen:** one paragraph after the table · **Where:** [`src/hscaffold/conf/README.md:203`](../../../src/hscaffold/conf/README.md#L203) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ A paragraph | The table keeps its six columns | The reader has to read on |
| A column per row | Beside each value | Widens the table |
| A note inside each row | Local | Repeats itself |

**Trade-off:** one paragraph to read.

**Revisit when:** the clients' waits differ in ways a column would show better.

## <a id="d16"></a>📜 D16: How the module READMEs describe adapter calls

**Chosen:** a sentence on `to_thread`, `HttpExchange` and `AdapterCallGuard` in the existing passages · **Where:** [`src/hscaffold/module/ticket/README.md:1152`](../../../src/hscaffold/module/ticket/README.md#L1152), [`src/hscaffold/module/qa/README.md:604`](../../../src/hscaffold/module/qa/README.md#L604), [`src/hscaffold/module/lifecycle/README.md:321`](../../../src/hscaffold/module/lifecycle/README.md#L321) and [`src/hscaffold/module/board/README.md:277`](../../../src/hscaffold/module/board/README.md#L277) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ A sentence in place | Smallest change that keeps each README's structure | Short, and relies on the adapter docs |
| A new "Adapter calls" section per module | Fuller | Four near-copies |
| Change only the board README | Less work | The other three would not describe the new wiring |

**Trade-off:** brevity.

**Revisit when:** T9.25 and T9.26 remove the threads.

## <a id="d17"></a>📜 D17: The board's move steps

**Chosen:** say the move calls the adapter directly, and drop the `to_thread` claim there · **Where:** [`src/hscaffold/module/board/README.md:277`](../../../src/hscaffold/module/board/README.md#L277) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ State the direct call | Accurate for `BoardMove`, `WaitingMove`, `ParentMove` and `BoardClosing` | The threads of `BoardSync` are not described in this README |
| Move the claim to the sync passage | Describes the sync threads | Not done, and kept as a follow-up |

**Trade-off:** a small gap in the README.

**Revisit when:** the follow-up is taken.

## <a id="d18"></a>📜 D18: The two entry points in the adapter README

**Chosen:** describe `_send` as running `_send_async` with `asyncio.run`, and coroutines calling it through `asyncio.to_thread` · **Where:** [`src/hscaffold/extension/adapter/README.md:100-101`](../../../src/hscaffold/extension/adapter/README.md#L100-L101) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe both | Matches the code's two entry points | One more sentence |
| Document only the async path | Shorter | Leaves out the entry that callers use today |

**Trade-off:** none of note.

**Revisit when:** `_send` is removed.

## <a id="d19"></a>📜 D19: Where the adapter README names the guard

**Chosen:** a row for `AdapterCallGuard` in the `http/` class table · **Where:** [`src/hscaffold/extension/adapter/README.md:70`](../../../src/hscaffold/extension/adapter/README.md#L70) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ A table row | The table lists every class of the folder | One more row |
| Prose only | Shorter | Harder to find |

**Trade-off:** none of note.

**Revisit when:** the folder's classes change.

## <a id="d20"></a>📜 D20: The `wait_s` paragraph of the project-tool models README

**Chosen:** replace the sentence saying nothing sets `wait_s` with how `HttpClient._limited` sets it and the guard sleeps, capped at `wait-s-max` · **Where:** [`src/hscaffold/model/extension/adapter/pm/README.md:148-158`](../../../src/hscaffold/model/extension/adapter/pm/README.md#L148-L158) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit the paragraph | Keeps the README's shape, minimal change | No diagram of the wait |
| A new sub-section | More room | A larger change |
| Keep the old sentence | No work | It became false |

**Trade-off:** a short description.

**Revisit when:** the wait stops travelling on the error.

## <a id="d21"></a>📜 D21: The depth of the link to `client.py`

**Chosen:** four parent steps from the `pm` folder, as the neighbouring `guard.py` link · **Where:** [`src/hscaffold/model/extension/adapter/pm/README.md:148-158`](../../../src/hscaffold/model/extension/adapter/pm/README.md#L148-L158) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Four steps | Consistent with the same README | None |
| Five steps | None | Resolves to the wrong folder |

**Trade-off:** none.

**Revisit when:** the folder moves.

## <a id="d22"></a>📜 D22: The "It installs nothing" sentence of the workflows README

**Chosen:** say that the `Exists` step installs the locked runtime dependencies from PyPI, hash-checked by [`uv.lock`](../../../uv.lock), and nothing from the test index · **Where:** [`.github/workflows/README.md:453`](../../../.github/workflows/README.md#L453) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Say what is installed | True for a job that holds `id-token: write` | Longer |
| Keep "It installs nothing" and name only the script | Shorter | It is no longer true |

**Trade-off:** a longer sentence. Section 12 was not changed, and adding the sentence there is a follow-up.

**Revisit when:** the job's steps change.

## 🧐 Assumptions behind the choices

None.
