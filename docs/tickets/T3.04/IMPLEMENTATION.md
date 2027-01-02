# 🎫 T3.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The nine acceptance criteria of [TICKET.md](TICKET.md): bytes in UTF-8, CRLF as LF, pages never counted, the three largest files named, a reason for a raised limit, a default that is printed, a missing or unreadable file named.
- Keys of files are kebab-case, Python names snake_case (D38, [`AGENT.md`](../../../AGENT.md)). One class per file and one folder per entity, so each new model has its own folder.
- Layers `command` → `module` → `engine` → `extension` → `core` → `model` (D54); models never log and import only `model` and `core.exception` (D37).
- A command class holds no logic ([`src/hscaffold/command/rule/rule.py:161`](../../../src/hscaffold/command/rule/rule.py#L161)); the code branches on enums with `match`/`case`.
- [Performance](../../specs/05-non-functional/performance.md) (NFR-PERF-02, under 1 second) and [platforms](../../specs/05-non-functional/platforms.md) (NFR-PLAT-04, the same count on every system).
- The output of `rule enforce` and `inspect` must not change.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Which files count | Index, each project-scope tool's session files and rule layout path, from the adapters | Only the instruction files | The index weighs twice in the total |
| [📜 D2](#d2) | Where the budget is measured | In `check()`, only without `--only` | In `inspect` | `rule enforce` unchanged; no budget with `--only` |
| [📜 D3](#d3) | Effect on the verdict | `passed` needs `budget.passed`; findings stay in the measure | Merge budget findings into `findings` | Two places to count findings |
| [📜 D4](#d4) | Keyword names of `RuleBudgetConfig` | A custom `__init__` and an internal Pydantic flag | Kebab-case keys in the tests only | Relies on a Pydantic internal |
| [📜 D5](#d5) | Key spelling in `BudgetMeasure.limits` | Underscores turned into hyphens in a mapping | Report the K02 tests as wrong | Snake_case tolerated in two places |
| [📜 D6](#d6) | Missing against unreadable file | `is_file()` before reading | Inspect the cause of the error | One extra stat per file |
| [📜 D7](#d7) | Sums in `measure` | A first measure to reuse the model's properties | Recompute the sums | One extra cheap construction |
| [📜 D8](#d8) | Defaults of the limits | `ClassVar` constants returned for `None` | The field default read from `model_fields` | Differs from the hook neighbour |
| [📜 D9](#d9) | Printing a finding per kind | `match`/`case` on `FindingKind` | `if`/`elif` or lists per kind | None worth noting |
| [📜 D10](#d10) | Test helpers | `helpers.py` and module helpers | Static methods in each class | Helpers at module level in one test file |
| [📜 D11](#d11) | Timing proof | `perf_counter` under 1 s | A timeout or benchmark plugin | Possible flake on a loaded machine |

## <a id="d1"></a>📜 D1: Which files count

**Chosen:** the index when it exists, then each project-scope tool's session-kind files and its rule layout path, each once · **Where:** [`src/hscaffold/module/rule/budget/budget.py:161`](../../../src/hscaffold/module/rule/budget/budget.py#L161) · **Source:** read from the diff, K04, K10, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Index plus the adapters' files | Only adapters know what each tool loads (I-T05-01); matches UC-F7-07 step 1 and BR-F7-02 | The source index and each tool's rendered index both count, so the index is in the total twice |
| Instruction files only | Smaller total | Leaves out the index, which has its own limit and which sessions load |

**Trade-off:** the total is conservative. The reviewer asked the owner to confirm which index sessions really load.

**Revisit when:** the owner answers; if only the rendered copy loads, count the source index for its own limit only.

## <a id="d2"></a>📜 D2: Where the budget is measured

**Chosen:** `check()` copies the report with the measure only when `only` is `None`, after the proofs · **Where:** [`src/hscaffold/module/rule/check/check.py:480`](../../../src/hscaffold/module/rule/check/check.py#L480) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ In `check()` | `inspect` and `rule enforce` print what they printed; the budget is the last part of S-F7-01 | `rule check --only RULE` shows no budget |
| In `inspect` | One place | Changes the output of `rule enforce` |

**Trade-off:** `rule budget` is the way to see the budget alone.

**Revisit when:** a user asks for the budget with `--only`.

## <a id="d3"></a>📜 D3: Effect on the verdict

**Chosen:** `passed = no findings and (budget is None or budget.passed)` · **Where:** [`src/hscaffold/model/module/rule/report/report.py:279`](../../../src/hscaffold/model/module/rule/report/report.py#L279) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Budget kept apart | A report with no budget keeps its verdict; budget findings stay in the measure | `check` adds two counts ([`check.py:485`](../../../src/hscaffold/module/rule/check/check.py#L485)) |
| Merge into `findings` | One list | Mixes rule gaps with budget findings the printout groups separately |

**Trade-off:** a little more counting code for unchanged reports.

**Revisit when:** a third kind of measure joins the report.

## <a id="d4"></a>📜 D4: Keyword names of `RuleBudgetConfig`

**Chosen:** a keyword `__init__` that turns names into kebab-case keys, flagged as a Pydantic base init · **Where:** [`src/hscaffold/model/core/config/rule/budget/config.py:46-58`](../../../src/hscaffold/model/core/config/rule/budget/config.py#L46-L58) · **Source:** K07 (two reports)

| Option | For | Against |
| --- | --- | --- |
| ✅ Custom `__init__` | Tests build it with `session_bytes=...` and `model_validate` still refuses snake_case keys from the file | Uses an internal Pydantic flag and a `type: ignore` |
| Accept only kebab-case | Strict and simple; K07 first chose it | The model tests of K01 and K03 construct it by name and would fail |
| `populate_by_name` or a before validator | Public Pydantic features | `HarnessSection.validate_keys` still refuses names; a validator cannot tell `model_validate` from a keyword call, so files would accept snake_case |

**Trade-off:** the file contract stays strict at the price of a fragile flag. The reviewer made it a follow-up.

**Revisit when:** a Pydantic upgrade changes the flag, or the tests move to `model_validate` on kebab-case keys.

## <a id="d5"></a>📜 D5: Key spelling in `BudgetMeasure.limits`

**Chosen:** `validate_limits` replaces underscores with hyphens in the keys of a mapping · **Where:** [`src/hscaffold/model/module/rule/budget/measure/measure.py:91-110`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L91-L110) · **Source:** K08, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Normalise keys | Both spellings work and the K02 tests stay as written | The tolerance lives here and in D4 |
| Report the K02 test as wrong | Keeps one spelling | Blocks the task |
| `populate-by-name` on the config | Public feature | Outside K08's files, and refused in D4 |

**Trade-off:** duplicate tolerance. **Revisit when:** D4 is settled; keep one of the two.

## <a id="d6"></a>📜 D6: Missing against unreadable file

**Chosen:** `path.is_file()` before reading; only `SETextFileUnreadable` is caught · **Where:** [`src/hscaffold/module/rule/budget/budget.py:128`](../../../src/hscaffold/module/rule/budget/budget.py#L128) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `is_file()` first | The two findings (UC-F7-07 1b and 2a) do not depend on the cause type | One stat call per file |
| Inspect the cause for `FileNotFoundError` | No extra call | Ties the flow to the type of the cause |

**Trade-off:** a stat call on a few files, far from the 1 second of NFR-PERF-02. **Revisit when:** the reader reports "missing" itself.

## <a id="d7"></a>📜 D7: Sums in `measure`

**Chosen:** build a first `BudgetMeasure` without findings, then the final one · **Where:** [`src/hscaffold/module/rule/budget/budget.py:204`](../../../src/hscaffold/module/rule/budget/budget.py#L204) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Two constructions | The arithmetic stays in the model ([`measure.py:143-185`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L143-L185)) | One extra cheap construction |
| Recompute the sums in the flow | No extra model | Two copies of the arithmetic |
| `model_copy` to add findings | Reuses the first model | Skips the validators on the findings |

**Trade-off:** negligible cost. **Revisit when:** the measure holds many files.

## <a id="d8"></a>📜 D8: Defaults of the limits

**Chosen:** validators return `SESSION_BYTES_DEFAULT` and `INDEX_BYTES_DEFAULT` for `None` · **Where:** [`src/hscaffold/model/core/config/rule/budget/config.py:36-40`](../../../src/hscaffold/model/core/config/rule/budget/config.py#L36-L40) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar` constants | One source for the default; `session_is_default` can compare with it | The field default repeats the number at [`config.py:42-43`](../../../src/hscaffold/model/core/config/rule/budget/config.py#L42-L43) |
| `model_fields[...].default` | The style of the hook neighbour | Indirect |

**Trade-off:** a small style difference. **Revisit when:** the owner changes the default, which then needs editing in two lines.

## <a id="d9"></a>📜 D9: Printing a finding per kind

**Chosen:** `match`/`case` on `FindingKind` · **Where:** [`src/hscaffold/module/rule/budget/budget.py:241`](../../../src/hscaffold/module/rule/budget/budget.py#L241) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `match`/`case` | AGENT.md says to branch on enums this way; findings keep their order | None found |
| `if`/`elif` or lists per kind | Familiar | Against that rule, and a list per kind loses the order |

**Trade-off:** none. **Revisit when:** never expected.

## <a id="d10"></a>📜 D10: Test helpers

**Chosen:** shared builders in `helpers.py`; a module-level `measure()` in one model test; extra tests beyond the six · **Where:** [`tests/module/rule/budget/helpers.py`](../../../tests/module/rule/budget/helpers.py), [`tests/model/module/rule/budget/measure/test_measure.py:28`](../../../tests/model/module/rule/budget/measure/test_measure.py#L28) · **Source:** K01, K02, K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `helpers.py` and module helpers | AGENT.md puts shared functions in `helpers.py`; four files share the builders | Imported by full path; a module-level function in a test file |
| Static methods copied per class | The style of `test_run.py` | Copies in four files |
| A `conftest.py` fixture | Idiomatic | Builders take arguments |

**Trade-off:** the convention tests pass with these (see [pytest](tests-evidences/pytest.txt)). **Revisit when:** a convention rule forbids module-level helpers in tests.

## <a id="d11"></a>📜 D11: Timing proof

**Chosen:** one call timed with `time.perf_counter`, asserted under 1.0 s · **Where:** [`tests/module/rule/budget/test_measure.py:112`](../../../tests/module/rule/budget/test_measure.py#L112) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `perf_counter` | No new dependency; the project is a few small files | Could flake on a very loaded machine |
| `pytest-timeout` or a benchmark plugin | Standard tooling | A new dependency |

**Trade-off:** a wide margin makes a flake unlikely. **Revisit when:** the test fails on CI for load alone.

## 🧐 Assumptions behind the choices

- Defaults of 48,500 and 12,000 bytes, taken from the project the engine was extracted from and left for the owner to confirm: supports [D8](#d8).
- The index weighs twice because both the source and the rendered index count: supports [D1](#d1); open point for the owner.
- The budget is measured only without `--only`: supports [D2](#d2).
- Exit code 1 for any budget finding, and a raised limit needs its reason: supports [D3](#d3).
- A missing file and an unreadable file are two findings, UC-F7-07 1b and 2a: supports [D6](#d6).
- The timing test is enough for NFR-PERF-02: supports [D11](#d11).
- The test-only choices are accepted by the reviewer: supports [D10](#d10).
