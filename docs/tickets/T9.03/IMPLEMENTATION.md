# 🎫 T9.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The formula holds the version and, for each platform, its URL and SHA-256 from `SHA256SUMS`, and Homebrew refuses a changed archive (AC1 and AC5 of [TICKET.md](TICKET.md)).
- The tap name and the tap repository are not decided (Proposed in [TICKET.md](TICKET.md)), so tests use a local tap and nothing is published (T9.07 does that).
- Harness and packaging code follows [`AGENT.md`](../../../AGENT.md): one class per file, no module-level code, no `Any` or `object` in annotations, a docstring on each definition.
- The new workflow must match the existing `package-binaries.yml` (read from the diff) and publish nothing.
- TKT-8: no invented facts, so the README marks the tap name as Proposed.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the archive blocks are built | Loop over `PLATFORMS` | Hard-code the four platforms | Loops are less direct |
| [📜 D2](#d2) | How the brew tests share the runner | `run_brew` in `conftest.py`, formula loaded inside a fixture | A `helpers.py` file, load at module level | Helper lives in conftest, imported by path |
| [📜 D3](#d3) | How the tamper test matches the failure | Regex `SHA-?256 mismatch` | Only a non-zero exit, or `mismatch` alone | Tied to Homebrew's wording, both spellings |
| [📜 D4](#d4) | Workflow shape | Mirror `package-binaries.yml` with a YAML anchor | Repeat the paths list | Duplicated structure across two workflows |
| [📜 D5](#d5) | Type of the module loader in tests | Annotate `-> ModuleType` | `Any`, a `Protocol`, `type: ignore` | The annotation is not the true type |
| [📜 D6](#d6) | How tests find the `on_` blocks around a `url` line | Walk up by indentation | Regular expression, fixed positions | Hand-written walk |
| [📜 D7](#d7) | Workflow test style | Copy the shape of `test_package_binaries.py`, a parametrised forbidden-word test | A shared helper, one test per word | Some duplication, keyword search is a heuristic |
| [📜 D8](#d8) | Formula constants and checks | Precompiled `LINE`, template checked first | Inline `re.match`, sums read first | One more constant |
| [📜 D9](#d9) | Documentation | New README with a Mermaid diagram, workflow section 8b, grouped variable rows | Prose only, folding into section 8, one row per variable | Diagram is not checked against the code |

## <a id="d1"></a>📜 D1: How the archive blocks are built

**Chosen:** loops over `PLATFORMS` · **Where:** [`packaging/homebrew/formula.py:128`](../../../packaging/homebrew/formula.py#L128) (the loops are at [`packaging/homebrew/formula.py:131-145`](../../../packaging/homebrew/formula.py#L131-L145)) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Loop over OS blocks then CPUs | Order (macOS before Linux, arm before intel) comes from the data; a new platform needs no code change | Slightly less direct to read |
| Hard-code the four platforms in order | Direct | A new platform changes the code |

**Trade-off:** readability for one data table.

**Revisit when:** a platform needs a block that is not an OS and CPU pair.

## <a id="d2"></a>📜 D2: How the brew tests share the runner

**Chosen:** a plain function `run_brew` and a `write_formula` fixture, in `conftest.py` · **Where:** [`tests/packaging/homebrew/brew/conftest.py:19`](../../../tests/packaging/homebrew/brew/conftest.py#L19), [`tests/packaging/homebrew/brew/conftest.py:74`](../../../tests/packaging/homebrew/brew/conftest.py#L74) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Function in conftest, formula loaded inside the fixture | The task owned only `conftest.py` and `test_tap.py`; collection and the skip path work before `formula.py` exists | The helper is imported from `conftest` by full path |
| A `helpers.py` file | The convention for shared helpers | Outside the files the task owned |
| A fixture returning the runner | Fits pytest | No gain over a function |
| Load `formula.py` at module level | Simpler | Collection fails if the file is absent |

**Trade-off:** a helper in conftest, as the brief required.

**Revisit when:** more brew tests need helpers; move them to `helpers.py`.

## <a id="d3"></a>📜 D3: How the tamper test matches the failure

**Chosen:** `re.search(r"SHA-?256 mismatch", ...)` · **Where:** [`tests/packaging/homebrew/brew/test_tap.py:67`](../../../tests/packaging/homebrew/brew/test_tap.py#L67) · **Source:** K02, fixed after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ The regex | Ties the test to the checksum failure and accepts both spellings | Depends on Homebrew's wording |
| Only `returncode != 0` | No wording dependency | Any failure would pass |
| `mismatch` alone | Short | Looser |

**Trade-off:** a possible third spelling would fail the test. The brew tests are skipped on this machine, so the review says to check the CI job once.

**Revisit when:** the first `package-homebrew` run shows another message.

## <a id="d4"></a>📜 D4: Workflow shape

**Chosen:** mirror `package-binaries.yml` with a YAML anchor `&paths` · **Where:** [`.github/workflows/package-homebrew.yml:5`](../../../.github/workflows/package-homebrew.yml#L5) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Anchor for the shared paths | One list for push and pull request, as the existing workflow | Structure repeated in two workflows |
| Repeat the list | No anchor | Two lists to keep equal |

**Trade-off:** duplicated steps for a familiar layout.

**Revisit when:** T9.07 merges the channels into one pipeline.

## <a id="d5"></a>📜 D5: Type of the module loader in tests

**Chosen:** `-> ModuleType` · **Where:** [`tests/packaging/homebrew/formula/test_text.py:48`](../../../tests/packaging/homebrew/formula/test_text.py#L48) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `ModuleType` | `__getattr__` keeps mypy and the convention tests passing, no comments | Not the true type |
| `Any` or `object` | Honest about unknown | Forbidden by the `any-object` rule |
| A `Protocol` class | Precise | A second class in the file |
| `type: ignore` on each call | Keeps the loader loose | Noise on every call |

**Trade-off:** a slightly false annotation.

**Revisit when:** the formula becomes an importable package.

## <a id="d6"></a>📜 D6: Finding the enclosing `on_` blocks

**Chosen:** walk up the lines, keep those starting with `on_` and less indented than the last kept · **Where:** [`tests/packaging/homebrew/formula/test_text.py:119-137`](../../../tests/packaging/homebrew/formula/test_text.py#L119-L137) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Indentation walk | Follows the brief's wording, survives layout changes | More code |
| Regular expression over the block | Short | The reason it lost is not recorded beyond the worker's choice |
| Fixed line positions | Simple | Breaks when the layout changes |

**Trade-off:** a few lines of test logic.

**Revisit when:** the template nests deeper.

## <a id="d7"></a>📜 D7: Workflow test style

**Chosen:** copy `test_package_binaries.py`, with a parametrised forbidden-word test and a separate no-windows test · **Where:** [`tests/packaging/homebrew/workflow/test_package_homebrew.py:99`](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py#L99), [`tests/packaging/homebrew/workflow/test_package_homebrew.py:154`](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py#L154) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Copied shape, parametrised words | Independent files, the brief says to model on that one and not to change it; the failing word is named | Duplicated helpers; a keyword search is a heuristic |
| A shared helper module | No duplication | Would change the existing test |
| One test per word or one assertion over all | Also possible | Longer, or hides which word failed |

**Trade-off:** duplication for independence.

**Revisit when:** a third workflow test appears.

## <a id="d8"></a>📜 D8: Constants and order of checks in the formula

**Chosen:** `LINE` precompiled, and the template checked before the sums · **Where:** [`packaging/homebrew/formula.py:48`](../../../packaging/homebrew/formula.py#L48), [`packaging/homebrew/formula.py:126`](../../../packaging/homebrew/formula.py#L126) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Precompiled pattern | Defined once, not rebuilt per line | One more documented constant |
| `re.match` inline | No constant | Rebuilt on each line |
| ✅ Template checked first | A missing template is reported first, as the brief lists it | None noted |
| Sums first | Equivalent | Different error order |

**Trade-off:** none worth noting.

**Revisit when:** never expected.

## <a id="d9"></a>📜 D9: Documentation

**Chosen:** a new README with a Mermaid diagram, a section 8b and grouped variable rows · **Where:** [`packaging/homebrew/README.md`](../../../packaging/homebrew/README.md), [`.github/workflows/README.md:245`](../../../.github/workflows/README.md#L245) · **Source:** K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ README with diagram, "Proposed" tap name | Matches TKT-29; follows TKT-8 and the open specification | The diagram can drift from the code |
| Prose only, or state `gpbcom/tap` as decided | Shorter | Prose lacks the diagram; the name is not decided |
| ✅ Own section 8b, grouped `HOMEBREW_NO_*` rows | Steps checkable against the YAML; short table | Longer README |
| Fold into section 8, one row per variable, omit the variables | Shorter | Hides the workflow's own steps or variables |

**Trade-off:** more text for traceability.

**Revisit when:** the tap name is decided, or T9.07 changes the workflow.

## 🧐 Assumptions behind the choices

None.
