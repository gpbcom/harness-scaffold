# 🎫 T1.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The check writes nothing, needs no network and no credential, and ignores CRLF and a byte order mark (acceptance criteria of [TICKET.md](TICKET.md)).
- A drifted or missing file gives a non-zero exit, and a clean run prints only `No drift.` ([TICKET.md](TICKET.md)).
- No module-level code, no `@classmethod`, one class per file, models import only `hscaffold.models` and `hscaffold.exceptions` and never log (AGENT.md, D37), checked by `tests/conventions/`.
- Models raise their own `SE` exceptions, not Pydantic's `ValidationError`, as [`RegistryEntry`](../../../src/hscaffold/models/managed/drift/findings/drift_finding.py) siblings do.
- The existing [`ContentDigest`](../../../src/hscaffold/managed/digests/digest.py) of T1.02 had to keep its behaviour.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Hashing a file | Chunked read with a carried CR | `read_bytes()` then `of()` | More code |
| [📜 D2](#d2) | Missing against unreadable | `exists()` first, then `except` | `try/except OSError` only | Unreadable parent reads as missing |
| [📜 D3](#d3) | File opening call | builtin `open(path, "rb")` | `path.open("rb")` | Scanner workaround |
| [📜 D4](#d4) | Byte order mark | Removed from the first chunk only | Strip from every chunk | Assumes a first read of 3 bytes or more |
| [📜 D5](#d5) | Exit code | Reuse `ExitCode` | Plain int or new enum | Models import `hscaffold.exceptions` |
| [📜 D6](#d6) | Report validation | One `validate_findings` pass | `model_validator(mode="after")` | One message for all failures |
| [📜 D7](#d7) | Validator helper and state | Copy `_stripped`, own `state` check | Inline strip, Pydantic coercion | `type: ignore` |
| [📜 D8](#d8) | Per-file helper | `_finding` returning `Optional` | Inline loop or counters | One more method |
| [📜 D9](#d9) | Printer texts | `ClassVar` mappings, one log | `match/case`, a log per finding | KeyError on a new state |
| [📜 D10](#d10) | Printer tests | `str.index` and line scanning | Exact lines | Looser layout check |
| [📜 D11](#d11) | Test helpers | Fixtures and NamedTuple in conftest | Module functions, `helpers.py` | `DriftScope` imported from conftest |
| [📜 D12](#d12) | Test cases | Parametrise, build content in test | One test per case, module constants | Typing workarounds |
| [📜 D13](#d13) | READMEs | Edit in place | Rewrite or one per folder | Longer files |

## <a id="d1"></a>📜 D1: Hashing a file

**Chosen:** stream with a carried trailing CR · **Where:** [`src/hscaffold/managed/digests/digest.py:67-98`](../../../src/hscaffold/managed/digests/digest.py#L67-L98) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Chunks, carry CR | Flat memory, same digest as `of`, CRLF split across chunks is one ending | More code |
| `read_bytes()` then `of()` | Reuses `normalise` | Whole file in memory |
| Regex over each chunk | Named by K08 | Still needs the carry across chunks |

**Trade-off:** more code for flat memory. NFR-PERF-02 is listed in the ticket but did not gate it.

**Revisit when:** the budget is measured and files stay small enough for `read_bytes()`.

## <a id="d2"></a>📜 D2: Missing against unreadable

**Chosen:** `exists()`, then catch `FileNotFoundError` and `OSError` · **Where:** [`src/hscaffold/managed/drift/drift_check.py:65-73`](../../../src/hscaffold/managed/drift/drift_check.py#L65-L73) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `exists()` first | Explicit split, tiny race covered by `FileNotFoundError` | On Python 3.13 `exists()` hides any OSError, so an unreadable parent folder reads as missing |
| `try/except OSError` with errno | Reports unreadable correctly | More branching |

**Trade-off:** simplicity now, a wrong state for one case. The review follow-up drops `exists()` (UC-F3-04 E3).

**Revisit when:** the follow-up is done.

## <a id="d3"></a>📜 D3: File opening call

**Chosen:** builtin `open(path, "rb")` · **Where:** [`src/hscaffold/managed/digests/digest.py:84`](../../../src/hscaffold/managed/digests/digest.py#L84) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `open(path, "rb")` | The file-encoding scanner reads the mode of the second positional argument | Not the idiom of the module |
| `path.open("rb")` | Idiomatic | Flagged as having no encoding although binary |

**Trade-off:** a workaround for a scanner gap.

**Revisit when:** [`encoding_scanner.py`](../../../tests/conventions/scanners/style/encoding_scanner.py) reads `Path.open`.

## <a id="d4"></a>📜 D4: Byte order mark

**Chosen:** remove it from the first chunk only · **Where:** [`digest.py:88-90`](../../../src/hscaffold/managed/digests/digest.py#L88-L90) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ First chunk only | Same as `normalise`, which removes one leading mark | Assumes the first read returns 3 bytes or more, true for 65536 bytes on regular files |
| Every chunk | Simple | Would remove a mark-like sequence mid-file and differ from `of` |

**Trade-off:** a small assumption on regular files.

**Revisit when:** files that return short reads (pipes) are hashed.

## <a id="d5"></a>📜 D5: Exit code

**Chosen:** reuse `ExitCode` · **Where:** [`drift_report.py:77-84`](../../../src/hscaffold/models/managed/drift/reports/drift_report.py#L77-L84) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `ExitCode` | One enum for the command layer, D37 allows importing `hscaffold.exceptions` | Couples the model to it |
| Plain int 0 or 1 | No import | Loses the enum |
| New enum in `drift` | Local | Duplicates the engine's codes |

**Trade-off:** a small import. Exit code 2 is out of scope, the codes being Proposed.

**Revisit when:** UC-F3-04 fixes its exit codes.

## <a id="d6"></a>📜 D6: Report validation

**Chosen:** one `validate_findings` pass that checks types, uniqueness and sorts · **Where:** [`drift_report.py:32-66`](../../../src/hscaffold/models/managed/drift/reports/drift_report.py#L32-L66) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Single `mode="before"` validator | Matches the pinned interface, one exception type | Same message for non-list, wrong item and duplicate |
| `model_validator(mode="after")` for uniqueness | Separates the checks | Not the pinned interface |

**Trade-off:** less precise messages.

**Revisit when:** callers need to tell the failures apart.

## <a id="d7"></a>📜 D7: Finding validators

**Chosen:** copy the `_stripped` helper and build the `state` check from the enum · **Where:** [`drift_finding.py:37-48`](../../../src/hscaffold/models/managed/drift/findings/drift_finding.py#L37-L48), [`:72-90`](../../../src/hscaffold/models/managed/drift/findings/drift_finding.py#L72-L90) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy the existing pattern | Consistent, no duplicated strip logic | `cls._stripped(cls, value)` needs `type: ignore` |
| Inline strip in each validator | No ignore | Duplication |
| Let Pydantic coerce the enum | Shorter | A `ValidationError` instead of the model's own exception |

**Trade-off:** a type-ignore for consistency.

**Revisit when:** a shared base for strip helpers exists.

## <a id="d8"></a>📜 D8: Per-file helper

**Chosen:** `_finding` returns `Optional[DriftFinding]`, counts derived from the findings · **Where:** [`drift_check.py:54`](../../../src/hscaffold/managed/drift/drift_check.py#L54), [`:93`](../../../src/hscaffold/managed/drift/drift_check.py#L93) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | `check()` stays short | One more method |
| Inline loop | One method | Long body |
| Counters in the loop | Single pass | More state |

**Trade-off:** one method.

**Revisit when:** never needed.

## <a id="d9"></a>📜 D9: Printer texts and logs

**Chosen:** `REASONS` and `FIXES` mappings, detail appended in brackets, one INFO log per call · **Where:** [`drift_report_printer.py:26-35`](../../../src/hscaffold/managed/drift/drift_report_printer.py#L26-L35), [`:62-72`](../../../src/hscaffold/managed/drift/drift_report_printer.py#L62-L72) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Mappings | Pinned interface, tests read `FIXES` | A new state without an entry raises `KeyError` |
| `match/case` on the enum | AGENT.md prefers it for branching | Longer, tests cannot read it |
| One log per finding | More detail | Noisy |

**Trade-off:** shorter code and logs.

**Revisit when:** a fourth state is added.

## <a id="d10"></a>📜 D10: Printer tests

**Chosen:** assert order with `str.index` and line scanning · **Where:** [`test_drift_report_printer.py`](../../../tests/managed/drift/test_drift_report_printer.py) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Index and scan | Survives a change of the theme badge text | Looser on layout |
| Exact lines with badges | Strict | Breaks with the theme |

**Trade-off:** looseness. The tuple fixture and the `_show` helper are in [`conftest.py`](../../../tests/managed/drift/conftest.py).

**Revisit when:** the S-F3-02 layout must be locked.

## <a id="d11"></a>📜 D11: Test helpers

**Chosen:** fixtures and a `DriftScope` NamedTuple in conftest · **Where:** [`tests/managed/drift/conftest.py`](../../../tests/managed/drift/conftest.py) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixtures, NamedTuple | Module-level-code rule forbids module functions, named access | `DriftScope` is imported from a conftest, which pytest may load twice |
| `helpers.py` | Usual place | A new file (follow-up) |
| Loose types | No import | Weaker mypy |

The `refuse` stub is typed `*args: str, **kwargs: str` because `Any` and `object` are forbidden. Other helpers: [`test_drift_report.py`](../../../tests/models/managed/drift/reports/test_drift_report.py) uses a local `a_finding` and `JsonValue` for parametrised values (K02).

**Trade-off:** precise typing now, a tidy-up later.

**Revisit when:** the follow-up moves `DriftScope`.

## <a id="d12"></a>📜 D12: Test cases

**Chosen:** parametrised tests, content built inside the test · **Where:** [`tests/managed/digests/test_digest.py`](../../../tests/managed/digests/test_digest.py), [`test_drift_finding.py`](../../../tests/models/managed/drift/findings/test_drift_finding.py) · **Source:** K01, K03

| Option | For | Against |
| --- | --- | --- |
| ✅ One parametrised `test_rejects_bad_values`, `of_file` cases keyed by name | Less code, one behaviour, readable ids, `CHUNK_SIZE_BYTES` read at run time | Failure names the case by parameter |
| One test per field | Separate names | More code |
| Parametrise on bytes or a module constant | Direct | Collection fails while the constant is missing, and module constants are forbidden |

The folder test uses `pytest.raises(OSError, match=r".")` because ruff PT011 forbids a bare `OSError` and `IsADirectoryError` would narrow the brief.

**Trade-off:** small indirection in the tests.

**Revisit when:** the case list grows.

## <a id="d13"></a>📜 D13: READMEs

**Chosen:** edit in place, add a Mermaid flowchart of the check · **Where:** [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md), [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) · **Source:** K11, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit in place, flowchart | Keeps T1.01 to T1.03 content and links, one entry point (TKT-29), flowchart shows the state decision | Longer files, earlier structure kept |
| Rewrite from the template | Exact section list | Loses accurate content |
| One README per drift folder | Local | Several entry points |
| Sequence diagram | Shows hand-offs | Shows the decision less clearly |

**Trade-off:** longer files.

**Revisit when:** a README outgrows one page.

## 🧐 Assumptions behind the choices

- A broken symlink or a file vanishing during the read is reported as missing: supports [D2](#d2).
- Non-list input, wrong item types and duplicates raise one exception with one message: supports [D6](#d6).
- Tests assert order with `str.index`: supports [D10](#d10).
- The READMEs are edited in place: supports [D13](#d13).
- The exit codes stay Proposed: supports [D5](#d5).
