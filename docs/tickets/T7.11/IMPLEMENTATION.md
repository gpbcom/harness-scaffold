# 🎫 T7.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A file of the source is read, never changed, and a replaced page is backed up and confirmed first (BR-F2-01, criteria 3 and 4 of [TICKET.md](TICKET.md)).
- The same source imported twice creates no page twice (REQ-T01-03, criterion 7).
- Without `--from`, `adopt` behaves as before (D47, criterion 5).
- One class per file, one entity per folder, logging, docstrings and layer rules of [`AGENT.md`](../../../AGENT.md), checked by `tests/convention/`.
- Nothing is invented (TKT-8): the specifications give no `--yes` option for `adopt`.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | No terminal, no `--yes` | Print its own line, write nothing, exit 1 | Add `--yes` to `adopt` | Import cannot be approved unattended |
| [📜 D2](#d2) | Importer on a managed project | Run only the importer stage | Check the stage in the step loop | One more helper |
| [📜 D3](#d3) | Map writes | Written after creation and after replacements | Write once at the end | One extra write |
| [📜 D4](#d4) | Pairing IDs with created pages | By position, `zip(strict=True)` | Look up by title or path | Relies on `create_all` order |
| [📜 D5](#d5) | Replacing pages | One at a time through `TextFile` | `TextFile.replace_all` | No rollback of the others |
| [📜 D6](#d6) | Package name | `importer/` | `import/` | Differs from the roadmap row |
| [📜 D7](#d7) | Shared reader helpers | Private methods of the base reader | Helper class, or duplication | Larger base class |
| [📜 D8](#d8) | Reader loggers | Each reader makes its own | Inherit the base logger | Small repeated constructor |
| [📜 D9](#d9) | Path validation | Reuse `RelativePath` | New regex per model | Model depends on the pack model folder |
| [📜 D10](#d10) | Map read errors | One `SEImporterMapUnreadable` | Let each escape | Less specific message |
| [📜 D11](#d11) | Capability folder pattern | Accept zero padding | `int()` conversion | Regex a little harder to read |
| [📜 D12](#d12) | Test data | Python strings in `tmp_path` and real objects | Markdown fixture files, mocks | Line numbers follow constants |

## <a id="d1"></a>📜 D1: What happens with no terminal and no `--yes`

**Chosen:** `SourceImport` prints `UNATTENDED`, logs a warning and returns `FAILURE` · **Where:** [`src/hscaffold/module/adoption/importer/importer.py:171-177`](../../../src/hscaffold/module/adoption/importer/importer.py#L171-L177) · **Source:** FIX-K10+K04, review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Own line, nothing written, exit 1 | Stays inside the approved plan; nothing changes without a confirmation (BR-F2-01) | Cannot run unattended |
| Add `--yes` to `adopt` | Allows scripts | Touches the command, flow, state and step beyond the approved plan |
| Change `WriteApproval.UNATTENDED` | One place | The line is shared with other commands, which would name `--yes` wrongly |

**Trade-off:** the import needs a terminal until a later ticket adds `--yes`; the READMEs say so.

**Revisit when:** `adopt` gets a `--yes` option.

## <a id="d2"></a>📜 D2: How the importer runs on a managed project

**Chosen:** the managed check moved inside the `try` of `adopt`, with `_import_managed` running only the importer stage · **Where:** [`src/hscaffold/module/adoption/flow/flow.py:144`](../../../src/hscaffold/module/adoption/flow/flow.py#L144) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `_import_managed` helper | Ctrl+C handling covers the managed import; the unmanaged path is unchanged | One more helper |
| A separate public method | Explicit | Another entry point to call |
| Check the stage in the step loop | No new method | Mixes the managed rule into the loop |

**Trade-off:** `adopt --scan-only --from` on a managed project still imports (a follow-up).

**Revisit when:** the follow-up on `--scan-only` is decided.

## <a id="d3"></a>📜 D3: When the import map is written

**Chosen:** twice, after creation and after replacements · **Where:** [`importer.py:189`](../../../src/hscaffold/module/adoption/importer/importer.py#L189) and [`importer.py:204`](../../../src/hscaffold/module/adoption/importer/importer.py#L204) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Write twice | A crash midway keeps created pages mapped, so a re-run creates none twice (REQ-T01-03) | One extra write |
| Write once at the end | Simpler | A crash loses the aliases and a re-run duplicates pages |

**Trade-off:** one write of a small JSON file.

**Revisit when:** page creation becomes transactional.

## <a id="d4"></a>📜 D4: Pairing new IDs with created pages

**Chosen:** by position with `zip(strict=True)` · **Where:** [`importer.py:185`](../../../src/hscaffold/module/adoption/importer/importer.py#L185) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Position | No lookup key to build | Relies on `create_all` returning results in request order |
| Look up by title or path | Independent of order | Titles may repeat |

**Trade-off:** `strict=True` fails loudly if the counts differ.

**Revisit when:** `create_all` stops guaranteeing order.

## <a id="d5"></a>📜 D5: How the pages are rewritten

**Chosen:** each page through `TextFile` read and write, `SETextFileError` mapped to `SEImporterPageUnwritable` · **Where:** [`importer.py:96`](../../../src/hscaffold/module/adoption/importer/importer.py#L96) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ One at a time | Pages already created stay in the map if one fails, as the brief asks | Partial result possible |
| `TextFile.replace_all` | Rolls everything back | The map would not match the pages kept |

**Trade-off:** partial writes are accepted; the map keeps them consistent.

**Revisit when:** a rollback of the whole import is required.

## <a id="d6"></a>📜 D6: Name of the package

**Chosen:** `importer/` · **Where:** [`src/hscaffold/module/adoption/importer/importer.py`](../../../src/hscaffold/module/adoption/importer/importer.py) · **Source:** K12, [TICKET.md](TICKET.md) assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ `importer/` | The ticket graph uses it; valid Python | Differs from the roadmap row |
| `import/` | As the roadmap row says | `import` is a keyword and cannot be a package name |

**Trade-off:** the roadmap row and the folder name differ.

**Revisit when:** the roadmap row is corrected.

## <a id="d7"></a>📜 D7: Where the readers' shared helpers live

**Chosen:** private concrete methods of the base reader, only `read` abstract · **Where:** [`src/hscaffold/module/adoption/importer/source/source.py:44`](../../../src/hscaffold/module/adoption/importer/source/source.py#L44) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Base class | Short readers; identical messages; similar logic written once (AGENT.md) | Larger base |
| Helper class | Smaller base | A second entity for two readers |
| Duplicate in each | No coupling | Against AGENT.md |

**Trade-off:** a slightly larger base class.

**Revisit when:** a third reader needs different helpers.

## <a id="d8"></a>📜 D8: Loggers of the readers

**Chosen:** each reader defines its own `__init__`, calls `super().__init__()` without a logger and stores its own · **Where:** [`src/hscaffold/module/adoption/importer/source/bmad/bmad.py:50`](../../../src/hscaffold/module/adoption/importer/source/bmad/bmad.py#L50) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Own constructor | Each logs under its own module name, as AGENT.md requires | Small repeated constructor |
| Inherit the base | No repetition | All log under the base module |

**Trade-off:** a few repeated lines.

**Revisit when:** the logger rule changes.

## <a id="d9"></a>📜 D9: Validating file and page paths

**Chosen:** reuse `RelativePath().is_relative(value, allow_root=False)` · **Where:** [`src/hscaffold/model/module/adoption/importer/item/item.py:161`](../../../src/hscaffold/model/module/adoption/importer/item/item.py#L161) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `RelativePath` | Existing check (no backslash, no `..`, not absolute) | Importer models depend on the `extension.pack` model folder |
| A regex or `PurePosixPath` per model | No dependency | Duplicated rules |

**Trade-off:** one cross-folder dependency, allowed by the layers.

**Revisit when:** the path check moves to a shared place.

## <a id="d10"></a>📜 D10: Errors when reading the map

**Chosen:** text, JSON and model errors wrapped in one `SEImporterMapUnreadable`, cause kept with `from error` · **Where:** [`src/hscaffold/module/adoption/importer/map/map.py:62`](../../../src/hscaffold/module/adoption/importer/map/map.py#L62) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One exception | One type for the caller | Less specific message |
| Let each escape | Specific | The caller must know three types |

**Trade-off:** the message is less specific; the cause is kept.

**Revisit when:** a caller needs to tell the cases apart.

## <a id="d11"></a>📜 D11: Zero-padded capability folders

**Chosen:** `r"^f0*([1-9][0-9]*)-"` · **Where:** [`src/hscaffold/module/adoption/importer/plan/plan.py:40`](../../../src/hscaffold/module/adoption/importer/plan/plan.py#L40) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `0*` prefix | Capture is a plain number; still rejects `f0-` | Slightly harder regex |
| `^f(\d+)-` with `int()` | Familiar | Accepts `f0-` and needs a conversion |

**Trade-off:** a one-line change.

**Revisit when:** the folder naming of specifications changes.

## <a id="d12"></a>📜 D12: How the tests build their data

**Chosen:** samples built from Python strings in `tmp_path`, real objects (a `TtyProbe` console, an `ImportingStep` with class attributes), `asyncio.run` for the step · **Where:** [`tests/module/adoption/importer/importer/helpers.py`](../../../tests/module/adoption/importer/importer/helpers.py) · **Source:** K02, K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Strings and real objects | No Markdown fixtures, no mocks; follows the async-test convention | Line numbers must match the constants; step state is shared and reset |
| Markdown fixture files | Readable | The brief forbids them |
| `monkeypatch`, `pytest-asyncio` | Less code | Against the tests rules and the convention suite |

**Trade-off:** byte-identity is checked on the sample's own files only; whole-project snapshots cover declined and unattended runs.

**Revisit when:** a sample grows too large to keep as strings.

## 🧐 Assumptions behind the choices

- `adopt --from` keeps no `--yes` option: supports [D1](#d1).
