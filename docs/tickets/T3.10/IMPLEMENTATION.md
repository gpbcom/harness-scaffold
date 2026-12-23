# 🎫 T3.10: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A mock-up is kept only if a headless browser opens it with no console error and its visible text holds no real-looking personal data; a second run changes no file; a file is written whole or not at all (acceptance criteria 1 to 4 and 7 of [TICKET.md](TICKET.md)).
- A command class holds no logic, Typer stays in `command/`, and the layers go `command` then `module` then `engine` ([`AGENT.md`](../../../AGENT.md), D54).
- One class per file, no module-level code, no `@classmethod` or `@staticmethod`, and async methods after sync ones ([`AGENT.md`](../../../AGENT.md), enforced by `tests/convention/`).
- Data goes in YAML catalogues of [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), and enum values and non-Python file names are kebab-case (D38).
- Every validator of a model raises its own exception, and models never log (D37).
- A coroutine runs through `asyncio.run` in tests, with no async test (`async-test` convention).
- A personal datum is never logged ([`AGENT.md`](../../../AGENT.md), Logging).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | One browser pass for a whole run | `_settle` stages, scans, renders and writes in one pass | A browser run per file | A long method |
| [📜 D2](#d2) | How the files are written | Temporary file in the target folder, then replace; skip identical bytes | Fixed staging name, always replace | One extra read |
| [📜 D3](#d3) | How the stamp is read and rewritten | Regexes on our own tags | `html.parser` | Only our tags are seen |
| [📜 D4](#d4) | How the visible text is found | Regex tokenizer in one class | `HTMLParser` subclass | Looser on malformed HTML |
| [📜 D5](#d5) | How remote requests are stopped | `context.route`, fresh context per file | `page.route`, one shared context | Browser start cost |
| [📜 D6](#d6) | Parallel agents | `Semaphore` and `gather`, a failed agent returns `None` | `TaskGroup` | Other exceptions still stop the run |
| [📜 D7](#d7) | The pipeline's data | Index-keyed dicts | A holder class or mutating `Mockup` | Less obvious data flow |
| [📜 D8](#d8) | Browser check time | Up front, before any drawing | Let the first render fail | One more Chromium start |
| [📜 D9](#d9) | Agent call | Copy the `TicketAgent` structure | Reuse `TicketAgent.ask` | Some duplication |
| [📜 D10](#d10) | Error file name | `spec_mockup_errors.py` | `mockup_errors.py` | Differs from the brief |
| [📜 D11](#d11) | Privacy model keys | `alias_generator` with by-name population | `Field(alias=...)` | `model_dump` uses aliases |
| [📜 D12](#d12) | Reading the states table | Hand-split cells, a bad row drops its page | Markdown parser, keep valid rows | No escaped pipe |
| [📜 D13](#d13) | Brief placeholder | Post-fill replace of the underscore name | Edit the template or the renderer | A special case |
| [📜 D14](#d14) | CI browser | A step in the main job | Cache, or the install step | A download per run |
| [📜 D15](#d15) | Test stand-in agent | `python -c` import | A `__main__` script | Runs by import |

## <a id="d1"></a>📜 D1: One browser pass for a whole run

**Chosen:** `_settle` scans, stages, renders in one browser run, writes and cleans up in one `try/finally`, returning the unclean pages · **Where:** [`src/hscaffold/module/spec/mockup/mockup.py:363`](../../../src/hscaffold/module/spec/mockup/mockup.py#L363) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ One pass | One browser launch per pass; one place guarantees the staging files are removed | A long method |
| Separate scan, stage and render methods | Shorter methods | The cleanup would be spread over several |
| A browser run per file | Simple | A Chromium start per file |

**Trade-off:** a long method for one launch and one cleanup.

**Revisit when:** `_settle` grows another step, or runs hit the browser limit.

## <a id="d2"></a>📜 D2: How the files are written

**Chosen:** `tempfile.mkstemp` in the target folder then `os.replace`, and no write when the target already has the same bytes · **Where:** [`src/hscaffold/module/spec/mockup/file/file.py:145`](../../../src/hscaffold/module/spec/mockup/file/file.py#L145) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `mkstemp` and replace | A unique name avoids collisions between writers; whole or nothing (criterion 7) | A temporary file in the folder while it runs |
| Fixed `staging_path` name | Predictable | Collides between concurrent writers (it stays for the renderer) |
| Always replace | One less read | Changes the mtime on a second run, against criterion 2 |

**Trade-off:** one read per file for an unchanged mtime.

**Revisit when:** files become large enough for the read to matter.

## <a id="d3"></a>📜 D3: How the stamp is read and rewritten

**Chosen:** precise regexes on the exact tag form the class writes · **Where:** [`src/hscaffold/module/spec/mockup/file/file.py:34-36`](../../../src/hscaffold/module/spec/mockup/file/file.py#L34-L36) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Regexes | The text stays byte-identical, so stamping again is idempotent | Sees only our own tags |
| `html.parser` | Stricter | Gives no offsets to rewrite without re-serialising the page |

**Trade-off:** a hand-written tag form that the class must keep writing the same way.

**Revisit when:** a stamp needs a tag the form does not cover.

## <a id="d4"></a>📜 D4: How the visible text is found

**Chosen:** regular expressions over tags and attributes, in one class, skipping a hidden element by jumping to its closing tag · **Where:** [`src/hscaffold/module/spec/mockup/privacy/privacy.py:200`](../../../src/hscaffold/module/spec/mockup/privacy/privacy.py#L200) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Regex tokenizer | One class in one file; the jump handles script and style text holding `<` | A hidden element never closed hides the rest of the page; less strict on malformed HTML |
| `HTMLParser` subclass | Stricter | A second class in the file, or a file outside the brief, against one-class-per-file |
| Count the depth of hidden tags | Handles nesting | More state |

The phone pattern allows up to two separators between digits ([`privacy.py:51`](../../../src/hscaffold/module/spec/mockup/privacy/privacy.py#L51)), because the test number `+1 (415) 555 2671` has a space and a bracket between two digits. The Luhn check is an instance method ([`privacy.py:68`](../../../src/hscaffold/module/spec/mockup/privacy/privacy.py#L68)), as [`AGENT.md`](../../../AGENT.md) forbids `@staticmethod`. Only the kind and count of findings are logged.

**Trade-off:** looser parsing, enough for generated mock-ups.

**Revisit when:** a generated page defeats the tokenizer.

## <a id="d5"></a>📜 D5: How remote requests are stopped

**Chosen:** a context-level route aborts remote requests; failed local requests come from `requestfailed` filtered by scheme; a fresh context per file, closed in a `finally` · **Where:** [`src/hscaffold/module/spec/mockup/browser/browser.py:124`](../../../src/hscaffold/module/spec/mockup/browser/browser.py#L124) and [`:138`](../../../src/hscaffold/module/spec/mockup/browser/browser.py#L138) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ `context.route`, a context per file | Isolation between files; covers every page of the context | A small start-up cost per file |
| `page.route` | Narrower | Not chosen in the decision; no reason recorded |
| Chromium launch flags | None stated | None stated |
| One shared context | Faster | No isolation |

Per-page lists are instance attributes reset for each path, which is valid because files are rendered one after another.

**Trade-off:** isolation over start-up time. The review follow-up notes `file:` is allowed for any path ([`browser.py:55`](../../../src/hscaffold/module/spec/mockup/browser/browser.py#L55)).

**Revisit when:** files are rendered in parallel, or `file:` is restricted to the project root.

## <a id="d6"></a>📜 D6: Parallel agents

**Chosen:** `asyncio.Semaphore(max_agents)` with `asyncio.gather`; a failed agent returns `None` · **Where:** [`src/hscaffold/module/spec/mockup/mockup.py:462-490`](../../../src/hscaffold/module/spec/mockup/mockup.py#L462-L490) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ `gather` with a per-task catch | Other agents keep running when one fails | The retry pass needs a second `asyncio.run`; only `SESpecMockupAgentFailed` is caught |
| `asyncio.TaskGroup` | Structured | Cancels the others on the first failure |
| One `asyncio.run` per agent | Simple | No parallelism |

**Trade-off:** the review found any other adapter exception still stops the run (follow-up).

**Revisit when:** the follow-up is done.

## <a id="d7"></a>📜 D7: The pipeline's data

**Chosen:** dicts keyed by the index into the targets list carry html, results and messages · **Where:** [`src/hscaffold/module/spec/mockup/mockup.py:363`](../../../src/hscaffold/module/spec/mockup/mockup.py#L363) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Index-keyed dicts | The file stays self-contained | The data flow is less obvious |
| A holder class per mock-up | Clear | A second class in the file |
| Mutating `Mockup` | None | `Mockup` is frozen |

**Trade-off:** readability for the layout rules.

**Revisit when:** a shared home for such holders exists.

## <a id="d8"></a>📜 D8: Browser check time

**Chosen:** execute `MockupBrowserFactory([], browser_path).create()` with no paths before anything is drawn · **Where:** [`src/hscaffold/module/spec/mockup/mockup.py:596`](../../../src/hscaffold/module/spec/mockup/mockup.py#L596) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Up front | `SESpecMockupBrowserMissing` shows before anything is drawn or written | Starts Chromium once more per run |
| Let the first render fail | No extra start | An agent pass could be paid for before the failure |
| Check the executable path by hand | Cheap | Not recorded as tried |

**Trade-off:** one extra start for an early failure.

**Revisit when:** the start cost shows in a run.

## <a id="d9"></a>📜 D9: The agent call

**Chosen:** copy the structure of `TicketAgent` (request copy with read-only tools, `AgentRunFactory(...).create().execute()`) · **Where:** [`src/hscaffold/module/spec/mockup/generation/generation.py:163`](../../../src/hscaffold/module/spec/mockup/generation/generation.py#L163) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy the structure | Raises `SESpecMockupAgentFailed`; allows the no-tool fallback | Some duplication |
| Reuse `TicketAgent.ask` | No duplication | Raises the ticket exceptions and needs a template path and config |

Templates are located through `AppConfigFile().templates()`, as elsewhere, rather than relative to `__file__`.

**Trade-off:** duplication for the right exceptions.

**Revisit when:** a shared agent base exists.

## <a id="d10"></a>📜 D10: Error file name

**Chosen:** [`spec_mockup_errors.py`](../../../src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `spec_mockup_errors.py` | The exception-shape scanner wants the file stem to match the base `SESpecMockupError`, as for the change errors | Differs from the brief's name |
| `mockup_errors.py` | The brief's name | Fails the convention test |
| Rename the base to `SEMockupError` | Keeps the name | Changes the interface |

**Trade-off:** a file name off the brief; tests import the package, so nothing else changes.

**Revisit when:** the scanner changes.

## <a id="d11"></a>📜 D11: Privacy model keys

**Chosen:** `alias_generator` (underscore to hyphen) with by-alias and by-name settings · **Where:** [`src/hscaffold/model/module/spec/mockup/privacy/privacy.py:18`](../../../src/hscaffold/model/module/spec/mockup/privacy/privacy.py#L18) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Generator | Kebab-case keys (D38) and mypy stays clean | `model_dump()` now serialises by alias |
| `Field(alias=...)` with `populate_by_name` | The brief's interface | Mypy has no Pydantic plugin and rejects the snake_case keywords the tests pass |

Also: one validator per list field, each with its own exception, with inline checks (no shared helper), and the patterns are precompiled `ClassVar` regexes, since module constants are refused.

**Trade-off:** aliased dumps.

**Revisit when:** a Pydantic mypy plugin is enabled.

## <a id="d12"></a>📜 D12: Reading the states table

**Chosen:** split on `|` and take eight cells by position; a refused row is a problem and drops its whole screen · **Where:** [`src/hscaffold/module/spec/mockup/state/state.py:63`](../../../src/hscaffold/module/spec/mockup/state/state.py#L63) and [`:154`](../../../src/hscaffold/module/spec/mockup/state/state.py#L154) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Hand parse | No dependency; exact line numbers | No escaped pipe |
| Markdown parser | Robust | A new dependency |
| Keep the valid rows | More mock-ups | A half-drawn screen |

One bad row never aborts the run (UC-F10-03, error flow 3a).

**Trade-off:** a screen with a bad row is skipped whole and reported.

**Revisit when:** a state cell needs a pipe.

## <a id="d13"></a>📜 D13: Brief placeholder

**Chosen:** replace the underscore placeholder after filling · **Where:** [`src/hscaffold/module/spec/mockup/generation/generation.py:52`](../../../src/hscaffold/module/spec/mockup/generation/generation.py#L52) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Post-fill replace | Works with the template as written | A special case |
| Edit the template to kebab-case | Clean | Not the worker's file |
| Extend the renderer's pattern | Clean | Not the worker's file |

**Trade-off:** a special case, listed as the first follow-up.

**Revisit when:** the follow-up is taken.

## <a id="d14"></a>📜 D14: CI browser

**Chosen:** a `playwright install --with-deps chromium` step before Tests, in the main job only · **Where:** [`.github/workflows/ci.yml:131-132`](../../../.github/workflows/ci.yml#L131-L132) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ A step | A minimal change | A download on every run |
| Cache the browser | Faster | More configuration |
| In the Install step | None stated | None stated |

**Trade-off:** run time for simplicity.

**Revisit when:** the download shows in CI time.

## <a id="d15"></a>📜 D15: Test stand-in agent

**Chosen:** the process is started by `python -c` importing `StandInAgent`; `_resolve_executable` returns `sys.executable` · **Where:** [`tests/module/spec/mockup/generation/stand_in_tool.py:36-37`](../../../tests/module/spec/mockup/generation/stand_in_tool.py#L36-L37) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `-c` import | A `__main__` block is module-level code, which the convention refuses | Runs the class by import, not as a script |
| Script with a `__main__` block | Usual | Refused by `module-level-code` |
| A fake executable on `PATH` | Real | Not chosen over the smaller override |

Related test choices: the Chromium skip fixture checks the install on disk and is applied per test so browser-free tests run ([`tests/module/spec/mockup/conftest.py:10`](../../../tests/module/spec/mockup/conftest.py#L10)); the sample project is a helper class ([`helpers.py:21`](../../../tests/module/spec/mockup/helpers.py#L21)), since module-level helpers are refused.

**Trade-off:** the stand-in is exercised by import.

**Revisit when:** the convention allows a `__main__` block.

## 🧐 Assumptions behind the choices

None.
