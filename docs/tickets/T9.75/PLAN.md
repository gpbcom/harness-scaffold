# 🎫 T9.75: Plans that own every file their tasks need

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-35](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)
- [📜 D67](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📏 BR-F5-14 The plan check asks about what a plan seems to miss](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)
- [📏 BR-F5-15 A blocker claim is proved before a file changes hands](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [Parity, speed-ups still to build](../../technical/parity.md#speed-ups-still-to-build)
- [Language pack interface, operations](../../technical/interfaces/language-pack.md#operations)
- [🖥️ S-F5-02: Plan view](../../specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.75 in 19 tasks. Wave 1 has seven test-writers, one per behaviour, each with its interface pinned. The implementers follow:
- the importer model, plus a Python importer scanner built on an optional ImporterScanner interface;
- the STOP_OUTSIDE decision, a TicketArea predicate and the areas rule of ClaimJudge;
- a `changes` field on PlanTask, left out of the dump when it is empty;
- PlanImporters (the refusal for an unowned importer inside the ticket's areas and the warning for one outside them), plus the "Importers" section of PlannerFacts;
- PlanWaitCheck, for a brief that waits for a ticket already done;
- the wiring in TicketPlanning (refusal sent back to the planner, warnings shown with the plan view) and planner.md;
- the areas in TicketClaims.

Three doc-writer tasks come last. The first two update the READMEs that TKT-29 requires (module/ticket, conf, engine/orchestrator, extension/pack/python). The third updates the technical pages parity.md and language-pack.md.

The code stays off every file T9.71 holds. That includes pack.py, python.py, wave.py, integration.py, router.py, handoff.py and ownership.py (FileOwnership is imported, never changed). The four READMEs listed above are the exception: T9.71 also holds them, so the ticket starts once T9.71 is done.

No public name is renamed, moved or removed. Every signature change only adds an optional parameter before `logger`, so `changes` is empty everywhere.

## 🧐 Assumptions

- [REQ-T06-35](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md) and [BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md) are still proposed. Their "(Proposed)" items are taken as written.
- "The ticket's areas" are read as the paths of the roadmap row's "Where" column, and of the plan's own areas where the engine already keeps them. No page read for this ticket defines the term further.
- No page says which operation of a language pack lists the importers of a name, and none of the operations listed does so today. The most conservative option is an operation a pack may leave out, which then says it cannot list them (criterion 4).
- The plan view is listed as a screen because the warnings of criteria 3 and 8 are shown with the plan. The screen page may not yet show them.
- The relayed user request ("Start planning the 2 next batches") was addressed to the coordinator, not to this planner. This plan covers T9.75 only and does nothing else for that request (TKT-19).
- T9.71 (open) holds four READMEs: src/hscaffold/module/ticket/README.md, src/hscaffold/engine/orchestrator/README.md, src/hscaffold/extension/pack/python/README.md and src/hscaffold/conf/README.md. TKT-29 requires this ticket to update all four, because none of their folders is a container. So T9.75 starts only once T9.71 is done, under the start rule (BR-F5-08). No code task touches any other file T9.71 holds: pack.py, python.py, wave.py, integration.py, router.py, handoff.py and ownership.py stay unchanged, and FileOwnership is only imported.
- No page names the language pack operation that lists the importers of a name. The most conservative option is an optional companion interface: ImporterScanner in src/hscaffold/extension/pack/importer.py, matched to a pack by PACK_ID, as the packs' linter and settings readers already are. LanguagePack itself, held by T9.71, is left alone. Only the Python pack provides one. Any other pack (typescript, generic) cannot list importers, so both the facts and the check say so and the check refuses nothing for it (criterion 4).
- A script cannot tell from an interface's free text that it "changes or removes a name that already exists" (REQ-T06-35 criterion 2, Proposed). So a task states it in a new `changes` field of PlanTask: the public names it renames, moves, removes or gives another signature, as the bootstrap harness does (D63). An empty `changes` is left out of every dump, so the digest and approval of every existing plan stand. The planner prompt lists the key.
- The ticket's areas are the paths between backticks in the roadmap row's Where column, as StartArea reads them. For a run with no known row, the areas are empty, so every proved blocking file that no task owns stops the run and asks the person (D47). ClaimJudge called without areas keeps today's rule.
- The public names are module-level classes and functions of Python files with no leading underscore. An import is read as `from X import Y`, the form AGENT.md prescribes. A module's name drops a leading src/ segment. Folders starting with '.', and build, dist, venv, node_modules and __pycache__, are not read.
- A `changes` name that no scanner lists gives a warning, never a refusal. An importer counts as owned when FileOwnership, the run's own reading of the task files, gives it an owner, globs included.
- A source file claimed by a test-writer keeps BR-F5-15's rule "whatever the areas" (criterion 7): it goes to its coding task, or stops for a plan change. The outside-the-areas stop applies only to the plain give to the blocked task.
- A stop for a file outside the areas raises SETicketRunTaskFailed through the wave's existing path for stopping judgements, with a reason naming the file, so wave.py is unchanged. The event of criterion 5 is the existing CLAIM_EVENT of TicketClaims, which names the task and the file each time.
- The warnings of criteria 3, 4 and 8 are printed as WARNING lines after the plan view, and computed again each time the view is shown. They are not stored in PLAN.md. The done tickets come from DoneTickets.done(): merged on the development branch, or with an approved push line.
- S-F5-02 is a terminal view and the ticket changes no front end, so there is no Playwright task (TKT-21 is dormant here). The specification pages, S-F5-02 included, stay unchanged.
- The Platforms budget is met by sorted POSIX paths in every listing and in the facts, so the same tree gives the same bytes on Windows, macOS and Linux.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K10](#k10), [K12](#k12), [K14](#k14) | 4 of 4 |
| 3 | [K09](#k09), [K11](#k11) | 2 of 2 |
| 4 | [K13](#k13), [K16](#k16), [K18](#k18) | 3 of 3 |
| 5 | [K15](#k15) | 1 of 1 |
| 6 | [K17](#k17), [K19](#k19) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the importer model and of the Python importer scanner | 🧪 test-writer | none | [K08](#k08), [K09](#k09) |
| 1 | [K02](#k02) Tests of the areas rule of the claim judge | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K03](#k03) Tests of the changes field of a plan task | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests of the plan check of importers and of the importers facts | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests of the check of briefs that wait for a done ticket | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of the planning flow: refusal of unowned importers and warnings with the plan | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the ticket's areas in the claims of a run | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K08](#k08) The importer model NameImporters | 🐍 implementer | [K01](#k01) | [K09](#k09) |
| 2 | [K10](#k10) The decision STOP_OUTSIDE of a claim judgement | 🐍 implementer | [K02](#k02) | [K11](#k11) |
| 2 | [K12](#k12) The changes field of a plan task | 🐍 implementer | [K03](#k03) | [K13](#k13) |
| 2 | [K14](#k14) The check of briefs that wait for a done ticket | 🐍 implementer | [K05](#k05) | [K15](#k15), [K17](#k17) |
| 3 | [K09](#k09) The importer scanner interface and the Python importer scanner | 🐍 implementer | [K01](#k01), [K08](#k08) | [K13](#k13), [K18](#k18), [K19](#k19) |
| 3 | [K11](#k11) The ticket's areas in the claim judge | 🐍 implementer | [K02](#k02), [K10](#k10) | [K13](#k13), [K16](#k16), [K18](#k18) |
| 4 | [K13](#k13) The plan check of importers and the importers facts | 🐍 implementer | [K04](#k04), [K09](#k09), [K11](#k11), [K12](#k12) | [K15](#k15), [K17](#k17), [K19](#k19) |
| 4 | [K16](#k16) The ticket's areas in the claims of a run | 🐍 implementer | [K07](#k07), [K11](#k11) | [K17](#k17), [K19](#k19) |
| 4 | [K18](#k18) READMEs of engine/orchestrator and of the Python pack | 📝 doc-writer | [K09](#k09), [K11](#k11) | none |
| 5 | [K15](#k15) The planning flow refuses unowned importers and shows the warnings | 🐍 implementer | [K06](#k06), [K13](#k13), [K14](#k14) | [K17](#k17), [K19](#k19) |
| 6 | [K17](#k17) READMEs of module/ticket and conf | 📝 doc-writer | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | none |
| 6 | [K19](#k19) Technical pages: parity and the language pack interface | 📝 doc-writer | [K09](#k09), [K13](#k13), [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the importer model and of the Python importer scanner"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the areas rule of the claim judge"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the changes field of a plan task"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the plan check of importers and of the importers facts"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the check of briefs that wait for a done ticket"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the planning flow: refusal of unowned importers and warnings with the plan"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the ticket's areas in the claims of a run"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The importer model NameImporters"]:::implementer
    K10["K10 · 🐍 implementer<br/>The decision STOP_OUTSIDE of a claim judgement"]:::implementer
    K12["K12 · 🐍 implementer<br/>The changes field of a plan task"]:::implementer
    K14["K14 · 🐍 implementer<br/>The check of briefs that wait for a done ticket"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The importer scanner interface and the Python importer scanner"]:::implementer
    K11["K11 · 🐍 implementer<br/>The ticket's areas in the claim judge"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The plan check of importers and the importers facts"]:::implementer
    K16["K16 · 🐍 implementer<br/>The ticket's areas in the claims of a run"]:::implementer
    K18["K18 · 📝 doc-writer<br/>READMEs of engine/orchestrator and of the Python pack"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The planning flow refuses unowned importers and shows the warnings"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of module/ticket and conf"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>Technical pages: parity and the language pack interface"]:::doc_writer
  end
  K01 --> K08
  K02 --> K10
  K03 --> K12
  K05 --> K14
  K01 --> K09
  K08 --> K09
  K02 --> K11
  K10 --> K11
  K04 --> K13
  K09 --> K13
  K11 --> K13
  K12 --> K13
  K07 --> K16
  K11 --> K16
  K09 --> K18
  K11 --> K18
  K06 --> K15
  K13 --> K15
  K14 --> K15
  K13 --> K17
  K14 --> K17
  K15 --> K17
  K16 --> K17
  K09 --> K19
  K13 --> K19
  K15 --> K19
  K16 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the importer model and of the Python importer scanner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/pack/importer/test_importer.py`
- `tests/extension/pack/python/importer/test_importer.py`

**Done when:** `uv run pytest tests/model/extension/pack/importer tests/extension/pack/python/importer -n 2` runs and the new tests fail only because hscaffold.model.extension.pack.importer and hscaffold.extension.pack.python.importer do not exist yet; `uv run ruff check` on the two files passes.

**Brief:**

Write the tests of the model NameImporters and of PythonImporterScanner, before their code (TKT-4). They apply REQ-T06-35 criteria 1 and 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), the Platforms budget (docs/specs/05-non-functional/platforms.md: the same tree gives the same bytes on every system) and the language pack page (docs/technical/interfaces/language-pack.md).

1. tests/model/extension/pack/importer/test_importer.py, class TestNameImporters, with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Also check that importers are sorted and de-duplicated, and assert each specific SE exception.
2. tests/extension/pack/python/importer/test_importer.py, class TestPythonImporterScanner. Build small trees in tmp_path (src/pkg/..., tests/...) and cover these cases:
   - a `from X import Name` importer is listed;
   - a relative import is resolved;
   - an import re-exported by a package __init__.py counts for the defining file, and that __init__.py is listed as an importer too;
   - the defining file is never its own importer;
   - a private name (leading underscore) is not listed;
   - a file that does not parse is skipped without an error;
   - folders starting with '.' and the SKIPPED_FOLDERS are not read;
   - a folder entry ending with '/' and a file entry select the names;
   - a leading 'src' segment is left out of the module name;
   - the output is sorted by name with sorted importers, as POSIX paths.

No mocks: real files. Tests need no docstrings or import comments. Follow AGENT.md's Tests section.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):
class NameImporters(BaseModel)
    model_config: extra="forbid", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack
    NAME_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"
    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName
    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile
    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters
Exceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:
    SEInvalidNameImportersException(SEInvalidModelException)
    SENameImportersInvalidFile(SEInvalidNameImportersException)
    SENameImportersInvalidImporters(SEInvalidNameImportersException)
    SENameImportersInvalidName(SEInvalidNameImportersException)

Module hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):
class ImporterScanner(ABC)
    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves
    def __init__(self, logger: Optional[Logger] = None) -> None
    @abstractmethod
    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]
        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.

Module hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):
class PythonImporterScanner(ImporterScanner)
    PACK_ID: ClassVar[str] = "python"
    SOURCE_ROOT: ClassVar[str] = "src"
    PACKAGE_FILE: ClassVar[str] = "__init__.py"
    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = ("__pycache__", "build", "dist", "node_modules", "venv")
    def __init__(self, logger: Optional[Logger] = None) -> None
    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]
Behaviour of PythonImporterScanner.importers:
- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.
- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.
- A public name is a class, function or async function at module level whose name has no leading underscore.
- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.
- The defining file is never listed as its own importer.
- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].
- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.

### <a id="k02"></a>K02: Tests of the areas rule of the claim judge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/fix/area/test_area.py`
- `tests/engine/orchestrator/fix/judge/test_area.py`
- `tests/model/engine/orchestrator/fix/judgement/test_enums.py`
- `tests/model/engine/orchestrator/fix/judgement/test_judgement.py`

**Done when:** `uv run pytest tests/engine/orchestrator/fix tests/model/engine/orchestrator/fix/judgement -n 2` runs and the new tests fail only because TicketArea, ClaimDecision.STOP_OUTSIDE and the areas parameter of ClaimJudge are missing; the tests that exist today still pass.

**Brief:**

Write, before the code (TKT-4), the tests of the ticket's areas in the routing of a proved blocking file. They apply REQ-T06-35 criteria 5, 6 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

1. tests/engine/orchestrator/fix/area/test_area.py, class TestTicketArea. Cover:
   - a folder area holds the paths below it, and not a sibling that only shares a prefix ('src/a/' against 'src/ab/x.py');
   - a file area holds only itself;
   - '\\' and './' are normalised;
   - an empty list holds nothing;
   - '*' and empty entries are dropped.
2. tests/engine/orchestrator/fix/judge/test_area.py, class TestClaimJudgeAreas. Reuse tests/engine/orchestrator/fix/scripted_check.py (ScriptedClaimCheck) and the set-up of tests/engine/orchestrator/fix/judge/test_judge.py: read them and do not change test_judge.py unless a test there must follow the new order of the parameters. Cover:
   - a proved unowned file inside the areas is GIVE to the blocked task;
   - outside them it is STOP_OUTSIDE, with no owner and a reason naming the file;
   - with areas=None it is GIVE, as today;
   - an owned file is FIX, whatever the areas;
   - an unowned file the development branch changed is STOP_REBUILD, whatever the areas;
   - a source file claimed by a test-writer goes to its coding task, or is STOP_PLAN, whatever the areas;
   - a claim that is not proved is RETURN.
3. test_enums.py: add STOP_OUTSIDE to the expected members and values of ClaimDecision.
4. test_judgement.py: STOP_OUTSIDE stops and takes no owner.

Real git trees as the existing judge tests use them, no mocks.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.fix.judgement.enums:
ClaimDecision(StrEnum) gains the member STOP_OUTSIDE = "stop-outside": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.

Module hscaffold.model.engine.orchestrator.fix.judgement.judgement:
ClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).
    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.
    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.

Module hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):
class TicketArea
    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None
    areas: List[str]  - the areas normalised: '\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order
    def holds(self, path: str) -> bool
        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.

Module hscaffold.engine.orchestrator.fix.judge.judge:
class ClaimJudge
    OUTSIDE_REASON: ClassVar[str] = "{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved."
    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None
    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)
    owner_of, is_source and coding_task are unchanged
    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged
The decision order is unchanged except for step 6:
1. A claim that needs no proof is NEEDLESS.
2. An unowned file that the development branch changed is STOP_REBUILD.
3. A claim that is not proved is RETURN.
4. A file owned by a task is FIX to that owner.
5. An unowned file whose proof did not run is STOP_UNOWNED.
6. For an unowned file whose claim is proved:
   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;
   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);
   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.

### <a id="k03"></a>K03: Tests of the changes field of a plan task

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/graph/task/test_task.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/graph/task -n 2` runs and the new tests fail only because the field changes and SEPlanTaskInvalidChanges are missing.

**Brief:**

Extend TestPlanTask in tests/model/engine/orchestrator/run/graph/task/test_task.py, before the code (TKT-4), for the new field `changes`: the public names a task renames, moves, removes or gives another signature. This is how a plan says which public name it changes (REQ-T06-35 criterion 2, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md; UC-F5-02, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md; D67, docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Cover:
- the default is [];
- None becomes [];
- a valid list, with backticks stripped and duplicates dropped in order;
- bad values raise SEPlanTaskInvalidChanges: a non-list, a non-string, an empty string, 'Name' with no dot, 'pkg.1bad';
- model_dump(mode="json", by_alias=True) leaves out the key 'changes' when it is empty, and writes it when it is not;
- the round trip through model_validate keeps changes.

Also check that the dump of a task without changes equals the dump a task had before the field: the same keys as today. Keep the six model tests of AGENT.md passing, updated for the new field.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.graph.task.task:
class PlanTask(BaseModel): its fields, config and validators are unchanged, plus:
    CHANGE_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"
    changes: List[str] = Field(default=[], description="The public names the task renames, moves, removes or gives another signature, for their importers.")
    @field_validator("changes", mode="before") validate_changes(cls, value: JsonValue) -> List[str]:
        None becomes []. Each entry is stripped and the backticks around it are removed. Each must match CHANGE_PATTERN (package.module.Name or package.module.Class.method). Duplicates are dropped, keeping the first. A non-list, a non-string, an empty entry or an entry that does not match raises SEPlanTaskInvalidChanges.
    Serialisation: model_dump and model_dump_json leave out the key 'changes' when the list is empty (a wrap model_serializer), so the dump and the digest of every task written before the field stay the same. A non-empty list is written under the key 'changes'.
Exceptions: SEPlanTaskInvalidChanges(SEInvalidPlanTaskException) in src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py, sorted among the others. It is re-exported by hscaffold.model.engine.orchestrator.run.graph.task.exception in its sorted __all__.

### <a id="k04"></a>K04: Tests of the plan check of importers and of the importers facts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/importer/test_importer.py`
- `tests/module/ticket/plan/fact/test_importer.py`

**Done when:** `uv run pytest tests/module/ticket/plan/importer tests/module/ticket/plan/fact -n 2` runs; the new tests fail only because hscaffold.module.ticket.plan.importer and the importers parameter of PlannerFacts are missing, and the tests that exist in tests/module/ticket/plan/fact still pass.

**Brief:**

Write, before the code (TKT-4), the tests of PlanImporters and of the Importers section of the planner's facts. They apply REQ-T06-35 criteria 1 to 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

1. tests/module/ticket/plan/importer/test_importer.py, class TestPlanImporters. Build a tmp_path tree with src/pkg/mod.py, which defines Name, and importers inside and outside the areas. Use PlanTask tasks (see tests/module/ticket/plan/helpers.py, a_task, read-only). Cover:
   - an unowned importer inside the areas is a problem naming the name and the file, and check() raises SEPlanImporterUnownedError, an SEGraphError, with field 'changes' and the task ids;
   - an importer owned by a task, or by a folder entry, gives nothing;
   - an importer outside the areas is a warning, never a problem;
   - a Class.method change counts only the importers that write '.method' or 'def method';
   - a name no scanner lists gives the UNKNOWN warning and no problem;
   - a configured pack with no scanner ('typescript') appears in unlisted() and in a warning, and refuses nothing;
   - a plan with no changes gives no problem;
   - listing() returns the names of the areas.
2. tests/module/ticket/plan/fact/test_importer.py, class TestPlannerFactsImporters. PlannerFacts(root, tickets, importers=PlanImporters(root, ["python", "typescript"])).write(row), with a row whose where names the folders. Cover:
   - the facts hold the '## Importers' section with each name, its file and its importers;
   - the line of the unlisted pack is there;
   - without importers the section says no language pack was given;
   - the same inputs give the same bytes.

No mocks.

Interface (the tests and the code meet on it): Used, defined by other tasks: NameImporters(name: str, file: str, importers: List[str]) in hscaffold.model.extension.pack.importer.importer; ImporterScanner (PACK_ID, importers(root, paths) -> List[NameImporters]) in hscaffold.extension.pack.importer; PythonImporterScanner (PACK_ID "python") in hscaffold.extension.pack.python.importer.importer; TicketArea(areas).holds(path) in hscaffold.engine.orchestrator.fix.area.area; FileOwnership(entries: Mapping[str, Sequence[str]]).owner(path) -> Optional[str] in hscaffold.engine.orchestrator.worktree.ownership.ownership; PlanTask.changes: List[str] in hscaffold.model.engine.orchestrator.run.graph.task.task; SEGraphError(cause: str, action: str, task_ids: Optional[List[str]] = None, field: Optional[str] = None) in hscaffold.engine.orchestrator.run.graph.exception.

Module hscaffold.module.ticket.plan.importer.importer (src/hscaffold/module/ticket/plan/importer/importer.py):
class PlanImporters
    SCANNERS: ClassVar[Tuple[Type[ImporterScanner], ...]] = (PythonImporterScanner,)
    PROBLEM_LINE: ClassVar[str] = "{path} imports {name}, which task {task} changes, and no task owns it: give it to a task, inside the ticket's areas."
    WARNING_LINE: ClassVar[str] = "{path} imports {name}, which task {task} changes, and no task owns it: it is outside the ticket's areas, so the plan is not refused."
    UNKNOWN_LINE: ClassVar[str] = "Task {task} changes {name}, whose importers no language pack lists, so the plan check refuses nothing for it."
    UNLISTED_LINE: ClassVar[str] = "The {pack} pack cannot list the importers of a name, so the plan check refuses nothing for its files."
    ACTION: ClassVar[str] = "Give each of these files to a task, or leave the name out of changes."
    def __init__(self, root: Path, pack_ids: Sequence[str], logger: Optional[Logger] = None) -> None
    root: Path; pack_ids: List[str]; scanners: List[ImporterScanner]  - one new scanner per pack id whose SCANNERS class has that PACK_ID, in pack order
    def unlisted(self) -> List[str]  - the pack ids with no scanner, in order
    def listing(self, paths: Sequence[str]) -> List[NameImporters]  - every scanner's importers(root, paths), merged and sorted by name
    def problems(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]
    def warnings(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]
    def check(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> None  - raises SEPlanImporterUnownedError(cause=" ".join(problems), action=ACTION, task_ids=&lt;ids of the changing tasks, in plan order>, field="changes") when problems() is not empty, after an ERROR log
Rules:
- The names are resolved against listing(areas + every file of every task).
- A change 'a.b.Name' matches the listed name 'a.b.Name'. A change 'a.b.Class.method' matches the listed name 'a.b.Class', and only the importers whose text holds '.method' or 'def method' as a word count.
- A change that matches no listed name gives one UNKNOWN_LINE warning.
- An importer is owned when FileOwnership({task.id: task.files for task in tasks}).owner(path) is not None. An owned importer gives nothing.
- An unowned importer gives a PROBLEM_LINE when TicketArea(areas).holds(path), and a WARNING_LINE otherwise.
- Each (path, name) is said once, in plan order then path order.
- warnings() also starts with one UNLISTED_LINE per unlisted pack.
- A plan with no changes gives no problem and only the unlisted lines.
- No brief text is logged, only ids and counts.

Exceptions, module hscaffold.module.ticket.plan.importer.exception (src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py, re-exported in a sorted __all__):
    SEPlanImporterError(SEGraphError)  - Base class for every error raised while checking the importers of a plan.
    SEPlanImporterUnownedError(SEPlanImporterError)  - Raised when a file inside the ticket's areas imports a changed name and no task owns it.

Module hscaffold.module.ticket.plan.fact.fact:
class PlannerFacts
    IMPORTERS_TITLE: ClassVar[str] = "## Importers"
    IMPORTERS_RULE: ClassVar[str] = "A task that renames, moves or removes one of these names, or gives it another signature, lists it in its `changes`, and every file that imports it inside the ticket's areas is given to a task, or the plan is refused."
    NO_PACK_LINE: ClassVar[str] = "No language pack was given, so no importer is listed."
    def __init__(self, root: Path, tickets: Path, text_file: Optional[TextFile] = None, importers: Optional[PlanImporters] = None, logger: Optional[Logger] = None) -> None
    def write(self, row: RoadmapTicketRow) -> Path  - signature unchanged
    held, holders and FILE_NAME are unchanged
write() adds the Importers section after the prerequisites:
- the title, a blank line, then IMPORTERS_RULE and a blank line;
- one line per listed name of the row's areas: - `<name>` (`<file>`): `<importer>`, `<importer>`, or: no importer;
- then one UNLISTED_LINE per unlisted pack, as a bullet;
- 'None.' when there is neither;
- NO_PACK_LINE when importers is None.
The row's areas are the paths between backticks in row.where, with '\\' read as '/', and a path that names a folder below root written with one trailing '/'. The same inputs give the same bytes.

### <a id="k05"></a>K05: Tests of the check of briefs that wait for a done ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/wait/test_wait.py`

**Done when:** `uv run pytest tests/module/ticket/plan/wait -n 2` runs and fails only because hscaffold.module.ticket.plan.wait.wait does not exist yet.

**Brief:**

Write, before the code (TKT-4), tests/module/ticket/plan/wait/test_wait.py, class TestPlanWaitCheck. It covers REQ-T06-35 criterion 8: a brief that says a task waits for a ticket already done is flagged as a warning, never a refusal (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md; UC-F5-02, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md; D67, docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Use pytest.mark.parametrize on the phrases:
- each of the seven wait phrases is found;
- a sentence that names the start rule, or says the task starts once or after the other ticket, is no wait;
- "T1.02's file" and "once T1.02 merged its model" are no wait;
- backticks around the ID are ignored.

warnings():
- it flags each task and done ticket once, in plan order;
- it ignores a ticket that is not done;
- it leaves out the plan's own ticket;
- it returns [] with an empty done set.

Build tasks with PlanTask (tests/module/ticket/plan/helpers.py, a_task, read-only).

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.wait.wait (src/hscaffold/module/ticket/plan/wait/wait.py):
class PlanWaitCheck
    TICKET: ClassVar[str] = r"(?:(?:the )?(?:open )?ticket )?(T\d{1,2}\.\d{2})"
    WAITS: ClassVar[Tuple[Pattern[str], ...]]  - case-insensitive patterns, each with the ticket ID as group 1:
        rf"\bheld by {TICKET}"
        rf"\bopen ticket {TICKET}"
        rf"\b{TICKET} (?:is |stays |being )?(?:still )?open\b"
        rf"\bwait(?:s|ing)? (?:for|on|until) {TICKET}(?!'s)"
        rf"\b(?:until|once|when|after) {TICKET} (?:has |is )?(?:merges|lands|merged into develop first)\b"
        rf"\b(?:until|once|when|after) {TICKET} is merged\b"
        rf"\b{TICKET} (?:has not|is not|not) (?:yet )?(?:been )?merged\b"
    ORDERED: ClassVar[Pattern[str]] = re.compile(r"\bstarts? (?:only )?(?:once|after|from|when)\b|\bstart rule\b|\bas \S+ leaves (?:it|them)\b", re.IGNORECASE)  - a sentence it matches is no wait
    SENTENCE: ClassVar[Pattern[str]] = re.compile(r"(?&lt;=[.!?])\s+")
    WARNING_LINE: ClassVar[str] = "Task {task} waits for {ticket} in its brief, but {ticket} is already done."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def waits(self, brief: str) -> List[str]
        The ticket IDs the brief waits for, in upper case, each once, in the order first found. Backticks are removed and whitespace collapsed first, then each sentence (split on SENTENCE) that ORDERED does not match is searched with every pattern of WAITS.
    def warnings(self, ticket_id: str, tasks: Sequence[PlanTask], done: Set[str]) -> List[str]
        One WARNING_LINE per task and per ticket of waits(task.brief) that is in done and is not ticket_id, in plan order. Never raises and never refuses. Logs only ids and counts, never brief text.

### <a id="k06"></a>K06: Tests of the planning flow: refusal of unowned importers and warnings with the plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/planning/importer/test_importer.py`
- `tests/module/ticket/plan/planning/wait/test_wait.py`

**Done when:** `uv run pytest tests/module/ticket/plan/planning/importer tests/module/ticket/plan/planning/wait -n 2` runs and the new tests fail only because the planning flow does not check importers or waits yet; `uv run pytest tests/module/ticket/plan/planning -n 2` still passes for the tests that exist today.

**Brief:**

Write, before the code (TKT-4), the tests of TicketPlanning.plan. They cover REQ-T06-35 criteria 1 to 4 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md: the new refusal beside the questions, the existing refusals unchanged), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), the plan view S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md: warnings shown with the plan) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Reuse, read-only, tests/module/ticket/plan/planning/helpers.py (project, planning, adapter, an_answer, valid_tasks, prompts) and tests/module/ticket/plan/question/conftest.py (terminal). Give the project a harness.yaml with the python language and small src/ files under the roadmap row's areas. The folder tests/module/ticket/plan/planning is at its limit of five files, so write only in the two new sub-folders.

1. importer/test_importer.py, class TestPlanningImporters. Cover:
   - a first answer with a task whose changes name has an unowned importer inside the areas is refused, and the second prompt's problem names the file;
   - a valid second answer writes PLAN.md;
   - two such answers raise SETicketPlanInvalid and write no PLAN.md;
   - an importer outside the areas is printed as a WARNING line with the plan view, with ExitCode.SUCCESS;
   - planner-facts.md holds the '## Importers' section;
   - a typescript language is printed as the unlisted warning and refuses nothing.
2. wait/test_wait.py, class TestPlanningWaits. A task brief that waits for a ticket whose PLAN.md push line is approved (done through DoneTickets.finished, no git needed) is printed as a WARNING line, and the plan is still written with ExitCode.SUCCESS. A brief that waits for an open ticket prints nothing.

No mocks: the stand-in adapter of the helpers.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.planning: class TicketPlanning(TicketFlow). Its public signatures are unchanged:
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None
    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode
Behaviour added to plan():
- areas = StartArea(root).paths(row), with StartArea from hscaffold.module.ticket.start.rule.area.area.
- importers = PlanImporters(root, [pack_id for pack_id, _ in PackSet().entries(config)]), with PlanImporters from hscaffold.module.ticket.plan.importer.importer and PackSet from hscaffold.module.setup.generation.pack.set. The facts are written by PlannerFacts(root, &lt;tickets folder>, importers=importers).write(row), so tests-evidences/planner-facts.md holds the '## Importers' section.
- After PlanArrangement().arrange(answer.tasks), importers.check(tasks, areas) runs. Its SEPlanImporterUnownedError (hscaffold.module.ticket.plan.importer.exception, a subclass of SEGraphError) refuses the answer like any graph refusal: its cause becomes the {{problem}} of the next prompt. After ANSWERS_MAX (2) refused answers, SETicketPlanInvalid is raised and no PLAN.md is written.
- Whenever the plan view is printed (a new plan, or one awaiting approval shown again), it is followed by one console line of LineKind.WARNING per warning, in this order:
  - importers.warnings(plan tasks, areas);
  - PlanWaitCheck().warnings(ticket_id, plan tasks, await DoneTickets(root, config.git.development_branch).done()), with PlanWaitCheck from hscaffold.module.ticket.plan.wait.wait and DoneTickets from hscaffold.module.ticket.start.rule.done.done. DoneTickets(root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) has async done() -> Set[str], the merged tickets plus those whose PLAN.md push line is approved, and returns only the finished ones without git.
- Warnings never refuse the plan and never change the exit code: plan() returns ExitCode.SUCCESS. The existing refusals and the plan questions are unchanged. No brief text is logged.
- The planner prompt src/hscaffold/conf/templates/ticket/planner.md lists the task key `changes`: the public names, as package.module.Name or package.module.Class.method, that the task renames, moves, removes or gives another signature, empty otherwise.

### <a id="k07"></a>K07: Tests of the ticket's areas in the claims of a run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/claim/test_area.py`

**Done when:** `uv run pytest tests/module/ticket/run/claim -n 2` runs; the new tests fail only because TicketClaims takes no areas yet, and test_claim.py still passes.

**Brief:**

Write, before the code (TKT-4), tests/module/ticket/run/claim/test_area.py, class TestTicketClaimsAreas. It covers REQ-T06-35 criteria 5, 6 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Reuse, read-only, the set-up of tests/module/ticket/run/claim/test_claim.py and tests/module/ticket/run/claim/scripted_check.py. Cover:
- a proved claim on an unowned file inside the areas given to TicketClaims is judged GIVE to the blocked task; give() hands it to the integration's ownership; PLAN.md is unchanged and keeps its approval line; PROGRESS.md gains a CLAIM_EVENT naming the task and the file, once per judgement and again on a second round;
- the same claim on a file outside the areas is STOP_OUTSIDE: judgement.stops is True, its reason names the file, and give() hands nothing;
- with areas=None, TicketClaims reads the areas from the roadmap row of the ticket (docs/specs roadmap page of the stand-in project, the paths between backticks of its where);
- with no roadmap row, every proved unowned file is STOP_OUTSIDE;
- an owned file is FIX and a test-writer's source file goes to its coding task, whatever the areas.

No mocks.

Interface (the tests and the code meet on it): Used, defined by other tasks:
- ClaimDecision.STOP_OUTSIDE = "stop-outside" (hscaffold.model.engine.orchestrator.fix.judgement.enums);
- ClaimJudgement.stops, True for STOP_OUTSIDE (hscaffold.model.engine.orchestrator.fix.judgement.judgement);
- ClaimJudge(tasks, ownership, prover, drift, areas: Optional[Sequence[str]] = None, logger=None) (hscaffold.engine.orchestrator.fix.judge.judge). Areas None keeps today's GIVE. Otherwise a proved unowned file outside the areas is STOP_OUTSIDE, with reason "{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.", and inside them it is GIVE to the blocked task. A test-writer's source file, an owned file and a file changed on the development branch keep their rules, whatever the areas.
- StartArea(root).held(ticket_id) -> List[str] (hscaffold.module.ticket.start.rule.area.area): the areas of the roadmap row, [] when the row is unknown.

Module hscaffold.module.ticket.run.claim.claim:
class TicketClaims
    CLAIM_EVENT: ClassVar[str] = "{task} claimed {path}: {outcome}, {decision}"  - unchanged
    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], integration: TicketIntegration, load: TicketTestLoad, check: Optional[ClaimCheck] = None, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
    areas: Optional[List[str]]  - the areas given, or None until judge() reads them once with StartArea(root).held(ticket_id)
    def next_round(self) -> int  - unchanged
    def give(self, judgement: ClaimJudgement) -> None  - unchanged: gives the file only for GIVE with an owner
    async def judge(self, task_id: str, blocked_by: Sequence[str]) -> List[ClaimJudgement]
        It builds ClaimJudge(tasks, ownership, prover, drift, areas=self.areas) with the areas always resolved: an empty list holds no file, so every proved unowned file is STOP_OUTSIDE. It writes a CLAIM_EVENT to PROGRESS.md for every judgement but NEEDLESS, each time. It never writes PLAN.md.

### <a id="k08"></a>K08: The importer model NameImporters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/pack/importer/__init__.py`
- `src/hscaffold/model/extension/pack/importer/importer.py`
- `src/hscaffold/model/extension/pack/importer/exception/__init__.py`
- `src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/pack/importer -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/extension/pack/importer` and `uv run mypy src/hscaffold/model/extension/pack/importer` are clean.

**Brief:**

Create the Pydantic model NameImporters: one public name with the files that import it. The Python importer scanner returns it and the planner's facts list it (REQ-T06-35 criterion 1, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md; UC-F5-02, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md; D67, docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Follow AGENT.md's Pydantic models, Exceptions and Models (D37) rules, and the shape of src/hscaffold/model/extension/pack/toolchain/command/ (its model, exception/__init__.py and &lt;model>_exceptions.py):
- every field has a Field(description=...) and a validate_&lt;field> with mode="before";
- extra="forbid" and frozen=True;
- it imports only hscaffold.model and hscaffold.core.exception, and never logs.

The tests of K01 (tests/model/extension/pack/importer/test_importer.py) must pass.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):
class NameImporters(BaseModel)
    model_config: extra="forbid", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack
    NAME_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"
    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName
    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile
    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters
Exceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:
    SEInvalidNameImportersException(SEInvalidModelException)
    SENameImportersInvalidFile(SEInvalidNameImportersException)
    SENameImportersInvalidImporters(SEInvalidNameImportersException)
    SENameImportersInvalidName(SEInvalidNameImportersException)

Module hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):
class ImporterScanner(ABC)
    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves
    def __init__(self, logger: Optional[Logger] = None) -> None
    @abstractmethod
    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]
        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.

Module hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):
class PythonImporterScanner(ImporterScanner)
    PACK_ID: ClassVar[str] = "python"
    SOURCE_ROOT: ClassVar[str] = "src"
    PACKAGE_FILE: ClassVar[str] = "__init__.py"
    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = ("__pycache__", "build", "dist", "node_modules", "venv")
    def __init__(self, logger: Optional[Logger] = None) -> None
    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]
Behaviour of PythonImporterScanner.importers:
- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.
- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.
- A public name is a class, function or async function at module level whose name has no leading underscore.
- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.
- The defining file is never listed as its own importer.
- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].
- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.

### <a id="k10"></a>K10: The decision STOP_OUTSIDE of a claim judgement

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/fix/judgement/enums.py`
- `src/hscaffold/model/engine/orchestrator/fix/judgement/judgement.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/fix/judgement -n 2` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the decision STOP_OUTSIDE to ClaimDecision and make ClaimJudgement.stops true for it, so that a proved blocking file outside the ticket's areas stops the run and names the file. It applies REQ-T06-35 criterion 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

The wave's existing stop path raises SETicketRunTaskFailed with the judgement's reason for any stopping decision other than STOP_REBUILD and STOP_PLAN, so no other file changes. Keep the members listed under Attributes:, @unique, a kebab-case value, and the existing owner validators of the judgement. Models never log.

The model tests of K02 (tests/model/engine/orchestrator/fix/judgement/) must pass.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.fix.judgement.enums:
ClaimDecision(StrEnum) gains the member STOP_OUTSIDE = "stop-outside": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.

Module hscaffold.model.engine.orchestrator.fix.judgement.judgement:
ClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).
    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.
    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.

Module hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):
class TicketArea
    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None
    areas: List[str]  - the areas normalised: '\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order
    def holds(self, path: str) -> bool
        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.

Module hscaffold.engine.orchestrator.fix.judge.judge:
class ClaimJudge
    OUTSIDE_REASON: ClassVar[str] = "{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved."
    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None
    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)
    owner_of, is_source and coding_task are unchanged
    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged
The decision order is unchanged except for step 6:
1. A claim that needs no proof is NEEDLESS.
2. An unowned file that the development branch changed is STOP_REBUILD.
3. A claim that is not proved is RETURN.
4. A file owned by a task is FIX to that owner.
5. An unowned file whose proof did not run is STOP_UNOWNED.
6. For an unowned file whose claim is proved:
   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;
   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);
   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.

### <a id="k12"></a>K12: The changes field of a plan task

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/graph/task/task.py`
- `src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/graph/task/exception/__init__.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/graph/task tests/engine/orchestrator/run/journal tests/module/ticket/plan/document -n 2` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the field `changes` to PlanTask. It is how a task states the existing public names its interface changes or removes, which the plan check then judges (REQ-T06-35 criterion 2, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md; UC-F5-02, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md; D67, docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md). The bootstrap harness's field of the same name is the model (D63).

When the list is empty, the key must be left out of every dump. TicketPlanFile fingerprints tasks from model_dump, so existing plans keep their digest and their approval. Use a wrap model_serializer: Pydantic serializers are exempt from the public-raw-dict rule. Follow AGENT.md's Pydantic models rules. The model imports only hscaffold.model and hscaffold.core.exception, and never logs.

The tests of K03 (tests/model/engine/orchestrator/run/graph/task/test_task.py) must pass, and so must the tests that read plans today: tests/engine/orchestrator/run and tests/module/ticket/plan.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.graph.task.task:
class PlanTask(BaseModel): its fields, config and validators are unchanged, plus:
    CHANGE_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"
    changes: List[str] = Field(default=[], description="The public names the task renames, moves, removes or gives another signature, for their importers.")
    @field_validator("changes", mode="before") validate_changes(cls, value: JsonValue) -> List[str]:
        None becomes []. Each entry is stripped and the backticks around it are removed. Each must match CHANGE_PATTERN (package.module.Name or package.module.Class.method). Duplicates are dropped, keeping the first. A non-list, a non-string, an empty entry or an entry that does not match raises SEPlanTaskInvalidChanges.
    Serialisation: model_dump and model_dump_json leave out the key 'changes' when the list is empty (a wrap model_serializer), so the dump and the digest of every task written before the field stay the same. A non-empty list is written under the key 'changes'.
Exceptions: SEPlanTaskInvalidChanges(SEInvalidPlanTaskException) in src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py, sorted among the others. It is re-exported by hscaffold.model.engine.orchestrator.run.graph.task.exception in its sorted __all__.

### <a id="k14"></a>K14: The check of briefs that wait for a done ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/wait/__init__.py`
- `src/hscaffold/module/ticket/plan/wait/wait.py`

**Done when:** `uv run pytest tests/module/ticket/plan/wait -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/module/ticket/plan/wait` is clean.

**Brief:**

Create PlanWaitCheck. It finds the tickets a task's brief says it waits for, and warns about those already done: a warning shown with the plan, never a refusal. It applies REQ-T06-35 criterion 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Port the patterns of .claude/scripts/bootstrap_harness/plans/wait/plan_stale_waits.py (D63), but take the done tickets as a set given by the caller: the class runs no git and no process. Follow AGENT.md:
- patterns as ClassVar constants;
- banners and docstrings;
- lazy DEBUG and INFO logs with ids and counts only, never brief text.

The tests of K05 (tests/module/ticket/plan/wait/test_wait.py) must pass.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.wait.wait (src/hscaffold/module/ticket/plan/wait/wait.py):
class PlanWaitCheck
    TICKET: ClassVar[str] = r"(?:(?:the )?(?:open )?ticket )?(T\d{1,2}\.\d{2})"
    WAITS: ClassVar[Tuple[Pattern[str], ...]]  - case-insensitive patterns, each with the ticket ID as group 1:
        rf"\bheld by {TICKET}"
        rf"\bopen ticket {TICKET}"
        rf"\b{TICKET} (?:is |stays |being )?(?:still )?open\b"
        rf"\bwait(?:s|ing)? (?:for|on|until) {TICKET}(?!'s)"
        rf"\b(?:until|once|when|after) {TICKET} (?:has |is )?(?:merges|lands|merged into develop first)\b"
        rf"\b(?:until|once|when|after) {TICKET} is merged\b"
        rf"\b{TICKET} (?:has not|is not|not) (?:yet )?(?:been )?merged\b"
    ORDERED: ClassVar[Pattern[str]] = re.compile(r"\bstarts? (?:only )?(?:once|after|from|when)\b|\bstart rule\b|\bas \S+ leaves (?:it|them)\b", re.IGNORECASE)  - a sentence it matches is no wait
    SENTENCE: ClassVar[Pattern[str]] = re.compile(r"(?&lt;=[.!?])\s+")
    WARNING_LINE: ClassVar[str] = "Task {task} waits for {ticket} in its brief, but {ticket} is already done."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def waits(self, brief: str) -> List[str]
        The ticket IDs the brief waits for, in upper case, each once, in the order first found. Backticks are removed and whitespace collapsed first, then each sentence (split on SENTENCE) that ORDERED does not match is searched with every pattern of WAITS.
    def warnings(self, ticket_id: str, tasks: Sequence[PlanTask], done: Set[str]) -> List[str]
        One WARNING_LINE per task and per ticket of waits(task.brief) that is in done and is not ticket_id, in plan order. Never raises and never refuses. Logs only ids and counts, never brief text.

### <a id="k09"></a>K09: The importer scanner interface and the Python importer scanner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K01](#k01), [K08](#k08) | [K13](#k13), [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/importer.py`
- `src/hscaffold/extension/pack/python/importer/__init__.py`
- `src/hscaffold/extension/pack/python/importer/importer.py`

**Done when:** `uv run pytest tests/extension/pack/python/importer -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the three files are clean.

**Brief:**

Create the optional interface ImporterScanner of a language pack and its Python implementation, which lists the files importing each public name with ast only. It applies REQ-T06-35 criteria 1 and 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), the Platforms budget (docs/specs/05-non-functional/platforms.md) and the language pack page (docs/technical/interfaces/language-pack.md).

The interface sits beside the pack's other shared interfaces (src/hscaffold/extension/pack/scanner.py) and is matched to a pack by PACK_ID, as the pack's linter and settings readers are (src/hscaffold/extension/pack/python/linter/linter.py). Do not change src/hscaffold/extension/pack/pack.py or src/hscaffold/extension/pack/python/python.py.

Port the reading of .claude/scripts/bootstrap_harness/plans/importer/source_importers.py (D63) into this class, to the engine's rules:
- AGENT.md: layers, one class per file, banners, docstrings, lazy logs, typing from typing, no module-level code;
- the pack reads files, never runs a process, never prints;
- return NameImporters models, never a dictionary (D66).

The tests of K01 (tests/extension/pack/python/importer/test_importer.py) must pass.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):
class NameImporters(BaseModel)
    model_config: extra="forbid", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack
    NAME_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"
    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName
    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile
    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters
Exceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:
    SEInvalidNameImportersException(SEInvalidModelException)
    SENameImportersInvalidFile(SEInvalidNameImportersException)
    SENameImportersInvalidImporters(SEInvalidNameImportersException)
    SENameImportersInvalidName(SEInvalidNameImportersException)

Module hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):
class ImporterScanner(ABC)
    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves
    def __init__(self, logger: Optional[Logger] = None) -> None
    @abstractmethod
    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]
        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.

Module hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):
class PythonImporterScanner(ImporterScanner)
    PACK_ID: ClassVar[str] = "python"
    SOURCE_ROOT: ClassVar[str] = "src"
    PACKAGE_FILE: ClassVar[str] = "__init__.py"
    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = ("__pycache__", "build", "dist", "node_modules", "venv")
    def __init__(self, logger: Optional[Logger] = None) -> None
    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]
Behaviour of PythonImporterScanner.importers:
- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.
- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.
- A public name is a class, function or async function at module level whose name has no leading underscore.
- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.
- The defining file is never listed as its own importer.
- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].
- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.

### <a id="k11"></a>K11: The ticket's areas in the claim judge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K10](#k10) | [K13](#k13), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/fix/area/__init__.py`
- `src/hscaffold/engine/orchestrator/fix/area/area.py`
- `src/hscaffold/engine/orchestrator/fix/judge/judge.py`

**Done when:** `uv run pytest tests/engine/orchestrator/fix -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy` on the three files is clean.

**Brief:**

Create TicketArea, the predicate that says whether a path lies in a ticket's areas, and give ClaimJudge the ticket's areas. A proved blocking file that no task owns then goes to the blocked task inside the areas and stops the run outside them. It applies REQ-T06-35 criteria 5, 6 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

The new areas parameter is optional and sits before logger, so the existing callers keep working. Follow AGENT.md:
- banners, sync before async;
- a docstring on every method with Args, Returns and Raises;
- DEBUG for the decision, WARNING for the stop;
- lazy log arguments;
- the logger taken last and stored by the class itself.

The engine tests of K02 (tests/engine/orchestrator/fix/area/test_area.py, tests/engine/orchestrator/fix/judge/test_area.py) and tests/engine/orchestrator/fix/judge/test_judge.py must pass.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.fix.judgement.enums:
ClaimDecision(StrEnum) gains the member STOP_OUTSIDE = "stop-outside": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.

Module hscaffold.model.engine.orchestrator.fix.judgement.judgement:
ClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).
    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.
    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.

Module hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):
class TicketArea
    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None
    areas: List[str]  - the areas normalised: '\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order
    def holds(self, path: str) -> bool
        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.

Module hscaffold.engine.orchestrator.fix.judge.judge:
class ClaimJudge
    OUTSIDE_REASON: ClassVar[str] = "{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved."
    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None
    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)
    owner_of, is_source and coding_task are unchanged
    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged
The decision order is unchanged except for step 6:
1. A claim that needs no proof is NEEDLESS.
2. An unowned file that the development branch changed is STOP_REBUILD.
3. A claim that is not proved is RETURN.
4. A file owned by a task is FIX to that owner.
5. An unowned file whose proof did not run is STOP_UNOWNED.
6. For an unowned file whose claim is proved:
   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;
   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);
   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.

### <a id="k13"></a>K13: The plan check of importers and the importers facts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K09](#k09), [K11](#k11), [K12](#k12) | [K15](#k15), [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/importer/__init__.py`
- `src/hscaffold/module/ticket/plan/importer/importer.py`
- `src/hscaffold/module/ticket/plan/importer/exception/__init__.py`
- `src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py`
- `src/hscaffold/module/ticket/plan/fact/fact.py`

**Done when:** `uv run pytest tests/module/ticket/plan/importer tests/module/ticket/plan/fact -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy` on the five files is clean.

**Brief:**

Create PlanImporters:
- it lists the importers of the public names of the ticket's areas for the planner's facts;
- it refuses a plan where an importer inside the areas of a name a task changes has no owner;
- it warns about one outside them, and about a language pack that cannot list importers.

Add the Importers section to PlannerFacts.write. It applies REQ-T06-35 criteria 1 to 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md: the one new refusal beside the questions), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) and the repository layout's layers (docs/specs/03-technical/repository-layout.md: module uses engine, extension and model).

Port the logic of .claude/scripts/bootstrap_harness/plans/importer/plan_importers.py (D63) to the engine's rules. Notes:
- PlannerFacts cannot import StartArea, which imports PlannerFacts, so read the row's areas in a private helper of PlannerFacts.
- The new importers parameter of PlannerFacts is optional and sits before logger, so its existing callers keep working.
- The error family follows AGENT.md's Exceptions: SE names, the base first, log at ERROR before the raise, cause and action messages.
- Do not change src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py: only import FileOwnership.

The tests of K04 (tests/module/ticket/plan/importer/test_importer.py, tests/module/ticket/plan/fact/test_importer.py) and tests/module/ticket/plan/fact/ must pass.

Interface (the tests and the code meet on it): Used, defined by other tasks: NameImporters(name: str, file: str, importers: List[str]) in hscaffold.model.extension.pack.importer.importer; ImporterScanner (PACK_ID, importers(root, paths) -> List[NameImporters]) in hscaffold.extension.pack.importer; PythonImporterScanner (PACK_ID "python") in hscaffold.extension.pack.python.importer.importer; TicketArea(areas).holds(path) in hscaffold.engine.orchestrator.fix.area.area; FileOwnership(entries: Mapping[str, Sequence[str]]).owner(path) -> Optional[str] in hscaffold.engine.orchestrator.worktree.ownership.ownership; PlanTask.changes: List[str] in hscaffold.model.engine.orchestrator.run.graph.task.task; SEGraphError(cause: str, action: str, task_ids: Optional[List[str]] = None, field: Optional[str] = None) in hscaffold.engine.orchestrator.run.graph.exception.

Module hscaffold.module.ticket.plan.importer.importer (src/hscaffold/module/ticket/plan/importer/importer.py):
class PlanImporters
    SCANNERS: ClassVar[Tuple[Type[ImporterScanner], ...]] = (PythonImporterScanner,)
    PROBLEM_LINE: ClassVar[str] = "{path} imports {name}, which task {task} changes, and no task owns it: give it to a task, inside the ticket's areas."
    WARNING_LINE: ClassVar[str] = "{path} imports {name}, which task {task} changes, and no task owns it: it is outside the ticket's areas, so the plan is not refused."
    UNKNOWN_LINE: ClassVar[str] = "Task {task} changes {name}, whose importers no language pack lists, so the plan check refuses nothing for it."
    UNLISTED_LINE: ClassVar[str] = "The {pack} pack cannot list the importers of a name, so the plan check refuses nothing for its files."
    ACTION: ClassVar[str] = "Give each of these files to a task, or leave the name out of changes."
    def __init__(self, root: Path, pack_ids: Sequence[str], logger: Optional[Logger] = None) -> None
    root: Path; pack_ids: List[str]; scanners: List[ImporterScanner]  - one new scanner per pack id whose SCANNERS class has that PACK_ID, in pack order
    def unlisted(self) -> List[str]  - the pack ids with no scanner, in order
    def listing(self, paths: Sequence[str]) -> List[NameImporters]  - every scanner's importers(root, paths), merged and sorted by name
    def problems(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]
    def warnings(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]
    def check(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> None  - raises SEPlanImporterUnownedError(cause=" ".join(problems), action=ACTION, task_ids=&lt;ids of the changing tasks, in plan order>, field="changes") when problems() is not empty, after an ERROR log
Rules:
- The names are resolved against listing(areas + every file of every task).
- A change 'a.b.Name' matches the listed name 'a.b.Name'. A change 'a.b.Class.method' matches the listed name 'a.b.Class', and only the importers whose text holds '.method' or 'def method' as a word count.
- A change that matches no listed name gives one UNKNOWN_LINE warning.
- An importer is owned when FileOwnership({task.id: task.files for task in tasks}).owner(path) is not None. An owned importer gives nothing.
- An unowned importer gives a PROBLEM_LINE when TicketArea(areas).holds(path), and a WARNING_LINE otherwise.
- Each (path, name) is said once, in plan order then path order.
- warnings() also starts with one UNLISTED_LINE per unlisted pack.
- A plan with no changes gives no problem and only the unlisted lines.
- No brief text is logged, only ids and counts.

Exceptions, module hscaffold.module.ticket.plan.importer.exception (src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py, re-exported in a sorted __all__):
    SEPlanImporterError(SEGraphError)  - Base class for every error raised while checking the importers of a plan.
    SEPlanImporterUnownedError(SEPlanImporterError)  - Raised when a file inside the ticket's areas imports a changed name and no task owns it.

Module hscaffold.module.ticket.plan.fact.fact:
class PlannerFacts
    IMPORTERS_TITLE: ClassVar[str] = "## Importers"
    IMPORTERS_RULE: ClassVar[str] = "A task that renames, moves or removes one of these names, or gives it another signature, lists it in its `changes`, and every file that imports it inside the ticket's areas is given to a task, or the plan is refused."
    NO_PACK_LINE: ClassVar[str] = "No language pack was given, so no importer is listed."
    def __init__(self, root: Path, tickets: Path, text_file: Optional[TextFile] = None, importers: Optional[PlanImporters] = None, logger: Optional[Logger] = None) -> None
    def write(self, row: RoadmapTicketRow) -> Path  - signature unchanged
    held, holders and FILE_NAME are unchanged
write() adds the Importers section after the prerequisites:
- the title, a blank line, then IMPORTERS_RULE and a blank line;
- one line per listed name of the row's areas: - `<name>` (`<file>`): `<importer>`, `<importer>`, or: no importer;
- then one UNLISTED_LINE per unlisted pack, as a bullet;
- 'None.' when there is neither;
- NO_PACK_LINE when importers is None.
The row's areas are the paths between backticks in row.where, with '\\' read as '/', and a path that names a folder below root written with one trailing '/'. The same inputs give the same bytes.

### <a id="k16"></a>K16: The ticket's areas in the claims of a run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K11](#k11) | [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/claim/claim.py`
- `tests/module/ticket/run/claim/test_claim.py`
- `tests/module/ticket/run/wave/test_claim.py`

**Done when:** `uv run pytest tests/module/ticket/run/claim tests/module/ticket/run/wave tests/module/ticket/review/fix -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/module/ticket/run/claim/claim.py` is clean.

**Brief:**

Give TicketClaims the ticket's areas:
- they are given, or read once from the ticket's roadmap row with StartArea(root).held(ticket_id);
- they are passed to ClaimJudge, so a proved blocking file inside the areas that no task owns goes to the blocked task, which is retried with no stop for the person, with the plan's approval standing and the CLAIM_EVENT in PROGRESS.md each time;
- a file outside the areas stops the run and names the file.

It applies REQ-T06-35 criteria 5, 6 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

The new areas parameter is optional and sits before logger, so the wave and the review fix round keep building TicketClaims as they do. Do not change src/hscaffold/module/ticket/run/wave/wave.py or src/hscaffold/module/ticket/review/fix/fix.py: the wave already stops on any judgement whose stops is true, with its reason. Log the areas read at DEBUG, and the read of no area at WARNING.

The tests of K07 (tests/module/ticket/run/claim/test_area.py), tests/module/ticket/run/claim/test_claim.py, tests/module/ticket/run/wave/test_claim.py and tests/module/ticket/review/fix/test_claim.py must pass.

Interface (the tests and the code meet on it): Used, defined by other tasks:
- ClaimDecision.STOP_OUTSIDE = "stop-outside" (hscaffold.model.engine.orchestrator.fix.judgement.enums);
- ClaimJudgement.stops, True for STOP_OUTSIDE (hscaffold.model.engine.orchestrator.fix.judgement.judgement);
- ClaimJudge(tasks, ownership, prover, drift, areas: Optional[Sequence[str]] = None, logger=None) (hscaffold.engine.orchestrator.fix.judge.judge). Areas None keeps today's GIVE. Otherwise a proved unowned file outside the areas is STOP_OUTSIDE, with reason "{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.", and inside them it is GIVE to the blocked task. A test-writer's source file, an owned file and a file changed on the development branch keep their rules, whatever the areas.
- StartArea(root).held(ticket_id) -> List[str] (hscaffold.module.ticket.start.rule.area.area): the areas of the roadmap row, [] when the row is unknown.

Module hscaffold.module.ticket.run.claim.claim:
class TicketClaims
    CLAIM_EVENT: ClassVar[str] = "{task} claimed {path}: {outcome}, {decision}"  - unchanged
    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], integration: TicketIntegration, load: TicketTestLoad, check: Optional[ClaimCheck] = None, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
    areas: Optional[List[str]]  - the areas given, or None until judge() reads them once with StartArea(root).held(ticket_id)
    def next_round(self) -> int  - unchanged
    def give(self, judgement: ClaimJudgement) -> None  - unchanged: gives the file only for GIVE with an owner
    async def judge(self, task_id: str, blocked_by: Sequence[str]) -> List[ClaimJudgement]
        It builds ClaimJudge(tasks, ownership, prover, drift, areas=self.areas) with the areas always resolved: an empty list holds no file, so every proved unowned file is STOP_OUTSIDE. It writes a CLAIM_EVENT to PROGRESS.md for every judgement but NEEDLESS, each time. It never writes PLAN.md.

### <a id="k18"></a>K18: READMEs of engine/orchestrator and of the Python pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/extension/pack/python/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` print nothing.

**Brief:**

Update src/hscaffold/engine/orchestrator/README.md for TicketArea and the areas rule of ClaimJudge: a proved blocking file inside the ticket's areas that no task owns goes to the blocked task, and one outside them stops the run (STOP_OUTSIDE). Update src/hscaffold/extension/pack/python/README.md for PythonImporterScanner, the pack's reading of the importers of each public name on the optional ImporterScanner interface. Sources: REQ-T06-35 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md) and the language pack page (docs/technical/interfaces/language-pack.md).

Follow the readme skill (.claude/skills/readme/): the root README's shape, prose on how it works, the Mermaid diagram updated. Draw no graph and touch no .graphify/ folder (TKT-29). Write in British English, with no em dash.

### <a id="k15"></a>K15: The planning flow refuses unowned importers and shows the warnings

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K13](#k13), [K14](#k14) | [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/planning.py`
- `src/hscaffold/conf/templates/ticket/planner.md`

**Done when:** `uv run pytest tests/module/ticket/plan/planning tests/module/ticket/plan/question -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/module/ticket/plan/planning.py` is clean.

**Brief:**

Wire the new checks into TicketPlanning.plan:
- the facts are written with PlanImporters;
- an answer with an unowned importer inside the areas is refused and sent back to the planner once, like any graph refusal;
- the warnings (importers outside the areas, packs that cannot list, briefs waiting for done tickets) are printed as WARNING lines with the plan view, with no change to the exit code.

Add the key `changes` to the planner prompt's list of task keys, with one line saying that every importer the facts list for a changed name gets an owner task. It applies REQ-T06-35 criteria 1 to 4 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Keep the flow's documented order: update the Notes of the class docstring to add the importer check after the arrangement and the warnings after the view. The changes to the private helpers' signatures are free, but the public ones stay unchanged. Keep every existing refusal and the plan questions as they are. Log no brief text.

The tests of K06 (tests/module/ticket/plan/planning/importer/, tests/module/ticket/plan/planning/wait/) and all of tests/module/ticket/plan/planning and tests/module/ticket/plan/question must pass.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.planning: class TicketPlanning(TicketFlow). Its public signatures are unchanged:
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None
    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode
Behaviour added to plan():
- areas = StartArea(root).paths(row), with StartArea from hscaffold.module.ticket.start.rule.area.area.
- importers = PlanImporters(root, [pack_id for pack_id, _ in PackSet().entries(config)]), with PlanImporters from hscaffold.module.ticket.plan.importer.importer and PackSet from hscaffold.module.setup.generation.pack.set. The facts are written by PlannerFacts(root, &lt;tickets folder>, importers=importers).write(row), so tests-evidences/planner-facts.md holds the '## Importers' section.
- After PlanArrangement().arrange(answer.tasks), importers.check(tasks, areas) runs. Its SEPlanImporterUnownedError (hscaffold.module.ticket.plan.importer.exception, a subclass of SEGraphError) refuses the answer like any graph refusal: its cause becomes the {{problem}} of the next prompt. After ANSWERS_MAX (2) refused answers, SETicketPlanInvalid is raised and no PLAN.md is written.
- Whenever the plan view is printed (a new plan, or one awaiting approval shown again), it is followed by one console line of LineKind.WARNING per warning, in this order:
  - importers.warnings(plan tasks, areas);
  - PlanWaitCheck().warnings(ticket_id, plan tasks, await DoneTickets(root, config.git.development_branch).done()), with PlanWaitCheck from hscaffold.module.ticket.plan.wait.wait and DoneTickets from hscaffold.module.ticket.start.rule.done.done. DoneTickets(root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) has async done() -> Set[str], the merged tickets plus those whose PLAN.md push line is approved, and returns only the finished ones without git.
- Warnings never refuse the plan and never change the exit code: plan() returns ExitCode.SUCCESS. The existing refusals and the plan questions are unchanged. No brief text is logged.
- The planner prompt src/hscaffold/conf/templates/ticket/planner.md lists the task key `changes`: the public names, as package.module.Name or package.module.Class.method, that the task renames, moves, removes or gives another signature, empty otherwise.

### <a id="k17"></a>K17: READMEs of module/ticket and conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update src/hscaffold/module/ticket/README.md for the plan check of importers, the Importers section of the planner's facts, the warnings shown with the plan view (importers outside the areas, packs that cannot list them, briefs that wait for a done ticket) and the areas rule of the claims of a run. Sources: REQ-T06-35 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).

Update src/hscaffold/conf/README.md for the new `changes` key the planner prompt (conf/templates/ticket/planner.md) asks for.

Follow the readme skill (.claude/skills/readme/): the root README's shape, prose on how it works, the Mermaid diagram updated. Draw no graph and touch no .graphify/ folder (TKT-29). Write in British English, with no em dash.

### <a id="k19"></a>K19: Technical pages: parity and the language pack interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K09](#k09), [K13](#k13), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`
- `docs/technical/interfaces/language-pack.md`

**Done when:** docs/technical/parity.md no longer lists T9.75 under "Speed-ups still to build" and describes the built behaviour; docs/technical/interfaces/language-pack.md documents ImporterScanner and NameImporters; `uv run pytest tests/layout -n 2 -k technical` (or the documentation checks that cover docs/technical) passes.

**Brief:**

In docs/technical/parity.md, move "A plan owns every file its tasks need: T9.75" out of "Speed-ups still to build", beside TKT-4 and TKT-19, into what the engine does. Say how:
- the planner's facts list the importers;
- the plan check refuses an unowned importer inside the areas and warns outside them;
- a proved blocking file inside the areas is given to the blocked task while one outside stops the run;
- a brief that waits for a done ticket is warned about.

In docs/technical/interfaces/language-pack.md, add the optional companion interface ImporterScanner (hscaffold.extension.pack.importer, matched to a pack by PACK_ID) and its model NameImporters (hscaffold.model.extension.pack.importer.importer). Say that the Python pack provides one, and that a pack without one cannot list importers, so the plan check refuses nothing for its files.

Sources: REQ-T06-35 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md). The specifications stay unchanged. Write in British English, with no em dash, and keep the pages' existing shape and links.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the importer model and of the Python importer scanner",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/pack/importer/test_importer.py",
      "tests/extension/pack/python/importer/test_importer.py"
    ],
    "brief": "Write the tests of the model NameImporters and of PythonImporterScanner, before their code (TKT-4). They apply REQ-T06-35 criteria 1 and 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), the Platforms budget (docs/specs/05-non-functional/platforms.md: the same tree gives the same bytes on every system) and the language pack page (docs/technical/interfaces/language-pack.md).\n\n1. tests/model/extension/pack/importer/test_importer.py, class TestNameImporters, with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Also check that importers are sorted and de-duplicated, and assert each specific SE exception.\n2. tests/extension/pack/python/importer/test_importer.py, class TestPythonImporterScanner. Build small trees in tmp_path (src/pkg/..., tests/...) and cover these cases:\n   - a `from X import Name` importer is listed;\n   - a relative import is resolved;\n   - an import re-exported by a package __init__.py counts for the defining file, and that __init__.py is listed as an importer too;\n   - the defining file is never its own importer;\n   - a private name (leading underscore) is not listed;\n   - a file that does not parse is skipped without an error;\n   - folders starting with '.' and the SKIPPED_FOLDERS are not read;\n   - a folder entry ending with '/' and a file entry select the names;\n   - a leading 'src' segment is left out of the module name;\n   - the output is sorted by name with sorted importers, as POSIX paths.\n\nNo mocks: real files. Tests need no docstrings or import comments. Follow AGENT.md's Tests section.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):\nclass NameImporters(BaseModel)\n    model_config: extra=\"forbid\", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack\n    NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName\n    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile\n    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters\nExceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:\n    SEInvalidNameImportersException(SEInvalidModelException)\n    SENameImportersInvalidFile(SEInvalidNameImportersException)\n    SENameImportersInvalidImporters(SEInvalidNameImportersException)\n    SENameImportersInvalidName(SEInvalidNameImportersException)\n\nModule hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):\nclass ImporterScanner(ABC)\n    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    @abstractmethod\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\n        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.\n\nModule hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):\nclass PythonImporterScanner(ImporterScanner)\n    PACK_ID: ClassVar[str] = \"python\"\n    SOURCE_ROOT: ClassVar[str] = \"src\"\n    PACKAGE_FILE: ClassVar[str] = \"__init__.py\"\n    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\"__pycache__\", \"build\", \"dist\", \"node_modules\", \"venv\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\nBehaviour of PythonImporterScanner.importers:\n- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.\n- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.\n- A public name is a class, function or async function at module level whose name has no leading underscore.\n- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.\n- The defining file is never listed as its own importer.\n- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].\n- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.",
    "done_when": "`uv run pytest tests/model/extension/pack/importer tests/extension/pack/python/importer -n 2` runs and the new tests fail only because hscaffold.model.extension.pack.importer and hscaffold.extension.pack.python.importer do not exist yet; `uv run ruff check` on the two files passes.",
    "interface": "Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):\nclass NameImporters(BaseModel)\n    model_config: extra=\"forbid\", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack\n    NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName\n    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile\n    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters\nExceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:\n    SEInvalidNameImportersException(SEInvalidModelException)\n    SENameImportersInvalidFile(SEInvalidNameImportersException)\n    SENameImportersInvalidImporters(SEInvalidNameImportersException)\n    SENameImportersInvalidName(SEInvalidNameImportersException)\n\nModule hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):\nclass ImporterScanner(ABC)\n    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    @abstractmethod\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\n        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.\n\nModule hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):\nclass PythonImporterScanner(ImporterScanner)\n    PACK_ID: ClassVar[str] = \"python\"\n    SOURCE_ROOT: ClassVar[str] = \"src\"\n    PACKAGE_FILE: ClassVar[str] = \"__init__.py\"\n    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\"__pycache__\", \"build\", \"dist\", \"node_modules\", \"venv\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\nBehaviour of PythonImporterScanner.importers:\n- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.\n- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.\n- A public name is a class, function or async function at module level whose name has no leading underscore.\n- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.\n- The defining file is never listed as its own importer.\n- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].\n- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the areas rule of the claim judge",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/fix/area/test_area.py",
      "tests/engine/orchestrator/fix/judge/test_area.py",
      "tests/model/engine/orchestrator/fix/judgement/test_enums.py",
      "tests/model/engine/orchestrator/fix/judgement/test_judgement.py"
    ],
    "brief": "Write, before the code (TKT-4), the tests of the ticket's areas in the routing of a proved blocking file. They apply REQ-T06-35 criteria 5, 6 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\n1. tests/engine/orchestrator/fix/area/test_area.py, class TestTicketArea. Cover:\n   - a folder area holds the paths below it, and not a sibling that only shares a prefix ('src/a/' against 'src/ab/x.py');\n   - a file area holds only itself;\n   - '\\\\' and './' are normalised;\n   - an empty list holds nothing;\n   - '*' and empty entries are dropped.\n2. tests/engine/orchestrator/fix/judge/test_area.py, class TestClaimJudgeAreas. Reuse tests/engine/orchestrator/fix/scripted_check.py (ScriptedClaimCheck) and the set-up of tests/engine/orchestrator/fix/judge/test_judge.py: read them and do not change test_judge.py unless a test there must follow the new order of the parameters. Cover:\n   - a proved unowned file inside the areas is GIVE to the blocked task;\n   - outside them it is STOP_OUTSIDE, with no owner and a reason naming the file;\n   - with areas=None it is GIVE, as today;\n   - an owned file is FIX, whatever the areas;\n   - an unowned file the development branch changed is STOP_REBUILD, whatever the areas;\n   - a source file claimed by a test-writer goes to its coding task, or is STOP_PLAN, whatever the areas;\n   - a claim that is not proved is RETURN.\n3. test_enums.py: add STOP_OUTSIDE to the expected members and values of ClaimDecision.\n4. test_judgement.py: STOP_OUTSIDE stops and takes no owner.\n\nReal git trees as the existing judge tests use them, no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.fix.judgement.enums:\nClaimDecision(StrEnum) gains the member STOP_OUTSIDE = \"stop-outside\": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.\n\nModule hscaffold.model.engine.orchestrator.fix.judgement.judgement:\nClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).\n    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.\n    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.\n\nModule hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):\nclass TicketArea\n    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None\n    areas: List[str]  - the areas normalised: '\\\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order\n    def holds(self, path: str) -> bool\n        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.\n\nModule hscaffold.engine.orchestrator.fix.judge.judge:\nclass ClaimJudge\n    OUTSIDE_REASON: ClassVar[str] = \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\"\n    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None\n    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)\n    owner_of, is_source and coding_task are unchanged\n    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged\nThe decision order is unchanged except for step 6:\n1. A claim that needs no proof is NEEDLESS.\n2. An unowned file that the development branch changed is STOP_REBUILD.\n3. A claim that is not proved is RETURN.\n4. A file owned by a task is FIX to that owner.\n5. An unowned file whose proof did not run is STOP_UNOWNED.\n6. For an unowned file whose claim is proved:\n   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;\n   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);\n   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.",
    "done_when": "`uv run pytest tests/engine/orchestrator/fix tests/model/engine/orchestrator/fix/judgement -n 2` runs and the new tests fail only because TicketArea, ClaimDecision.STOP_OUTSIDE and the areas parameter of ClaimJudge are missing; the tests that exist today still pass.",
    "interface": "Module hscaffold.model.engine.orchestrator.fix.judgement.enums:\nClaimDecision(StrEnum) gains the member STOP_OUTSIDE = \"stop-outside\": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.\n\nModule hscaffold.model.engine.orchestrator.fix.judgement.judgement:\nClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).\n    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.\n    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.\n\nModule hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):\nclass TicketArea\n    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None\n    areas: List[str]  - the areas normalised: '\\\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order\n    def holds(self, path: str) -> bool\n        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.\n\nModule hscaffold.engine.orchestrator.fix.judge.judge:\nclass ClaimJudge\n    OUTSIDE_REASON: ClassVar[str] = \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\"\n    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None\n    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)\n    owner_of, is_source and coding_task are unchanged\n    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged\nThe decision order is unchanged except for step 6:\n1. A claim that needs no proof is NEEDLESS.\n2. An unowned file that the development branch changed is STOP_REBUILD.\n3. A claim that is not proved is RETURN.\n4. A file owned by a task is FIX to that owner.\n5. An unowned file whose proof did not run is STOP_UNOWNED.\n6. For an unowned file whose claim is proved:\n   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;\n   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);\n   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the changes field of a plan task",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/graph/task/test_task.py"
    ],
    "brief": "Extend TestPlanTask in tests/model/engine/orchestrator/run/graph/task/test_task.py, before the code (TKT-4), for the new field `changes`: the public names a task renames, moves, removes or gives another signature. This is how a plan says which public name it changes (REQ-T06-35 criterion 2, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md; UC-F5-02, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md; D67, docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nCover:\n- the default is [];\n- None becomes [];\n- a valid list, with backticks stripped and duplicates dropped in order;\n- bad values raise SEPlanTaskInvalidChanges: a non-list, a non-string, an empty string, 'Name' with no dot, 'pkg.1bad';\n- model_dump(mode=\"json\", by_alias=True) leaves out the key 'changes' when it is empty, and writes it when it is not;\n- the round trip through model_validate keeps changes.\n\nAlso check that the dump of a task without changes equals the dump a task had before the field: the same keys as today. Keep the six model tests of AGENT.md passing, updated for the new field.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.graph.task.task:\nclass PlanTask(BaseModel): its fields, config and validators are unchanged, plus:\n    CHANGE_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    changes: List[str] = Field(default=[], description=\"The public names the task renames, moves, removes or gives another signature, for their importers.\")\n    @field_validator(\"changes\", mode=\"before\") validate_changes(cls, value: JsonValue) -> List[str]:\n        None becomes []. Each entry is stripped and the backticks around it are removed. Each must match CHANGE_PATTERN (package.module.Name or package.module.Class.method). Duplicates are dropped, keeping the first. A non-list, a non-string, an empty entry or an entry that does not match raises SEPlanTaskInvalidChanges.\n    Serialisation: model_dump and model_dump_json leave out the key 'changes' when the list is empty (a wrap model_serializer), so the dump and the digest of every task written before the field stay the same. A non-empty list is written under the key 'changes'.\nExceptions: SEPlanTaskInvalidChanges(SEInvalidPlanTaskException) in src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py, sorted among the others. It is re-exported by hscaffold.model.engine.orchestrator.run.graph.task.exception in its sorted __all__.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/graph/task -n 2` runs and the new tests fail only because the field changes and SEPlanTaskInvalidChanges are missing.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.graph.task.task:\nclass PlanTask(BaseModel): its fields, config and validators are unchanged, plus:\n    CHANGE_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    changes: List[str] = Field(default=[], description=\"The public names the task renames, moves, removes or gives another signature, for their importers.\")\n    @field_validator(\"changes\", mode=\"before\") validate_changes(cls, value: JsonValue) -> List[str]:\n        None becomes []. Each entry is stripped and the backticks around it are removed. Each must match CHANGE_PATTERN (package.module.Name or package.module.Class.method). Duplicates are dropped, keeping the first. A non-list, a non-string, an empty entry or an entry that does not match raises SEPlanTaskInvalidChanges.\n    Serialisation: model_dump and model_dump_json leave out the key 'changes' when the list is empty (a wrap model_serializer), so the dump and the digest of every task written before the field stay the same. A non-empty list is written under the key 'changes'.\nExceptions: SEPlanTaskInvalidChanges(SEInvalidPlanTaskException) in src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py, sorted among the others. It is re-exported by hscaffold.model.engine.orchestrator.run.graph.task.exception in its sorted __all__.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the plan check of importers and of the importers facts",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/importer/test_importer.py",
      "tests/module/ticket/plan/fact/test_importer.py"
    ],
    "brief": "Write, before the code (TKT-4), the tests of PlanImporters and of the Importers section of the planner's facts. They apply REQ-T06-35 criteria 1 to 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\n1. tests/module/ticket/plan/importer/test_importer.py, class TestPlanImporters. Build a tmp_path tree with src/pkg/mod.py, which defines Name, and importers inside and outside the areas. Use PlanTask tasks (see tests/module/ticket/plan/helpers.py, a_task, read-only). Cover:\n   - an unowned importer inside the areas is a problem naming the name and the file, and check() raises SEPlanImporterUnownedError, an SEGraphError, with field 'changes' and the task ids;\n   - an importer owned by a task, or by a folder entry, gives nothing;\n   - an importer outside the areas is a warning, never a problem;\n   - a Class.method change counts only the importers that write '.method' or 'def method';\n   - a name no scanner lists gives the UNKNOWN warning and no problem;\n   - a configured pack with no scanner ('typescript') appears in unlisted() and in a warning, and refuses nothing;\n   - a plan with no changes gives no problem;\n   - listing() returns the names of the areas.\n2. tests/module/ticket/plan/fact/test_importer.py, class TestPlannerFactsImporters. PlannerFacts(root, tickets, importers=PlanImporters(root, [\"python\", \"typescript\"])).write(row), with a row whose where names the folders. Cover:\n   - the facts hold the '## Importers' section with each name, its file and its importers;\n   - the line of the unlisted pack is there;\n   - without importers the section says no language pack was given;\n   - the same inputs give the same bytes.\n\nNo mocks.\n\nInterface (the tests and the code meet on it): Used, defined by other tasks: NameImporters(name: str, file: str, importers: List[str]) in hscaffold.model.extension.pack.importer.importer; ImporterScanner (PACK_ID, importers(root, paths) -> List[NameImporters]) in hscaffold.extension.pack.importer; PythonImporterScanner (PACK_ID \"python\") in hscaffold.extension.pack.python.importer.importer; TicketArea(areas).holds(path) in hscaffold.engine.orchestrator.fix.area.area; FileOwnership(entries: Mapping[str, Sequence[str]]).owner(path) -> Optional[str] in hscaffold.engine.orchestrator.worktree.ownership.ownership; PlanTask.changes: List[str] in hscaffold.model.engine.orchestrator.run.graph.task.task; SEGraphError(cause: str, action: str, task_ids: Optional[List[str]] = None, field: Optional[str] = None) in hscaffold.engine.orchestrator.run.graph.exception.\n\nModule hscaffold.module.ticket.plan.importer.importer (src/hscaffold/module/ticket/plan/importer/importer.py):\nclass PlanImporters\n    SCANNERS: ClassVar[Tuple[Type[ImporterScanner], ...]] = (PythonImporterScanner,)\n    PROBLEM_LINE: ClassVar[str] = \"{path} imports {name}, which task {task} changes, and no task owns it: give it to a task, inside the ticket's areas.\"\n    WARNING_LINE: ClassVar[str] = \"{path} imports {name}, which task {task} changes, and no task owns it: it is outside the ticket's areas, so the plan is not refused.\"\n    UNKNOWN_LINE: ClassVar[str] = \"Task {task} changes {name}, whose importers no language pack lists, so the plan check refuses nothing for it.\"\n    UNLISTED_LINE: ClassVar[str] = \"The {pack} pack cannot list the importers of a name, so the plan check refuses nothing for its files.\"\n    ACTION: ClassVar[str] = \"Give each of these files to a task, or leave the name out of changes.\"\n    def __init__(self, root: Path, pack_ids: Sequence[str], logger: Optional[Logger] = None) -> None\n    root: Path; pack_ids: List[str]; scanners: List[ImporterScanner]  - one new scanner per pack id whose SCANNERS class has that PACK_ID, in pack order\n    def unlisted(self) -> List[str]  - the pack ids with no scanner, in order\n    def listing(self, paths: Sequence[str]) -> List[NameImporters]  - every scanner's importers(root, paths), merged and sorted by name\n    def problems(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]\n    def warnings(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]\n    def check(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> None  - raises SEPlanImporterUnownedError(cause=\" \".join(problems), action=ACTION, task_ids=<ids of the changing tasks, in plan order>, field=\"changes\") when problems() is not empty, after an ERROR log\nRules:\n- The names are resolved against listing(areas + every file of every task).\n- A change 'a.b.Name' matches the listed name 'a.b.Name'. A change 'a.b.Class.method' matches the listed name 'a.b.Class', and only the importers whose text holds '.method' or 'def method' as a word count.\n- A change that matches no listed name gives one UNKNOWN_LINE warning.\n- An importer is owned when FileOwnership({task.id: task.files for task in tasks}).owner(path) is not None. An owned importer gives nothing.\n- An unowned importer gives a PROBLEM_LINE when TicketArea(areas).holds(path), and a WARNING_LINE otherwise.\n- Each (path, name) is said once, in plan order then path order.\n- warnings() also starts with one UNLISTED_LINE per unlisted pack.\n- A plan with no changes gives no problem and only the unlisted lines.\n- No brief text is logged, only ids and counts.\n\nExceptions, module hscaffold.module.ticket.plan.importer.exception (src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py, re-exported in a sorted __all__):\n    SEPlanImporterError(SEGraphError)  - Base class for every error raised while checking the importers of a plan.\n    SEPlanImporterUnownedError(SEPlanImporterError)  - Raised when a file inside the ticket's areas imports a changed name and no task owns it.\n\nModule hscaffold.module.ticket.plan.fact.fact:\nclass PlannerFacts\n    IMPORTERS_TITLE: ClassVar[str] = \"## Importers\"\n    IMPORTERS_RULE: ClassVar[str] = \"A task that renames, moves or removes one of these names, or gives it another signature, lists it in its `changes`, and every file that imports it inside the ticket's areas is given to a task, or the plan is refused.\"\n    NO_PACK_LINE: ClassVar[str] = \"No language pack was given, so no importer is listed.\"\n    def __init__(self, root: Path, tickets: Path, text_file: Optional[TextFile] = None, importers: Optional[PlanImporters] = None, logger: Optional[Logger] = None) -> None\n    def write(self, row: RoadmapTicketRow) -> Path  - signature unchanged\n    held, holders and FILE_NAME are unchanged\nwrite() adds the Importers section after the prerequisites:\n- the title, a blank line, then IMPORTERS_RULE and a blank line;\n- one line per listed name of the row's areas: - `<name>` (`<file>`): `<importer>`, `<importer>`, or: no importer;\n- then one UNLISTED_LINE per unlisted pack, as a bullet;\n- 'None.' when there is neither;\n- NO_PACK_LINE when importers is None.\nThe row's areas are the paths between backticks in row.where, with '\\\\' read as '/', and a path that names a folder below root written with one trailing '/'. The same inputs give the same bytes.",
    "done_when": "`uv run pytest tests/module/ticket/plan/importer tests/module/ticket/plan/fact -n 2` runs; the new tests fail only because hscaffold.module.ticket.plan.importer and the importers parameter of PlannerFacts are missing, and the tests that exist in tests/module/ticket/plan/fact still pass.",
    "interface": "Used, defined by other tasks: NameImporters(name: str, file: str, importers: List[str]) in hscaffold.model.extension.pack.importer.importer; ImporterScanner (PACK_ID, importers(root, paths) -> List[NameImporters]) in hscaffold.extension.pack.importer; PythonImporterScanner (PACK_ID \"python\") in hscaffold.extension.pack.python.importer.importer; TicketArea(areas).holds(path) in hscaffold.engine.orchestrator.fix.area.area; FileOwnership(entries: Mapping[str, Sequence[str]]).owner(path) -> Optional[str] in hscaffold.engine.orchestrator.worktree.ownership.ownership; PlanTask.changes: List[str] in hscaffold.model.engine.orchestrator.run.graph.task.task; SEGraphError(cause: str, action: str, task_ids: Optional[List[str]] = None, field: Optional[str] = None) in hscaffold.engine.orchestrator.run.graph.exception.\n\nModule hscaffold.module.ticket.plan.importer.importer (src/hscaffold/module/ticket/plan/importer/importer.py):\nclass PlanImporters\n    SCANNERS: ClassVar[Tuple[Type[ImporterScanner], ...]] = (PythonImporterScanner,)\n    PROBLEM_LINE: ClassVar[str] = \"{path} imports {name}, which task {task} changes, and no task owns it: give it to a task, inside the ticket's areas.\"\n    WARNING_LINE: ClassVar[str] = \"{path} imports {name}, which task {task} changes, and no task owns it: it is outside the ticket's areas, so the plan is not refused.\"\n    UNKNOWN_LINE: ClassVar[str] = \"Task {task} changes {name}, whose importers no language pack lists, so the plan check refuses nothing for it.\"\n    UNLISTED_LINE: ClassVar[str] = \"The {pack} pack cannot list the importers of a name, so the plan check refuses nothing for its files.\"\n    ACTION: ClassVar[str] = \"Give each of these files to a task, or leave the name out of changes.\"\n    def __init__(self, root: Path, pack_ids: Sequence[str], logger: Optional[Logger] = None) -> None\n    root: Path; pack_ids: List[str]; scanners: List[ImporterScanner]  - one new scanner per pack id whose SCANNERS class has that PACK_ID, in pack order\n    def unlisted(self) -> List[str]  - the pack ids with no scanner, in order\n    def listing(self, paths: Sequence[str]) -> List[NameImporters]  - every scanner's importers(root, paths), merged and sorted by name\n    def problems(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]\n    def warnings(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]\n    def check(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> None  - raises SEPlanImporterUnownedError(cause=\" \".join(problems), action=ACTION, task_ids=<ids of the changing tasks, in plan order>, field=\"changes\") when problems() is not empty, after an ERROR log\nRules:\n- The names are resolved against listing(areas + every file of every task).\n- A change 'a.b.Name' matches the listed name 'a.b.Name'. A change 'a.b.Class.method' matches the listed name 'a.b.Class', and only the importers whose text holds '.method' or 'def method' as a word count.\n- A change that matches no listed name gives one UNKNOWN_LINE warning.\n- An importer is owned when FileOwnership({task.id: task.files for task in tasks}).owner(path) is not None. An owned importer gives nothing.\n- An unowned importer gives a PROBLEM_LINE when TicketArea(areas).holds(path), and a WARNING_LINE otherwise.\n- Each (path, name) is said once, in plan order then path order.\n- warnings() also starts with one UNLISTED_LINE per unlisted pack.\n- A plan with no changes gives no problem and only the unlisted lines.\n- No brief text is logged, only ids and counts.\n\nExceptions, module hscaffold.module.ticket.plan.importer.exception (src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py, re-exported in a sorted __all__):\n    SEPlanImporterError(SEGraphError)  - Base class for every error raised while checking the importers of a plan.\n    SEPlanImporterUnownedError(SEPlanImporterError)  - Raised when a file inside the ticket's areas imports a changed name and no task owns it.\n\nModule hscaffold.module.ticket.plan.fact.fact:\nclass PlannerFacts\n    IMPORTERS_TITLE: ClassVar[str] = \"## Importers\"\n    IMPORTERS_RULE: ClassVar[str] = \"A task that renames, moves or removes one of these names, or gives it another signature, lists it in its `changes`, and every file that imports it inside the ticket's areas is given to a task, or the plan is refused.\"\n    NO_PACK_LINE: ClassVar[str] = \"No language pack was given, so no importer is listed.\"\n    def __init__(self, root: Path, tickets: Path, text_file: Optional[TextFile] = None, importers: Optional[PlanImporters] = None, logger: Optional[Logger] = None) -> None\n    def write(self, row: RoadmapTicketRow) -> Path  - signature unchanged\n    held, holders and FILE_NAME are unchanged\nwrite() adds the Importers section after the prerequisites:\n- the title, a blank line, then IMPORTERS_RULE and a blank line;\n- one line per listed name of the row's areas: - `<name>` (`<file>`): `<importer>`, `<importer>`, or: no importer;\n- then one UNLISTED_LINE per unlisted pack, as a bullet;\n- 'None.' when there is neither;\n- NO_PACK_LINE when importers is None.\nThe row's areas are the paths between backticks in row.where, with '\\\\' read as '/', and a path that names a folder below root written with one trailing '/'. The same inputs give the same bytes.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the check of briefs that wait for a done ticket",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/wait/test_wait.py"
    ],
    "brief": "Write, before the code (TKT-4), tests/module/ticket/plan/wait/test_wait.py, class TestPlanWaitCheck. It covers REQ-T06-35 criterion 8: a brief that says a task waits for a ticket already done is flagged as a warning, never a refusal (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md; UC-F5-02, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md; D67, docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nUse pytest.mark.parametrize on the phrases:\n- each of the seven wait phrases is found;\n- a sentence that names the start rule, or says the task starts once or after the other ticket, is no wait;\n- \"T1.02's file\" and \"once T1.02 merged its model\" are no wait;\n- backticks around the ID are ignored.\n\nwarnings():\n- it flags each task and done ticket once, in plan order;\n- it ignores a ticket that is not done;\n- it leaves out the plan's own ticket;\n- it returns [] with an empty done set.\n\nBuild tasks with PlanTask (tests/module/ticket/plan/helpers.py, a_task, read-only).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.wait.wait (src/hscaffold/module/ticket/plan/wait/wait.py):\nclass PlanWaitCheck\n    TICKET: ClassVar[str] = r\"(?:(?:the )?(?:open )?ticket )?(T\\d{1,2}\\.\\d{2})\"\n    WAITS: ClassVar[Tuple[Pattern[str], ...]]  - case-insensitive patterns, each with the ticket ID as group 1:\n        rf\"\\bheld by {TICKET}\"\n        rf\"\\bopen ticket {TICKET}\"\n        rf\"\\b{TICKET} (?:is |stays |being )?(?:still )?open\\b\"\n        rf\"\\bwait(?:s|ing)? (?:for|on|until) {TICKET}(?!'s)\"\n        rf\"\\b(?:until|once|when|after) {TICKET} (?:has |is )?(?:merges|lands|merged into develop first)\\b\"\n        rf\"\\b(?:until|once|when|after) {TICKET} is merged\\b\"\n        rf\"\\b{TICKET} (?:has not|is not|not) (?:yet )?(?:been )?merged\\b\"\n    ORDERED: ClassVar[Pattern[str]] = re.compile(r\"\\bstarts? (?:only )?(?:once|after|from|when)\\b|\\bstart rule\\b|\\bas \\S+ leaves (?:it|them)\\b\", re.IGNORECASE)  - a sentence it matches is no wait\n    SENTENCE: ClassVar[Pattern[str]] = re.compile(r\"(?<=[.!?])\\s+\")\n    WARNING_LINE: ClassVar[str] = \"Task {task} waits for {ticket} in its brief, but {ticket} is already done.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def waits(self, brief: str) -> List[str]\n        The ticket IDs the brief waits for, in upper case, each once, in the order first found. Backticks are removed and whitespace collapsed first, then each sentence (split on SENTENCE) that ORDERED does not match is searched with every pattern of WAITS.\n    def warnings(self, ticket_id: str, tasks: Sequence[PlanTask], done: Set[str]) -> List[str]\n        One WARNING_LINE per task and per ticket of waits(task.brief) that is in done and is not ticket_id, in plan order. Never raises and never refuses. Logs only ids and counts, never brief text.",
    "done_when": "`uv run pytest tests/module/ticket/plan/wait -n 2` runs and fails only because hscaffold.module.ticket.plan.wait.wait does not exist yet.",
    "interface": "Module hscaffold.module.ticket.plan.wait.wait (src/hscaffold/module/ticket/plan/wait/wait.py):\nclass PlanWaitCheck\n    TICKET: ClassVar[str] = r\"(?:(?:the )?(?:open )?ticket )?(T\\d{1,2}\\.\\d{2})\"\n    WAITS: ClassVar[Tuple[Pattern[str], ...]]  - case-insensitive patterns, each with the ticket ID as group 1:\n        rf\"\\bheld by {TICKET}\"\n        rf\"\\bopen ticket {TICKET}\"\n        rf\"\\b{TICKET} (?:is |stays |being )?(?:still )?open\\b\"\n        rf\"\\bwait(?:s|ing)? (?:for|on|until) {TICKET}(?!'s)\"\n        rf\"\\b(?:until|once|when|after) {TICKET} (?:has |is )?(?:merges|lands|merged into develop first)\\b\"\n        rf\"\\b(?:until|once|when|after) {TICKET} is merged\\b\"\n        rf\"\\b{TICKET} (?:has not|is not|not) (?:yet )?(?:been )?merged\\b\"\n    ORDERED: ClassVar[Pattern[str]] = re.compile(r\"\\bstarts? (?:only )?(?:once|after|from|when)\\b|\\bstart rule\\b|\\bas \\S+ leaves (?:it|them)\\b\", re.IGNORECASE)  - a sentence it matches is no wait\n    SENTENCE: ClassVar[Pattern[str]] = re.compile(r\"(?<=[.!?])\\s+\")\n    WARNING_LINE: ClassVar[str] = \"Task {task} waits for {ticket} in its brief, but {ticket} is already done.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def waits(self, brief: str) -> List[str]\n        The ticket IDs the brief waits for, in upper case, each once, in the order first found. Backticks are removed and whitespace collapsed first, then each sentence (split on SENTENCE) that ORDERED does not match is searched with every pattern of WAITS.\n    def warnings(self, ticket_id: str, tasks: Sequence[PlanTask], done: Set[str]) -> List[str]\n        One WARNING_LINE per task and per ticket of waits(task.brief) that is in done and is not ticket_id, in plan order. Never raises and never refuses. Logs only ids and counts, never brief text.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the planning flow: refusal of unowned importers and warnings with the plan",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/planning/importer/test_importer.py",
      "tests/module/ticket/plan/planning/wait/test_wait.py"
    ],
    "brief": "Write, before the code (TKT-4), the tests of TicketPlanning.plan. They cover REQ-T06-35 criteria 1 to 4 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md: the new refusal beside the questions, the existing refusals unchanged), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), the plan view S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md: warnings shown with the plan) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nReuse, read-only, tests/module/ticket/plan/planning/helpers.py (project, planning, adapter, an_answer, valid_tasks, prompts) and tests/module/ticket/plan/question/conftest.py (terminal). Give the project a harness.yaml with the python language and small src/ files under the roadmap row's areas. The folder tests/module/ticket/plan/planning is at its limit of five files, so write only in the two new sub-folders.\n\n1. importer/test_importer.py, class TestPlanningImporters. Cover:\n   - a first answer with a task whose changes name has an unowned importer inside the areas is refused, and the second prompt's problem names the file;\n   - a valid second answer writes PLAN.md;\n   - two such answers raise SETicketPlanInvalid and write no PLAN.md;\n   - an importer outside the areas is printed as a WARNING line with the plan view, with ExitCode.SUCCESS;\n   - planner-facts.md holds the '## Importers' section;\n   - a typescript language is printed as the unlisted warning and refuses nothing.\n2. wait/test_wait.py, class TestPlanningWaits. A task brief that waits for a ticket whose PLAN.md push line is approved (done through DoneTickets.finished, no git needed) is printed as a WARNING line, and the plan is still written with ExitCode.SUCCESS. A brief that waits for an open ticket prints nothing.\n\nNo mocks: the stand-in adapter of the helpers.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.planning: class TicketPlanning(TicketFlow). Its public signatures are unchanged:\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\nBehaviour added to plan():\n- areas = StartArea(root).paths(row), with StartArea from hscaffold.module.ticket.start.rule.area.area.\n- importers = PlanImporters(root, [pack_id for pack_id, _ in PackSet().entries(config)]), with PlanImporters from hscaffold.module.ticket.plan.importer.importer and PackSet from hscaffold.module.setup.generation.pack.set. The facts are written by PlannerFacts(root, <tickets folder>, importers=importers).write(row), so tests-evidences/planner-facts.md holds the '## Importers' section.\n- After PlanArrangement().arrange(answer.tasks), importers.check(tasks, areas) runs. Its SEPlanImporterUnownedError (hscaffold.module.ticket.plan.importer.exception, a subclass of SEGraphError) refuses the answer like any graph refusal: its cause becomes the {{problem}} of the next prompt. After ANSWERS_MAX (2) refused answers, SETicketPlanInvalid is raised and no PLAN.md is written.\n- Whenever the plan view is printed (a new plan, or one awaiting approval shown again), it is followed by one console line of LineKind.WARNING per warning, in this order:\n  - importers.warnings(plan tasks, areas);\n  - PlanWaitCheck().warnings(ticket_id, plan tasks, await DoneTickets(root, config.git.development_branch).done()), with PlanWaitCheck from hscaffold.module.ticket.plan.wait.wait and DoneTickets from hscaffold.module.ticket.start.rule.done.done. DoneTickets(root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) has async done() -> Set[str], the merged tickets plus those whose PLAN.md push line is approved, and returns only the finished ones without git.\n- Warnings never refuse the plan and never change the exit code: plan() returns ExitCode.SUCCESS. The existing refusals and the plan questions are unchanged. No brief text is logged.\n- The planner prompt src/hscaffold/conf/templates/ticket/planner.md lists the task key `changes`: the public names, as package.module.Name or package.module.Class.method, that the task renames, moves, removes or gives another signature, empty otherwise.",
    "done_when": "`uv run pytest tests/module/ticket/plan/planning/importer tests/module/ticket/plan/planning/wait -n 2` runs and the new tests fail only because the planning flow does not check importers or waits yet; `uv run pytest tests/module/ticket/plan/planning -n 2` still passes for the tests that exist today.",
    "interface": "Module hscaffold.module.ticket.plan.planning: class TicketPlanning(TicketFlow). Its public signatures are unchanged:\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\nBehaviour added to plan():\n- areas = StartArea(root).paths(row), with StartArea from hscaffold.module.ticket.start.rule.area.area.\n- importers = PlanImporters(root, [pack_id for pack_id, _ in PackSet().entries(config)]), with PlanImporters from hscaffold.module.ticket.plan.importer.importer and PackSet from hscaffold.module.setup.generation.pack.set. The facts are written by PlannerFacts(root, <tickets folder>, importers=importers).write(row), so tests-evidences/planner-facts.md holds the '## Importers' section.\n- After PlanArrangement().arrange(answer.tasks), importers.check(tasks, areas) runs. Its SEPlanImporterUnownedError (hscaffold.module.ticket.plan.importer.exception, a subclass of SEGraphError) refuses the answer like any graph refusal: its cause becomes the {{problem}} of the next prompt. After ANSWERS_MAX (2) refused answers, SETicketPlanInvalid is raised and no PLAN.md is written.\n- Whenever the plan view is printed (a new plan, or one awaiting approval shown again), it is followed by one console line of LineKind.WARNING per warning, in this order:\n  - importers.warnings(plan tasks, areas);\n  - PlanWaitCheck().warnings(ticket_id, plan tasks, await DoneTickets(root, config.git.development_branch).done()), with PlanWaitCheck from hscaffold.module.ticket.plan.wait.wait and DoneTickets from hscaffold.module.ticket.start.rule.done.done. DoneTickets(root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) has async done() -> Set[str], the merged tickets plus those whose PLAN.md push line is approved, and returns only the finished ones without git.\n- Warnings never refuse the plan and never change the exit code: plan() returns ExitCode.SUCCESS. The existing refusals and the plan questions are unchanged. No brief text is logged.\n- The planner prompt src/hscaffold/conf/templates/ticket/planner.md lists the task key `changes`: the public names, as package.module.Name or package.module.Class.method, that the task renames, moves, removes or gives another signature, empty otherwise.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the ticket's areas in the claims of a run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/claim/test_area.py"
    ],
    "brief": "Write, before the code (TKT-4), tests/module/ticket/run/claim/test_area.py, class TestTicketClaimsAreas. It covers REQ-T06-35 criteria 5, 6 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nReuse, read-only, the set-up of tests/module/ticket/run/claim/test_claim.py and tests/module/ticket/run/claim/scripted_check.py. Cover:\n- a proved claim on an unowned file inside the areas given to TicketClaims is judged GIVE to the blocked task; give() hands it to the integration's ownership; PLAN.md is unchanged and keeps its approval line; PROGRESS.md gains a CLAIM_EVENT naming the task and the file, once per judgement and again on a second round;\n- the same claim on a file outside the areas is STOP_OUTSIDE: judgement.stops is True, its reason names the file, and give() hands nothing;\n- with areas=None, TicketClaims reads the areas from the roadmap row of the ticket (docs/specs roadmap page of the stand-in project, the paths between backticks of its where);\n- with no roadmap row, every proved unowned file is STOP_OUTSIDE;\n- an owned file is FIX and a test-writer's source file goes to its coding task, whatever the areas.\n\nNo mocks.\n\nInterface (the tests and the code meet on it): Used, defined by other tasks:\n- ClaimDecision.STOP_OUTSIDE = \"stop-outside\" (hscaffold.model.engine.orchestrator.fix.judgement.enums);\n- ClaimJudgement.stops, True for STOP_OUTSIDE (hscaffold.model.engine.orchestrator.fix.judgement.judgement);\n- ClaimJudge(tasks, ownership, prover, drift, areas: Optional[Sequence[str]] = None, logger=None) (hscaffold.engine.orchestrator.fix.judge.judge). Areas None keeps today's GIVE. Otherwise a proved unowned file outside the areas is STOP_OUTSIDE, with reason \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\", and inside them it is GIVE to the blocked task. A test-writer's source file, an owned file and a file changed on the development branch keep their rules, whatever the areas.\n- StartArea(root).held(ticket_id) -> List[str] (hscaffold.module.ticket.start.rule.area.area): the areas of the roadmap row, [] when the row is unknown.\n\nModule hscaffold.module.ticket.run.claim.claim:\nclass TicketClaims\n    CLAIM_EVENT: ClassVar[str] = \"{task} claimed {path}: {outcome}, {decision}\"  - unchanged\n    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], integration: TicketIntegration, load: TicketTestLoad, check: Optional[ClaimCheck] = None, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    areas: Optional[List[str]]  - the areas given, or None until judge() reads them once with StartArea(root).held(ticket_id)\n    def next_round(self) -> int  - unchanged\n    def give(self, judgement: ClaimJudgement) -> None  - unchanged: gives the file only for GIVE with an owner\n    async def judge(self, task_id: str, blocked_by: Sequence[str]) -> List[ClaimJudgement]\n        It builds ClaimJudge(tasks, ownership, prover, drift, areas=self.areas) with the areas always resolved: an empty list holds no file, so every proved unowned file is STOP_OUTSIDE. It writes a CLAIM_EVENT to PROGRESS.md for every judgement but NEEDLESS, each time. It never writes PLAN.md.",
    "done_when": "`uv run pytest tests/module/ticket/run/claim -n 2` runs; the new tests fail only because TicketClaims takes no areas yet, and test_claim.py still passes.",
    "interface": "Used, defined by other tasks:\n- ClaimDecision.STOP_OUTSIDE = \"stop-outside\" (hscaffold.model.engine.orchestrator.fix.judgement.enums);\n- ClaimJudgement.stops, True for STOP_OUTSIDE (hscaffold.model.engine.orchestrator.fix.judgement.judgement);\n- ClaimJudge(tasks, ownership, prover, drift, areas: Optional[Sequence[str]] = None, logger=None) (hscaffold.engine.orchestrator.fix.judge.judge). Areas None keeps today's GIVE. Otherwise a proved unowned file outside the areas is STOP_OUTSIDE, with reason \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\", and inside them it is GIVE to the blocked task. A test-writer's source file, an owned file and a file changed on the development branch keep their rules, whatever the areas.\n- StartArea(root).held(ticket_id) -> List[str] (hscaffold.module.ticket.start.rule.area.area): the areas of the roadmap row, [] when the row is unknown.\n\nModule hscaffold.module.ticket.run.claim.claim:\nclass TicketClaims\n    CLAIM_EVENT: ClassVar[str] = \"{task} claimed {path}: {outcome}, {decision}\"  - unchanged\n    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], integration: TicketIntegration, load: TicketTestLoad, check: Optional[ClaimCheck] = None, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    areas: Optional[List[str]]  - the areas given, or None until judge() reads them once with StartArea(root).held(ticket_id)\n    def next_round(self) -> int  - unchanged\n    def give(self, judgement: ClaimJudgement) -> None  - unchanged: gives the file only for GIVE with an owner\n    async def judge(self, task_id: str, blocked_by: Sequence[str]) -> List[ClaimJudgement]\n        It builds ClaimJudge(tasks, ownership, prover, drift, areas=self.areas) with the areas always resolved: an empty list holds no file, so every proved unowned file is STOP_OUTSIDE. It writes a CLAIM_EVENT to PROGRESS.md for every judgement but NEEDLESS, each time. It never writes PLAN.md.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K08",
    "title": "The importer model NameImporters",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/pack/importer/__init__.py",
      "src/hscaffold/model/extension/pack/importer/importer.py",
      "src/hscaffold/model/extension/pack/importer/exception/__init__.py",
      "src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py"
    ],
    "brief": "Create the Pydantic model NameImporters: one public name with the files that import it. The Python importer scanner returns it and the planner's facts list it (REQ-T06-35 criterion 1, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md; UC-F5-02, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md; D67, docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nFollow AGENT.md's Pydantic models, Exceptions and Models (D37) rules, and the shape of src/hscaffold/model/extension/pack/toolchain/command/ (its model, exception/__init__.py and <model>_exceptions.py):\n- every field has a Field(description=...) and a validate_<field> with mode=\"before\";\n- extra=\"forbid\" and frozen=True;\n- it imports only hscaffold.model and hscaffold.core.exception, and never logs.\n\nThe tests of K01 (tests/model/extension/pack/importer/test_importer.py) must pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):\nclass NameImporters(BaseModel)\n    model_config: extra=\"forbid\", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack\n    NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName\n    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile\n    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters\nExceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:\n    SEInvalidNameImportersException(SEInvalidModelException)\n    SENameImportersInvalidFile(SEInvalidNameImportersException)\n    SENameImportersInvalidImporters(SEInvalidNameImportersException)\n    SENameImportersInvalidName(SEInvalidNameImportersException)\n\nModule hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):\nclass ImporterScanner(ABC)\n    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    @abstractmethod\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\n        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.\n\nModule hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):\nclass PythonImporterScanner(ImporterScanner)\n    PACK_ID: ClassVar[str] = \"python\"\n    SOURCE_ROOT: ClassVar[str] = \"src\"\n    PACKAGE_FILE: ClassVar[str] = \"__init__.py\"\n    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\"__pycache__\", \"build\", \"dist\", \"node_modules\", \"venv\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\nBehaviour of PythonImporterScanner.importers:\n- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.\n- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.\n- A public name is a class, function or async function at module level whose name has no leading underscore.\n- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.\n- The defining file is never listed as its own importer.\n- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].\n- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.",
    "done_when": "`uv run pytest tests/model/extension/pack/importer -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/extension/pack/importer` and `uv run mypy src/hscaffold/model/extension/pack/importer` are clean.",
    "interface": "Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):\nclass NameImporters(BaseModel)\n    model_config: extra=\"forbid\", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack\n    NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName\n    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile\n    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters\nExceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:\n    SEInvalidNameImportersException(SEInvalidModelException)\n    SENameImportersInvalidFile(SEInvalidNameImportersException)\n    SENameImportersInvalidImporters(SEInvalidNameImportersException)\n    SENameImportersInvalidName(SEInvalidNameImportersException)\n\nModule hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):\nclass ImporterScanner(ABC)\n    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    @abstractmethod\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\n        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.\n\nModule hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):\nclass PythonImporterScanner(ImporterScanner)\n    PACK_ID: ClassVar[str] = \"python\"\n    SOURCE_ROOT: ClassVar[str] = \"src\"\n    PACKAGE_FILE: ClassVar[str] = \"__init__.py\"\n    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\"__pycache__\", \"build\", \"dist\", \"node_modules\", \"venv\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\nBehaviour of PythonImporterScanner.importers:\n- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.\n- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.\n- A public name is a class, function or async function at module level whose name has no leading underscore.\n- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.\n- The defining file is never listed as its own importer.\n- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].\n- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The decision STOP_OUTSIDE of a claim judgement",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/fix/judgement/enums.py",
      "src/hscaffold/model/engine/orchestrator/fix/judgement/judgement.py"
    ],
    "brief": "Add the decision STOP_OUTSIDE to ClaimDecision and make ClaimJudgement.stops true for it, so that a proved blocking file outside the ticket's areas stops the run and names the file. It applies REQ-T06-35 criterion 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nThe wave's existing stop path raises SETicketRunTaskFailed with the judgement's reason for any stopping decision other than STOP_REBUILD and STOP_PLAN, so no other file changes. Keep the members listed under Attributes:, @unique, a kebab-case value, and the existing owner validators of the judgement. Models never log.\n\nThe model tests of K02 (tests/model/engine/orchestrator/fix/judgement/) must pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.fix.judgement.enums:\nClaimDecision(StrEnum) gains the member STOP_OUTSIDE = \"stop-outside\": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.\n\nModule hscaffold.model.engine.orchestrator.fix.judgement.judgement:\nClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).\n    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.\n    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.\n\nModule hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):\nclass TicketArea\n    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None\n    areas: List[str]  - the areas normalised: '\\\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order\n    def holds(self, path: str) -> bool\n        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.\n\nModule hscaffold.engine.orchestrator.fix.judge.judge:\nclass ClaimJudge\n    OUTSIDE_REASON: ClassVar[str] = \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\"\n    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None\n    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)\n    owner_of, is_source and coding_task are unchanged\n    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged\nThe decision order is unchanged except for step 6:\n1. A claim that needs no proof is NEEDLESS.\n2. An unowned file that the development branch changed is STOP_REBUILD.\n3. A claim that is not proved is RETURN.\n4. A file owned by a task is FIX to that owner.\n5. An unowned file whose proof did not run is STOP_UNOWNED.\n6. For an unowned file whose claim is proved:\n   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;\n   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);\n   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/fix/judgement -n 2` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.engine.orchestrator.fix.judgement.enums:\nClaimDecision(StrEnum) gains the member STOP_OUTSIDE = \"stop-outside\": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.\n\nModule hscaffold.model.engine.orchestrator.fix.judgement.judgement:\nClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).\n    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.\n    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.\n\nModule hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):\nclass TicketArea\n    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None\n    areas: List[str]  - the areas normalised: '\\\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order\n    def holds(self, path: str) -> bool\n        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.\n\nModule hscaffold.engine.orchestrator.fix.judge.judge:\nclass ClaimJudge\n    OUTSIDE_REASON: ClassVar[str] = \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\"\n    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None\n    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)\n    owner_of, is_source and coding_task are unchanged\n    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged\nThe decision order is unchanged except for step 6:\n1. A claim that needs no proof is NEEDLESS.\n2. An unowned file that the development branch changed is STOP_REBUILD.\n3. A claim that is not proved is RETURN.\n4. A file owned by a task is FIX to that owner.\n5. An unowned file whose proof did not run is STOP_UNOWNED.\n6. For an unowned file whose claim is proved:\n   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;\n   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);\n   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The changes field of a plan task",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/graph/task/task.py",
      "src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/graph/task/exception/__init__.py"
    ],
    "brief": "Add the field `changes` to PlanTask. It is how a task states the existing public names its interface changes or removes, which the plan check then judges (REQ-T06-35 criterion 2, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md; UC-F5-02, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md; D67, docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md). The bootstrap harness's field of the same name is the model (D63).\n\nWhen the list is empty, the key must be left out of every dump. TicketPlanFile fingerprints tasks from model_dump, so existing plans keep their digest and their approval. Use a wrap model_serializer: Pydantic serializers are exempt from the public-raw-dict rule. Follow AGENT.md's Pydantic models rules. The model imports only hscaffold.model and hscaffold.core.exception, and never logs.\n\nThe tests of K03 (tests/model/engine/orchestrator/run/graph/task/test_task.py) must pass, and so must the tests that read plans today: tests/engine/orchestrator/run and tests/module/ticket/plan.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.graph.task.task:\nclass PlanTask(BaseModel): its fields, config and validators are unchanged, plus:\n    CHANGE_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    changes: List[str] = Field(default=[], description=\"The public names the task renames, moves, removes or gives another signature, for their importers.\")\n    @field_validator(\"changes\", mode=\"before\") validate_changes(cls, value: JsonValue) -> List[str]:\n        None becomes []. Each entry is stripped and the backticks around it are removed. Each must match CHANGE_PATTERN (package.module.Name or package.module.Class.method). Duplicates are dropped, keeping the first. A non-list, a non-string, an empty entry or an entry that does not match raises SEPlanTaskInvalidChanges.\n    Serialisation: model_dump and model_dump_json leave out the key 'changes' when the list is empty (a wrap model_serializer), so the dump and the digest of every task written before the field stay the same. A non-empty list is written under the key 'changes'.\nExceptions: SEPlanTaskInvalidChanges(SEInvalidPlanTaskException) in src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py, sorted among the others. It is re-exported by hscaffold.model.engine.orchestrator.run.graph.task.exception in its sorted __all__.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/graph/task tests/engine/orchestrator/run/journal tests/module/ticket/plan/document -n 2` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.graph.task.task:\nclass PlanTask(BaseModel): its fields, config and validators are unchanged, plus:\n    CHANGE_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    changes: List[str] = Field(default=[], description=\"The public names the task renames, moves, removes or gives another signature, for their importers.\")\n    @field_validator(\"changes\", mode=\"before\") validate_changes(cls, value: JsonValue) -> List[str]:\n        None becomes []. Each entry is stripped and the backticks around it are removed. Each must match CHANGE_PATTERN (package.module.Name or package.module.Class.method). Duplicates are dropped, keeping the first. A non-list, a non-string, an empty entry or an entry that does not match raises SEPlanTaskInvalidChanges.\n    Serialisation: model_dump and model_dump_json leave out the key 'changes' when the list is empty (a wrap model_serializer), so the dump and the digest of every task written before the field stay the same. A non-empty list is written under the key 'changes'.\nExceptions: SEPlanTaskInvalidChanges(SEInvalidPlanTaskException) in src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py, sorted among the others. It is re-exported by hscaffold.model.engine.orchestrator.run.graph.task.exception in its sorted __all__.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The check of briefs that wait for a done ticket",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/wait/__init__.py",
      "src/hscaffold/module/ticket/plan/wait/wait.py"
    ],
    "brief": "Create PlanWaitCheck. It finds the tickets a task's brief says it waits for, and warns about those already done: a warning shown with the plan, never a refusal. It applies REQ-T06-35 criterion 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nPort the patterns of .claude/scripts/bootstrap_harness/plans/wait/plan_stale_waits.py (D63), but take the done tickets as a set given by the caller: the class runs no git and no process. Follow AGENT.md:\n- patterns as ClassVar constants;\n- banners and docstrings;\n- lazy DEBUG and INFO logs with ids and counts only, never brief text.\n\nThe tests of K05 (tests/module/ticket/plan/wait/test_wait.py) must pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.wait.wait (src/hscaffold/module/ticket/plan/wait/wait.py):\nclass PlanWaitCheck\n    TICKET: ClassVar[str] = r\"(?:(?:the )?(?:open )?ticket )?(T\\d{1,2}\\.\\d{2})\"\n    WAITS: ClassVar[Tuple[Pattern[str], ...]]  - case-insensitive patterns, each with the ticket ID as group 1:\n        rf\"\\bheld by {TICKET}\"\n        rf\"\\bopen ticket {TICKET}\"\n        rf\"\\b{TICKET} (?:is |stays |being )?(?:still )?open\\b\"\n        rf\"\\bwait(?:s|ing)? (?:for|on|until) {TICKET}(?!'s)\"\n        rf\"\\b(?:until|once|when|after) {TICKET} (?:has |is )?(?:merges|lands|merged into develop first)\\b\"\n        rf\"\\b(?:until|once|when|after) {TICKET} is merged\\b\"\n        rf\"\\b{TICKET} (?:has not|is not|not) (?:yet )?(?:been )?merged\\b\"\n    ORDERED: ClassVar[Pattern[str]] = re.compile(r\"\\bstarts? (?:only )?(?:once|after|from|when)\\b|\\bstart rule\\b|\\bas \\S+ leaves (?:it|them)\\b\", re.IGNORECASE)  - a sentence it matches is no wait\n    SENTENCE: ClassVar[Pattern[str]] = re.compile(r\"(?<=[.!?])\\s+\")\n    WARNING_LINE: ClassVar[str] = \"Task {task} waits for {ticket} in its brief, but {ticket} is already done.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def waits(self, brief: str) -> List[str]\n        The ticket IDs the brief waits for, in upper case, each once, in the order first found. Backticks are removed and whitespace collapsed first, then each sentence (split on SENTENCE) that ORDERED does not match is searched with every pattern of WAITS.\n    def warnings(self, ticket_id: str, tasks: Sequence[PlanTask], done: Set[str]) -> List[str]\n        One WARNING_LINE per task and per ticket of waits(task.brief) that is in done and is not ticket_id, in plan order. Never raises and never refuses. Logs only ids and counts, never brief text.",
    "done_when": "`uv run pytest tests/module/ticket/plan/wait -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/module/ticket/plan/wait` is clean.",
    "interface": "Module hscaffold.module.ticket.plan.wait.wait (src/hscaffold/module/ticket/plan/wait/wait.py):\nclass PlanWaitCheck\n    TICKET: ClassVar[str] = r\"(?:(?:the )?(?:open )?ticket )?(T\\d{1,2}\\.\\d{2})\"\n    WAITS: ClassVar[Tuple[Pattern[str], ...]]  - case-insensitive patterns, each with the ticket ID as group 1:\n        rf\"\\bheld by {TICKET}\"\n        rf\"\\bopen ticket {TICKET}\"\n        rf\"\\b{TICKET} (?:is |stays |being )?(?:still )?open\\b\"\n        rf\"\\bwait(?:s|ing)? (?:for|on|until) {TICKET}(?!'s)\"\n        rf\"\\b(?:until|once|when|after) {TICKET} (?:has |is )?(?:merges|lands|merged into develop first)\\b\"\n        rf\"\\b(?:until|once|when|after) {TICKET} is merged\\b\"\n        rf\"\\b{TICKET} (?:has not|is not|not) (?:yet )?(?:been )?merged\\b\"\n    ORDERED: ClassVar[Pattern[str]] = re.compile(r\"\\bstarts? (?:only )?(?:once|after|from|when)\\b|\\bstart rule\\b|\\bas \\S+ leaves (?:it|them)\\b\", re.IGNORECASE)  - a sentence it matches is no wait\n    SENTENCE: ClassVar[Pattern[str]] = re.compile(r\"(?<=[.!?])\\s+\")\n    WARNING_LINE: ClassVar[str] = \"Task {task} waits for {ticket} in its brief, but {ticket} is already done.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def waits(self, brief: str) -> List[str]\n        The ticket IDs the brief waits for, in upper case, each once, in the order first found. Backticks are removed and whitespace collapsed first, then each sentence (split on SENTENCE) that ORDERED does not match is searched with every pattern of WAITS.\n    def warnings(self, ticket_id: str, tasks: Sequence[PlanTask], done: Set[str]) -> List[str]\n        One WARNING_LINE per task and per ticket of waits(task.brief) that is in done and is not ticket_id, in plan order. Never raises and never refuses. Logs only ids and counts, never brief text.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The importer scanner interface and the Python importer scanner",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/pack/importer.py",
      "src/hscaffold/extension/pack/python/importer/__init__.py",
      "src/hscaffold/extension/pack/python/importer/importer.py"
    ],
    "brief": "Create the optional interface ImporterScanner of a language pack and its Python implementation, which lists the files importing each public name with ast only. It applies REQ-T06-35 criteria 1 and 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), the Platforms budget (docs/specs/05-non-functional/platforms.md) and the language pack page (docs/technical/interfaces/language-pack.md).\n\nThe interface sits beside the pack's other shared interfaces (src/hscaffold/extension/pack/scanner.py) and is matched to a pack by PACK_ID, as the pack's linter and settings readers are (src/hscaffold/extension/pack/python/linter/linter.py). Do not change src/hscaffold/extension/pack/pack.py or src/hscaffold/extension/pack/python/python.py.\n\nPort the reading of .claude/scripts/bootstrap_harness/plans/importer/source_importers.py (D63) into this class, to the engine's rules:\n- AGENT.md: layers, one class per file, banners, docstrings, lazy logs, typing from typing, no module-level code;\n- the pack reads files, never runs a process, never prints;\n- return NameImporters models, never a dictionary (D66).\n\nThe tests of K01 (tests/extension/pack/python/importer/test_importer.py) must pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):\nclass NameImporters(BaseModel)\n    model_config: extra=\"forbid\", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack\n    NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName\n    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile\n    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters\nExceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:\n    SEInvalidNameImportersException(SEInvalidModelException)\n    SENameImportersInvalidFile(SEInvalidNameImportersException)\n    SENameImportersInvalidImporters(SEInvalidNameImportersException)\n    SENameImportersInvalidName(SEInvalidNameImportersException)\n\nModule hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):\nclass ImporterScanner(ABC)\n    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    @abstractmethod\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\n        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.\n\nModule hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):\nclass PythonImporterScanner(ImporterScanner)\n    PACK_ID: ClassVar[str] = \"python\"\n    SOURCE_ROOT: ClassVar[str] = \"src\"\n    PACKAGE_FILE: ClassVar[str] = \"__init__.py\"\n    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\"__pycache__\", \"build\", \"dist\", \"node_modules\", \"venv\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\nBehaviour of PythonImporterScanner.importers:\n- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.\n- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.\n- A public name is a class, function or async function at module level whose name has no leading underscore.\n- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.\n- The defining file is never listed as its own importer.\n- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].\n- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.",
    "done_when": "`uv run pytest tests/extension/pack/python/importer -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the three files are clean.",
    "interface": "Module hscaffold.model.extension.pack.importer.importer (src/hscaffold/model/extension/pack/importer/importer.py):\nclass NameImporters(BaseModel)\n    model_config: extra=\"forbid\", frozen=True, kebab-case aliases (validate_by_alias, validate_by_name, serialize_by_alias), like the other models of model/extension/pack\n    NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*(\\.[A-Za-z_][A-Za-z0-9_]*)+$\"\n    name: str  - the dotted public name, as package.module.Name; stripped; must match NAME_PATTERN, else SENameImportersInvalidName\n    file: str  - the file that defines it, a relative POSIX path from the root; stripped, non-empty, no backslash, no leading '/' or './', else SENameImportersInvalidFile\n    importers: List[str] = []  - the files that import it, relative POSIX paths; None becomes []; each entry stripped; the list is sorted and de-duplicated; a non-list, or an entry that is not a non-empty string, holds a backslash or starts with '/', raises SENameImportersInvalidImporters\nExceptions, in src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py, re-exported by hscaffold.model.extension.pack.importer.exception in a sorted __all__:\n    SEInvalidNameImportersException(SEInvalidModelException)\n    SENameImportersInvalidFile(SEInvalidNameImportersException)\n    SENameImportersInvalidImporters(SEInvalidNameImportersException)\n    SENameImportersInvalidName(SEInvalidNameImportersException)\n\nModule hscaffold.extension.pack.importer (src/hscaffold/extension/pack/importer.py):\nclass ImporterScanner(ABC)\n    PACK_ID: ClassVar[str]  - the id of the language pack the scanner serves\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    @abstractmethod\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\n        List each public name defined in a file held by one of paths, with the files of the tree under root that import it, sorted by name.\n\nModule hscaffold.extension.pack.python.importer.importer (src/hscaffold/extension/pack/python/importer/importer.py):\nclass PythonImporterScanner(ImporterScanner)\n    PACK_ID: ClassVar[str] = \"python\"\n    SOURCE_ROOT: ClassVar[str] = \"src\"\n    PACKAGE_FILE: ClassVar[str] = \"__init__.py\"\n    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\"__pycache__\", \"build\", \"dist\", \"node_modules\", \"venv\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]\nBehaviour of PythonImporterScanner.importers:\n- It reads, with ast only, every *.py file below root, leaving out any folder whose name starts with '.' or is in SKIPPED_FOLDERS. A file that cannot be read or parsed defines and imports nothing (logged at DEBUG), and nothing is raised.\n- The module of a file is its relative path without '.py', with a leading 'src' segment left out and '__init__' naming its package: src/pkg/a/b.py is pkg.a.b, src/pkg/__init__.py is pkg, tests/x/y.py is tests.x.y.\n- A public name is a class, function or async function at module level whose name has no leading underscore.\n- An import is `from <module> import <name>`, read among the module-level statements and their if and try blocks, with relative imports resolved. A name that a package's __init__.py re-exports is followed to the module that defines it, so a file importing it from the package counts as an importer of the defining file, and the __init__.py itself is listed as an importer.\n- The defining file is never listed as its own importer.\n- paths: an entry ending with '/' holds every file below that folder, any other entry holds that one file. '\\\\' is read as '/' and a leading './' is left out. A name whose defining file no entry holds is not listed. A listed name with no importer has importers [].\n- The result is sorted by name and each importers list is sorted, all as POSIX paths relative to root, so the same tree gives the same list on Windows, macOS and Linux.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The ticket's areas in the claim judge",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K10"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/fix/area/__init__.py",
      "src/hscaffold/engine/orchestrator/fix/area/area.py",
      "src/hscaffold/engine/orchestrator/fix/judge/judge.py"
    ],
    "brief": "Create TicketArea, the predicate that says whether a path lies in a ticket's areas, and give ClaimJudge the ticket's areas. A proved blocking file that no task owns then goes to the blocked task inside the areas and stops the run outside them. It applies REQ-T06-35 criteria 5, 6 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nThe new areas parameter is optional and sits before logger, so the existing callers keep working. Follow AGENT.md:\n- banners, sync before async;\n- a docstring on every method with Args, Returns and Raises;\n- DEBUG for the decision, WARNING for the stop;\n- lazy log arguments;\n- the logger taken last and stored by the class itself.\n\nThe engine tests of K02 (tests/engine/orchestrator/fix/area/test_area.py, tests/engine/orchestrator/fix/judge/test_area.py) and tests/engine/orchestrator/fix/judge/test_judge.py must pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.fix.judgement.enums:\nClaimDecision(StrEnum) gains the member STOP_OUTSIDE = \"stop-outside\": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.\n\nModule hscaffold.model.engine.orchestrator.fix.judgement.judgement:\nClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).\n    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.\n    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.\n\nModule hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):\nclass TicketArea\n    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None\n    areas: List[str]  - the areas normalised: '\\\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order\n    def holds(self, path: str) -> bool\n        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.\n\nModule hscaffold.engine.orchestrator.fix.judge.judge:\nclass ClaimJudge\n    OUTSIDE_REASON: ClassVar[str] = \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\"\n    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None\n    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)\n    owner_of, is_source and coding_task are unchanged\n    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged\nThe decision order is unchanged except for step 6:\n1. A claim that needs no proof is NEEDLESS.\n2. An unowned file that the development branch changed is STOP_REBUILD.\n3. A claim that is not proved is RETURN.\n4. A file owned by a task is FIX to that owner.\n5. An unowned file whose proof did not run is STOP_UNOWNED.\n6. For an unowned file whose claim is proved:\n   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;\n   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);\n   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.",
    "done_when": "`uv run pytest tests/engine/orchestrator/fix -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy` on the three files is clean.",
    "interface": "Module hscaffold.model.engine.orchestrator.fix.judgement.enums:\nClaimDecision(StrEnum) gains the member STOP_OUTSIDE = \"stop-outside\": the run stops because no task owns the file and it lies outside the ticket's areas. FIX, GIVE, NEEDLESS, RETURN, STOP_PLAN, STOP_REBUILD and STOP_UNOWNED are unchanged, and the members stay sorted in the enum and listed under Attributes:.\n\nModule hscaffold.model.engine.orchestrator.fix.judgement.judgement:\nClaimJudgement(BaseModel), with unchanged fields proof, decision, owner and reason, and unchanged OWNED = (FIX, GIVE).\n    @property stops -> bool: True for STOP_PLAN, STOP_REBUILD, STOP_UNOWNED and STOP_OUTSIDE.\n    A STOP_OUTSIDE judgement takes owner None, as the other stopping decisions do, and the existing owner validators refuse an owner on it.\n\nModule hscaffold.engine.orchestrator.fix.area.area (src/hscaffold/engine/orchestrator/fix/area/area.py):\nclass TicketArea\n    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None\n    areas: List[str]  - the areas normalised: '\\\\' read as '/', a leading './' left out, empty entries and '*' left out, in the given order\n    def holds(self, path: str) -> bool\n        The path is normalised the same way and compared case-sensitively. An area ending with '/' holds every path that starts with it. Any other area holds only the path equal to it. An empty TicketArea holds nothing.\n\nModule hscaffold.engine.orchestrator.fix.judge.judge:\nclass ClaimJudge\n    OUTSIDE_REASON: ClassVar[str] = \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\"\n    def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    area: Optional[TicketArea]  - TicketArea(areas), or None when areas is None\n    def in_areas(self, path: str) -> bool  - True when area is None, else area.holds(path)\n    owner_of, is_source and coding_task are unchanged\n    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement  - signature unchanged\nThe decision order is unchanged except for step 6:\n1. A claim that needs no proof is NEEDLESS.\n2. An unowned file that the development branch changed is STOP_REBUILD.\n3. A claim that is not proved is RETURN.\n4. A file owned by a task is FIX to that owner.\n5. An unowned file whose proof did not run is STOP_UNOWNED.\n6. For an unowned file whose claim is proved:\n   - a source file claimed by a test-writer is GIVE to its coding task, or STOP_PLAN when there is none, whatever the areas;\n   - otherwise, when in_areas(claim.file), it is GIVE to the blocked task (owner = claim.task);\n   - otherwise it is STOP_OUTSIDE, with owner None and reason OUTSIDE_REASON.format(path=claim.file), logged at WARNING.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The plan check of importers and the importers facts",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/importer/__init__.py",
      "src/hscaffold/module/ticket/plan/importer/importer.py",
      "src/hscaffold/module/ticket/plan/importer/exception/__init__.py",
      "src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py",
      "src/hscaffold/module/ticket/plan/fact/fact.py"
    ],
    "brief": "Create PlanImporters:\n- it lists the importers of the public names of the ticket's areas for the planner's facts;\n- it refuses a plan where an importer inside the areas of a name a task changes has no owner;\n- it warns about one outside them, and about a language pack that cannot list importers.\n\nAdd the Importers section to PlannerFacts.write. It applies REQ-T06-35 criteria 1 to 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md: the one new refusal beside the questions), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) and the repository layout's layers (docs/specs/03-technical/repository-layout.md: module uses engine, extension and model).\n\nPort the logic of .claude/scripts/bootstrap_harness/plans/importer/plan_importers.py (D63) to the engine's rules. Notes:\n- PlannerFacts cannot import StartArea, which imports PlannerFacts, so read the row's areas in a private helper of PlannerFacts.\n- The new importers parameter of PlannerFacts is optional and sits before logger, so its existing callers keep working.\n- The error family follows AGENT.md's Exceptions: SE names, the base first, log at ERROR before the raise, cause and action messages.\n- Do not change src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py: only import FileOwnership.\n\nThe tests of K04 (tests/module/ticket/plan/importer/test_importer.py, tests/module/ticket/plan/fact/test_importer.py) and tests/module/ticket/plan/fact/ must pass.\n\nInterface (the tests and the code meet on it): Used, defined by other tasks: NameImporters(name: str, file: str, importers: List[str]) in hscaffold.model.extension.pack.importer.importer; ImporterScanner (PACK_ID, importers(root, paths) -> List[NameImporters]) in hscaffold.extension.pack.importer; PythonImporterScanner (PACK_ID \"python\") in hscaffold.extension.pack.python.importer.importer; TicketArea(areas).holds(path) in hscaffold.engine.orchestrator.fix.area.area; FileOwnership(entries: Mapping[str, Sequence[str]]).owner(path) -> Optional[str] in hscaffold.engine.orchestrator.worktree.ownership.ownership; PlanTask.changes: List[str] in hscaffold.model.engine.orchestrator.run.graph.task.task; SEGraphError(cause: str, action: str, task_ids: Optional[List[str]] = None, field: Optional[str] = None) in hscaffold.engine.orchestrator.run.graph.exception.\n\nModule hscaffold.module.ticket.plan.importer.importer (src/hscaffold/module/ticket/plan/importer/importer.py):\nclass PlanImporters\n    SCANNERS: ClassVar[Tuple[Type[ImporterScanner], ...]] = (PythonImporterScanner,)\n    PROBLEM_LINE: ClassVar[str] = \"{path} imports {name}, which task {task} changes, and no task owns it: give it to a task, inside the ticket's areas.\"\n    WARNING_LINE: ClassVar[str] = \"{path} imports {name}, which task {task} changes, and no task owns it: it is outside the ticket's areas, so the plan is not refused.\"\n    UNKNOWN_LINE: ClassVar[str] = \"Task {task} changes {name}, whose importers no language pack lists, so the plan check refuses nothing for it.\"\n    UNLISTED_LINE: ClassVar[str] = \"The {pack} pack cannot list the importers of a name, so the plan check refuses nothing for its files.\"\n    ACTION: ClassVar[str] = \"Give each of these files to a task, or leave the name out of changes.\"\n    def __init__(self, root: Path, pack_ids: Sequence[str], logger: Optional[Logger] = None) -> None\n    root: Path; pack_ids: List[str]; scanners: List[ImporterScanner]  - one new scanner per pack id whose SCANNERS class has that PACK_ID, in pack order\n    def unlisted(self) -> List[str]  - the pack ids with no scanner, in order\n    def listing(self, paths: Sequence[str]) -> List[NameImporters]  - every scanner's importers(root, paths), merged and sorted by name\n    def problems(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]\n    def warnings(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]\n    def check(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> None  - raises SEPlanImporterUnownedError(cause=\" \".join(problems), action=ACTION, task_ids=<ids of the changing tasks, in plan order>, field=\"changes\") when problems() is not empty, after an ERROR log\nRules:\n- The names are resolved against listing(areas + every file of every task).\n- A change 'a.b.Name' matches the listed name 'a.b.Name'. A change 'a.b.Class.method' matches the listed name 'a.b.Class', and only the importers whose text holds '.method' or 'def method' as a word count.\n- A change that matches no listed name gives one UNKNOWN_LINE warning.\n- An importer is owned when FileOwnership({task.id: task.files for task in tasks}).owner(path) is not None. An owned importer gives nothing.\n- An unowned importer gives a PROBLEM_LINE when TicketArea(areas).holds(path), and a WARNING_LINE otherwise.\n- Each (path, name) is said once, in plan order then path order.\n- warnings() also starts with one UNLISTED_LINE per unlisted pack.\n- A plan with no changes gives no problem and only the unlisted lines.\n- No brief text is logged, only ids and counts.\n\nExceptions, module hscaffold.module.ticket.plan.importer.exception (src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py, re-exported in a sorted __all__):\n    SEPlanImporterError(SEGraphError)  - Base class for every error raised while checking the importers of a plan.\n    SEPlanImporterUnownedError(SEPlanImporterError)  - Raised when a file inside the ticket's areas imports a changed name and no task owns it.\n\nModule hscaffold.module.ticket.plan.fact.fact:\nclass PlannerFacts\n    IMPORTERS_TITLE: ClassVar[str] = \"## Importers\"\n    IMPORTERS_RULE: ClassVar[str] = \"A task that renames, moves or removes one of these names, or gives it another signature, lists it in its `changes`, and every file that imports it inside the ticket's areas is given to a task, or the plan is refused.\"\n    NO_PACK_LINE: ClassVar[str] = \"No language pack was given, so no importer is listed.\"\n    def __init__(self, root: Path, tickets: Path, text_file: Optional[TextFile] = None, importers: Optional[PlanImporters] = None, logger: Optional[Logger] = None) -> None\n    def write(self, row: RoadmapTicketRow) -> Path  - signature unchanged\n    held, holders and FILE_NAME are unchanged\nwrite() adds the Importers section after the prerequisites:\n- the title, a blank line, then IMPORTERS_RULE and a blank line;\n- one line per listed name of the row's areas: - `<name>` (`<file>`): `<importer>`, `<importer>`, or: no importer;\n- then one UNLISTED_LINE per unlisted pack, as a bullet;\n- 'None.' when there is neither;\n- NO_PACK_LINE when importers is None.\nThe row's areas are the paths between backticks in row.where, with '\\\\' read as '/', and a path that names a folder below root written with one trailing '/'. The same inputs give the same bytes.",
    "done_when": "`uv run pytest tests/module/ticket/plan/importer tests/module/ticket/plan/fact -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy` on the five files is clean.",
    "interface": "Used, defined by other tasks: NameImporters(name: str, file: str, importers: List[str]) in hscaffold.model.extension.pack.importer.importer; ImporterScanner (PACK_ID, importers(root, paths) -> List[NameImporters]) in hscaffold.extension.pack.importer; PythonImporterScanner (PACK_ID \"python\") in hscaffold.extension.pack.python.importer.importer; TicketArea(areas).holds(path) in hscaffold.engine.orchestrator.fix.area.area; FileOwnership(entries: Mapping[str, Sequence[str]]).owner(path) -> Optional[str] in hscaffold.engine.orchestrator.worktree.ownership.ownership; PlanTask.changes: List[str] in hscaffold.model.engine.orchestrator.run.graph.task.task; SEGraphError(cause: str, action: str, task_ids: Optional[List[str]] = None, field: Optional[str] = None) in hscaffold.engine.orchestrator.run.graph.exception.\n\nModule hscaffold.module.ticket.plan.importer.importer (src/hscaffold/module/ticket/plan/importer/importer.py):\nclass PlanImporters\n    SCANNERS: ClassVar[Tuple[Type[ImporterScanner], ...]] = (PythonImporterScanner,)\n    PROBLEM_LINE: ClassVar[str] = \"{path} imports {name}, which task {task} changes, and no task owns it: give it to a task, inside the ticket's areas.\"\n    WARNING_LINE: ClassVar[str] = \"{path} imports {name}, which task {task} changes, and no task owns it: it is outside the ticket's areas, so the plan is not refused.\"\n    UNKNOWN_LINE: ClassVar[str] = \"Task {task} changes {name}, whose importers no language pack lists, so the plan check refuses nothing for it.\"\n    UNLISTED_LINE: ClassVar[str] = \"The {pack} pack cannot list the importers of a name, so the plan check refuses nothing for its files.\"\n    ACTION: ClassVar[str] = \"Give each of these files to a task, or leave the name out of changes.\"\n    def __init__(self, root: Path, pack_ids: Sequence[str], logger: Optional[Logger] = None) -> None\n    root: Path; pack_ids: List[str]; scanners: List[ImporterScanner]  - one new scanner per pack id whose SCANNERS class has that PACK_ID, in pack order\n    def unlisted(self) -> List[str]  - the pack ids with no scanner, in order\n    def listing(self, paths: Sequence[str]) -> List[NameImporters]  - every scanner's importers(root, paths), merged and sorted by name\n    def problems(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]\n    def warnings(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]\n    def check(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> None  - raises SEPlanImporterUnownedError(cause=\" \".join(problems), action=ACTION, task_ids=<ids of the changing tasks, in plan order>, field=\"changes\") when problems() is not empty, after an ERROR log\nRules:\n- The names are resolved against listing(areas + every file of every task).\n- A change 'a.b.Name' matches the listed name 'a.b.Name'. A change 'a.b.Class.method' matches the listed name 'a.b.Class', and only the importers whose text holds '.method' or 'def method' as a word count.\n- A change that matches no listed name gives one UNKNOWN_LINE warning.\n- An importer is owned when FileOwnership({task.id: task.files for task in tasks}).owner(path) is not None. An owned importer gives nothing.\n- An unowned importer gives a PROBLEM_LINE when TicketArea(areas).holds(path), and a WARNING_LINE otherwise.\n- Each (path, name) is said once, in plan order then path order.\n- warnings() also starts with one UNLISTED_LINE per unlisted pack.\n- A plan with no changes gives no problem and only the unlisted lines.\n- No brief text is logged, only ids and counts.\n\nExceptions, module hscaffold.module.ticket.plan.importer.exception (src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py, re-exported in a sorted __all__):\n    SEPlanImporterError(SEGraphError)  - Base class for every error raised while checking the importers of a plan.\n    SEPlanImporterUnownedError(SEPlanImporterError)  - Raised when a file inside the ticket's areas imports a changed name and no task owns it.\n\nModule hscaffold.module.ticket.plan.fact.fact:\nclass PlannerFacts\n    IMPORTERS_TITLE: ClassVar[str] = \"## Importers\"\n    IMPORTERS_RULE: ClassVar[str] = \"A task that renames, moves or removes one of these names, or gives it another signature, lists it in its `changes`, and every file that imports it inside the ticket's areas is given to a task, or the plan is refused.\"\n    NO_PACK_LINE: ClassVar[str] = \"No language pack was given, so no importer is listed.\"\n    def __init__(self, root: Path, tickets: Path, text_file: Optional[TextFile] = None, importers: Optional[PlanImporters] = None, logger: Optional[Logger] = None) -> None\n    def write(self, row: RoadmapTicketRow) -> Path  - signature unchanged\n    held, holders and FILE_NAME are unchanged\nwrite() adds the Importers section after the prerequisites:\n- the title, a blank line, then IMPORTERS_RULE and a blank line;\n- one line per listed name of the row's areas: - `<name>` (`<file>`): `<importer>`, `<importer>`, or: no importer;\n- then one UNLISTED_LINE per unlisted pack, as a bullet;\n- 'None.' when there is neither;\n- NO_PACK_LINE when importers is None.\nThe row's areas are the paths between backticks in row.where, with '\\\\' read as '/', and a path that names a folder below root written with one trailing '/'. The same inputs give the same bytes.",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The ticket's areas in the claims of a run",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/claim/claim.py",
      "tests/module/ticket/run/claim/test_claim.py",
      "tests/module/ticket/run/wave/test_claim.py"
    ],
    "brief": "Give TicketClaims the ticket's areas:\n- they are given, or read once from the ticket's roadmap row with StartArea(root).held(ticket_id);\n- they are passed to ClaimJudge, so a proved blocking file inside the areas that no task owns goes to the blocked task, which is retried with no stop for the person, with the plan's approval standing and the CLAIM_EVENT in PROGRESS.md each time;\n- a file outside the areas stops the run and names the file.\n\nIt applies REQ-T06-35 criteria 5, 6 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nThe new areas parameter is optional and sits before logger, so the wave and the review fix round keep building TicketClaims as they do. Do not change src/hscaffold/module/ticket/run/wave/wave.py or src/hscaffold/module/ticket/review/fix/fix.py: the wave already stops on any judgement whose stops is true, with its reason. Log the areas read at DEBUG, and the read of no area at WARNING.\n\nThe tests of K07 (tests/module/ticket/run/claim/test_area.py), tests/module/ticket/run/claim/test_claim.py, tests/module/ticket/run/wave/test_claim.py and tests/module/ticket/review/fix/test_claim.py must pass.\n\nInterface (the tests and the code meet on it): Used, defined by other tasks:\n- ClaimDecision.STOP_OUTSIDE = \"stop-outside\" (hscaffold.model.engine.orchestrator.fix.judgement.enums);\n- ClaimJudgement.stops, True for STOP_OUTSIDE (hscaffold.model.engine.orchestrator.fix.judgement.judgement);\n- ClaimJudge(tasks, ownership, prover, drift, areas: Optional[Sequence[str]] = None, logger=None) (hscaffold.engine.orchestrator.fix.judge.judge). Areas None keeps today's GIVE. Otherwise a proved unowned file outside the areas is STOP_OUTSIDE, with reason \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\", and inside them it is GIVE to the blocked task. A test-writer's source file, an owned file and a file changed on the development branch keep their rules, whatever the areas.\n- StartArea(root).held(ticket_id) -> List[str] (hscaffold.module.ticket.start.rule.area.area): the areas of the roadmap row, [] when the row is unknown.\n\nModule hscaffold.module.ticket.run.claim.claim:\nclass TicketClaims\n    CLAIM_EVENT: ClassVar[str] = \"{task} claimed {path}: {outcome}, {decision}\"  - unchanged\n    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], integration: TicketIntegration, load: TicketTestLoad, check: Optional[ClaimCheck] = None, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    areas: Optional[List[str]]  - the areas given, or None until judge() reads them once with StartArea(root).held(ticket_id)\n    def next_round(self) -> int  - unchanged\n    def give(self, judgement: ClaimJudgement) -> None  - unchanged: gives the file only for GIVE with an owner\n    async def judge(self, task_id: str, blocked_by: Sequence[str]) -> List[ClaimJudgement]\n        It builds ClaimJudge(tasks, ownership, prover, drift, areas=self.areas) with the areas always resolved: an empty list holds no file, so every proved unowned file is STOP_OUTSIDE. It writes a CLAIM_EVENT to PROGRESS.md for every judgement but NEEDLESS, each time. It never writes PLAN.md.",
    "done_when": "`uv run pytest tests/module/ticket/run/claim tests/module/ticket/run/wave tests/module/ticket/review/fix -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/module/ticket/run/claim/claim.py` is clean.",
    "interface": "Used, defined by other tasks:\n- ClaimDecision.STOP_OUTSIDE = \"stop-outside\" (hscaffold.model.engine.orchestrator.fix.judgement.enums);\n- ClaimJudgement.stops, True for STOP_OUTSIDE (hscaffold.model.engine.orchestrator.fix.judgement.judgement);\n- ClaimJudge(tasks, ownership, prover, drift, areas: Optional[Sequence[str]] = None, logger=None) (hscaffold.engine.orchestrator.fix.judge.judge). Areas None keeps today's GIVE. Otherwise a proved unowned file outside the areas is STOP_OUTSIDE, with reason \"{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan approved.\", and inside them it is GIVE to the blocked task. A test-writer's source file, an owned file and a file changed on the development branch keep their rules, whatever the areas.\n- StartArea(root).held(ticket_id) -> List[str] (hscaffold.module.ticket.start.rule.area.area): the areas of the roadmap row, [] when the row is unknown.\n\nModule hscaffold.module.ticket.run.claim.claim:\nclass TicketClaims\n    CLAIM_EVENT: ClassVar[str] = \"{task} claimed {path}: {outcome}, {decision}\"  - unchanged\n    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], integration: TicketIntegration, load: TicketTestLoad, check: Optional[ClaimCheck] = None, areas: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n    areas: Optional[List[str]]  - the areas given, or None until judge() reads them once with StartArea(root).held(ticket_id)\n    def next_round(self) -> int  - unchanged\n    def give(self, judgement: ClaimJudgement) -> None  - unchanged: gives the file only for GIVE with an owner\n    async def judge(self, task_id: str, blocked_by: Sequence[str]) -> List[ClaimJudgement]\n        It builds ClaimJudge(tasks, ownership, prover, drift, areas=self.areas) with the areas always resolved: an empty list holds no file, so every proved unowned file is STOP_OUTSIDE. It writes a CLAIM_EVENT to PROGRESS.md for every judgement but NEEDLESS, each time. It never writes PLAN.md.",
    "changes": [],
    "wave": 4,
    "adopted": [
      "tests/module/ticket/run/claim/test_claim.py",
      "tests/module/ticket/run/wave/test_claim.py"
    ]
  },
  {
    "id": "K18",
    "title": "READMEs of engine/orchestrator and of the Python pack",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K11"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/extension/pack/python/README.md"
    ],
    "brief": "Update src/hscaffold/engine/orchestrator/README.md for TicketArea and the areas rule of ClaimJudge: a proved blocking file inside the ticket's areas that no task owns goes to the blocked task, and one outside them stops the run (STOP_OUTSIDE). Update src/hscaffold/extension/pack/python/README.md for PythonImporterScanner, the pack's reading of the importers of each public name on the optional ImporterScanner interface. Sources: REQ-T06-35 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md) and the language pack page (docs/technical/interfaces/language-pack.md).\n\nFollow the readme skill (.claude/skills/readme/): the root README's shape, prose on how it works, the Mermaid diagram updated. Draw no graph and touch no .graphify/ folder (TKT-29). Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The planning flow refuses unowned importers and shows the warnings",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/planning.py",
      "src/hscaffold/conf/templates/ticket/planner.md"
    ],
    "brief": "Wire the new checks into TicketPlanning.plan:\n- the facts are written with PlanImporters;\n- an answer with an unowned importer inside the areas is refused and sent back to the planner once, like any graph refusal;\n- the warnings (importers outside the areas, packs that cannot list, briefs waiting for done tickets) are printed as WARNING lines with the plan view, with no change to the exit code.\n\nAdd the key `changes` to the planner prompt's list of task keys, with one line saying that every importer the facts list for a changed name gets an owner task. It applies REQ-T06-35 criteria 1 to 4 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nKeep the flow's documented order: update the Notes of the class docstring to add the importer check after the arrangement and the warnings after the view. The changes to the private helpers' signatures are free, but the public ones stay unchanged. Keep every existing refusal and the plan questions as they are. Log no brief text.\n\nThe tests of K06 (tests/module/ticket/plan/planning/importer/, tests/module/ticket/plan/planning/wait/) and all of tests/module/ticket/plan/planning and tests/module/ticket/plan/question must pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.planning: class TicketPlanning(TicketFlow). Its public signatures are unchanged:\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\nBehaviour added to plan():\n- areas = StartArea(root).paths(row), with StartArea from hscaffold.module.ticket.start.rule.area.area.\n- importers = PlanImporters(root, [pack_id for pack_id, _ in PackSet().entries(config)]), with PlanImporters from hscaffold.module.ticket.plan.importer.importer and PackSet from hscaffold.module.setup.generation.pack.set. The facts are written by PlannerFacts(root, <tickets folder>, importers=importers).write(row), so tests-evidences/planner-facts.md holds the '## Importers' section.\n- After PlanArrangement().arrange(answer.tasks), importers.check(tasks, areas) runs. Its SEPlanImporterUnownedError (hscaffold.module.ticket.plan.importer.exception, a subclass of SEGraphError) refuses the answer like any graph refusal: its cause becomes the {{problem}} of the next prompt. After ANSWERS_MAX (2) refused answers, SETicketPlanInvalid is raised and no PLAN.md is written.\n- Whenever the plan view is printed (a new plan, or one awaiting approval shown again), it is followed by one console line of LineKind.WARNING per warning, in this order:\n  - importers.warnings(plan tasks, areas);\n  - PlanWaitCheck().warnings(ticket_id, plan tasks, await DoneTickets(root, config.git.development_branch).done()), with PlanWaitCheck from hscaffold.module.ticket.plan.wait.wait and DoneTickets from hscaffold.module.ticket.start.rule.done.done. DoneTickets(root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) has async done() -> Set[str], the merged tickets plus those whose PLAN.md push line is approved, and returns only the finished ones without git.\n- Warnings never refuse the plan and never change the exit code: plan() returns ExitCode.SUCCESS. The existing refusals and the plan questions are unchanged. No brief text is logged.\n- The planner prompt src/hscaffold/conf/templates/ticket/planner.md lists the task key `changes`: the public names, as package.module.Name or package.module.Class.method, that the task renames, moves, removes or gives another signature, empty otherwise.",
    "done_when": "`uv run pytest tests/module/ticket/plan/planning tests/module/ticket/plan/question -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/module/ticket/plan/planning.py` is clean.",
    "interface": "Module hscaffold.module.ticket.plan.planning: class TicketPlanning(TicketFlow). Its public signatures are unchanged:\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\nBehaviour added to plan():\n- areas = StartArea(root).paths(row), with StartArea from hscaffold.module.ticket.start.rule.area.area.\n- importers = PlanImporters(root, [pack_id for pack_id, _ in PackSet().entries(config)]), with PlanImporters from hscaffold.module.ticket.plan.importer.importer and PackSet from hscaffold.module.setup.generation.pack.set. The facts are written by PlannerFacts(root, <tickets folder>, importers=importers).write(row), so tests-evidences/planner-facts.md holds the '## Importers' section.\n- After PlanArrangement().arrange(answer.tasks), importers.check(tasks, areas) runs. Its SEPlanImporterUnownedError (hscaffold.module.ticket.plan.importer.exception, a subclass of SEGraphError) refuses the answer like any graph refusal: its cause becomes the {{problem}} of the next prompt. After ANSWERS_MAX (2) refused answers, SETicketPlanInvalid is raised and no PLAN.md is written.\n- Whenever the plan view is printed (a new plan, or one awaiting approval shown again), it is followed by one console line of LineKind.WARNING per warning, in this order:\n  - importers.warnings(plan tasks, areas);\n  - PlanWaitCheck().warnings(ticket_id, plan tasks, await DoneTickets(root, config.git.development_branch).done()), with PlanWaitCheck from hscaffold.module.ticket.plan.wait.wait and DoneTickets from hscaffold.module.ticket.start.rule.done.done. DoneTickets(root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) has async done() -> Set[str], the merged tickets plus those whose PLAN.md push line is approved, and returns only the finished ones without git.\n- Warnings never refuse the plan and never change the exit code: plan() returns ExitCode.SUCCESS. The existing refusals and the plan questions are unchanged. No brief text is logged.\n- The planner prompt src/hscaffold/conf/templates/ticket/planner.md lists the task key `changes`: the public names, as package.module.Name or package.module.Class.method, that the task renames, moves, removes or gives another signature, empty otherwise.",
    "changes": [],
    "wave": 5
  },
  {
    "id": "K17",
    "title": "READMEs of module/ticket and conf",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update src/hscaffold/module/ticket/README.md for the plan check of importers, the Importers section of the planner's facts, the warnings shown with the plan view (importers outside the areas, packs that cannot list them, briefs that wait for a done ticket) and the areas rule of the claims of a run. Sources: REQ-T06-35 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).\n\nUpdate src/hscaffold/conf/README.md for the new `changes` key the planner prompt (conf/templates/ticket/planner.md) asks for.\n\nFollow the readme skill (.claude/skills/readme/): the root README's shape, prose on how it works, the Mermaid diagram updated. Draw no graph and touch no .graphify/ folder (TKT-29). Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 6
  },
  {
    "id": "K19",
    "title": "Technical pages: parity and the language pack interface",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K13",
      "K15",
      "K16"
    ],
    "files": [
      "docs/technical/parity.md",
      "docs/technical/interfaces/language-pack.md"
    ],
    "brief": "In docs/technical/parity.md, move \"A plan owns every file its tasks need: T9.75\" out of \"Speed-ups still to build\", beside TKT-4 and TKT-19, into what the engine does. Say how:\n- the planner's facts list the importers;\n- the plan check refuses an unowned importer inside the areas and warns outside them;\n- a proved blocking file inside the areas is given to the blocked task while one outside stops the run;\n- a brief that waits for a done ticket is warned about.\n\nIn docs/technical/interfaces/language-pack.md, add the optional companion interface ImporterScanner (hscaffold.extension.pack.importer, matched to a pack by PACK_ID) and its model NameImporters (hscaffold.model.extension.pack.importer.importer). Say that the Python pack provides one, and that a pack without one cannot list importers, so the plan check refuses nothing for its files.\n\nSources: REQ-T06-35 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F5-15 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md). The specifications stay unchanged. Write in British English, with no em dash, and keep the pages' existing shape and links.",
    "done_when": "docs/technical/parity.md no longer lists T9.75 under \"Speed-ups still to build\" and describes the built behaviour; docs/technical/interfaces/language-pack.md documents ImporterScanner and NameImporters; `uv run pytest tests/layout -n 2 -k technical` (or the documentation checks that cover docs/technical) passes.",
    "interface": "",
    "changes": [],
    "wave": 6
  }
]
```

</details>
