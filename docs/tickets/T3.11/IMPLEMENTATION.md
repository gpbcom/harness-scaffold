# 🎫 T3.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A screenshot taken twice gives identical files, and only the screenshots whose sources changed are redrawn ([TICKET.md](TICKET.md), REQ-T12-06, BR-F10-04).
- The command class holds no logic and calls a module, and Typer is imported only in `command/` ([`AGENT.md`](../../../AGENT.md)).
- At most five Python files per folder, one class per file, and no `Any` or `object` in an annotation (`files-per-folder`, `one-class-per-file` and `any-object` rules of [`AGENT.md`](../../../AGENT.md)).
- Models are Pydantic, each field has its own exception, and a model never logs (D37).
- A runnable subclasses `AsyncRunnable` and is built in a factory ([`src/hscaffold/module/spec/capture/browser/factory/factory.py`](../../../src/hscaffold/module/spec/capture/browser/factory/factory.py)).
- The interface is I-T12-01, with the `capabilities`, `initialize`, `capture` and `close` operations.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the command lives | `command/spec/gui/screenshots.py` | `command/spec/screenshots.py` as briefed | The path differs from the ticket and `mockups.py` stays apart |
| [📜 D2](#d2) | How captures run together | `gather` of attempts under a semaphore | A sequential loop, `TaskGroup` | An unavailable error does not cancel the others |
| [📜 D3](#d3) | Per-capture blocked list | `functools.partial` per capture | A shared list on the object | One more import, no shared state |
| [📜 D4](#d4) | Fixing the clock | `clock.set_fixed_time` | An init script that overrides `Date` | Tied to Playwright's API |
| [📜 D5](#d5) | Publishing a screenshot | Staging file then `os.replace`, per file | Writing in place | Not one transaction across all files |
| [📜 D6](#d6) | Writing the manifest | Temporary file in the folder, then `os.replace` | A fixed staging name, writing in place | A hidden `.tmp` name |
| [📜 D7](#d7) | The source digest | Mock-up bytes plus sorted JSON of kebab-case fields | NUL-separated fields, a dump of the config models | Engine version left out |
| [📜 D8](#d8) | Manifest validation | Before validator that builds, checks and sorts | After validator | Items are validated by hand |
| [📜 D9](#d9) | Exit code for a missing mock-up | A `MISSING_SUFFIX` shared by message and check | A separate count, any problem fails | Exit code coupled to message ending |
| [📜 D10](#d10) | Branching on the capture outcome | `match`/`case` in `_settle` | An `isinstance` chain | One more helper |
| [📜 D11](#d11) | Aliases of the new models | `alias_generator` to kebab-case with `populate_by_name` | The `validate_by_alias` flags of `HarnessSection` | Tests accept both key styles |
| [📜 D12](#d12) | Defaults of the capture settings | Read from `model_fields[...].default` | Repeated literals, `ClassVar` defaults | None beyond the brief |
| [📜 D13](#d13) | Reading the PNG and its digest | `Path.read_bytes` | `open(path, "rb")` | Whole file in memory |
| [📜 D14](#d14) | Cleaning up after a failed capture | Remove the output on any failure | Only on refusals | Broad `except Exception` and re-raise |
| [📜 D15](#d15) | Typing the Playwright options | `Dict[str, JsonValue]` with one `type: ignore` | `Dict[str, object]` | One ignore comment |
| [📜 D16](#d16) | Documentation of publish and personal data | README says what the code does | Describe stronger guarantees | The gap is stated |

## <a id="d1"></a>📜 D1: Where the command lives

**Chosen:** `command/spec/gui/screenshots.py` · **Where:** [`src/hscaffold/command/spec/gui/screenshots.py`](../../../src/hscaffold/command/spec/gui/screenshots.py#L17) · **Source:** K14, reported after the first choice

| Option | For | Against |
| --- | --- | --- |
| ✅ A `gui/` sub-folder | The folder keeps five files, as `files-per-folder` demands | The path differs from the ticket and the plan; `mockups.py` stays in `command/spec/` because `spec.py` imports it |
| `command/spec/screenshots.py` as briefed | Matches the ticket | The folder would hold six files and the convention test fails |
| Move `mockups.py` into `gui/` too | The group lives in one folder | Needs a change to `spec.py`, which this task did not own |

**Trade-off:** no test imports the new module path directly, so the difference costs nothing now.

**Revisit when:** the follow-up that moves `SpecMockupsCommand` into `gui/` is done. The registration at [`src/hscaffold/command/spec/mockups.py:76-79`](../../../src/hscaffold/command/spec/mockups.py#L76-L79) calls `register` before `add_typer`, because Typer copies the group when it is added.

## <a id="d2"></a>📜 D2: How captures run together

**Chosen:** one `_attempt` per request, gathered under `asyncio.Semaphore(limit)` · **Where:** [`src/hscaffold/module/spec/capture/capture.py:103`](../../../src/hscaffold/module/spec/capture/capture.py#L103) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `gather` plus a semaphore | Keeps the order of the requests, bounds how many run at once | `SECaptureUnavailableError` ends the run without cancelling the other tasks |
| A sequential loop | Simple | Gives up the `limit` of the interface |
| `asyncio.TaskGroup` | Cancels siblings on failure | Not chosen by the worker, reason not recorded |
| `gather(return_exceptions=True)` | Collects every error | Would hide an unavailable tool as an outcome |

**Trade-off:** the cost shows in the follow-up about staging files left by an unavailable error.

**Revisit when:** the staging cleanup follow-up is taken.

## <a id="d3"></a>📜 D3: Per-capture blocked list

**Chosen:** `partial(self._route, blocked)` per capture · **Where:** [`src/hscaffold/module/spec/capture/browser/browser.py:212`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L212) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `partial` | Captures run concurrently on one browser, so each needs its own list | None found |
| A shared `self.blocked_requests`, as `MockupBrowser` has | Same as the mock-up browser | Mixes the blocked URLs of concurrent captures |
| A nested closure | Short | Nested functions are forbidden |

**Trade-off:** none worth naming.

**Revisit when:** captures stop sharing a browser.

## <a id="d4"></a>📜 D4: Fixing the clock and the random numbers

**Chosen:** `context.clock.set_fixed_time` and a seeded `Math.random` init script · **Where:** [`src/hscaffold/module/spec/capture/browser/browser.py:75`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L75) and [`:370`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L370) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `set_fixed_time` and a mulberry32 seed | Playwright's own API, so timers still run; repeatable `Math.random` for REQ-T12-06 | Tied to the Playwright version |
| An init script overriding `Date` | Independent of Playwright | Stops timers, and is more fragile |
| `clock.install` | Controls time fully | Not chosen by the worker, reason not recorded |

**Trade-off:** a Playwright upgrade could change the clock API.

**Revisit when:** Playwright changes `clock`.

## <a id="d5"></a>📜 D5: Publishing a screenshot

**Chosen:** a staging file per capture, then `os.replace`, unless the bytes are equal · **Where:** [`src/hscaffold/module/spec/screenshot/file/file.py:46`](../../../src/hscaffold/module/spec/screenshot/file/file.py#L46) · **Source:** plan, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Per file whole, one manifest write | A failed capture never leaves a partial PNG; an unchanged file keeps its mtime | Not one transaction across all PNGs |
| A true all-or-none publish | Stronger guarantee | More code, not asked for; no worker built it |
| Stage all and move at the end | Same | Same |

**Trade-off:** the README ([`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md)) says exactly this, so no reader is promised more.

**Revisit when:** a run must be atomic.

## <a id="d6"></a>📜 D6: Writing the manifest

**Chosen:** `tempfile.mkstemp` in the target folder, then `os.replace` · **Where:** [`src/hscaffold/module/spec/screenshot/manifest/manifest.py:93`](../../../src/hscaffold/module/spec/screenshot/manifest/manifest.py#L93) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ A unique temporary file | Never collides with a parallel run; the old file stays intact on failure | A hidden `.tmp` name |
| A fixed staging name | Predictable | Collides between runs |
| Writing in place | Simplest | A failure leaves a torn file |

**Trade-off:** a killed run can leave a temporary file.

**Revisit when:** TKT-27 style cleanup is needed for it. Open point: nobody measured how often.

## <a id="d7"></a>📜 D7: The source digest

**Chosen:** the mock-up bytes, then `json.dumps(sort_keys=True)` of kebab-case fields · **Where:** [`src/hscaffold/module/spec/screenshot/source/source.py:38`](../../../src/hscaffold/module/spec/screenshot/source/source.py#L38) · **Source:** K12, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Sorted JSON | Deterministic; leaves `timeout_s` out explicitly | The engine and browser version are not in it |
| Fields separated by NUL bytes | Compact | Less readable |
| `model_dump` of the config models | Less code | Would pull in fields that must not count, such as the timeout |

**Trade-off:** E-F10-04 lists the engine version among the sources, REQ-T12-06 asks that another machine not make every screenshot stale. The plan settled it in favour of the second, and the manifest records the browser and system. The review lists it as a follow-up question to the owner.

**Revisit when:** the owner answers that question.

## <a id="d8"></a>📜 D8: Validating the manifest and its entries

**Chosen:** a `mode="before"` `validate_entries` that builds each item, checks distinct paths and sorts; `with_entries` re-validates with `model_validate` · **Where:** [`src/hscaffold/model/module/spec/screenshot/manifest/manifest.py:65`](../../../src/hscaffold/model/module/spec/screenshot/manifest/manifest.py#L65) and [`:105`](../../../src/hscaffold/model/module/spec/screenshot/manifest/manifest.py#L105) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Before validator | Keeps `SEScreenshotManifestInvalidEntries` on the field and the `validate_<field>`, `mode="before"` rule | Items are validated by hand |
| An after `model_validator` or `field_validator` | Pydantic builds the items | Moves the exception away from the field |
| `model_copy(update=...)` in `with_entries` | Short | Skips the validators, so no sort or check |

**Trade-off:** more code in the validator.

**Revisit when:** the model rules allow an after validator for a field.

## <a id="d9"></a>📜 D9: Exit code for a missing mock-up

**Chosen:** `MISSING_SUFFIX` shared by the problem text and the check · **Where:** [`src/hscaffold/module/spec/screenshot/screenshot.py:69`](../../../src/hscaffold/module/spec/screenshot/screenshot.py#L69) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ A shared suffix | Keeps the pinned return type of `screenshot_targets` | Couples the exit code to the end of the message |
| A separate missing count | Explicit | Changes the pinned signature |
| Any problem fails | Simple | Other problems are not failures |

**Trade-off:** changing the message text must keep the suffix.

**Revisit when:** `screenshot_targets` may change its return type.

## <a id="d10"></a>📜 D10: Branching on the capture outcome

**Chosen:** `match`/`case` in `_settle` · **Where:** [`src/hscaffold/module/spec/screenshot/screenshot.py:286`](../../../src/hscaffold/module/spec/screenshot/screenshot.py#L286) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `match`/`case` | Flat branching, a small `screenshots()` | One more helper |
| An `isinstance` chain | No new construct | Nested and longer |
| Publishing inline in `screenshots()` | No helper | A long method |

**Trade-off:** a helper to read.

**Revisit when:** a third outcome type appears.

## <a id="d11"></a>📜 D11: Aliases of the new models

**Chosen:** `alias_generator` turning underscores into hyphens, with `populate_by_name` · **Where:** [`src/hscaffold/model/module/spec/capture/request/request.py:57`](../../../src/hscaffold/model/module/spec/capture/request/request.py#L57) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Generator plus `populate_by_name` | Matches the interface text, and D38 kebab-case keys; tests accept both styles | Both key styles are accepted |
| The `validate_by_alias` and `validate_by_name` flags as in `HarnessSection` | Same as the config sections | Not chosen, reason not recorded |

**Trade-off:** `DeviceConfig` is not so lenient, so tests build it with `model_validate` and kebab-case keys (K02, K05).

**Revisit when:** the models move to the flags of `HarnessSection`.

## <a id="d12"></a>📜 D12: Defaults of the capture settings

**Chosen:** `cls.model_fields[...].default` when a value is `None` · **Where:** [`src/hscaffold/model/core/config/interface/capture/config.py:47`](../../../src/hscaffold/model/core/config/interface/capture/config.py#L47) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_fields` default | Written once, as `DeviceConfig` does | None found |
| Literals in each validator | Obvious | Repeated |
| `ClassVar` defaults | Named | Adds constants beyond the brief |

The same task made `validate_engine` accept an enum member or a stripped string and return the member, as `validate_kind` does ([`src/hscaffold/model/core/config/interface/config.py:228`](../../../src/hscaffold/model/core/config/interface/config.py#L228)), instead of letting Pydantic coerce, to give the `SEInterfaceConfigInvalidEngine` message and action. The cost is code that repeats `validate_kind`.

**Trade-off:** `re.match` with `$` was used for the patterns, which accepts a trailing newline. K09 used `re.fullmatch` for the digest ([`result.py:127`](../../../src/hscaffold/model/module/spec/capture/result/result.py#L127)); the review lists the config validators as a follow-up.

**Revisit when:** that follow-up is done.

## <a id="d13"></a>📜 D13: Reading the PNG and its digest

**Chosen:** `Path.read_bytes` · **Where:** [`src/hscaffold/module/spec/capture/browser/browser.py:134`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L134) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `read_bytes` | The `file-encoding` convention test flags `open()` without an encoding, even in binary mode | Reads the whole file |
| `open(path, "rb")` with a partial read | Reads only the header | Fails the convention test |

**Trade-off:** a screenshot is small, so the memory cost is accepted.

**Revisit when:** the convention test accepts binary mode.

## <a id="d14"></a>📜 D14: Cleaning up after a failed capture

**Chosen:** any failure inside `capture` removes the output and re-raises · **Where:** [`src/hscaffold/module/spec/capture/browser/browser.py:336`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L336) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Remove on any failure | No partial file can stay | A broad `except Exception`, allowed here because it re-raises |
| Remove only for refusals | Narrower | A timeout could leave a file |

**Trade-off:** none beyond the broad catch.

**Revisit when:** a failure must keep its file for diagnosis.

## <a id="d15"></a>📜 D15: Typing the Playwright options

**Chosen:** `Dict[str, JsonValue]` with `# type: ignore[arg-type]` at `new_context` · **Where:** [`src/hscaffold/module/spec/capture/browser/browser.py:170`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L170) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `JsonValue` plus one ignore | One helper builds all options | One ignore comment |
| `Dict[str, object]` | Honest | Refused by the `any-object` rule |
| One typed keyword per option | No ignore | Options scattered |

**Trade-off:** one ignore.

**Revisit when:** Playwright types its context options as a `TypedDict` the code can use.

## <a id="d16"></a>📜 D16: Test typing and README honesty

**Chosen:** the recorded tuples are `Tuple[str, str, str, bool, str]` then `Optional[str]` for screen, device and theme ([`tests/command/spec/screenshot/test_command.py:92`](../../../tests/command/spec/screenshot/test_command.py#L92)); the README names the real callers and says `BrowserCapture` refuses personal data · **Where:** [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) · **Source:** K07, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact tuple type, README true to the code | Passes `any-object`; the README matches `browser.py` | Must change when the recorded fields change |
| `Tuple[object, ...]` | Short | Refused by `any-object` |
| Claim the models refuse personal data | Sounds complete | False: the check lives in the browser capture |

The other small choices follow the same line: `Type[StrEnum]` for enum parameters in the tests (K02, K03), `model_validate` to build config models in the tests (K02, K05), a separate `gui.capture` test beside the `gui.adopt` one (K08), one table row per capture key in the config README and `CaptureConfig` as its own class in its diagram (K15), a Mermaid sequence diagram for the flow (K17), and a sub-folder `gui` in the command README (K18). Each keeps a document or a test in step with the code, at the cost of more lines.

**Trade-off:** more lines to keep in step.

**Revisit when:** the recorded fields or callers move.

## 🧐 Assumptions behind the choices

None.
