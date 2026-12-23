# 🎫 T6.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Running the command again creates no item twice, and a failed run resumes where it stopped (acceptance criteria 2 and 5 of [TICKET.md](TICKET.md), the reliability budget of [`reliability-and-repeatability.md`](../../specs/05-non-functional/reliability-and-repeatability.md)).
- The tracked board file is the same on Windows, macOS and Linux, and holds no credential (criteria 7 and 8, [`platforms.md`](../../specs/05-non-functional/platforms.md), [`security.md`](../../specs/05-non-functional/security.md)).
- A command class holds no logic, and every `raise` is preceded by an `ERROR` log (AGENT.md, scanners `command-logic` and `raise-log`).
- Models are Pydantic, never log and sit in `model/`; no nested or module-level function; enums are matched with `match` (AGENT.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When the register is written | After each item | Once at the end | One file write per item |
| [📜 D2](#d2) | How blocked-by links are made | Both directions when an item is created | A second pass | Each link is made by the later of its two ends |
| [📜 D3](#d3) | How the tool failure is raised | `_fail` helper, `_create` returns the failure | `raise` at each site | A `NoReturn` call instead of a `raise` |
| [📜 D4](#d4) | How a missing roadmap is detected | Glob the phases folder first | Read the exception text | A small duplicated glob |
| [📜 D5](#d5) | Roadmap faults | Collect all, raise once | Raise at the first | A separate pass over the rows |
| [📜 D6](#d6) | How the board file is written | Direct write, LF, UTF-8 | Temporary file and `os.replace` | A crash mid-write can leave a partial file |
| [📜 D7](#d7) | What the file reader catches | `OSError`, `ValueError`, `SEException` | `JSONDecodeError` and `ValidationError` only | A broad net |
| [📜 D8](#d8) | Cross-field checks of a record | One after-validator over `ClassVar` maps | `if`/`elif` per kind, or one validator per rule | The maps hold prefixes only |
| [📜 D9](#d9) | Updating the register | New register built by the constructor | `model_copy(update=...)` | Validation re-runs each time |
| [📜 D10](#d10) | The no-tool branch | `match` on `ProjectManagementTool` | An `if` | A dummy `case _: pass` |
| [📜 D11](#d11) | Test sample roadmap and stand-in | Own helpers and a `type()` stand-in | Reuse the roadmap tests' helpers, or one class per id | Some duplication, a dynamic class |
| [📜 D12](#d12) | Command tests | Literal strings | Import `CreateCommand` constants | Constants are checked less |
| [📜 D13](#d13) | Test shape | Parametrised cases and literal expected bytes | One test per case, or rebuilt expected text | The first mismatch hides later ones |
| [📜 D14](#d14) | Where the mechanism is documented | One numbered list in the module README | A README for `board/board/` | A long module README |

## <a id="d1"></a>📜 D1: When the register is written

**Chosen:** write `board.json` after each created item · **Where:** [`creation.py:222`](../../../src/hscaffold/module/board/board/creation/creation.py#L222) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ After each item | A failed run keeps every item already created, so the next run resumes (criterion 5) | One file write per item |
| Once at the end | One write | A failure on the fourth item would lose the first three and create them twice |

**Trade-off:** the cost is cheap file writes against the reliability budget.

**Revisit when:** a roadmap is so large that the writes are measured to matter.

## <a id="d2"></a>📜 D2: How blocked-by links are made

**Chosen:** link a new item to the blockers already registered, and every registered item that waits on it · **Where:** [`creation.py:210-218`](../../../src/hscaffold/module/board/board/creation/creation.py#L210-L218) · **Source:** the review fix (FIX-K11+K05+K02)

| Option | For | Against |
| --- | --- | --- |
| ✅ Both directions at creation | One pass, resumable, no duplicate link because each link is made when the later of its two ends is created; `blocked_by` is saved in the register so it works across runs | A scan of the register for each item |
| A second pass after all items exist | Simple to read | It would need to track which links already exist across runs |
| Create in dependency order | No reverse loop | The roadmap's prerequisites do not follow the creation order (the review found T1.03 blocked by T1.04) |

**Trade-off:** a few more link calls inside the window where a tool failure leaves an item unregistered.

**Revisit when:** a tool offers a bulk link call.

## <a id="d3"></a>📜 D3: How the tool failure is raised

**Chosen:** `_fail` logs at `ERROR` and raises, typed `NoReturn`; `_create` returns the failure · **Where:** [`creation.py:104`](../../../src/hscaffold/module/board/board/creation/creation.py#L104) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `_fail` helper | One log and one raise, as the `raise-log` scanner wants | Call sites call instead of `raise` |
| `raise self._failed(...)` at each site | The usual look | Needs an `ERROR` log before each site |
| Let `_create` raise | Fewer lines | The caller could not tell a tool failure from other errors in one place |

**Trade-off:** the call sites hide a `raise` behind `NoReturn`.

**Revisit when:** the scanner accepts a raise through a helper.

## <a id="d4"></a>📜 D4: How a missing roadmap is detected

**Chosen:** glob `*.md` in the phases folder before reading · **Where:** [`outline.py:54`](../../../src/hscaffold/module/board/board/outline/outline.py#L54) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Glob first | No parsing of exception text; nothing is read when the folder is empty | Duplicates a small glob |
| Catch `SETicketRoadmapUnreadable` and tell "no page" by its message | No duplicate | Depends on message text |

**Trade-off:** a duplicated glob.

**Revisit when:** `Roadmap` raises a distinct exception for no page.

## <a id="d5"></a>📜 D5: Roadmap faults

**Chosen:** collect every fault and raise one `SEBoardCreationRoadmapMalformed` · **Where:** [`outline.py:87`](../../../src/hscaffold/module/board/board/outline/outline.py#L87) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Collect all | The user sees every fault in one run | A separate pass over the rows |
| Raise at the first | Simpler | One fix per run |

**Trade-off:** one extra pass for fewer re-runs.

**Revisit when:** the fault list becomes too long to read in the terminal.

## <a id="d6"></a>📜 D6: How the board file is written

**Chosen:** write directly with `newline="\n"` and UTF-8 · **Where:** [`file.py:93`](../../../src/hscaffold/module/board/board/file/file.py#L93) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Direct write | Matches the brief; same bytes on every system | A crash mid-write can leave a partial file |
| Temporary file and `os.replace`, as `ReviewFile` does | A write is whole or absent | More code; not in the brief |

**Trade-off:** the file is tracked in git, so it is recoverable. It is a follow-up.

**Revisit when:** a partial file is seen in practice.

## <a id="d7"></a>📜 D7: What the file reader catches

**Chosen:** `(OSError, ValueError, SEException)` · **Where:** [`file.py:68`](../../../src/hscaffold/module/board/board/file/file.py#L68) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Broad tuple | Covers bad JSON, a decode error and the register's SE exceptions, which are not `ValidationError`; `from error` keeps the cause | Wider than strictly needed |
| `JSONDecodeError` and `ValidationError` only | Narrow | Would let the SE exceptions of the validators escape |

**Trade-off:** none of the cause is lost.

**Revisit when:** the register's validators raise a single known type.

## <a id="d8"></a>📜 D8: Cross-field checks of a record

**Chosen:** one after-validator, kind then parent then blockers, driven by `ClassVar` maps · **Where:** [`record.py:252`](../../../src/hscaffold/model/module/board/record/record.py#L252) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One validator with maps | Deterministic first error; no branching on data | The maps hold the id prefixes |
| `if`/`elif` per kind | Explicit | More branches |
| One validator per rule | Small units | The order of errors is not fixed |

**Trade-off:** a kind mismatch is reported before a parent mismatch.

**Revisit when:** a fourth kind of item exists.

## <a id="d9"></a>📜 D9: Updating the register

**Chosen:** `added` and `located` build a new `BoardRegister` through the constructor · **Where:** [`register.py:119`](../../../src/hscaffold/model/module/board/register/register.py#L119) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Constructor | Every validator re-runs, so the duplicate and tool-id rules apply to the new register | Validation cost on each item |
| `model_copy(update=...)` | Cheaper | Skips validation |

**Trade-off:** the same validation runs again after each item.

**Revisit when:** a very large board makes it slow. No measurement was made.

## <a id="d10"></a>📜 D10: The no-tool branch

**Chosen:** `match` on the tool enum · **Where:** [`creation.py:248`](../../../src/hscaffold/module/board/board/creation/creation.py#L248) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `match` | AGENT.md asks for `match` on an enum | A dummy `case _: pass` |
| `if` | Shorter | Against the rule |

**Trade-off:** the follow-up proposes putting the adapter lookup in the `case _` arm.

**Revisit when:** the adapter lookup moves into the `case _` arm.

## <a id="d11"></a>📜 D11: Test sample roadmap and stand-in tool

**Chosen:** `SampleRoadmap` with its own page texts, and a stand-in made with `type()` that overrides `ID` and `DISPLAY_NAME` · **Where:** [`sample_roadmap.py`](../../../tests/module/board/board/sample_roadmap.py), [`conftest.py`](../../../tests/module/board/board/creation/conftest.py) · **Source:** K02, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Own sample, `type()` stand-in | No coupling with another feature's helpers; no extra files, so one class per file holds | Some duplication; a dynamic class |
| Reuse `RoadmapProject` of the opening tests | No duplication | Cross-feature coupling and a different sample |
| Static fixture files | Plain | Pinned signature for K05 harder to keep |
| One real subclass per id, or the id as constructor argument | Explicit | Breaks one-class-per-file, or changes the pinned constructor |

**Trade-off:** a little duplicated test code.

**Revisit when:** a shared roadmap sample is made for every board ticket.

## <a id="d12"></a>📜 D12: Command tests

**Chosen:** literal command and output strings · **Where:** [`test_create.py`](../../../tests/command/board/test_create.py) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals | Tests fail on assertions, not on collection, and do not need the module to exist | Constants are checked less |
| Import `CreateCommand` constants, as `test_release.py` does | Follows the existing test | Fails on collection before the code exists |

**Trade-off:** the constants are not tested for themselves.

**Revisit when:** a constant is changed without its test noticing.

## <a id="d13"></a>📜 D13: Test shape

**Chosen:** parametrised cases, one table of expected records, a literal expected file text with a non-ASCII title, and separate tests for optional and required fields · **Where:** [`test_file.py`](../../../tests/module/board/board/file/test_file.py), [`test_outline.py`](../../../tests/module/board/board/outline/test_outline.py), [`test_record.py`](../../../tests/model/module/board/record/test_record.py) · **Source:** K01 to K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised, literal bytes | Less repetition; the literal pins the format apart from the code and checks `ensure_ascii=False` | A literal is updated by hand; the first mismatch hides later ones |
| One test per case, bytes rebuilt with `json.dumps` | Clearer failures | More repetition; the test would repeat the implementation |

**Trade-off:** readability of one table against failure detail.

**Revisit when:** a field changes often.

## <a id="d14"></a>📜 D14: Where the mechanism is documented

**Chosen:** one numbered list in [`module/board/README.md`](../../../src/hscaffold/module/board/README.md), and a table of JSON keys in the model README · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One list in the module README | One place for the mechanism | A long README; the table repeats the field list |
| A README for `module/board/board/` | Closer to the code | Its folder README is outside this task's files |
| Steps in the command README only | Short | T6.08's plan owns that README |

**Trade-off:** step 6 needs the reverse-link note (follow-up).

**Revisit when:** `board/board/` gets its own README.

## 🧐 Assumptions behind the choices

None.
