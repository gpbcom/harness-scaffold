# 🎫 T7.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every rule cites its file and line, and a password never reaches an output, rule or log (acceptance criteria 1 and 5 of [TICKET.md](TICKET.md)).
- An unreadable file never stops the run and is listed as not read (criterion 6 of [TICKET.md](TICKET.md)).
- Layers `command` to `model` each use only the ones below, and a pack or adapter imports no other adapter ([`AGENT.md`](../../../AGENT.md)).
- One class per file, no `object` or `Any` in an annotation, and no hard-coded data where a catalogue fits ([`AGENT.md`](../../../AGENT.md)).
- The adapter interface already lists `instruction_files(root)` ([`docs/technical/interfaces/ai-tool.md`](../../../docs/technical/interfaces/ai-tool.md)).
- Every README of a changed folder is updated (TKT-29).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the reading of a tool's files lives | A base reader in `core/instruction/`, a thin subclass per adapter | One reader in the module | Four small subclasses, nothing per-tool beyond three constants |
| [📜 D2](#d2) | How the reader moved to `core` | Moved unchanged, no shim | Rewrite it, or leave a re-export | Every import changed |
| [📜 D3](#d3) | How an adapter gives its reader | `instruction_reader()` builds a new one each call | Cache it on the adapter | A small allocation per call |
| [📜 D4](#d4) | How per-tool differences are expressed | Three `ClassVar`s | Override `split` or `includes` | No per-tool parsing quirks |
| [📜 D5](#d5) | Typing of the adapter in the extractor | `Optional[AiToolAdapter[AgentOutputReader]]` via `_adapter` | `object` with type-ignore, inline try | One more helper |
| [📜 D6](#d6) | A file read by two adapters | One shared `seen` set | One set per tool | The second adapter's claim is not shown |
| [📜 D7](#d7) | A file resolving outside the root | `UNREADABLE` gap under `path.name` | `OUTSIDE_PROJECT` reason | The reason says less |
| [📜 D8](#d8) | Several outside-root gaps | Dedupe by whole-gap equality | One per adapter | A near-duplicate remains |
| [📜 D9](#d9) | Documenting the mechanism | In the module README | A separate chapter | A longer README |
| [📜 D10](#d10) | Documenting the new folders | README plus a core diagram node and tree line | Table row only | More to keep current |
| [📜 D11](#d11) | The adapter READMEs | A dedicated section per adapter, with a flowchart | Prose only | Longer READMEs |
| [📜 D12](#d12) | The model README | One class diagram for all models | A second diagram | A denser diagram |
| [📜 D13](#d13) | A test helper fix | Fix `cited` in the test | Set `line_end` in the source | None for behaviour |

## <a id="d1"></a>📜 D1: Where the reading of a tool's files lives

**Chosen:** a base `InstructionReader` in core, subclassed by each adapter · **Where:** [`src/hscaffold/core/instruction/reader.py:16`](../../../src/hscaffold/core/instruction/reader.py#L16) · **Source:** PLAN.md, K19 and K11 (read from the diff for the layer)

| Option | For | Against |
| --- | --- | --- |
| ✅ Base in `core`, subclass per adapter | Adapters may import `core`, never another adapter, so each tool owns its files as I-T05-01 says; shared logic is written once | Four extra folders |
| One reader in `module/adoption` | One place | An adapter could not return it: `extension` may not import `module` (layer order) |

**Trade-off:** four tiny classes for a layer-correct place.

**Revisit when:** a tool needs parsing that the base cannot express (see [D4](#d4)).

## <a id="d2"></a>📜 D2: How the reader moved to core

**Chosen:** `reader.py` moved unchanged and the old `__init__.py` copied · **Where:** [`src/hscaffold/core/instruction/reader.py`](../../../src/hscaffold/core/instruction/reader.py) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain move | Behaviour identical, so the existing tests prove it | No shim, so every import had to change |
| Rewrite the reader | Could be reshaped | Risk with no gain |
| Leave a re-export shim | No import changes | An old path that outlives its use |

**Trade-off:** a wide but mechanical import change.

**Revisit when:** never expected.

## <a id="d3"></a>📜 D3: How an adapter gives its reader

**Chosen:** `instruction_reader()` returns a new reader per call, like `rule_layout()` · **Where:** [`src/hscaffold/extension/adapter/ai/claude/claude.py:318`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L318) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ New reader per call | Stateless; same as `rule_layout` | A small allocation per call |
| Cache as an attribute | One object | Adds state to an adapter |

**Trade-off:** negligible cost for consistency.

**Revisit when:** a reader gains costly set-up.

## <a id="d4"></a>📜 D4: How per-tool differences are expressed

**Chosen:** each reader sets `TOOL_ID`, `FILE_SUFFIXES` and `INCLUDE_PATTERN` only · **Where:** [`src/hscaffold/extension/adapter/ai/claude/instruction/reader.py:19-21`](../../../src/hscaffold/extension/adapter/ai/claude/instruction/reader.py#L19-L21) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Three `ClassVar`s | Less code, shared logic | No per-tool quirks without changing the base |
| Override `split` or `includes` | Per-tool parsing | Logic copied four times |

**Trade-off:** uniform parsing.

**Revisit when:** a tool's format needs its own splitting.

## <a id="d5"></a>📜 D5: Typing of the adapter in the extractor

**Chosen:** `_adapter` returns `Optional[AiToolAdapter[AgentOutputReader]]` and catches `SEException` · **Where:** [`src/hscaffold/module/adoption/instruction/extraction/extraction.py:68-81`](../../../src/hscaffold/module/adoption/instruction/extraction/extraction.py#L68-L81) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed helper | `object` is banned in annotations by the `any-object` rule; the WARNING log is in one place; `extract` stays short | One more method |
| `Optional[object]` with type-ignore | Short | Breaks `any-object` |
| Inline try/except | No helper | Longer `extract` |

**Trade-off:** one helper.

**Revisit when:** the registry gets a typed lookup.

## <a id="d6"></a>📜 D6: A file read by two adapters

**Chosen:** one `seen` set across all tools, so the first adapter reads it · **Where:** [`src/hscaffold/module/adoption/instruction/extraction/extraction.py:100`](../../../src/hscaffold/module/adoption/instruction/extraction/extraction.py#L100) · **Source:** K14 (as its brief states)

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared set | A file is read once, so no duplicate rules | The second adapter's claim is lost |
| A set per tool | Each claim shown | Duplicate rules, left for BR-F2-05 |

**Trade-off:** one reading per file.

**Revisit when:** T7.06 merges rules across sources.

## <a id="d7"></a>📜 D7: A file resolving outside the root

**Chosen:** an `UNREADABLE` gap with `path = path.name` · **Where:** [`src/hscaffold/module/adoption/instruction/extraction/extraction.py:117-124`](../../../src/hscaffold/module/adoption/instruction/extraction/extraction.py#L117-L124), [`src/hscaffold/module/adoption/instruction/document/document.py:110-115`](../../../src/hscaffold/module/adoption/instruction/document/document.py#L110-L115) · **Source:** FIX round, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ `UNREADABLE`, file name only | `OUTSIDE_PROJECT` requires a line and target, which belong to include gaps; the name is relative-safe and hides the target | The reason says less |
| `OUTSIDE_PROJECT` | Names the cause | Does not fit the gap model for a file |

Both reasons were accepted in round 1; the reviewer asked for this record.

**Trade-off:** a less specific reason for a valid model.

**Revisit when:** the gap model lets a file-level gap use `OUTSIDE_PROJECT`.

## <a id="d8"></a>📜 D8: Several outside-root gaps

**Chosen:** dedupe by equality of the whole gap · **Where:** [`src/hscaffold/module/adoption/instruction/extraction/extraction.py:121`](../../../src/hscaffold/module/adoption/instruction/extraction/extraction.py#L121) · **Source:** FIX round

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole-gap equality | Fewer repeated warnings | Gaps differing only in `read_by` both remain (follow-up) |
| One per adapter | Shows every claim | Repeats |

**Trade-off:** a possible near-duplicate.

**Revisit when:** T7.06's screen merges gaps, or dedupe on (path, reason).

## <a id="d9"></a>📜 D9: Documenting the mechanism

**Chosen:** a numbered mechanism in the module README · **Where:** [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ In the README | The flow in one place, as the scan section | Longer page |
| Separate chapter | Short README | Splits the flow |
| Table of steps | Short | Loses the order |

**Trade-off:** length.

**Revisit when:** the page becomes hard to read.

## <a id="d10"></a>📜 D10: Documenting the new folders

**Chosen:** a README for the reader, a row, a diagram node and a tree line in core, links to the four adapters' readers · **Where:** [`src/hscaffold/core/instruction/README.md`](../../../src/hscaffold/core/instruction/README.md), [`src/hscaffold/core/README.md`](../../../src/hscaffold/core/README.md) · **Source:** K20, FIX round

| Option | For | Against |
| --- | --- | --- |
| ✅ Full documentation | Diagram and tree match the folder; links follow the claim to code | Links go stale if a folder moves; more to keep in sync |
| Table row only | Least work | The diagram would miss a folder (TKT-29) |

The README states its rules from the docstrings and links UC-F2-02 and I-T05-01 rather than quoting them.

**Trade-off:** upkeep.

**Revisit when:** the tree order is fixed (follow-up).

## <a id="d11"></a>📜 D11: The adapter READMEs

**Chosen:** a "Reading the instruction files" section with its flowchart and a tree entry per adapter · **Where:** [`src/hscaffold/extension/adapter/ai/claude/README.md`](../../../src/hscaffold/extension/adapter/ai/claude/README.md) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Own section | Files and includes visible | Longer README |
| Prose in "How it works" | Short | Less visible |

**Trade-off:** length.

**Revisit when:** the four READMEs drift apart.

## <a id="d12"></a>📜 D12: The model README

**Chosen:** `InstructionGap` and `InstructionExtraction` in the same class diagram · **Where:** [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ One diagram | One overview of the data | Denser |
| Second diagram, or leave to T7.03 | Lighter | Splits or omits what the ticket added |

**Trade-off:** density.

**Revisit when:** T7.03 adds models.

## <a id="d13"></a>📜 D13: A test helper fix

**Chosen:** the `cited` helper uses `source.line_end or source.line_start or 0` · **Where:** [`tests/module/adoption/instruction/step/test_step.py:51`](../../../tests/module/adoption/instruction/step/test_step.py#L51) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Fix the helper | Touches only the test | None |
| Set `line_end` on one-line sources | Helper unchanged | Breaks `test_a_single_line_source_has_no_line_end` |

**Trade-off:** none.

**Revisit when:** never expected.

## 🧐 Assumptions behind the choices

- A file outside the project is a gap under its file name with reason `UNREADABLE`: supports [D7](#d7) and [D8](#d8).
- The 1 MiB limit, the context listing as written in UC-F2-02 (Proposed), T7.01 treated as merged, Antigravity not read and the BR-F2-05 merge left to T7.06: support [D6](#d6).
