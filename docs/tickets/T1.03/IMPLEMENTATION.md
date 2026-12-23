# 🎫 T1.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- An override replaces or extends the generated text, is skipped with a named error when invalid, is kept when orphan, and is never rewritten (acceptance criteria 1 to 5 of [TICKET.md](TICKET.md)).
- One class per file, one entity per folder, Pydantic models that never log, async after sync, a log before each `raise` and a docstring on everything ([AGENT.md](../../../AGENT.md)).
- `match`/`case` branches on enums, and the same input gives the same bytes ([AGENT.md](../../../AGENT.md), [reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- The names `.hscaffold/overrides/`, the extend header and `SEOverrideInvalid` are those of I-T07-01, still Proposed ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the BOM is removed | In `OverrideMerge.parse` | `utf-8-sig` in `OverrideFolder.read` | A literal invisible character in the code |
| [📜 D2](#d2) | How an override is read | Strict UTF-8 on raw bytes, errors to `SEOverrideInvalid` | Reuse `TextFile.read` | A second read path beside `TextFile` |
| [📜 D3](#d3) | Path containment | Lexical check, then `resolve().is_relative_to` | Resolved check only, or reject symlinks | The colon clause does not do what it claims |
| [📜 D4](#d4) | Dispatch of the merge | Nested `match` on mode then format | Dict dispatch or `if` chains | More verbose |
| [📜 D5](#d5) | Deep merge | Recursive helper building new values | `copy.deepcopy` then in-place update | A helper to maintain |
| [📜 D6](#d6) | Raise helpers | Helpers build the error, the log sits beside each `raise` | The helper logs and returns | Some repetition |
| [📜 D7](#d7) | Model validators | Written inline | A shared `_stripped` helper | Repetition in `OverrideReport` |
| [📜 D8](#d8) | `after` validator signature | Keep `self` with `# noqa: N804` | Rename to `cls` | One noqa comment |
| [📜 D9](#d9) | Mutable defaults | `default_factory` | Literal `{}` and `[]` | None |
| [📜 D10](#d10) | README work | Extend both READMEs in place, state what the code does | Rewrite from the template | Longer pages |
| [📜 D11](#d11) | Model class diagram | `OverrideFormat` as a node, no edge to `Override` | Keep the `o--` edge | The diagram shows no link, the prose explains it |
| [📜 D12](#d12) | Test layout | Exception tests inside the model tests, parametrised bad values | Separate files, one test per case | Longer files, failing case only in the id |
| [📜 D13](#d13) | Test fixtures and assertions | Fresh fixtures, parsed JSON, real filesystem snapshot | Shared fixtures, exact bytes, mocks | Tests rely on `tmp_path` timestamps |

## <a id="d1"></a>📜 D1: Where the BOM is removed

**Chosen:** strip one leading U+FEFF in `parse` · **Where:** [`override_merge.py:278`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L278) · **Source:** fix after review round 1 (K05, K02, K03, K06)

| Option | For | Against |
| --- | --- | --- |
| ✅ Strip in `OverrideMerge.parse` | Covers every caller of `parse`, and BOM and line ends are normalised in one place | The character is invisible in the source (follow-up) |
| Decode with `utf-8-sig` in `OverrideFolder.read` | One standard codec | Leaves `parse` open to BOM text from other callers |

**Trade-off:** an invisible literal in the source, fixed by a follow-up escape.

**Revisit when:** a second reader of override text appears that is not `parse`.

## <a id="d2"></a>📜 D2: How an override is read

**Chosen:** `read_bytes().decode("utf-8")` · **Where:** [`override_folder.py:129`](../../../src/hscaffold/managed/overrides/override_folder.py#L129) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Raw bytes, strict UTF-8 | The brief needs `SEOverrideInvalid` phrases, and `parse` handles the BOM | Does not reuse an existing file reader |
| Reuse `TextFile.read` | Existing code | It raises its own exception and strips the BOM itself |

**Trade-off:** a second read path. The reviewer accepted it as an assumption.

**Revisit when:** `TextFile` can raise the caller's exception.

## <a id="d3"></a>📜 D3: Path containment

**Chosen:** reject `..` segments and absolute paths, then `resolve().is_relative_to(path.resolve())` · **Where:** [`override_folder.py:81`](../../../src/hscaffold/managed/overrides/override_folder.py#L81) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Lexical check then resolved check | Cheap rejection first, catches symlink escapes, symlinks inside the folder still work | The colon clause at line 95 only catches a leading colon (follow-up) |
| Resolved check only | Fewer lines | No early, clear rejection |
| Reject symlinks outright | Simple | Refuses harmless symlinks inside the folder |

**Trade-off:** containment holds, but one clause does less than stated.

**Revisit when:** the follow-up on the drive-letter test is done.

## <a id="d4"></a>📜 D4: Dispatch of the merge

**Chosen:** nested `match` with `_merge_json`, `_merge_yaml`, `_merge_text`, `_replace` · **Where:** [`override_merge.py:293`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L293) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Nested `match` | The rule of AGENT.md, small paths | Verbose |
| Dict dispatch | Shorter | Against the `match`/`case` rule |
| `if` chains | Familiar | Against the same rule |

**Trade-off:** verbosity for the rule.

**Revisit when:** a new format makes the nesting deeper.

## <a id="d5"></a>📜 D5: Deep merge

**Chosen:** a recursive helper building new dicts and lists · **Where:** [`override_merge.py:139`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L139) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Build new values | Nothing mutated, deterministic key order | One more helper |
| `copy.deepcopy` then update in place | Shorter | Mutation of copies, order less explicit |

**Trade-off:** a little code for determinism, which NFR repeatability needs.

**Revisit when:** lists need a merge rule other than the one written.

## <a id="d6"></a>📜 D6: Raise helpers

**Chosen:** `_invalid` and `_escapes` only build the error, and each raise site logs first · **Where:** [`override_merge.py:54`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L54), [`override_folder.py:67`](../../../src/hscaffold/managed/overrides/override_folder.py#L67) · **Source:** K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Log beside each raise | The `raise-log` scanner needs a log directly before each `raise` | Repeated log lines |
| The helper logs and returns | No repetition | The scanner would not accept it |

**Trade-off:** repetition.

**Revisit when:** the scanner learns to follow a helper.

## <a id="d7"></a>📜 D7: Model validators

**Chosen:** inline validators · **Where:** [`override_report.py`](../../../src/hscaffold/models/managed/overrides/override_report.py) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline | No type ignores | Repeated code |
| A `_stripped` helper like `RegistryEntry` | Less repetition | Needs a type-ignore call trick |

**Trade-off:** repetition for clean typing.

**Revisit when:** a third model needs the same checks.

## <a id="d8"></a>📜 D8: Signature of the `after` validator

**Chosen:** keep `self` with `# noqa: N804` · **Where:** [`override_report.py:135`](../../../src/hscaffold/models/managed/overrides/override_report.py#L135) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `self` and noqa | Correct semantics, as `HarnessConfig` does | One noqa |
| Rename to `cls` | No noqa | Breaks semantics |

**Trade-off:** one noqa.

**Revisit when:** ruff stops flagging it.

## <a id="d9"></a>📜 D9: Mutable defaults

**Chosen:** `default_factory` for dict and list fields · **Where:** [`override_report.py:19`](../../../src/hscaffold/models/managed/overrides/override_report.py#L19) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `default_factory` | No shared mutable default | None noted |
| Literal `{}` and `[]` | Shorter | Shared mutable defaults |

**Trade-off:** none worth noting.

**Revisit when:** not expected.

## <a id="d10"></a>📜 D10: README work

**Chosen:** extend both READMEs in place and describe the read as the code does it · **Where:** [`managed/README.md`](../../../src/hscaffold/managed/README.md) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend in place | Keeps the T1.01 and T1.02 text already reviewed, each folder documents its own entities | Longer pages |
| Rewrite from the template | One voice | Drops merged text |
| Leave the models README alone | Less work | A folder's entities would go undocumented |

**Trade-off:** long pages. An early draft said the read goes through `TextFile` and the BOM stays in the text, and both were corrected to match the code. A follow-up fixes the lines that say generation already merges.

**Revisit when:** a later ticket wires `merge_all` into plan and apply.

## <a id="d11"></a>📜 D11: Model class diagram

**Chosen:** `OverrideFormat` as its own node, the `OverrideReport o-- Override` edge removed, a note that the report holds paths and texts · **Where:** [`models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) · **Source:** K07, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Remove the edge, add a note | The diagram matches the fields | No visible link to `Override` |
| Keep the edge | Shows the relation | The code has no such relation |
| A dashed relation | Hints at a link | Less clear than a note |

**Trade-off:** a reader finds the relation in prose only.

**Revisit when:** the report holds `Override` models.

## <a id="d12"></a>📜 D12: Test layout

**Chosen:** exception contract tests inside the model test files, and one parametrised `test_rejects_bad_values` per model · **Where:** [`test_override.py`](../../../tests/models/managed/overrides/test_override.py), [`test_override_report.py`](../../../tests/models/managed/overrides/test_override_report.py) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside the model files, parametrised | One `Test` class per file, folder under five files, as the `RegistryEntry` tests | Longer files, a failing case shows only in the id |
| Separate exception test files | Shorter files | More files in the folder |
| One test per case | Clear names | Much longer |

**Trade-off:** compactness for readability of failures.

**Revisit when:** the folder is split by entity.

## <a id="d13"></a>📜 D13: Test fixtures and assertions

**Chosen:** fresh fixtures per test, parsed values for merge semantics and exact bytes only for the JSON format and YAML, the real filesystem with a (bytes, mtime ns) snapshot and no sleeping · **Where:** [`conftest.py`](../../../tests/managed/overrides/merges/override_merge/conftest.py), [`helpers.py`](../../../tests/managed/overrides/override_folder/helpers.py), [`test_override_folder_generation.py`](../../../tests/managed/overrides/override_folder/test_override_folder_generation.py) · **Source:** K02, K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Fresh fixtures, parsed values, real files | Independent tests, proves no hidden state, less brittle, AGENT.md prefers real things to mocks | Depends on `tmp_path` timestamps, and a very fast rewrite could keep the same mtime (bytes are compared too) |
| Shared fixtures, exact bytes everywhere, mocked filesystem | Simpler or stricter | Coupled tests, brittle, against the no-mock rule |
| Set old mtimes with `os.utime` first | A firmer mtime check | Not done by the worker |

**Trade-off:** a small theoretical gap in the mtime check.

**Revisit when:** a flaky mtime failure appears.

## 🧐 Assumptions behind the choices

- K06, strict UTF-8 on raw bytes rather than `TextFile`, accepted because `parse` removes the BOM (REQ-T07-05): supports [D1](#d1) and [D2](#d2).
