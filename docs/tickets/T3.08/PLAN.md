# T3.08: Retro-specs: inventory per language pack, coverage and gate

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [UC-F4-05](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)
- [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [E-F4-03](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)
- [BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [UC-F4-07](../../specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)
- [UC-F4-06](../../specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md)
- [BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)
- [🔀 FL-F4-02 Specify code from the code](../../specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md)
- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure)
<!-- /ticket:specs -->

## Summary

T3.08 adds `hscaffold spec retro` (inventory, skeleton, new, check, gate, findings): 14 test-writer tasks in the first wave, 14 implementer tasks from the pack models up to the command, then 4 documentation tasks. The code goes bottom up: code item kinds and the base scanner, the `specs` configuration, the data models and errors, the Python and TypeScript scanners, the inventory, the coverage file and its checks, the page drawing, the findings, the Git gate and the Typer command.

BLOCKER TO DECIDE AT APPROVAL: acceptance criterion 1 (Python routes) needs a two-line wiring in src/hscaffold/extension/pack/python/python.py, which open ticket T5.28 holds. No task owns that file. K20 reports it in `blocked_by` (TKT-19) and the run can adopt it only once T5.28 no longer holds it. K22 and every later task that depends on K20 wait for it, so this ticket cannot finish before T5.28 is merged. Running T3.08 after T5.28 is the simplest order. **Decided on 2026-12-18:** the person approved giving K20 python.py and typescript.py, and T3.08 runs again once T5.28 is merged.

No command was run while planning: the plan has not been through check_plan.py.

## Assumptions

- The command names (`hscaffold spec retro inventory`, `skeleton`, `check`, `gate`, `findings`), the exit codes (0, 1, 2) and the keys `specs.owners`, `specs.retro.folder` and `specs.retro.gate` are Proposed in UC-F4-05, UC-F4-06 and UC-F4-07; the ticket takes them as written there, to be confirmed by the owner.
- Which pack scans which kind is Proposed: the Python pack scans routes (FastAPI), jobs, events and state enumerations, and the TypeScript pack routes and screens, as UC-F4-05 proposes.
- The roadmap row lists the paths of `inventory`, `coverage` and `gate` and the pack folders; the skeleton, the findings and the drawing of pages are placed by the plan inside them, the most conservative option.
- The 60 second budget for 10,000 source files is Proposed (NFR-PERF-03).
- The agent run of UC-F4-05 (writer and reviewer agents) is outside the engine's deterministic code; this ticket delivers the commands the agents call and the collection of their reports, and the ticket graph gives T3.08 no prerequisite, so the templates, page creation and the language pack interface are taken as already merged.
- [Q7](../../specs/07-questions/q7-several-language-packs-in-one-project.md) is open: the inventory is written to work with several packs, each scanning its own folders.
- BLOCKER, for the person at approval: PythonPack.scan returns nothing today, and wiring the new scanner needs two lines in src/hscaffold/extension/pack/python/python.py, which open ticket T5.28 holds. No task of this plan lists that file. K20 reports it in blocked_by (TKT-19) and the run can adopt it only once T5.28 no longer holds it. Acceptance criterion 1 depends on it, and K22, K24, K27, K28 and their documentation wait for K20. Running T3.08 after T5.28 is merged avoids the stop.
- Some README.md files and .graphify/ folders given to K29, K30 and K31 are also held by open tickets: module/spec and the two packs by T5.28, command by T5.07. They are given all the same, because TKT-16 treats READMEs and graphs as mergeable files that hold nothing and check_plan.py requires one owner for each. Expect a merge of their text and a redrawn graph.
- The plan goes beyond the places TICKET.md lists: the models of src/hscaffold/model/ (pack, configuration, specifications), src/hscaffold/extension/pack/pack.py and scanner.py, src/hscaffold/module/spec/exception/ and src/hscaffold/command/spec/spec.py. The layers (D54) and the model rule (D37) leave no other place for them.
- Additions to the language pack interface I-T02-01 that its page does not state: the kinds event, job, screen and state, the optional CodeItem.last_line (needed to read the IDs an item cites), and the optional scanned_kinds() (needed to list a kind as not scanned). None is a required operation, so OPERATIONS and the interface version stay as they are. The specification page is read-only for this plan, so the maintainer may want to update it.
- What counts as an item is Proposed, as the specifications only name the kinds. Python: FastAPI route decorators; functions decorated as cron, job, periodic_task, scheduled_job, shared_task or task; classes whose base ends with Event; members of enumerations whose name ends with State or Status. TypeScript: the entries of router files, and the components they render as screens.
- Only a literal APIRouter prefix of the same module is joined to a route's path: a prefix given at include_router in another file is not seen.
- Test code (tests, test and e2e folders, test files) and generated folders (node_modules, dist, build, __pycache__, venv, dot folders) are left out of the inventory and of the gate. The specifications do not say so.
- An item's citations are the specification IDs on its own lines and on the comment lines directly above it. On a tie between owners, the first cited wins.
- A coverage row matches its item by kind, name and file. A moved line alone is therefore no finding, and the evidence line of an existing row is not refreshed, since the skeleton never overwrites a row. A file moved to another folder makes its old row stale and its item missing.
- retro check without --owner judges only the owners that already have a coverage file, so that unspecified legacy code does not fail it. It judges the coverage files only: the pages stay with hscaffold spec check. The shape of the --summary line is Proposed.
- The command hscaffold spec retro new and its JSON facts file are Proposed. UC-F4-05 names new in its trigger but hscaffold spec new in its main flow, and acceptance criterion 6 needs a page with its own status and its facts marked (Proposed). hscaffold spec new is not changed. A fact naming a source no page holds is refused rather than marked (Proposed).
- The journal read by findings is a JSON object with a list reports of kebab-case agent reports (Proposed). The existing RunJournal model holds no agent report and refuses unknown keys, and it is not changed here, so the orchestrator must write this shape when P5 wires the run.
- When several journals of a day repeat a line, the page keeps it once with the first journal's name.
- The gate compares with the merge base of the reference and HEAD, so commits added to the development branch afterwards are no finding. Without --base it uses origin/<git.development-branch>, or the local branch when git.host is plain. The code at the base that cannot be parsed counts as defining nothing, so every item of the file is judged.
- The gate prints 'no scanner for this file' for changed files no pack scans, but not for Markdown files, the specifications folder, skipped folders or test code, to keep the report readable.
- The command names, the exit codes 0, 1 and 2, and the keys specs.owners, specs.retro.folder and specs.retro.gate are Proposed in the use cases and taken as written. The specs section is optional, so existing harness.yaml files do not change.
- NFR-PERF-03 (10,000 source files in under 60 seconds) is Proposed. The test fails above 90 seconds, the target plus the 50 percent tolerance the existing speed test of the specification check uses.
- Q7 is open: the inventory asks every pack of the project to scan its own folders, and scans the whole project for a pack none of whose folders exists.
- No command was run while planning. check_plan.py has not been run on this plan, and the tests and conventions named in done_when were not executed.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | 8 of 14 |
| 2 | [K15](#k15), [K16](#k16), [K18](#k18), [K19](#k19) | 4 of 4 |
| 3 | [K17](#k17), [K20](#k20), [K21](#k21) | 3 of 3 |
| 4 | [K22](#k22), [K23](#k23), [K31](#k31), [K32](#k32) | 4 of 4 |
| 5 | [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | 4 of 4 |
| 6 | [K28](#k28), [K29](#k29) | 2 of 2 |
| 7 | [K30](#k30) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: code item kinds, last line and the base scanner of a pack | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K02](#k02) Tests: the specs section of harness.yaml | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K03](#k03) Tests: the models of the inventory and of the coverage | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K04](#k04) Tests: the models of an agent report and of a drawn fact | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K05](#k05) Tests: the errors of the retro-specs | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K06](#k06) Tests: the Python scanner of routes, jobs, events and states | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K07](#k07) Tests: the TypeScript scanner of routes and screens | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K08](#k08) Tests: the inventory, its owners and its speed | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K09](#k09) Tests: the coverage file and the judge of its cells | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K10](#k10) Tests: the coverage skeleton and check | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K11](#k11) Tests: a page drawn from the code | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K12](#k12) Tests: the findings page of a retro-spec run | 🧪 test-writer | none | [K26](#k26) |
| 1 | [K13](#k13) Tests: the gate and its Git base | 🧪 test-writer | none | [K27](#k27) |
| 1 | [K14](#k14) Tests: the hscaffold spec retro command | 🧪 test-writer | none | [K28](#k28) |
| 2 | [K15](#k15) Code item kinds, last line and the base scanner of a pack | 🐍 implementer | [K01](#k01) | [K17](#k17), [K20](#k20), [K21](#k21), [K22](#k22) |
| 2 | [K16](#k16) The specs section of harness.yaml | 🐍 implementer | [K02](#k02) | [K22](#k22), [K32](#k32), [K26](#k26) |
| 2 | [K18](#k18) The models of an agent report and of a drawn fact | 🐍 implementer | [K04](#k04) | [K32](#k32), [K25](#k25), [K26](#k26) |
| 2 | [K19](#k19) The errors of the retro-specs | 🐍 implementer | [K05](#k05) | [K22](#k22), [K23](#k23), [K25](#k25), [K26](#k26) |
| 3 | [K17](#k17) The models of the inventory and of the coverage | 🐍 implementer | [K03](#k03), [K15](#k15) | [K22](#k22), [K23](#k23), [K32](#k32) |
| 3 | [K20](#k20) The Python scanner of routes, jobs, events and states | 🐍 implementer | [K06](#k06), [K15](#k15) | [K22](#k22), [K31](#k31) |
| 3 | [K21](#k21) The TypeScript scanner of routes and screens | 🐍 implementer | [K07](#k07), [K15](#k15) | [K22](#k22), [K31](#k31) |
| 4 | [K22](#k22) The inventory of the code and its owners | 🐍 implementer | [K08](#k08), [K15](#k15), [K16](#k16), [K17](#k17), [K19](#k19), [K20](#k20), [K21](#k21) | [K24](#k24), [K27](#k27) |
| 4 | [K23](#k23) The coverage file and the judge of its cells | 🐍 implementer | [K09](#k09), [K17](#k17), [K19](#k19) | [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) |
| 4 | [K31](#k31) READMEs of the Python and TypeScript packs | 📝 doc-writer | [K20](#k20), [K21](#k21) | none |
| 4 | [K32](#k32) READMEs of the specification and configuration models | 📝 doc-writer | [K16](#k16), [K17](#k17), [K18](#k18) | none |
| 5 | [K24](#k24) The coverage skeleton and check | 🐍 implementer | [K10](#k10), [K22](#k22), [K23](#k23) | [K28](#k28), [K29](#k29) |
| 5 | [K25](#k25) A page drawn from the code | 🐍 implementer | [K11](#k11), [K18](#k18), [K19](#k19), [K23](#k23) | [K28](#k28), [K29](#k29) |
| 5 | [K26](#k26) The findings page of a retro-spec run | 🐍 implementer | [K12](#k12), [K16](#k16), [K18](#k18), [K19](#k19), [K23](#k23) | [K28](#k28), [K29](#k29) |
| 5 | [K27](#k27) The gate and its Git base | 🐍 implementer | [K13](#k13), [K22](#k22), [K23](#k23) | [K28](#k28), [K29](#k29) |
| 6 | [K28](#k28) The hscaffold spec retro command | 🐍 implementer | [K14](#k14), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | [K30](#k30) |
| 6 | [K29](#k29) README of the specifications module | 📝 doc-writer | [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | none |
| 7 | [K30](#k30) README of the commands | 📝 doc-writer | [K28](#k28) | none |

## Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: code item kinds, last line and the base scanner of a pack"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the specs section of harness.yaml"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the models of the inventory and of the coverage"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the models of an agent report and of a drawn fact"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the errors of the retro-specs"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the Python scanner of routes, jobs, events and states"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the TypeScript scanner of routes and screens"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the inventory, its owners and its speed"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests: the coverage file and the judge of its cells"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests: the coverage skeleton and check"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests: a page drawn from the code"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests: the findings page of a retro-spec run"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests: the gate and its Git base"]:::test_writer
    K14["K14 · 🧪 test-writer<br/>Tests: the hscaffold spec retro command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Code item kinds, last line and the base scanner of a pack"]:::implementer
    K16["K16 · 🐍 implementer<br/>The specs section of harness.yaml"]:::implementer
    K18["K18 · 🐍 implementer<br/>The models of an agent report and of a drawn fact"]:::implementer
    K19["K19 · 🐍 implementer<br/>The errors of the retro-specs"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The models of the inventory and of the coverage"]:::implementer
    K20["K20 · 🐍 implementer<br/>The Python scanner of routes, jobs, events and states"]:::implementer
    K21["K21 · 🐍 implementer<br/>The TypeScript scanner of routes and screens"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K22["K22 · 🐍 implementer<br/>The inventory of the code and its owners"]:::implementer
    K23["K23 · 🐍 implementer<br/>The coverage file and the judge of its cells"]:::implementer
    K31["K31 · 📝 doc-writer<br/>READMEs of the Python and TypeScript packs"]:::doc_writer
    K32["K32 · 📝 doc-writer<br/>READMEs of the specification and configuration models"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K24["K24 · 🐍 implementer<br/>The coverage skeleton and check"]:::implementer
    K25["K25 · 🐍 implementer<br/>A page drawn from the code"]:::implementer
    K26["K26 · 🐍 implementer<br/>The findings page of a retro-spec run"]:::implementer
    K27["K27 · 🐍 implementer<br/>The gate and its Git base"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K28["K28 · 🐍 implementer<br/>The hscaffold spec retro command"]:::implementer
    K29["K29 · 📝 doc-writer<br/>README of the specifications module"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K30["K30 · 📝 doc-writer<br/>README of the commands"]:::doc_writer
  end
  K01 --> K15
  K02 --> K16
  K04 --> K18
  K05 --> K19
  K03 --> K17
  K15 --> K17
  K06 --> K20
  K15 --> K20
  K07 --> K21
  K15 --> K21
  K08 --> K22
  K15 --> K22
  K16 --> K22
  K17 --> K22
  K19 --> K22
  K20 --> K22
  K21 --> K22
  K09 --> K23
  K17 --> K23
  K19 --> K23
  K20 --> K31
  K21 --> K31
  K16 --> K32
  K17 --> K32
  K18 --> K32
  K10 --> K24
  K22 --> K24
  K23 --> K24
  K11 --> K25
  K18 --> K25
  K19 --> K25
  K23 --> K25
  K12 --> K26
  K16 --> K26
  K18 --> K26
  K19 --> K26
  K23 --> K26
  K13 --> K27
  K22 --> K27
  K23 --> K27
  K14 --> K28
  K24 --> K28
  K25 --> K28
  K26 --> K28
  K27 --> K28
  K24 --> K29
  K25 --> K29
  K26 --> K29
  K27 --> K29
  K28 --> K30
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## Tasks

### <a id="k01"></a>K01: Tests: code item kinds, last line and the base scanner of a pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/pack/test_enums.py`
- `tests/model/extension/pack/code/item/test_item.py`
- `tests/extension/pack/test_pack.py`
- `tests/extension/pack/test_scanner.py`

**Done when:** `uv run ruff check tests/model/extension/pack tests/extension/pack` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the code item kinds the retro-specs need and of the base scanner every language pack has.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 2, flows 2a and 2b), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01, `scan`), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, `kind`). Rules: AGENT.md, its first section and "Tests".

Do:
- test_enums.py: update the pinned member list of `CodeItemKind` to the eight members; leave the `CostClass` tests alone.
- test_item.py: keep the six model tests and extend them with `last_line` (default None, equal to `line`, after `line`; refused: bool, text, 0, before `line`), and one valid construction per new kind.
- test_pack.py: a pack that sets no scanner of its own has `scanned_kinds() == []`; a pack whose `scanner` declares KINDS returns them in order; `OPERATIONS` is unchanged (12 entries).
- test_scanner.py (`TestScanner`): the base scanner declares no kind and gives no item for any source, broken source included.
Use real classes, never unittest.mock.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.enums
- class CodeItemKind(StrEnum), @unique, members sorted: CLASS="class", EVENT="event", FUNCTION="function", GAP="gap", JOB="job", ROUTE="route", SCREEN="screen", STATE="state". CostClass is unchanged.

Module hscaffold.model.extension.pack.code.item.item
- class CodeItem(BaseModel), extra="forbid", frozen=True: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int (all unchanged); new field last_line: Optional[int] = None, the last line of the item, None when the scanner does not know it. An int that is no bool, >= LINE_MIN and >= line, else SECodeItemInvalidLastLine.

Package hscaffold.model.extension.pack.code.item.exception
- exports SEInvalidCodeItemException, SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLastLine (new), SECodeItemInvalidLine, SECodeItemInvalidName. The message of SECodeItemInvalidKind names the eight kinds.

Module hscaffold.extension.pack.scanner
- class CodeItemScanner: the scanner of a pack that scans nothing, and the base of every pack's scanner.
  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = ()
  - __init__(self, logger: Optional[Logger] = None) -> None
  - items_of(self, path: str, source: str) -> List[CodeItem]: returns [] here; never raises.

Module hscaffold.extension.pack.pack
- class LanguagePack(ABC): __init__(self, logger: Optional[Logger] = None) -> None also sets self.scanner: CodeItemScanner = CodeItemScanner().
  - new concrete method scanned_kinds(self) -> List[CodeItemKind]: list(self.scanner.KINDS). It is optional, so it is not in OPERATIONS.
  - scan(self, path: str, source: str) -> List[CodeItem] stays abstract.

### <a id="k02"></a>K02: Tests: the specs section of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/spec/test_config.py`
- `tests/model/core/config/spec/retro/test_config.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run ruff check tests/model/core/config` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the new optional `specs` section of `harness.yaml`.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, "Commands and configuration": `specs.owners`, `specs.retro.folder`) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06: `specs.retro.gate`, on by default). Rules: AGENT.md, its first section, "Pydantic models" and "Tests".

Do:
- One `Test<Model>` class per new model with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`.
- Bad owners: not a map, an empty folder, an absolute folder, a `..` segment, a drive letter, an owner that is no `F<n>` or `T<nn>` (`F0`, `T1`, `X3`, 3). A folder written with backslashes or a trailing `/` is normalised.
- Bad retro folder: empty, absolute, with `..`. Bad gate: text, 1.
- harness/config/test_config.py: `specs` is None when the key is absent, is accepted when present, and comes last in the pinned field order. Change nothing else in it.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.spec.retro.config
- class SpecsRetroConfig(HarnessSection): SECTION: ClassVar[str] = "specs.retro"; folder: str = "docs/harness/retro-specs" (safe path relative to the project root, "/" separators, no trailing "/"); gate: bool = True. None becomes the default.
Package hscaffold.model.core.config.spec.retro.exception (file specs_retro_config_exceptions.py)
- SEInvalidSpecsRetroConfigException (base), SESpecsRetroConfigInvalidFolder, SESpecsRetroConfigInvalidGate.

Module hscaffold.model.core.config.spec.config
- class SpecsConfig(HarnessSection): SECTION: ClassVar[str] = "specs"; OWNER_PATTERN: ClassVar[re.Pattern[str]] = ^(F[1-9][0-9]*|T[0-9]{2})$; owners: Dict[str, str] = {} (a code folder relative to the project root to its owner, folders normalised to "/" separators without a trailing "/"); retro: SpecsRetroConfig = SpecsRetroConfig(). None becomes the default.
Package hscaffold.model.core.config.spec.exception (file specs_config_exceptions.py)
- SEInvalidSpecsConfigException (base), SESpecsConfigInvalidOwners, SESpecsConfigInvalidRetro.

Module hscaffold.model.core.config.harness.config.config
- class HarnessConfig: new last field specs: Optional[SpecsConfig] = None, after rules.

### <a id="k03"></a>K03: Tests: the models of the inventory and of the coverage

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/inventory/item/test_item.py`
- `tests/model/module/spec/coverage/test_enums.py`
- `tests/model/module/spec/coverage/row/test_row.py`
- `tests/model/module/spec/coverage/finding/test_finding.py`

**Done when:** `uv run ruff check tests/model/module/spec` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the models that hold an inventoried item, a coverage row and a coverage finding.

Specifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, fields and lifecycle) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 2 and 3). Rules: AGENT.md, its first section, "Pydantic models" and "Tests".

Do: one `Test<Model>` class per model with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`, asserting the specific exception of each field; one `TestEnums` class for the enum, pinning its members, their order and their kebab-case values.

Interface (the tests and the code meet on it): All models: BaseModel, extra="forbid", frozen=True, validators mode="before". Texts are stripped and refused when empty unless said otherwise. A line is an int >= 1, never a bool. A file is a relative path with "/" separators.

Module hscaffold.model.module.spec.inventory.item.item
- class SpecInventoryItem: UNOWNED: ClassVar[str] = "unowned"; LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int; citations: List[str] = []; owner: str = "unowned" (F&lt;n>, T&lt;nn> or unowned); pack: str.
Package hscaffold.model.module.spec.inventory.item.exception (file spec_inventory_item_exceptions.py)
- SEInvalidSpecInventoryItemException (base), SESpecInventoryItemInvalidCitations, ...InvalidFile, ...InvalidKind, ...InvalidLine, ...InvalidName, ...InvalidOwner, ...InvalidPack (each prefixed SESpecInventoryItem).

Module hscaffold.model.module.spec.coverage.enums
- class SpecCoverageState(StrEnum), @unique: COVERED="covered", EMPTY="empty", INVALID="invalid", MISSING="missing", STALE="stale".

Module hscaffold.model.module.spec.coverage.row.row
- class SpecCoverageRow: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; item: str; file: str (the source file of the item); evidence_line: int; covered_by: str = "" (may be empty); row_line: int (the line of the row in the coverage file).
Package hscaffold.model.module.spec.coverage.row.exception (file spec_coverage_row_exceptions.py)
- SEInvalidSpecCoverageRowException (base), SESpecCoverageRowInvalidCoveredBy, SESpecCoverageRowInvalidEvidenceLine, SESpecCoverageRowInvalidFile, SESpecCoverageRowInvalidItem, SESpecCoverageRowInvalidKind, SESpecCoverageRowInvalidRowLine.

Module hscaffold.model.module.spec.coverage.finding.finding
- class SpecCoverageFinding: LINE_MIN: ClassVar[int] = 1; file: str (the coverage file); line: int = 1; state: SpecCoverageState; kind: CodeItemKind; item: str; reason: str.
Package hscaffold.model.module.spec.coverage.finding.exception (file spec_coverage_finding_exceptions.py)
- SEInvalidSpecCoverageFindingException (base), SESpecCoverageFindingInvalidFile, SESpecCoverageFindingInvalidItem, SESpecCoverageFindingInvalidKind, SESpecCoverageFindingInvalidLine, SESpecCoverageFindingInvalidReason, SESpecCoverageFindingInvalidState.

### <a id="k04"></a>K04: Tests: the models of an agent report and of a drawn fact

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/retro/note/test_note.py`
- `tests/model/module/spec/retro/report/test_enums.py`
- `tests/model/module/spec/retro/report/test_report.py`
- `tests/model/module/spec/drawing/fact/test_fact.py`

**Done when:** `uv run ruff check tests/model/module/spec` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the models that hold what a retro-spec agent reports and a fact drawn from the code.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, main flow 3 and 4, flow 2b) and docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04). Rules: AGENT.md, its first section, "Pydantic models" and "Tests".

Do: one `Test<Model>` class per model with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`; a `TestEnums` class for the role. For the report, prove that an absent list stays None (not reported) while an empty list stays empty (reported, nothing found), and that kebab-case keys are read.

Interface (the tests and the code meet on it): All models: BaseModel, extra="forbid", frozen=True, validators mode="before", texts stripped and refused when empty.

Module hscaffold.model.module.spec.retro.note.note
- class RetroNote: source: str (the item or the page concerned); text: str (one line, line breaks folded to one space).
Package hscaffold.model.module.spec.retro.note.exception (file retro_note_exceptions.py)
- SEInvalidRetroNoteException (base), SERetroNoteInvalidSource, SERetroNoteInvalidText.

Module hscaffold.model.module.spec.retro.report.enums
- class RetroRole(StrEnum), @unique: REVIEWER="reviewer", WRITER="writer".
Module hscaffold.model.module.spec.retro.report.report
- class RetroReport, kebab-case aliases, populate_by_name=True: owner: str (F&lt;n>, T&lt;nn> or unowned); role: RetroRole; probable_bugs, unsourced_facts, open_questions, remaining, harness_problems: each Optional[List[RetroNote]] = None, None meaning not reported (keys probable-bugs, unsourced-facts, open-questions, remaining, harness-problems).
Package hscaffold.model.module.spec.retro.report.exception (file retro_report_exceptions.py)
- SEInvalidRetroReportException (base), SERetroReportInvalidNotes (shared by the five lists), SERetroReportInvalidOwner, SERetroReportInvalidRole.

Module hscaffold.model.module.spec.drawing.fact.fact
- class DrawnFact: section: str (the title of a section of the template, without "## "); text: str (one line, line breaks folded to one space); source: Optional[str] = None (the specification or decision ID that states the fact).
Package hscaffold.model.module.spec.drawing.fact.exception (file drawn_fact_exceptions.py)
- SEInvalidDrawnFactException (base), SEDrawnFactInvalidSection, SEDrawnFactInvalidSource, SEDrawnFactInvalidText.

### <a id="k05"></a>K05: Tests: the errors of the retro-specs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/exception/test_spec_errors.py`

**Done when:** `uv run ruff check tests/module/spec/exception` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the errors do not exist yet.

**Brief:**

Write the tests of the five new errors of the specifications module.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, error flow 2a), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, error flow 2a). Rules: AGENT.md, "Exceptions" and "Tests".

Do: one class `TestSpecErrors`, parametrised on the five errors: each is an `SESpecError`, carries its exit code, keeps its cause and its action, and is exported by the package.

Interface (the tests and the code meet on it): Package hscaffold.module.spec.exception (file spec_errors.py), each a subclass of SESpecError built as SEx(cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2):
- SESpecBaseUnreadable: the Git base of the gate cannot be read.
- SESpecCoverageUnreadable: a coverage file is not UTF-8, or its table cannot be parsed.
- SESpecDateInvalid: the date of the findings page is not a YYYY-MM-DD date.
- SESpecFactsInvalid: the facts file of a drawn page cannot be read or is refused.
- SESpecJournalMissing: no readable journal of a retro-spec run remains.
The existing SESpecOwnerFolderMissing (ExitCode.USAGE) is reused for an unknown owner.

### <a id="k06"></a>K06: Tests: the Python scanner of routes, jobs, events and states

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/python/code/item/test_scanner.py`
- `tests/extension/pack/python/test_other_operations.py`

**Done when:** `uv run ruff check tests/extension/pack/python` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the Python pack's scanner.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, "Adapters involved", flow 2c), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01, `scan` reports an unparsable file as a gap), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section and "Tests".

Do:
- code/item/test_scanner.py: each kind and each form of the interface, exact name, line and last_line; a prefix joined; a path that is no literal; nested functions and methods; a syntax error gives one GAP; a file that is not Python gives nothing; CRLF source; a Windows path gives the same items as the POSIX one; the scanned code is never run (a source whose import would fail still scans).
- test_other_operations.py: replace `test_scan_gives_nothing_and_never_raises` by tests through `PythonPack`: `scan` gives a ROUTE item for a FastAPI route, nothing for a plain function, a GAP for broken source and never raises; `scanned_kinds()` gives event, job, route, state. Leave the other tests of the file alone.

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.python.code.item.scanner
- class PythonCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:
  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (EVENT, JOB, ROUTE, STATE)
  - EXTENSIONS: ClassVar[Tuple[str, ...]] = (".py",)
  - __init__(self, logger: Optional[Logger] = None) -> None
  - items_of(self, path: str, source: str) -> List[CodeItem]: sorted by line then name, file with "/" separators; reads the syntax tree only, runs nothing, never raises.
What it finds (each item sets last_line):
- ROUTE: a function decorated with &lt;x>.get|post|put|patch|delete|options|head("&lt;path>"), name "&lt;METHOD> &lt;path>"; &lt;x>.api_route("&lt;path>", methods=[...]) gives one item per method (GET without methods); &lt;x>.websocket("&lt;path>") gives "WEBSOCKET &lt;path>". The path may be the keyword path=. The literal prefix of &lt;x> = APIRouter(prefix="...") in the same module is put before the path. A decorator whose path is no text starting with "/" or empty is no route. line is the decorator's, last_line the end of the function.
- JOB: a function whose decorator's last name is cron, job, periodic_task, scheduled_job, shared_task or task, called or not; name is the function's; line the decorator's, last_line the end of the function.
- EVENT: a class with a base whose last name ends with "Event"; name, line and last_line of the class.
- STATE: each member assigned in a class whose name ends with State or Status and with a base whose last name is Enum, StrEnum or IntEnum; name "&lt;Class>.&lt;MEMBER>", line and last_line of the member.
- GAP: one item for a source that cannot be parsed, name the file, line the error's line or 1.

Module hscaffold.extension.pack.python.python
- class PythonPack(LanguagePack): self.scanner is a PythonCodeItemScanner; scan(path, source) returns self.scanner.items_of(path, source); scanned_kinds() returns [EVENT, JOB, ROUTE, STATE].

### <a id="k07"></a>K07: Tests: the TypeScript scanner of routes and screens

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/typescript/code/test_scanner.py`

**Done when:** `uv run ruff check tests/extension/pack/typescript/code` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Extend the tests of the TypeScript pack's scanner with the screens of the router files.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, acceptance criterion 2, "Adapters involved"), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01). Rules: AGENT.md, its first section and "Tests".

Do:
- Update `test_a_route_is_found_in_a_router_file`: the entry `{ path: '/about', component: About }` now gives the ROUTE `/about` and the SCREEN `About`, both at line 2.
- Add: the three forms of a screen of the interface, a component rendered by two entries listed once at its first line, an entry with no component (a redirect) giving a route only, a component outside a router file giving no screen, `last_line` of a route entry written on several lines, `KINDS`, and the same through `TypeScriptPack.scan` and `TypeScriptPack.scanned_kinds`.
- Keep every other test as it is: classes, functions, gaps and CRLF behave as before.

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.typescript.code.scanner
- class TypeScriptCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:
  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, SCREEN), the kinds of the retro-specs; classes, functions and gaps are still returned by items_of
  - EXTENSIONS: unchanged (".ts", ".tsx", ".mts", ".cts", ".vue")
  - __init__(self, logger: Optional[Logger] = None) -> None
  - items_of(self, path: str, source: str) -> List[CodeItem]: unchanged signature and order (by line; at one line the route comes before the screen); never raises.
What changes:
- ROUTE: as today (a path: '...' entry of a router file), with last_line the last line of the entry's object or element.
- SCREEN (new), in router files only, one item per component and file, at the line where the first entry names it, with last_line the last line of that entry. Its name is the component's:
  - component: About gives About;
  - component: () => import('../views/AboutView.vue') gives AboutView (the file name without its extension);
  - element: &lt;About /> or element={&lt;About />} gives About.
- An entry with no component gives no screen. CLASS, FUNCTION and GAP items keep last_line None.

hscaffold.extension.pack.typescript.typescript.TypeScriptPack is not changed: it already sets self.scanner to this class, so scanned_kinds() returns [ROUTE, SCREEN].

### <a id="k08"></a>K08: Tests: the inventory, its owners and its speed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/inventory/test_inventory.py`
- `tests/module/spec/inventory/test_speed.py`
- `tests/module/spec/inventory/owner/test_owner.py`

**Done when:** `uv run ruff check tests/module/spec/inventory` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the inventory of the code, on a sample Python project and a sample TypeScript project written in `tmp_path`.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 1 to 3, flows 1a, 2a, 2b, 2c, criteria 1, 2 and 8), docs/specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md (FL-F4-02), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, `owner`), docs/specs/05-non-functional/performance.md (NFR-PERF-03), docs/specs/07-questions/q7-several-language-packs-in-one-project.md (Q7). Rules: AGENT.md, its first section and "Tests".

Use the existing helper `tests.module.spec.check.helpers.CheckProject(tmp_path)` for the project (root, docs, roots(), owner F4, pages UC-F4-01, BR-F4-01, BR-F4-02, D1), and `TerminalConsole(probe=TtyProbe(interactive=False))` with `tests.module.lifecycle.tty.TtyProbe` to read the output. Change neither helper: another ticket holds them. Rewrite harness.yaml in the test for TypeScript and for `specs.owners`.

Do:
- Criterion 1: three FastAPI routes give exactly three route lines with file and line. Criterion 2: a router file with two components gives two screen lines.
- Owner by citations, by the longest folder of `specs.owners`, else `unowned`; `--owner` filters; an unknown owner raises SESpecOwnerFolderMissing naming the known owners.
- JSON output; a file that cannot be parsed or is not UTF-8 listed as `unreadable` while the others are scanned; skipped folders and test code; the project's files byte for byte unchanged.
- test_speed.py: 10,000 small source files in at most 90 s (the 60 s target and its 50 percent tolerance, as tests/module/spec/check/test_speed.py measures).

Interface (the tests and the code meet on it): Module hscaffold.module.spec.inventory.owner.owner
- class SpecInventoryOwner: __init__(self, owners: Dict[str, str], logger: Optional[Logger] = None) -> None (owners is specs.owners)
  - owner_of(self, file: str, citations: List[str]) -> str: the owner (F&lt;n> or T&lt;nn>) the IDs name most, the first cited on a tie (UC-F4-01 names F4, REQ-T01-06 names T01, D1 names none); else the owner of the longest folder of owners that holds the file, compared by whole path segments ("." holds every file); else "unowned".

Module hscaffold.module.spec.inventory.inventory
- class SpecInventory(SpecFlow):
  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, JOB, EVENT, STATE, SCREEN); UNREADABLE: ClassVar[str] = "unreadable" (how a GAP item's kind is printed)
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - inventory(self, owner: Optional[str] = None, as_json: bool = False) -> ExitCode: prints one line per item "&lt;kind>\t&lt;name>\t&lt;file>:&lt;line>\t&lt;owner>\t&lt;IDs joined by \", \">" through console.write, or one JSON array of objects {kind, name, file, line, owner, pack, citations}; ExitCode.SUCCESS.
  - items(self, config: HarnessConfig) -> List[SpecInventoryItem]: every item of KINDS and every GAP of the project, sorted by file, line, kind, name.
  - items_of(self, config: HarnessConfig, file: str, source: str) -> Optional[List[SpecInventoryItem]]: the items of one file, None when no pack of the project scans it.
  - is_code(self, file: str) -> bool: False in a folder whose name starts with ".", in node_modules, dist, build, __pycache__, venv, and for test code (folders tests, test, e2e; files test_*.py, *_test.py, conftest.py, *.test.*, *.spec.*).
  - scanned_kinds(self, config: HarnessConfig) -> List[CodeItemKind]: the kinds of KINDS some pack of the project scans, in the order of KINDS.
  - check_owner(self, owner: str) -> None: accepts "unowned" and an owner with a folder fNN-* or tNN-* in the specifications; raises SESpecOwnerFolderMissing (exit 2), whose message names the known owners.
- Citations of an item: the IDs matching SpecTree.citation_pattern() on its lines line..last_line and on the comment lines directly above it, in order, without repeats.
- A file that is not UTF-8 gives one GAP item named after the file, at line 1.

SpecInventoryItem (hscaffold.model.module.spec.inventory.item.item): kind: CodeItemKind, name: str, file: str, line: int, citations: List[str], owner: str, pack: str.

### <a id="k09"></a>K09: Tests: the coverage file and the judge of its cells

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/coverage/file/test_file.py`
- `tests/module/spec/coverage/cell/test_cell.py`

**Done when:** `uv run ruff check tests/module/spec/coverage` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the coverage file of an owner and of the validity of a Covered by cell.

Specifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03: fields, storage, format), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, flows 2b, 4a, 7a, 7b), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section and "Tests".

Use `tests.module.spec.check.helpers.CheckProject(tmp_path)` for a project with the pages UC-F4-01, BR-F4-01, BR-F4-02 and D1; do not change it, another ticket holds it.

Do:
- File: the exact text written for two items; the evidence link leads to the source file from the coverage file; a second write with the same items leaves the bytes unchanged; a new item adds one row at the end and keeps filled cells and any text a person added; a name with `|` round-trips; the not scanned kinds are listed; a GAP item keeps a row of kind `unreadable`; a damaged table or a file that is not UTF-8 raises SESpecCoverageUnreadable.
- Cell: one ID, several IDs, an unknown ID named in the reason, text that is neither form, a technical link with an existing page and anchor, with a missing page, with a missing anchor, a decision that exists and one that does not, a decision form naming an ID that is no decision, and both icons with and without the variation selector.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.file.file
- class SpecCoverageFile: the coverage file of one owner.
  - __init__(self, root: Path, folder: str, owner: str, logger: Optional[Logger] = None) -> None; folder is specs.retro.folder
  - attributes path: Path (&lt;root>/&lt;folder>/coverage/&lt;owner>.md) and relative: str (the same from the root, with "/")
  - exists(self) -> bool
  - rows(self) -> List[SpecCoverageRow]: [] when the file does not exist; raises SESpecCoverageUnreadable.
  - write(self, items: List[SpecInventoryItem], scanned: List[CodeItemKind]) -> int: creates the file, or adds only the rows of items it does not hold and refreshes its two Scanned lines; never changes another line; returns the number of rows added; writes nothing when nothing changes. Two items with the same kind, name and file are one row.
- Text of a new file:
  # Coverage of &lt;owner>
  (blank)
  **Scanned:** &lt;kinds joined by ", ", or none>
  **Not scanned:** &lt;the kinds of route, job, event, state, screen no pack scans, or none>
  (blank)
  | Kind | Item | Evidence | Covered by |
  | --- | --- | --- | --- |
  | route | POST /v1/imports | [src/api/imports.py#L42](&lt;relative path to the file>#L42) |  |
  The two Scanned lines are separate paragraphs, with a blank line between them. "|" in a cell is written "\|". The kind of a GAP item is written "unreadable". Line breaks are "\n".

Module hscaffold.module.spec.coverage.cell.cell
- class SpecCoverageCell: __init__(self, root: Path, tree: SpecTree, logger: Optional[Logger] = None) -> None
  - reason(self, text: str, file: Path) -> Optional[str]: None when the cell is valid, else why it is not, in one sentence; file is the coverage file the links are relative to. An empty cell gives "the Covered by cell is empty.".
  - Valid: specification IDs separated by commas that each have a page; "🛠️ technical: [page](link#anchor)" with an existing page inside the project and an existing anchor; "🚫 not specified: D&lt;n>" with an existing decision. The variation selector U+FE0F of the icons is ignored.

Models: SpecInventoryItem(kind, name, file, line, citations=[], owner="unowned", pack) in hscaffold.model.module.spec.inventory.item.item; SpecCoverageRow(kind, item, file, evidence_line, covered_by="", row_line) in hscaffold.model.module.spec.coverage.row.row. Error: SESpecCoverageUnreadable in hscaffold.module.spec.exception.

### <a id="k10"></a>K10: Tests: the coverage skeleton and check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/coverage/test_skeleton.py`
- `tests/module/spec/coverage/test_check.py`

**Done when:** `uv run ruff check tests/module/spec/coverage` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the two flows on the coverage files: writing the skeleton and checking the rows.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 4, 7 and 8, flows 2b, 4a, 8a, criteria 3, 4, 5 and 7), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, lifecycle), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section and "Tests".

Use `tests.module.spec.check.helpers.CheckProject(tmp_path)` (owner F4, pages UC-F4-01, BR-F4-01, BR-F4-02, D1), changing it nowhere, and read the output through `TerminalConsole(probe=TtyProbe(interactive=False))` of `tests.module.lifecycle.tty`. Write the source files in the test; a TypeScript router file or FastAPI routes both do.

Do:
- test_skeleton.py: the file is written; a second run leaves filled cells and bytes unchanged; a new route adds one row; a kind no pack scans (job for a TypeScript project) is listed as not scanned; an unknown owner is refused and nothing is written.
- test_check.py: nothing printed and exit 0 when every cell is valid; one finding each for an empty cell, an unknown ID, a stale row and a missing row, with file, line, state and reason, and exit 1; no `--owner` checks every coverage file; `--owner` with no file gives a finding that names the skeleton command; `--summary`.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.coverage
- class SpecCoverage(SpecFlow):
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - skeleton(self, owner: str) -> ExitCode: refuses an unknown owner (SESpecOwnerFolderMissing, exit 2), writes &lt;specs.retro.folder>/coverage/&lt;owner>.md or adds the rows of new items, prints "&lt;relative path>: &lt;n> rows added." and returns ExitCode.SUCCESS.
  - check(self, owner: Optional[str] = None, summary: bool = False) -> ExitCode: prints nothing and returns ExitCode.SUCCESS without a finding, else prints the findings and returns ExitCode.FAILURE.
  - findings(self, config: HarnessConfig, owner: Optional[str] = None) -> List[SpecCoverageFinding], sorted by file, line, item. Without an owner, the owners that have a coverage file are judged.
- Line of a finding: "FAIL  &lt;coverage file>  line &lt;n>  &lt;state>  &lt;kind> &lt;item>: &lt;reason>" (two spaces between the parts), the kind of a GAP printed "unreadable".
- States: empty (blank cell), invalid (the cell's reason), stale (no item of the code has the row's kind, name and file), missing (an item of the owner has no row, line 1 of the file). A stale row is reported once, as stale. A row matches its item by kind, name and file; a moved line alone is no finding.
- With an owner that has no coverage file: one missing finding per item, whose reason names "hscaffold spec retro skeleton --owner &lt;owner>"; no item, no finding.
- With summary, one line per owner replaces the findings: "&lt;owner>\t&lt;covered> covered\t&lt;empty> empty\t&lt;invalid> invalid\t&lt;missing> missing\t&lt;stale> stale"; the exit code is the same.

SpecCoverageFinding (hscaffold.model.module.spec.coverage.finding.finding): file: str, line: int, state: SpecCoverageState, kind: CodeItemKind, item: str, reason: str. SpecCoverageState (hscaffold.model.module.spec.coverage.enums): COVERED, EMPTY, INVALID, MISSING, STALE.
Default coverage folder: docs/harness/retro-specs/coverage.

### <a id="k11"></a>K11: Tests: a page drawn from the code

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/coverage/drawing/test_drawing.py`

**Done when:** `uv run ruff check tests/module/spec/coverage/drawing` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the creation of a page drawn from the code.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 5 and 6, postconditions, criterion 6), docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md (UC-F4-02). Rules: AGENT.md, its first section and "Tests".

Use `tests.module.spec.check.helpers.CheckProject(tmp_path)` (owner F4, with its business-rules and use-cases folders), changing it nowhere, and `TerminalConsole(probe=TtyProbe(interactive=False))` of `tests.module.lifecycle.tty`.

Do: the status line of the page; every section of the kind's template present once and in order; a fact with no source ends with `(Proposed)`; a fact with an existing source ends with its ID and not with `(Proposed)`; a section with no fact keeps its template body; a Mermaid block of a section is kept; a page without facts; the same kind, owner and title twice gives one page; each refusal of the facts file (missing, not JSON, not a list, unknown key, unknown section, unknown source) raises SESpecFactsInvalid and leaves the project byte for byte unchanged.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.drawing.drawing
- class SpecPageDrawing(SpecFlow):
  - STATUS: ClassVar[str] = "🔄 drawn from the code"; PROPOSED: ClassVar[str] = "(Proposed)"
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str] = None) -> ExitCode: prints "&lt;ID> &lt;path>" and returns ExitCode.SUCCESS. facts is the path of a JSON file, relative to the project root or absolute.
- Facts file: a JSON list of objects {"section": "Statement", "text": "...", "source": "BR-F4-01"}, source optional, read as DrawnFact.
- The facts are validated before anything is written. SESpecFactsInvalid (exit 2) for a file that cannot be read, is no such list, names a section the kind's template has not, or a source no page holds.
- The page is created through SpecPageCreation, whose refusals (SESpecKindUnknown, SESpecOwnerInvalid, SESpecOwnerFolderMissing) are unchanged. Its status line becomes "**Status:** 🔄 drawn from the code".
- In each section the facts name, the template's guidance is replaced by one line per fact, in the order of the file: "- &lt;text> (Proposed)" without a source, "- &lt;text> (&lt;ID>)" with one. A text that already ends with "(Proposed)" is not marked twice. A Mermaid block of the section is kept, the facts after it. Other sections keep the template's body, and the order of the sections never changes.
- When the owner already has a page of this kind with this title, nothing is written and its ID and path are printed.

DrawnFact (hscaffold.model.module.spec.drawing.fact.fact): section: str, text: str, source: Optional[str] = None. Error: SESpecFactsInvalid in hscaffold.module.spec.exception.

### <a id="k12"></a>K12: Tests: the findings page of a retro-spec run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/coverage/finding/test_finding.py`
- `tests/module/spec/coverage/finding/test_refusal.py`

**Done when:** `uv run ruff check tests/module/spec/coverage/finding` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the collection of the agents' findings.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, every flow and criterion), docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04). Rules: AGENT.md, its first section and "Tests".

Use `tests.module.spec.check.helpers.CheckProject(tmp_path)`, changing it nowhere, and `TerminalConsole(probe=TtyProbe(interactive=False))` of `tests.module.lifecycle.tty`. Always pass a date.

Do:
- test_finding.py: one writer report with two probable bugs and one open question gives the three lines under the owner, each with its source; two journals of the day in one page, a repeated line once; a second run merges into the page of the day and changes nothing when nothing is new; an absent list reads `not reported`, an empty one `None.`; `out`; the path and the counts printed; `hscaffold spec check` (SpecCheck of `CheckProject.run()`) still passes with the page written; only "\n" line breaks.
- test_refusal.py: a journal that is missing, not JSON, or no retro-spec run is named and skipped; none left raises SESpecJournalMissing and writes no page; a bad date raises SESpecDateInvalid; a page that cannot be written (a folder at its path) prints the reason and the findings and returns FAILURE; the journals are untouched.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.finding.finding
- class SpecRetroFindings(SpecFlow):
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - findings(self, journals: List[str], date: Optional[str] = None, out: Optional[str] = None) -> ExitCode: journals are paths relative to the project root or absolute; date is YYYY-MM-DD, today when None; out is a page relative to the project root, &lt;specs.retro.folder>/runs/&lt;date>.md when None.
- Journal: a JSON object whose key "reports" is a non-empty list of objects read as RetroReport; other keys of the journal are ignored. A journal that cannot be read, or with no valid "reports", is printed as "Skipped &lt;journal>: &lt;reason>". When none remains: SESpecJournalMissing (exit 2). A bad date: SESpecDateInvalid (exit 2). An out outside the project: SESpecFolderInvalid (exit 2).
- Page:
  # Findings of the retro-spec run of &lt;date>
  ## &lt;owner>, the owners sorted
  ### Probable bugs, ### Unsourced facts, ### Open questions, ### Remaining, ### Harness problems, in this order
  one line per note: "- &lt;text> (source: &lt;source>, journal: &lt;journal file name>)"
  A list no report of the owner gives reads "not reported"; a list given empty reads "None.". A blank line separates the blocks.
- The same owner, list, text and source are one line, with the first journal. A page that exists is merged: its lines stay, the new ones are added after them.
- Prints "&lt;page>" then per owner "&lt;owner>\t&lt;n> probable bugs\t&lt;n> unsourced facts\t&lt;n> open questions\t&lt;n> remaining\t&lt;n> harness problems"; returns ExitCode.SUCCESS. When the page cannot be written, prints the reason then the page's text and returns ExitCode.FAILURE.

RetroReport (hscaffold.model.module.spec.retro.report.report): keys owner, role (writer or reviewer), and the optional lists probable-bugs, unsourced-facts, open-questions, remaining, harness-problems of RetroNote {source, text}; an absent list is None. Errors SESpecJournalMissing, SESpecDateInvalid, SESpecFolderInvalid in hscaffold.module.spec.exception.

### <a id="k13"></a>K13: Tests: the gate and its Git base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/gate/test_gate.py`
- `tests/module/spec/gate/test_skip.py`
- `tests/module/spec/gate/base/test_base.py`

**Done when:** `uv run ruff check tests/module/spec/gate` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the gate on real Git repositories in `tmp_path`.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, every flow and criterion), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03). Rules: AGENT.md, its first section and "Tests" (a coroutine runs through `asyncio.run`, no mock).

Use `tests.module.spec.check.helpers.CheckProject(tmp_path)`, changing it nowhere, and `TerminalConsole(probe=TtyProbe(interactive=False))` of `tests.module.lifecycle.tty`. Make the repository with the existing `GitProcess` of hscaffold.core.git.process.process (init with a branch name, a local user name and address, add, commit).

Do:
- test_gate.py: an added route with no ID and no row exits 1 with kind, name, file and line; a route citing an existing ID, or with a valid row in its owner's coverage file, exits 0 and prints nothing; a cited ID no page holds, and an invalid cell, exit 1 with the reason; a legacy route left alone in a changed file exits 0; a new untracked file; a moved file judged in its new place; a committed change on a branch; commits added to the base after the branch started are no finding; files named.
- test_skip.py: a file no pack scans is named and changes no exit code; a Markdown page and test code are silent; a file that no longer parses exits 1; a deleted file is skipped; `specs.retro.gate: false` exits 0.
- base/test_base.py: an unknown reference, a folder that is no repository and a repository with no commit raise SESpecBaseUnreadable naming the base; `text` gives None for a file absent at the base; file names with spaces and accents.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.gate.base.base
- class SpecGateBase: __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
  - async resolve(self, reference: str) -> str: the commit where HEAD left the reference (its merge base); raises SESpecBaseUnreadable (exit 2), whose message names the reference.
  - async changed(self, commit: str) -> List[str]: the files of the project changed since the commit, committed, staged, unstaged and untracked, relative to the root with "/", sorted; deleted files left out, a moved file under its new name.
  - async text(self, commit: str, file: str) -> Optional[str]: the file at the commit, None when it is not there; raises SESpecBaseUnreadable when Git fails.

Module hscaffold.module.spec.gate.gate
- class SpecGate(SpecFlow):
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, base: Optional[SpecGateBase] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - async gate(self, reference: Optional[str] = None, files: Optional[List[str]] = None) -> ExitCode. reference None means origin/&lt;git.development-branch>, or the local &lt;git.development-branch> when git.host is plain. files None or empty means the changed files; files named are relative to the project root.
- An item is added when the file at the base defines no item of the same kind and name; every item is added when the file is not at the base or cannot be parsed there. Only route, job, event, state and screen items are judged.
- An added item is specified when an ID it cites has a page, or when the row of its kind, name and file in its owner's coverage file has a valid cell.
- Output, one line each, sorted by file then line: "FAIL  &lt;file>  line &lt;n>  &lt;kind> &lt;name>: &lt;reason>" for an added item that is not specified; "FAIL  &lt;file>  line &lt;n>  unreadable &lt;file>: the file cannot be parsed." for a changed file that cannot be parsed; "SKIP  &lt;file>  no scanner for this file" for a file no pack scans, which never changes the exit code. Markdown files, the specifications folder, skipped folders and test code print nothing.
- ExitCode.FAILURE with a FAIL line, else ExitCode.SUCCESS. specs.retro.gate false: prints nothing, ExitCode.SUCCESS.
Error: SESpecBaseUnreadable in hscaffold.module.spec.exception.

### <a id="k14"></a>K14: Tests: the hscaffold spec retro command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/test_retro.py`
- `tests/command/spec/test_spec.py`

**Done when:** `uv run ruff check tests/command/spec` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.

**Brief:**

Write the tests of the command group `hscaffold spec retro`, through the real application.

Specifications: docs/specs/03-technical/repository-layout.md (one Typer command class per command, holding no logic), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07), "Commands and configuration" of each. Rules: AGENT.md, its first section and "Tests".

Follow the guarded run of the existing tests/command/spec/test_check.py (`HscaffoldCommand().application()` run through `ErrorReport().guard`) and `tests.module.spec.check.helpers.CheckProject`, changing neither.

Do:
- test_retro.py: `inventory` lists a route of a source file on stdout, `--json` prints valid JSON; `skeleton --owner F4` then `check --owner F4` exits 1 on the empty cell, and 0 with empty stdout once it is filled; `new br --owner F4 --title "..."` creates a page; `gate --base <unknown>` exits 2 and names the base; `findings <journal> --date 2026-01-02` writes the page; an unknown owner exits 2; `skeleton` with no owner exits 2.
- test_spec.py: the `spec` group holds one sub-group, `retro`, with the six sub-commands in order; keep the existing assertions on `init`, `new` and `check`.

Interface (the tests and the code meet on it): Module hscaffold.command.spec.retro
- class RetroCommand(LifecycleCommand): NAME: ClassVar[str] = "retro"; HELP and one &lt;NAME>_HELP ClassVar per sub-command and option
  - __init__(self, logger: Optional[Logger] = None) -> None
  - callback(self) -> Callable[..., None]: the bound check method
  - register(self, app: typer.Typer) -> None: adds the group retro with inventory, skeleton, new, check, gate, findings, in this order
  - inventory(ctx, owner: Optional[str] --owner, as_json: bool --json, folder: Optional[str] --folder) calls SpecInventory(roots, folder).inventory(owner, as_json)
  - skeleton(ctx, owner: str --owner, required, folder --folder) calls SpecCoverage(roots, folder).skeleton(owner)
  - new(ctx, kind: str argument, title: str --title, required, owner: Optional[str] --owner, facts: Optional[str] --facts, folder --folder) calls SpecPageDrawing(roots, folder).new(kind, owner, title, facts)
  - check(ctx, owner: Optional[str] --owner, summary: bool --summary, folder --folder) calls SpecCoverage(roots, folder).check(owner, summary)
  - gate(ctx, files: Optional[List[str]] argument, base: Optional[str] --base, folder --folder) calls asyncio.run(SpecGate(roots, folder).gate(base, files))
  - findings(ctx, journals: List[str] argument, required, date: Optional[str] --date, out: Optional[str] --out, folder --folder) calls SpecRetroFindings(roots, folder).findings(journals, date, out)
  Each sub-command ends with self._leave(ctx, code). Exit codes: 0 success, 1 findings, 2 usage or a check that could not run.

Module hscaffold.command.spec.spec
- class SpecCommand: register(app) also registers RetroCommand() on the spec group; registered_commands stays init, new, check.

### <a id="k15"></a>K15: Code item kinds, last line and the base scanner of a pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K17](#k17), [K20](#k20), [K21](#k21), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/pack/enums.py`
- `src/hscaffold/model/extension/pack/code/item/item.py`
- `src/hscaffold/model/extension/pack/code/item/exception/__init__.py`
- `src/hscaffold/model/extension/pack/code/item/exception/code_item_exceptions.py`
- `src/hscaffold/extension/pack/scanner.py`
- `src/hscaffold/extension/pack/pack.py`

**Done when:** `uv run pytest tests/model/extension/pack tests/extension/pack/test_pack.py tests/extension/pack/test_scanner.py tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Add the code item kinds of the retro-specs, the last line of an item, and the base scanner every language pack has.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 2, flows 2a and 2b), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03). Rules: AGENT.md, its first section, "Pydantic models", "Docstrings and comments", "Exceptions".

Do: implement the interface. Keep `scan` abstract, leave `OPERATIONS` and the interface version as they are, and change neither src/hscaffold/extension/pack/python/python.py nor src/hscaffold/extension/pack/typescript/typescript.py: both call `super().__init__()`, so they get the base scanner. The scanner stays a file beside pack.py: a new folder in src/hscaffold/extension/pack/ would be read as a language pack.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.enums
- class CodeItemKind(StrEnum), @unique, members sorted: CLASS="class", EVENT="event", FUNCTION="function", GAP="gap", JOB="job", ROUTE="route", SCREEN="screen", STATE="state". CostClass is unchanged.

Module hscaffold.model.extension.pack.code.item.item
- class CodeItem(BaseModel), extra="forbid", frozen=True: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int (all unchanged); new field last_line: Optional[int] = None, the last line of the item, None when the scanner does not know it. An int that is no bool, >= LINE_MIN and >= line, else SECodeItemInvalidLastLine.

Package hscaffold.model.extension.pack.code.item.exception
- exports SEInvalidCodeItemException, SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLastLine (new), SECodeItemInvalidLine, SECodeItemInvalidName. The message of SECodeItemInvalidKind names the eight kinds.

Module hscaffold.extension.pack.scanner
- class CodeItemScanner: the scanner of a pack that scans nothing, and the base of every pack's scanner.
  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = ()
  - __init__(self, logger: Optional[Logger] = None) -> None
  - items_of(self, path: str, source: str) -> List[CodeItem]: returns [] here; never raises.

Module hscaffold.extension.pack.pack
- class LanguagePack(ABC): __init__(self, logger: Optional[Logger] = None) -> None also sets self.scanner: CodeItemScanner = CodeItemScanner().
  - new concrete method scanned_kinds(self) -> List[CodeItemKind]: list(self.scanner.KINDS). It is optional, so it is not in OPERATIONS.
  - scan(self, path: str, source: str) -> List[CodeItem] stays abstract.

### <a id="k16"></a>K16: The specs section of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K22](#k22), [K32](#k32), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/spec/__init__.py`
- `src/hscaffold/model/core/config/spec/config.py`
- `src/hscaffold/model/core/config/spec/exception/__init__.py`
- `src/hscaffold/model/core/config/spec/exception/specs_config_exceptions.py`
- `src/hscaffold/model/core/config/spec/retro/__init__.py`
- `src/hscaffold/model/core/config/spec/retro/config.py`
- `src/hscaffold/model/core/config/spec/retro/exception/__init__.py`
- `src/hscaffold/model/core/config/spec/retro/exception/specs_retro_config_exceptions.py`
- `src/hscaffold/model/core/config/harness/config/config.py`

**Done when:** `uv run pytest tests/model/core/config tests/core/config tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Add the optional `specs` section of `harness.yaml`, with the owners of the code folders and the retro-spec settings.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, "Commands and configuration") and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, `specs.retro.gate`). Rules: AGENT.md, its first section, "Pydantic models" and "Exceptions".

Do: implement the interface, modelled on src/hscaffold/model/core/config/rule/config.py and its nested hook section, whose safe relative path pattern you follow. `specs` is optional and last in `HarnessConfig`, so that a project without the key reads and writes the same file as today. Do not touch src/hscaffold/conf/: another ticket holds it.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.spec.retro.config
- class SpecsRetroConfig(HarnessSection): SECTION: ClassVar[str] = "specs.retro"; folder: str = "docs/harness/retro-specs" (safe path relative to the project root, "/" separators, no trailing "/"); gate: bool = True. None becomes the default.
Package hscaffold.model.core.config.spec.retro.exception (file specs_retro_config_exceptions.py)
- SEInvalidSpecsRetroConfigException (base), SESpecsRetroConfigInvalidFolder, SESpecsRetroConfigInvalidGate.

Module hscaffold.model.core.config.spec.config
- class SpecsConfig(HarnessSection): SECTION: ClassVar[str] = "specs"; OWNER_PATTERN: ClassVar[re.Pattern[str]] = ^(F[1-9][0-9]*|T[0-9]{2})$; owners: Dict[str, str] = {} (a code folder relative to the project root to its owner, folders normalised to "/" separators without a trailing "/"); retro: SpecsRetroConfig = SpecsRetroConfig(). None becomes the default.
Package hscaffold.model.core.config.spec.exception (file specs_config_exceptions.py)
- SEInvalidSpecsConfigException (base), SESpecsConfigInvalidOwners, SESpecsConfigInvalidRetro.

Module hscaffold.model.core.config.harness.config.config
- class HarnessConfig: new last field specs: Optional[SpecsConfig] = None, after rules.

### <a id="k18"></a>K18: The models of an agent report and of a drawn fact

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K32](#k32), [K25](#k25), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/retro/__init__.py`
- `src/hscaffold/model/module/spec/retro/note/__init__.py`
- `src/hscaffold/model/module/spec/retro/note/note.py`
- `src/hscaffold/model/module/spec/retro/note/exception/__init__.py`
- `src/hscaffold/model/module/spec/retro/note/exception/retro_note_exceptions.py`
- `src/hscaffold/model/module/spec/retro/report/__init__.py`
- `src/hscaffold/model/module/spec/retro/report/enums.py`
- `src/hscaffold/model/module/spec/retro/report/report.py`
- `src/hscaffold/model/module/spec/retro/report/exception/__init__.py`
- `src/hscaffold/model/module/spec/retro/report/exception/retro_report_exceptions.py`
- `src/hscaffold/model/module/spec/drawing/__init__.py`
- `src/hscaffold/model/module/spec/drawing/fact/__init__.py`
- `src/hscaffold/model/module/spec/drawing/fact/fact.py`
- `src/hscaffold/model/module/spec/drawing/fact/exception/__init__.py`
- `src/hscaffold/model/module/spec/drawing/fact/exception/drawn_fact_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/retro tests/model/module/spec/drawing tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Create the models that hold what a retro-spec agent reports and a fact drawn from the code.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, main flow 3 and 4, flow 2b) and docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04). Rules: AGENT.md, its first section (models never log), "Pydantic models" and "Exceptions".

Do: implement the interface. An absent list stays None: the findings page writes it as not reported.

Interface (the tests and the code meet on it): All models: BaseModel, extra="forbid", frozen=True, validators mode="before", texts stripped and refused when empty.

Module hscaffold.model.module.spec.retro.note.note
- class RetroNote: source: str (the item or the page concerned); text: str (one line, line breaks folded to one space).
Package hscaffold.model.module.spec.retro.note.exception (file retro_note_exceptions.py)
- SEInvalidRetroNoteException (base), SERetroNoteInvalidSource, SERetroNoteInvalidText.

Module hscaffold.model.module.spec.retro.report.enums
- class RetroRole(StrEnum), @unique: REVIEWER="reviewer", WRITER="writer".
Module hscaffold.model.module.spec.retro.report.report
- class RetroReport, kebab-case aliases, populate_by_name=True: owner: str (F&lt;n>, T&lt;nn> or unowned); role: RetroRole; probable_bugs, unsourced_facts, open_questions, remaining, harness_problems: each Optional[List[RetroNote]] = None, None meaning not reported (keys probable-bugs, unsourced-facts, open-questions, remaining, harness-problems).
Package hscaffold.model.module.spec.retro.report.exception (file retro_report_exceptions.py)
- SEInvalidRetroReportException (base), SERetroReportInvalidNotes (shared by the five lists), SERetroReportInvalidOwner, SERetroReportInvalidRole.

Module hscaffold.model.module.spec.drawing.fact.fact
- class DrawnFact: section: str (the title of a section of the template, without "## "); text: str (one line, line breaks folded to one space); source: Optional[str] = None (the specification or decision ID that states the fact).
Package hscaffold.model.module.spec.drawing.fact.exception (file drawn_fact_exceptions.py)
- SEInvalidDrawnFactException (base), SEDrawnFactInvalidSection, SEDrawnFactInvalidSource, SEDrawnFactInvalidText.

### <a id="k19"></a>K19: The errors of the retro-specs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K22](#k22), [K23](#k23), [K25](#k25), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/exception/__init__.py`
- `src/hscaffold/module/spec/exception/spec_errors.py`

**Done when:** `uv run pytest tests/module/spec/exception tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Add the five errors of the retro-specs to the error family of the specifications module.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, error flow 2a) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, error flow 2a). Rules: AGENT.md, "Exceptions".

Do: add them to spec_errors.py, sorted by name after the base, written like their neighbours, and to the sorted `__all__` of the package.

Interface (the tests and the code meet on it): Package hscaffold.module.spec.exception (file spec_errors.py), each a subclass of SESpecError built as SEx(cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2):
- SESpecBaseUnreadable: the Git base of the gate cannot be read.
- SESpecCoverageUnreadable: a coverage file is not UTF-8, or its table cannot be parsed.
- SESpecDateInvalid: the date of the findings page is not a YYYY-MM-DD date.
- SESpecFactsInvalid: the facts file of a drawn page cannot be read or is refused.
- SESpecJournalMissing: no readable journal of a retro-spec run remains.
The existing SESpecOwnerFolderMissing (ExitCode.USAGE) is reused for an unknown owner.

### <a id="k17"></a>K17: The models of the inventory and of the coverage

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K15](#k15) | [K22](#k22), [K23](#k23), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/inventory/__init__.py`
- `src/hscaffold/model/module/spec/inventory/item/__init__.py`
- `src/hscaffold/model/module/spec/inventory/item/item.py`
- `src/hscaffold/model/module/spec/inventory/item/exception/__init__.py`
- `src/hscaffold/model/module/spec/inventory/item/exception/spec_inventory_item_exceptions.py`
- `src/hscaffold/model/module/spec/coverage/__init__.py`
- `src/hscaffold/model/module/spec/coverage/enums.py`
- `src/hscaffold/model/module/spec/coverage/row/__init__.py`
- `src/hscaffold/model/module/spec/coverage/row/row.py`
- `src/hscaffold/model/module/spec/coverage/row/exception/__init__.py`
- `src/hscaffold/model/module/spec/coverage/row/exception/spec_coverage_row_exceptions.py`
- `src/hscaffold/model/module/spec/coverage/finding/__init__.py`
- `src/hscaffold/model/module/spec/coverage/finding/finding.py`
- `src/hscaffold/model/module/spec/coverage/finding/exception/__init__.py`
- `src/hscaffold/model/module/spec/coverage/finding/exception/spec_coverage_finding_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/inventory tests/model/module/spec/coverage tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Create the models that hold an inventoried item, a coverage row and a coverage finding.

Specifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05). Rules: AGENT.md, its first section (models import only hscaffold.model and hscaffold.core.exception, and never log), "Pydantic models" and "Exceptions".

Do: implement the interface, modelled on src/hscaffold/model/module/spec/check/finding/finding.py and its exception folder. Validators that share a rule share one method.

Interface (the tests and the code meet on it): All models: BaseModel, extra="forbid", frozen=True, validators mode="before". Texts are stripped and refused when empty unless said otherwise. A line is an int >= 1, never a bool. A file is a relative path with "/" separators.

Module hscaffold.model.module.spec.inventory.item.item
- class SpecInventoryItem: UNOWNED: ClassVar[str] = "unowned"; LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int; citations: List[str] = []; owner: str = "unowned" (F&lt;n>, T&lt;nn> or unowned); pack: str.
Package hscaffold.model.module.spec.inventory.item.exception (file spec_inventory_item_exceptions.py)
- SEInvalidSpecInventoryItemException (base), SESpecInventoryItemInvalidCitations, ...InvalidFile, ...InvalidKind, ...InvalidLine, ...InvalidName, ...InvalidOwner, ...InvalidPack (each prefixed SESpecInventoryItem).

Module hscaffold.model.module.spec.coverage.enums
- class SpecCoverageState(StrEnum), @unique: COVERED="covered", EMPTY="empty", INVALID="invalid", MISSING="missing", STALE="stale".

Module hscaffold.model.module.spec.coverage.row.row
- class SpecCoverageRow: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; item: str; file: str (the source file of the item); evidence_line: int; covered_by: str = "" (may be empty); row_line: int (the line of the row in the coverage file).
Package hscaffold.model.module.spec.coverage.row.exception (file spec_coverage_row_exceptions.py)
- SEInvalidSpecCoverageRowException (base), SESpecCoverageRowInvalidCoveredBy, SESpecCoverageRowInvalidEvidenceLine, SESpecCoverageRowInvalidFile, SESpecCoverageRowInvalidItem, SESpecCoverageRowInvalidKind, SESpecCoverageRowInvalidRowLine.

Module hscaffold.model.module.spec.coverage.finding.finding
- class SpecCoverageFinding: LINE_MIN: ClassVar[int] = 1; file: str (the coverage file); line: int = 1; state: SpecCoverageState; kind: CodeItemKind; item: str; reason: str.
Package hscaffold.model.module.spec.coverage.finding.exception (file spec_coverage_finding_exceptions.py)
- SEInvalidSpecCoverageFindingException (base), SESpecCoverageFindingInvalidFile, SESpecCoverageFindingInvalidItem, SESpecCoverageFindingInvalidKind, SESpecCoverageFindingInvalidLine, SESpecCoverageFindingInvalidReason, SESpecCoverageFindingInvalidState.

### <a id="k20"></a>K20: The Python scanner of routes, jobs, events and states

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K15](#k15) | [K22](#k22), [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/code/__init__.py`
- `src/hscaffold/extension/pack/python/code/item/__init__.py`
- `src/hscaffold/extension/pack/python/code/item/scanner.py`
- `src/hscaffold/extension/pack/python/python.py`
- `src/hscaffold/extension/pack/typescript/typescript.py`

**Done when:** `uv run pytest tests/extension/pack/python/code tests/extension/pack/python/test_other_operations.py tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the Python pack's scanner, on the standard library's `ast`.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, "Adapters involved", flow 2c, "Non-functional notes": the scanners only read), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/05-non-functional/performance.md (NFR-PERF-03: 10,000 files in under 60 s, so walk each tree once). Rules: AGENT.md, its first section and "Logging".

Do: implement `PythonCodeItemScanner`. The decorator, base and class names it recognises are ClassVars of the class.

THIS TASK OWNS THE TWO PACK FILES (plan change approved by the person on 2026-12-18, after T5.28 merged). Finish the scanner first, then:
- in src/hscaffold/extension/pack/python/python.py, set `self.scanner = PythonCodeItemScanner()` in `__init__` after `super().__init__()`, return `self.scanner.items_of(path, source)` from `scan`, and update their docstrings; change nothing else there;
- in src/hscaffold/extension/pack/typescript/typescript.py, change only what mypy needs for `TypeScriptPack` to set its scanner, now that `LanguagePack.scanner` is a `CodeItemScanner` (the wave 3 stop: mypy at its line 109); the scanner itself stays K21's.

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.python.code.item.scanner
- class PythonCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:
  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (EVENT, JOB, ROUTE, STATE)
  - EXTENSIONS: ClassVar[Tuple[str, ...]] = (".py",)
  - __init__(self, logger: Optional[Logger] = None) -> None
  - items_of(self, path: str, source: str) -> List[CodeItem]: sorted by line then name, file with "/" separators; reads the syntax tree only, runs nothing, never raises.
What it finds (each item sets last_line):
- ROUTE: a function decorated with &lt;x>.get|post|put|patch|delete|options|head("&lt;path>"), name "&lt;METHOD> &lt;path>"; &lt;x>.api_route("&lt;path>", methods=[...]) gives one item per method (GET without methods); &lt;x>.websocket("&lt;path>") gives "WEBSOCKET &lt;path>". The path may be the keyword path=. The literal prefix of &lt;x> = APIRouter(prefix="...") in the same module is put before the path. A decorator whose path is no text starting with "/" or empty is no route. line is the decorator's, last_line the end of the function.
- JOB: a function whose decorator's last name is cron, job, periodic_task, scheduled_job, shared_task or task, called or not; name is the function's; line the decorator's, last_line the end of the function.
- EVENT: a class with a base whose last name ends with "Event"; name, line and last_line of the class.
- STATE: each member assigned in a class whose name ends with State or Status and with a base whose last name is Enum, StrEnum or IntEnum; name "&lt;Class>.&lt;MEMBER>", line and last_line of the member.
- GAP: one item for a source that cannot be parsed, name the file, line the error's line or 1.

Module hscaffold.extension.pack.python.python
- class PythonPack(LanguagePack): self.scanner is a PythonCodeItemScanner; scan(path, source) returns self.scanner.items_of(path, source); scanned_kinds() returns [EVENT, JOB, ROUTE, STATE].

### <a id="k21"></a>K21: The TypeScript scanner of routes and screens

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K15](#k15) | [K22](#k22), [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/typescript/code/scanner.py`

**Done when:** `uv run pytest tests/extension/pack/typescript/code tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Teach the TypeScript pack's scanner the screens of the router files.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, criterion 2, "Adapters involved"), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/05-non-functional/performance.md (NFR-PERF-03). Rules: AGENT.md, its first section and "Logging".

Do: make the class a `CodeItemScanner`, declare `KINDS`, add the screens and the last line of routes and screens, and keep everything else as it behaves today. Do not change src/hscaffold/extension/pack/typescript/typescript.py: another ticket holds it, and it already uses this scanner.

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.typescript.code.scanner
- class TypeScriptCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:
  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, SCREEN), the kinds of the retro-specs; classes, functions and gaps are still returned by items_of
  - EXTENSIONS: unchanged (".ts", ".tsx", ".mts", ".cts", ".vue")
  - __init__(self, logger: Optional[Logger] = None) -> None
  - items_of(self, path: str, source: str) -> List[CodeItem]: unchanged signature and order (by line; at one line the route comes before the screen); never raises.
What changes:
- ROUTE: as today (a path: '...' entry of a router file), with last_line the last line of the entry's object or element.
- SCREEN (new), in router files only, one item per component and file, at the line where the first entry names it, with last_line the last line of that entry. Its name is the component's:
  - component: About gives About;
  - component: () => import('../views/AboutView.vue') gives AboutView (the file name without its extension);
  - element: &lt;About /> or element={&lt;About />} gives About.
- An entry with no component gives no screen. CLASS, FUNCTION and GAP items keep last_line None.

hscaffold.extension.pack.typescript.typescript.TypeScriptPack is not changed: it already sets self.scanner to this class, so scanned_kinds() returns [ROUTE, SCREEN].

### <a id="k22"></a>K22: The inventory of the code and its owners

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K15](#k15), [K16](#k16), [K17](#k17), [K19](#k19), [K20](#k20), [K21](#k21) | [K24](#k24), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/inventory/__init__.py`
- `src/hscaffold/module/spec/inventory/inventory.py`
- `src/hscaffold/module/spec/inventory/owner/__init__.py`
- `src/hscaffold/module/spec/inventory/owner/owner.py`

**Done when:** `uv run pytest tests/module/spec/inventory tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the inventory: every route, job, event, state and screen of the project's code, with its file, line, cited IDs and owner.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 1 to 3, flows 1a, 2a, 2b, 2c), docs/specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md (FL-F4-02), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03), docs/specs/05-non-functional/performance.md (NFR-PERF-03), docs/specs/07-questions/q7-several-language-packs-in-one-project.md (Q7). Rules: AGENT.md, its first section and "Logging".

Do:
- Subclass `SpecFlow` (src/hscaffold/module/spec/flow.py), read the configuration with `_spec_config()`.
- Packs and their folders come from `PackSet` (hscaffold.module.setup.generation.pack.set): `packs(config)` and `folders(config, pack)`. When none of a pack's folders exists, scan the whole project. Keep the files whose extension is in `pack.describe().extensions`.
- Prune the skipped folders while walking, never after; compile the citation pattern once per run; sort the files so that every system gives the same order.
- The specifications folder and `specs.retro.folder` are never code. No project code is run and nothing is written.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.inventory.owner.owner
- class SpecInventoryOwner: __init__(self, owners: Dict[str, str], logger: Optional[Logger] = None) -> None (owners is specs.owners)
  - owner_of(self, file: str, citations: List[str]) -> str: the owner (F&lt;n> or T&lt;nn>) the IDs name most, the first cited on a tie (UC-F4-01 names F4, REQ-T01-06 names T01, D1 names none); else the owner of the longest folder of owners that holds the file, compared by whole path segments ("." holds every file); else "unowned".

Module hscaffold.module.spec.inventory.inventory
- class SpecInventory(SpecFlow):
  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, JOB, EVENT, STATE, SCREEN); UNREADABLE: ClassVar[str] = "unreadable" (how a GAP item's kind is printed)
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - inventory(self, owner: Optional[str] = None, as_json: bool = False) -> ExitCode: prints one line per item "&lt;kind>\t&lt;name>\t&lt;file>:&lt;line>\t&lt;owner>\t&lt;IDs joined by \", \">" through console.write, or one JSON array of objects {kind, name, file, line, owner, pack, citations}; ExitCode.SUCCESS.
  - items(self, config: HarnessConfig) -> List[SpecInventoryItem]: every item of KINDS and every GAP of the project, sorted by file, line, kind, name.
  - items_of(self, config: HarnessConfig, file: str, source: str) -> Optional[List[SpecInventoryItem]]: the items of one file, None when no pack of the project scans it.
  - is_code(self, file: str) -> bool: False in a folder whose name starts with ".", in node_modules, dist, build, __pycache__, venv, and for test code (folders tests, test, e2e; files test_*.py, *_test.py, conftest.py, *.test.*, *.spec.*).
  - scanned_kinds(self, config: HarnessConfig) -> List[CodeItemKind]: the kinds of KINDS some pack of the project scans, in the order of KINDS.
  - check_owner(self, owner: str) -> None: accepts "unowned" and an owner with a folder fNN-* or tNN-* in the specifications; raises SESpecOwnerFolderMissing (exit 2), whose message names the known owners.
- Citations of an item: the IDs matching SpecTree.citation_pattern() on its lines line..last_line and on the comment lines directly above it, in order, without repeats.
- A file that is not UTF-8 gives one GAP item named after the file, at line 1.

SpecInventoryItem (hscaffold.model.module.spec.inventory.item.item): kind: CodeItemKind, name: str, file: str, line: int, citations: List[str], owner: str, pack: str.

### <a id="k23"></a>K23: The coverage file and the judge of its cells

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K17](#k17), [K19](#k19) | [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/coverage/__init__.py`
- `src/hscaffold/module/spec/coverage/file/__init__.py`
- `src/hscaffold/module/spec/coverage/file/file.py`
- `src/hscaffold/module/spec/coverage/cell/__init__.py`
- `src/hscaffold/module/spec/coverage/cell/cell.py`

**Done when:** `uv run pytest tests/module/spec/coverage/file tests/module/spec/coverage/cell tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the coverage file of an owner, read and written by one class, and the judge of a Covered by cell, which the coverage check and the gate share.

Specifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, flows 2b, 4a, 7a, 7b), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section (one class per entity) and "Logging".

Do: read and write through `TextFile` (hscaffold.core.file.text.text); look IDs up with `SpecTree.holders` and anchors with `SpecDocument.anchors` (src/hscaffold/module/spec/tree/, read only: another ticket holds tree.py). A link that leaves the project is invalid. A cell a person filled is never changed, whatever the items are.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.file.file
- class SpecCoverageFile: the coverage file of one owner.
  - __init__(self, root: Path, folder: str, owner: str, logger: Optional[Logger] = None) -> None; folder is specs.retro.folder
  - attributes path: Path (&lt;root>/&lt;folder>/coverage/&lt;owner>.md) and relative: str (the same from the root, with "/")
  - exists(self) -> bool
  - rows(self) -> List[SpecCoverageRow]: [] when the file does not exist; raises SESpecCoverageUnreadable.
  - write(self, items: List[SpecInventoryItem], scanned: List[CodeItemKind]) -> int: creates the file, or adds only the rows of items it does not hold and refreshes its two Scanned lines; never changes another line; returns the number of rows added; writes nothing when nothing changes. Two items with the same kind, name and file are one row.
- Text of a new file:
  # Coverage of &lt;owner>
  (blank)
  **Scanned:** &lt;kinds joined by ", ", or none>
  **Not scanned:** &lt;the kinds of route, job, event, state, screen no pack scans, or none>
  (blank)
  | Kind | Item | Evidence | Covered by |
  | --- | --- | --- | --- |
  | route | POST /v1/imports | [src/api/imports.py#L42](&lt;relative path to the file>#L42) |  |
  The two Scanned lines are separate paragraphs, with a blank line between them. "|" in a cell is written "\|". The kind of a GAP item is written "unreadable". Line breaks are "\n".

Module hscaffold.module.spec.coverage.cell.cell
- class SpecCoverageCell: __init__(self, root: Path, tree: SpecTree, logger: Optional[Logger] = None) -> None
  - reason(self, text: str, file: Path) -> Optional[str]: None when the cell is valid, else why it is not, in one sentence; file is the coverage file the links are relative to. An empty cell gives "the Covered by cell is empty.".
  - Valid: specification IDs separated by commas that each have a page; "🛠️ technical: [page](link#anchor)" with an existing page inside the project and an existing anchor; "🚫 not specified: D&lt;n>" with an existing decision. The variation selector U+FE0F of the icons is ignored.

Models: SpecInventoryItem(kind, name, file, line, citations=[], owner="unowned", pack) in hscaffold.model.module.spec.inventory.item.item; SpecCoverageRow(kind, item, file, evidence_line, covered_by="", row_line) in hscaffold.model.module.spec.coverage.row.row. Error: SESpecCoverageUnreadable in hscaffold.module.spec.exception.

### <a id="k31"></a>K31: READMEs of the Python and TypeScript packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K20](#k20), [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/extension/pack/python/.graphify/`
- `src/hscaffold/extension/pack/typescript/README.md`
- `src/hscaffold/extension/pack/typescript/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/typescript` print nothing.

**Brief:**

Update the READMEs of the two language packs with what their scanners find, and redraw their graphs.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, "Adapters involved"). Rules: docs/harness/rules/tkt-29.md (TKT-29) and the `readme` skill in .claude/skills/readme/.

Do: for each pack, a table of the kinds it scans with the forms it recognises, read from src/hscaffold/extension/pack/python/code/item/scanner.py and src/hscaffold/extension/pack/typescript/code/scanner.py, what it does not see (a path that is no literal, a router built at run time), and how a file that cannot be parsed is reported. Keep what other tickets wrote there. Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.

### <a id="k32"></a>K32: READMEs of the specification and configuration models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K16](#k16), [K17](#k17), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/README.md`
- `src/hscaffold/model/module/spec/.graphify/`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.

**Brief:**

Update the READMEs of the specification models and of the configuration models, and redraw their graphs.

Specifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07). Rules: docs/harness/rules/tkt-29.md (TKT-29) and the `readme` skill in .claude/skills/readme/.

Do: from the merged code, describe the models of inventory/, coverage/, retro/ and drawing/ in the first README, and the section `specs` (`owners`, `retro.folder`, `retro.gate`, with their defaults and a short YAML example) in the second. Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.

### <a id="k24"></a>K24: The coverage skeleton and check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K10](#k10), [K22](#k22), [K23](#k23) | [K28](#k28), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/coverage/coverage.py`

**Done when:** `uv run pytest tests/module/spec/coverage/test_skeleton.py tests/module/spec/coverage/test_check.py tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the two flows on the coverage files: the skeleton and the check.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 4, 7 and 8, flows 2b, 4a, 8a), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, lifecycle), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section and "Logging".

Do: build on `SpecInventory` (src/hscaffold/module/spec/inventory/inventory.py), `SpecCoverageFile` and `SpecCoverageCell` (both under src/hscaffold/module/spec/coverage/), and run one inventory per command, whatever the number of owners. Print through `console.write`. The retro folder is `config.specs.retro.folder`, and the default of `SpecsRetroConfig` when `config.specs` is None. The check judges the coverage files only: the pages themselves stay with `hscaffold spec check`.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.coverage
- class SpecCoverage(SpecFlow):
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - skeleton(self, owner: str) -> ExitCode: refuses an unknown owner (SESpecOwnerFolderMissing, exit 2), writes &lt;specs.retro.folder>/coverage/&lt;owner>.md or adds the rows of new items, prints "&lt;relative path>: &lt;n> rows added." and returns ExitCode.SUCCESS.
  - check(self, owner: Optional[str] = None, summary: bool = False) -> ExitCode: prints nothing and returns ExitCode.SUCCESS without a finding, else prints the findings and returns ExitCode.FAILURE.
  - findings(self, config: HarnessConfig, owner: Optional[str] = None) -> List[SpecCoverageFinding], sorted by file, line, item. Without an owner, the owners that have a coverage file are judged.
- Line of a finding: "FAIL  &lt;coverage file>  line &lt;n>  &lt;state>  &lt;kind> &lt;item>: &lt;reason>" (two spaces between the parts), the kind of a GAP printed "unreadable".
- States: empty (blank cell), invalid (the cell's reason), stale (no item of the code has the row's kind, name and file), missing (an item of the owner has no row, line 1 of the file). A stale row is reported once, as stale. A row matches its item by kind, name and file; a moved line alone is no finding.
- With an owner that has no coverage file: one missing finding per item, whose reason names "hscaffold spec retro skeleton --owner &lt;owner>"; no item, no finding.
- With summary, one line per owner replaces the findings: "&lt;owner>\t&lt;covered> covered\t&lt;empty> empty\t&lt;invalid> invalid\t&lt;missing> missing\t&lt;stale> stale"; the exit code is the same.

SpecCoverageFinding (hscaffold.model.module.spec.coverage.finding.finding): file: str, line: int, state: SpecCoverageState, kind: CodeItemKind, item: str, reason: str. SpecCoverageState (hscaffold.model.module.spec.coverage.enums): COVERED, EMPTY, INVALID, MISSING, STALE.
Default coverage folder: docs/harness/retro-specs/coverage.

### <a id="k25"></a>K25: A page drawn from the code

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K11](#k11), [K18](#k18), [K19](#k19), [K23](#k23) | [K28](#k28), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/coverage/drawing/__init__.py`
- `src/hscaffold/module/spec/coverage/drawing/drawing.py`

**Done when:** `uv run pytest tests/module/spec/coverage/drawing tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the creation of a page drawn from the code: its status, its facts marked "(Proposed)" and its template's sections in order.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 5 and 6, postconditions), docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md (UC-F4-02). Rules: AGENT.md, its first section and "Logging".

Do: create the page with the existing `SpecPageCreation.create_all` and `SpecPageRequest` (src/hscaffold/module/spec/page/), which give the ID, the navigation and the Contents row; read the sections of the kind with `SpecPageTemplate`; find sources and existing pages with `SpecTree`; write with `TextFile`. Change none of these modules: another ticket holds several of them. Validate everything before the first write.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.drawing.drawing
- class SpecPageDrawing(SpecFlow):
  - STATUS: ClassVar[str] = "🔄 drawn from the code"; PROPOSED: ClassVar[str] = "(Proposed)"
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str] = None) -> ExitCode: prints "&lt;ID> &lt;path>" and returns ExitCode.SUCCESS. facts is the path of a JSON file, relative to the project root or absolute.
- Facts file: a JSON list of objects {"section": "Statement", "text": "...", "source": "BR-F4-01"}, source optional, read as DrawnFact.
- The facts are validated before anything is written. SESpecFactsInvalid (exit 2) for a file that cannot be read, is no such list, names a section the kind's template has not, or a source no page holds.
- The page is created through SpecPageCreation, whose refusals (SESpecKindUnknown, SESpecOwnerInvalid, SESpecOwnerFolderMissing) are unchanged. Its status line becomes "**Status:** 🔄 drawn from the code".
- In each section the facts name, the template's guidance is replaced by one line per fact, in the order of the file: "- &lt;text> (Proposed)" without a source, "- &lt;text> (&lt;ID>)" with one. A text that already ends with "(Proposed)" is not marked twice. A Mermaid block of the section is kept, the facts after it. Other sections keep the template's body, and the order of the sections never changes.
- When the owner already has a page of this kind with this title, nothing is written and its ID and path are printed.

DrawnFact (hscaffold.model.module.spec.drawing.fact.fact): section: str, text: str, source: Optional[str] = None. Error: SESpecFactsInvalid in hscaffold.module.spec.exception.

### <a id="k26"></a>K26: The findings page of a retro-spec run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K12](#k12), [K16](#k16), [K18](#k18), [K19](#k19), [K23](#k23) | [K28](#k28), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/coverage/finding/__init__.py`
- `src/hscaffold/module/spec/coverage/finding/finding.py`

**Done when:** `uv run pytest tests/module/spec/coverage/finding tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the collection of the agents' findings into the dated page of the run.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, every flow), docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04). Rules: AGENT.md, its first section and "Logging" (never log the text of a note).

Do: read the journals and the page with `TextFile`, write the page with `\n` line breaks, and print through `console.write`. The orchestrator's `RunJournal` model is not used or changed: it holds no agent report. The journals are never written. An existing page is merged by parsing its own headings and lines; a line the page holds in another shape is kept as it is. The retro folder is `config.specs.retro.folder`, and the default of `SpecsRetroConfig` when `config.specs` is None.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.finding.finding
- class SpecRetroFindings(SpecFlow):
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - findings(self, journals: List[str], date: Optional[str] = None, out: Optional[str] = None) -> ExitCode: journals are paths relative to the project root or absolute; date is YYYY-MM-DD, today when None; out is a page relative to the project root, &lt;specs.retro.folder>/runs/&lt;date>.md when None.
- Journal: a JSON object whose key "reports" is a non-empty list of objects read as RetroReport; other keys of the journal are ignored. A journal that cannot be read, or with no valid "reports", is printed as "Skipped &lt;journal>: &lt;reason>". When none remains: SESpecJournalMissing (exit 2). A bad date: SESpecDateInvalid (exit 2). An out outside the project: SESpecFolderInvalid (exit 2).
- Page:
  # Findings of the retro-spec run of &lt;date>
  ## &lt;owner>, the owners sorted
  ### Probable bugs, ### Unsourced facts, ### Open questions, ### Remaining, ### Harness problems, in this order
  one line per note: "- &lt;text> (source: &lt;source>, journal: &lt;journal file name>)"
  A list no report of the owner gives reads "not reported"; a list given empty reads "None.". A blank line separates the blocks.
- The same owner, list, text and source are one line, with the first journal. A page that exists is merged: its lines stay, the new ones are added after them.
- Prints "&lt;page>" then per owner "&lt;owner>\t&lt;n> probable bugs\t&lt;n> unsourced facts\t&lt;n> open questions\t&lt;n> remaining\t&lt;n> harness problems"; returns ExitCode.SUCCESS. When the page cannot be written, prints the reason then the page's text and returns ExitCode.FAILURE.

RetroReport (hscaffold.model.module.spec.retro.report.report): keys owner, role (writer or reviewer), and the optional lists probable-bugs, unsourced-facts, open-questions, remaining, harness-problems of RetroNote {source, text}; an absent list is None. Errors SESpecJournalMissing, SESpecDateInvalid, SESpecFolderInvalid in hscaffold.module.spec.exception.

### <a id="k27"></a>K27: The gate and its Git base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K13](#k13), [K22](#k22), [K23](#k23) | [K28](#k28), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/gate/__init__.py`
- `src/hscaffold/module/spec/gate/gate.py`
- `src/hscaffold/module/spec/gate/base/__init__.py`
- `src/hscaffold/module/spec/gate/base/base.py`

**Done when:** `uv run pytest tests/module/spec/gate tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the gate that refuses a change adding an unspecified item, and never fails on code the change leaves alone.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, every flow), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03). Rules: AGENT.md, its first section, "Logging" and the async methods after the sync ones.

Do:
- Call Git only through `GitProcess` (hscaffold.core.git.process.process: `call`, `call_bytes`, `probe`): `rev-parse --verify`, `merge-base <reference> HEAD`, `diff --name-only --no-renames --diff-filter=d --relative -z <commit>`, `ls-files --others --exclude-standard -z`, and `show <commit>:./<file>` once `cat-file -e` found it. Every failure to read the base raises SESpecBaseUnreadable from the Git error: the gate never passes by default.
- A reference starting with `-` is refused as unreadable, so that it is never read as an option.
- Scan with `SpecInventory.items_of` and `is_code`, judge cells with `SpecCoverageCell`, read rows with `SpecCoverageFile`. Read only the changed files.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.gate.base.base
- class SpecGateBase: __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
  - async resolve(self, reference: str) -> str: the commit where HEAD left the reference (its merge base); raises SESpecBaseUnreadable (exit 2), whose message names the reference.
  - async changed(self, commit: str) -> List[str]: the files of the project changed since the commit, committed, staged, unstaged and untracked, relative to the root with "/", sorted; deleted files left out, a moved file under its new name.
  - async text(self, commit: str, file: str) -> Optional[str]: the file at the commit, None when it is not there; raises SESpecBaseUnreadable when Git fails.

Module hscaffold.module.spec.gate.gate
- class SpecGate(SpecFlow):
  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, base: Optional[SpecGateBase] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - async gate(self, reference: Optional[str] = None, files: Optional[List[str]] = None) -> ExitCode. reference None means origin/&lt;git.development-branch>, or the local &lt;git.development-branch> when git.host is plain. files None or empty means the changed files; files named are relative to the project root.
- An item is added when the file at the base defines no item of the same kind and name; every item is added when the file is not at the base or cannot be parsed there. Only route, job, event, state and screen items are judged.
- An added item is specified when an ID it cites has a page, or when the row of its kind, name and file in its owner's coverage file has a valid cell.
- Output, one line each, sorted by file then line: "FAIL  &lt;file>  line &lt;n>  &lt;kind> &lt;name>: &lt;reason>" for an added item that is not specified; "FAIL  &lt;file>  line &lt;n>  unreadable &lt;file>: the file cannot be parsed." for a changed file that cannot be parsed; "SKIP  &lt;file>  no scanner for this file" for a file no pack scans, which never changes the exit code. Markdown files, the specifications folder, skipped folders and test code print nothing.
- ExitCode.FAILURE with a FAIL line, else ExitCode.SUCCESS. specs.retro.gate false: prints nothing, ExitCode.SUCCESS.
Error: SESpecBaseUnreadable in hscaffold.module.spec.exception.

### <a id="k28"></a>K28: The hscaffold spec retro command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K14](#k14), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | [K30](#k30) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/retro.py`
- `src/hscaffold/command/spec/spec.py`

**Done when:** `uv run pytest tests/command/spec tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass, and `uv run hscaffold spec retro --help` lists inventory, skeleton, new, check, gate and findings.

**Brief:**

Write the command class of `hscaffold spec retro` and register it in the `spec` group.

Specifications: docs/specs/03-technical/repository-layout.md (one Typer command class per command, holding no logic), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07), "Commands and configuration" of each. Rules: AGENT.md, its first section: no branch, loop, try, with or comprehension in a command class.

Do: follow src/hscaffold/command/spec/spec.py (annotated options whose help is a ClassVar, usage and exit codes under `Notes:`, one DEBUG log per sub-command). In spec.py, change only `register`, its docstring and the imports. Each sub-command only calls its module and leaves with its exit code.

Interface (the tests and the code meet on it): Module hscaffold.command.spec.retro
- class RetroCommand(LifecycleCommand): NAME: ClassVar[str] = "retro"; HELP and one &lt;NAME>_HELP ClassVar per sub-command and option
  - __init__(self, logger: Optional[Logger] = None) -> None
  - callback(self) -> Callable[..., None]: the bound check method
  - register(self, app: typer.Typer) -> None: adds the group retro with inventory, skeleton, new, check, gate, findings, in this order
  - inventory(ctx, owner: Optional[str] --owner, as_json: bool --json, folder: Optional[str] --folder) calls SpecInventory(roots, folder).inventory(owner, as_json)
  - skeleton(ctx, owner: str --owner, required, folder --folder) calls SpecCoverage(roots, folder).skeleton(owner)
  - new(ctx, kind: str argument, title: str --title, required, owner: Optional[str] --owner, facts: Optional[str] --facts, folder --folder) calls SpecPageDrawing(roots, folder).new(kind, owner, title, facts)
  - check(ctx, owner: Optional[str] --owner, summary: bool --summary, folder --folder) calls SpecCoverage(roots, folder).check(owner, summary)
  - gate(ctx, files: Optional[List[str]] argument, base: Optional[str] --base, folder --folder) calls asyncio.run(SpecGate(roots, folder).gate(base, files))
  - findings(ctx, journals: List[str] argument, required, date: Optional[str] --date, out: Optional[str] --out, folder --folder) calls SpecRetroFindings(roots, folder).findings(journals, date, out)
  Each sub-command ends with self._leave(ctx, code). Exit codes: 0 success, 1 findings, 2 usage or a check that could not run.

Module hscaffold.command.spec.spec
- class SpecCommand: register(app) also registers RetroCommand() on the spec group; registered_commands stays init, new, check.

### <a id="k29"></a>K29: README of the specifications module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.

**Brief:**

Update the README of the specifications module with the retro-specs, and redraw its graph.

Specifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07), docs/specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md (FL-F4-02). Rules: docs/harness/rules/tkt-29.md (TKT-29) and the `readme` skill in .claude/skills/readme/.

Do: describe, from the merged code, the folders inventory/, coverage/ (file, cell, drawing, finding) and gate/: what each does, how an item gets its owner, the states of a row, the facts file and the journal format, the base of the gate and the exit codes. Add them to the Mermaid diagram. Keep what other tickets wrote there. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec`. Plain British English, no em dash.

### <a id="k30"></a>K30: README of the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K28](#k28) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update the README of the command layer with `hscaffold spec retro`, and redraw its graph.

Specifications: docs/specs/03-technical/repository-layout.md, docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07). Rules: docs/harness/rules/tkt-29.md (TKT-29) and the `readme` skill in .claude/skills/readme/.

Do: list the six sub-commands with their options, what they print and their exit codes, read from src/hscaffold/command/spec/retro.py. Keep what other tickets wrote there. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`. Plain British English, no em dash.

<!-- /plan:graph -->

## Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: code item kinds, last line and the base scanner of a pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/pack/test_enums.py",
      "tests/model/extension/pack/code/item/test_item.py",
      "tests/extension/pack/test_pack.py",
      "tests/extension/pack/test_scanner.py"
    ],
    "brief": "Write the tests of the code item kinds the retro-specs need and of the base scanner every language pack has.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 2, flows 2a and 2b), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01, `scan`), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, `kind`). Rules: AGENT.md, its first section and \"Tests\".\n\nDo:\n- test_enums.py: update the pinned member list of `CodeItemKind` to the eight members; leave the `CostClass` tests alone.\n- test_item.py: keep the six model tests and extend them with `last_line` (default None, equal to `line`, after `line`; refused: bool, text, 0, before `line`), and one valid construction per new kind.\n- test_pack.py: a pack that sets no scanner of its own has `scanned_kinds() == []`; a pack whose `scanner` declares KINDS returns them in order; `OPERATIONS` is unchanged (12 entries).\n- test_scanner.py (`TestScanner`): the base scanner declares no kind and gives no item for any source, broken source included.\nUse real classes, never unittest.mock.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.enums\n- class CodeItemKind(StrEnum), @unique, members sorted: CLASS=\"class\", EVENT=\"event\", FUNCTION=\"function\", GAP=\"gap\", JOB=\"job\", ROUTE=\"route\", SCREEN=\"screen\", STATE=\"state\". CostClass is unchanged.\n\nModule hscaffold.model.extension.pack.code.item.item\n- class CodeItem(BaseModel), extra=\"forbid\", frozen=True: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int (all unchanged); new field last_line: Optional[int] = None, the last line of the item, None when the scanner does not know it. An int that is no bool, >= LINE_MIN and >= line, else SECodeItemInvalidLastLine.\n\nPackage hscaffold.model.extension.pack.code.item.exception\n- exports SEInvalidCodeItemException, SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLastLine (new), SECodeItemInvalidLine, SECodeItemInvalidName. The message of SECodeItemInvalidKind names the eight kinds.\n\nModule hscaffold.extension.pack.scanner\n- class CodeItemScanner: the scanner of a pack that scans nothing, and the base of every pack's scanner.\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = ()\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: returns [] here; never raises.\n\nModule hscaffold.extension.pack.pack\n- class LanguagePack(ABC): __init__(self, logger: Optional[Logger] = None) -> None also sets self.scanner: CodeItemScanner = CodeItemScanner().\n  - new concrete method scanned_kinds(self) -> List[CodeItemKind]: list(self.scanner.KINDS). It is optional, so it is not in OPERATIONS.\n  - scan(self, path: str, source: str) -> List[CodeItem] stays abstract.",
    "done_when": "`uv run ruff check tests/model/extension/pack tests/extension/pack` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.model.extension.pack.enums\n- class CodeItemKind(StrEnum), @unique, members sorted: CLASS=\"class\", EVENT=\"event\", FUNCTION=\"function\", GAP=\"gap\", JOB=\"job\", ROUTE=\"route\", SCREEN=\"screen\", STATE=\"state\". CostClass is unchanged.\n\nModule hscaffold.model.extension.pack.code.item.item\n- class CodeItem(BaseModel), extra=\"forbid\", frozen=True: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int (all unchanged); new field last_line: Optional[int] = None, the last line of the item, None when the scanner does not know it. An int that is no bool, >= LINE_MIN and >= line, else SECodeItemInvalidLastLine.\n\nPackage hscaffold.model.extension.pack.code.item.exception\n- exports SEInvalidCodeItemException, SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLastLine (new), SECodeItemInvalidLine, SECodeItemInvalidName. The message of SECodeItemInvalidKind names the eight kinds.\n\nModule hscaffold.extension.pack.scanner\n- class CodeItemScanner: the scanner of a pack that scans nothing, and the base of every pack's scanner.\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = ()\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: returns [] here; never raises.\n\nModule hscaffold.extension.pack.pack\n- class LanguagePack(ABC): __init__(self, logger: Optional[Logger] = None) -> None also sets self.scanner: CodeItemScanner = CodeItemScanner().\n  - new concrete method scanned_kinds(self) -> List[CodeItemKind]: list(self.scanner.KINDS). It is optional, so it is not in OPERATIONS.\n  - scan(self, path: str, source: str) -> List[CodeItem] stays abstract.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the specs section of harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/spec/test_config.py",
      "tests/model/core/config/spec/retro/test_config.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Write the tests of the new optional `specs` section of `harness.yaml`.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, \"Commands and configuration\": `specs.owners`, `specs.retro.folder`) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06: `specs.retro.gate`, on by default). Rules: AGENT.md, its first section, \"Pydantic models\" and \"Tests\".\n\nDo:\n- One `Test<Model>` class per new model with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`.\n- Bad owners: not a map, an empty folder, an absolute folder, a `..` segment, a drive letter, an owner that is no `F<n>` or `T<nn>` (`F0`, `T1`, `X3`, 3). A folder written with backslashes or a trailing `/` is normalised.\n- Bad retro folder: empty, absolute, with `..`. Bad gate: text, 1.\n- harness/config/test_config.py: `specs` is None when the key is absent, is accepted when present, and comes last in the pinned field order. Change nothing else in it.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.spec.retro.config\n- class SpecsRetroConfig(HarnessSection): SECTION: ClassVar[str] = \"specs.retro\"; folder: str = \"docs/harness/retro-specs\" (safe path relative to the project root, \"/\" separators, no trailing \"/\"); gate: bool = True. None becomes the default.\nPackage hscaffold.model.core.config.spec.retro.exception (file specs_retro_config_exceptions.py)\n- SEInvalidSpecsRetroConfigException (base), SESpecsRetroConfigInvalidFolder, SESpecsRetroConfigInvalidGate.\n\nModule hscaffold.model.core.config.spec.config\n- class SpecsConfig(HarnessSection): SECTION: ClassVar[str] = \"specs\"; OWNER_PATTERN: ClassVar[re.Pattern[str]] = ^(F[1-9][0-9]*|T[0-9]{2})$; owners: Dict[str, str] = {} (a code folder relative to the project root to its owner, folders normalised to \"/\" separators without a trailing \"/\"); retro: SpecsRetroConfig = SpecsRetroConfig(). None becomes the default.\nPackage hscaffold.model.core.config.spec.exception (file specs_config_exceptions.py)\n- SEInvalidSpecsConfigException (base), SESpecsConfigInvalidOwners, SESpecsConfigInvalidRetro.\n\nModule hscaffold.model.core.config.harness.config.config\n- class HarnessConfig: new last field specs: Optional[SpecsConfig] = None, after rules.",
    "done_when": "`uv run ruff check tests/model/core/config` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.model.core.config.spec.retro.config\n- class SpecsRetroConfig(HarnessSection): SECTION: ClassVar[str] = \"specs.retro\"; folder: str = \"docs/harness/retro-specs\" (safe path relative to the project root, \"/\" separators, no trailing \"/\"); gate: bool = True. None becomes the default.\nPackage hscaffold.model.core.config.spec.retro.exception (file specs_retro_config_exceptions.py)\n- SEInvalidSpecsRetroConfigException (base), SESpecsRetroConfigInvalidFolder, SESpecsRetroConfigInvalidGate.\n\nModule hscaffold.model.core.config.spec.config\n- class SpecsConfig(HarnessSection): SECTION: ClassVar[str] = \"specs\"; OWNER_PATTERN: ClassVar[re.Pattern[str]] = ^(F[1-9][0-9]*|T[0-9]{2})$; owners: Dict[str, str] = {} (a code folder relative to the project root to its owner, folders normalised to \"/\" separators without a trailing \"/\"); retro: SpecsRetroConfig = SpecsRetroConfig(). None becomes the default.\nPackage hscaffold.model.core.config.spec.exception (file specs_config_exceptions.py)\n- SEInvalidSpecsConfigException (base), SESpecsConfigInvalidOwners, SESpecsConfigInvalidRetro.\n\nModule hscaffold.model.core.config.harness.config.config\n- class HarnessConfig: new last field specs: Optional[SpecsConfig] = None, after rules.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the models of the inventory and of the coverage",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/inventory/item/test_item.py",
      "tests/model/module/spec/coverage/test_enums.py",
      "tests/model/module/spec/coverage/row/test_row.py",
      "tests/model/module/spec/coverage/finding/test_finding.py"
    ],
    "brief": "Write the tests of the models that hold an inventoried item, a coverage row and a coverage finding.\n\nSpecifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, fields and lifecycle) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 2 and 3). Rules: AGENT.md, its first section, \"Pydantic models\" and \"Tests\".\n\nDo: one `Test<Model>` class per model with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`, asserting the specific exception of each field; one `TestEnums` class for the enum, pinning its members, their order and their kebab-case values.\n\nInterface (the tests and the code meet on it): All models: BaseModel, extra=\"forbid\", frozen=True, validators mode=\"before\". Texts are stripped and refused when empty unless said otherwise. A line is an int >= 1, never a bool. A file is a relative path with \"/\" separators.\n\nModule hscaffold.model.module.spec.inventory.item.item\n- class SpecInventoryItem: UNOWNED: ClassVar[str] = \"unowned\"; LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int; citations: List[str] = []; owner: str = \"unowned\" (F<n>, T<nn> or unowned); pack: str.\nPackage hscaffold.model.module.spec.inventory.item.exception (file spec_inventory_item_exceptions.py)\n- SEInvalidSpecInventoryItemException (base), SESpecInventoryItemInvalidCitations, ...InvalidFile, ...InvalidKind, ...InvalidLine, ...InvalidName, ...InvalidOwner, ...InvalidPack (each prefixed SESpecInventoryItem).\n\nModule hscaffold.model.module.spec.coverage.enums\n- class SpecCoverageState(StrEnum), @unique: COVERED=\"covered\", EMPTY=\"empty\", INVALID=\"invalid\", MISSING=\"missing\", STALE=\"stale\".\n\nModule hscaffold.model.module.spec.coverage.row.row\n- class SpecCoverageRow: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; item: str; file: str (the source file of the item); evidence_line: int; covered_by: str = \"\" (may be empty); row_line: int (the line of the row in the coverage file).\nPackage hscaffold.model.module.spec.coverage.row.exception (file spec_coverage_row_exceptions.py)\n- SEInvalidSpecCoverageRowException (base), SESpecCoverageRowInvalidCoveredBy, SESpecCoverageRowInvalidEvidenceLine, SESpecCoverageRowInvalidFile, SESpecCoverageRowInvalidItem, SESpecCoverageRowInvalidKind, SESpecCoverageRowInvalidRowLine.\n\nModule hscaffold.model.module.spec.coverage.finding.finding\n- class SpecCoverageFinding: LINE_MIN: ClassVar[int] = 1; file: str (the coverage file); line: int = 1; state: SpecCoverageState; kind: CodeItemKind; item: str; reason: str.\nPackage hscaffold.model.module.spec.coverage.finding.exception (file spec_coverage_finding_exceptions.py)\n- SEInvalidSpecCoverageFindingException (base), SESpecCoverageFindingInvalidFile, SESpecCoverageFindingInvalidItem, SESpecCoverageFindingInvalidKind, SESpecCoverageFindingInvalidLine, SESpecCoverageFindingInvalidReason, SESpecCoverageFindingInvalidState.",
    "done_when": "`uv run ruff check tests/model/module/spec` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "All models: BaseModel, extra=\"forbid\", frozen=True, validators mode=\"before\". Texts are stripped and refused when empty unless said otherwise. A line is an int >= 1, never a bool. A file is a relative path with \"/\" separators.\n\nModule hscaffold.model.module.spec.inventory.item.item\n- class SpecInventoryItem: UNOWNED: ClassVar[str] = \"unowned\"; LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int; citations: List[str] = []; owner: str = \"unowned\" (F<n>, T<nn> or unowned); pack: str.\nPackage hscaffold.model.module.spec.inventory.item.exception (file spec_inventory_item_exceptions.py)\n- SEInvalidSpecInventoryItemException (base), SESpecInventoryItemInvalidCitations, ...InvalidFile, ...InvalidKind, ...InvalidLine, ...InvalidName, ...InvalidOwner, ...InvalidPack (each prefixed SESpecInventoryItem).\n\nModule hscaffold.model.module.spec.coverage.enums\n- class SpecCoverageState(StrEnum), @unique: COVERED=\"covered\", EMPTY=\"empty\", INVALID=\"invalid\", MISSING=\"missing\", STALE=\"stale\".\n\nModule hscaffold.model.module.spec.coverage.row.row\n- class SpecCoverageRow: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; item: str; file: str (the source file of the item); evidence_line: int; covered_by: str = \"\" (may be empty); row_line: int (the line of the row in the coverage file).\nPackage hscaffold.model.module.spec.coverage.row.exception (file spec_coverage_row_exceptions.py)\n- SEInvalidSpecCoverageRowException (base), SESpecCoverageRowInvalidCoveredBy, SESpecCoverageRowInvalidEvidenceLine, SESpecCoverageRowInvalidFile, SESpecCoverageRowInvalidItem, SESpecCoverageRowInvalidKind, SESpecCoverageRowInvalidRowLine.\n\nModule hscaffold.model.module.spec.coverage.finding.finding\n- class SpecCoverageFinding: LINE_MIN: ClassVar[int] = 1; file: str (the coverage file); line: int = 1; state: SpecCoverageState; kind: CodeItemKind; item: str; reason: str.\nPackage hscaffold.model.module.spec.coverage.finding.exception (file spec_coverage_finding_exceptions.py)\n- SEInvalidSpecCoverageFindingException (base), SESpecCoverageFindingInvalidFile, SESpecCoverageFindingInvalidItem, SESpecCoverageFindingInvalidKind, SESpecCoverageFindingInvalidLine, SESpecCoverageFindingInvalidReason, SESpecCoverageFindingInvalidState.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the models of an agent report and of a drawn fact",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/retro/note/test_note.py",
      "tests/model/module/spec/retro/report/test_enums.py",
      "tests/model/module/spec/retro/report/test_report.py",
      "tests/model/module/spec/drawing/fact/test_fact.py"
    ],
    "brief": "Write the tests of the models that hold what a retro-spec agent reports and a fact drawn from the code.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, main flow 3 and 4, flow 2b) and docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04). Rules: AGENT.md, its first section, \"Pydantic models\" and \"Tests\".\n\nDo: one `Test<Model>` class per model with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`; a `TestEnums` class for the role. For the report, prove that an absent list stays None (not reported) while an empty list stays empty (reported, nothing found), and that kebab-case keys are read.\n\nInterface (the tests and the code meet on it): All models: BaseModel, extra=\"forbid\", frozen=True, validators mode=\"before\", texts stripped and refused when empty.\n\nModule hscaffold.model.module.spec.retro.note.note\n- class RetroNote: source: str (the item or the page concerned); text: str (one line, line breaks folded to one space).\nPackage hscaffold.model.module.spec.retro.note.exception (file retro_note_exceptions.py)\n- SEInvalidRetroNoteException (base), SERetroNoteInvalidSource, SERetroNoteInvalidText.\n\nModule hscaffold.model.module.spec.retro.report.enums\n- class RetroRole(StrEnum), @unique: REVIEWER=\"reviewer\", WRITER=\"writer\".\nModule hscaffold.model.module.spec.retro.report.report\n- class RetroReport, kebab-case aliases, populate_by_name=True: owner: str (F<n>, T<nn> or unowned); role: RetroRole; probable_bugs, unsourced_facts, open_questions, remaining, harness_problems: each Optional[List[RetroNote]] = None, None meaning not reported (keys probable-bugs, unsourced-facts, open-questions, remaining, harness-problems).\nPackage hscaffold.model.module.spec.retro.report.exception (file retro_report_exceptions.py)\n- SEInvalidRetroReportException (base), SERetroReportInvalidNotes (shared by the five lists), SERetroReportInvalidOwner, SERetroReportInvalidRole.\n\nModule hscaffold.model.module.spec.drawing.fact.fact\n- class DrawnFact: section: str (the title of a section of the template, without \"## \"); text: str (one line, line breaks folded to one space); source: Optional[str] = None (the specification or decision ID that states the fact).\nPackage hscaffold.model.module.spec.drawing.fact.exception (file drawn_fact_exceptions.py)\n- SEInvalidDrawnFactException (base), SEDrawnFactInvalidSection, SEDrawnFactInvalidSource, SEDrawnFactInvalidText.",
    "done_when": "`uv run ruff check tests/model/module/spec` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "All models: BaseModel, extra=\"forbid\", frozen=True, validators mode=\"before\", texts stripped and refused when empty.\n\nModule hscaffold.model.module.spec.retro.note.note\n- class RetroNote: source: str (the item or the page concerned); text: str (one line, line breaks folded to one space).\nPackage hscaffold.model.module.spec.retro.note.exception (file retro_note_exceptions.py)\n- SEInvalidRetroNoteException (base), SERetroNoteInvalidSource, SERetroNoteInvalidText.\n\nModule hscaffold.model.module.spec.retro.report.enums\n- class RetroRole(StrEnum), @unique: REVIEWER=\"reviewer\", WRITER=\"writer\".\nModule hscaffold.model.module.spec.retro.report.report\n- class RetroReport, kebab-case aliases, populate_by_name=True: owner: str (F<n>, T<nn> or unowned); role: RetroRole; probable_bugs, unsourced_facts, open_questions, remaining, harness_problems: each Optional[List[RetroNote]] = None, None meaning not reported (keys probable-bugs, unsourced-facts, open-questions, remaining, harness-problems).\nPackage hscaffold.model.module.spec.retro.report.exception (file retro_report_exceptions.py)\n- SEInvalidRetroReportException (base), SERetroReportInvalidNotes (shared by the five lists), SERetroReportInvalidOwner, SERetroReportInvalidRole.\n\nModule hscaffold.model.module.spec.drawing.fact.fact\n- class DrawnFact: section: str (the title of a section of the template, without \"## \"); text: str (one line, line breaks folded to one space); source: Optional[str] = None (the specification or decision ID that states the fact).\nPackage hscaffold.model.module.spec.drawing.fact.exception (file drawn_fact_exceptions.py)\n- SEInvalidDrawnFactException (base), SEDrawnFactInvalidSection, SEDrawnFactInvalidSource, SEDrawnFactInvalidText.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the errors of the retro-specs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/exception/test_spec_errors.py"
    ],
    "brief": "Write the tests of the five new errors of the specifications module.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, error flow 2a), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, error flow 2a). Rules: AGENT.md, \"Exceptions\" and \"Tests\".\n\nDo: one class `TestSpecErrors`, parametrised on the five errors: each is an `SESpecError`, carries its exit code, keeps its cause and its action, and is exported by the package.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.spec.exception (file spec_errors.py), each a subclass of SESpecError built as SEx(cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2):\n- SESpecBaseUnreadable: the Git base of the gate cannot be read.\n- SESpecCoverageUnreadable: a coverage file is not UTF-8, or its table cannot be parsed.\n- SESpecDateInvalid: the date of the findings page is not a YYYY-MM-DD date.\n- SESpecFactsInvalid: the facts file of a drawn page cannot be read or is refused.\n- SESpecJournalMissing: no readable journal of a retro-spec run remains.\nThe existing SESpecOwnerFolderMissing (ExitCode.USAGE) is reused for an unknown owner.",
    "done_when": "`uv run ruff check tests/module/spec/exception` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the errors do not exist yet.",
    "interface": "Package hscaffold.module.spec.exception (file spec_errors.py), each a subclass of SESpecError built as SEx(cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2):\n- SESpecBaseUnreadable: the Git base of the gate cannot be read.\n- SESpecCoverageUnreadable: a coverage file is not UTF-8, or its table cannot be parsed.\n- SESpecDateInvalid: the date of the findings page is not a YYYY-MM-DD date.\n- SESpecFactsInvalid: the facts file of a drawn page cannot be read or is refused.\n- SESpecJournalMissing: no readable journal of a retro-spec run remains.\nThe existing SESpecOwnerFolderMissing (ExitCode.USAGE) is reused for an unknown owner.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the Python scanner of routes, jobs, events and states",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/python/code/item/test_scanner.py",
      "tests/extension/pack/python/test_other_operations.py"
    ],
    "brief": "Write the tests of the Python pack's scanner.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, \"Adapters involved\", flow 2c), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01, `scan` reports an unparsable file as a gap), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section and \"Tests\".\n\nDo:\n- code/item/test_scanner.py: each kind and each form of the interface, exact name, line and last_line; a prefix joined; a path that is no literal; nested functions and methods; a syntax error gives one GAP; a file that is not Python gives nothing; CRLF source; a Windows path gives the same items as the POSIX one; the scanned code is never run (a source whose import would fail still scans).\n- test_other_operations.py: replace `test_scan_gives_nothing_and_never_raises` by tests through `PythonPack`: `scan` gives a ROUTE item for a FastAPI route, nothing for a plain function, a GAP for broken source and never raises; `scanned_kinds()` gives event, job, route, state. Leave the other tests of the file alone.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.python.code.item.scanner\n- class PythonCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (EVENT, JOB, ROUTE, STATE)\n  - EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".py\",)\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: sorted by line then name, file with \"/\" separators; reads the syntax tree only, runs nothing, never raises.\nWhat it finds (each item sets last_line):\n- ROUTE: a function decorated with <x>.get|post|put|patch|delete|options|head(\"<path>\"), name \"<METHOD> <path>\"; <x>.api_route(\"<path>\", methods=[...]) gives one item per method (GET without methods); <x>.websocket(\"<path>\") gives \"WEBSOCKET <path>\". The path may be the keyword path=. The literal prefix of <x> = APIRouter(prefix=\"...\") in the same module is put before the path. A decorator whose path is no text starting with \"/\" or empty is no route. line is the decorator's, last_line the end of the function.\n- JOB: a function whose decorator's last name is cron, job, periodic_task, scheduled_job, shared_task or task, called or not; name is the function's; line the decorator's, last_line the end of the function.\n- EVENT: a class with a base whose last name ends with \"Event\"; name, line and last_line of the class.\n- STATE: each member assigned in a class whose name ends with State or Status and with a base whose last name is Enum, StrEnum or IntEnum; name \"<Class>.<MEMBER>\", line and last_line of the member.\n- GAP: one item for a source that cannot be parsed, name the file, line the error's line or 1.\n\nModule hscaffold.extension.pack.python.python\n- class PythonPack(LanguagePack): self.scanner is a PythonCodeItemScanner; scan(path, source) returns self.scanner.items_of(path, source); scanned_kinds() returns [EVENT, JOB, ROUTE, STATE].",
    "done_when": "`uv run ruff check tests/extension/pack/python` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.extension.pack.python.code.item.scanner\n- class PythonCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (EVENT, JOB, ROUTE, STATE)\n  - EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".py\",)\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: sorted by line then name, file with \"/\" separators; reads the syntax tree only, runs nothing, never raises.\nWhat it finds (each item sets last_line):\n- ROUTE: a function decorated with <x>.get|post|put|patch|delete|options|head(\"<path>\"), name \"<METHOD> <path>\"; <x>.api_route(\"<path>\", methods=[...]) gives one item per method (GET without methods); <x>.websocket(\"<path>\") gives \"WEBSOCKET <path>\". The path may be the keyword path=. The literal prefix of <x> = APIRouter(prefix=\"...\") in the same module is put before the path. A decorator whose path is no text starting with \"/\" or empty is no route. line is the decorator's, last_line the end of the function.\n- JOB: a function whose decorator's last name is cron, job, periodic_task, scheduled_job, shared_task or task, called or not; name is the function's; line the decorator's, last_line the end of the function.\n- EVENT: a class with a base whose last name ends with \"Event\"; name, line and last_line of the class.\n- STATE: each member assigned in a class whose name ends with State or Status and with a base whose last name is Enum, StrEnum or IntEnum; name \"<Class>.<MEMBER>\", line and last_line of the member.\n- GAP: one item for a source that cannot be parsed, name the file, line the error's line or 1.\n\nModule hscaffold.extension.pack.python.python\n- class PythonPack(LanguagePack): self.scanner is a PythonCodeItemScanner; scan(path, source) returns self.scanner.items_of(path, source); scanned_kinds() returns [EVENT, JOB, ROUTE, STATE].",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the TypeScript scanner of routes and screens",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/typescript/code/test_scanner.py"
    ],
    "brief": "Extend the tests of the TypeScript pack's scanner with the screens of the router files.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, acceptance criterion 2, \"Adapters involved\"), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01). Rules: AGENT.md, its first section and \"Tests\".\n\nDo:\n- Update `test_a_route_is_found_in_a_router_file`: the entry `{ path: '/about', component: About }` now gives the ROUTE `/about` and the SCREEN `About`, both at line 2.\n- Add: the three forms of a screen of the interface, a component rendered by two entries listed once at its first line, an entry with no component (a redirect) giving a route only, a component outside a router file giving no screen, `last_line` of a route entry written on several lines, `KINDS`, and the same through `TypeScriptPack.scan` and `TypeScriptPack.scanned_kinds`.\n- Keep every other test as it is: classes, functions, gaps and CRLF behave as before.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.typescript.code.scanner\n- class TypeScriptCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, SCREEN), the kinds of the retro-specs; classes, functions and gaps are still returned by items_of\n  - EXTENSIONS: unchanged (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: unchanged signature and order (by line; at one line the route comes before the screen); never raises.\nWhat changes:\n- ROUTE: as today (a path: '...' entry of a router file), with last_line the last line of the entry's object or element.\n- SCREEN (new), in router files only, one item per component and file, at the line where the first entry names it, with last_line the last line of that entry. Its name is the component's:\n  - component: About gives About;\n  - component: () => import('../views/AboutView.vue') gives AboutView (the file name without its extension);\n  - element: <About /> or element={<About />} gives About.\n- An entry with no component gives no screen. CLASS, FUNCTION and GAP items keep last_line None.\n\nhscaffold.extension.pack.typescript.typescript.TypeScriptPack is not changed: it already sets self.scanner to this class, so scanned_kinds() returns [ROUTE, SCREEN].",
    "done_when": "`uv run ruff check tests/extension/pack/typescript/code` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.extension.pack.typescript.code.scanner\n- class TypeScriptCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, SCREEN), the kinds of the retro-specs; classes, functions and gaps are still returned by items_of\n  - EXTENSIONS: unchanged (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: unchanged signature and order (by line; at one line the route comes before the screen); never raises.\nWhat changes:\n- ROUTE: as today (a path: '...' entry of a router file), with last_line the last line of the entry's object or element.\n- SCREEN (new), in router files only, one item per component and file, at the line where the first entry names it, with last_line the last line of that entry. Its name is the component's:\n  - component: About gives About;\n  - component: () => import('../views/AboutView.vue') gives AboutView (the file name without its extension);\n  - element: <About /> or element={<About />} gives About.\n- An entry with no component gives no screen. CLASS, FUNCTION and GAP items keep last_line None.\n\nhscaffold.extension.pack.typescript.typescript.TypeScriptPack is not changed: it already sets self.scanner to this class, so scanned_kinds() returns [ROUTE, SCREEN].",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the inventory, its owners and its speed",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/inventory/test_inventory.py",
      "tests/module/spec/inventory/test_speed.py",
      "tests/module/spec/inventory/owner/test_owner.py"
    ],
    "brief": "Write the tests of the inventory of the code, on a sample Python project and a sample TypeScript project written in `tmp_path`.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 1 to 3, flows 1a, 2a, 2b, 2c, criteria 1, 2 and 8), docs/specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md (FL-F4-02), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, `owner`), docs/specs/05-non-functional/performance.md (NFR-PERF-03), docs/specs/07-questions/q7-several-language-packs-in-one-project.md (Q7). Rules: AGENT.md, its first section and \"Tests\".\n\nUse the existing helper `tests.module.spec.check.helpers.CheckProject(tmp_path)` for the project (root, docs, roots(), owner F4, pages UC-F4-01, BR-F4-01, BR-F4-02, D1), and `TerminalConsole(probe=TtyProbe(interactive=False))` with `tests.module.lifecycle.tty.TtyProbe` to read the output. Change neither helper: another ticket holds them. Rewrite harness.yaml in the test for TypeScript and for `specs.owners`.\n\nDo:\n- Criterion 1: three FastAPI routes give exactly three route lines with file and line. Criterion 2: a router file with two components gives two screen lines.\n- Owner by citations, by the longest folder of `specs.owners`, else `unowned`; `--owner` filters; an unknown owner raises SESpecOwnerFolderMissing naming the known owners.\n- JSON output; a file that cannot be parsed or is not UTF-8 listed as `unreadable` while the others are scanned; skipped folders and test code; the project's files byte for byte unchanged.\n- test_speed.py: 10,000 small source files in at most 90 s (the 60 s target and its 50 percent tolerance, as tests/module/spec/check/test_speed.py measures).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.inventory.owner.owner\n- class SpecInventoryOwner: __init__(self, owners: Dict[str, str], logger: Optional[Logger] = None) -> None (owners is specs.owners)\n  - owner_of(self, file: str, citations: List[str]) -> str: the owner (F<n> or T<nn>) the IDs name most, the first cited on a tie (UC-F4-01 names F4, REQ-T01-06 names T01, D1 names none); else the owner of the longest folder of owners that holds the file, compared by whole path segments (\".\" holds every file); else \"unowned\".\n\nModule hscaffold.module.spec.inventory.inventory\n- class SpecInventory(SpecFlow):\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, JOB, EVENT, STATE, SCREEN); UNREADABLE: ClassVar[str] = \"unreadable\" (how a GAP item's kind is printed)\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - inventory(self, owner: Optional[str] = None, as_json: bool = False) -> ExitCode: prints one line per item \"<kind>\\t<name>\\t<file>:<line>\\t<owner>\\t<IDs joined by \\\", \\\">\" through console.write, or one JSON array of objects {kind, name, file, line, owner, pack, citations}; ExitCode.SUCCESS.\n  - items(self, config: HarnessConfig) -> List[SpecInventoryItem]: every item of KINDS and every GAP of the project, sorted by file, line, kind, name.\n  - items_of(self, config: HarnessConfig, file: str, source: str) -> Optional[List[SpecInventoryItem]]: the items of one file, None when no pack of the project scans it.\n  - is_code(self, file: str) -> bool: False in a folder whose name starts with \".\", in node_modules, dist, build, __pycache__, venv, and for test code (folders tests, test, e2e; files test_*.py, *_test.py, conftest.py, *.test.*, *.spec.*).\n  - scanned_kinds(self, config: HarnessConfig) -> List[CodeItemKind]: the kinds of KINDS some pack of the project scans, in the order of KINDS.\n  - check_owner(self, owner: str) -> None: accepts \"unowned\" and an owner with a folder fNN-* or tNN-* in the specifications; raises SESpecOwnerFolderMissing (exit 2), whose message names the known owners.\n- Citations of an item: the IDs matching SpecTree.citation_pattern() on its lines line..last_line and on the comment lines directly above it, in order, without repeats.\n- A file that is not UTF-8 gives one GAP item named after the file, at line 1.\n\nSpecInventoryItem (hscaffold.model.module.spec.inventory.item.item): kind: CodeItemKind, name: str, file: str, line: int, citations: List[str], owner: str, pack: str.",
    "done_when": "`uv run ruff check tests/module/spec/inventory` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.module.spec.inventory.owner.owner\n- class SpecInventoryOwner: __init__(self, owners: Dict[str, str], logger: Optional[Logger] = None) -> None (owners is specs.owners)\n  - owner_of(self, file: str, citations: List[str]) -> str: the owner (F<n> or T<nn>) the IDs name most, the first cited on a tie (UC-F4-01 names F4, REQ-T01-06 names T01, D1 names none); else the owner of the longest folder of owners that holds the file, compared by whole path segments (\".\" holds every file); else \"unowned\".\n\nModule hscaffold.module.spec.inventory.inventory\n- class SpecInventory(SpecFlow):\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, JOB, EVENT, STATE, SCREEN); UNREADABLE: ClassVar[str] = \"unreadable\" (how a GAP item's kind is printed)\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - inventory(self, owner: Optional[str] = None, as_json: bool = False) -> ExitCode: prints one line per item \"<kind>\\t<name>\\t<file>:<line>\\t<owner>\\t<IDs joined by \\\", \\\">\" through console.write, or one JSON array of objects {kind, name, file, line, owner, pack, citations}; ExitCode.SUCCESS.\n  - items(self, config: HarnessConfig) -> List[SpecInventoryItem]: every item of KINDS and every GAP of the project, sorted by file, line, kind, name.\n  - items_of(self, config: HarnessConfig, file: str, source: str) -> Optional[List[SpecInventoryItem]]: the items of one file, None when no pack of the project scans it.\n  - is_code(self, file: str) -> bool: False in a folder whose name starts with \".\", in node_modules, dist, build, __pycache__, venv, and for test code (folders tests, test, e2e; files test_*.py, *_test.py, conftest.py, *.test.*, *.spec.*).\n  - scanned_kinds(self, config: HarnessConfig) -> List[CodeItemKind]: the kinds of KINDS some pack of the project scans, in the order of KINDS.\n  - check_owner(self, owner: str) -> None: accepts \"unowned\" and an owner with a folder fNN-* or tNN-* in the specifications; raises SESpecOwnerFolderMissing (exit 2), whose message names the known owners.\n- Citations of an item: the IDs matching SpecTree.citation_pattern() on its lines line..last_line and on the comment lines directly above it, in order, without repeats.\n- A file that is not UTF-8 gives one GAP item named after the file, at line 1.\n\nSpecInventoryItem (hscaffold.model.module.spec.inventory.item.item): kind: CodeItemKind, name: str, file: str, line: int, citations: List[str], owner: str, pack: str.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests: the coverage file and the judge of its cells",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/coverage/file/test_file.py",
      "tests/module/spec/coverage/cell/test_cell.py"
    ],
    "brief": "Write the tests of the coverage file of an owner and of the validity of a Covered by cell.\n\nSpecifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03: fields, storage, format), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, flows 2b, 4a, 7a, 7b), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section and \"Tests\".\n\nUse `tests.module.spec.check.helpers.CheckProject(tmp_path)` for a project with the pages UC-F4-01, BR-F4-01, BR-F4-02 and D1; do not change it, another ticket holds it.\n\nDo:\n- File: the exact text written for two items; the evidence link leads to the source file from the coverage file; a second write with the same items leaves the bytes unchanged; a new item adds one row at the end and keeps filled cells and any text a person added; a name with `|` round-trips; the not scanned kinds are listed; a GAP item keeps a row of kind `unreadable`; a damaged table or a file that is not UTF-8 raises SESpecCoverageUnreadable.\n- Cell: one ID, several IDs, an unknown ID named in the reason, text that is neither form, a technical link with an existing page and anchor, with a missing page, with a missing anchor, a decision that exists and one that does not, a decision form naming an ID that is no decision, and both icons with and without the variation selector.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.file.file\n- class SpecCoverageFile: the coverage file of one owner.\n  - __init__(self, root: Path, folder: str, owner: str, logger: Optional[Logger] = None) -> None; folder is specs.retro.folder\n  - attributes path: Path (<root>/<folder>/coverage/<owner>.md) and relative: str (the same from the root, with \"/\")\n  - exists(self) -> bool\n  - rows(self) -> List[SpecCoverageRow]: [] when the file does not exist; raises SESpecCoverageUnreadable.\n  - write(self, items: List[SpecInventoryItem], scanned: List[CodeItemKind]) -> int: creates the file, or adds only the rows of items it does not hold and refreshes its two Scanned lines; never changes another line; returns the number of rows added; writes nothing when nothing changes. Two items with the same kind, name and file are one row.\n- Text of a new file:\n  # Coverage of <owner>\n  (blank)\n  **Scanned:** <kinds joined by \", \", or none>\n  **Not scanned:** <the kinds of route, job, event, state, screen no pack scans, or none>\n  (blank)\n  | Kind | Item | Evidence | Covered by |\n  | --- | --- | --- | --- |\n  | route | POST /v1/imports | [src/api/imports.py#L42](<relative path to the file>#L42) |  |\n  The two Scanned lines are separate paragraphs, with a blank line between them. \"|\" in a cell is written \"\\|\". The kind of a GAP item is written \"unreadable\". Line breaks are \"\\n\".\n\nModule hscaffold.module.spec.coverage.cell.cell\n- class SpecCoverageCell: __init__(self, root: Path, tree: SpecTree, logger: Optional[Logger] = None) -> None\n  - reason(self, text: str, file: Path) -> Optional[str]: None when the cell is valid, else why it is not, in one sentence; file is the coverage file the links are relative to. An empty cell gives \"the Covered by cell is empty.\".\n  - Valid: specification IDs separated by commas that each have a page; \"🛠️ technical: [page](link#anchor)\" with an existing page inside the project and an existing anchor; \"🚫 not specified: D<n>\" with an existing decision. The variation selector U+FE0F of the icons is ignored.\n\nModels: SpecInventoryItem(kind, name, file, line, citations=[], owner=\"unowned\", pack) in hscaffold.model.module.spec.inventory.item.item; SpecCoverageRow(kind, item, file, evidence_line, covered_by=\"\", row_line) in hscaffold.model.module.spec.coverage.row.row. Error: SESpecCoverageUnreadable in hscaffold.module.spec.exception.",
    "done_when": "`uv run ruff check tests/module/spec/coverage` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.module.spec.coverage.file.file\n- class SpecCoverageFile: the coverage file of one owner.\n  - __init__(self, root: Path, folder: str, owner: str, logger: Optional[Logger] = None) -> None; folder is specs.retro.folder\n  - attributes path: Path (<root>/<folder>/coverage/<owner>.md) and relative: str (the same from the root, with \"/\")\n  - exists(self) -> bool\n  - rows(self) -> List[SpecCoverageRow]: [] when the file does not exist; raises SESpecCoverageUnreadable.\n  - write(self, items: List[SpecInventoryItem], scanned: List[CodeItemKind]) -> int: creates the file, or adds only the rows of items it does not hold and refreshes its two Scanned lines; never changes another line; returns the number of rows added; writes nothing when nothing changes. Two items with the same kind, name and file are one row.\n- Text of a new file:\n  # Coverage of <owner>\n  (blank)\n  **Scanned:** <kinds joined by \", \", or none>\n  **Not scanned:** <the kinds of route, job, event, state, screen no pack scans, or none>\n  (blank)\n  | Kind | Item | Evidence | Covered by |\n  | --- | --- | --- | --- |\n  | route | POST /v1/imports | [src/api/imports.py#L42](<relative path to the file>#L42) |  |\n  The two Scanned lines are separate paragraphs, with a blank line between them. \"|\" in a cell is written \"\\|\". The kind of a GAP item is written \"unreadable\". Line breaks are \"\\n\".\n\nModule hscaffold.module.spec.coverage.cell.cell\n- class SpecCoverageCell: __init__(self, root: Path, tree: SpecTree, logger: Optional[Logger] = None) -> None\n  - reason(self, text: str, file: Path) -> Optional[str]: None when the cell is valid, else why it is not, in one sentence; file is the coverage file the links are relative to. An empty cell gives \"the Covered by cell is empty.\".\n  - Valid: specification IDs separated by commas that each have a page; \"🛠️ technical: [page](link#anchor)\" with an existing page inside the project and an existing anchor; \"🚫 not specified: D<n>\" with an existing decision. The variation selector U+FE0F of the icons is ignored.\n\nModels: SpecInventoryItem(kind, name, file, line, citations=[], owner=\"unowned\", pack) in hscaffold.model.module.spec.inventory.item.item; SpecCoverageRow(kind, item, file, evidence_line, covered_by=\"\", row_line) in hscaffold.model.module.spec.coverage.row.row. Error: SESpecCoverageUnreadable in hscaffold.module.spec.exception.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests: the coverage skeleton and check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/coverage/test_skeleton.py",
      "tests/module/spec/coverage/test_check.py"
    ],
    "brief": "Write the tests of the two flows on the coverage files: writing the skeleton and checking the rows.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 4, 7 and 8, flows 2b, 4a, 8a, criteria 3, 4, 5 and 7), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, lifecycle), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section and \"Tests\".\n\nUse `tests.module.spec.check.helpers.CheckProject(tmp_path)` (owner F4, pages UC-F4-01, BR-F4-01, BR-F4-02, D1), changing it nowhere, and read the output through `TerminalConsole(probe=TtyProbe(interactive=False))` of `tests.module.lifecycle.tty`. Write the source files in the test; a TypeScript router file or FastAPI routes both do.\n\nDo:\n- test_skeleton.py: the file is written; a second run leaves filled cells and bytes unchanged; a new route adds one row; a kind no pack scans (job for a TypeScript project) is listed as not scanned; an unknown owner is refused and nothing is written.\n- test_check.py: nothing printed and exit 0 when every cell is valid; one finding each for an empty cell, an unknown ID, a stale row and a missing row, with file, line, state and reason, and exit 1; no `--owner` checks every coverage file; `--owner` with no file gives a finding that names the skeleton command; `--summary`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.coverage\n- class SpecCoverage(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - skeleton(self, owner: str) -> ExitCode: refuses an unknown owner (SESpecOwnerFolderMissing, exit 2), writes <specs.retro.folder>/coverage/<owner>.md or adds the rows of new items, prints \"<relative path>: <n> rows added.\" and returns ExitCode.SUCCESS.\n  - check(self, owner: Optional[str] = None, summary: bool = False) -> ExitCode: prints nothing and returns ExitCode.SUCCESS without a finding, else prints the findings and returns ExitCode.FAILURE.\n  - findings(self, config: HarnessConfig, owner: Optional[str] = None) -> List[SpecCoverageFinding], sorted by file, line, item. Without an owner, the owners that have a coverage file are judged.\n- Line of a finding: \"FAIL  <coverage file>  line <n>  <state>  <kind> <item>: <reason>\" (two spaces between the parts), the kind of a GAP printed \"unreadable\".\n- States: empty (blank cell), invalid (the cell's reason), stale (no item of the code has the row's kind, name and file), missing (an item of the owner has no row, line 1 of the file). A stale row is reported once, as stale. A row matches its item by kind, name and file; a moved line alone is no finding.\n- With an owner that has no coverage file: one missing finding per item, whose reason names \"hscaffold spec retro skeleton --owner <owner>\"; no item, no finding.\n- With summary, one line per owner replaces the findings: \"<owner>\\t<covered> covered\\t<empty> empty\\t<invalid> invalid\\t<missing> missing\\t<stale> stale\"; the exit code is the same.\n\nSpecCoverageFinding (hscaffold.model.module.spec.coverage.finding.finding): file: str, line: int, state: SpecCoverageState, kind: CodeItemKind, item: str, reason: str. SpecCoverageState (hscaffold.model.module.spec.coverage.enums): COVERED, EMPTY, INVALID, MISSING, STALE.\nDefault coverage folder: docs/harness/retro-specs/coverage.",
    "done_when": "`uv run ruff check tests/module/spec/coverage` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.module.spec.coverage.coverage\n- class SpecCoverage(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - skeleton(self, owner: str) -> ExitCode: refuses an unknown owner (SESpecOwnerFolderMissing, exit 2), writes <specs.retro.folder>/coverage/<owner>.md or adds the rows of new items, prints \"<relative path>: <n> rows added.\" and returns ExitCode.SUCCESS.\n  - check(self, owner: Optional[str] = None, summary: bool = False) -> ExitCode: prints nothing and returns ExitCode.SUCCESS without a finding, else prints the findings and returns ExitCode.FAILURE.\n  - findings(self, config: HarnessConfig, owner: Optional[str] = None) -> List[SpecCoverageFinding], sorted by file, line, item. Without an owner, the owners that have a coverage file are judged.\n- Line of a finding: \"FAIL  <coverage file>  line <n>  <state>  <kind> <item>: <reason>\" (two spaces between the parts), the kind of a GAP printed \"unreadable\".\n- States: empty (blank cell), invalid (the cell's reason), stale (no item of the code has the row's kind, name and file), missing (an item of the owner has no row, line 1 of the file). A stale row is reported once, as stale. A row matches its item by kind, name and file; a moved line alone is no finding.\n- With an owner that has no coverage file: one missing finding per item, whose reason names \"hscaffold spec retro skeleton --owner <owner>\"; no item, no finding.\n- With summary, one line per owner replaces the findings: \"<owner>\\t<covered> covered\\t<empty> empty\\t<invalid> invalid\\t<missing> missing\\t<stale> stale\"; the exit code is the same.\n\nSpecCoverageFinding (hscaffold.model.module.spec.coverage.finding.finding): file: str, line: int, state: SpecCoverageState, kind: CodeItemKind, item: str, reason: str. SpecCoverageState (hscaffold.model.module.spec.coverage.enums): COVERED, EMPTY, INVALID, MISSING, STALE.\nDefault coverage folder: docs/harness/retro-specs/coverage.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests: a page drawn from the code",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/coverage/drawing/test_drawing.py"
    ],
    "brief": "Write the tests of the creation of a page drawn from the code.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 5 and 6, postconditions, criterion 6), docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md (UC-F4-02). Rules: AGENT.md, its first section and \"Tests\".\n\nUse `tests.module.spec.check.helpers.CheckProject(tmp_path)` (owner F4, with its business-rules and use-cases folders), changing it nowhere, and `TerminalConsole(probe=TtyProbe(interactive=False))` of `tests.module.lifecycle.tty`.\n\nDo: the status line of the page; every section of the kind's template present once and in order; a fact with no source ends with `(Proposed)`; a fact with an existing source ends with its ID and not with `(Proposed)`; a section with no fact keeps its template body; a Mermaid block of a section is kept; a page without facts; the same kind, owner and title twice gives one page; each refusal of the facts file (missing, not JSON, not a list, unknown key, unknown section, unknown source) raises SESpecFactsInvalid and leaves the project byte for byte unchanged.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.drawing.drawing\n- class SpecPageDrawing(SpecFlow):\n  - STATUS: ClassVar[str] = \"🔄 drawn from the code\"; PROPOSED: ClassVar[str] = \"(Proposed)\"\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str] = None) -> ExitCode: prints \"<ID> <path>\" and returns ExitCode.SUCCESS. facts is the path of a JSON file, relative to the project root or absolute.\n- Facts file: a JSON list of objects {\"section\": \"Statement\", \"text\": \"...\", \"source\": \"BR-F4-01\"}, source optional, read as DrawnFact.\n- The facts are validated before anything is written. SESpecFactsInvalid (exit 2) for a file that cannot be read, is no such list, names a section the kind's template has not, or a source no page holds.\n- The page is created through SpecPageCreation, whose refusals (SESpecKindUnknown, SESpecOwnerInvalid, SESpecOwnerFolderMissing) are unchanged. Its status line becomes \"**Status:** 🔄 drawn from the code\".\n- In each section the facts name, the template's guidance is replaced by one line per fact, in the order of the file: \"- <text> (Proposed)\" without a source, \"- <text> (<ID>)\" with one. A text that already ends with \"(Proposed)\" is not marked twice. A Mermaid block of the section is kept, the facts after it. Other sections keep the template's body, and the order of the sections never changes.\n- When the owner already has a page of this kind with this title, nothing is written and its ID and path are printed.\n\nDrawnFact (hscaffold.model.module.spec.drawing.fact.fact): section: str, text: str, source: Optional[str] = None. Error: SESpecFactsInvalid in hscaffold.module.spec.exception.",
    "done_when": "`uv run ruff check tests/module/spec/coverage/drawing` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.module.spec.coverage.drawing.drawing\n- class SpecPageDrawing(SpecFlow):\n  - STATUS: ClassVar[str] = \"🔄 drawn from the code\"; PROPOSED: ClassVar[str] = \"(Proposed)\"\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str] = None) -> ExitCode: prints \"<ID> <path>\" and returns ExitCode.SUCCESS. facts is the path of a JSON file, relative to the project root or absolute.\n- Facts file: a JSON list of objects {\"section\": \"Statement\", \"text\": \"...\", \"source\": \"BR-F4-01\"}, source optional, read as DrawnFact.\n- The facts are validated before anything is written. SESpecFactsInvalid (exit 2) for a file that cannot be read, is no such list, names a section the kind's template has not, or a source no page holds.\n- The page is created through SpecPageCreation, whose refusals (SESpecKindUnknown, SESpecOwnerInvalid, SESpecOwnerFolderMissing) are unchanged. Its status line becomes \"**Status:** 🔄 drawn from the code\".\n- In each section the facts name, the template's guidance is replaced by one line per fact, in the order of the file: \"- <text> (Proposed)\" without a source, \"- <text> (<ID>)\" with one. A text that already ends with \"(Proposed)\" is not marked twice. A Mermaid block of the section is kept, the facts after it. Other sections keep the template's body, and the order of the sections never changes.\n- When the owner already has a page of this kind with this title, nothing is written and its ID and path are printed.\n\nDrawnFact (hscaffold.model.module.spec.drawing.fact.fact): section: str, text: str, source: Optional[str] = None. Error: SESpecFactsInvalid in hscaffold.module.spec.exception.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests: the findings page of a retro-spec run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/coverage/finding/test_finding.py",
      "tests/module/spec/coverage/finding/test_refusal.py"
    ],
    "brief": "Write the tests of the collection of the agents' findings.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, every flow and criterion), docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04). Rules: AGENT.md, its first section and \"Tests\".\n\nUse `tests.module.spec.check.helpers.CheckProject(tmp_path)`, changing it nowhere, and `TerminalConsole(probe=TtyProbe(interactive=False))` of `tests.module.lifecycle.tty`. Always pass a date.\n\nDo:\n- test_finding.py: one writer report with two probable bugs and one open question gives the three lines under the owner, each with its source; two journals of the day in one page, a repeated line once; a second run merges into the page of the day and changes nothing when nothing is new; an absent list reads `not reported`, an empty one `None.`; `out`; the path and the counts printed; `hscaffold spec check` (SpecCheck of `CheckProject.run()`) still passes with the page written; only \"\\n\" line breaks.\n- test_refusal.py: a journal that is missing, not JSON, or no retro-spec run is named and skipped; none left raises SESpecJournalMissing and writes no page; a bad date raises SESpecDateInvalid; a page that cannot be written (a folder at its path) prints the reason and the findings and returns FAILURE; the journals are untouched.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.finding.finding\n- class SpecRetroFindings(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, journals: List[str], date: Optional[str] = None, out: Optional[str] = None) -> ExitCode: journals are paths relative to the project root or absolute; date is YYYY-MM-DD, today when None; out is a page relative to the project root, <specs.retro.folder>/runs/<date>.md when None.\n- Journal: a JSON object whose key \"reports\" is a non-empty list of objects read as RetroReport; other keys of the journal are ignored. A journal that cannot be read, or with no valid \"reports\", is printed as \"Skipped <journal>: <reason>\". When none remains: SESpecJournalMissing (exit 2). A bad date: SESpecDateInvalid (exit 2). An out outside the project: SESpecFolderInvalid (exit 2).\n- Page:\n  # Findings of the retro-spec run of <date>\n  ## <owner>, the owners sorted\n  ### Probable bugs, ### Unsourced facts, ### Open questions, ### Remaining, ### Harness problems, in this order\n  one line per note: \"- <text> (source: <source>, journal: <journal file name>)\"\n  A list no report of the owner gives reads \"not reported\"; a list given empty reads \"None.\". A blank line separates the blocks.\n- The same owner, list, text and source are one line, with the first journal. A page that exists is merged: its lines stay, the new ones are added after them.\n- Prints \"<page>\" then per owner \"<owner>\\t<n> probable bugs\\t<n> unsourced facts\\t<n> open questions\\t<n> remaining\\t<n> harness problems\"; returns ExitCode.SUCCESS. When the page cannot be written, prints the reason then the page's text and returns ExitCode.FAILURE.\n\nRetroReport (hscaffold.model.module.spec.retro.report.report): keys owner, role (writer or reviewer), and the optional lists probable-bugs, unsourced-facts, open-questions, remaining, harness-problems of RetroNote {source, text}; an absent list is None. Errors SESpecJournalMissing, SESpecDateInvalid, SESpecFolderInvalid in hscaffold.module.spec.exception.",
    "done_when": "`uv run ruff check tests/module/spec/coverage/finding` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.module.spec.coverage.finding.finding\n- class SpecRetroFindings(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, journals: List[str], date: Optional[str] = None, out: Optional[str] = None) -> ExitCode: journals are paths relative to the project root or absolute; date is YYYY-MM-DD, today when None; out is a page relative to the project root, <specs.retro.folder>/runs/<date>.md when None.\n- Journal: a JSON object whose key \"reports\" is a non-empty list of objects read as RetroReport; other keys of the journal are ignored. A journal that cannot be read, or with no valid \"reports\", is printed as \"Skipped <journal>: <reason>\". When none remains: SESpecJournalMissing (exit 2). A bad date: SESpecDateInvalid (exit 2). An out outside the project: SESpecFolderInvalid (exit 2).\n- Page:\n  # Findings of the retro-spec run of <date>\n  ## <owner>, the owners sorted\n  ### Probable bugs, ### Unsourced facts, ### Open questions, ### Remaining, ### Harness problems, in this order\n  one line per note: \"- <text> (source: <source>, journal: <journal file name>)\"\n  A list no report of the owner gives reads \"not reported\"; a list given empty reads \"None.\". A blank line separates the blocks.\n- The same owner, list, text and source are one line, with the first journal. A page that exists is merged: its lines stay, the new ones are added after them.\n- Prints \"<page>\" then per owner \"<owner>\\t<n> probable bugs\\t<n> unsourced facts\\t<n> open questions\\t<n> remaining\\t<n> harness problems\"; returns ExitCode.SUCCESS. When the page cannot be written, prints the reason then the page's text and returns ExitCode.FAILURE.\n\nRetroReport (hscaffold.model.module.spec.retro.report.report): keys owner, role (writer or reviewer), and the optional lists probable-bugs, unsourced-facts, open-questions, remaining, harness-problems of RetroNote {source, text}; an absent list is None. Errors SESpecJournalMissing, SESpecDateInvalid, SESpecFolderInvalid in hscaffold.module.spec.exception.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests: the gate and its Git base",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/gate/test_gate.py",
      "tests/module/spec/gate/test_skip.py",
      "tests/module/spec/gate/base/test_base.py"
    ],
    "brief": "Write the tests of the gate on real Git repositories in `tmp_path`.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, every flow and criterion), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03). Rules: AGENT.md, its first section and \"Tests\" (a coroutine runs through `asyncio.run`, no mock).\n\nUse `tests.module.spec.check.helpers.CheckProject(tmp_path)`, changing it nowhere, and `TerminalConsole(probe=TtyProbe(interactive=False))` of `tests.module.lifecycle.tty`. Make the repository with the existing `GitProcess` of hscaffold.core.git.process.process (init with a branch name, a local user name and address, add, commit).\n\nDo:\n- test_gate.py: an added route with no ID and no row exits 1 with kind, name, file and line; a route citing an existing ID, or with a valid row in its owner's coverage file, exits 0 and prints nothing; a cited ID no page holds, and an invalid cell, exit 1 with the reason; a legacy route left alone in a changed file exits 0; a new untracked file; a moved file judged in its new place; a committed change on a branch; commits added to the base after the branch started are no finding; files named.\n- test_skip.py: a file no pack scans is named and changes no exit code; a Markdown page and test code are silent; a file that no longer parses exits 1; a deleted file is skipped; `specs.retro.gate: false` exits 0.\n- base/test_base.py: an unknown reference, a folder that is no repository and a repository with no commit raise SESpecBaseUnreadable naming the base; `text` gives None for a file absent at the base; file names with spaces and accents.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.gate.base.base\n- class SpecGateBase: __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n  - async resolve(self, reference: str) -> str: the commit where HEAD left the reference (its merge base); raises SESpecBaseUnreadable (exit 2), whose message names the reference.\n  - async changed(self, commit: str) -> List[str]: the files of the project changed since the commit, committed, staged, unstaged and untracked, relative to the root with \"/\", sorted; deleted files left out, a moved file under its new name.\n  - async text(self, commit: str, file: str) -> Optional[str]: the file at the commit, None when it is not there; raises SESpecBaseUnreadable when Git fails.\n\nModule hscaffold.module.spec.gate.gate\n- class SpecGate(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, base: Optional[SpecGateBase] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - async gate(self, reference: Optional[str] = None, files: Optional[List[str]] = None) -> ExitCode. reference None means origin/<git.development-branch>, or the local <git.development-branch> when git.host is plain. files None or empty means the changed files; files named are relative to the project root.\n- An item is added when the file at the base defines no item of the same kind and name; every item is added when the file is not at the base or cannot be parsed there. Only route, job, event, state and screen items are judged.\n- An added item is specified when an ID it cites has a page, or when the row of its kind, name and file in its owner's coverage file has a valid cell.\n- Output, one line each, sorted by file then line: \"FAIL  <file>  line <n>  <kind> <name>: <reason>\" for an added item that is not specified; \"FAIL  <file>  line <n>  unreadable <file>: the file cannot be parsed.\" for a changed file that cannot be parsed; \"SKIP  <file>  no scanner for this file\" for a file no pack scans, which never changes the exit code. Markdown files, the specifications folder, skipped folders and test code print nothing.\n- ExitCode.FAILURE with a FAIL line, else ExitCode.SUCCESS. specs.retro.gate false: prints nothing, ExitCode.SUCCESS.\nError: SESpecBaseUnreadable in hscaffold.module.spec.exception.",
    "done_when": "`uv run ruff check tests/module/spec/gate` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.module.spec.gate.base.base\n- class SpecGateBase: __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n  - async resolve(self, reference: str) -> str: the commit where HEAD left the reference (its merge base); raises SESpecBaseUnreadable (exit 2), whose message names the reference.\n  - async changed(self, commit: str) -> List[str]: the files of the project changed since the commit, committed, staged, unstaged and untracked, relative to the root with \"/\", sorted; deleted files left out, a moved file under its new name.\n  - async text(self, commit: str, file: str) -> Optional[str]: the file at the commit, None when it is not there; raises SESpecBaseUnreadable when Git fails.\n\nModule hscaffold.module.spec.gate.gate\n- class SpecGate(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, base: Optional[SpecGateBase] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - async gate(self, reference: Optional[str] = None, files: Optional[List[str]] = None) -> ExitCode. reference None means origin/<git.development-branch>, or the local <git.development-branch> when git.host is plain. files None or empty means the changed files; files named are relative to the project root.\n- An item is added when the file at the base defines no item of the same kind and name; every item is added when the file is not at the base or cannot be parsed there. Only route, job, event, state and screen items are judged.\n- An added item is specified when an ID it cites has a page, or when the row of its kind, name and file in its owner's coverage file has a valid cell.\n- Output, one line each, sorted by file then line: \"FAIL  <file>  line <n>  <kind> <name>: <reason>\" for an added item that is not specified; \"FAIL  <file>  line <n>  unreadable <file>: the file cannot be parsed.\" for a changed file that cannot be parsed; \"SKIP  <file>  no scanner for this file\" for a file no pack scans, which never changes the exit code. Markdown files, the specifications folder, skipped folders and test code print nothing.\n- ExitCode.FAILURE with a FAIL line, else ExitCode.SUCCESS. specs.retro.gate false: prints nothing, ExitCode.SUCCESS.\nError: SESpecBaseUnreadable in hscaffold.module.spec.exception.",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Tests: the hscaffold spec retro command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/test_retro.py",
      "tests/command/spec/test_spec.py"
    ],
    "brief": "Write the tests of the command group `hscaffold spec retro`, through the real application.\n\nSpecifications: docs/specs/03-technical/repository-layout.md (one Typer command class per command, holding no logic), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07), \"Commands and configuration\" of each. Rules: AGENT.md, its first section and \"Tests\".\n\nFollow the guarded run of the existing tests/command/spec/test_check.py (`HscaffoldCommand().application()` run through `ErrorReport().guard`) and `tests.module.spec.check.helpers.CheckProject`, changing neither.\n\nDo:\n- test_retro.py: `inventory` lists a route of a source file on stdout, `--json` prints valid JSON; `skeleton --owner F4` then `check --owner F4` exits 1 on the empty cell, and 0 with empty stdout once it is filled; `new br --owner F4 --title \"...\"` creates a page; `gate --base <unknown>` exits 2 and names the base; `findings <journal> --date 2026-01-02` writes the page; an unknown owner exits 2; `skeleton` with no owner exits 2.\n- test_spec.py: the `spec` group holds one sub-group, `retro`, with the six sub-commands in order; keep the existing assertions on `init`, `new` and `check`.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.spec.retro\n- class RetroCommand(LifecycleCommand): NAME: ClassVar[str] = \"retro\"; HELP and one <NAME>_HELP ClassVar per sub-command and option\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: the bound check method\n  - register(self, app: typer.Typer) -> None: adds the group retro with inventory, skeleton, new, check, gate, findings, in this order\n  - inventory(ctx, owner: Optional[str] --owner, as_json: bool --json, folder: Optional[str] --folder) calls SpecInventory(roots, folder).inventory(owner, as_json)\n  - skeleton(ctx, owner: str --owner, required, folder --folder) calls SpecCoverage(roots, folder).skeleton(owner)\n  - new(ctx, kind: str argument, title: str --title, required, owner: Optional[str] --owner, facts: Optional[str] --facts, folder --folder) calls SpecPageDrawing(roots, folder).new(kind, owner, title, facts)\n  - check(ctx, owner: Optional[str] --owner, summary: bool --summary, folder --folder) calls SpecCoverage(roots, folder).check(owner, summary)\n  - gate(ctx, files: Optional[List[str]] argument, base: Optional[str] --base, folder --folder) calls asyncio.run(SpecGate(roots, folder).gate(base, files))\n  - findings(ctx, journals: List[str] argument, required, date: Optional[str] --date, out: Optional[str] --out, folder --folder) calls SpecRetroFindings(roots, folder).findings(journals, date, out)\n  Each sub-command ends with self._leave(ctx, code). Exit codes: 0 success, 1 findings, 2 usage or a check that could not run.\n\nModule hscaffold.command.spec.spec\n- class SpecCommand: register(app) also registers RetroCommand() on the spec group; registered_commands stays init, new, check.",
    "done_when": "`uv run ruff check tests/command/spec` and `uv run pytest tests/convention -n 2` pass, and the new tests fail only because the code of the interface does not exist yet.",
    "interface": "Module hscaffold.command.spec.retro\n- class RetroCommand(LifecycleCommand): NAME: ClassVar[str] = \"retro\"; HELP and one <NAME>_HELP ClassVar per sub-command and option\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: the bound check method\n  - register(self, app: typer.Typer) -> None: adds the group retro with inventory, skeleton, new, check, gate, findings, in this order\n  - inventory(ctx, owner: Optional[str] --owner, as_json: bool --json, folder: Optional[str] --folder) calls SpecInventory(roots, folder).inventory(owner, as_json)\n  - skeleton(ctx, owner: str --owner, required, folder --folder) calls SpecCoverage(roots, folder).skeleton(owner)\n  - new(ctx, kind: str argument, title: str --title, required, owner: Optional[str] --owner, facts: Optional[str] --facts, folder --folder) calls SpecPageDrawing(roots, folder).new(kind, owner, title, facts)\n  - check(ctx, owner: Optional[str] --owner, summary: bool --summary, folder --folder) calls SpecCoverage(roots, folder).check(owner, summary)\n  - gate(ctx, files: Optional[List[str]] argument, base: Optional[str] --base, folder --folder) calls asyncio.run(SpecGate(roots, folder).gate(base, files))\n  - findings(ctx, journals: List[str] argument, required, date: Optional[str] --date, out: Optional[str] --out, folder --folder) calls SpecRetroFindings(roots, folder).findings(journals, date, out)\n  Each sub-command ends with self._leave(ctx, code). Exit codes: 0 success, 1 findings, 2 usage or a check that could not run.\n\nModule hscaffold.command.spec.spec\n- class SpecCommand: register(app) also registers RetroCommand() on the spec group; registered_commands stays init, new, check.",
    "wave": 1
  },
  {
    "id": "K15",
    "title": "Code item kinds, last line and the base scanner of a pack",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/pack/enums.py",
      "src/hscaffold/model/extension/pack/code/item/item.py",
      "src/hscaffold/model/extension/pack/code/item/exception/__init__.py",
      "src/hscaffold/model/extension/pack/code/item/exception/code_item_exceptions.py",
      "src/hscaffold/extension/pack/scanner.py",
      "src/hscaffold/extension/pack/pack.py"
    ],
    "brief": "Add the code item kinds of the retro-specs, the last line of an item, and the base scanner every language pack has.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 2, flows 2a and 2b), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03). Rules: AGENT.md, its first section, \"Pydantic models\", \"Docstrings and comments\", \"Exceptions\".\n\nDo: implement the interface. Keep `scan` abstract, leave `OPERATIONS` and the interface version as they are, and change neither src/hscaffold/extension/pack/python/python.py nor src/hscaffold/extension/pack/typescript/typescript.py: both call `super().__init__()`, so they get the base scanner. The scanner stays a file beside pack.py: a new folder in src/hscaffold/extension/pack/ would be read as a language pack.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.enums\n- class CodeItemKind(StrEnum), @unique, members sorted: CLASS=\"class\", EVENT=\"event\", FUNCTION=\"function\", GAP=\"gap\", JOB=\"job\", ROUTE=\"route\", SCREEN=\"screen\", STATE=\"state\". CostClass is unchanged.\n\nModule hscaffold.model.extension.pack.code.item.item\n- class CodeItem(BaseModel), extra=\"forbid\", frozen=True: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int (all unchanged); new field last_line: Optional[int] = None, the last line of the item, None when the scanner does not know it. An int that is no bool, >= LINE_MIN and >= line, else SECodeItemInvalidLastLine.\n\nPackage hscaffold.model.extension.pack.code.item.exception\n- exports SEInvalidCodeItemException, SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLastLine (new), SECodeItemInvalidLine, SECodeItemInvalidName. The message of SECodeItemInvalidKind names the eight kinds.\n\nModule hscaffold.extension.pack.scanner\n- class CodeItemScanner: the scanner of a pack that scans nothing, and the base of every pack's scanner.\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = ()\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: returns [] here; never raises.\n\nModule hscaffold.extension.pack.pack\n- class LanguagePack(ABC): __init__(self, logger: Optional[Logger] = None) -> None also sets self.scanner: CodeItemScanner = CodeItemScanner().\n  - new concrete method scanned_kinds(self) -> List[CodeItemKind]: list(self.scanner.KINDS). It is optional, so it is not in OPERATIONS.\n  - scan(self, path: str, source: str) -> List[CodeItem] stays abstract.",
    "done_when": "`uv run pytest tests/model/extension/pack tests/extension/pack/test_pack.py tests/extension/pack/test_scanner.py tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.model.extension.pack.enums\n- class CodeItemKind(StrEnum), @unique, members sorted: CLASS=\"class\", EVENT=\"event\", FUNCTION=\"function\", GAP=\"gap\", JOB=\"job\", ROUTE=\"route\", SCREEN=\"screen\", STATE=\"state\". CostClass is unchanged.\n\nModule hscaffold.model.extension.pack.code.item.item\n- class CodeItem(BaseModel), extra=\"forbid\", frozen=True: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int (all unchanged); new field last_line: Optional[int] = None, the last line of the item, None when the scanner does not know it. An int that is no bool, >= LINE_MIN and >= line, else SECodeItemInvalidLastLine.\n\nPackage hscaffold.model.extension.pack.code.item.exception\n- exports SEInvalidCodeItemException, SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLastLine (new), SECodeItemInvalidLine, SECodeItemInvalidName. The message of SECodeItemInvalidKind names the eight kinds.\n\nModule hscaffold.extension.pack.scanner\n- class CodeItemScanner: the scanner of a pack that scans nothing, and the base of every pack's scanner.\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = ()\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: returns [] here; never raises.\n\nModule hscaffold.extension.pack.pack\n- class LanguagePack(ABC): __init__(self, logger: Optional[Logger] = None) -> None also sets self.scanner: CodeItemScanner = CodeItemScanner().\n  - new concrete method scanned_kinds(self) -> List[CodeItemKind]: list(self.scanner.KINDS). It is optional, so it is not in OPERATIONS.\n  - scan(self, path: str, source: str) -> List[CodeItem] stays abstract.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "The specs section of harness.yaml",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/core/config/spec/__init__.py",
      "src/hscaffold/model/core/config/spec/config.py",
      "src/hscaffold/model/core/config/spec/exception/__init__.py",
      "src/hscaffold/model/core/config/spec/exception/specs_config_exceptions.py",
      "src/hscaffold/model/core/config/spec/retro/__init__.py",
      "src/hscaffold/model/core/config/spec/retro/config.py",
      "src/hscaffold/model/core/config/spec/retro/exception/__init__.py",
      "src/hscaffold/model/core/config/spec/retro/exception/specs_retro_config_exceptions.py",
      "src/hscaffold/model/core/config/harness/config/config.py"
    ],
    "brief": "Add the optional `specs` section of `harness.yaml`, with the owners of the code folders and the retro-spec settings.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, \"Commands and configuration\") and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, `specs.retro.gate`). Rules: AGENT.md, its first section, \"Pydantic models\" and \"Exceptions\".\n\nDo: implement the interface, modelled on src/hscaffold/model/core/config/rule/config.py and its nested hook section, whose safe relative path pattern you follow. `specs` is optional and last in `HarnessConfig`, so that a project without the key reads and writes the same file as today. Do not touch src/hscaffold/conf/: another ticket holds it.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.spec.retro.config\n- class SpecsRetroConfig(HarnessSection): SECTION: ClassVar[str] = \"specs.retro\"; folder: str = \"docs/harness/retro-specs\" (safe path relative to the project root, \"/\" separators, no trailing \"/\"); gate: bool = True. None becomes the default.\nPackage hscaffold.model.core.config.spec.retro.exception (file specs_retro_config_exceptions.py)\n- SEInvalidSpecsRetroConfigException (base), SESpecsRetroConfigInvalidFolder, SESpecsRetroConfigInvalidGate.\n\nModule hscaffold.model.core.config.spec.config\n- class SpecsConfig(HarnessSection): SECTION: ClassVar[str] = \"specs\"; OWNER_PATTERN: ClassVar[re.Pattern[str]] = ^(F[1-9][0-9]*|T[0-9]{2})$; owners: Dict[str, str] = {} (a code folder relative to the project root to its owner, folders normalised to \"/\" separators without a trailing \"/\"); retro: SpecsRetroConfig = SpecsRetroConfig(). None becomes the default.\nPackage hscaffold.model.core.config.spec.exception (file specs_config_exceptions.py)\n- SEInvalidSpecsConfigException (base), SESpecsConfigInvalidOwners, SESpecsConfigInvalidRetro.\n\nModule hscaffold.model.core.config.harness.config.config\n- class HarnessConfig: new last field specs: Optional[SpecsConfig] = None, after rules.",
    "done_when": "`uv run pytest tests/model/core/config tests/core/config tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.model.core.config.spec.retro.config\n- class SpecsRetroConfig(HarnessSection): SECTION: ClassVar[str] = \"specs.retro\"; folder: str = \"docs/harness/retro-specs\" (safe path relative to the project root, \"/\" separators, no trailing \"/\"); gate: bool = True. None becomes the default.\nPackage hscaffold.model.core.config.spec.retro.exception (file specs_retro_config_exceptions.py)\n- SEInvalidSpecsRetroConfigException (base), SESpecsRetroConfigInvalidFolder, SESpecsRetroConfigInvalidGate.\n\nModule hscaffold.model.core.config.spec.config\n- class SpecsConfig(HarnessSection): SECTION: ClassVar[str] = \"specs\"; OWNER_PATTERN: ClassVar[re.Pattern[str]] = ^(F[1-9][0-9]*|T[0-9]{2})$; owners: Dict[str, str] = {} (a code folder relative to the project root to its owner, folders normalised to \"/\" separators without a trailing \"/\"); retro: SpecsRetroConfig = SpecsRetroConfig(). None becomes the default.\nPackage hscaffold.model.core.config.spec.exception (file specs_config_exceptions.py)\n- SEInvalidSpecsConfigException (base), SESpecsConfigInvalidOwners, SESpecsConfigInvalidRetro.\n\nModule hscaffold.model.core.config.harness.config.config\n- class HarnessConfig: new last field specs: Optional[SpecsConfig] = None, after rules.",
    "wave": 2
  },
  {
    "id": "K18",
    "title": "The models of an agent report and of a drawn fact",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/model/module/spec/retro/__init__.py",
      "src/hscaffold/model/module/spec/retro/note/__init__.py",
      "src/hscaffold/model/module/spec/retro/note/note.py",
      "src/hscaffold/model/module/spec/retro/note/exception/__init__.py",
      "src/hscaffold/model/module/spec/retro/note/exception/retro_note_exceptions.py",
      "src/hscaffold/model/module/spec/retro/report/__init__.py",
      "src/hscaffold/model/module/spec/retro/report/enums.py",
      "src/hscaffold/model/module/spec/retro/report/report.py",
      "src/hscaffold/model/module/spec/retro/report/exception/__init__.py",
      "src/hscaffold/model/module/spec/retro/report/exception/retro_report_exceptions.py",
      "src/hscaffold/model/module/spec/drawing/__init__.py",
      "src/hscaffold/model/module/spec/drawing/fact/__init__.py",
      "src/hscaffold/model/module/spec/drawing/fact/fact.py",
      "src/hscaffold/model/module/spec/drawing/fact/exception/__init__.py",
      "src/hscaffold/model/module/spec/drawing/fact/exception/drawn_fact_exceptions.py"
    ],
    "brief": "Create the models that hold what a retro-spec agent reports and a fact drawn from the code.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, main flow 3 and 4, flow 2b) and docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04). Rules: AGENT.md, its first section (models never log), \"Pydantic models\" and \"Exceptions\".\n\nDo: implement the interface. An absent list stays None: the findings page writes it as not reported.\n\nInterface (the tests and the code meet on it): All models: BaseModel, extra=\"forbid\", frozen=True, validators mode=\"before\", texts stripped and refused when empty.\n\nModule hscaffold.model.module.spec.retro.note.note\n- class RetroNote: source: str (the item or the page concerned); text: str (one line, line breaks folded to one space).\nPackage hscaffold.model.module.spec.retro.note.exception (file retro_note_exceptions.py)\n- SEInvalidRetroNoteException (base), SERetroNoteInvalidSource, SERetroNoteInvalidText.\n\nModule hscaffold.model.module.spec.retro.report.enums\n- class RetroRole(StrEnum), @unique: REVIEWER=\"reviewer\", WRITER=\"writer\".\nModule hscaffold.model.module.spec.retro.report.report\n- class RetroReport, kebab-case aliases, populate_by_name=True: owner: str (F<n>, T<nn> or unowned); role: RetroRole; probable_bugs, unsourced_facts, open_questions, remaining, harness_problems: each Optional[List[RetroNote]] = None, None meaning not reported (keys probable-bugs, unsourced-facts, open-questions, remaining, harness-problems).\nPackage hscaffold.model.module.spec.retro.report.exception (file retro_report_exceptions.py)\n- SEInvalidRetroReportException (base), SERetroReportInvalidNotes (shared by the five lists), SERetroReportInvalidOwner, SERetroReportInvalidRole.\n\nModule hscaffold.model.module.spec.drawing.fact.fact\n- class DrawnFact: section: str (the title of a section of the template, without \"## \"); text: str (one line, line breaks folded to one space); source: Optional[str] = None (the specification or decision ID that states the fact).\nPackage hscaffold.model.module.spec.drawing.fact.exception (file drawn_fact_exceptions.py)\n- SEInvalidDrawnFactException (base), SEDrawnFactInvalidSection, SEDrawnFactInvalidSource, SEDrawnFactInvalidText.",
    "done_when": "`uv run pytest tests/model/module/spec/retro tests/model/module/spec/drawing tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "All models: BaseModel, extra=\"forbid\", frozen=True, validators mode=\"before\", texts stripped and refused when empty.\n\nModule hscaffold.model.module.spec.retro.note.note\n- class RetroNote: source: str (the item or the page concerned); text: str (one line, line breaks folded to one space).\nPackage hscaffold.model.module.spec.retro.note.exception (file retro_note_exceptions.py)\n- SEInvalidRetroNoteException (base), SERetroNoteInvalidSource, SERetroNoteInvalidText.\n\nModule hscaffold.model.module.spec.retro.report.enums\n- class RetroRole(StrEnum), @unique: REVIEWER=\"reviewer\", WRITER=\"writer\".\nModule hscaffold.model.module.spec.retro.report.report\n- class RetroReport, kebab-case aliases, populate_by_name=True: owner: str (F<n>, T<nn> or unowned); role: RetroRole; probable_bugs, unsourced_facts, open_questions, remaining, harness_problems: each Optional[List[RetroNote]] = None, None meaning not reported (keys probable-bugs, unsourced-facts, open-questions, remaining, harness-problems).\nPackage hscaffold.model.module.spec.retro.report.exception (file retro_report_exceptions.py)\n- SEInvalidRetroReportException (base), SERetroReportInvalidNotes (shared by the five lists), SERetroReportInvalidOwner, SERetroReportInvalidRole.\n\nModule hscaffold.model.module.spec.drawing.fact.fact\n- class DrawnFact: section: str (the title of a section of the template, without \"## \"); text: str (one line, line breaks folded to one space); source: Optional[str] = None (the specification or decision ID that states the fact).\nPackage hscaffold.model.module.spec.drawing.fact.exception (file drawn_fact_exceptions.py)\n- SEInvalidDrawnFactException (base), SEDrawnFactInvalidSection, SEDrawnFactInvalidSource, SEDrawnFactInvalidText.",
    "wave": 2
  },
  {
    "id": "K19",
    "title": "The errors of the retro-specs",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/spec/exception/__init__.py",
      "src/hscaffold/module/spec/exception/spec_errors.py"
    ],
    "brief": "Add the five errors of the retro-specs to the error family of the specifications module.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, error flow 2a) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, error flow 2a). Rules: AGENT.md, \"Exceptions\".\n\nDo: add them to spec_errors.py, sorted by name after the base, written like their neighbours, and to the sorted `__all__` of the package.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.spec.exception (file spec_errors.py), each a subclass of SESpecError built as SEx(cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2):\n- SESpecBaseUnreadable: the Git base of the gate cannot be read.\n- SESpecCoverageUnreadable: a coverage file is not UTF-8, or its table cannot be parsed.\n- SESpecDateInvalid: the date of the findings page is not a YYYY-MM-DD date.\n- SESpecFactsInvalid: the facts file of a drawn page cannot be read or is refused.\n- SESpecJournalMissing: no readable journal of a retro-spec run remains.\nThe existing SESpecOwnerFolderMissing (ExitCode.USAGE) is reused for an unknown owner.",
    "done_when": "`uv run pytest tests/module/spec/exception tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Package hscaffold.module.spec.exception (file spec_errors.py), each a subclass of SESpecError built as SEx(cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2):\n- SESpecBaseUnreadable: the Git base of the gate cannot be read.\n- SESpecCoverageUnreadable: a coverage file is not UTF-8, or its table cannot be parsed.\n- SESpecDateInvalid: the date of the findings page is not a YYYY-MM-DD date.\n- SESpecFactsInvalid: the facts file of a drawn page cannot be read or is refused.\n- SESpecJournalMissing: no readable journal of a retro-spec run remains.\nThe existing SESpecOwnerFolderMissing (ExitCode.USAGE) is reused for an unknown owner.",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "The models of the inventory and of the coverage",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K15"
    ],
    "files": [
      "src/hscaffold/model/module/spec/inventory/__init__.py",
      "src/hscaffold/model/module/spec/inventory/item/__init__.py",
      "src/hscaffold/model/module/spec/inventory/item/item.py",
      "src/hscaffold/model/module/spec/inventory/item/exception/__init__.py",
      "src/hscaffold/model/module/spec/inventory/item/exception/spec_inventory_item_exceptions.py",
      "src/hscaffold/model/module/spec/coverage/__init__.py",
      "src/hscaffold/model/module/spec/coverage/enums.py",
      "src/hscaffold/model/module/spec/coverage/row/__init__.py",
      "src/hscaffold/model/module/spec/coverage/row/row.py",
      "src/hscaffold/model/module/spec/coverage/row/exception/__init__.py",
      "src/hscaffold/model/module/spec/coverage/row/exception/spec_coverage_row_exceptions.py",
      "src/hscaffold/model/module/spec/coverage/finding/__init__.py",
      "src/hscaffold/model/module/spec/coverage/finding/finding.py",
      "src/hscaffold/model/module/spec/coverage/finding/exception/__init__.py",
      "src/hscaffold/model/module/spec/coverage/finding/exception/spec_coverage_finding_exceptions.py"
    ],
    "brief": "Create the models that hold an inventoried item, a coverage row and a coverage finding.\n\nSpecifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05). Rules: AGENT.md, its first section (models import only hscaffold.model and hscaffold.core.exception, and never log), \"Pydantic models\" and \"Exceptions\".\n\nDo: implement the interface, modelled on src/hscaffold/model/module/spec/check/finding/finding.py and its exception folder. Validators that share a rule share one method.\n\nInterface (the tests and the code meet on it): All models: BaseModel, extra=\"forbid\", frozen=True, validators mode=\"before\". Texts are stripped and refused when empty unless said otherwise. A line is an int >= 1, never a bool. A file is a relative path with \"/\" separators.\n\nModule hscaffold.model.module.spec.inventory.item.item\n- class SpecInventoryItem: UNOWNED: ClassVar[str] = \"unowned\"; LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int; citations: List[str] = []; owner: str = \"unowned\" (F<n>, T<nn> or unowned); pack: str.\nPackage hscaffold.model.module.spec.inventory.item.exception (file spec_inventory_item_exceptions.py)\n- SEInvalidSpecInventoryItemException (base), SESpecInventoryItemInvalidCitations, ...InvalidFile, ...InvalidKind, ...InvalidLine, ...InvalidName, ...InvalidOwner, ...InvalidPack (each prefixed SESpecInventoryItem).\n\nModule hscaffold.model.module.spec.coverage.enums\n- class SpecCoverageState(StrEnum), @unique: COVERED=\"covered\", EMPTY=\"empty\", INVALID=\"invalid\", MISSING=\"missing\", STALE=\"stale\".\n\nModule hscaffold.model.module.spec.coverage.row.row\n- class SpecCoverageRow: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; item: str; file: str (the source file of the item); evidence_line: int; covered_by: str = \"\" (may be empty); row_line: int (the line of the row in the coverage file).\nPackage hscaffold.model.module.spec.coverage.row.exception (file spec_coverage_row_exceptions.py)\n- SEInvalidSpecCoverageRowException (base), SESpecCoverageRowInvalidCoveredBy, SESpecCoverageRowInvalidEvidenceLine, SESpecCoverageRowInvalidFile, SESpecCoverageRowInvalidItem, SESpecCoverageRowInvalidKind, SESpecCoverageRowInvalidRowLine.\n\nModule hscaffold.model.module.spec.coverage.finding.finding\n- class SpecCoverageFinding: LINE_MIN: ClassVar[int] = 1; file: str (the coverage file); line: int = 1; state: SpecCoverageState; kind: CodeItemKind; item: str; reason: str.\nPackage hscaffold.model.module.spec.coverage.finding.exception (file spec_coverage_finding_exceptions.py)\n- SEInvalidSpecCoverageFindingException (base), SESpecCoverageFindingInvalidFile, SESpecCoverageFindingInvalidItem, SESpecCoverageFindingInvalidKind, SESpecCoverageFindingInvalidLine, SESpecCoverageFindingInvalidReason, SESpecCoverageFindingInvalidState.",
    "done_when": "`uv run pytest tests/model/module/spec/inventory tests/model/module/spec/coverage tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "All models: BaseModel, extra=\"forbid\", frozen=True, validators mode=\"before\". Texts are stripped and refused when empty unless said otherwise. A line is an int >= 1, never a bool. A file is a relative path with \"/\" separators.\n\nModule hscaffold.model.module.spec.inventory.item.item\n- class SpecInventoryItem: UNOWNED: ClassVar[str] = \"unowned\"; LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; name: str; file: str; line: int; citations: List[str] = []; owner: str = \"unowned\" (F<n>, T<nn> or unowned); pack: str.\nPackage hscaffold.model.module.spec.inventory.item.exception (file spec_inventory_item_exceptions.py)\n- SEInvalidSpecInventoryItemException (base), SESpecInventoryItemInvalidCitations, ...InvalidFile, ...InvalidKind, ...InvalidLine, ...InvalidName, ...InvalidOwner, ...InvalidPack (each prefixed SESpecInventoryItem).\n\nModule hscaffold.model.module.spec.coverage.enums\n- class SpecCoverageState(StrEnum), @unique: COVERED=\"covered\", EMPTY=\"empty\", INVALID=\"invalid\", MISSING=\"missing\", STALE=\"stale\".\n\nModule hscaffold.model.module.spec.coverage.row.row\n- class SpecCoverageRow: LINE_MIN: ClassVar[int] = 1; kind: CodeItemKind; item: str; file: str (the source file of the item); evidence_line: int; covered_by: str = \"\" (may be empty); row_line: int (the line of the row in the coverage file).\nPackage hscaffold.model.module.spec.coverage.row.exception (file spec_coverage_row_exceptions.py)\n- SEInvalidSpecCoverageRowException (base), SESpecCoverageRowInvalidCoveredBy, SESpecCoverageRowInvalidEvidenceLine, SESpecCoverageRowInvalidFile, SESpecCoverageRowInvalidItem, SESpecCoverageRowInvalidKind, SESpecCoverageRowInvalidRowLine.\n\nModule hscaffold.model.module.spec.coverage.finding.finding\n- class SpecCoverageFinding: LINE_MIN: ClassVar[int] = 1; file: str (the coverage file); line: int = 1; state: SpecCoverageState; kind: CodeItemKind; item: str; reason: str.\nPackage hscaffold.model.module.spec.coverage.finding.exception (file spec_coverage_finding_exceptions.py)\n- SEInvalidSpecCoverageFindingException (base), SESpecCoverageFindingInvalidFile, SESpecCoverageFindingInvalidItem, SESpecCoverageFindingInvalidKind, SESpecCoverageFindingInvalidLine, SESpecCoverageFindingInvalidReason, SESpecCoverageFindingInvalidState.",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "The Python scanner of routes, jobs, events and states",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K15"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/code/__init__.py",
      "src/hscaffold/extension/pack/python/code/item/__init__.py",
      "src/hscaffold/extension/pack/python/code/item/scanner.py",
      "src/hscaffold/extension/pack/python/python.py",
      "src/hscaffold/extension/pack/typescript/typescript.py"
    ],
    "brief": "Write the Python pack's scanner, on the standard library's `ast`.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, \"Adapters involved\", flow 2c, \"Non-functional notes\": the scanners only read), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/05-non-functional/performance.md (NFR-PERF-03: 10,000 files in under 60 s, so walk each tree once). Rules: AGENT.md, its first section and \"Logging\".\n\nDo: implement `PythonCodeItemScanner`. The decorator, base and class names it recognises are ClassVars of the class.\n\nTHIS TASK OWNS THE TWO PACK FILES (plan change approved by the person on 2026-12-18, after T5.28 merged). Finish the scanner first, then:\n- in src/hscaffold/extension/pack/python/python.py, set `self.scanner = PythonCodeItemScanner()` in `__init__` after `super().__init__()`, return `self.scanner.items_of(path, source)` from `scan`, and update their docstrings; change nothing else there;\n- in src/hscaffold/extension/pack/typescript/typescript.py, change only what mypy needs for `TypeScriptPack` to set its scanner, now that `LanguagePack.scanner` is a `CodeItemScanner` (the wave 3 stop: mypy at its line 109); the scanner itself stays K21's.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.python.code.item.scanner\n- class PythonCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (EVENT, JOB, ROUTE, STATE)\n  - EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".py\",)\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: sorted by line then name, file with \"/\" separators; reads the syntax tree only, runs nothing, never raises.\nWhat it finds (each item sets last_line):\n- ROUTE: a function decorated with <x>.get|post|put|patch|delete|options|head(\"<path>\"), name \"<METHOD> <path>\"; <x>.api_route(\"<path>\", methods=[...]) gives one item per method (GET without methods); <x>.websocket(\"<path>\") gives \"WEBSOCKET <path>\". The path may be the keyword path=. The literal prefix of <x> = APIRouter(prefix=\"...\") in the same module is put before the path. A decorator whose path is no text starting with \"/\" or empty is no route. line is the decorator's, last_line the end of the function.\n- JOB: a function whose decorator's last name is cron, job, periodic_task, scheduled_job, shared_task or task, called or not; name is the function's; line the decorator's, last_line the end of the function.\n- EVENT: a class with a base whose last name ends with \"Event\"; name, line and last_line of the class.\n- STATE: each member assigned in a class whose name ends with State or Status and with a base whose last name is Enum, StrEnum or IntEnum; name \"<Class>.<MEMBER>\", line and last_line of the member.\n- GAP: one item for a source that cannot be parsed, name the file, line the error's line or 1.\n\nModule hscaffold.extension.pack.python.python\n- class PythonPack(LanguagePack): self.scanner is a PythonCodeItemScanner; scan(path, source) returns self.scanner.items_of(path, source); scanned_kinds() returns [EVENT, JOB, ROUTE, STATE].",
    "done_when": "`uv run pytest tests/extension/pack/python/code tests/extension/pack/python/test_other_operations.py tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.extension.pack.python.code.item.scanner\n- class PythonCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (EVENT, JOB, ROUTE, STATE)\n  - EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".py\",)\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: sorted by line then name, file with \"/\" separators; reads the syntax tree only, runs nothing, never raises.\nWhat it finds (each item sets last_line):\n- ROUTE: a function decorated with <x>.get|post|put|patch|delete|options|head(\"<path>\"), name \"<METHOD> <path>\"; <x>.api_route(\"<path>\", methods=[...]) gives one item per method (GET without methods); <x>.websocket(\"<path>\") gives \"WEBSOCKET <path>\". The path may be the keyword path=. The literal prefix of <x> = APIRouter(prefix=\"...\") in the same module is put before the path. A decorator whose path is no text starting with \"/\" or empty is no route. line is the decorator's, last_line the end of the function.\n- JOB: a function whose decorator's last name is cron, job, periodic_task, scheduled_job, shared_task or task, called or not; name is the function's; line the decorator's, last_line the end of the function.\n- EVENT: a class with a base whose last name ends with \"Event\"; name, line and last_line of the class.\n- STATE: each member assigned in a class whose name ends with State or Status and with a base whose last name is Enum, StrEnum or IntEnum; name \"<Class>.<MEMBER>\", line and last_line of the member.\n- GAP: one item for a source that cannot be parsed, name the file, line the error's line or 1.\n\nModule hscaffold.extension.pack.python.python\n- class PythonPack(LanguagePack): self.scanner is a PythonCodeItemScanner; scan(path, source) returns self.scanner.items_of(path, source); scanned_kinds() returns [EVENT, JOB, ROUTE, STATE].",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "The TypeScript scanner of routes and screens",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K15"
    ],
    "files": [
      "src/hscaffold/extension/pack/typescript/code/scanner.py"
    ],
    "brief": "Teach the TypeScript pack's scanner the screens of the router files.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, criterion 2, \"Adapters involved\"), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/05-non-functional/performance.md (NFR-PERF-03). Rules: AGENT.md, its first section and \"Logging\".\n\nDo: make the class a `CodeItemScanner`, declare `KINDS`, add the screens and the last line of routes and screens, and keep everything else as it behaves today. Do not change src/hscaffold/extension/pack/typescript/typescript.py: another ticket holds it, and it already uses this scanner.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.typescript.code.scanner\n- class TypeScriptCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, SCREEN), the kinds of the retro-specs; classes, functions and gaps are still returned by items_of\n  - EXTENSIONS: unchanged (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: unchanged signature and order (by line; at one line the route comes before the screen); never raises.\nWhat changes:\n- ROUTE: as today (a path: '...' entry of a router file), with last_line the last line of the entry's object or element.\n- SCREEN (new), in router files only, one item per component and file, at the line where the first entry names it, with last_line the last line of that entry. Its name is the component's:\n  - component: About gives About;\n  - component: () => import('../views/AboutView.vue') gives AboutView (the file name without its extension);\n  - element: <About /> or element={<About />} gives About.\n- An entry with no component gives no screen. CLASS, FUNCTION and GAP items keep last_line None.\n\nhscaffold.extension.pack.typescript.typescript.TypeScriptPack is not changed: it already sets self.scanner to this class, so scanned_kinds() returns [ROUTE, SCREEN].",
    "done_when": "`uv run pytest tests/extension/pack/typescript/code tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.extension.pack.typescript.code.scanner\n- class TypeScriptCodeItemScanner(CodeItemScanner), CodeItemScanner being in hscaffold.extension.pack.scanner:\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, SCREEN), the kinds of the retro-specs; classes, functions and gaps are still returned by items_of\n  - EXTENSIONS: unchanged (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - items_of(self, path: str, source: str) -> List[CodeItem]: unchanged signature and order (by line; at one line the route comes before the screen); never raises.\nWhat changes:\n- ROUTE: as today (a path: '...' entry of a router file), with last_line the last line of the entry's object or element.\n- SCREEN (new), in router files only, one item per component and file, at the line where the first entry names it, with last_line the last line of that entry. Its name is the component's:\n  - component: About gives About;\n  - component: () => import('../views/AboutView.vue') gives AboutView (the file name without its extension);\n  - element: <About /> or element={<About />} gives About.\n- An entry with no component gives no screen. CLASS, FUNCTION and GAP items keep last_line None.\n\nhscaffold.extension.pack.typescript.typescript.TypeScriptPack is not changed: it already sets self.scanner to this class, so scanned_kinds() returns [ROUTE, SCREEN].",
    "wave": 3
  },
  {
    "id": "K22",
    "title": "The inventory of the code and its owners",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K15",
      "K16",
      "K17",
      "K19",
      "K20",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/spec/inventory/__init__.py",
      "src/hscaffold/module/spec/inventory/inventory.py",
      "src/hscaffold/module/spec/inventory/owner/__init__.py",
      "src/hscaffold/module/spec/inventory/owner/owner.py"
    ],
    "brief": "Write the inventory: every route, job, event, state and screen of the project's code, with its file, line, cited IDs and owner.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 1 to 3, flows 1a, 2a, 2b, 2c), docs/specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md (FL-F4-02), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03), docs/specs/05-non-functional/performance.md (NFR-PERF-03), docs/specs/07-questions/q7-several-language-packs-in-one-project.md (Q7). Rules: AGENT.md, its first section and \"Logging\".\n\nDo:\n- Subclass `SpecFlow` (src/hscaffold/module/spec/flow.py), read the configuration with `_spec_config()`.\n- Packs and their folders come from `PackSet` (hscaffold.module.setup.generation.pack.set): `packs(config)` and `folders(config, pack)`. When none of a pack's folders exists, scan the whole project. Keep the files whose extension is in `pack.describe().extensions`.\n- Prune the skipped folders while walking, never after; compile the citation pattern once per run; sort the files so that every system gives the same order.\n- The specifications folder and `specs.retro.folder` are never code. No project code is run and nothing is written.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.inventory.owner.owner\n- class SpecInventoryOwner: __init__(self, owners: Dict[str, str], logger: Optional[Logger] = None) -> None (owners is specs.owners)\n  - owner_of(self, file: str, citations: List[str]) -> str: the owner (F<n> or T<nn>) the IDs name most, the first cited on a tie (UC-F4-01 names F4, REQ-T01-06 names T01, D1 names none); else the owner of the longest folder of owners that holds the file, compared by whole path segments (\".\" holds every file); else \"unowned\".\n\nModule hscaffold.module.spec.inventory.inventory\n- class SpecInventory(SpecFlow):\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, JOB, EVENT, STATE, SCREEN); UNREADABLE: ClassVar[str] = \"unreadable\" (how a GAP item's kind is printed)\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - inventory(self, owner: Optional[str] = None, as_json: bool = False) -> ExitCode: prints one line per item \"<kind>\\t<name>\\t<file>:<line>\\t<owner>\\t<IDs joined by \\\", \\\">\" through console.write, or one JSON array of objects {kind, name, file, line, owner, pack, citations}; ExitCode.SUCCESS.\n  - items(self, config: HarnessConfig) -> List[SpecInventoryItem]: every item of KINDS and every GAP of the project, sorted by file, line, kind, name.\n  - items_of(self, config: HarnessConfig, file: str, source: str) -> Optional[List[SpecInventoryItem]]: the items of one file, None when no pack of the project scans it.\n  - is_code(self, file: str) -> bool: False in a folder whose name starts with \".\", in node_modules, dist, build, __pycache__, venv, and for test code (folders tests, test, e2e; files test_*.py, *_test.py, conftest.py, *.test.*, *.spec.*).\n  - scanned_kinds(self, config: HarnessConfig) -> List[CodeItemKind]: the kinds of KINDS some pack of the project scans, in the order of KINDS.\n  - check_owner(self, owner: str) -> None: accepts \"unowned\" and an owner with a folder fNN-* or tNN-* in the specifications; raises SESpecOwnerFolderMissing (exit 2), whose message names the known owners.\n- Citations of an item: the IDs matching SpecTree.citation_pattern() on its lines line..last_line and on the comment lines directly above it, in order, without repeats.\n- A file that is not UTF-8 gives one GAP item named after the file, at line 1.\n\nSpecInventoryItem (hscaffold.model.module.spec.inventory.item.item): kind: CodeItemKind, name: str, file: str, line: int, citations: List[str], owner: str, pack: str.",
    "done_when": "`uv run pytest tests/module/spec/inventory tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.module.spec.inventory.owner.owner\n- class SpecInventoryOwner: __init__(self, owners: Dict[str, str], logger: Optional[Logger] = None) -> None (owners is specs.owners)\n  - owner_of(self, file: str, citations: List[str]) -> str: the owner (F<n> or T<nn>) the IDs name most, the first cited on a tie (UC-F4-01 names F4, REQ-T01-06 names T01, D1 names none); else the owner of the longest folder of owners that holds the file, compared by whole path segments (\".\" holds every file); else \"unowned\".\n\nModule hscaffold.module.spec.inventory.inventory\n- class SpecInventory(SpecFlow):\n  - KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (ROUTE, JOB, EVENT, STATE, SCREEN); UNREADABLE: ClassVar[str] = \"unreadable\" (how a GAP item's kind is printed)\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - inventory(self, owner: Optional[str] = None, as_json: bool = False) -> ExitCode: prints one line per item \"<kind>\\t<name>\\t<file>:<line>\\t<owner>\\t<IDs joined by \\\", \\\">\" through console.write, or one JSON array of objects {kind, name, file, line, owner, pack, citations}; ExitCode.SUCCESS.\n  - items(self, config: HarnessConfig) -> List[SpecInventoryItem]: every item of KINDS and every GAP of the project, sorted by file, line, kind, name.\n  - items_of(self, config: HarnessConfig, file: str, source: str) -> Optional[List[SpecInventoryItem]]: the items of one file, None when no pack of the project scans it.\n  - is_code(self, file: str) -> bool: False in a folder whose name starts with \".\", in node_modules, dist, build, __pycache__, venv, and for test code (folders tests, test, e2e; files test_*.py, *_test.py, conftest.py, *.test.*, *.spec.*).\n  - scanned_kinds(self, config: HarnessConfig) -> List[CodeItemKind]: the kinds of KINDS some pack of the project scans, in the order of KINDS.\n  - check_owner(self, owner: str) -> None: accepts \"unowned\" and an owner with a folder fNN-* or tNN-* in the specifications; raises SESpecOwnerFolderMissing (exit 2), whose message names the known owners.\n- Citations of an item: the IDs matching SpecTree.citation_pattern() on its lines line..last_line and on the comment lines directly above it, in order, without repeats.\n- A file that is not UTF-8 gives one GAP item named after the file, at line 1.\n\nSpecInventoryItem (hscaffold.model.module.spec.inventory.item.item): kind: CodeItemKind, name: str, file: str, line: int, citations: List[str], owner: str, pack: str.",
    "wave": 4
  },
  {
    "id": "K23",
    "title": "The coverage file and the judge of its cells",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K17",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/spec/coverage/__init__.py",
      "src/hscaffold/module/spec/coverage/file/__init__.py",
      "src/hscaffold/module/spec/coverage/file/file.py",
      "src/hscaffold/module/spec/coverage/cell/__init__.py",
      "src/hscaffold/module/spec/coverage/cell/cell.py"
    ],
    "brief": "Write the coverage file of an owner, read and written by one class, and the judge of a Covered by cell, which the coverage check and the gate share.\n\nSpecifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, flows 2b, 4a, 7a, 7b), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section (one class per entity) and \"Logging\".\n\nDo: read and write through `TextFile` (hscaffold.core.file.text.text); look IDs up with `SpecTree.holders` and anchors with `SpecDocument.anchors` (src/hscaffold/module/spec/tree/, read only: another ticket holds tree.py). A link that leaves the project is invalid. A cell a person filled is never changed, whatever the items are.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.file.file\n- class SpecCoverageFile: the coverage file of one owner.\n  - __init__(self, root: Path, folder: str, owner: str, logger: Optional[Logger] = None) -> None; folder is specs.retro.folder\n  - attributes path: Path (<root>/<folder>/coverage/<owner>.md) and relative: str (the same from the root, with \"/\")\n  - exists(self) -> bool\n  - rows(self) -> List[SpecCoverageRow]: [] when the file does not exist; raises SESpecCoverageUnreadable.\n  - write(self, items: List[SpecInventoryItem], scanned: List[CodeItemKind]) -> int: creates the file, or adds only the rows of items it does not hold and refreshes its two Scanned lines; never changes another line; returns the number of rows added; writes nothing when nothing changes. Two items with the same kind, name and file are one row.\n- Text of a new file:\n  # Coverage of <owner>\n  (blank)\n  **Scanned:** <kinds joined by \", \", or none>\n  **Not scanned:** <the kinds of route, job, event, state, screen no pack scans, or none>\n  (blank)\n  | Kind | Item | Evidence | Covered by |\n  | --- | --- | --- | --- |\n  | route | POST /v1/imports | [src/api/imports.py#L42](<relative path to the file>#L42) |  |\n  The two Scanned lines are separate paragraphs, with a blank line between them. \"|\" in a cell is written \"\\|\". The kind of a GAP item is written \"unreadable\". Line breaks are \"\\n\".\n\nModule hscaffold.module.spec.coverage.cell.cell\n- class SpecCoverageCell: __init__(self, root: Path, tree: SpecTree, logger: Optional[Logger] = None) -> None\n  - reason(self, text: str, file: Path) -> Optional[str]: None when the cell is valid, else why it is not, in one sentence; file is the coverage file the links are relative to. An empty cell gives \"the Covered by cell is empty.\".\n  - Valid: specification IDs separated by commas that each have a page; \"🛠️ technical: [page](link#anchor)\" with an existing page inside the project and an existing anchor; \"🚫 not specified: D<n>\" with an existing decision. The variation selector U+FE0F of the icons is ignored.\n\nModels: SpecInventoryItem(kind, name, file, line, citations=[], owner=\"unowned\", pack) in hscaffold.model.module.spec.inventory.item.item; SpecCoverageRow(kind, item, file, evidence_line, covered_by=\"\", row_line) in hscaffold.model.module.spec.coverage.row.row. Error: SESpecCoverageUnreadable in hscaffold.module.spec.exception.",
    "done_when": "`uv run pytest tests/module/spec/coverage/file tests/module/spec/coverage/cell tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.module.spec.coverage.file.file\n- class SpecCoverageFile: the coverage file of one owner.\n  - __init__(self, root: Path, folder: str, owner: str, logger: Optional[Logger] = None) -> None; folder is specs.retro.folder\n  - attributes path: Path (<root>/<folder>/coverage/<owner>.md) and relative: str (the same from the root, with \"/\")\n  - exists(self) -> bool\n  - rows(self) -> List[SpecCoverageRow]: [] when the file does not exist; raises SESpecCoverageUnreadable.\n  - write(self, items: List[SpecInventoryItem], scanned: List[CodeItemKind]) -> int: creates the file, or adds only the rows of items it does not hold and refreshes its two Scanned lines; never changes another line; returns the number of rows added; writes nothing when nothing changes. Two items with the same kind, name and file are one row.\n- Text of a new file:\n  # Coverage of <owner>\n  (blank)\n  **Scanned:** <kinds joined by \", \", or none>\n  **Not scanned:** <the kinds of route, job, event, state, screen no pack scans, or none>\n  (blank)\n  | Kind | Item | Evidence | Covered by |\n  | --- | --- | --- | --- |\n  | route | POST /v1/imports | [src/api/imports.py#L42](<relative path to the file>#L42) |  |\n  The two Scanned lines are separate paragraphs, with a blank line between them. \"|\" in a cell is written \"\\|\". The kind of a GAP item is written \"unreadable\". Line breaks are \"\\n\".\n\nModule hscaffold.module.spec.coverage.cell.cell\n- class SpecCoverageCell: __init__(self, root: Path, tree: SpecTree, logger: Optional[Logger] = None) -> None\n  - reason(self, text: str, file: Path) -> Optional[str]: None when the cell is valid, else why it is not, in one sentence; file is the coverage file the links are relative to. An empty cell gives \"the Covered by cell is empty.\".\n  - Valid: specification IDs separated by commas that each have a page; \"🛠️ technical: [page](link#anchor)\" with an existing page inside the project and an existing anchor; \"🚫 not specified: D<n>\" with an existing decision. The variation selector U+FE0F of the icons is ignored.\n\nModels: SpecInventoryItem(kind, name, file, line, citations=[], owner=\"unowned\", pack) in hscaffold.model.module.spec.inventory.item.item; SpecCoverageRow(kind, item, file, evidence_line, covered_by=\"\", row_line) in hscaffold.model.module.spec.coverage.row.row. Error: SESpecCoverageUnreadable in hscaffold.module.spec.exception.",
    "wave": 4
  },
  {
    "id": "K31",
    "title": "READMEs of the Python and TypeScript packs",
    "agent": "doc-writer",
    "depends_on": [
      "K20",
      "K21"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/extension/pack/python/.graphify/",
      "src/hscaffold/extension/pack/typescript/README.md",
      "src/hscaffold/extension/pack/typescript/.graphify/"
    ],
    "brief": "Update the READMEs of the two language packs with what their scanners find, and redraw their graphs.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, \"Adapters involved\"). Rules: docs/harness/rules/tkt-29.md (TKT-29) and the `readme` skill in .claude/skills/readme/.\n\nDo: for each pack, a table of the kinds it scans with the forms it recognises, read from src/hscaffold/extension/pack/python/code/item/scanner.py and src/hscaffold/extension/pack/typescript/code/scanner.py, what it does not see (a path that is no literal, a router built at run time), and how a file that cannot be parsed is reported. Keep what other tickets wrote there. Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/typescript` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K32",
    "title": "READMEs of the specification and configuration models",
    "agent": "doc-writer",
    "depends_on": [
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/model/module/spec/README.md",
      "src/hscaffold/model/module/spec/.graphify/",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/"
    ],
    "brief": "Update the READMEs of the specification models and of the configuration models, and redraw their graphs.\n\nSpecifications: docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07). Rules: docs/harness/rules/tkt-29.md (TKT-29) and the `readme` skill in .claude/skills/readme/.\n\nDo: from the merged code, describe the models of inventory/, coverage/, retro/ and drawing/ in the first README, and the section `specs` (`owners`, `retro.folder`, `retro.gate`, with their defaults and a short YAML example) in the second. Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K24",
    "title": "The coverage skeleton and check",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/spec/coverage/coverage.py"
    ],
    "brief": "Write the two flows on the coverage files: the skeleton and the check.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 4, 7 and 8, flows 2b, 4a, 8a), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03, lifecycle), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05). Rules: AGENT.md, its first section and \"Logging\".\n\nDo: build on `SpecInventory` (src/hscaffold/module/spec/inventory/inventory.py), `SpecCoverageFile` and `SpecCoverageCell` (both under src/hscaffold/module/spec/coverage/), and run one inventory per command, whatever the number of owners. Print through `console.write`. The retro folder is `config.specs.retro.folder`, and the default of `SpecsRetroConfig` when `config.specs` is None. The check judges the coverage files only: the pages themselves stay with `hscaffold spec check`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.coverage\n- class SpecCoverage(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - skeleton(self, owner: str) -> ExitCode: refuses an unknown owner (SESpecOwnerFolderMissing, exit 2), writes <specs.retro.folder>/coverage/<owner>.md or adds the rows of new items, prints \"<relative path>: <n> rows added.\" and returns ExitCode.SUCCESS.\n  - check(self, owner: Optional[str] = None, summary: bool = False) -> ExitCode: prints nothing and returns ExitCode.SUCCESS without a finding, else prints the findings and returns ExitCode.FAILURE.\n  - findings(self, config: HarnessConfig, owner: Optional[str] = None) -> List[SpecCoverageFinding], sorted by file, line, item. Without an owner, the owners that have a coverage file are judged.\n- Line of a finding: \"FAIL  <coverage file>  line <n>  <state>  <kind> <item>: <reason>\" (two spaces between the parts), the kind of a GAP printed \"unreadable\".\n- States: empty (blank cell), invalid (the cell's reason), stale (no item of the code has the row's kind, name and file), missing (an item of the owner has no row, line 1 of the file). A stale row is reported once, as stale. A row matches its item by kind, name and file; a moved line alone is no finding.\n- With an owner that has no coverage file: one missing finding per item, whose reason names \"hscaffold spec retro skeleton --owner <owner>\"; no item, no finding.\n- With summary, one line per owner replaces the findings: \"<owner>\\t<covered> covered\\t<empty> empty\\t<invalid> invalid\\t<missing> missing\\t<stale> stale\"; the exit code is the same.\n\nSpecCoverageFinding (hscaffold.model.module.spec.coverage.finding.finding): file: str, line: int, state: SpecCoverageState, kind: CodeItemKind, item: str, reason: str. SpecCoverageState (hscaffold.model.module.spec.coverage.enums): COVERED, EMPTY, INVALID, MISSING, STALE.\nDefault coverage folder: docs/harness/retro-specs/coverage.",
    "done_when": "`uv run pytest tests/module/spec/coverage/test_skeleton.py tests/module/spec/coverage/test_check.py tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.module.spec.coverage.coverage\n- class SpecCoverage(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - skeleton(self, owner: str) -> ExitCode: refuses an unknown owner (SESpecOwnerFolderMissing, exit 2), writes <specs.retro.folder>/coverage/<owner>.md or adds the rows of new items, prints \"<relative path>: <n> rows added.\" and returns ExitCode.SUCCESS.\n  - check(self, owner: Optional[str] = None, summary: bool = False) -> ExitCode: prints nothing and returns ExitCode.SUCCESS without a finding, else prints the findings and returns ExitCode.FAILURE.\n  - findings(self, config: HarnessConfig, owner: Optional[str] = None) -> List[SpecCoverageFinding], sorted by file, line, item. Without an owner, the owners that have a coverage file are judged.\n- Line of a finding: \"FAIL  <coverage file>  line <n>  <state>  <kind> <item>: <reason>\" (two spaces between the parts), the kind of a GAP printed \"unreadable\".\n- States: empty (blank cell), invalid (the cell's reason), stale (no item of the code has the row's kind, name and file), missing (an item of the owner has no row, line 1 of the file). A stale row is reported once, as stale. A row matches its item by kind, name and file; a moved line alone is no finding.\n- With an owner that has no coverage file: one missing finding per item, whose reason names \"hscaffold spec retro skeleton --owner <owner>\"; no item, no finding.\n- With summary, one line per owner replaces the findings: \"<owner>\\t<covered> covered\\t<empty> empty\\t<invalid> invalid\\t<missing> missing\\t<stale> stale\"; the exit code is the same.\n\nSpecCoverageFinding (hscaffold.model.module.spec.coverage.finding.finding): file: str, line: int, state: SpecCoverageState, kind: CodeItemKind, item: str, reason: str. SpecCoverageState (hscaffold.model.module.spec.coverage.enums): COVERED, EMPTY, INVALID, MISSING, STALE.\nDefault coverage folder: docs/harness/retro-specs/coverage.",
    "wave": 5
  },
  {
    "id": "K25",
    "title": "A page drawn from the code",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K18",
      "K19",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/spec/coverage/drawing/__init__.py",
      "src/hscaffold/module/spec/coverage/drawing/drawing.py"
    ],
    "brief": "Write the creation of a page drawn from the code: its status, its facts marked \"(Proposed)\" and its template's sections in order.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05, main flow 5 and 6, postconditions), docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md (UC-F4-02). Rules: AGENT.md, its first section and \"Logging\".\n\nDo: create the page with the existing `SpecPageCreation.create_all` and `SpecPageRequest` (src/hscaffold/module/spec/page/), which give the ID, the navigation and the Contents row; read the sections of the kind with `SpecPageTemplate`; find sources and existing pages with `SpecTree`; write with `TextFile`. Change none of these modules: another ticket holds several of them. Validate everything before the first write.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.drawing.drawing\n- class SpecPageDrawing(SpecFlow):\n  - STATUS: ClassVar[str] = \"🔄 drawn from the code\"; PROPOSED: ClassVar[str] = \"(Proposed)\"\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str] = None) -> ExitCode: prints \"<ID> <path>\" and returns ExitCode.SUCCESS. facts is the path of a JSON file, relative to the project root or absolute.\n- Facts file: a JSON list of objects {\"section\": \"Statement\", \"text\": \"...\", \"source\": \"BR-F4-01\"}, source optional, read as DrawnFact.\n- The facts are validated before anything is written. SESpecFactsInvalid (exit 2) for a file that cannot be read, is no such list, names a section the kind's template has not, or a source no page holds.\n- The page is created through SpecPageCreation, whose refusals (SESpecKindUnknown, SESpecOwnerInvalid, SESpecOwnerFolderMissing) are unchanged. Its status line becomes \"**Status:** 🔄 drawn from the code\".\n- In each section the facts name, the template's guidance is replaced by one line per fact, in the order of the file: \"- <text> (Proposed)\" without a source, \"- <text> (<ID>)\" with one. A text that already ends with \"(Proposed)\" is not marked twice. A Mermaid block of the section is kept, the facts after it. Other sections keep the template's body, and the order of the sections never changes.\n- When the owner already has a page of this kind with this title, nothing is written and its ID and path are printed.\n\nDrawnFact (hscaffold.model.module.spec.drawing.fact.fact): section: str, text: str, source: Optional[str] = None. Error: SESpecFactsInvalid in hscaffold.module.spec.exception.",
    "done_when": "`uv run pytest tests/module/spec/coverage/drawing tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.module.spec.coverage.drawing.drawing\n- class SpecPageDrawing(SpecFlow):\n  - STATUS: ClassVar[str] = \"🔄 drawn from the code\"; PROPOSED: ClassVar[str] = \"(Proposed)\"\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str] = None) -> ExitCode: prints \"<ID> <path>\" and returns ExitCode.SUCCESS. facts is the path of a JSON file, relative to the project root or absolute.\n- Facts file: a JSON list of objects {\"section\": \"Statement\", \"text\": \"...\", \"source\": \"BR-F4-01\"}, source optional, read as DrawnFact.\n- The facts are validated before anything is written. SESpecFactsInvalid (exit 2) for a file that cannot be read, is no such list, names a section the kind's template has not, or a source no page holds.\n- The page is created through SpecPageCreation, whose refusals (SESpecKindUnknown, SESpecOwnerInvalid, SESpecOwnerFolderMissing) are unchanged. Its status line becomes \"**Status:** 🔄 drawn from the code\".\n- In each section the facts name, the template's guidance is replaced by one line per fact, in the order of the file: \"- <text> (Proposed)\" without a source, \"- <text> (<ID>)\" with one. A text that already ends with \"(Proposed)\" is not marked twice. A Mermaid block of the section is kept, the facts after it. Other sections keep the template's body, and the order of the sections never changes.\n- When the owner already has a page of this kind with this title, nothing is written and its ID and path are printed.\n\nDrawnFact (hscaffold.model.module.spec.drawing.fact.fact): section: str, text: str, source: Optional[str] = None. Error: SESpecFactsInvalid in hscaffold.module.spec.exception.",
    "wave": 5
  },
  {
    "id": "K26",
    "title": "The findings page of a retro-spec run",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K16",
      "K18",
      "K19",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/spec/coverage/finding/__init__.py",
      "src/hscaffold/module/spec/coverage/finding/finding.py"
    ],
    "brief": "Write the collection of the agents' findings into the dated page of the run.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07, every flow), docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md (BR-F4-04). Rules: AGENT.md, its first section and \"Logging\" (never log the text of a note).\n\nDo: read the journals and the page with `TextFile`, write the page with `\\n` line breaks, and print through `console.write`. The orchestrator's `RunJournal` model is not used or changed: it holds no agent report. The journals are never written. An existing page is merged by parsing its own headings and lines; a line the page holds in another shape is kept as it is. The retro folder is `config.specs.retro.folder`, and the default of `SpecsRetroConfig` when `config.specs` is None.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.coverage.finding.finding\n- class SpecRetroFindings(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, journals: List[str], date: Optional[str] = None, out: Optional[str] = None) -> ExitCode: journals are paths relative to the project root or absolute; date is YYYY-MM-DD, today when None; out is a page relative to the project root, <specs.retro.folder>/runs/<date>.md when None.\n- Journal: a JSON object whose key \"reports\" is a non-empty list of objects read as RetroReport; other keys of the journal are ignored. A journal that cannot be read, or with no valid \"reports\", is printed as \"Skipped <journal>: <reason>\". When none remains: SESpecJournalMissing (exit 2). A bad date: SESpecDateInvalid (exit 2). An out outside the project: SESpecFolderInvalid (exit 2).\n- Page:\n  # Findings of the retro-spec run of <date>\n  ## <owner>, the owners sorted\n  ### Probable bugs, ### Unsourced facts, ### Open questions, ### Remaining, ### Harness problems, in this order\n  one line per note: \"- <text> (source: <source>, journal: <journal file name>)\"\n  A list no report of the owner gives reads \"not reported\"; a list given empty reads \"None.\". A blank line separates the blocks.\n- The same owner, list, text and source are one line, with the first journal. A page that exists is merged: its lines stay, the new ones are added after them.\n- Prints \"<page>\" then per owner \"<owner>\\t<n> probable bugs\\t<n> unsourced facts\\t<n> open questions\\t<n> remaining\\t<n> harness problems\"; returns ExitCode.SUCCESS. When the page cannot be written, prints the reason then the page's text and returns ExitCode.FAILURE.\n\nRetroReport (hscaffold.model.module.spec.retro.report.report): keys owner, role (writer or reviewer), and the optional lists probable-bugs, unsourced-facts, open-questions, remaining, harness-problems of RetroNote {source, text}; an absent list is None. Errors SESpecJournalMissing, SESpecDateInvalid, SESpecFolderInvalid in hscaffold.module.spec.exception.",
    "done_when": "`uv run pytest tests/module/spec/coverage/finding tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.module.spec.coverage.finding.finding\n- class SpecRetroFindings(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, journals: List[str], date: Optional[str] = None, out: Optional[str] = None) -> ExitCode: journals are paths relative to the project root or absolute; date is YYYY-MM-DD, today when None; out is a page relative to the project root, <specs.retro.folder>/runs/<date>.md when None.\n- Journal: a JSON object whose key \"reports\" is a non-empty list of objects read as RetroReport; other keys of the journal are ignored. A journal that cannot be read, or with no valid \"reports\", is printed as \"Skipped <journal>: <reason>\". When none remains: SESpecJournalMissing (exit 2). A bad date: SESpecDateInvalid (exit 2). An out outside the project: SESpecFolderInvalid (exit 2).\n- Page:\n  # Findings of the retro-spec run of <date>\n  ## <owner>, the owners sorted\n  ### Probable bugs, ### Unsourced facts, ### Open questions, ### Remaining, ### Harness problems, in this order\n  one line per note: \"- <text> (source: <source>, journal: <journal file name>)\"\n  A list no report of the owner gives reads \"not reported\"; a list given empty reads \"None.\". A blank line separates the blocks.\n- The same owner, list, text and source are one line, with the first journal. A page that exists is merged: its lines stay, the new ones are added after them.\n- Prints \"<page>\" then per owner \"<owner>\\t<n> probable bugs\\t<n> unsourced facts\\t<n> open questions\\t<n> remaining\\t<n> harness problems\"; returns ExitCode.SUCCESS. When the page cannot be written, prints the reason then the page's text and returns ExitCode.FAILURE.\n\nRetroReport (hscaffold.model.module.spec.retro.report.report): keys owner, role (writer or reviewer), and the optional lists probable-bugs, unsourced-facts, open-questions, remaining, harness-problems of RetroNote {source, text}; an absent list is None. Errors SESpecJournalMissing, SESpecDateInvalid, SESpecFolderInvalid in hscaffold.module.spec.exception.",
    "wave": 5
  },
  {
    "id": "K27",
    "title": "The gate and its Git base",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/spec/gate/__init__.py",
      "src/hscaffold/module/spec/gate/gate.py",
      "src/hscaffold/module/spec/gate/base/__init__.py",
      "src/hscaffold/module/spec/gate/base/base.py"
    ],
    "brief": "Write the gate that refuses a change adding an unspecified item, and never fails on code the change leaves alone.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06, every flow), docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md (BR-F4-05), docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md (E-F4-03). Rules: AGENT.md, its first section, \"Logging\" and the async methods after the sync ones.\n\nDo:\n- Call Git only through `GitProcess` (hscaffold.core.git.process.process: `call`, `call_bytes`, `probe`): `rev-parse --verify`, `merge-base <reference> HEAD`, `diff --name-only --no-renames --diff-filter=d --relative -z <commit>`, `ls-files --others --exclude-standard -z`, and `show <commit>:./<file>` once `cat-file -e` found it. Every failure to read the base raises SESpecBaseUnreadable from the Git error: the gate never passes by default.\n- A reference starting with `-` is refused as unreadable, so that it is never read as an option.\n- Scan with `SpecInventory.items_of` and `is_code`, judge cells with `SpecCoverageCell`, read rows with `SpecCoverageFile`. Read only the changed files.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.gate.base.base\n- class SpecGateBase: __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n  - async resolve(self, reference: str) -> str: the commit where HEAD left the reference (its merge base); raises SESpecBaseUnreadable (exit 2), whose message names the reference.\n  - async changed(self, commit: str) -> List[str]: the files of the project changed since the commit, committed, staged, unstaged and untracked, relative to the root with \"/\", sorted; deleted files left out, a moved file under its new name.\n  - async text(self, commit: str, file: str) -> Optional[str]: the file at the commit, None when it is not there; raises SESpecBaseUnreadable when Git fails.\n\nModule hscaffold.module.spec.gate.gate\n- class SpecGate(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, base: Optional[SpecGateBase] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - async gate(self, reference: Optional[str] = None, files: Optional[List[str]] = None) -> ExitCode. reference None means origin/<git.development-branch>, or the local <git.development-branch> when git.host is plain. files None or empty means the changed files; files named are relative to the project root.\n- An item is added when the file at the base defines no item of the same kind and name; every item is added when the file is not at the base or cannot be parsed there. Only route, job, event, state and screen items are judged.\n- An added item is specified when an ID it cites has a page, or when the row of its kind, name and file in its owner's coverage file has a valid cell.\n- Output, one line each, sorted by file then line: \"FAIL  <file>  line <n>  <kind> <name>: <reason>\" for an added item that is not specified; \"FAIL  <file>  line <n>  unreadable <file>: the file cannot be parsed.\" for a changed file that cannot be parsed; \"SKIP  <file>  no scanner for this file\" for a file no pack scans, which never changes the exit code. Markdown files, the specifications folder, skipped folders and test code print nothing.\n- ExitCode.FAILURE with a FAIL line, else ExitCode.SUCCESS. specs.retro.gate false: prints nothing, ExitCode.SUCCESS.\nError: SESpecBaseUnreadable in hscaffold.module.spec.exception.",
    "done_when": "`uv run pytest tests/module/spec/gate tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.module.spec.gate.base.base\n- class SpecGateBase: __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n  - async resolve(self, reference: str) -> str: the commit where HEAD left the reference (its merge base); raises SESpecBaseUnreadable (exit 2), whose message names the reference.\n  - async changed(self, commit: str) -> List[str]: the files of the project changed since the commit, committed, staged, unstaged and untracked, relative to the root with \"/\", sorted; deleted files left out, a moved file under its new name.\n  - async text(self, commit: str, file: str) -> Optional[str]: the file at the commit, None when it is not there; raises SESpecBaseUnreadable when Git fails.\n\nModule hscaffold.module.spec.gate.gate\n- class SpecGate(SpecFlow):\n  - __init__(self, roots: ScopeRoots, folder: Optional[str] = None, packs: Optional[PackSet] = None, base: Optional[SpecGateBase] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - async gate(self, reference: Optional[str] = None, files: Optional[List[str]] = None) -> ExitCode. reference None means origin/<git.development-branch>, or the local <git.development-branch> when git.host is plain. files None or empty means the changed files; files named are relative to the project root.\n- An item is added when the file at the base defines no item of the same kind and name; every item is added when the file is not at the base or cannot be parsed there. Only route, job, event, state and screen items are judged.\n- An added item is specified when an ID it cites has a page, or when the row of its kind, name and file in its owner's coverage file has a valid cell.\n- Output, one line each, sorted by file then line: \"FAIL  <file>  line <n>  <kind> <name>: <reason>\" for an added item that is not specified; \"FAIL  <file>  line <n>  unreadable <file>: the file cannot be parsed.\" for a changed file that cannot be parsed; \"SKIP  <file>  no scanner for this file\" for a file no pack scans, which never changes the exit code. Markdown files, the specifications folder, skipped folders and test code print nothing.\n- ExitCode.FAILURE with a FAIL line, else ExitCode.SUCCESS. specs.retro.gate false: prints nothing, ExitCode.SUCCESS.\nError: SESpecBaseUnreadable in hscaffold.module.spec.exception.",
    "wave": 5
  },
  {
    "id": "K28",
    "title": "The hscaffold spec retro command",
    "agent": "implementer",
    "depends_on": [
      "K14",
      "K24",
      "K25",
      "K26",
      "K27"
    ],
    "files": [
      "src/hscaffold/command/spec/retro.py",
      "src/hscaffold/command/spec/spec.py"
    ],
    "brief": "Write the command class of `hscaffold spec retro` and register it in the `spec` group.\n\nSpecifications: docs/specs/03-technical/repository-layout.md (one Typer command class per command, holding no logic), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06) and docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07), \"Commands and configuration\" of each. Rules: AGENT.md, its first section: no branch, loop, try, with or comprehension in a command class.\n\nDo: follow src/hscaffold/command/spec/spec.py (annotated options whose help is a ClassVar, usage and exit codes under `Notes:`, one DEBUG log per sub-command). In spec.py, change only `register`, its docstring and the imports. Each sub-command only calls its module and leaves with its exit code.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.spec.retro\n- class RetroCommand(LifecycleCommand): NAME: ClassVar[str] = \"retro\"; HELP and one <NAME>_HELP ClassVar per sub-command and option\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: the bound check method\n  - register(self, app: typer.Typer) -> None: adds the group retro with inventory, skeleton, new, check, gate, findings, in this order\n  - inventory(ctx, owner: Optional[str] --owner, as_json: bool --json, folder: Optional[str] --folder) calls SpecInventory(roots, folder).inventory(owner, as_json)\n  - skeleton(ctx, owner: str --owner, required, folder --folder) calls SpecCoverage(roots, folder).skeleton(owner)\n  - new(ctx, kind: str argument, title: str --title, required, owner: Optional[str] --owner, facts: Optional[str] --facts, folder --folder) calls SpecPageDrawing(roots, folder).new(kind, owner, title, facts)\n  - check(ctx, owner: Optional[str] --owner, summary: bool --summary, folder --folder) calls SpecCoverage(roots, folder).check(owner, summary)\n  - gate(ctx, files: Optional[List[str]] argument, base: Optional[str] --base, folder --folder) calls asyncio.run(SpecGate(roots, folder).gate(base, files))\n  - findings(ctx, journals: List[str] argument, required, date: Optional[str] --date, out: Optional[str] --out, folder --folder) calls SpecRetroFindings(roots, folder).findings(journals, date, out)\n  Each sub-command ends with self._leave(ctx, code). Exit codes: 0 success, 1 findings, 2 usage or a check that could not run.\n\nModule hscaffold.command.spec.spec\n- class SpecCommand: register(app) also registers RetroCommand() on the spec group; registered_commands stays init, new, check.",
    "done_when": "`uv run pytest tests/command/spec tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass, and `uv run hscaffold spec retro --help` lists inventory, skeleton, new, check, gate and findings.",
    "interface": "Module hscaffold.command.spec.retro\n- class RetroCommand(LifecycleCommand): NAME: ClassVar[str] = \"retro\"; HELP and one <NAME>_HELP ClassVar per sub-command and option\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: the bound check method\n  - register(self, app: typer.Typer) -> None: adds the group retro with inventory, skeleton, new, check, gate, findings, in this order\n  - inventory(ctx, owner: Optional[str] --owner, as_json: bool --json, folder: Optional[str] --folder) calls SpecInventory(roots, folder).inventory(owner, as_json)\n  - skeleton(ctx, owner: str --owner, required, folder --folder) calls SpecCoverage(roots, folder).skeleton(owner)\n  - new(ctx, kind: str argument, title: str --title, required, owner: Optional[str] --owner, facts: Optional[str] --facts, folder --folder) calls SpecPageDrawing(roots, folder).new(kind, owner, title, facts)\n  - check(ctx, owner: Optional[str] --owner, summary: bool --summary, folder --folder) calls SpecCoverage(roots, folder).check(owner, summary)\n  - gate(ctx, files: Optional[List[str]] argument, base: Optional[str] --base, folder --folder) calls asyncio.run(SpecGate(roots, folder).gate(base, files))\n  - findings(ctx, journals: List[str] argument, required, date: Optional[str] --date, out: Optional[str] --out, folder --folder) calls SpecRetroFindings(roots, folder).findings(journals, date, out)\n  Each sub-command ends with self._leave(ctx, code). Exit codes: 0 success, 1 findings, 2 usage or a check that could not run.\n\nModule hscaffold.command.spec.spec\n- class SpecCommand: register(app) also registers RetroCommand() on the spec group; registered_commands stays init, new, check.",
    "wave": 6
  },
  {
    "id": "K29",
    "title": "README of the specifications module",
    "agent": "doc-writer",
    "depends_on": [
      "K24",
      "K25",
      "K26",
      "K27"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/"
    ],
    "brief": "Update the README of the specifications module with the retro-specs, and redraw its graph.\n\nSpecifications: docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07), docs/specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md (FL-F4-02). Rules: docs/harness/rules/tkt-29.md (TKT-29) and the `readme` skill in .claude/skills/readme/.\n\nDo: describe, from the merged code, the folders inventory/, coverage/ (file, cell, drawing, finding) and gate/: what each does, how an item gets its owner, the states of a row, the facts file and the journal format, the base of the gate and the exit codes. Add them to the Mermaid diagram. Keep what other tickets wrote there. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K30",
    "title": "README of the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K28"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update the README of the command layer with `hscaffold spec retro`, and redraw its graph.\n\nSpecifications: docs/specs/03-technical/repository-layout.md, docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md (UC-F4-05), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md (UC-F4-06), docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md (UC-F4-07). Rules: docs/harness/rules/tkt-29.md (TKT-29) and the `readme` skill in .claude/skills/readme/.\n\nDo: list the six sub-commands with their options, what they print and their exit codes, read from src/hscaffold/command/spec/retro.py. Keep what other tickets wrote there. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
