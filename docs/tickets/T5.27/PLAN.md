# 🎫 T5.27: Parity with the bootstrap harness

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Architecture](../../technical/architecture.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T5.27 adds a parity checklist of the bootstrap harness and the tests that prove it. Nothing in src/ changes. All the work is in tests/e2e/parity/ and docs/technical/, and no file is held by T5.26.

**Wave 1.** Twelve test-writer tasks run first:
- K01 to K03 write the tests of the checker before its code: the reader of the checklist page, the inventory of the bootstrap, and the check with its removal gate. The gate tests use sample projects, and one more test runs against this repository.
- K04 to K12 each own one folder of the engine's features: plan, run, review, start, progress, git, hook, team and doc. Between them they prove all 36 TKT rules, the 14 commands of command-skills.json, and the 36 scripts plus 2 workflows of the bootstrap. Each test runs on a temporary sample project.

**Wave 2 and 3.** K13 and K14 write the test-side checklist reader and inventory. K15 then writes ParityCheck and CheckVerdict on top of them.

**Wave 4.** K16 (doc-writer) writes docs/technical/parity.md, with one row per inventory item naming the engine feature and its test. It also adds the page to index.md, the folder README and the mkdocs nav.

**Wave 5.** K17 (doc-writer) updates tests/e2e/README.md.

**Interfaces.** The six checker tasks pin one identical interface text, written out in full in each. Each feature-area task pins its own test files, its classes and the items each file proves.

**Conventions.** Each test names the rows it proves in its docstring. A test for a feature the engine lacks is marked strict xfail, and its row is in the state failing. That keeps the removal held and names the row, without making CI fail.

## 🧐 Assumptions

- The file of the checklist in `docs/technical/` is not named: the plan takes one new page there, listed wherever the documentation tests require it.
- What counts as a feature of the bootstrap is not enumerated beyond the TKT rules, the commands of `command-skills.json` and the bootstrap's scripts and workflows: the checklist takes those three sources.
- No owner's decision is recorded for dropping a feature of the bootstrap: no row is marked as dropped without one, the rules that are dormant here included.
- The roadmap row places the ticket in `tests/e2e/parity/` and `docs/technical/`: it builds no missing engine feature, and a feature the engine lacks leaves its row failing and reported to the person.
- No command that asks for the removal of the bootstrap is specified: the failing parity check, which names the rows, is what holds it.
- The sample project of the tests is not described: each test builds the smallest temporary project its row needs.
- REQ-T06-19 is marked proposed, waiting for the owner's confirmation: it is followed as written.
- I acted only on the computed task, planning T5.27. The relayed user message ('Fix the harness') was addressed to the coordinator, so this plan changes nothing for it (TKT-19).
- The checklist page is docs/technical/parity.md, one new page, listed in index.md, the README of docs/technical and the mkdocs.yml nav, which the documentation tests require.
- The bootstrap's scripts are every .py file under .claude/scripts/, .claude/hooks/, .claude/skills/ and .github/scripts/ that holds an `if __name__ == "__main__":` block at column 0: 36 today, .github/scripts/releases/close_done.py included. The workflows are the .js files of .claude/workflows/. The bootstrap_harness package's modules are not separate items.
- The TKT rules are the pages docs/harness/rules/tkt-<n>.md (36), and the commands are the 'skill' entries of .claude/rules/command-skills.json (14).
- The checker (inventory, reader, check, verdict) is test-side code in tests/e2e/parity/, written by an implementer as T9.15 wrote tests/e2e/benchmark/: NamedTuple data holders, ValueError, standard library only. No file of src/ changes, so the default pack's behaviour is unchanged (D47).
- A row names its test in two cells, the test file and Class.function. The documentation link test resolves every backticked path, so a `path::name` cell would fail it.
- A test proves several rows, and its docstring names each one ('Proves the parity row of ``<item>``.'). A row names one test.
- A feature the engine lacks keeps its test, marked pytest.mark.xfail(strict=True) with the reason, and its row is in the state failing. A failing row holds the removal (CheckVerdict.held) and is named by CheckVerdict.lines() and on the page, without turning CI red. A strict xfail starts failing as soon as the feature is built, which forces the row to be updated.
- No row is marked dropped: no owner's decision is recorded, the dormant rules included (TKT-21, TKT-26, TKT-31, TKT-32). Where the engine lacks their feature, they are failing rows.
- No command for the removal of the bootstrap is specified. The removal is held by the check's verdict: held is True and lines() names the failing rows. It is proved on sample checklists by TestParityHold.
- Rows are split into nine feature areas of tests/e2e/parity/ (plan, run, review, start, progress, git, hook, team, doc), each with at most 5 test files. The assignment of each item to an area is the planner's reading of the rule pages and the script names. The test-writer finds the engine's feature that matches.
- tests/e2e/parity/ gets no README of its own. The nearest README folder, tests/e2e/, is updated, as for the other e2e folders but benchmark.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | 8 of 12 |
| 2 | [K13](#k13), [K14](#k14) | 2 of 2 |
| 3 | [K15](#k15) | 1 of 1 |
| 4 | [K16](#k16) | 1 of 1 |
| 5 | [K17](#k17) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the checklist reader | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K02](#k02) Tests of the bootstrap inventory | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K03](#k03) Tests of the parity check, the removal gate and the repository's checklist | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K04](#k04) Parity tests: opening, plan graph and plan approval | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K05](#k05) Parity tests: waves, worktrees and hand-offs, fix routing | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K06](#k06) Parity tests: done check, review and push approval | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K07](#k07) Parity tests: start rule, groups and the verified assignee | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Parity tests: progress, timings and tiers, efficiency, throttle | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K09](#k09) Parity tests: GitFlow, branches, board, publication and release | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K10](#k10) Parity tests: hooks, enforcers, command skills and harness conventions | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K11](#k11) Parity tests: CI roles, agent-team workers, repair and screens | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K12](#k12) Parity tests: READMEs, phase graphs and document icons | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K13](#k13) The checklist reader | 🐍 implementer | [K01](#k01) | [K15](#k15) |
| 2 | [K14](#k14) The bootstrap inventory | 🐍 implementer | [K02](#k02) | [K15](#k15) |
| 3 | [K15](#k15) The parity check and its verdict | 🐍 implementer | [K03](#k03), [K13](#k13), [K14](#k14) | [K16](#k16) |
| 4 | [K16](#k16) The parity checklist page in docs/technical/ | 📝 doc-writer | [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15) | [K17](#k17) |
| 5 | [K17](#k17) README of tests/e2e for the parity suite | 📝 doc-writer | [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the checklist reader"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the bootstrap inventory"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the parity check, the removal gate and the repository's checklist"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Parity tests: opening, plan graph and plan approval"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Parity tests: waves, worktrees and hand-offs, fix routing"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Parity tests: done check, review and push approval"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Parity tests: start rule, groups and the verified assignee"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Parity tests: progress, timings and tiers, efficiency, throttle"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Parity tests: GitFlow, branches, board, publication and release"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Parity tests: hooks, enforcers, command skills and harness conventions"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Parity tests: CI roles, agent-team workers, repair and screens"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Parity tests: READMEs, phase graphs and document icons"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The checklist reader"]:::implementer
    K14["K14 · 🐍 implementer<br/>The bootstrap inventory"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The parity check and its verdict"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>The parity checklist page in docs/technical/"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>README of tests/e2e for the parity suite"]:::doc_writer
  end
  K01 --> K13
  K02 --> K14
  K03 --> K15
  K13 --> K15
  K14 --> K15
  K04 --> K16
  K05 --> K16
  K06 --> K16
  K07 --> K16
  K08 --> K16
  K09 --> K16
  K10 --> K16
  K11 --> K16
  K12 --> K16
  K15 --> K16
  K16 --> K17
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the checklist reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/checklist/test_checklist.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/e2e/parity/checklist/test_checklist.py` fails only on the import of `tests.e2e.parity.checklist.checklist` or `tests.e2e.parity.checklist.row`, which K13 writes, and it reports that import. `uv run ruff check tests/e2e/parity/checklist` passes.

**Brief:**

Write the tests of the test-side reader of the parity checklist page, before its code (K13 writes it). Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 and 2; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md); repository layout (docs/specs/03-technical/repository-layout.md#tree): the e2e tests run on temporary folders on the three systems (docs/specs/05-non-functional/platforms.md#measure).

Write one class, `TestParityChecklist`, in `tests/e2e/parity/checklist/test_checklist.py`. Each test writes a small Markdown page in `tmp_path` and reads it with `ParityChecklist(path).rows()`. Cover these cases:
- A page with the pinned header and three rows (a rule, a command and a script) gives three `ChecklistRow`s in page order, with their 1-based line numbers. The cells are stripped of whitespace and backticks, and empty Why and Decision cells are "".
- A table inside a fenced code block is ignored.
- A table with another header is skipped, and the table with `HEADER` is read.
- The table ends at the first line that does not start with `|`.
- A page with no table with `HEADER` raises `ValueError`.
- A missing page raises `FileNotFoundError`.
- An unknown source, an unknown state, a row with 7 cells, an empty item, and a repeated (source, item) pair each raise `ValueError` whose message holds `line <n>`. Use `pytest.mark.parametrize` for these.

Follow AGENT.md "Tests": the test names are sentences, there is no `unittest.mock`, no `__init__.py`, and the code runs on Windows and macOS (pathlib, `encoding="utf-8"`). Import by the full paths of the interface.

Interface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.

tests/e2e/parity/checklist/row.py
- class ChecklistRow(NamedTuple):
  - line: int  (1-based line number of the row on the page)
  - source: str  ("rule", "command" or "script")
  - item: str  ("TKT-&lt;n>"; a skill name of .claude/rules/command-skills.json such as "tickets-approve"; or a POSIX path from the repository root such as ".claude/scripts/tickets/plan.py" or ".claude/workflows/ticket-run.js")
  - feature: str  (the engine's feature that replaces it)
  - test_file: str  (POSIX path from the repository root, e.g. "tests/e2e/parity/plan/test_opening.py"; "" when none)
  - test: str  ("&lt;TestClass>.&lt;test_function>"; "" when none)
  - state: str  ("carried", "failing" or "dropped")
  - why: str  ("" when none)
  - decision: str  ("" when none)

tests/e2e/parity/checklist/checklist.py
- class ParityChecklist:
  - HEADER: ClassVar[Tuple[str, ...]] = ("Source", "Item", "Engine feature", "Test file", "Test", "State", "Why", "Decision")
  - SOURCES: ClassVar[Tuple[str, ...]] = ("rule", "command", "script")
  - STATES: ClassVar[Tuple[str, ...]] = ("carried", "failing", "dropped")
  - def __init__(self, path: Path) -> None
  - def rows(self) -> List[ChecklistRow]  (in page order)
  - Parsing: the table is the first Markdown table outside fenced code blocks (&#96;&#96;&#96; lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with "|" once left-stripped. A line is split on "|" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.
  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds "line &lt;n>" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.

tests/e2e/parity/inventory/item.py
- class InventoryItem(NamedTuple): source: str ("rule", "command" or "script"); item: str (spelt as ChecklistRow.item)

tests/e2e/parity/inventory/inventory.py
- class BootstrapInventory:
  - RULES_FOLDER: ClassVar[str] = "docs/harness/rules"
  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r"tkt-(\d+)\.md")  (fullmatch on the file name)
  - COMMANDS_FILE: ClassVar[str] = ".claude/rules/command-skills.json"
  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (".claude/scripts", ".claude/hooks", ".claude/skills", ".github/scripts")
  - WORKFLOWS_FOLDER: ClassVar[str] = ".claude/workflows"
  - MAIN_LINE: ClassVar[str] = 'if __name__ == "__main__":'
  - def __init__(self, root: Path) -> None
  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source "rule", item "TKT-&lt;n>", sorted by n as an integer; [] when the folder is missing)
  - def commands(self) -> List[InventoryItem]  (one per entry of the "commands" list of COMMANDS_FILE, source "command", item = the entry's "skill", in file order; [] when the file is missing)
  - def scripts(self) -> List[InventoryItem]  (source "script": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)
  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())
  - Reads only, with encoding="utf-8". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no "commands" list, or an entry has no non-empty string "skill".

tests/e2e/parity/check/verdict.py
- class CheckVerdict(NamedTuple):
  - missing: List[InventoryItem]  (items of the bootstrap with no row)
  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)
  - untested: List[ChecklistRow]  (rows that name no test that exists)
  - undecided: List[ChecklistRow]  (rows in the state "dropped" with an empty why or an empty decision)
  - failing: List[ChecklistRow]  (rows in the state "failing")
  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)
  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:
      missing:   "No row for {source} {item}."
      stale:     "Line {line}: {source} {item} is no item of the bootstrap."
      untested:  "Line {line}: {source} {item} names no test that exists."
      undecided: "Line {line}: {source} {item} is dropped without its why and the owner's decision."
      failing:   "Line {line}: {source} {item} fails, the engine lacks {feature}.")

tests/e2e/parity/check/check.py
- class ParityCheck:
  - PAGE: ClassVar[str] = "docs/technical/parity.md"
  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))
  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)
  - def stale(self) -> List[ChecklistRow]  (in page order)
  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on "." into exactly two non-empty names &lt;Class>.&lt;function>, or the file, parsed with ast, has no top-level class &lt;Class> whose body holds a def or async def named &lt;function>)
  - def undecided(self) -> List[ChecklistRow]  (in page order)
  - def failing(self) -> List[ChecklistRow]  (in page order)
  - def verdict(self) -> CheckVerdict
  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.

### <a id="k02"></a>K02: Tests of the bootstrap inventory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/inventory/test_inventory.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/e2e/parity/inventory/test_inventory.py` fails only on the import of `tests.e2e.parity.inventory.inventory` or `tests.e2e.parity.inventory.item`, which K14 writes, and it reports that import. `uv run ruff check tests/e2e/parity/inventory` passes.

**Brief:**

Write the tests of the test-side inventory of what the bootstrap harness holds, before its code (K14 writes it). The inventory has three sources: the TKT rules, the commands of `command-skills.json`, and the bootstrap's scripts and workflows. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 and 2; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md); repository layout (docs/specs/03-technical/repository-layout.md#tree); platforms (docs/specs/05-non-functional/platforms.md#measure).

Write one class, `TestBootstrapInventory`, in `tests/e2e/parity/inventory/test_inventory.py`. Each test builds a small sample bootstrap in `tmp_path`:
- a few `docs/harness/rules/tkt-<n>.md` files plus `README.md`;
- a `.claude/rules/command-skills.json` with two commands;
- scripts under `.claude/scripts/a/b.py` (with the main block at column 0), `.claude/scripts/pkg/helper.py` (none), `.claude/hooks/x.py`, `.claude/skills/s/scripts/y.py` and `.github/scripts/r/z.py`;
- a nested `.py` whose main line is indented (not counted);
- `.claude/workflows/ticket-run.js`, plus a `.txt` file there.

Cover these cases:
- `rules()` gives `TKT-<n>` sorted by number: tkt-10 after tkt-2, and README.md left out.
- `commands()` gives the skills in file order.
- `scripts()` gives exactly the files with the main block at column 0 plus the `.js` workflow, as sorted POSIX paths.
- `items()` is rules, then commands, then scripts.
- An empty root gives `[]` everywhere.
- A `command-skills.json` that is not JSON, has no `commands` list, or has an entry without `skill` raises `ValueError` naming `.claude/rules/command-skills.json` (parametrise these).
- `items()` changes no byte of the sample: snapshot every file's bytes before and after.

Add one test on the real repository (root = `Path(__file__).resolve().parents[4]`). It finds 36 rules, the 14 commands of `.claude/rules/command-skills.json`, `.claude/scripts/tickets/plan.py`, `.claude/hooks/guard_git.py`, `.github/scripts/releases/close_done.py`, `.claude/workflows/ticket-plan.js` and `.claude/workflows/ticket-run.js`. Compare the rules with the number of `tkt-*.md` files rather than hard-coding 36 where you can.

Follow AGENT.md "Tests": sentence names, no mocks, no `__init__.py`, and pathlib and `encoding="utf-8"` so the tests run on Windows and macOS.

Interface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.

tests/e2e/parity/checklist/row.py
- class ChecklistRow(NamedTuple):
  - line: int  (1-based line number of the row on the page)
  - source: str  ("rule", "command" or "script")
  - item: str  ("TKT-&lt;n>"; a skill name of .claude/rules/command-skills.json such as "tickets-approve"; or a POSIX path from the repository root such as ".claude/scripts/tickets/plan.py" or ".claude/workflows/ticket-run.js")
  - feature: str  (the engine's feature that replaces it)
  - test_file: str  (POSIX path from the repository root, e.g. "tests/e2e/parity/plan/test_opening.py"; "" when none)
  - test: str  ("&lt;TestClass>.&lt;test_function>"; "" when none)
  - state: str  ("carried", "failing" or "dropped")
  - why: str  ("" when none)
  - decision: str  ("" when none)

tests/e2e/parity/checklist/checklist.py
- class ParityChecklist:
  - HEADER: ClassVar[Tuple[str, ...]] = ("Source", "Item", "Engine feature", "Test file", "Test", "State", "Why", "Decision")
  - SOURCES: ClassVar[Tuple[str, ...]] = ("rule", "command", "script")
  - STATES: ClassVar[Tuple[str, ...]] = ("carried", "failing", "dropped")
  - def __init__(self, path: Path) -> None
  - def rows(self) -> List[ChecklistRow]  (in page order)
  - Parsing: the table is the first Markdown table outside fenced code blocks (&#96;&#96;&#96; lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with "|" once left-stripped. A line is split on "|" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.
  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds "line &lt;n>" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.

tests/e2e/parity/inventory/item.py
- class InventoryItem(NamedTuple): source: str ("rule", "command" or "script"); item: str (spelt as ChecklistRow.item)

tests/e2e/parity/inventory/inventory.py
- class BootstrapInventory:
  - RULES_FOLDER: ClassVar[str] = "docs/harness/rules"
  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r"tkt-(\d+)\.md")  (fullmatch on the file name)
  - COMMANDS_FILE: ClassVar[str] = ".claude/rules/command-skills.json"
  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (".claude/scripts", ".claude/hooks", ".claude/skills", ".github/scripts")
  - WORKFLOWS_FOLDER: ClassVar[str] = ".claude/workflows"
  - MAIN_LINE: ClassVar[str] = 'if __name__ == "__main__":'
  - def __init__(self, root: Path) -> None
  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source "rule", item "TKT-&lt;n>", sorted by n as an integer; [] when the folder is missing)
  - def commands(self) -> List[InventoryItem]  (one per entry of the "commands" list of COMMANDS_FILE, source "command", item = the entry's "skill", in file order; [] when the file is missing)
  - def scripts(self) -> List[InventoryItem]  (source "script": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)
  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())
  - Reads only, with encoding="utf-8". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no "commands" list, or an entry has no non-empty string "skill".

tests/e2e/parity/check/verdict.py
- class CheckVerdict(NamedTuple):
  - missing: List[InventoryItem]  (items of the bootstrap with no row)
  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)
  - untested: List[ChecklistRow]  (rows that name no test that exists)
  - undecided: List[ChecklistRow]  (rows in the state "dropped" with an empty why or an empty decision)
  - failing: List[ChecklistRow]  (rows in the state "failing")
  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)
  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:
      missing:   "No row for {source} {item}."
      stale:     "Line {line}: {source} {item} is no item of the bootstrap."
      untested:  "Line {line}: {source} {item} names no test that exists."
      undecided: "Line {line}: {source} {item} is dropped without its why and the owner's decision."
      failing:   "Line {line}: {source} {item} fails, the engine lacks {feature}.")

tests/e2e/parity/check/check.py
- class ParityCheck:
  - PAGE: ClassVar[str] = "docs/technical/parity.md"
  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))
  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)
  - def stale(self) -> List[ChecklistRow]  (in page order)
  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on "." into exactly two non-empty names &lt;Class>.&lt;function>, or the file, parsed with ast, has no top-level class &lt;Class> whose body holds a def or async def named &lt;function>)
  - def undecided(self) -> List[ChecklistRow]  (in page order)
  - def failing(self) -> List[ChecklistRow]  (in page order)
  - def verdict(self) -> CheckVerdict
  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.

### <a id="k03"></a>K03: Tests of the parity check, the removal gate and the repository's checklist

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/check/conftest.py`
- `tests/e2e/parity/check/test_check.py`
- `tests/e2e/parity/check/test_hold.py`
- `tests/e2e/parity/check/test_repository.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/e2e/parity/check` fails only on the imports of the pinned modules `tests.e2e.parity.check.check`, `tests.e2e.parity.check.verdict`, `tests.e2e.parity.checklist.*` and `tests.e2e.parity.inventory.*`, which K13 to K15 write, and it reports them. `uv run ruff check tests/e2e/parity/check` passes.

**Brief:**

Write the tests of the parity check before its code (K15 writes it). The check compares the checklist with the inventory of the bootstrap, and holds the removal of the bootstrap while any row fails. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 to 5 and its Measure (rows with no test: 0; features lacked and not listed as dropped: 0); D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), on removal and on changing no bootstrap file; D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); platforms (docs/specs/05-non-functional/platforms.md#measure).

**`conftest.py`.** Write fixtures that build a sample root in `tmp_path`:
- two rule pages (`docs/harness/rules/tkt-1.md`, `tkt-2.md`);
- a `command-skills.json` with one command;
- one script with the main block;
- a sample test file `tests/e2e/parity/sample/test_sample.py` holding `class TestSample` with `def test_it`;
- a writer of `docs/technical/parity.md` from a list of rows. Use the 8-column `HEADER` of the interface, with the cells in backticks as on the real page.

**`test_check.py`: one class, `TestParityCheck`.** On the sample root, cover:
- A complete page gives an empty verdict that is not held.
- A rule, a command and a script with no row are each in `missing` and named by `lines()` (`No row for rule TKT-2.`). Parametrise these.
- A row whose item the inventory lacks is `stale`.
- A row with an empty test, a test file that does not exist, a class that is missing, a function that is missing, or a test not written `Class.function` is `untested`, and its line names the row's line number. Parametrise these.
- A dropped row with an empty why or decision is `undecided`. A dropped row with both is not.
- `ParityCheck(root).verdict()` builds its own reader and inventory from `PAGE`.
- A run changes no byte of any file under the sample's `.claude/`, `.github/` and `docs/`: snapshot before and after (acceptance criterion 7).

**`test_hold.py`: one class, `TestParityHold`.** Cover these cases:
- A page with one row in the state `failing` gives `held` True, and `lines()` names that row's line, item and feature in the pinned wording.
- A page whose rows are all `carried` with existing tests is not held.
- Several findings come in the pinned order.

**`test_repository.py`: one class, `TestParityRepository`.** It runs on the real repository, with root = `Path(__file__).resolve().parents[4]`, and checks:
- `docs/technical/parity.md` exists and every row is read.
- `missing()`, `stale()`, `untested()` and `undecided()` are empty. On failure, the assert message is `"\n".join(verdict.lines())`, so it names the line.
- Every row in the state `failing` names a test that is marked `pytest.mark.xfail(strict=True)`, and every `carried` row names a test that is not. Read the decorators with `ast` in a private helper of the class.
- The real check changes no byte of `.claude/` or `.github/scripts/`: snapshot by hashing each file.

This file fails until K16 writes the page: that is expected. Follow AGENT.md "Tests": sentence names, no mocks, no `__init__.py`, and pathlib with `encoding="utf-8"`.

Interface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.

tests/e2e/parity/checklist/row.py
- class ChecklistRow(NamedTuple):
  - line: int  (1-based line number of the row on the page)
  - source: str  ("rule", "command" or "script")
  - item: str  ("TKT-&lt;n>"; a skill name of .claude/rules/command-skills.json such as "tickets-approve"; or a POSIX path from the repository root such as ".claude/scripts/tickets/plan.py" or ".claude/workflows/ticket-run.js")
  - feature: str  (the engine's feature that replaces it)
  - test_file: str  (POSIX path from the repository root, e.g. "tests/e2e/parity/plan/test_opening.py"; "" when none)
  - test: str  ("&lt;TestClass>.&lt;test_function>"; "" when none)
  - state: str  ("carried", "failing" or "dropped")
  - why: str  ("" when none)
  - decision: str  ("" when none)

tests/e2e/parity/checklist/checklist.py
- class ParityChecklist:
  - HEADER: ClassVar[Tuple[str, ...]] = ("Source", "Item", "Engine feature", "Test file", "Test", "State", "Why", "Decision")
  - SOURCES: ClassVar[Tuple[str, ...]] = ("rule", "command", "script")
  - STATES: ClassVar[Tuple[str, ...]] = ("carried", "failing", "dropped")
  - def __init__(self, path: Path) -> None
  - def rows(self) -> List[ChecklistRow]  (in page order)
  - Parsing: the table is the first Markdown table outside fenced code blocks (&#96;&#96;&#96; lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with "|" once left-stripped. A line is split on "|" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.
  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds "line &lt;n>" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.

tests/e2e/parity/inventory/item.py
- class InventoryItem(NamedTuple): source: str ("rule", "command" or "script"); item: str (spelt as ChecklistRow.item)

tests/e2e/parity/inventory/inventory.py
- class BootstrapInventory:
  - RULES_FOLDER: ClassVar[str] = "docs/harness/rules"
  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r"tkt-(\d+)\.md")  (fullmatch on the file name)
  - COMMANDS_FILE: ClassVar[str] = ".claude/rules/command-skills.json"
  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (".claude/scripts", ".claude/hooks", ".claude/skills", ".github/scripts")
  - WORKFLOWS_FOLDER: ClassVar[str] = ".claude/workflows"
  - MAIN_LINE: ClassVar[str] = 'if __name__ == "__main__":'
  - def __init__(self, root: Path) -> None
  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source "rule", item "TKT-&lt;n>", sorted by n as an integer; [] when the folder is missing)
  - def commands(self) -> List[InventoryItem]  (one per entry of the "commands" list of COMMANDS_FILE, source "command", item = the entry's "skill", in file order; [] when the file is missing)
  - def scripts(self) -> List[InventoryItem]  (source "script": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)
  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())
  - Reads only, with encoding="utf-8". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no "commands" list, or an entry has no non-empty string "skill".

tests/e2e/parity/check/verdict.py
- class CheckVerdict(NamedTuple):
  - missing: List[InventoryItem]  (items of the bootstrap with no row)
  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)
  - untested: List[ChecklistRow]  (rows that name no test that exists)
  - undecided: List[ChecklistRow]  (rows in the state "dropped" with an empty why or an empty decision)
  - failing: List[ChecklistRow]  (rows in the state "failing")
  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)
  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:
      missing:   "No row for {source} {item}."
      stale:     "Line {line}: {source} {item} is no item of the bootstrap."
      untested:  "Line {line}: {source} {item} names no test that exists."
      undecided: "Line {line}: {source} {item} is dropped without its why and the owner's decision."
      failing:   "Line {line}: {source} {item} fails, the engine lacks {feature}.")

tests/e2e/parity/check/check.py
- class ParityCheck:
  - PAGE: ClassVar[str] = "docs/technical/parity.md"
  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))
  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)
  - def stale(self) -> List[ChecklistRow]  (in page order)
  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on "." into exactly two non-empty names &lt;Class>.&lt;function>, or the file, parsed with ast, has no top-level class &lt;Class> whose body holds a def or async def named &lt;function>)
  - def undecided(self) -> List[ChecklistRow]  (in page order)
  - def failing(self) -> List[ChecklistRow]  (in page order)
  - def verdict(self) -> CheckVerdict
  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.

### <a id="k04"></a>K04: Parity tests: opening, plan graph and plan approval

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/plan/conftest.py`
- `tests/e2e/parity/plan/test_opening.py`
- `tests/e2e/parity/plan/test_graph.py`
- `tests/e2e/parity/plan/test_approval.py`

**Done when:** `uv run pytest tests/e2e/parity/plan -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/plan` pass.

**Brief:**

Write the parity tests that prove, on a sample project, the engine's features that replace the bootstrap's ticket opening and planning. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first to learn what it does: its rule page `docs/harness/rules/tkt-<n>.md` or its script. Then find the engine's feature that does the same in `src/hscaffold/` and prove it.

Hints, check them in the code:
- `hscaffold.module.ticket.opening` (the ticket folder and `TICKET.md`);
- `hscaffold.module.ticket.plan.planning.TicketPlanning`;
- `hscaffold.engine.orchestrator.run.graph.graph.TaskGraph` (`validate`, `waves`) and `hscaffold.model.engine.orchestrator.run.graph.task.task.PlanTask`;
- `hscaffold.module.ticket.approval`;
- `hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection`;
- the `hscaffold spec check` IDs check in `hscaffold.module.spec`.

Rules:
- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), and uses stand-ins for any AI tool or host, never a real one or the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- Skip with `pytest.skip` naming the tool when `git` is missing.
- An item the engine has no feature for still gets its test, written against the behaviour the item needs and marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-3`` and ``tickets-approve``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/plan/conftest.py: the fixtures of the sample projects.
tests/e2e/parity/plan/test_opening.py
- class TestOpeningParity: items TKT-1, TKT-2, .claude/skills/ticket/scripts/check_ticket.py, .claude/skills/ticket/scripts/spec_ids.py, .claude/scripts/tickets/ticket_refs.py
tests/e2e/parity/plan/test_graph.py
- class TestPlanGraphParity: items .claude/skills/ticket/scripts/check_plan.py, .claude/skills/ticket/scripts/check_plan_paths.py, .claude/scripts/tickets/plan.py
tests/e2e/parity/plan/test_approval.py
- class TestPlanApprovalParity: items TKT-3, TKT-8, tickets-approve, .claude/workflows/ticket-plan.js, .claude/scripts/tickets/planning/planner_facts.py

### <a id="k05"></a>K05: Parity tests: waves, worktrees and hand-offs, fix routing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/run/conftest.py`
- `tests/e2e/parity/run/test_wave.py`
- `tests/e2e/parity/run/test_worktree.py`
- `tests/e2e/parity/run/test_fix.py`

**Done when:** `uv run pytest tests/e2e/parity/run -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/run` pass.

**Brief:**

Write the parity tests that prove, on a sample project, the engine's features that replace the bootstrap's ticket run. That covers the waves, the re-run that continues, the worktrees and their hand-offs, one commit per ticket, the clean-up, and blocking files sent back to their owner. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first to learn what it does: its rule page `docs/harness/rules/tkt-<n>.md` or its script. Then find the engine's feature that does the same and prove it.

Hints, check them in the code:
- `hscaffold.engine.orchestrator.run.graph.graph.TaskGraph.waves`;
- `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder` (resume);
- `hscaffold.module.ticket.run.run.TicketRun`;
- `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder` (`create`, `remove_all`);
- `hscaffold.engine.orchestrator.worktree.handoff.handoff.HandoffFile` (`save`, `integrate`);
- `hscaffold.engine.orchestrator.worktree.ownership.ownership.FileOwnership`;
- `hscaffold.engine.orchestrator.worktree.keep.keep.WorktreeKeep`;
- `hscaffold.module.ticket.finish` (one commit of the ticket's files);
- `hscaffold.engine.orchestrator.fix.router.router.FixRouter`.

Rules:
- Each test builds the smallest temporary Git project its item needs in `tmp_path` (shared fixtures in `conftest.py`), and uses stand-ins for any AI tool or host, never a real one or the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- Skip with `pytest.skip` naming the tool when `git` is missing.
- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).
- Coroutines run through `asyncio.run`, never an async test (`async-test` rule).

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-5`` and ``ticket-tree-diff``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/run/conftest.py: the fixtures of the sample projects.
tests/e2e/parity/run/test_wave.py
- class TestWaveParity: items TKT-4, TKT-11, .claude/workflows/ticket-run.js
tests/e2e/parity/run/test_worktree.py
- class TestWorktreeParity: items TKT-5, TKT-27, .claude/scripts/tickets/ticket_tree.py, ticket-tree-diff
tests/e2e/parity/run/test_fix.py
- class TestFixParity: items TKT-19

### <a id="k06"></a>K06: Parity tests: done check, review and push approval

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/review/conftest.py`
- `tests/e2e/parity/review/test_done.py`
- `tests/e2e/parity/review/test_review.py`
- `tests/e2e/parity/review/test_push.py`

**Done when:** `uv run pytest tests/e2e/parity/review -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/review` pass.

**Brief:**

Write the parity tests that prove, on a sample project, the engine's features that replace the bootstrap's done check, review, explanation documents and push approval. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first to learn what it does: its rule page `docs/harness/rules/tkt-<n>.md` or its script. Then find the engine's feature that does the same and prove it.

Hints, check them in the code:
- `hscaffold.module.ticket.done.check.check.DoneCheck`;
- `hscaffold.model.module.ticket.verdict.record.record.VerdictRecord` and `hscaffold.module.ticket.verdict`;
- `hscaffold.module.ticket.review.review.TicketReview` and `hscaffold.module.ticket.review.panel.panel.ReviewPanel` (blocking and follow-up findings, one full round, then confirmations);
- `hscaffold.module.ticket.push` (the person's push approval; nothing committed before it);
- `hscaffold.module.ticket.agent` (the explainer's `EXPLAIN.md` and `IMPLEMENTATION.md`).

Rules:
- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), with stand-in reviewers or AI tools, never a real one or the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- Skip with `pytest.skip` naming the tool when `git` is missing.
- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).
- Coroutines run through `asyncio.run`.

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/review/conftest.py: the fixtures of the sample projects.
tests/e2e/parity/review/test_done.py
- class TestDoneParity: items TKT-6, .claude/scripts/tickets/checks.py, .claude/scripts/verification/verification.py
tests/e2e/parity/review/test_review.py
- class TestReviewParity: items TKT-12, TKT-14
tests/e2e/parity/review/test_push.py
- class TestPushParity: items TKT-18

### <a id="k07"></a>K07: Parity tests: start rule, groups and the verified assignee

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/start/conftest.py`
- `tests/e2e/parity/start/test_rule.py`
- `tests/e2e/parity/start/test_group.py`
- `tests/e2e/parity/start/test_assignee.py`

**Done when:** `uv run pytest tests/e2e/parity/start -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/start` pass.

**Brief:**

Write the parity tests that prove, on a sample project and roadmap, the engine's features that replace these parts of the bootstrap:
- several tickets at once and the start rule;
- the one definition of done and commands that can run again;
- groups of tickets;
- the verified assignee;
- the commands of `tickets.py`.

Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md`, its skill in `.claude/skills/<skill>/` and `.claude/rules/command-skills.json`, or its script. Then find the engine's feature that does the same.

Hints, check them in the code:
- `hscaffold.module.ticket.start.rule.rule.StartRule` (`judge`);
- `hscaffold.module.ticket.start.rule.assignee.assignee.StartAssignee`;
- `hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning` and `hscaffold.module.ticket.group.run.run.TicketGroupRun`;
- `hscaffold.module.ticket.assignee.assignee.TicketAssignee`;
- `hscaffold.command.claim` and `hscaffold.command.whoami`;
- `hscaffold.command.ticket.ticket`;
- the done tickets of the start rule.

Rules:
- Each test builds the smallest temporary project and roadmap its item needs in `tmp_path` (shared fixtures in `conftest.py`), with stand-in hosts and project tools, never the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- Skip with `pytest.skip` naming the tool when `git` is missing.
- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).
- Coroutines run through `asyncio.run`.

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-16`` and ``tickets-check``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/start/conftest.py: the fixtures of the sample projects and roadmaps.
tests/e2e/parity/start/test_rule.py
- class TestStartRuleParity: items TKT-16, TKT-23, tickets-check
tests/e2e/parity/start/test_group.py
- class TestGroupParity: items TKT-20, tickets-list, tickets-setup, .claude/scripts/tickets/tickets.py
tests/e2e/parity/start/test_assignee.py
- class TestAssigneeParity: items TKT-36, tickets-claim

### <a id="k08"></a>K08: Parity tests: progress, timings and tiers, efficiency, throttle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/progress/conftest.py`
- `tests/e2e/parity/progress/test_report.py`
- `tests/e2e/parity/progress/test_timing.py`
- `tests/e2e/parity/progress/test_efficiency.py`
- `tests/e2e/parity/progress/test_throttle.py`

**Done when:** `uv run pytest tests/e2e/parity/progress -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/progress` pass.

**Brief:**

Write the parity tests that prove, on a sample project and run, the engine's features that replace these parts of the bootstrap:
- the models and cost tiers;
- progress every 2 minutes;
- elapsed time and tokens;
- the efficiency report;
- the one API throttle;
- the bootstrap's reports scripts.

Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md`, its skill and its `command-skills.json` entry, or its script. Then find the engine's feature that does the same.

Hints, check them in the code:
- `hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder` (`tier_for`, `turn_limit`);
- `hscaffold.engine.orchestrator.run.progress.progress.ProgressReporter` and `hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge`;
- `hscaffold.core.terminal.progress.report.ProgressReportPrinter`;
- `hscaffold.module.ticket.timing.step.step.TicketSteps` and `hscaffold.module.ticket.timing`;
- `hscaffold.module.rule.efficiency`;
- `hscaffold.module.rule.budget`;
- the engine's `LimitGate` (search `class LimitGate`).

Rules:
- Each test builds the smallest temporary project or recorded run its item needs in `tmp_path` (shared fixtures in `conftest.py`), with a clock set in the test and stand-in agents, never a real tool or the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).
- Coroutines run through `asyncio.run`.

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-9`` and ``progress-stop``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/progress/conftest.py: the fixtures of the sample projects and runs.
tests/e2e/parity/progress/test_report.py
- class TestProgressParity: items TKT-9, progress-review, progress-stop, .claude/scripts/reports/progress.py, .claude/scripts/reports/statusline.py
tests/e2e/parity/progress/test_timing.py
- class TestTimingParity: items TKT-7, TKT-10
tests/e2e/parity/progress/test_efficiency.py
- class TestEfficiencyParity: items TKT-30, .claude/scripts/reports/efficiency.py, .claude/scripts/reports/roadmap_gantt.py
tests/e2e/parity/progress/test_throttle.py
- class TestThrottleParity: items TKT-35, .claude/hooks/throttle.py

### <a id="k09"></a>K09: Parity tests: GitFlow, branches, board, publication and release

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/git/conftest.py`
- `tests/e2e/parity/git/test_flow.py`
- `tests/e2e/parity/git/test_branch.py`
- `tests/e2e/parity/git/test_board.py`
- `tests/e2e/parity/git/test_publish.py`
- `tests/e2e/parity/git/test_release.py`

**Done when:** `uv run pytest tests/e2e/parity/git -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/git` pass.

**Brief:**

Write the parity tests that prove, on a sample Git project with stand-in hosts, the engine's features that replace these parts of the bootstrap:
- GitFlow on the host;
- the branch verdicts, prune and sync;
- the board;
- pushing with automerge;
- the release that reaches master by itself.

Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md`, its skill and its `command-skills.json` entry, or its script or hook. Then find the engine's feature that does the same.

Hints, check them in the code:
- `hscaffold.module.board.branch`, `.board`, `.publication`, `.release`, `.sync`, `.move` and `.column`;
- the Git guard hooks of `hscaffold.module.rule.hook`;
- `hscaffold.command.board`;
- the stand-in Git host and project tools the contract tests already use.

Rules:
- Each test builds the smallest temporary Git repository (with a bare remote in `tmp_path` where a push is needed) its item needs (shared fixtures in `conftest.py`), never a real host or the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- Skip with `pytest.skip` naming the tool when `git` is missing.
- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).
- Coroutines run through `asyncio.run`.

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-25`` and ``tickets-prune``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/git/conftest.py: the fixtures of the sample repositories and stand-in hosts.
tests/e2e/parity/git/test_flow.py
- class TestGitFlowParity: items TKT-15, .claude/scripts/github/gitflow.py, .claude/scripts/github/tidy_staged.py, .claude/hooks/guard_git.py
tests/e2e/parity/git/test_branch.py
- class TestBranchParity: items TKT-25, tickets-branches, tickets-prune, tickets-sync, .claude/hooks/session/sync_branches.py
tests/e2e/parity/git/test_board.py
- class TestBoardParity: items TKT-17, board-bootstrap, board-refresh, .claude/scripts/github/board.py
tests/e2e/parity/git/test_publish.py
- class TestPublishParity: items TKT-28, publish-branch, .claude/scripts/github/publish.py
tests/e2e/parity/git/test_release.py
- class TestReleaseParity: items TKT-26, .github/scripts/releases/close_done.py

### <a id="k10"></a>K10: Parity tests: hooks, enforcers, command skills and harness conventions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/hook/conftest.py`
- `tests/e2e/parity/hook/test_hook.py`
- `tests/e2e/parity/hook/test_enforcer.py`
- `tests/e2e/parity/hook/test_skill.py`
- `tests/e2e/parity/hook/test_convention.py`

**Done when:** `uv run pytest tests/e2e/parity/hook -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/hook` pass.

**Brief:**

Write the parity tests that prove, on a sample project, the engine's features that replace these parts of the bootstrap:
- the hooks that format and check before hand-back, and the ownership guard;
- the enforcers of every rule and the lessons;
- every command the person runs being a skill;
- the code following AGENT.md;
- scripts that run anywhere (no local `develop`, shallow checkout, no GitHub);
- the layout rewrite script.

Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md` or its script or hook. Then find the engine's feature that does the same.

Hints, check them in the code:
- `hscaffold.module.rule.hook` (formatting, the touched checks, and `hscaffold.module.rule.hook.guard.ownership.ownership.GuardOwnershipHook`);
- `hscaffold.module.rule.enforcer`, `hscaffold.module.rule.index` and `hscaffold.module.rule.check`;
- `hscaffold.extension.adapter.ai.tool.AiToolAdapter.command_files` and `commands` (a skill per command);
- `hscaffold.extension.pack.python.python.PythonPack.rules` (the code rules);
- the start rule's done tickets on a shallow clone with no local `develop`.

Rules:
- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), with stand-ins, never the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- Skip with `pytest.skip` naming the tool when `git` is missing.
- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).
- Coroutines run through `asyncio.run`.

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-13`` and ``.claude/hooks/format_edited.py``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/hook/conftest.py: the fixtures of the sample projects.
tests/e2e/parity/hook/test_hook.py
- class TestHookParity: items TKT-13, .claude/hooks/format_edited.py, .claude/hooks/check_touched.py, .claude/hooks/guard_ownership.py
tests/e2e/parity/hook/test_enforcer.py
- class TestEnforcerParity: items TKT-22, .claude/scripts/reports/lessons.py
tests/e2e/parity/hook/test_skill.py
- class TestSkillParity: items TKT-34
tests/e2e/parity/hook/test_convention.py
- class TestConventionParity: items TKT-24, TKT-33, .claude/scripts/layout/rewrite_ticket_documents.py

### <a id="k11"></a>K11: Parity tests: CI roles, agent-team workers, repair and screens

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/team/conftest.py`
- `tests/e2e/parity/team/test_role.py`
- `tests/e2e/parity/team/test_worker.py`
- `tests/e2e/parity/team/test_repair.py`
- `tests/e2e/parity/team/test_screen.py`

**Done when:** `uv run pytest tests/e2e/parity/team -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/team` pass.

**Brief:**

Write the parity tests that prove, on a sample project, the engine's features that replace these parts of the bootstrap. Some of these rules are dormant in this repository but are features of the bootstrap all the same:
- the CI agent team: each agent acting as its role, and workers committing on their own branches;
- its work contract, worker scripts and repair assignments;
- the front-end screens tested with Playwright.

Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 3 and 4: no row is dropped silently. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md` or its script or hook, and `.claude/roles.json`. Then search `src/hscaffold/` for the engine's feature that does the same. Hints, to check:
- role guards in `hscaffold.module.rule.hook`;
- worktrees and hand-offs in `hscaffold.engine.orchestrator.worktree`;
- the screens check of `hscaffold.module.spec` (`hscaffold spec gui check`).

Rules:
- No owner's decision drops any of these items. So an item the engine has no feature for still gets its test, written against the behaviour the item needs and marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).
- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), never the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- Skip with `pytest.skip` naming the tool when `git` is missing.
- Coroutines run through `asyncio.run`.

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/team/conftest.py: the fixtures of the sample projects.
tests/e2e/parity/team/test_role.py
- class TestRoleParity: items TKT-31, .claude/hooks/guard_role.py
tests/e2e/parity/team/test_worker.py
- class TestWorkerParity: items TKT-32, .claude/scripts/team/worker_checks.py, .claude/scripts/team/worker_handoff.py, .claude/scripts/team/worker_worktrees.py, .claude/scripts/contracts/work_contract.py
tests/e2e/parity/team/test_repair.py
- class TestRepairParity: items .claude/scripts/repair/repair.py
tests/e2e/parity/team/test_screen.py
- class TestScreenParity: items TKT-21

### <a id="k12"></a>K12: Parity tests: READMEs, phase graphs and document icons

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/doc/conftest.py`
- `tests/e2e/parity/doc/test_readme.py`
- `tests/e2e/parity/doc/test_icon.py`

**Done when:** `uv run pytest tests/e2e/parity/doc -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/doc` pass.

**Brief:**

Write the parity tests that prove, on a sample project, the engine's features that replace these parts of the bootstrap:
- every README explained like the root one, with its code graph drawn only when a phase ends;
- the icons of the generated documents.

Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).

Read each bootstrap item first: its rule page `docs/harness/rules/tkt-29.md` or its script. Then find the engine's feature that does the same.

Hints, check them in the code:
- `hscaffold.module.ticket.phase` (graphs drawn once when a phase ends, never by a ticket step);
- `hscaffold.module.document.icon`, `hscaffold.module.document.heading` and `hscaffold.module.document.legend`.

Rules:
- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), with stand-ins for any graph drawer or tool, never the network.
- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.
- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason="The engine lacks <feature>.")`. Never invent an engine feature (TKT-8).
- Coroutines run through `asyncio.run`.

Follow AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.

Interface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly "Proves the parity row of ``<item>``." (several items: "Proves the parity rows of ``TKT-29`` and ``.claude/scripts/docs/readmes.py``."), with the item spelt as BootstrapInventory spells it (TKT-&lt;n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason="The engine lacks &lt;feature>.").

tests/e2e/parity/doc/conftest.py: the fixtures of the sample projects.
tests/e2e/parity/doc/test_readme.py
- class TestReadmeParity: items TKT-29, .claude/scripts/docs/readmes.py
tests/e2e/parity/doc/test_icon.py
- class TestIconParity: items .claude/scripts/docs/icons.py

### <a id="k13"></a>K13: The checklist reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/checklist/row.py`
- `tests/e2e/parity/checklist/checklist.py`

**Done when:** `uv run pytest tests/e2e/parity/checklist -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/checklist` pass, and `uv run ruff format --check tests/e2e/parity/checklist` passes.

**Brief:**

Write the test-side reader of the parity checklist page, exactly to the pinned interface, so that the tests of K01 pass. The page is the Markdown table of `docs/technical/parity.md`, one row per item of the bootstrap. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 and 2; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): the reader only reads.

Write `ChecklistRow` in `row.py` and `ParityChecklist` in `checklist.py`, as the T9.15 helpers of `tests/e2e/benchmark/` are written:
- one class per file, standard library only, nothing at module level but imports, classes and `__all__`;
- `from __future__ import annotations` first, and import group comments;
- Google docstrings on every class and method, with `Attributes:`, `Args:`, `Returns:` and `Raises:`;
- British English;
- `typing` generics, never `Any`, `object` or `|`;
- `encoding="utf-8"`, and no em dash.

The `ValueError` messages are full sentences ending with a full stop. A row error reads, for example, `Line 12 of docs/technical/parity.md: unknown state 'done'. Must be carried, failing or dropped.` Write one sentence per source line, the first line ending with `# noqa: E501` (AGENT.md Messages).

Do not touch the tests of K01.

Interface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.

tests/e2e/parity/checklist/row.py
- class ChecklistRow(NamedTuple):
  - line: int  (1-based line number of the row on the page)
  - source: str  ("rule", "command" or "script")
  - item: str  ("TKT-&lt;n>"; a skill name of .claude/rules/command-skills.json such as "tickets-approve"; or a POSIX path from the repository root such as ".claude/scripts/tickets/plan.py" or ".claude/workflows/ticket-run.js")
  - feature: str  (the engine's feature that replaces it)
  - test_file: str  (POSIX path from the repository root, e.g. "tests/e2e/parity/plan/test_opening.py"; "" when none)
  - test: str  ("&lt;TestClass>.&lt;test_function>"; "" when none)
  - state: str  ("carried", "failing" or "dropped")
  - why: str  ("" when none)
  - decision: str  ("" when none)

tests/e2e/parity/checklist/checklist.py
- class ParityChecklist:
  - HEADER: ClassVar[Tuple[str, ...]] = ("Source", "Item", "Engine feature", "Test file", "Test", "State", "Why", "Decision")
  - SOURCES: ClassVar[Tuple[str, ...]] = ("rule", "command", "script")
  - STATES: ClassVar[Tuple[str, ...]] = ("carried", "failing", "dropped")
  - def __init__(self, path: Path) -> None
  - def rows(self) -> List[ChecklistRow]  (in page order)
  - Parsing: the table is the first Markdown table outside fenced code blocks (&#96;&#96;&#96; lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with "|" once left-stripped. A line is split on "|" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.
  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds "line &lt;n>" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.

tests/e2e/parity/inventory/item.py
- class InventoryItem(NamedTuple): source: str ("rule", "command" or "script"); item: str (spelt as ChecklistRow.item)

tests/e2e/parity/inventory/inventory.py
- class BootstrapInventory:
  - RULES_FOLDER: ClassVar[str] = "docs/harness/rules"
  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r"tkt-(\d+)\.md")  (fullmatch on the file name)
  - COMMANDS_FILE: ClassVar[str] = ".claude/rules/command-skills.json"
  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (".claude/scripts", ".claude/hooks", ".claude/skills", ".github/scripts")
  - WORKFLOWS_FOLDER: ClassVar[str] = ".claude/workflows"
  - MAIN_LINE: ClassVar[str] = 'if __name__ == "__main__":'
  - def __init__(self, root: Path) -> None
  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source "rule", item "TKT-&lt;n>", sorted by n as an integer; [] when the folder is missing)
  - def commands(self) -> List[InventoryItem]  (one per entry of the "commands" list of COMMANDS_FILE, source "command", item = the entry's "skill", in file order; [] when the file is missing)
  - def scripts(self) -> List[InventoryItem]  (source "script": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)
  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())
  - Reads only, with encoding="utf-8". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no "commands" list, or an entry has no non-empty string "skill".

tests/e2e/parity/check/verdict.py
- class CheckVerdict(NamedTuple):
  - missing: List[InventoryItem]  (items of the bootstrap with no row)
  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)
  - untested: List[ChecklistRow]  (rows that name no test that exists)
  - undecided: List[ChecklistRow]  (rows in the state "dropped" with an empty why or an empty decision)
  - failing: List[ChecklistRow]  (rows in the state "failing")
  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)
  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:
      missing:   "No row for {source} {item}."
      stale:     "Line {line}: {source} {item} is no item of the bootstrap."
      untested:  "Line {line}: {source} {item} names no test that exists."
      undecided: "Line {line}: {source} {item} is dropped without its why and the owner's decision."
      failing:   "Line {line}: {source} {item} fails, the engine lacks {feature}.")

tests/e2e/parity/check/check.py
- class ParityCheck:
  - PAGE: ClassVar[str] = "docs/technical/parity.md"
  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))
  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)
  - def stale(self) -> List[ChecklistRow]  (in page order)
  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on "." into exactly two non-empty names &lt;Class>.&lt;function>, or the file, parsed with ast, has no top-level class &lt;Class> whose body holds a def or async def named &lt;function>)
  - def undecided(self) -> List[ChecklistRow]  (in page order)
  - def failing(self) -> List[ChecklistRow]  (in page order)
  - def verdict(self) -> CheckVerdict
  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.

### <a id="k14"></a>K14: The bootstrap inventory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/inventory/item.py`
- `tests/e2e/parity/inventory/inventory.py`

**Done when:** `uv run pytest tests/e2e/parity/inventory -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check tests/e2e/parity/inventory` and `uv run ruff format --check tests/e2e/parity/inventory` pass.

**Brief:**

Write the test-side inventory of what the bootstrap harness holds, exactly to the pinned interface, so that the tests of K02 pass. It has three sources: the TKT rules (`docs/harness/rules/tkt-<n>.md`), the commands of `.claude/rules/command-skills.json`, and the bootstrap's scripts and workflows. The scripts are every command file with its `if __name__ == "__main__":` block under `.claude/scripts/`, `.claude/hooks/`, `.claude/skills/` and `.github/scripts/`, and the workflows are the `.js` files of `.claude/workflows/`. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 and 2; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): it reads only and changes no file of the bootstrap; platforms (docs/specs/05-non-functional/platforms.md#measure): POSIX item paths on Windows too (`Path.as_posix()`), and files read with `encoding="utf-8"` and `splitlines()`.

Write `InventoryItem` in `item.py` and `BootstrapInventory` in `inventory.py`, as the T9.15 helpers of `tests/e2e/benchmark/` are written:
- one class per file, standard library only (`json`, `re`, `pathlib`), nothing at module level but imports, classes and `__all__`;
- `from __future__ import annotations` first, and import group comments;
- Google docstrings on every class and method;
- British English;
- `typing` generics, never `Any`, `object` or `|`; read the raw JSON into a `Dict[str, JsonValue]`-like structure without `Any`.

The `ValueError` messages are full sentences that name `.claude/rules/command-skills.json`, one sentence per source line.

Do not touch the tests of K02.

Interface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.

tests/e2e/parity/checklist/row.py
- class ChecklistRow(NamedTuple):
  - line: int  (1-based line number of the row on the page)
  - source: str  ("rule", "command" or "script")
  - item: str  ("TKT-&lt;n>"; a skill name of .claude/rules/command-skills.json such as "tickets-approve"; or a POSIX path from the repository root such as ".claude/scripts/tickets/plan.py" or ".claude/workflows/ticket-run.js")
  - feature: str  (the engine's feature that replaces it)
  - test_file: str  (POSIX path from the repository root, e.g. "tests/e2e/parity/plan/test_opening.py"; "" when none)
  - test: str  ("&lt;TestClass>.&lt;test_function>"; "" when none)
  - state: str  ("carried", "failing" or "dropped")
  - why: str  ("" when none)
  - decision: str  ("" when none)

tests/e2e/parity/checklist/checklist.py
- class ParityChecklist:
  - HEADER: ClassVar[Tuple[str, ...]] = ("Source", "Item", "Engine feature", "Test file", "Test", "State", "Why", "Decision")
  - SOURCES: ClassVar[Tuple[str, ...]] = ("rule", "command", "script")
  - STATES: ClassVar[Tuple[str, ...]] = ("carried", "failing", "dropped")
  - def __init__(self, path: Path) -> None
  - def rows(self) -> List[ChecklistRow]  (in page order)
  - Parsing: the table is the first Markdown table outside fenced code blocks (&#96;&#96;&#96; lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with "|" once left-stripped. A line is split on "|" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.
  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds "line &lt;n>" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.

tests/e2e/parity/inventory/item.py
- class InventoryItem(NamedTuple): source: str ("rule", "command" or "script"); item: str (spelt as ChecklistRow.item)

tests/e2e/parity/inventory/inventory.py
- class BootstrapInventory:
  - RULES_FOLDER: ClassVar[str] = "docs/harness/rules"
  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r"tkt-(\d+)\.md")  (fullmatch on the file name)
  - COMMANDS_FILE: ClassVar[str] = ".claude/rules/command-skills.json"
  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (".claude/scripts", ".claude/hooks", ".claude/skills", ".github/scripts")
  - WORKFLOWS_FOLDER: ClassVar[str] = ".claude/workflows"
  - MAIN_LINE: ClassVar[str] = 'if __name__ == "__main__":'
  - def __init__(self, root: Path) -> None
  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source "rule", item "TKT-&lt;n>", sorted by n as an integer; [] when the folder is missing)
  - def commands(self) -> List[InventoryItem]  (one per entry of the "commands" list of COMMANDS_FILE, source "command", item = the entry's "skill", in file order; [] when the file is missing)
  - def scripts(self) -> List[InventoryItem]  (source "script": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)
  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())
  - Reads only, with encoding="utf-8". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no "commands" list, or an entry has no non-empty string "skill".

tests/e2e/parity/check/verdict.py
- class CheckVerdict(NamedTuple):
  - missing: List[InventoryItem]  (items of the bootstrap with no row)
  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)
  - untested: List[ChecklistRow]  (rows that name no test that exists)
  - undecided: List[ChecklistRow]  (rows in the state "dropped" with an empty why or an empty decision)
  - failing: List[ChecklistRow]  (rows in the state "failing")
  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)
  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:
      missing:   "No row for {source} {item}."
      stale:     "Line {line}: {source} {item} is no item of the bootstrap."
      untested:  "Line {line}: {source} {item} names no test that exists."
      undecided: "Line {line}: {source} {item} is dropped without its why and the owner's decision."
      failing:   "Line {line}: {source} {item} fails, the engine lacks {feature}.")

tests/e2e/parity/check/check.py
- class ParityCheck:
  - PAGE: ClassVar[str] = "docs/technical/parity.md"
  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))
  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)
  - def stale(self) -> List[ChecklistRow]  (in page order)
  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on "." into exactly two non-empty names &lt;Class>.&lt;function>, or the file, parsed with ast, has no top-level class &lt;Class> whose body holds a def or async def named &lt;function>)
  - def undecided(self) -> List[ChecklistRow]  (in page order)
  - def failing(self) -> List[ChecklistRow]  (in page order)
  - def verdict(self) -> CheckVerdict
  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.

### <a id="k15"></a>K15: The parity check and its verdict

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K13](#k13), [K14](#k14) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/check/verdict.py`
- `tests/e2e/parity/check/check.py`

**Done when:** `uv run pytest tests/e2e/parity/check/test_check.py tests/e2e/parity/check/test_hold.py tests/e2e/parity/checklist tests/e2e/parity/inventory -n 2` passes. `uv run pytest tests/engine/orchestrator/pack -n 2` passes unchanged (D47). `uv run pytest tests/convention -n 2`, `uv run ruff check tests/e2e/parity/check` and `uv run ruff format --check tests/e2e/parity/check/check.py tests/e2e/parity/check/verdict.py` pass.

**Brief:**

Write the parity check and its verdict, exactly to the pinned interface, so that the sample tests of K03 pass (`test_check.py`, `test_hold.py`). The check compares the checklist (K13's `ParityChecklist`) with the inventory (K14's `BootstrapInventory`). It names every item with no row, every stale row, every row with no test that exists, and every dropped row without its why and decision. It holds the removal of the bootstrap while any row fails, naming the failing rows. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 2 to 5 and its Measure; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): the removal is held while a row fails, and the check changes no file of the bootstrap. It reads only, and finds tests with `ast.parse` of the file's text, never by importing it. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): no file of `src/` changes.

Write `CheckVerdict` in `verdict.py` and `ParityCheck` in `check.py`, as the T9.15 helpers of `tests/e2e/benchmark/` are written:
- one class per file, standard library only, nothing at module level but imports, classes and `__all__`;
- `from __future__ import annotations` first, and import group comments;
- Google docstrings on every class and method;
- British English;
- `typing` generics, never `Any`, `object` or `|`.

`lines()` returns the pinned wording exactly.

`tests/e2e/parity/check/test_repository.py` reads the real `docs/technical/parity.md`, which K16 writes later, so it is expected to fail now. Do not touch the tests of K03.

Interface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.

tests/e2e/parity/checklist/row.py
- class ChecklistRow(NamedTuple):
  - line: int  (1-based line number of the row on the page)
  - source: str  ("rule", "command" or "script")
  - item: str  ("TKT-&lt;n>"; a skill name of .claude/rules/command-skills.json such as "tickets-approve"; or a POSIX path from the repository root such as ".claude/scripts/tickets/plan.py" or ".claude/workflows/ticket-run.js")
  - feature: str  (the engine's feature that replaces it)
  - test_file: str  (POSIX path from the repository root, e.g. "tests/e2e/parity/plan/test_opening.py"; "" when none)
  - test: str  ("&lt;TestClass>.&lt;test_function>"; "" when none)
  - state: str  ("carried", "failing" or "dropped")
  - why: str  ("" when none)
  - decision: str  ("" when none)

tests/e2e/parity/checklist/checklist.py
- class ParityChecklist:
  - HEADER: ClassVar[Tuple[str, ...]] = ("Source", "Item", "Engine feature", "Test file", "Test", "State", "Why", "Decision")
  - SOURCES: ClassVar[Tuple[str, ...]] = ("rule", "command", "script")
  - STATES: ClassVar[Tuple[str, ...]] = ("carried", "failing", "dropped")
  - def __init__(self, path: Path) -> None
  - def rows(self) -> List[ChecklistRow]  (in page order)
  - Parsing: the table is the first Markdown table outside fenced code blocks (&#96;&#96;&#96; lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with "|" once left-stripped. A line is split on "|" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.
  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds "line &lt;n>" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.

tests/e2e/parity/inventory/item.py
- class InventoryItem(NamedTuple): source: str ("rule", "command" or "script"); item: str (spelt as ChecklistRow.item)

tests/e2e/parity/inventory/inventory.py
- class BootstrapInventory:
  - RULES_FOLDER: ClassVar[str] = "docs/harness/rules"
  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r"tkt-(\d+)\.md")  (fullmatch on the file name)
  - COMMANDS_FILE: ClassVar[str] = ".claude/rules/command-skills.json"
  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (".claude/scripts", ".claude/hooks", ".claude/skills", ".github/scripts")
  - WORKFLOWS_FOLDER: ClassVar[str] = ".claude/workflows"
  - MAIN_LINE: ClassVar[str] = 'if __name__ == "__main__":'
  - def __init__(self, root: Path) -> None
  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source "rule", item "TKT-&lt;n>", sorted by n as an integer; [] when the folder is missing)
  - def commands(self) -> List[InventoryItem]  (one per entry of the "commands" list of COMMANDS_FILE, source "command", item = the entry's "skill", in file order; [] when the file is missing)
  - def scripts(self) -> List[InventoryItem]  (source "script": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)
  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())
  - Reads only, with encoding="utf-8". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no "commands" list, or an entry has no non-empty string "skill".

tests/e2e/parity/check/verdict.py
- class CheckVerdict(NamedTuple):
  - missing: List[InventoryItem]  (items of the bootstrap with no row)
  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)
  - untested: List[ChecklistRow]  (rows that name no test that exists)
  - undecided: List[ChecklistRow]  (rows in the state "dropped" with an empty why or an empty decision)
  - failing: List[ChecklistRow]  (rows in the state "failing")
  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)
  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:
      missing:   "No row for {source} {item}."
      stale:     "Line {line}: {source} {item} is no item of the bootstrap."
      untested:  "Line {line}: {source} {item} names no test that exists."
      undecided: "Line {line}: {source} {item} is dropped without its why and the owner's decision."
      failing:   "Line {line}: {source} {item} fails, the engine lacks {feature}.")

tests/e2e/parity/check/check.py
- class ParityCheck:
  - PAGE: ClassVar[str] = "docs/technical/parity.md"
  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))
  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)
  - def stale(self) -> List[ChecklistRow]  (in page order)
  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on "." into exactly two non-empty names &lt;Class>.&lt;function>, or the file, parsed with ast, has no top-level class &lt;Class> whose body holds a def or async def named &lt;function>)
  - def undecided(self) -> List[ChecklistRow]  (in page order)
  - def failing(self) -> List[ChecklistRow]  (in page order)
  - def verdict(self) -> CheckVerdict
  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.

### <a id="k16"></a>K16: The parity checklist page in docs/technical/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`
- `docs/technical/index.md`
- `docs/technical/README.md`
- `mkdocs.yml`
- `tests/layout/documentation/test_site.py`

**Done when:** `uv run pytest tests/e2e/parity tests/layout/documentation -n 2` passes (strict xfails allowed). Every row of `docs/technical/parity.md` names an existing test, and `tests/e2e/parity/check/test_repository.py` passes. `python3 .claude/scripts/docs/readmes.py check --folder docs/technical` prints nothing.

**Brief:**

Write the parity checklist of the bootstrap harness as a new technical page, `docs/technical/parity.md`, and list it wherever the documentation requires. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 to 5 and its Measure; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md); D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); the architecture (docs/technical/architecture.md), whose layers the feature cells name; platforms (docs/specs/05-non-functional/platforms.md#measure).

**The page** follows the shape of its sibling pages: a `# ` title, then prose in plain British English with no em dash. Write these sections:
- What the checklist is: the three sources, and the D34 removal it guards.
- How the check reads it: `tests/e2e/parity/check/check.py`, `uv run pytest tests/e2e/parity -n 2`.
- How the removal is held: any `failing` row, or any missing, stale, untested or undecided row, holds it and is named.
- The checklist table.
- A list of the rows that fail today, with what the engine lacks for each.

**The table** has exactly this header, the one table on the page with it:

`| Source | Item | Engine feature | Test file | Test | State | Why | Decision |`

Write one row per item of `BootstrapInventory(root).items()`, in that order. List them with `uv run python -c "from pathlib import Path; from tests.e2e.parity.inventory.inventory import BootstrapInventory; [print(i.source, i.item) for i in BootstrapInventory(Path('.')).items()]"`. In each row:
- Source is `rule`, `command` or `script`, and Item is spelt as the inventory spells it, in backticks.
- Engine feature names the engine class that replaces it, as a dotted `hscaffold....` name in backticks that imports, since `tests/layout/documentation/technical/test_link.py` imports it.
- Test file is the backticked POSIX path of the test file, and Test is the backticked `TestClass.test_function`. Never write `path::name`, since the link test resolves backticked paths.
- To find the test of an item, find the test whose docstring is `Proves the parity row of ``<item>``.` (or `rows of ...`) in `tests/e2e/parity/<area>/test_*.py`. Search the docstrings.
- State is `carried` when that test is not marked xfail, and `failing` when it is marked `pytest.mark.xfail(strict=True)`. Then Engine feature names the closest engine part, and the failing list says what is lacking, quoting the xfail reason.
- No row is `dropped`: no owner's decision is recorded (TICKET.md assumptions). Why and Decision stay empty.

**Elsewhere:**
- Add the page to `docs/technical/index.md`, with a one-line description and a relative link.
- Add it to `docs/technical/README.md`: the pages table (spec REQ-T06-19), the Mermaid diagram with a "checked by" edge to `tests/e2e/parity/check/test_repository.py`, the Structure tree and the Pages list.
- Add it to the nav of `mkdocs.yml` under the technical documentation.

Link code by absolute GitHub URLs on `develop`, as the sibling pages do. Change no file of `.claude/` or `.github/`. Add "technical/parity.md" to TECHNICAL_PAGES of tests/layout/documentation/test_site.py right after "technical/coding-rules.md", the position its navigation test expects, since the page joins the mkdocs navigation.

### <a id="k17"></a>K17: README of tests/e2e for the parity suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `tests/e2e/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` prints nothing.

**Brief:**

Update `tests/e2e/README.md` for the new `parity/` folder, in the shape the page already has (the `readme` skill, TKT-29). Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md); D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md); D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); platforms (docs/specs/05-non-functional/platforms.md#measure).

Update these parts:
- The intro and the Status note: `parity/` (T5.27) proves the engine does everything the bootstrap harness does before it is removed.
- A "The parity with the bootstrap" part under Business logic. Give a table of the acceptance criteria of `docs/tickets/T5.27/TICKET.md` and the tests that check them:
  - `TestParityCheck` and `TestParityHold` on sample checklists;
  - `TestParityRepository` on the real `docs/technical/parity.md`;
  - the area folders `plan/`, `run/`, `review/`, `start/`, `progress/`, `git/`, `hook/`, `team/` and `doc/` for each row's feature.
- A "How it works" part with a Mermaid flowchart: `BootstrapInventory` and `ParityChecklist` feed `ParityCheck`, which gives a `CheckVerdict`. A held verdict names its lines.
- How a row the engine lacks is a strict xfail and a `failing` row that holds the removal.
- The Structure tree.
- The Usage and Testing commands (`uv run pytest tests/e2e/parity -n 2`, and one folder at a time).
- A link to `docs/technical/parity.md` under Related documentation.

Do not redraw or edit `tests/e2e/.graphify/`: no ticket draws a graph (TKT-29). Keep the prose plain British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the checklist reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/checklist/test_checklist.py"
    ],
    "brief": "Write the tests of the test-side reader of the parity checklist page, before its code (K13 writes it). Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 and 2; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md); repository layout (docs/specs/03-technical/repository-layout.md#tree): the e2e tests run on temporary folders on the three systems (docs/specs/05-non-functional/platforms.md#measure).\n\nWrite one class, `TestParityChecklist`, in `tests/e2e/parity/checklist/test_checklist.py`. Each test writes a small Markdown page in `tmp_path` and reads it with `ParityChecklist(path).rows()`. Cover these cases:\n- A page with the pinned header and three rows (a rule, a command and a script) gives three `ChecklistRow`s in page order, with their 1-based line numbers. The cells are stripped of whitespace and backticks, and empty Why and Decision cells are \"\".\n- A table inside a fenced code block is ignored.\n- A table with another header is skipped, and the table with `HEADER` is read.\n- The table ends at the first line that does not start with `|`.\n- A page with no table with `HEADER` raises `ValueError`.\n- A missing page raises `FileNotFoundError`.\n- An unknown source, an unknown state, a row with 7 cells, an empty item, and a repeated (source, item) pair each raise `ValueError` whose message holds `line <n>`. Use `pytest.mark.parametrize` for these.\n\nFollow AGENT.md \"Tests\": the test names are sentences, there is no `unittest.mock`, no `__init__.py`, and the code runs on Windows and macOS (pathlib, `encoding=\"utf-8\"`). Import by the full paths of the interface.\n\nInterface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/e2e/parity/checklist/test_checklist.py` fails only on the import of `tests.e2e.parity.checklist.checklist` or `tests.e2e.parity.checklist.row`, which K13 writes, and it reports that import. `uv run ruff check tests/e2e/parity/checklist` passes.",
    "interface": "Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the bootstrap inventory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/inventory/test_inventory.py"
    ],
    "brief": "Write the tests of the test-side inventory of what the bootstrap harness holds, before its code (K14 writes it). The inventory has three sources: the TKT rules, the commands of `command-skills.json`, and the bootstrap's scripts and workflows. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 and 2; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md); repository layout (docs/specs/03-technical/repository-layout.md#tree); platforms (docs/specs/05-non-functional/platforms.md#measure).\n\nWrite one class, `TestBootstrapInventory`, in `tests/e2e/parity/inventory/test_inventory.py`. Each test builds a small sample bootstrap in `tmp_path`:\n- a few `docs/harness/rules/tkt-<n>.md` files plus `README.md`;\n- a `.claude/rules/command-skills.json` with two commands;\n- scripts under `.claude/scripts/a/b.py` (with the main block at column 0), `.claude/scripts/pkg/helper.py` (none), `.claude/hooks/x.py`, `.claude/skills/s/scripts/y.py` and `.github/scripts/r/z.py`;\n- a nested `.py` whose main line is indented (not counted);\n- `.claude/workflows/ticket-run.js`, plus a `.txt` file there.\n\nCover these cases:\n- `rules()` gives `TKT-<n>` sorted by number: tkt-10 after tkt-2, and README.md left out.\n- `commands()` gives the skills in file order.\n- `scripts()` gives exactly the files with the main block at column 0 plus the `.js` workflow, as sorted POSIX paths.\n- `items()` is rules, then commands, then scripts.\n- An empty root gives `[]` everywhere.\n- A `command-skills.json` that is not JSON, has no `commands` list, or has an entry without `skill` raises `ValueError` naming `.claude/rules/command-skills.json` (parametrise these).\n- `items()` changes no byte of the sample: snapshot every file's bytes before and after.\n\nAdd one test on the real repository (root = `Path(__file__).resolve().parents[4]`). It finds 36 rules, the 14 commands of `.claude/rules/command-skills.json`, `.claude/scripts/tickets/plan.py`, `.claude/hooks/guard_git.py`, `.github/scripts/releases/close_done.py`, `.claude/workflows/ticket-plan.js` and `.claude/workflows/ticket-run.js`. Compare the rules with the number of `tkt-*.md` files rather than hard-coding 36 where you can.\n\nFollow AGENT.md \"Tests\": sentence names, no mocks, no `__init__.py`, and pathlib and `encoding=\"utf-8\"` so the tests run on Windows and macOS.\n\nInterface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/e2e/parity/inventory/test_inventory.py` fails only on the import of `tests.e2e.parity.inventory.inventory` or `tests.e2e.parity.inventory.item`, which K14 writes, and it reports that import. `uv run ruff check tests/e2e/parity/inventory` passes.",
    "interface": "Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the parity check, the removal gate and the repository's checklist",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/check/conftest.py",
      "tests/e2e/parity/check/test_check.py",
      "tests/e2e/parity/check/test_hold.py",
      "tests/e2e/parity/check/test_repository.py"
    ],
    "brief": "Write the tests of the parity check before its code (K15 writes it). The check compares the checklist with the inventory of the bootstrap, and holds the removal of the bootstrap while any row fails. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 to 5 and its Measure (rows with no test: 0; features lacked and not listed as dropped: 0); D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), on removal and on changing no bootstrap file; D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); platforms (docs/specs/05-non-functional/platforms.md#measure).\n\n**`conftest.py`.** Write fixtures that build a sample root in `tmp_path`:\n- two rule pages (`docs/harness/rules/tkt-1.md`, `tkt-2.md`);\n- a `command-skills.json` with one command;\n- one script with the main block;\n- a sample test file `tests/e2e/parity/sample/test_sample.py` holding `class TestSample` with `def test_it`;\n- a writer of `docs/technical/parity.md` from a list of rows. Use the 8-column `HEADER` of the interface, with the cells in backticks as on the real page.\n\n**`test_check.py`: one class, `TestParityCheck`.** On the sample root, cover:\n- A complete page gives an empty verdict that is not held.\n- A rule, a command and a script with no row are each in `missing` and named by `lines()` (`No row for rule TKT-2.`). Parametrise these.\n- A row whose item the inventory lacks is `stale`.\n- A row with an empty test, a test file that does not exist, a class that is missing, a function that is missing, or a test not written `Class.function` is `untested`, and its line names the row's line number. Parametrise these.\n- A dropped row with an empty why or decision is `undecided`. A dropped row with both is not.\n- `ParityCheck(root).verdict()` builds its own reader and inventory from `PAGE`.\n- A run changes no byte of any file under the sample's `.claude/`, `.github/` and `docs/`: snapshot before and after (acceptance criterion 7).\n\n**`test_hold.py`: one class, `TestParityHold`.** Cover these cases:\n- A page with one row in the state `failing` gives `held` True, and `lines()` names that row's line, item and feature in the pinned wording.\n- A page whose rows are all `carried` with existing tests is not held.\n- Several findings come in the pinned order.\n\n**`test_repository.py`: one class, `TestParityRepository`.** It runs on the real repository, with root = `Path(__file__).resolve().parents[4]`, and checks:\n- `docs/technical/parity.md` exists and every row is read.\n- `missing()`, `stale()`, `untested()` and `undecided()` are empty. On failure, the assert message is `\"\\n\".join(verdict.lines())`, so it names the line.\n- Every row in the state `failing` names a test that is marked `pytest.mark.xfail(strict=True)`, and every `carried` row names a test that is not. Read the decorators with `ast` in a private helper of the class.\n- The real check changes no byte of `.claude/` or `.github/scripts/`: snapshot by hashing each file.\n\nThis file fails until K16 writes the page: that is expected. Follow AGENT.md \"Tests\": sentence names, no mocks, no `__init__.py`, and pathlib with `encoding=\"utf-8\"`.\n\nInterface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/e2e/parity/check` fails only on the imports of the pinned modules `tests.e2e.parity.check.check`, `tests.e2e.parity.check.verdict`, `tests.e2e.parity.checklist.*` and `tests.e2e.parity.inventory.*`, which K13 to K15 write, and it reports them. `uv run ruff check tests/e2e/parity/check` passes.",
    "interface": "Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Parity tests: opening, plan graph and plan approval",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/plan/conftest.py",
      "tests/e2e/parity/plan/test_opening.py",
      "tests/e2e/parity/plan/test_graph.py",
      "tests/e2e/parity/plan/test_approval.py"
    ],
    "brief": "Write the parity tests that prove, on a sample project, the engine's features that replace the bootstrap's ticket opening and planning. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first to learn what it does: its rule page `docs/harness/rules/tkt-<n>.md` or its script. Then find the engine's feature that does the same in `src/hscaffold/` and prove it.\n\nHints, check them in the code:\n- `hscaffold.module.ticket.opening` (the ticket folder and `TICKET.md`);\n- `hscaffold.module.ticket.plan.planning.TicketPlanning`;\n- `hscaffold.engine.orchestrator.run.graph.graph.TaskGraph` (`validate`, `waves`) and `hscaffold.model.engine.orchestrator.run.graph.task.task.PlanTask`;\n- `hscaffold.module.ticket.approval`;\n- `hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection`;\n- the `hscaffold spec check` IDs check in `hscaffold.module.spec`.\n\nRules:\n- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), and uses stand-ins for any AI tool or host, never a real one or the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- Skip with `pytest.skip` naming the tool when `git` is missing.\n- An item the engine has no feature for still gets its test, written against the behaviour the item needs and marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-3`` and ``tickets-approve``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/plan/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/plan/test_opening.py\n- class TestOpeningParity: items TKT-1, TKT-2, .claude/skills/ticket/scripts/check_ticket.py, .claude/skills/ticket/scripts/spec_ids.py, .claude/scripts/tickets/ticket_refs.py\ntests/e2e/parity/plan/test_graph.py\n- class TestPlanGraphParity: items .claude/skills/ticket/scripts/check_plan.py, .claude/skills/ticket/scripts/check_plan_paths.py, .claude/scripts/tickets/plan.py\ntests/e2e/parity/plan/test_approval.py\n- class TestPlanApprovalParity: items TKT-3, TKT-8, tickets-approve, .claude/workflows/ticket-plan.js, .claude/scripts/tickets/planning/planner_facts.py",
    "done_when": "`uv run pytest tests/e2e/parity/plan -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/plan` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-3`` and ``tickets-approve``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/plan/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/plan/test_opening.py\n- class TestOpeningParity: items TKT-1, TKT-2, .claude/skills/ticket/scripts/check_ticket.py, .claude/skills/ticket/scripts/spec_ids.py, .claude/scripts/tickets/ticket_refs.py\ntests/e2e/parity/plan/test_graph.py\n- class TestPlanGraphParity: items .claude/skills/ticket/scripts/check_plan.py, .claude/skills/ticket/scripts/check_plan_paths.py, .claude/scripts/tickets/plan.py\ntests/e2e/parity/plan/test_approval.py\n- class TestPlanApprovalParity: items TKT-3, TKT-8, tickets-approve, .claude/workflows/ticket-plan.js, .claude/scripts/tickets/planning/planner_facts.py",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Parity tests: waves, worktrees and hand-offs, fix routing",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/run/conftest.py",
      "tests/e2e/parity/run/test_wave.py",
      "tests/e2e/parity/run/test_worktree.py",
      "tests/e2e/parity/run/test_fix.py"
    ],
    "brief": "Write the parity tests that prove, on a sample project, the engine's features that replace the bootstrap's ticket run. That covers the waves, the re-run that continues, the worktrees and their hand-offs, one commit per ticket, the clean-up, and blocking files sent back to their owner. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first to learn what it does: its rule page `docs/harness/rules/tkt-<n>.md` or its script. Then find the engine's feature that does the same and prove it.\n\nHints, check them in the code:\n- `hscaffold.engine.orchestrator.run.graph.graph.TaskGraph.waves`;\n- `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder` (resume);\n- `hscaffold.module.ticket.run.run.TicketRun`;\n- `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder` (`create`, `remove_all`);\n- `hscaffold.engine.orchestrator.worktree.handoff.handoff.HandoffFile` (`save`, `integrate`);\n- `hscaffold.engine.orchestrator.worktree.ownership.ownership.FileOwnership`;\n- `hscaffold.engine.orchestrator.worktree.keep.keep.WorktreeKeep`;\n- `hscaffold.module.ticket.finish` (one commit of the ticket's files);\n- `hscaffold.engine.orchestrator.fix.router.router.FixRouter`.\n\nRules:\n- Each test builds the smallest temporary Git project its item needs in `tmp_path` (shared fixtures in `conftest.py`), and uses stand-ins for any AI tool or host, never a real one or the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- Skip with `pytest.skip` naming the tool when `git` is missing.\n- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n- Coroutines run through `asyncio.run`, never an async test (`async-test` rule).\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-5`` and ``ticket-tree-diff``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/run/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/run/test_wave.py\n- class TestWaveParity: items TKT-4, TKT-11, .claude/workflows/ticket-run.js\ntests/e2e/parity/run/test_worktree.py\n- class TestWorktreeParity: items TKT-5, TKT-27, .claude/scripts/tickets/ticket_tree.py, ticket-tree-diff\ntests/e2e/parity/run/test_fix.py\n- class TestFixParity: items TKT-19",
    "done_when": "`uv run pytest tests/e2e/parity/run -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/run` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-5`` and ``ticket-tree-diff``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/run/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/run/test_wave.py\n- class TestWaveParity: items TKT-4, TKT-11, .claude/workflows/ticket-run.js\ntests/e2e/parity/run/test_worktree.py\n- class TestWorktreeParity: items TKT-5, TKT-27, .claude/scripts/tickets/ticket_tree.py, ticket-tree-diff\ntests/e2e/parity/run/test_fix.py\n- class TestFixParity: items TKT-19",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Parity tests: done check, review and push approval",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/review/conftest.py",
      "tests/e2e/parity/review/test_done.py",
      "tests/e2e/parity/review/test_review.py",
      "tests/e2e/parity/review/test_push.py"
    ],
    "brief": "Write the parity tests that prove, on a sample project, the engine's features that replace the bootstrap's done check, review, explanation documents and push approval. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first to learn what it does: its rule page `docs/harness/rules/tkt-<n>.md` or its script. Then find the engine's feature that does the same and prove it.\n\nHints, check them in the code:\n- `hscaffold.module.ticket.done.check.check.DoneCheck`;\n- `hscaffold.model.module.ticket.verdict.record.record.VerdictRecord` and `hscaffold.module.ticket.verdict`;\n- `hscaffold.module.ticket.review.review.TicketReview` and `hscaffold.module.ticket.review.panel.panel.ReviewPanel` (blocking and follow-up findings, one full round, then confirmations);\n- `hscaffold.module.ticket.push` (the person's push approval; nothing committed before it);\n- `hscaffold.module.ticket.agent` (the explainer's `EXPLAIN.md` and `IMPLEMENTATION.md`).\n\nRules:\n- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), with stand-in reviewers or AI tools, never a real one or the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- Skip with `pytest.skip` naming the tool when `git` is missing.\n- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n- Coroutines run through `asyncio.run`.\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/review/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/review/test_done.py\n- class TestDoneParity: items TKT-6, .claude/scripts/tickets/checks.py, .claude/scripts/verification/verification.py\ntests/e2e/parity/review/test_review.py\n- class TestReviewParity: items TKT-12, TKT-14\ntests/e2e/parity/review/test_push.py\n- class TestPushParity: items TKT-18",
    "done_when": "`uv run pytest tests/e2e/parity/review -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/review` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/review/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/review/test_done.py\n- class TestDoneParity: items TKT-6, .claude/scripts/tickets/checks.py, .claude/scripts/verification/verification.py\ntests/e2e/parity/review/test_review.py\n- class TestReviewParity: items TKT-12, TKT-14\ntests/e2e/parity/review/test_push.py\n- class TestPushParity: items TKT-18",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Parity tests: start rule, groups and the verified assignee",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/start/conftest.py",
      "tests/e2e/parity/start/test_rule.py",
      "tests/e2e/parity/start/test_group.py",
      "tests/e2e/parity/start/test_assignee.py"
    ],
    "brief": "Write the parity tests that prove, on a sample project and roadmap, the engine's features that replace these parts of the bootstrap:\n- several tickets at once and the start rule;\n- the one definition of done and commands that can run again;\n- groups of tickets;\n- the verified assignee;\n- the commands of `tickets.py`.\n\nSpecifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md`, its skill in `.claude/skills/<skill>/` and `.claude/rules/command-skills.json`, or its script. Then find the engine's feature that does the same.\n\nHints, check them in the code:\n- `hscaffold.module.ticket.start.rule.rule.StartRule` (`judge`);\n- `hscaffold.module.ticket.start.rule.assignee.assignee.StartAssignee`;\n- `hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning` and `hscaffold.module.ticket.group.run.run.TicketGroupRun`;\n- `hscaffold.module.ticket.assignee.assignee.TicketAssignee`;\n- `hscaffold.command.claim` and `hscaffold.command.whoami`;\n- `hscaffold.command.ticket.ticket`;\n- the done tickets of the start rule.\n\nRules:\n- Each test builds the smallest temporary project and roadmap its item needs in `tmp_path` (shared fixtures in `conftest.py`), with stand-in hosts and project tools, never the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- Skip with `pytest.skip` naming the tool when `git` is missing.\n- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n- Coroutines run through `asyncio.run`.\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-16`` and ``tickets-check``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/start/conftest.py: the fixtures of the sample projects and roadmaps.\ntests/e2e/parity/start/test_rule.py\n- class TestStartRuleParity: items TKT-16, TKT-23, tickets-check\ntests/e2e/parity/start/test_group.py\n- class TestGroupParity: items TKT-20, tickets-list, tickets-setup, .claude/scripts/tickets/tickets.py\ntests/e2e/parity/start/test_assignee.py\n- class TestAssigneeParity: items TKT-36, tickets-claim",
    "done_when": "`uv run pytest tests/e2e/parity/start -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/start` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-16`` and ``tickets-check``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/start/conftest.py: the fixtures of the sample projects and roadmaps.\ntests/e2e/parity/start/test_rule.py\n- class TestStartRuleParity: items TKT-16, TKT-23, tickets-check\ntests/e2e/parity/start/test_group.py\n- class TestGroupParity: items TKT-20, tickets-list, tickets-setup, .claude/scripts/tickets/tickets.py\ntests/e2e/parity/start/test_assignee.py\n- class TestAssigneeParity: items TKT-36, tickets-claim",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Parity tests: progress, timings and tiers, efficiency, throttle",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/progress/conftest.py",
      "tests/e2e/parity/progress/test_report.py",
      "tests/e2e/parity/progress/test_timing.py",
      "tests/e2e/parity/progress/test_efficiency.py",
      "tests/e2e/parity/progress/test_throttle.py"
    ],
    "brief": "Write the parity tests that prove, on a sample project and run, the engine's features that replace these parts of the bootstrap:\n- the models and cost tiers;\n- progress every 2 minutes;\n- elapsed time and tokens;\n- the efficiency report;\n- the one API throttle;\n- the bootstrap's reports scripts.\n\nSpecifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md`, its skill and its `command-skills.json` entry, or its script. Then find the engine's feature that does the same.\n\nHints, check them in the code:\n- `hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder` (`tier_for`, `turn_limit`);\n- `hscaffold.engine.orchestrator.run.progress.progress.ProgressReporter` and `hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge`;\n- `hscaffold.core.terminal.progress.report.ProgressReportPrinter`;\n- `hscaffold.module.ticket.timing.step.step.TicketSteps` and `hscaffold.module.ticket.timing`;\n- `hscaffold.module.rule.efficiency`;\n- `hscaffold.module.rule.budget`;\n- the engine's `LimitGate` (search `class LimitGate`).\n\nRules:\n- Each test builds the smallest temporary project or recorded run its item needs in `tmp_path` (shared fixtures in `conftest.py`), with a clock set in the test and stand-in agents, never a real tool or the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n- Coroutines run through `asyncio.run`.\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-9`` and ``progress-stop``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/progress/conftest.py: the fixtures of the sample projects and runs.\ntests/e2e/parity/progress/test_report.py\n- class TestProgressParity: items TKT-9, progress-review, progress-stop, .claude/scripts/reports/progress.py, .claude/scripts/reports/statusline.py\ntests/e2e/parity/progress/test_timing.py\n- class TestTimingParity: items TKT-7, TKT-10\ntests/e2e/parity/progress/test_efficiency.py\n- class TestEfficiencyParity: items TKT-30, .claude/scripts/reports/efficiency.py, .claude/scripts/reports/roadmap_gantt.py\ntests/e2e/parity/progress/test_throttle.py\n- class TestThrottleParity: items TKT-35, .claude/hooks/throttle.py",
    "done_when": "`uv run pytest tests/e2e/parity/progress -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/progress` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-9`` and ``progress-stop``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/progress/conftest.py: the fixtures of the sample projects and runs.\ntests/e2e/parity/progress/test_report.py\n- class TestProgressParity: items TKT-9, progress-review, progress-stop, .claude/scripts/reports/progress.py, .claude/scripts/reports/statusline.py\ntests/e2e/parity/progress/test_timing.py\n- class TestTimingParity: items TKT-7, TKT-10\ntests/e2e/parity/progress/test_efficiency.py\n- class TestEfficiencyParity: items TKT-30, .claude/scripts/reports/efficiency.py, .claude/scripts/reports/roadmap_gantt.py\ntests/e2e/parity/progress/test_throttle.py\n- class TestThrottleParity: items TKT-35, .claude/hooks/throttle.py",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Parity tests: GitFlow, branches, board, publication and release",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/git/conftest.py",
      "tests/e2e/parity/git/test_flow.py",
      "tests/e2e/parity/git/test_branch.py",
      "tests/e2e/parity/git/test_board.py",
      "tests/e2e/parity/git/test_publish.py",
      "tests/e2e/parity/git/test_release.py"
    ],
    "brief": "Write the parity tests that prove, on a sample Git project with stand-in hosts, the engine's features that replace these parts of the bootstrap:\n- GitFlow on the host;\n- the branch verdicts, prune and sync;\n- the board;\n- pushing with automerge;\n- the release that reaches master by itself.\n\nSpecifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md`, its skill and its `command-skills.json` entry, or its script or hook. Then find the engine's feature that does the same.\n\nHints, check them in the code:\n- `hscaffold.module.board.branch`, `.board`, `.publication`, `.release`, `.sync`, `.move` and `.column`;\n- the Git guard hooks of `hscaffold.module.rule.hook`;\n- `hscaffold.command.board`;\n- the stand-in Git host and project tools the contract tests already use.\n\nRules:\n- Each test builds the smallest temporary Git repository (with a bare remote in `tmp_path` where a push is needed) its item needs (shared fixtures in `conftest.py`), never a real host or the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- Skip with `pytest.skip` naming the tool when `git` is missing.\n- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n- Coroutines run through `asyncio.run`.\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-25`` and ``tickets-prune``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/git/conftest.py: the fixtures of the sample repositories and stand-in hosts.\ntests/e2e/parity/git/test_flow.py\n- class TestGitFlowParity: items TKT-15, .claude/scripts/github/gitflow.py, .claude/scripts/github/tidy_staged.py, .claude/hooks/guard_git.py\ntests/e2e/parity/git/test_branch.py\n- class TestBranchParity: items TKT-25, tickets-branches, tickets-prune, tickets-sync, .claude/hooks/session/sync_branches.py\ntests/e2e/parity/git/test_board.py\n- class TestBoardParity: items TKT-17, board-bootstrap, board-refresh, .claude/scripts/github/board.py\ntests/e2e/parity/git/test_publish.py\n- class TestPublishParity: items TKT-28, publish-branch, .claude/scripts/github/publish.py\ntests/e2e/parity/git/test_release.py\n- class TestReleaseParity: items TKT-26, .github/scripts/releases/close_done.py",
    "done_when": "`uv run pytest tests/e2e/parity/git -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/git` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-25`` and ``tickets-prune``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/git/conftest.py: the fixtures of the sample repositories and stand-in hosts.\ntests/e2e/parity/git/test_flow.py\n- class TestGitFlowParity: items TKT-15, .claude/scripts/github/gitflow.py, .claude/scripts/github/tidy_staged.py, .claude/hooks/guard_git.py\ntests/e2e/parity/git/test_branch.py\n- class TestBranchParity: items TKT-25, tickets-branches, tickets-prune, tickets-sync, .claude/hooks/session/sync_branches.py\ntests/e2e/parity/git/test_board.py\n- class TestBoardParity: items TKT-17, board-bootstrap, board-refresh, .claude/scripts/github/board.py\ntests/e2e/parity/git/test_publish.py\n- class TestPublishParity: items TKT-28, publish-branch, .claude/scripts/github/publish.py\ntests/e2e/parity/git/test_release.py\n- class TestReleaseParity: items TKT-26, .github/scripts/releases/close_done.py",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Parity tests: hooks, enforcers, command skills and harness conventions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/hook/conftest.py",
      "tests/e2e/parity/hook/test_hook.py",
      "tests/e2e/parity/hook/test_enforcer.py",
      "tests/e2e/parity/hook/test_skill.py",
      "tests/e2e/parity/hook/test_convention.py"
    ],
    "brief": "Write the parity tests that prove, on a sample project, the engine's features that replace these parts of the bootstrap:\n- the hooks that format and check before hand-back, and the ownership guard;\n- the enforcers of every rule and the lessons;\n- every command the person runs being a skill;\n- the code following AGENT.md;\n- scripts that run anywhere (no local `develop`, shallow checkout, no GitHub);\n- the layout rewrite script.\n\nSpecifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md` or its script or hook. Then find the engine's feature that does the same.\n\nHints, check them in the code:\n- `hscaffold.module.rule.hook` (formatting, the touched checks, and `hscaffold.module.rule.hook.guard.ownership.ownership.GuardOwnershipHook`);\n- `hscaffold.module.rule.enforcer`, `hscaffold.module.rule.index` and `hscaffold.module.rule.check`;\n- `hscaffold.extension.adapter.ai.tool.AiToolAdapter.command_files` and `commands` (a skill per command);\n- `hscaffold.extension.pack.python.python.PythonPack.rules` (the code rules);\n- the start rule's done tickets on a shallow clone with no local `develop`.\n\nRules:\n- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), with stand-ins, never the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- Skip with `pytest.skip` naming the tool when `git` is missing.\n- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n- Coroutines run through `asyncio.run`.\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-13`` and ``.claude/hooks/format_edited.py``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/hook/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/hook/test_hook.py\n- class TestHookParity: items TKT-13, .claude/hooks/format_edited.py, .claude/hooks/check_touched.py, .claude/hooks/guard_ownership.py\ntests/e2e/parity/hook/test_enforcer.py\n- class TestEnforcerParity: items TKT-22, .claude/scripts/reports/lessons.py\ntests/e2e/parity/hook/test_skill.py\n- class TestSkillParity: items TKT-34\ntests/e2e/parity/hook/test_convention.py\n- class TestConventionParity: items TKT-24, TKT-33, .claude/scripts/layout/rewrite_ticket_documents.py",
    "done_when": "`uv run pytest tests/e2e/parity/hook -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/hook` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-13`` and ``.claude/hooks/format_edited.py``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/hook/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/hook/test_hook.py\n- class TestHookParity: items TKT-13, .claude/hooks/format_edited.py, .claude/hooks/check_touched.py, .claude/hooks/guard_ownership.py\ntests/e2e/parity/hook/test_enforcer.py\n- class TestEnforcerParity: items TKT-22, .claude/scripts/reports/lessons.py\ntests/e2e/parity/hook/test_skill.py\n- class TestSkillParity: items TKT-34\ntests/e2e/parity/hook/test_convention.py\n- class TestConventionParity: items TKT-24, TKT-33, .claude/scripts/layout/rewrite_ticket_documents.py",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Parity tests: CI roles, agent-team workers, repair and screens",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/team/conftest.py",
      "tests/e2e/parity/team/test_role.py",
      "tests/e2e/parity/team/test_worker.py",
      "tests/e2e/parity/team/test_repair.py",
      "tests/e2e/parity/team/test_screen.py"
    ],
    "brief": "Write the parity tests that prove, on a sample project, the engine's features that replace these parts of the bootstrap. Some of these rules are dormant in this repository but are features of the bootstrap all the same:\n- the CI agent team: each agent acting as its role, and workers committing on their own branches;\n- its work contract, worker scripts and repair assignments;\n- the front-end screens tested with Playwright.\n\nSpecifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 3 and 4: no row is dropped silently. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first: its rule page `docs/harness/rules/tkt-<n>.md` or its script or hook, and `.claude/roles.json`. Then search `src/hscaffold/` for the engine's feature that does the same. Hints, to check:\n- role guards in `hscaffold.module.rule.hook`;\n- worktrees and hand-offs in `hscaffold.engine.orchestrator.worktree`;\n- the screens check of `hscaffold.module.spec` (`hscaffold spec gui check`).\n\nRules:\n- No owner's decision drops any of these items. So an item the engine has no feature for still gets its test, written against the behaviour the item needs and marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), never the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- Skip with `pytest.skip` naming the tool when `git` is missing.\n- Coroutines run through `asyncio.run`.\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/team/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/team/test_role.py\n- class TestRoleParity: items TKT-31, .claude/hooks/guard_role.py\ntests/e2e/parity/team/test_worker.py\n- class TestWorkerParity: items TKT-32, .claude/scripts/team/worker_checks.py, .claude/scripts/team/worker_handoff.py, .claude/scripts/team/worker_worktrees.py, .claude/scripts/contracts/work_contract.py\ntests/e2e/parity/team/test_repair.py\n- class TestRepairParity: items .claude/scripts/repair/repair.py\ntests/e2e/parity/team/test_screen.py\n- class TestScreenParity: items TKT-21",
    "done_when": "`uv run pytest tests/e2e/parity/team -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/team` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/team/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/team/test_role.py\n- class TestRoleParity: items TKT-31, .claude/hooks/guard_role.py\ntests/e2e/parity/team/test_worker.py\n- class TestWorkerParity: items TKT-32, .claude/scripts/team/worker_checks.py, .claude/scripts/team/worker_handoff.py, .claude/scripts/team/worker_worktrees.py, .claude/scripts/contracts/work_contract.py\ntests/e2e/parity/team/test_repair.py\n- class TestRepairParity: items .claude/scripts/repair/repair.py\ntests/e2e/parity/team/test_screen.py\n- class TestScreenParity: items TKT-21",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Parity tests: READMEs, phase graphs and document icons",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/doc/conftest.py",
      "tests/e2e/parity/doc/test_readme.py",
      "tests/e2e/parity/doc/test_icon.py"
    ],
    "brief": "Write the parity tests that prove, on a sample project, the engine's features that replace these parts of the bootstrap:\n- every README explained like the root one, with its code graph drawn only when a phase ends;\n- the icons of the generated documents.\n\nSpecifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criterion 3: each test proves the engine's feature on a sample project, not only that it exists. Also D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), platforms (docs/specs/05-non-functional/platforms.md#measure), and the architecture (docs/technical/architecture.md).\n\nRead each bootstrap item first: its rule page `docs/harness/rules/tkt-29.md` or its script. Then find the engine's feature that does the same.\n\nHints, check them in the code:\n- `hscaffold.module.ticket.phase` (graphs drawn once when a phase ends, never by a ticket step);\n- `hscaffold.module.document.icon`, `hscaffold.module.document.heading` and `hscaffold.module.document.legend`.\n\nRules:\n- Each test builds the smallest temporary project its item needs in `tmp_path` (shared fixtures in `conftest.py`), with stand-ins for any graph drawer or tool, never the network.\n- Never import or run the bootstrap's code (`.claude/`, `.github/scripts/`), and never write outside `tmp_path`.\n- An item the engine has no feature for still gets its test, marked `@pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\")`. Never invent an engine feature (TKT-8).\n- Coroutines run through `asyncio.run`.\n\nFollow AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, and code that runs on the three systems.\n\nInterface (the tests and the code meet on it): Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-29`` and ``.claude/scripts/docs/readmes.py``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/doc/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/doc/test_readme.py\n- class TestReadmeParity: items TKT-29, .claude/scripts/docs/readmes.py\ntests/e2e/parity/doc/test_icon.py\n- class TestIconParity: items .claude/scripts/docs/icons.py",
    "done_when": "`uv run pytest tests/e2e/parity/doc -n 2` passes (strict xfails allowed). Every item listed in the interface is named by at least one test docstring of its file. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/doc` pass.",
    "interface": "Test modules (no __init__.py), one class each. Every test that proves an item has a one-line docstring written exactly \"Proves the parity row of ``<item>``.\" (several items: \"Proves the parity rows of ``TKT-29`` and ``.claude/scripts/docs/readmes.py``.\"), with the item spelt as BootstrapInventory spells it (TKT-<n>, the skill name, or the POSIX path from the repository root). A test whose engine feature does not exist is decorated @pytest.mark.xfail(strict=True, reason=\"The engine lacks <feature>.\").\n\ntests/e2e/parity/doc/conftest.py: the fixtures of the sample projects.\ntests/e2e/parity/doc/test_readme.py\n- class TestReadmeParity: items TKT-29, .claude/scripts/docs/readmes.py\ntests/e2e/parity/doc/test_icon.py\n- class TestIconParity: items .claude/scripts/docs/icons.py",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "The checklist reader",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "tests/e2e/parity/checklist/row.py",
      "tests/e2e/parity/checklist/checklist.py"
    ],
    "brief": "Write the test-side reader of the parity checklist page, exactly to the pinned interface, so that the tests of K01 pass. The page is the Markdown table of `docs/technical/parity.md`, one row per item of the bootstrap. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 and 2; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): the reader only reads.\n\nWrite `ChecklistRow` in `row.py` and `ParityChecklist` in `checklist.py`, as the T9.15 helpers of `tests/e2e/benchmark/` are written:\n- one class per file, standard library only, nothing at module level but imports, classes and `__all__`;\n- `from __future__ import annotations` first, and import group comments;\n- Google docstrings on every class and method, with `Attributes:`, `Args:`, `Returns:` and `Raises:`;\n- British English;\n- `typing` generics, never `Any`, `object` or `|`;\n- `encoding=\"utf-8\"`, and no em dash.\n\nThe `ValueError` messages are full sentences ending with a full stop. A row error reads, for example, `Line 12 of docs/technical/parity.md: unknown state 'done'. Must be carried, failing or dropped.` Write one sentence per source line, the first line ending with `# noqa: E501` (AGENT.md Messages).\n\nDo not touch the tests of K01.\n\nInterface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "done_when": "`uv run pytest tests/e2e/parity/checklist -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/parity/checklist` pass, and `uv run ruff format --check tests/e2e/parity/checklist` passes.",
    "interface": "Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The bootstrap inventory",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "tests/e2e/parity/inventory/item.py",
      "tests/e2e/parity/inventory/inventory.py"
    ],
    "brief": "Write the test-side inventory of what the bootstrap harness holds, exactly to the pinned interface, so that the tests of K02 pass. It has three sources: the TKT rules (`docs/harness/rules/tkt-<n>.md`), the commands of `.claude/rules/command-skills.json`, and the bootstrap's scripts and workflows. The scripts are every command file with its `if __name__ == \"__main__\":` block under `.claude/scripts/`, `.claude/hooks/`, `.claude/skills/` and `.github/scripts/`, and the workflows are the `.js` files of `.claude/workflows/`. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 and 2; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): it reads only and changes no file of the bootstrap; platforms (docs/specs/05-non-functional/platforms.md#measure): POSIX item paths on Windows too (`Path.as_posix()`), and files read with `encoding=\"utf-8\"` and `splitlines()`.\n\nWrite `InventoryItem` in `item.py` and `BootstrapInventory` in `inventory.py`, as the T9.15 helpers of `tests/e2e/benchmark/` are written:\n- one class per file, standard library only (`json`, `re`, `pathlib`), nothing at module level but imports, classes and `__all__`;\n- `from __future__ import annotations` first, and import group comments;\n- Google docstrings on every class and method;\n- British English;\n- `typing` generics, never `Any`, `object` or `|`; read the raw JSON into a `Dict[str, JsonValue]`-like structure without `Any`.\n\nThe `ValueError` messages are full sentences that name `.claude/rules/command-skills.json`, one sentence per source line.\n\nDo not touch the tests of K02.\n\nInterface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "done_when": "`uv run pytest tests/e2e/parity/inventory -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check tests/e2e/parity/inventory` and `uv run ruff format --check tests/e2e/parity/inventory` pass.",
    "interface": "Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "The parity check and its verdict",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K13",
      "K14"
    ],
    "files": [
      "tests/e2e/parity/check/verdict.py",
      "tests/e2e/parity/check/check.py"
    ],
    "brief": "Write the parity check and its verdict, exactly to the pinned interface, so that the sample tests of K03 pass (`test_check.py`, `test_hold.py`). The check compares the checklist (K13's `ParityChecklist`) with the inventory (K14's `BootstrapInventory`). It names every item with no row, every stale row, every row with no test that exists, and every dropped row without its why and decision. It holds the removal of the bootstrap while any row fails, naming the failing rows. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 2 to 5 and its Measure; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): the removal is held while a row fails, and the check changes no file of the bootstrap. It reads only, and finds tests with `ast.parse` of the file's text, never by importing it. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): no file of `src/` changes.\n\nWrite `CheckVerdict` in `verdict.py` and `ParityCheck` in `check.py`, as the T9.15 helpers of `tests/e2e/benchmark/` are written:\n- one class per file, standard library only, nothing at module level but imports, classes and `__all__`;\n- `from __future__ import annotations` first, and import group comments;\n- Google docstrings on every class and method;\n- British English;\n- `typing` generics, never `Any`, `object` or `|`.\n\n`lines()` returns the pinned wording exactly.\n\n`tests/e2e/parity/check/test_repository.py` reads the real `docs/technical/parity.md`, which K16 writes later, so it is expected to fail now. Do not touch the tests of K03.\n\nInterface (the tests and the code meet on it): Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "done_when": "`uv run pytest tests/e2e/parity/check/test_check.py tests/e2e/parity/check/test_hold.py tests/e2e/parity/checklist tests/e2e/parity/inventory -n 2` passes. `uv run pytest tests/engine/orchestrator/pack -n 2` passes unchanged (D47). `uv run pytest tests/convention -n 2`, `uv run ruff check tests/e2e/parity/check` and `uv run ruff format --check tests/e2e/parity/check/check.py tests/e2e/parity/check/verdict.py` pass.",
    "interface": "Package tests/e2e/parity/ (no __init__.py; import by full path, e.g. from tests.e2e.parity.checklist.row import ChecklistRow). Standard library only (plus pytest in the tests). One class per file; nothing at module level but imports, classes and __all__; typing generics (List, Optional, Tuple, ClassVar); never Any, object or a union written with |.\n\ntests/e2e/parity/checklist/row.py\n- class ChecklistRow(NamedTuple):\n  - line: int  (1-based line number of the row on the page)\n  - source: str  (\"rule\", \"command\" or \"script\")\n  - item: str  (\"TKT-<n>\"; a skill name of .claude/rules/command-skills.json such as \"tickets-approve\"; or a POSIX path from the repository root such as \".claude/scripts/tickets/plan.py\" or \".claude/workflows/ticket-run.js\")\n  - feature: str  (the engine's feature that replaces it)\n  - test_file: str  (POSIX path from the repository root, e.g. \"tests/e2e/parity/plan/test_opening.py\"; \"\" when none)\n  - test: str  (\"<TestClass>.<test_function>\"; \"\" when none)\n  - state: str  (\"carried\", \"failing\" or \"dropped\")\n  - why: str  (\"\" when none)\n  - decision: str  (\"\" when none)\n\ntests/e2e/parity/checklist/checklist.py\n- class ParityChecklist:\n  - HEADER: ClassVar[Tuple[str, ...]] = (\"Source\", \"Item\", \"Engine feature\", \"Test file\", \"Test\", \"State\", \"Why\", \"Decision\")\n  - SOURCES: ClassVar[Tuple[str, ...]] = (\"rule\", \"command\", \"script\")\n  - STATES: ClassVar[Tuple[str, ...]] = (\"carried\", \"failing\", \"dropped\")\n  - def __init__(self, path: Path) -> None\n  - def rows(self) -> List[ChecklistRow]  (in page order)\n  - Parsing: the table is the first Markdown table outside fenced code blocks (``` lines) whose header cells equal HEADER. The separator line right after the header is skipped. The table ends at the first line that does not start with \"|\" once left-stripped. A line is split on \"|\" after stripping its outer pipes, and each cell is stripped of whitespace and of every backtick.\n  - Raises FileNotFoundError when the page does not exist. Raises ValueError naming the page when no table has HEADER. Raises ValueError whose message holds \"line <n>\" (the row's 1-based line number) when a row has not exactly 8 cells, its source is not in SOURCES, its state is not in STATES, its item is empty, or its (source, item) pair repeats an earlier row.\n\ntests/e2e/parity/inventory/item.py\n- class InventoryItem(NamedTuple): source: str (\"rule\", \"command\" or \"script\"); item: str (spelt as ChecklistRow.item)\n\ntests/e2e/parity/inventory/inventory.py\n- class BootstrapInventory:\n  - RULES_FOLDER: ClassVar[str] = \"docs/harness/rules\"\n  - RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"tkt-(\\d+)\\.md\")  (fullmatch on the file name)\n  - COMMANDS_FILE: ClassVar[str] = \".claude/rules/command-skills.json\"\n  - SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (\".claude/scripts\", \".claude/hooks\", \".claude/skills\", \".github/scripts\")\n  - WORKFLOWS_FOLDER: ClassVar[str] = \".claude/workflows\"\n  - MAIN_LINE: ClassVar[str] = 'if __name__ == \"__main__\":'\n  - def __init__(self, root: Path) -> None\n  - def rules(self) -> List[InventoryItem]  (one per file of RULES_FOLDER whose name fullmatches RULE_FILE, source \"rule\", item \"TKT-<n>\", sorted by n as an integer; [] when the folder is missing)\n  - def commands(self) -> List[InventoryItem]  (one per entry of the \"commands\" list of COMMANDS_FILE, source \"command\", item = the entry's \"skill\", in file order; [] when the file is missing)\n  - def scripts(self) -> List[InventoryItem]  (source \"script\": every *.py file below a SCRIPT_ROOTS folder, recursively, holding a line equal to MAIN_LINE once its line end is removed (so at column 0), plus every *.js file directly in WORKFLOWS_FOLDER; item = the POSIX path relative to root; sorted by item; a missing folder gives nothing)\n  - def items(self) -> List[InventoryItem]  (rules(), then commands(), then scripts())\n  - Reads only, with encoding=\"utf-8\". Raises ValueError naming COMMANDS_FILE when it is not valid JSON, has no \"commands\" list, or an entry has no non-empty string \"skill\".\n\ntests/e2e/parity/check/verdict.py\n- class CheckVerdict(NamedTuple):\n  - missing: List[InventoryItem]  (items of the bootstrap with no row)\n  - stale: List[ChecklistRow]  (rows whose (source, item) is no item of the inventory)\n  - untested: List[ChecklistRow]  (rows that name no test that exists)\n  - undecided: List[ChecklistRow]  (rows in the state \"dropped\" with an empty why or an empty decision)\n  - failing: List[ChecklistRow]  (rows in the state \"failing\")\n  - @property def held(self) -> bool  (True when any of the five lists is non-empty: the removal of the bootstrap is held)\n  - def lines(self) -> List[str]  (one line per entry, in the order missing, stale, untested, undecided, failing, each list in its own order, written exactly:\n      missing:   \"No row for {source} {item}.\"\n      stale:     \"Line {line}: {source} {item} is no item of the bootstrap.\"\n      untested:  \"Line {line}: {source} {item} names no test that exists.\"\n      undecided: \"Line {line}: {source} {item} is dropped without its why and the owner's decision.\"\n      failing:   \"Line {line}: {source} {item} fails, the engine lacks {feature}.\")\n\ntests/e2e/parity/check/check.py\n- class ParityCheck:\n  - PAGE: ClassVar[str] = \"docs/technical/parity.md\"\n  - def __init__(self, root: Path, checklist: Optional[ParityChecklist] = None, inventory: Optional[BootstrapInventory] = None) -> None  (None builds ParityChecklist(root / PAGE) and BootstrapInventory(root))\n  - def missing(self) -> List[InventoryItem]  (inventory items, in inventory order, with no row of the same source and item)\n  - def stale(self) -> List[ChecklistRow]  (in page order)\n  - def untested(self) -> List[ChecklistRow]  (in page order; a row is untested when test_file or test is empty, root / test_file is no file, test does not split on \".\" into exactly two non-empty names <Class>.<function>, or the file, parsed with ast, has no top-level class <Class> whose body holds a def or async def named <function>)\n  - def undecided(self) -> List[ChecklistRow]  (in page order)\n  - def failing(self) -> List[ChecklistRow]  (in page order)\n  - def verdict(self) -> CheckVerdict\n  - Reads only: never writes, moves or deletes a file. The errors of ParityChecklist and BootstrapInventory propagate unchanged.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "The parity checklist page in docs/technical/",
    "agent": "doc-writer",
    "depends_on": [
      "K04",
      "K05",
      "K06",
      "K07",
      "K08",
      "K09",
      "K10",
      "K11",
      "K12",
      "K15"
    ],
    "files": [
      "docs/technical/parity.md",
      "docs/technical/index.md",
      "docs/technical/README.md",
      "mkdocs.yml",
      "tests/layout/documentation/test_site.py"
    ],
    "brief": "Write the parity checklist of the bootstrap harness as a new technical page, `docs/technical/parity.md`, and list it wherever the documentation requires. Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), criteria 1 to 5 and its Measure; D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md); D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); the architecture (docs/technical/architecture.md), whose layers the feature cells name; platforms (docs/specs/05-non-functional/platforms.md#measure).\n\n**The page** follows the shape of its sibling pages: a `# ` title, then prose in plain British English with no em dash. Write these sections:\n- What the checklist is: the three sources, and the D34 removal it guards.\n- How the check reads it: `tests/e2e/parity/check/check.py`, `uv run pytest tests/e2e/parity -n 2`.\n- How the removal is held: any `failing` row, or any missing, stale, untested or undecided row, holds it and is named.\n- The checklist table.\n- A list of the rows that fail today, with what the engine lacks for each.\n\n**The table** has exactly this header, the one table on the page with it:\n\n`| Source | Item | Engine feature | Test file | Test | State | Why | Decision |`\n\nWrite one row per item of `BootstrapInventory(root).items()`, in that order. List them with `uv run python -c \"from pathlib import Path; from tests.e2e.parity.inventory.inventory import BootstrapInventory; [print(i.source, i.item) for i in BootstrapInventory(Path('.')).items()]\"`. In each row:\n- Source is `rule`, `command` or `script`, and Item is spelt as the inventory spells it, in backticks.\n- Engine feature names the engine class that replaces it, as a dotted `hscaffold....` name in backticks that imports, since `tests/layout/documentation/technical/test_link.py` imports it.\n- Test file is the backticked POSIX path of the test file, and Test is the backticked `TestClass.test_function`. Never write `path::name`, since the link test resolves backticked paths.\n- To find the test of an item, find the test whose docstring is `Proves the parity row of ``<item>``.` (or `rows of ...`) in `tests/e2e/parity/<area>/test_*.py`. Search the docstrings.\n- State is `carried` when that test is not marked xfail, and `failing` when it is marked `pytest.mark.xfail(strict=True)`. Then Engine feature names the closest engine part, and the failing list says what is lacking, quoting the xfail reason.\n- No row is `dropped`: no owner's decision is recorded (TICKET.md assumptions). Why and Decision stay empty.\n\n**Elsewhere:**\n- Add the page to `docs/technical/index.md`, with a one-line description and a relative link.\n- Add it to `docs/technical/README.md`: the pages table (spec REQ-T06-19), the Mermaid diagram with a \"checked by\" edge to `tests/e2e/parity/check/test_repository.py`, the Structure tree and the Pages list.\n- Add it to the nav of `mkdocs.yml` under the technical documentation.\n\nLink code by absolute GitHub URLs on `develop`, as the sibling pages do. Change no file of `.claude/` or `.github/`. Add \"technical/parity.md\" to TECHNICAL_PAGES of tests/layout/documentation/test_site.py right after \"technical/coding-rules.md\", the position its navigation test expects, since the page joins the mkdocs navigation.",
    "done_when": "`uv run pytest tests/e2e/parity tests/layout/documentation -n 2` passes (strict xfails allowed). Every row of `docs/technical/parity.md` names an existing test, and `tests/e2e/parity/check/test_repository.py` passes. `python3 .claude/scripts/docs/readmes.py check --folder docs/technical` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "README of tests/e2e for the parity suite",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "tests/e2e/README.md"
    ],
    "brief": "Update `tests/e2e/README.md` for the new `parity/` folder, in the shape the page already has (the `readme` skill, TKT-29). Specifications: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md); D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md); D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); platforms (docs/specs/05-non-functional/platforms.md#measure).\n\nUpdate these parts:\n- The intro and the Status note: `parity/` (T5.27) proves the engine does everything the bootstrap harness does before it is removed.\n- A \"The parity with the bootstrap\" part under Business logic. Give a table of the acceptance criteria of `docs/tickets/T5.27/TICKET.md` and the tests that check them:\n  - `TestParityCheck` and `TestParityHold` on sample checklists;\n  - `TestParityRepository` on the real `docs/technical/parity.md`;\n  - the area folders `plan/`, `run/`, `review/`, `start/`, `progress/`, `git/`, `hook/`, `team/` and `doc/` for each row's feature.\n- A \"How it works\" part with a Mermaid flowchart: `BootstrapInventory` and `ParityChecklist` feed `ParityCheck`, which gives a `CheckVerdict`. A held verdict names its lines.\n- How a row the engine lacks is a strict xfail and a `failing` row that holds the removal.\n- The Structure tree.\n- The Usage and Testing commands (`uv run pytest tests/e2e/parity -n 2`, and one folder at a time).\n- A link to `docs/technical/parity.md` under Related documentation.\n\nDo not redraw or edit `tests/e2e/.graphify/`: no ticket draws a graph (TKT-29). Keep the prose plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` prints nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
