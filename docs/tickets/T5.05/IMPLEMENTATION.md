# 🎫 T5.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One report per interval with one line per agent, and a plain form with no colour code ([TICKET.md](TICKET.md), criteria 1 and 4).
- No new agent over a limit, and a running agent never stopped ([TICKET.md](TICKET.md), criteria 2 and 3).
- A figure that cannot be read shows `not known` and the report still prints ([TICKET.md](TICKET.md), criterion 5).
- Pydantic models in `models/` that never log, no `@classmethod` or `@staticmethod` in `src/`, nothing at module level ([`AGENT.md`](../../../AGENT.md)).
- The defaults of 85 and 80 percent and eight agents are Proposed in the specifications ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Nested validation errors | Catch both error kinds and re-raise the field's own exception | Let the nested exception propagate | A wider except clause |
| [📜 D2](#d2) | Field validators | One explicit validator per field | A shared helper | Repeated code |
| [📜 D3](#d3) | Memory in use | Total minus available | `used` or `percent` | A derived figure |
| [📜 D4](#d4) | Meter errors | Check the reader's result and catch only the pinned errors | Broad `except Exception` | An unpinned error propagates |
| [📜 D5](#d5) | Gate limit checks | Check CPU and memory both, no short circuit | Return at the first limit | A little more work per call |
| [📜 D6](#d6) | Reporter on source failure | Catch only `SEProgressError`, report with no snapshot | Skip the report | A programming error still surfaces |
| [📜 D7](#d7) | First tick | Start the clock on the first tick | Auto-arm in `__init__` | Lenient arming |
| [📜 D8](#d8) | Clock | `time.monotonic` | `time.time` | Not wall-clock time |
| [📜 D9](#d9) | Printer layout | Padded plain lines, styled afterwards in rich mode | A rich `Table` | Relies on a fixed layout |
| [📜 D10](#d10) | Narrow terminal | Fall back on `COLUMNS` when the width is unknown | `width()` only | Departs from the brief's text |
| [📜 D11](#d11) | Memory percent | A plain method | A `computed_field` | Not serialised |
| [📜 D12](#d12) | Journal source | Abstract contract only, journal source left to T5.07 | Build a journal source here | The report cannot run on a real run yet |
| [📜 D13](#d13) | Test helpers | Module-level helper functions | Fixtures or `helpers.py` | Module-level functions in tests |

## <a id="d1"></a>📜 D1: Nested validation errors

**Chosen:** catch `ValidationError` and `SEInvalidModelException`, re-raise the field's exception from the cause · **Where:** [`src/hscaffold/models/progress/run_snapshots/run_snapshot.py:154`](../../../src/hscaffold/models/progress/run_snapshots/run_snapshot.py#L154) and [`src/hscaffold/models/progress/reports/report.py:68-130`](../../../src/hscaffold/models/progress/reports/report.py#L68-L130) · **Source:** K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch both and re-raise | A caller sees one exception type per field and the cause is kept. Item validators raise SE exceptions, Pydantic raises its own for an unknown key | A wider except clause |
| Catch only `ValidationError` | Narrower | Misses the SE exceptions of the item's validators |
| Let the nested one propagate | No code | Callers get different types per cause |

**Trade-off:** a broader except in exchange for one exception per field.

**Revisit when:** an item model stops raising SE exceptions from its validators.

## <a id="d2"></a>📜 D2: Field validators

**Chosen:** one `mode="before"` validator per field with explicit `isinstance` checks · **Where:** [`src/hscaffold/models/progress/agent_lines/agent_line.py:46`](../../../src/hscaffold/models/progress/agent_lines/agent_line.py#L46), [`src/hscaffold/models/config/orchestrator/config.py:46`](../../../src/hscaffold/models/config/orchestrator/config.py#L46) · **Source:** K08, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit validators | Each field raises its own SE exception, which the tests need. A `@staticmethod` helper is ruled out by [`AGENT.md`](../../../AGENT.md) | Repeated code. Each returns a literal default that repeats the Field default (a follow-up) |
| Pydantic `conint` or `confloat` | Less code | Raises Pydantic errors, not the field's SE exception |
| One shared base validator | No repetition | Would need a static or class method |

**Trade-off:** repetition for per-field exceptions.

**Revisit when:** the defaults drift, or a shared mechanism fits the layering rules.

## <a id="d3"></a>📜 D3: Memory in use

**Chosen:** total minus available from `psutil.virtual_memory()` · **Where:** [`src/hscaffold/orchestrator/machines/meter.py:60`](../../../src/hscaffold/orchestrator/machines/meter.py#L60) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ total - available | Matches what is really free on the three systems | A derived figure |
| `memory.used` | Direct | Differs by operating system |
| `memory.percent` | Direct | Cannot fill the used and total fields the model holds |

**Trade-off:** one subtraction for a figure that means the same on every system (NFR-PLAT-01).

**Revisit when:** a platform gives a better figure.

## <a id="d4"></a>📜 D4: Meter errors

**Chosen:** validate the reader's result with `isinstance` and catch only the pinned errors · **Where:** [`src/hscaffold/orchestrator/machines/meter.py:74`](../../../src/hscaffold/orchestrator/machines/meter.py#L74) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Specific catch | [`AGENT.md`](../../../AGENT.md) asks for specific types | An unpinned error type propagates |
| Broad `except Exception` | Never fails | Hides programming errors |
| Pydantic validation of the pair | Reuses the model | Not stated by a worker as better |

**Trade-off:** strictness over leniency, since an unknown figure becomes `None` and `not known` only for the pinned cases.

**Revisit when:** a platform raises an error the meter does not pin.

## <a id="d5"></a>📜 D5: Gate limit checks

**Chosen:** check CPU and memory both, no short circuit · **Where:** [`src/hscaffold/orchestrator/limits/gate.py:46`](../../../src/hscaffold/orchestrator/limits/gate.py#L46) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Check both | The logs show every figure at its limit and every unknown figure | A little more work per call |
| Return at the first limit | Less work | Hides the second limit and an unknown figure |

**Trade-off:** complete logs. One sample still blocks for 0.1 s per call (a follow-up for T5.07).

**Revisit when:** T5.07 wires the gate, to read the machine once per scheduling pass.

## <a id="d6"></a>📜 D6: Reporter on source failure

**Chosen:** catch only `SEProgressError`, read the meter anyway, report with no snapshot · **Where:** [`src/hscaffold/orchestrator/progress/reporter.py:72`](../../../src/hscaffold/orchestrator/progress/reporter.py#L72) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow catch, report anyway | Criterion 5: the report still prints with an unknown run | A programming error still surfaces |
| Catch broad `Exception` | Never stops | Hides bugs |
| Skip the report | Simple | Loses the machine line |

**Trade-off:** a degraded report rather than none.

**Revisit when:** a source raises other recoverable errors.

## <a id="d7"></a>📜 D7: First tick

**Chosen:** `tick()` starts the clock and returns false when not armed · **Where:** [`src/hscaffold/orchestrator/progress/reporter.py:99`](../../../src/hscaffold/orchestrator/progress/reporter.py#L99) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Lenient first tick | Matches the brief | An unarmed reporter is accepted |
| Auto-arm in `__init__` | No unarmed state | Reads the clock in the constructor and breaks the one-reading-per-tick test |
| Raise when not armed | Strict | Not chosen, reason not recorded |

**Trade-off:** leniency. **Revisit when:** a caller forgets `arm()` in practice.

## <a id="d8"></a>📜 D8: Clock

**Chosen:** `time.monotonic` · **Where:** [`src/hscaffold/orchestrator/progress/reporter.py:57`](../../../src/hscaffold/orchestrator/progress/reporter.py#L57) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `monotonic` | Immune to wall-clock jumps, which suits an interval | Not a date |
| `time.time` | A date | Jumps with the system clock |

**Trade-off:** none that matters for an interval. **Revisit when:** a report must carry a date.

## <a id="d9"></a>📜 D9: Printer layout

**Chosen:** table lines padded to computed widths with rich `cell_len`, styled afterwards in rich mode · **Where:** [`src/hscaffold/terminal/progress/report.py:135`](../../../src/hscaffold/terminal/progress/report.py#L135) and [`:217`](../../../src/hscaffold/terminal/progress/report.py#L217) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Padded strings, then style | `lines()` is identical to the plain print, aligned with emoji badges, one source of truth | Relies on header, rule, column header, agents. `line.find(badge)` may give -1 (a follow-up) |
| Rich `Table` | Built-in layout | Breaks the `lines()` and plain equality |
| Fixed-width format strings | Simple | Misaligned with wide emoji |
| A second builder of styled `Text` | Cleaner styling | Two sources of truth |

**Trade-off:** a fixed layout. **Revisit when:** the layout changes or a badge offset is needed.

## <a id="d10"></a>📜 D10: Narrow terminal

**Chosen:** use `COLUMNS` from the probe's environment when `width()` is `None` · **Where:** [`src/hscaffold/terminal/progress/report.py:122`](../../../src/hscaffold/terminal/progress/report.py#L122) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `COLUMNS` fallback | Narrow-layout test passes and piped plain output honours `COLUMNS` | Departs from the literal brief |
| `width()` only | As the brief says | Fails the narrow-layout test |

**Trade-off:** a small departure from the interface text. **Revisit when:** the probe itself reads `COLUMNS`.

## <a id="d11"></a>📜 D11: Memory percent

**Chosen:** a plain method · **Where:** [`src/hscaffold/models/progress/machine_readings/machine_reading.py:133`](../../../src/hscaffold/models/progress/machine_readings/machine_reading.py#L133) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Method | Matches the interface, nothing added to the dump, round trip and `extra="forbid"` hold | Called as a function |
| `@computed_field` | Property syntax | Serialised, so the round trip would reject it |

**Trade-off:** call syntax. **Revisit when:** the value must appear in a dump.

## <a id="d12"></a>📜 D12: Journal source

**Chosen:** `ProgressSource` is abstract, and the READMEs state that the journal-backed source is T5.07's · **Where:** [`src/hscaffold/orchestrator/progress/sources/source.py:10`](../../../src/hscaffold/orchestrator/progress/sources/source.py#L10), [`src/hscaffold/orchestrator/README.md:314-318`](../../../src/hscaffold/orchestrator/README.md#L314-L318) · **Source:** plan, FIX-K18+K15, review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Contract now, source later | The plan leaves it to T5.07, and the README now says so | The report cannot run on a real run yet |
| Delete the journal steps from the READMEs | No claim about the future | Hides the intended design |
| Keep the wording with a caveat | Smaller edit | Review round 1 found it claimed what no code does |

**Trade-off:** honest documents over a complete feature. **Revisit when:** T5.07 starts.

## <a id="d13"></a>📜 D13: Test helpers

**Chosen:** module-level helper functions in the test file, and no mocks (real readers, closures and a stand-in source) · **Where:** [`tests/models/progress/reports/test_report.py:27`](../../../tests/models/progress/reports/test_report.py#L27), [`tests/orchestrator/machines/test_meter.py:12-30`](../../../tests/orchestrator/machines/test_meter.py#L12-L30) · **Source:** K02, K03, K04, K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Module-level helpers | One class per file, like [`tests/models/agent_runs/results/test_result.py`](../../../tests/models/agent_runs/results/test_result.py) | Functions at module level |
| Fixtures in `conftest.py` | Idiomatic | A task could not edit it, so the helpers stayed in the files |
| `helpers.py` | Shared | Outside the task's files |
| Patching `psutil` | Tests the default | [`AGENT.md`](../../../AGENT.md) prefers real things to mocks |

**Trade-off:** module-level functions in tests. **Revisit when:** several test classes share the helpers.

## 🧐 Assumptions behind the choices

None.
