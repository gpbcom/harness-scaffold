# 🎫 T3.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The inventory lists the items with file and line, the coverage file is never overwritten and the gate exits 0, 1 or 2, as the [acceptance criteria](TICKET.md#acceptance-criteria) state.
- Nothing is invented: a fact the code shows but nothing states is marked "(Proposed)" ([BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
- An added item must be specified, legacy code is left alone ([BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)).
- A file that cannot be parsed is a gap, not a failure ([I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).
- 10,000 files scanned in under 60 seconds ([performance](../../specs/05-non-functional/performance.md#measure)).
- The code follows [`AGENT.md`](../../../AGENT.md): layers, one class per file, a log before each `raise`, a command class with no logic.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a new row reaches the coverage file | Append new rows and rewrite only the first Scanned and Not scanned lines, through `TextFile.replace_text` | Regenerate the whole file | New rows land at the end of the file, even below text a person added (see the first follow-up). |
| [📜 D2](#d2) | How a coverage row is parsed | Split on unescaped pipes and match the Evidence cell with one regex | A Markdown table library | The link target is not checked here, only the text and line. |
| [📜 D3](#d3) | Where the cell judge reads a page | A new `SpecDocument` read, so a page outside `SpecTree` can be linked, and a link that leaves the root is refused | Accept only pages already in `SpecTree` | One more reader of pages. |
| [📜 D4](#d4) | Where each unreadable error is logged | One ERROR log before each `raise` of the unreadable error | Log once inside the `_unreadable` helper | Log lines are repeated. |
| [📜 D5](#d5) | How the coverage flow shares its work | One private `_judge` runs a single inventory and a single `SpecTree` for all owners and returns findings with the covered count | `findings()` as the only source | Findings and summary are tied to one method. |
| [📜 D6](#d6) | How the flow builds its inventory and tree | Build `SpecInventory` in `_inventory` and a `SpecTree` directly with every page | Reuse `SpecCheck.read()` | The tree is built in two places. |
| [📜 D7](#d7) | What is reported for a stale row | One finding per stale row | Also report the cell state | A stale row's empty cell is hidden until it is matched. |
| [📜 D8](#d8) | How the drawn page is written | Create with `SpecPageCreation.create_all`, then rewrite once with `TextFile.write` | Duplicate the creation transaction | Not atomic: a failed second write leaves the template page with its ID taken. |
| [📜 D9](#d9) | How the drawn sections are rewritten | Go line by line, keep only Mermaid fences of a section body, replace the rest with the facts | Regex substitution on the page | Longer code. |
| [📜 D10](#d10) | Where the page status icon comes from | `STATUS` built from `Theme.ICONS[LineKind.RUNNING]` | A literal emoji | The status icon follows the theme. |
| [📜 D11](#d11) | How the gate detects a parse failure | Read the GAP item that `SpecInventory.items_of` already returns, one FAIL line per file | Call the pack scanner and catch its exceptions | Depends on every pack reporting a parse failure as a GAP. |
| [📜 D12](#d12) | When an item counts as added | Its (kind, name) pair is absent from the base file's items | Compare by line or by hash | A renamed item counts as added. |
| [📜 D13](#d13) | How the gate orders its output | Collect SKIP and FAIL lines, sort by (file, line), then print | Print each file as it is judged | Lines are held in memory. |
| [📜 D14](#d14) | How the gate reads coverage files | Cache each owner's coverage file and rows for the run | Re-read per item | A small dictionary in memory. |
| [📜 D15](#d15) | How the retro notes are held and merged | A page as `Dict[owner][heading] -> lines`, parsed, merged, rendered | A Pydantic page model | Nested generic types. |
| [📜 D16](#d16) | How a duplicate note is recognised | Key on (text, source) read from existing lines with `NOTE_LINE`, first journal kept | Key on the whole line with the journal | A note rewritten by hand in another shape is not deduplicated. |
| [📜 D17](#d17) | How the date is validated | A `YYYY-MM-DD` regex, then `date.fromisoformat`, with no raise in a try | `datetime.strptime` | Two checks. |
| [📜 D18](#d18) | How a report owner is validated | Relax `OWNER_PATTERN` to `^([a-z][a-z0-9-]*|F\d+|T\d+)$` | Ask the coverage tests to use `F<n>`, `T<nn>` or unowned | A report with a free word owner is accepted. |
| [📜 D19](#d19) | Who registers the retro commands | `RetroCommand` registers its own sub-group | Register the six commands in `SpecCommand` | One more class. |
| [📜 D20](#d20) | How the gate command runs the async module | `asyncio.run` inside the command | An async command | The command holds a call, not logic. |
| [📜 D21](#d21) | How the README describes the retro-spec folders | One subsection and one flowchart for inventory, coverage, drawing, findings and gate | One diagram per folder | A longer section; options can drift without the README changing. |
| [📜 D22](#d22) | How the command README documents retro | Extend the existing spec structure of the README, and refresh the graph sentence with the new counts | A separate section or README | A longer item 15. |
| [📜 D23](#d23) | How tests are typed and set up (K04, K05, K06, K09) | Plain fixes: a `List[JsonValue]` variable, `Type[SESpecError]`, `Optional[int]`, and `(tmp_path / "second").mkdir()` | `type: ignore` | One or two extra lines each. |

## <a id="d1"></a>📜 D1: How a new row reaches the coverage file

**Chosen:** Append new rows and rewrite only the first Scanned and Not scanned lines, through `TextFile.replace_text` · **Where:** [`src/hscaffold/module/spec/coverage/file/file.py:293`](../../../src/hscaffold/module/spec/coverage/file/file.py#L293) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Append new rows and rewrite only the first Scanned and Not scanned lines, through `TextFile.replace_text` | People's notes and filled cells are never touched, an unchanged file is not written, and a damaged file raises before any write. This is what acceptance criterion 3 needs. | New rows land at the end of the file, even below text a person added (see the first follow-up). |
| Regenerate the whole file; merge rows by position | Named as an alternative by the worker. | Regenerating would lose cells; merging by position breaks when items move. |

**Trade-off:** New rows land at the end of the file, even below text a person added (see the first follow-up).

**Revisit when:** Row placement matters once people add notes below the table.

## <a id="d2"></a>📜 D2: How a coverage row is parsed

**Chosen:** Split on unescaped pipes and match the Evidence cell with one regex; any row error is `SESpecCoverageUnreadable` · **Where:** [`src/hscaffold/module/spec/coverage/file/file.py:150`](../../../src/hscaffold/module/spec/coverage/file/file.py#L150) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Split on unescaped pipes and match the Evidence cell with one regex; any row error is `SESpecCoverageUnreadable` | No new dependency and one error type for a damaged file. | The link target is not checked here, only the text and line. |
| A Markdown table library; also parse the link target | Named as an alternative by the worker. | A table library adds a dependency; checking the target would need more code. |

**Trade-off:** The link target is not checked here, only the text and line.

**Revisit when:** A cell needs a stricter evidence format.

## <a id="d3"></a>📜 D3: Where the cell judge reads a page

**Chosen:** A new `SpecDocument` read, so a page outside `SpecTree` can be linked, and a link that leaves the root is refused · **Where:** [`src/hscaffold/module/spec/coverage/cell/cell.py:48`](../../../src/hscaffold/module/spec/coverage/cell/cell.py#L48) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ A new `SpecDocument` read, so a page outside `SpecTree` can be linked, and a link that leaves the root is refused | Technical pages outside the specs folder can be cited, and `tree.py` is not changed. | One more reader of pages. |
| Accept only pages already in `SpecTree` | Named as an alternative by the worker. | Limiting to the tree would refuse a valid technical page. |

**Trade-off:** One more reader of pages.

**Revisit when:** The tree gains technical pages.

## <a id="d4"></a>📜 D4: Where each unreadable error is logged

**Chosen:** One ERROR log before each `raise` of the unreadable error · **Where:** [`src/hscaffold/module/spec/coverage/file/file.py:79`](../../../src/hscaffold/module/spec/coverage/file/file.py#L79) · **Source:** K23 and K27

| Option | For | Against |
| --- | --- | --- |
| ✅ One ERROR log before each `raise` of the unreadable error | The raise-log scanner of AGENT.md needs the log in the raising function. | Log lines are repeated. |
| Log once inside the `_unreadable` helper | Named as an alternative by the worker. | One log in the helper is simpler, but the scanner does not accept it. |

**Trade-off:** Log lines are repeated.

**Revisit when:** The scanner learns to follow a helper.

## <a id="d5"></a>📜 D5: How the coverage flow shares its work

**Chosen:** One private `_judge` runs a single inventory and a single `SpecTree` for all owners and returns findings with the covered count · **Where:** [`src/hscaffold/module/spec/coverage/coverage.py:226`](../../../src/hscaffold/module/spec/coverage/coverage.py#L226) · **Source:** K24

| Option | For | Against |
| --- | --- | --- |
| ✅ One private `_judge` runs a single inventory and a single `SpecTree` for all owners and returns findings with the covered count | The covered count needs rows, which findings lack; one judge parses each file once. | Findings and summary are tied to one method. |
| `findings()` as the only source; one inventory per owner | Named as an alternative by the worker. | Deriving the count in `check` needs a second parse; one inventory per owner repeats the scan. |

**Trade-off:** Findings and summary are tied to one method.

**Revisit when:** Several commands need different slices.

## <a id="d6"></a>📜 D6: How the flow builds its inventory and tree

**Chosen:** Build `SpecInventory` in `_inventory` and a `SpecTree` directly with every page · **Where:** [`src/hscaffold/module/spec/coverage/coverage.py:67`](../../../src/hscaffold/module/spec/coverage/coverage.py#L67) · **Source:** K24

| Option | For | Against |
| --- | --- | --- |
| ✅ Build `SpecInventory` in `_inventory` and a `SpecTree` directly with every page | `SpecCheck.read()` brings progress tracking and its own refusal when the specs folder is missing; direct building tolerates a missing folder. | The tree is built in two places. |
| Reuse `SpecCheck.read()`; subclass `SpecInventory` | Named as an alternative by the worker. | Reuse would save code. |

**Trade-off:** The tree is built in two places.

**Revisit when:** `SpecCheck` loses its progress coupling.

## <a id="d7"></a>📜 D7: What is reported for a stale row

**Chosen:** One finding per stale row; its cell is not judged · **Where:** [`src/hscaffold/module/spec/coverage/coverage.py:152`](../../../src/hscaffold/module/spec/coverage/coverage.py#L152) · **Source:** K24

| Option | For | Against |
| --- | --- | --- |
| ✅ One finding per stale row; its cell is not judged | Follows the brief: a stale row is reported once, as stale. A missing finding for an owner without a file names the skeleton command on line 1. | A stale row's empty cell is hidden until it is matched. |
| Also report the cell state | Named as an alternative by the worker. | Two findings for one row would be noise. |

**Trade-off:** A stale row's empty cell is hidden until it is matched.

**Revisit when:** People want both reasons.

## <a id="d8"></a>📜 D8: How the drawn page is written

**Chosen:** Create with `SpecPageCreation.create_all`, then rewrite once with `TextFile.write` · **Where:** [`src/hscaffold/module/spec/coverage/drawing/drawing.py:309`](../../../src/hscaffold/module/spec/coverage/drawing/drawing.py#L309) · **Source:** K25

| Option | For | Against |
| --- | --- | --- |
| ✅ Create with `SpecPageCreation.create_all`, then rewrite once with `TextFile.write` | No other module changes, and facts are validated before any write. | Not atomic: a failed second write leaves the template page with its ID taken. |
| Duplicate the creation transaction; give `SpecPageCreation` a body hook | Named as an alternative by the worker. | One transaction would be safer but touches page creation. |

**Trade-off:** Not atomic: a failed second write leaves the template page with its ID taken.

**Revisit when:** Page creation is next changed (second follow-up of the review).

## <a id="d9"></a>📜 D9: How the drawn sections are rewritten

**Chosen:** Go line by line, keep only Mermaid fences of a section body, replace the rest with the facts · **Where:** [`src/hscaffold/module/spec/coverage/drawing/drawing.py:186-212`](../../../src/hscaffold/module/spec/coverage/drawing/drawing.py#L186-L212) · **Source:** K25

| Option | For | Against |
| --- | --- | --- |
| ✅ Go line by line, keep only Mermaid fences of a section body, replace the rest with the facts | Fence-aware and keeps the section order of the template, as acceptance criterion 6 needs. | Longer code. |
| Regex substitution on the page; rebuild from the section list | Named as an alternative by the worker. | Regex is shorter but mangles fences; rebuilding loses template text. |

**Trade-off:** Longer code.

**Revisit when:** Templates change shape.

## <a id="d10"></a>📜 D10: Where the page status icon comes from

**Chosen:** `STATUS` built from `Theme.ICONS[LineKind.RUNNING]` · **Where:** [`src/hscaffold/module/spec/coverage/drawing/drawing.py:50`](../../../src/hscaffold/module/spec/coverage/drawing/drawing.py#L50) · **Source:** K25

| Option | For | Against |
| --- | --- | --- |
| ✅ `STATUS` built from `Theme.ICONS[LineKind.RUNNING]` | The terminal theme owns icons, and `module` may import `core`. | The status icon follows the theme. |
| A literal emoji; an exemption in the ownership test | Named as an alternative by the worker. | A literal fails the ownership test, and exempting a file is refused by the project's design fixes. |

**Trade-off:** The status icon follows the theme.

**Revisit when:** The theme changes the icon.

## <a id="d11"></a>📜 D11: How the gate detects a parse failure

**Chosen:** Read the GAP item that `SpecInventory.items_of` already returns, one FAIL line per file · **Where:** [`src/hscaffold/module/spec/gate/gate.py:217`](../../../src/hscaffold/module/spec/gate/gate.py#L217) · **Source:** K27

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the GAP item that `SpecInventory.items_of` already returns, one FAIL line per file | Reuses the inventory as the brief says, and I-T02-01 reports an unparsable file as a gap. | Depends on every pack reporting a parse failure as a GAP. |
| Call the pack scanner and catch its exceptions | Named as an alternative by the worker. | Calling the scanner would duplicate the file selection. |

**Trade-off:** Depends on every pack reporting a parse failure as a GAP.

**Revisit when:** A pack raises instead.

## <a id="d12"></a>📜 D12: When an item counts as added

**Chosen:** Its (kind, name) pair is absent from the base file's items; a base with a gap counts as empty · **Where:** [`src/hscaffold/module/spec/gate/gate.py:183`](../../../src/hscaffold/module/spec/gate/gate.py#L183) · **Source:** K27

| Option | For | Against |
| --- | --- | --- |
| ✅ Its (kind, name) pair is absent from the base file's items; a base with a gap counts as empty | Legacy code that only moves is left alone, as acceptance criterion 8 needs. | A renamed item counts as added. |
| Compare by line or by hash | Named as an alternative by the worker. | Line or hash comparison fails for every moved item. |

**Trade-off:** A renamed item counts as added.

**Revisit when:** Renames must be recognised.

## <a id="d13"></a>📜 D13: How the gate orders its output

**Chosen:** Collect SKIP and FAIL lines, sort by (file, line), then print · **Where:** [`src/hscaffold/module/spec/gate/gate.py:257`](../../../src/hscaffold/module/spec/gate/gate.py#L257) · **Source:** K27

| Option | For | Against |
| --- | --- | --- |
| ✅ Collect SKIP and FAIL lines, sort by (file, line), then print | Output does not depend on the order of the named files. | Lines are held in memory. |
| Print each file as it is judged | Named as an alternative by the worker. | Streaming uses less memory. |

**Trade-off:** Lines are held in memory.

**Revisit when:** A change names thousands of files.

## <a id="d14"></a>📜 D14: How the gate reads coverage files

**Chosen:** Cache each owner's coverage file and rows for the run · **Where:** [`src/hscaffold/module/spec/gate/gate.py:145`](../../../src/hscaffold/module/spec/gate/gate.py#L145) · **Source:** K27

| Option | For | Against |
| --- | --- | --- |
| ✅ Cache each owner's coverage file and rows for the run | Each file is read once. | A small dictionary in memory. |
| Re-read per item | Named as an alternative by the worker. | Re-reading is simpler. |

**Trade-off:** A small dictionary in memory.

**Revisit when:** Never likely.

## <a id="d15"></a>📜 D15: How the retro notes are held and merged

**Chosen:** A page as `Dict[owner][heading] -> lines`, parsed, merged, rendered; a section present means reported · **Where:** [`src/hscaffold/module/spec/coverage/finding/finding.py:162`](../../../src/hscaffold/module/spec/coverage/finding/finding.py#L162) · **Source:** K26

| Option | For | Against |
| --- | --- | --- |
| ✅ A page as `Dict[owner][heading] -> lines`, parsed, merged, rendered; a section present means reported | Keeps one class per file and makes the merge idempotent with stable output. | Nested generic types. |
| A Pydantic page model; an append-only edit | Named as an alternative by the worker. | A model needs its own files and layer; appending cannot merge. |

**Trade-off:** Nested generic types.

**Revisit when:** The page gains fields.

## <a id="d16"></a>📜 D16: How a duplicate note is recognised

**Chosen:** Key on (text, source) read from existing lines with `NOTE_LINE`, first journal kept · **Where:** [`src/hscaffold/module/spec/coverage/finding/finding.py:57`](../../../src/hscaffold/module/spec/coverage/finding/finding.py#L57) · **Source:** K26

| Option | For | Against |
| --- | --- | --- |
| ✅ Key on (text, source) read from existing lines with `NOTE_LINE`, first journal kept | Same owner, list, text and source is one line, per UC-F4-07; lines in another shape are never matched, so they stay. | A note rewritten by hand in another shape is not deduplicated. |
| Key on the whole line with the journal | Named as an alternative by the worker. | Including the journal would duplicate on each journal. |

**Trade-off:** A note rewritten by hand in another shape is not deduplicated.

**Revisit when:** Journals carry a different source key.

## <a id="d17"></a>📜 D17: How the date is validated

**Chosen:** A `YYYY-MM-DD` regex, then `date.fromisoformat`, with no raise in a try · **Where:** [`src/hscaffold/module/spec/coverage/finding/finding.py:82`](../../../src/hscaffold/module/spec/coverage/finding/finding.py#L82) · **Source:** K26

| Option | For | Against |
| --- | --- | --- |
| ✅ A `YYYY-MM-DD` regex, then `date.fromisoformat`, with no raise in a try | The regex refuses forms like `20261218` that `fromisoformat` accepts, and no inner raise satisfies the raise-log rule. | Two checks. |
| `datetime.strptime`; raising inside the try | Named as an alternative by the worker. | `strptime` accepts looser forms. |

**Trade-off:** Two checks.

**Revisit when:** Python's parser narrows.

## <a id="d18"></a>📜 D18: How a report owner is validated

**Chosen:** Relax `OWNER_PATTERN` to `^([a-z][a-z0-9-]*|F\d+|T\d+)$` · **Where:** [`src/hscaffold/model/module/spec/retro/report/report.py:34`](../../../src/hscaffold/model/module/spec/retro/report/report.py#L34) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Relax `OWNER_PATTERN` to `^([a-z][a-z0-9-]*|F\d+|T\d+)$` | The model's own tests were written with owners such as `billing`. | A report with a free word owner is accepted. |
| Ask the coverage tests to use `F<n>`, `T<nn>` or unowned | Named as an alternative by the worker. | E-F4-03 limits owners to `F<n>`, `T<nn>` or `unowned`, so this is looser than the specification. The review lists it as a follow-up and rejects the assumption. |

**Trade-off:** A report with a free word owner is accepted.

**Revisit when:** Next ticket touching the report: tighten it.

## <a id="d19"></a>📜 D19: Who registers the retro commands

**Chosen:** `RetroCommand` registers its own sub-group; `SpecCommand.register` only calls it · **Where:** [`src/hscaffold/command/spec/retro.py:91`](../../../src/hscaffold/command/spec/retro.py#L91) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ `RetroCommand` registers its own sub-group; `SpecCommand.register` only calls it | `spec.py` stays minimal and the group is self-contained. | One more class. |
| Register the six commands in `SpecCommand` | Named as an alternative by the worker. | One class fewer. |

**Trade-off:** One more class.

**Revisit when:** The group is renamed.

## <a id="d20"></a>📜 D20: How the gate command runs the async module

**Chosen:** `asyncio.run` inside the command · **Where:** [`src/hscaffold/command/spec/retro.py:209`](../../../src/hscaffold/command/spec/retro.py#L209) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ `asyncio.run` inside the command | Matches Doctor's pattern; AGENT.md allows no async test runner. | The command holds a call, not logic. |
| An async command | Named as an alternative by the worker. | An async command needs a runner. |

**Trade-off:** The command holds a call, not logic.

**Revisit when:** Typer supports async.

## <a id="d21"></a>📜 D21: How the README describes the retro-spec folders

**Chosen:** One subsection and one flowchart for inventory, coverage, drawing, findings and gate · **Where:** [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) · **Source:** K29

| Option | For | Against |
| --- | --- | --- |
| ✅ One subsection and one flowchart for inventory, coverage, drawing, findings and gate | One diagram shows how the flows feed each other. The drawing is placed under coverage because it lives in `coverage/drawing/`. The six sub-commands are named and linked to `RetroCommand`, not described option by option. | A longer section; options can drift without the README changing. |
| One diagram per folder; only extend the Structure tree | Named as an alternative by the worker. | Per-folder sections repeat the links between flows. |

**Trade-off:** A longer section; options can drift without the README changing.

**Revisit when:** A folder grows its own mechanism.

## <a id="d22"></a>📜 D22: How the command README documents retro

**Chosen:** Extend the existing spec structure of the README, and refresh the graph sentence with the new counts · **Where:** [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) · **Source:** K30

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the existing spec structure of the README, and refresh the graph sentence with the new counts | Keeps one structure, as TKT-29 asks. | A longer item 15. |
| A separate section or README | Named as an alternative by the worker. | A separate section would split the spec area. |

**Trade-off:** A longer item 15.

**Revisit when:** The group grows.

## <a id="d23"></a>📜 D23: How tests are typed and set up (K04, K05, K06, K09)

**Chosen:** Plain fixes: a `List[JsonValue]` variable, `Type[SESpecError]`, `Optional[int]`, and `(tmp_path / "second").mkdir()` · **Where:** [`tests/module/spec/exception/test_spec_errors.py:1-25`](../../../tests/module/spec/exception/test_spec_errors.py#L1-L25) · **Source:** K04, K05, K06, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain fixes: a `List[JsonValue]` variable, `Type[SESpecError]`, `Optional[int]`, and `(tmp_path / "second").mkdir()` | Each satisfies mypy and the convention rules without suppression: [`test_report.py:102`](../../../tests/model/module/spec/retro/report/test_report.py#L102), [`test_scanner.py:16`](../../../tests/extension/pack/python/code/item/test_scanner.py#L16), [`test_file.py:71`](../../../tests/module/spec/coverage/file/test_file.py#L71). | One or two extra lines each. |
| `type: ignore`; `getattr`; a cast; a folder under `tmp_path.parent` | Named as an alternative by the worker. | Suppressions would hide real type errors. |

**Trade-off:** One or two extra lines each.

**Revisit when:** Never.

## 🧐 Assumptions behind the choices

None.
