# 🎫 T5.11: Groups of tickets and the start rule

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [🔀 FL-F5-03](../../specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md)
- [📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📜 D52](../../specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)
- [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [📏 BR-F5-09 The machine is never saturated](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [📏 BR-F5-05 One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [📜 D33 As many tickets at once as allowed, the cap set by the team](../../specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)
- [📜 D48 Each ticket names its real prerequisites](../../specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)
- [📌 REQ-T06-08 Limits on agents, CPU and memory](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T5.11 adds two features. The first is groups of tickets: `hscaffold ticket plan|approve|run <refs>`, where a reference is a ticket, an epic or a phase. The second is the start rule of BR-F5-08, with D52's mergeable files. The plan has three layers: models (MergeableFile, StartVerdict), the start rule in `module/ticket/start/rule/` and the group flows in `module/ticket/group/`. The rule's parts are done, run record, mergeable set and judge. The group flows are resolve, checkout and merge, plan, approve and run. The tasks also add `LanguagePack.mergeable_files()`, `Roadmap.rows()`, `TicketPlanFile.approve()` and the Typer command. Wave 1 holds all 13 test-writer tasks: each builds its sample roadmap with the helpers of its own folder, so no test-writer waits for another. Then come 13 implementer tasks, each pinned to its tests by the same interface text, and 3 doc-writer tasks for the README folders the change touches. Two conflicts with other open tickets shape the plan. T7.01 holds `extension/pack/python/python.py`, so the packs' mergeable lists are data in `conf/app.yaml`, which the base class reads. `command/README.md` is held by T3.37 and T7.01, and check_plan requires a task to own it (TKT-29), so K29 owns it and the ticket waits for those two (TKT-16). The relayed user request ("claim and plan all 15") was addressed to the coordinator, not to this planner. Nothing was done for it.

## 🧐 Assumptions

- UC-F5-09, BR-F5-08, FL-F5-03 and I-T02-01 are Proposed, so the ticket keeps their wording until the owner confirms it, and `mergeable_files()` is a Proposed name.
- The roadmap row names UC-F5-09, FL-F5-03, BR-F5-08, D52 and I-T02-01. BR-F5-09, BR-F5-05, E-F5-01, D33, D48 and REQ-T06-08 are linked because those pages cite them for the start rule, the machine limits and one commit per ticket.
- `hscaffold ticket approve` and `hscaffold ticket next` are named by UC-F5-09 (`next` Proposed); the roadmap row names only `plan` and `run`, so `approve` is a criterion and `next` is not.
- The mergeable lists of the Python (`pyproject.toml`, `uv.lock`, `mkdocs.yml`) and TypeScript (`package.json`, `pnpm-lock.yaml`) packs are Proposed in D52 and kept as such.
- A ticket that shares a mergeable file with a prerequisite finished but not merged yet is held until it is merged (Proposed in BR-F5-08).
- The verified assignee of BR-F5-11 is T5.23's: this ticket's start rule does not check it.
- The ticket builds terminal output with no front end, so TKT-21 does not apply.
- The `tickets.max-running` cap of D33 is Proposed and is not a criterion here.
- UC-F5-09, BR-F5-08, FL-F5-03 and I-T02-01 are Proposed, so the ticket keeps their wording until the owner confirms it, and `mergeable_files()` is a Proposed name.
- The roadmap row names UC-F5-09, FL-F5-03, BR-F5-08, D52 and I-T02-01. BR-F5-09, BR-F5-05, E-F5-01, D33, D48 and REQ-T06-08 are linked because those pages cite them for the start rule, the machine limits and one commit per ticket.
- `hscaffold ticket approve` and `hscaffold ticket next` are named by UC-F5-09 (`next` Proposed); the roadmap row names only `plan` and `run`, so `approve` is a criterion and `next` is not.
- The mergeable lists of the Python (`pyproject.toml`, `uv.lock`, `mkdocs.yml`) and TypeScript (`package.json`, `pnpm-lock.yaml`) packs are Proposed in D52 and kept as such.
- A ticket that shares a mergeable file with a prerequisite finished but not merged yet is held until it is merged (Proposed in BR-F5-08).
- The verified assignee of BR-F5-11 is T5.23's: this ticket's start rule does not check it.
- The ticket builds terminal output with no front end, so TKT-21 does not apply.
- The `tickets.max-running` cap of D33 is Proposed and is not a criterion here.
- The relayed user request ('Yes, claim and plan all 15') was addressed to the coordinator. This planner only plans T5.11 and did nothing for it (TKT-19).
- T7.01 holds src/hscaffold/extension/pack/python/python.py and its README, so this plan changes no file of the Python pack's folder and no typescript.py. The Python and TypeScript packs declare their mergeable files as data, under pack.<id>.mergeable-files of src/hscaffold/conf/app.yaml, as their hook sets and rules already are. The base LanguagePack.mergeable_files() reads them, and returns an empty list for a pack the catalogue does not name.
- src/hscaffold/command/README.md and its .graphify/ are held by T3.37 and T7.01. check_plan.py requires a task to own the README of a folder whose code changes (TKT-29), so K29 owns them. Under TKT-16, T5.11 therefore starts only once T3.37 and T7.01 are done.
- One ticket ID given to `ticket plan` or `ticket run` keeps the behaviour of T5.06 and T5.07 unchanged. The start rule and the group apply to several references, or to an epic or phase reference. `ticket approve` always works on the group.
- Issue references of a project-management tool are not resolved: the roadmap row names only a ticket, an epic or a phase.
- Done means merged: a commit subject on origin/<development branch> (else the local branch) that starts with the ticket ID. It also means finished: a PLAN.md whose push line reads Approved, since the commit and pull request of T5.10 are not built yet. A finished but unmerged prerequisite that shares a mergeable file holds the ticket (Proposed in BR-F5-08).
- An area is a plan entry ending with '/', which covers every path below it. No language pack declares areas yet.
- Within a group, a ticket whose run journal exists but is not complete is held, with a sentence telling the person to resume it with `hscaffold ticket run <ID>`. A ticket whose run is complete is left out as in review. So no ticket is started twice.
- The commit and pull request of each ticket are T5.10's. A ticket started in its own worktree keeps that worktree (beside the checkout, in <checkout>-tickets/<ID>) and its branch feature/<ID> for T5.10. Its folder docs/tickets/<ID>/ and harness.yaml are copied into the worktree.
- MergeableMerge is the engine's rule for rebuilding a mergeable file on the development branch, for T5.10's finish to call. For a list file, any line of the base that either side removed or changed is treated as a conflict (the conservative reading of D52).
- The files the engine generates that are mergeable in every project are the code graph (.graphify and .graphify/*), generated with no command named. A README.md is a list file.
- The report every two minutes of UC-F5-10 is not built here. The group run prints a line when a ticket starts, is held, is left out or stops.
- `--force` and `hscaffold ticket next` are not built, since the acceptance criteria name neither. The verified assignee is T5.23's.
- The limit of 8 agents across tickets: one LimitGate is shared by every ticket run of the group, and no ticket starts while the machine is over its limits. A counter of agents across tickets beyond LimitGate is left to T5.05.
- A plan passes its check for `approve` when its tasks and waves read, its view is current, and its briefs link no missing path (TicketRunGate.missing_paths).
- The group plans each ticket by calling T5.06's TicketPlanning.plan, at most orchestrator.max-agents at once, and its plan view and questions are kept as they are.
- The models sit in model/extension/pack/merge/ and model/module/ticket/start/, outside the folders the roadmap row names, because models live in model/ (D37). The ticket also adds Roadmap.rows() (T5.06's code), TicketPlanFile.approve() (T5.07's code), and the references argument of T5.07's TicketCommand.plan_ticket and run_ticket.
- UC-F5-09, BR-F5-08, FL-F5-03, I-T02-01 and the mergeable lists of D52 are Proposed. The plan keeps their wording and the Proposed name mergeable_files().
- Every test-writer task is in wave 1 (TKT-4), and the collection check of a test-writer accepts only missing imports of code the pinned interface names, never a missing test helper. So K11, K12 and K13 do not import the sample-roadmap helper of K09: each writes its own builders in its own folder (tests/module/ticket/group/planning/helpers.py, tests/module/ticket/group/run/helpers.py, tests/command/ticket/helpers.py), on the existing a_config, git and write_approved_plan of tests/module/ticket/run/helpers.py. The roadmap writer is therefore written in four test folders.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 8 of 13 |
| 2 | [K14](#k14), [K15](#k15), [K17](#k17), [K18](#k18), [K19](#k19) | 5 of 5 |
| 3 | [K16](#k16), [K21](#k21) | 2 of 2 |
| 4 | [K20](#k20), [K23](#k23), [K24](#k24), [K28](#k28) | 4 of 4 |
| 5 | [K22](#k22) | 1 of 1 |
| 6 | [K25](#k25) | 1 of 1 |
| 7 | [K26](#k26), [K27](#k27) | 2 of 2 |
| 8 | [K29](#k29) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the MergeableFile model and the MergeKind enum | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K02](#k02) Tests of the StartVerdict model and the start enums | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K03](#k03) Contract tests of mergeable_files() on every language pack | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K04](#k04) Tests of Roadmap.rows() | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K05](#k05) Tests of TicketPlanFile.approve() | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K06](#k06) Tests of DoneTickets and TicketRunRecord | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K07](#k07) Tests of MergeableFileSet | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K08](#k08) Tests of the start rule's judge | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K09](#k09) Tests of TicketGroup.resolve and the sample roadmap helper | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K10](#k10) Tests of TicketCheckout and MergeableMerge | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K11](#k11) Tests of group planning and group approval | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K12](#k12) Tests of the group run | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K13](#k13) Command tests of ticket plan, approve and run with references | 🧪 test-writer | none | [K26](#k26) |
| 2 | [K14](#k14) MergeableFile model, MergeKind enum and their exceptions | 🐍 implementer | [K01](#k01) | [K16](#k16), [K23](#k23) |
| 2 | [K15](#k15) StartVerdict model, start enums and their exceptions | 🐍 implementer | [K02](#k02) | [K28](#k28), [K22](#k22) |
| 2 | [K17](#k17) Roadmap.rows(): every ticket row with its prerequisites | 🐍 implementer | [K04](#k04) | [K21](#k21), [K27](#k27) |
| 2 | [K18](#k18) TicketPlanFile.approve() | 🐍 implementer | [K05](#k05) | [K24](#k24), [K27](#k27) |
| 2 | [K19](#k19) DoneTickets and TicketRunRecord of the start rule | 🐍 implementer | [K06](#k06) | [K21](#k21), [K20](#k20), [K22](#k22), [K27](#k27) |
| 3 | [K16](#k16) LanguagePack.mergeable_files() and the packs' mergeable files as data | 🐍 implementer | [K03](#k03), [K14](#k14) | [K20](#k20), [K28](#k28) |
| 3 | [K21](#k21) TicketGroup: resolve references into a group, and the group errors | 🐍 implementer | [K09](#k09), [K17](#k17), [K19](#k19) | [K23](#k23), [K24](#k24), [K25](#k25), [K27](#k27) |
| 4 | [K20](#k20) MergeableFileSet of the start rule | 🐍 implementer | [K07](#k07), [K16](#k16), [K19](#k19) | [K22](#k22), [K27](#k27) |
| 4 | [K23](#k23) TicketCheckout and MergeableMerge | 🐍 implementer | [K10](#k10), [K14](#k14), [K21](#k21) | [K25](#k25), [K27](#k27) |
| 4 | [K24](#k24) TicketGroupPlanning and TicketGroupApproval | 🐍 implementer | [K11](#k11), [K18](#k18), [K21](#k21) | [K26](#k26), [K27](#k27) |
| 4 | [K28](#k28) READMEs of model/module/ticket and conf | 📝 doc-writer | [K15](#k15), [K16](#k16) | none |
| 5 | [K22](#k22) StartRule: the start rule of one ticket | 🐍 implementer | [K08](#k08), [K15](#k15), [K19](#k19), [K20](#k20) | [K25](#k25), [K27](#k27) |
| 6 | [K25](#k25) TicketGroupRun and its factory | 🐍 implementer | [K12](#k12), [K21](#k21), [K22](#k22), [K23](#k23) | [K26](#k26), [K27](#k27) |
| 7 | [K26](#k26) hscaffold ticket plan, approve and run take references | 🐍 implementer | [K13](#k13), [K24](#k24), [K25](#k25) | [K29](#k29) |
| 7 | [K27](#k27) README of module/ticket: groups and the start rule | 📝 doc-writer | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25) | none |
| 8 | [K29](#k29) README of command: ticket approve and references | 📝 doc-writer | [K26](#k26) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the MergeableFile model and the MergeKind enum"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the StartVerdict model and the start enums"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Contract tests of mergeable_files() on every language pack"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of Roadmap.rows()"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of TicketPlanFile.approve()"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of DoneTickets and TicketRunRecord"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of MergeableFileSet"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the start rule's judge"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of TicketGroup.resolve and the sample roadmap helper"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of TicketCheckout and MergeableMerge"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of group planning and group approval"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests of the group run"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Command tests of ticket plan, approve and run with references"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K14["K14 · 🐍 implementer<br/>MergeableFile model, MergeKind enum and their exceptions"]:::implementer
    K15["K15 · 🐍 implementer<br/>StartVerdict model, start enums and their exceptions"]:::implementer
    K17["K17 · 🐍 implementer<br/>Roadmap.rows(): every ticket row with its prerequisites"]:::implementer
    K18["K18 · 🐍 implementer<br/>TicketPlanFile.approve()"]:::implementer
    K19["K19 · 🐍 implementer<br/>DoneTickets and TicketRunRecord of the start rule"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K16["K16 · 🐍 implementer<br/>LanguagePack.mergeable_files() and the packs' mergeable files as data"]:::implementer
    K21["K21 · 🐍 implementer<br/>TicketGroup: resolve references into a group, and the group errors"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K20["K20 · 🐍 implementer<br/>MergeableFileSet of the start rule"]:::implementer
    K23["K23 · 🐍 implementer<br/>TicketCheckout and MergeableMerge"]:::implementer
    K24["K24 · 🐍 implementer<br/>TicketGroupPlanning and TicketGroupApproval"]:::implementer
    K28["K28 · 📝 doc-writer<br/>READMEs of model/module/ticket and conf"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K22["K22 · 🐍 implementer<br/>StartRule: the start rule of one ticket"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K25["K25 · 🐍 implementer<br/>TicketGroupRun and its factory"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K26["K26 · 🐍 implementer<br/>hscaffold ticket plan, approve and run take references"]:::implementer
    K27["K27 · 📝 doc-writer<br/>README of module/ticket: groups and the start rule"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K29["K29 · 📝 doc-writer<br/>README of command: ticket approve and references"]:::doc_writer
  end
  K01 --> K14
  K02 --> K15
  K04 --> K17
  K05 --> K18
  K06 --> K19
  K03 --> K16
  K14 --> K16
  K09 --> K21
  K17 --> K21
  K19 --> K21
  K07 --> K20
  K16 --> K20
  K19 --> K20
  K10 --> K23
  K14 --> K23
  K21 --> K23
  K11 --> K24
  K18 --> K24
  K21 --> K24
  K15 --> K28
  K16 --> K28
  K08 --> K22
  K15 --> K22
  K19 --> K22
  K20 --> K22
  K12 --> K25
  K21 --> K25
  K22 --> K25
  K23 --> K25
  K13 --> K26
  K24 --> K26
  K25 --> K26
  K17 --> K27
  K18 --> K27
  K19 --> K27
  K20 --> K27
  K21 --> K27
  K22 --> K27
  K23 --> K27
  K24 --> K27
  K25 --> K27
  K26 --> K29
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the MergeableFile model and the MergeKind enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/pack/merge/test_enums.py`
- `tests/model/extension/pack/merge/file/test_file.py`

**Done when:** `uv run pytest tests/model/extension/pack/merge -n 2 --collect-only -q` fails only on the missing modules `hscaffold.model.extension.pack.merge...` the interface pins, and `uv run ruff check tests/model/extension/pack/merge` passes.

**Brief:**

Write the tests of the model of a mergeable file: a file two tickets may both change, matched by a name pattern, of kind `list` (the lines both sides added are kept) or `generated` (the development branch's version, then written again by the command named). Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01, `MergeableFile` in Data exchanged, Proposed), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). Follow AGENT.md, Tests: `test_enums.py` has one `TestEnums` class that checks the members and values of `MergeKind` and that it is a `@unique` StrEnum. `test_file.py` has one `TestMergeableFile` class with the six model tests: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrized: an empty or blank pattern, a non-string pattern, an unknown kind, a bool kind, a blank command, each with its own exception), `test_rejects_unknown_keys` and `test_round_trip`. Add `test_a_list_file_naming_a_command_is_refused` (`SEMergeableFileListWithCommand`). Also check that the pattern and the command are stripped and that the model is frozen. Assert the specific exceptions, imported from the `exception` package. Use no mock and no `__init__.py`. The interface is pinned below: test only what it names.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.merge.enums (src/hscaffold/model/extension/pack/merge/enums.py):
  @unique class MergeKind(StrEnum): GENERATED = "generated"; LIST = "list"

Module hscaffold.model.extension.pack.merge.file.file (src/hscaffold/model/extension/pack/merge/file/file.py):
  class MergeableFile(BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
    pattern: str = Field(description="The name pattern, matched with PurePosixPath.match, as pyproject.toml or .graphify/*.")
    kind: MergeKind = Field(description="How the file merges: list or generated.")
    command: Optional[str] = Field(default=None, description="The toolchain command, as install, that writes a generated file again.")
    @field_validator("pattern", mode="before") validate_pattern: a string, stripped, not empty, else SEMergeableFilePatternInvalid is NOT used: raises SEMergeableFileInvalidPattern
    @field_validator("kind", mode="before") validate_kind: a MergeKind or one of its values (a bool is refused), else SEMergeableFileInvalidKind
    @field_validator("command", mode="before") validate_command: None stays None; else a string, stripped, not empty, else SEMergeableFileInvalidCommand
    @model_validator(mode="after"): kind LIST with a command raises SEMergeableFileListWithCommand

Package hscaffold.model.extension.pack.merge.file.exception (__init__.py re-exports in a sorted __all__), file mergeable_file_exceptions.py:
  class SEInvalidMergeableFileException(SEInvalidModelException)  # from hscaffold.core.exception
  class SEMergeableFileInvalidCommand(SEInvalidMergeableFileException)
  class SEMergeableFileInvalidKind(SEInvalidMergeableFileException)
  class SEMergeableFileInvalidPattern(SEInvalidMergeableFileException)
  class SEMergeableFileListWithCommand(SEInvalidMergeableFileException)
  Each is raised as Exc(cause: str, action: str), as "Invalid pattern: {value!r}.", "Must be ...".

### <a id="k02"></a>K02: Tests of the StartVerdict model and the start enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/start/test_enums.py`
- `tests/model/module/ticket/start/verdict/test_verdict.py`

**Done when:** `uv run pytest tests/model/module/ticket/start -n 2 --collect-only -q` fails only on the missing modules `hscaffold.model.module.ticket.start...` the interface pins, and `uv run ruff check tests/model/module/ticket/start` passes.

**Brief:**

Write the tests of the verdict of the start rule for one ticket: done (left out), in review (its run is complete), held (with the reasons that name the prerequisite, ticket, file or limit), or ready (in the main checkout, or in its own worktree when it shares only mergeable files). Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Follow AGENT.md, Tests: `test_enums.py` has one `TestEnums` class for `StartPlace` and `StartState`. `test_verdict.py` has one `TestStartVerdict` class with the six model tests: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrized, each with its own exception), `test_rejects_unknown_keys` and `test_round_trip`. Add `test_a_held_verdict_without_a_reason_is_refused` and `test_only_a_ready_verdict_may_start_in_a_worktree`. Assert the specific exceptions, imported from the `exception` package. Use no mock and no `__init__.py`. The interface is pinned below: test only what it names.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.start.enums (src/hscaffold/model/module/ticket/start/enums.py):
  @unique class StartPlace(StrEnum): CHECKOUT = "checkout"; WORKTREE = "worktree"
  @unique class StartState(StrEnum): DONE = "done"; HELD = "held"; READY = "ready"; REVIEW = "review"

Module hscaffold.model.module.ticket.start.verdict.verdict (src/hscaffold/model/module/ticket/start/verdict/verdict.py):
  class StartVerdict(BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    ticket: str = Field(description="The ticket judged, as T5.11.")
    state: StartState = Field(description="Whether the ticket is done, in review, held or ready.")
    place: StartPlace = Field(default=StartPlace.CHECKOUT, description="Where a ready ticket starts.")
    reasons: List[str] = Field(default=[], description="Why a held ticket is held, one sentence each.")
    validate_ticket (mode="before"): a string, stripped, matching ID_PATTERN, else SEStartVerdictInvalidTicket
    validate_state (mode="before"): a StartState or one of its values (a bool is refused), else SEStartVerdictInvalidState
    validate_place (mode="before"): None becomes StartPlace.CHECKOUT; a StartPlace or one of its values, else SEStartVerdictInvalidPlace
    validate_reasons (mode="before"): None becomes []; a list of strings, each stripped and not empty, else SEStartVerdictInvalidReasons
    @model_validator(mode="after"): state HELD with no reason raises SEStartVerdictReasonMissing; place WORKTREE with a state other than READY raises SEStartVerdictPlaceMismatch

Package hscaffold.model.module.ticket.start.verdict.exception (__init__.py re-exports in a sorted __all__), file start_verdict_exceptions.py:
  class SEInvalidStartVerdictException(SEInvalidModelException)  # from hscaffold.core.exception
  class SEStartVerdictInvalidPlace(SEInvalidStartVerdictException)
  class SEStartVerdictInvalidReasons(SEInvalidStartVerdictException)
  class SEStartVerdictInvalidState(SEInvalidStartVerdictException)
  class SEStartVerdictInvalidTicket(SEInvalidStartVerdictException)
  class SEStartVerdictPlaceMismatch(SEInvalidStartVerdictException)
  class SEStartVerdictReasonMissing(SEInvalidStartVerdictException)
  Each is raised as Exc(cause: str, action: str).

### <a id="k03"></a>K03: Contract tests of mergeable_files() on every language pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/contract/language/pack/contract.py`
- `tests/contract/language/pack/test_mergeable.py`

**Done when:** `uv run pytest tests/contract/language/pack/test_mergeable.py -n 2 --collect-only -q` fails only on the missing names the interface pins (`hscaffold.model.extension.pack.merge`, `LanguagePack.mergeable_files`), `uv run pytest tests/contract/language/pack/test_contract.py -n 2` keeps passing except for the added mergeable call, and `uv run ruff check tests/contract/language/pack` passes.

**Brief:**

Add the optional operation `mergeable_files()` (Proposed) to the language-pack contract suite. Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: `mergeable_files()` is optional and empty by default; the Tests section says every command it names is one the toolchain declares), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: the Python pack names `pyproject.toml`, `uv.lock` and `mkdocs.yml`, the TypeScript pack `package.json` and `pnpm-lock.yaml`; a pack that declares none keeps the lock on its manifest), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). In `contract.py`, add `LanguagePackContract.check_mergeable_files(self, pack: LanguagePack) -> None` in the style of the other `check_*` methods (it raises an AssertionError naming the pack). It checks that every item is a `MergeableFile`, that two calls are equal, that a `list` file names no command, and that every command a `generated` file names is a command name of `pack.commands(t)` for every toolchain `t` of `describe().toolchains`. Add `mergeable_files` to `check_repeatable`'s calls. Write `test_mergeable.py` with one `TestMergeableFiles` class. It runs the check on every `pack_class` of the existing conftest fixture. It checks the Python pack's list: `pyproject.toml` list, `uv.lock` generated by `install`, `mkdocs.yml` list. It checks the TypeScript pack's list: `package.json` list, `pnpm-lock.yaml` generated by `install`. It checks that a pack the catalogue does not name (the fakes of `tests/contract/language/pack/fake/` and the generic pack) gives `[]`, and that `INTERFACE_VERSION` stays "1" and `mergeable_files` is not in `LanguagePack.OPERATIONS`. The folder may hold 5 Python files and holds 4 now: add exactly this one file, and change no fake and no conftest. The interface is pinned below.

Interface (the tests and the code meet on it): hscaffold.extension.pack.pack.LanguagePack gains one optional operation (not abstract, not in OPERATIONS, INTERFACE_VERSION stays "1"):
  def mergeable_files(self) -> List[MergeableFile]
    Reads AppConfigFile().find("pack", self.describe().id, "mergeable-files") (hscaffold.core.config.app.file.AppConfigFile). Each mapping of that list is validated with MergeableFile.model_validate, in file order. Returns [] when the key is missing or holds no list. A bad entry raises the MergeableFile model exception.

Models used (hscaffold.model.extension.pack.merge.file.file.MergeableFile with pattern: str, kind: MergeKind, command: Optional[str]; hscaffold.model.extension.pack.merge.enums.MergeKind with GENERATED = "generated", LIST = "list").

Data in src/hscaffold/conf/app.yaml:
  pack.python.mergeable-files: [{pattern: pyproject.toml, kind: list}, {pattern: uv.lock, kind: generated, command: install}, {pattern: mkdocs.yml, kind: list}]
  pack.typescript.mergeable-files: [{pattern: package.json, kind: list}, {pattern: pnpm-lock.yaml, kind: generated, command: install}]
  top-level section mergeable-files (every project, whatever its packs): [{pattern: README.md, kind: list}, {pattern: .graphify, kind: generated}, {pattern: .graphify/*, kind: generated}]

Contract (tests/contract/language/pack/contract.py):
  LanguagePackContract.check_mergeable_files(self, pack: LanguagePack) -> None: every item is a MergeableFile, two calls are equal, a list file names no command, and every command of a generated file is a command name of pack.commands(t) for every toolchain t of pack.describe().toolchains.

### <a id="k04"></a>K04: Tests of Roadmap.rows()

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/opening/roadmap/test_rows.py`

**Done when:** `uv run pytest tests/module/ticket/opening/roadmap/test_rows.py -n 2` collects, and fails only because `Roadmap.rows` does not exist yet. `uv run ruff check tests/module/ticket/opening/roadmap/test_rows.py` passes.

**Brief:**

Write the tests of the new `Roadmap.rows()`. The group resolves its references from it, so the ticket graph of the roadmap is read once from the roadmap's files. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, step 2: resolve the references, prerequisites first), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48: prerequisites come from the ticket graph), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Read `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` and `tests/module/ticket/opening/roadmap/helpers.py` and `test_roadmap.py`, and reuse the helpers that write a sample roadmap. Write one `TestRoadmapRows` class. It covers: every row of two phase pages is returned with its epic and its prerequisites, sorted by phase then ticket number (T2.10 after T2.09, T10.01 after T9.01); a missing graph, or a graph with no entry for a row, raises `SETicketRoadmapUnreadable`; a missing phases folder raises `SETicketRoadmapUnreadable`; two calls give equal answers. Tests run coroutines through `asyncio.run` only. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap gains:
  def rows(self) -> List[RoadmapTicketRow]
    Every ticket row of every phase page, each with its prerequisites from gantt/ticket-graph.json, the graph read once, sorted by phase number then ticket number (T2.10 after T2.09, T10.01 after T9.01).
    Raises SETicketRoadmapUnreadable (hscaffold.module.ticket.exception) when the phases folder holds no page, a page or the graph cannot be read, or the graph holds no valid entry for a row.
  ids() and find() are unchanged. RoadmapTicketRow is hscaffold.model.module.ticket.row.row.RoadmapTicketRow (id, title, phase_title, phase_page, sprint, epic: Optional[str] as "E5.2 Tickets", delivers, where, done_when, prerequisites: List[str]).

### <a id="k05"></a>K05: Tests of TicketPlanFile.approve()

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/document/test_approve.py`

**Done when:** `uv run pytest tests/module/ticket/plan/document/test_approve.py -n 2` collects and fails only because `approve` does not exist yet. `uv run ruff check` on the file passes.

**Brief:**

Write the tests of `TicketPlanFile.approve()`. `hscaffold ticket approve <refs>` calls it once the person confirms (UC-F5-09 step 4). Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Read `src/hscaffold/module/ticket/plan/document/document.py` (`void()`, `approved()`, `current()`) and the existing `tests/module/ticket/plan/document/test_file.py`, and `tests/module/ticket/run/helpers.py` (`a_task`). Write one `TestTicketPlanFileApprove` class. It covers: after `approve()`, `approved()` is True and the first line is `TicketPlanFile.APPROVED`; every other line is byte for byte unchanged and `current()` is unchanged; approving an approved plan changes nothing; `void()` after `approve()` gives back the awaiting text. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): hscaffold.module.ticket.plan.document.document.TicketPlanFile gains:
  def approve(self) -> None
    Writes TicketPlanFile.APPROVED in place of the first (status) line and changes nothing else, as void() does with AWAITING. Logs at INFO. Afterwards approved() is True, and current() and digest() are unchanged.

### <a id="k06"></a>K06: Tests of DoneTickets and TicketRunRecord

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/done/test_done.py`
- `tests/module/ticket/start/rule/record/test_record.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/done tests/module/ticket/start/rule/record -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.start.rule.done.done` and `...record.record` the interface pins, and `uv run ruff check` on both files passes.

**Brief:**

Write the tests of the two readers the start rule relies on. `DoneTickets` is the one definition of done: merged on the development branch, or finished with its push approved. `TicketRunRecord` tells whether a ticket's run has started or is complete, from its run journal. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: "A prerequisite merged on the development branch or finished with its pull request open: Done"; "Done is defined once"; a live run counts as running), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Build real Git repositories in `tmp_path`: `git init -b develop`, commits whose subjects start with ticket IDs (`T1.01: ...`), and a bare clone as `origin` for the remote case (reuse `git` of `tests/module/ticket/run/helpers.py`). Write plans with `TicketPlanFile.write` and a push line edited to `**Push:** 🟢 Approved`. For the journal, use `JournalRecorder` of `hscaffold.engine.orchestrator.run.journal.journal` at the place `TicketRun.initialize` uses. `test_done.py` has one `TestDoneTickets` class. It covers: merged read from `origin/develop` when it exists, else from local `develop`; no branch at all gives an empty set and no error; finished from approved push lines; done = merged | finished; an unreadable plan is skipped. `test_record.py` has one `TestTicketRunRecord` class. It covers: no journal, a begun journal (started, not complete), every task integrated (complete), and a folder that is no Git checkout (False). Tests are plain functions that run coroutines with `asyncio.run`, never async tests. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.done.done (src/hscaffold/module/ticket/start/rule/done/done.py):
  class DoneTickets
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    FINISHED_PUSH: ClassVar[str] = "APPROVED"
    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    def finished(self) -> Set[str]
      The IDs of the folders of &lt;root>/docs/tickets/ whose PLAN.md push line reads APPROVED (TicketPlanFile(folder).push() == FINISHED_PUSH). An unreadable plan is skipped with a WARNING. Empty when there is no tickets folder.
    async def merged(self) -> Set[str]
      BranchTicket().done(subjects) (hscaffold.module.board.branch.ticket.ticket) of `git log --format=%s <ref>` run in root. ref is origin/&lt;development_branch> when `git rev-parse --verify --quiet origin/<development_branch>` succeeds, else &lt;development_branch> when it exists, else no ref and an empty set (WARNING). A Git failure (SEGitError of hscaffold.core.git.exception) gives an empty set with a WARNING.
    async def done(self) -> Set[str]
      merged() | finished(): the one definition of done of BR-F5-08.
  GitProcess is hscaffold.core.git.process.process.GitProcess (async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]).

Module hscaffold.module.ticket.start.rule.record.record (src/hscaffold/module/ticket/start/rule/record/record.py):
  class TicketRunRecord
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    async def started(self, ticket_id: str) -> bool
      True when the ticket's run journal exists: JournalRecorder(state_root, ticket_id).exists(), where state_root = (await HandoffFile(root, ticket_id).folder()).parent.parent.parent, as TicketRun.initialize does. False, logged at DEBUG, when root is no Git checkout (SEGitError).
    async def complete(self, ticket_id: str) -> bool
      True when the journal exists, holds at least one task, and every task is JournalTaskState.INTEGRATED (hscaffold.model.engine.orchestrator.run.journal.enums). An unreadable journal (SEJournalUnreadable of hscaffold.engine.orchestrator.run.journal.exception) is logged at WARNING and gives False.

### <a id="k07"></a>K07: Tests of MergeableFileSet

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/mergeable/test_set.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/mergeable -n 2 --collect-only -q` fails only on the missing module `hscaffold.module.ticket.start.rule.mergeable.set` the interface pins, and `uv run ruff check` on the file passes.

**Brief:**

Write the tests of the set of mergeable files the start rule consults. It holds the every-project entries (a `README.md` and the files the engine generates, such as a code graph) and the entries each configured language pack declares. Specifications: docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: two kinds are mergeable in every project; a pack that declares none keeps the lock on its manifest), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01). Acceptance criterion 9 of docs/tickets/T5.11/TICKET.md: with a pack that declares no mergeable file, its manifest keeps the lock, while a `README.md` and a generated file are mergeable in every project. Use the real `PythonLanguagePack` and `TypeScriptLanguagePack` (find their classes in `src/hscaffold/extension/pack/python/python.py` and `typescript/typescript.py`), the real `AppConfigFile`, and a pack that declares nothing: reuse a fake of `tests/contract/language/pack/fake/` or the generic pack. Write one `TestMergeableFileSet` class. It covers: with no pack, `README.md`, `src/a/README.md`, `src/a/.graphify` and `src/a/.graphify/graph.svg` are mergeable and `pyproject.toml`, `package.json` and `src/a/b.py` are not; with the Python pack, `pyproject.toml` and `uv.lock` (generated, `install`) are mergeable; with the TypeScript pack, `package.json` and `pnpm-lock.yaml` are; a trailing `/` and a back-slash path are handled; `files()` keeps every-project entries first and each entry once; `match` returns the entry. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.mergeable.set (src/hscaffold/module/ticket/start/rule/mergeable/set.py):
  class MergeableFileSet
    SECTION: ClassVar[str] = "mergeable-files"
    def __init__(self, packs: Sequence[LanguagePack], app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None
    def files(self) -> List[MergeableFile]
      The every-project entries of the top-level SECTION of app.yaml (AppConfigFile().find(SECTION), each validated with MergeableFile.model_validate) first, then each pack's mergeable_files() in pack order, each entry kept once.
    def match(self, path: str) -> Optional[MergeableFile]
      The first file of files() whose pattern matches PurePosixPath(p).match(pattern), where p is path with "\\" written "/" and any trailing "/" removed. None when none matches.
    def is_mergeable(self, path: str) -> bool
      match(path) is not None.

Used: hscaffold.extension.pack.pack.LanguagePack.mergeable_files(self) -> List[MergeableFile] (reads pack.&lt;id>.mergeable-files of app.yaml, [] when absent); hscaffold.model.extension.pack.merge.file.file.MergeableFile (pattern: str, kind: MergeKind, command: Optional[str]); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED, LIST); hscaffold.core.config.app.file.AppConfigFile.
Data in src/hscaffold/conf/app.yaml: pack.python.mergeable-files = pyproject.toml list, uv.lock generated by install, mkdocs.yml list; pack.typescript.mergeable-files = package.json list, pnpm-lock.yaml generated by install; top-level mergeable-files = README.md list, .graphify generated, .graphify/* generated.

### <a id="k08"></a>K08: Tests of the start rule's judge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/rule/helpers.py`
- `tests/module/ticket/start/rule/rule/conftest.py`
- `tests/module/ticket/start/rule/rule/test_prerequisite.py`
- `tests/module/ticket/start/rule/rule/test_lock.py`
- `tests/module/ticket/start/rule/rule/test_mergeable.py`
- `tests/module/ticket/start/rule/rule/test_state.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/rule -n 2 --collect-only -q` fails only on the missing modules the interface pins (`hscaffold.module.ticket.start.rule...`, `hscaffold.model.module.ticket.start...`), and `uv run ruff check tests/module/ticket/start/rule/rule` passes.

**Brief:**

Write the tests of `StartRule.judge`, the start rule of one ticket within a group. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: test each row of its Examples table but the assignee and `--force`, which are not built here), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md (REQ-T06-08), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09). Build a real Git repository in `tmp_path` on branch `develop`, with `harness.yaml` (`a_config` of `tests/module/ticket/run/helpers.py`, `languages: [python]` where a test needs the Python pack) and plans written with `TicketPlanFile.write`, approved by editing the status line. Mark a ticket as merged with a commit whose subject starts with its ID. Build each `RoadmapTicketRow` directly. Pass real collaborators: `DoneTickets`, `MergeableFileSet`, `TicketRunRecord`, and a `LimitGate` whose `MachineMeter` reads fixed figures (as `a_limit` does), with one over the limits for the limit test. `helpers.py` holds the shared builders and `conftest.py` the fixtures. Each test file has one class. `test_prerequisite.py` (`TestStartRulePrerequisite`): held with every not-done prerequisite named, ready once it is merged, ready when the prerequisite is finished (push approved), held with `UNMERGED_REASON` when a finished but unmerged prerequisite shares a mergeable file, and a ticket of the previous sprint that is not a prerequisite never holds. `test_lock.py` (`TestStartRuleLock`): an open ticket outside the group on the same source file holds it, naming the file and the ticket; a group ticket not started does not hold; a group ticket in `running`, or with a run journal, holds; a folder entry ending with `/` holds every file below it; `shared` returns the overlapping pairs. `test_mergeable.py` (`TestStartRuleMergeable`): sharing only `pyproject.toml` and a `README.md` gives READY in a WORKTREE; sharing `pyproject.toml` and a source file is HELD by the source file; with a pack that declares no mergeable file, `pyproject.toml` holds (criterion 9). `test_state.py` (`TestStartRuleState`): a merged ticket is DONE, a finished one is DONE, a complete journal gives REVIEW, a missing or unapproved plan gives HELD with `PLAN_REASON`, a started journal not in `running` gives HELD with `STARTED_REASON`, and the machine over its limits gives HELD with `LIMIT_REASON`. Coroutines run through `asyncio.run` only, with no async test. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.rule (src/hscaffold/module/ticket/start/rule/rule.py):
  class StartRule
    PLAN_REASON: ClassVar[str] = "The plan of {ticket} is not approved."
    STARTED_REASON: ClassVar[str] = "The run of {ticket} has started before: resume it with hscaffold ticket run {ticket}."
    PREREQUISITE_REASON: ClassVar[str] = "Prerequisite {ticket} is not done."
    UNMERGED_REASON: ClassVar[str] = "Prerequisite {ticket} is finished but not merged, and shares {file}."
    FILE_REASON: ClassVar[str] = "{file} is held by {ticket}."
    LIMIT_REASON: ClassVar[str] = "The machine is over its limits."
    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None
      The defaults are LimitGate(MachineMeter(), config.orchestrator), DoneTickets(root, config.git.development_branch), MergeableFileSet(PackSet().packs(config)) (PackSet of hscaffold.module.setup.generation.pack.set) and TicketRunRecord(root).
    def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]
      Each (own path, held path) pair that overlaps: equal paths, or one ends with "/" and the other starts with it. Sorted, each pair once.
    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict
      group lists the IDs of the tickets of the group, and running the group tickets started by this process (row.id excluded). In order:
      1. row.id in await done.done() gives StartVerdict(state=DONE).
      2. await record.complete(row.id) gives state=REVIEW.
      3. The reasons are gathered. Plan missing or not approved (TicketPlanFile(&lt;root>/docs/tickets/&lt;id>).approved() is False): reasons = [PLAN_REASON] and no other check. Otherwise: STARTED_REASON when await record.started(row.id) and row.id not in running. PREREQUISITE_REASON for each prerequisite not in done(), sorted. UNMERGED_REASON for each prerequisite in done.finished() but not in await done.merged() whose plan files share a mergeable file with the ticket's own plan files. The holders are PlannerFacts(root, &lt;root>/docs/tickets).held(row.id), keeping a holder T when T is not in group, or T in running, or await record.started(T). For each kept holder, each pair of shared(own files, holder files) where either path is not mergeable gives FILE_REASON (file = own path, ticket = holder). LIMIT_REASON when limit.over_machine_limit().
      4. Any reason gives state=HELD with the reasons. Otherwise state=READY, with place=WORKTREE when a kept holder shares only pairs whose two paths are mergeable, else place=CHECKOUT.

Used, pinned by their own tasks:
  hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None): finished() -> Set[str]; async merged() -> Set[str]; async done() -> Set[str]
  hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root, logger=None): async started(ticket_id) -> bool; async complete(ticket_id) -> bool
  hscaffold.module.ticket.start.rule.mergeable.set.MergeableFileSet(packs, app=None, logger=None): files(); match(path); is_mergeable(path) -> bool
  hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict(ticket: str, state: StartState, place: StartPlace = CHECKOUT, reasons: List[str] = [])
  hscaffold.model.module.ticket.start.enums: StartPlace (CHECKOUT, WORKTREE), StartState (DONE, HELD, READY, REVIEW)
  hscaffold.module.ticket.plan.fact.fact.PlannerFacts(root, tickets).held(ticket_id) -> Dict[str, List[str]]
  hscaffold.engine.orchestrator.limit.gate.LimitGate.over_machine_limit() -> bool

### <a id="k09"></a>K09: Tests of TicketGroup.resolve and the sample roadmap helper

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/group/helpers.py`
- `tests/module/ticket/group/test_group.py`

**Done when:** `uv run pytest tests/module/ticket/group/test_group.py -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.group...` the interface pins, and `uv run ruff check tests/module/ticket/group` passes.

**Brief:**

Write the sample-roadmap helper of the group tests, and the tests of `TicketGroup`, which resolves references into the tickets of a group. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: step 2, alternative flow 1, error flow 1), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: done tickets are left out), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48). Read `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` for the page format: H1 `# 🛣️ P<n>: <title>`, an epic table of 6 cells (id, name, then the tickets cell as the fifth), sprint headings `### <a id="s1"></a>S1 ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{"tickets": {"T1.01": {"deps": []}}}`. In `helpers.py`, write: `write_roadmap(root: Path, tickets: Dict[str, List[str]], epics: Optional[Dict[str, List[str]]] = None) -> None`, which writes one phase page per phase of the IDs and the graph under `docs/specs/00-vision/roadmap/phases/`; `init_repository(root: Path) -> None`, which runs `git init -b develop`, writes `harness.yaml` (as `a_config` of `tests/module/ticket/run/helpers.py`) and makes a first commit; `merge_ticket(root: Path, ticket_id: str) -> None`, an empty commit `<ID>: merged` on `develop`; and `write_plan(root: Path, ticket_id: str, files: List[str], approved: bool = True) -> TicketPlanFile`, a plan of one task listing `files`. Only `test_group.py` uses them: the other test-writers of this ticket run in the same wave and write their own builders. `test_group.py` has one `TestTicketGroup` class. It covers: a ticket, an epic and a phase reference; several references, each ticket once; prerequisites inside the group before the tickets that need them, otherwise in phase then number order; done (merged or finished) tickets left out of `resolve` and listed in `left_out`, but kept by `members`; an unknown or malformed reference raises `SETicketGroupReferenceUnknown`, whose cause names each one; no reference raises `SETicketGroupEmpty`; `is_single` is true only for one ticket ID. Both exceptions carry their exit codes. Coroutines run through `asyncio.run` only. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.group.exception (__init__.py re-exports in a sorted __all__), file ticket_group_errors.py, base class first then sorted:
  class SETicketGroupError(SETicketError)  # SETicketError of hscaffold.module.ticket.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SETicketGroupCheckoutFailed(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE
  class SETicketGroupEmpty(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE
  class SETicketGroupMergeConflict(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE
  class SETicketGroupReferenceUnknown(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE
  Each is raised as Error(cause: str, action: str), with .cause and .action.

Module hscaffold.module.ticket.group.group (src/hscaffold/module/ticket/group/group.py):
  class TicketGroup(TicketFlow)  # TicketFlow of hscaffold.module.ticket.flow
    TICKET_REFERENCE: ClassVar[str] = r"^T\d+\.\d{2}$"
    EPIC_REFERENCE: ClassVar[str] = r"^E\d+\.\d+$"
    PHASE_REFERENCE: ClassVar[str] = r"^P\d+$"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None
    attribute left_out: List[str]  # the done members the last resolve left out, in group order
    def is_single(self, refs: Sequence[str]) -> bool
      True when refs holds exactly one reference and it is a ticket ID.
    def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]
      Every ticket the references name, read from Roadmap(root).rows() once. A ticket ID names that ticket. An epic such as E5.2 names every row whose epic's first word is E5.2. A phase such as P5 names every row whose ID starts with "T5.". Each ticket is kept once. Every prerequisite inside the group comes before the tickets that need it, otherwise the order is phase then ticket number.
      Raises SETicketGroupEmpty when refs holds no non-blank reference. Raises SETicketGroupReferenceUnknown when a reference is malformed or names no ticket, its cause naming every unknown reference.
    async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]
      members(refs) without the done tickets of DoneTickets.done(), the done ones listed in left_out. done defaults to DoneTickets(root, self.harness().git.development_branch). Raises as members, and SETicketConfigRefused or SETicketModuleOff from harness().

Used: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None) with async done() -> Set[str] (merged on the development branch or push approved).

### <a id="k10"></a>K10: Tests of TicketCheckout and MergeableMerge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/group/checkout/test_checkout.py`
- `tests/module/ticket/group/merge/test_merge.py`

**Done when:** `uv run pytest tests/module/ticket/group/checkout tests/module/ticket/group/merge -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.group...` and `hscaffold.model.extension.pack.merge...` the interface pins, and `uv run ruff check` on both files passes.

**Brief:**

Write the tests of the two parts of D52 that let tickets sharing only mergeable files run at once. `TicketCheckout` is the worktree and branch of its own that such a ticket runs in. `MergeableMerge` is how a mergeable file merges: a list keeps the lines of both sides, those of the development branch first, and a generated file takes the development branch's version. Specifications: docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52, Choice), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: the rows on `pyproject.toml` at the same place, a changed or removed line, and `uv.lock`), docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md (BR-F5-05). This covers the merge part of acceptance criterion 2 of docs/tickets/T5.11/TICKET.md: once both are merged, the manifest holds the lines of both. `test_checkout.py` has one `TestTicketCheckout` class. In a real repository in `tmp_path / "project"` on `develop` (reuse `git` and `worktrees` of `tests/module/ticket/run/helpers.py`), it covers: `create()` adds a worktree at `path()` beside the checkout on branch `feature/<ID>`, from `origin/develop` when there is a remote, else `develop`; it copies `docs/tickets/<ID>/` and `harness.yaml` when untracked; a second `create()` changes nothing and returns the same path; an existing branch is reused; the main checkout's HEAD, index and status are unchanged; a Git failure raises `SETicketGroupCheckoutFailed`. `test_merge.py` has one `TestMergeableMerge` class. It covers, parametrized: lines added by both at the same place give the development lines first, then the ticket's; lines added at different places both stay; a line both added is kept once; a line added at the end; a removed or changed base line raises `SETicketGroupMergeConflict`; a generated file returns the development text unchanged. Coroutines run through `asyncio.run` only. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.group.checkout.checkout (src/hscaffold/module/ticket/group/checkout/checkout.py):
  class TicketCheckout
    FOLDER_SUFFIX: ClassVar[str] = "-tickets"
    BRANCH: ClassVar[str] = "feature/{ticket}"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    def __init__(self, root: Path, ticket_id: str, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    def path(self) -> Path
      &lt;root.parent>/&lt;root.name>-tickets/&lt;ticket_id>, root resolved.
    def branch(self) -> str
      feature/&lt;ticket_id>.
    async def create(self) -> Path
      Idempotent. When path() is already a worktree Git registers, it is returned unchanged. Otherwise runs `git worktree add -b <branch> <path> <base>`, where base is origin/&lt;development_branch> when it exists, else &lt;development_branch>. When the branch already exists, runs `git worktree add <path> <branch>` instead. Then copies &lt;root>/docs/tickets/&lt;ID>/ into the worktree when the worktree lacks it, and &lt;root>/harness.yaml when the worktree lacks it. Never commits, and never moves the main checkout's HEAD or index.
      Raises SETicketGroupCheckoutFailed (from the SEGitError) when Git fails.

Module hscaffold.module.ticket.group.merge.merge (src/hscaffold/module/ticket/group/merge/merge.py):
  class MergeableMerge
    def __init__(self, logger: Optional[Logger] = None) -> None
    def merge(self, file: MergeableFile, base: str, development: str, ticket: str) -> str
      MergeKind.GENERATED: returns development unchanged. The caller runs file.command afterwards.
      MergeKind.LIST: the texts are compared line by line (str.splitlines(keepends=True), difflib.SequenceMatcher against base). When the ticket or development removed or changed a line of base, raises SETicketGroupMergeConflict naming file.pattern. Otherwise returns development, with each block of lines the ticket inserted before base line i placed just before that base line in development, or at the end when i is len(base). The lines development added at the same place therefore come first. A ticket line that development already added at that place is kept once.

Exceptions: hscaffold.module.ticket.group.exception: SETicketGroupError(SETicketError), SETicketGroupCheckoutFailed, SETicketGroupEmpty, SETicketGroupMergeConflict, SETicketGroupReferenceUnknown, each Error(cause: str, action: str).
Models used: hscaffold.model.extension.pack.merge.file.file.MergeableFile(pattern: str, kind: MergeKind, command: Optional[str] = None); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED = "generated", LIST = "list"). GitProcess is hscaffold.core.git.process.process.GitProcess.

### <a id="k11"></a>K11: Tests of group planning and group approval

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/group/planning/helpers.py`
- `tests/module/ticket/group/planning/test_planning.py`
- `tests/module/ticket/group/approval/test_approval.py`

**Done when:** `uv run pytest tests/module/ticket/group/planning tests/module/ticket/group/approval -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.group...` the interface pins, and `uv run ruff check` on its three files passes.

**Brief:**

Write the tests of `hscaffold ticket plan <refs>` and `hscaffold ticket approve <refs>` at the module level. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: steps 2 to 4, error flow 2, alternative flow 4, Non-functional notes on batches within `orchestrator.max-agents`), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). Acceptance criteria 5, 6 and 8 of docs/tickets/T5.11/TICKET.md: a done ticket is skipped; running again writes no plan twice; only plans that pass their check are approved, after the person confirms. Write this folder's builders in `tests/module/ticket/group/planning/helpers.py`, which `test_approval.py` imports by its full path. They are: a sample roadmap writer (one phase page per phase under `docs/specs/00-vision/roadmap/phases/`, in the format `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` reads: H1 `# 🛣️ P<n>: <title>`, an epic table of 6 cells with the tickets cell fifth, sprint headings `### <a id="s1"></a>S1 ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{"tickets": {"T1.01": {"deps": []}}}`); a Git repository on `develop` with `harness.yaml` (`a_config` and `git` of `tests/module/ticket/run/helpers.py`); a merge as an empty commit `<ID>: merged` on `develop`; and a plan (`write_approved_plan` of the same file). Import nothing from `tests/module/ticket/group/helpers.py`: another task writes it in the same wave. For a plan to be written, reuse the stand-in planner the T5.06 tests use (read `tests/module/ticket/plan/helpers.py` and the planning tests near it) and pass it as `adapter`. Give answers to the console through its input stream, as the existing console tests do. `test_planning.py` has one `TestTicketGroupPlanning` class. It covers: three tickets with no plan are planned (`planned`) and each announced as `plan being written`; a ticket with a plan is kept, its PLAN.md byte for byte unchanged; a done ticket is in `left_out` and gets no plan; a second call plans nothing; one ticket ID goes to `TicketPlanning.plan` unchanged; an unknown reference raises `SETicketGroupReferenceUnknown` and writes no file. `test_approval.py` has one `TestTicketGroupApproval` class. It covers: the passing awaiting plans are approved only after a `yes`; `no` or the end of input approves nothing; a plan whose view is stale, or whose brief links a missing file, is in `refused` with its problem, is not approved, and the exit code is FAILURE; an approved plan is `kept`; a done ticket is left out; `problem()` for each case. Coroutines run through `asyncio.run` only. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.group.planning.planning (src/hscaffold/module/ticket/group/planning/planning.py):
  class TicketGroupPlanning(TicketFlow)
    BEING_WRITTEN_LINE: ClassVar[str] = "{ticket}: plan being written"
    KEPT_LINE: ClassVar[str] = "{ticket}: has a plan, kept as it is"
    LEFT_OUT_LINE: ClassVar[str] = "{ticket}: done, left out"
    FAILED_LINE: ClassVar[str] = "{ticket}: no plan written. {cause}"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None
    attributes set by plan(): planned: List[str], kept: List[str], left_out: List[str], failed: List[str]
    async def plan(self, refs: Sequence[str]) -> ExitCode
      When TicketGroup.is_single(refs) holds, returns await TicketPlanning(root, console, adapter).plan(&lt;the ID>) unchanged, and its errors propagate.
      Otherwise: config = self.harness(); rows = await group.resolve(refs), whose errors propagate before any file is written; the left_out of the group is printed with LEFT_OUT_LINE. A ticket whose PLAN.md exists is kept (KEPT_LINE). The others are planned with TicketPlanning(root, console, adapter).plan(id), at most config.orchestrator.max_agents at once (asyncio.gather per batch), each announced first with BEING_WRITTEN_LINE. An SEError of one ticket is printed with FAILED_LINE, the ticket goes in failed, and the others go on. Returns ExitCode.SUCCESS when none failed, else ExitCode.FAILURE.

Module hscaffold.module.ticket.group.approval.approval (src/hscaffold/module/ticket/group/approval/approval.py):
  class TicketGroupApproval(TicketFlow)
    QUESTION: ClassVar[str] = "Approve the plans of {tickets}? Answer yes to approve."
    YES: ClassVar[Tuple[str, ...]] = ("y", "yes")
    NO_PLAN_PROBLEM: ClassVar[str] = "it has no plan"
    STALE_PROBLEM: ClassVar[str] = "its view is not that of its json block"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None
    attributes set by approve(): approved: List[str], refused: Dict[str, str], kept: List[str], left_out: List[str]
    def problem(self, ticket_id: str) -> Optional[str]
      None when the plan passes its check. The check fails with NO_PLAN_PROBLEM without a PLAN.md, with the cause of SETicketPlanUnreadable when tasks() or waves() fails, with STALE_PROBLEM when current() is False, and with a sentence naming the paths when TicketRunGate(root, console).missing_paths(ticket_id, tasks) is not empty.
    async def approve(self, refs: Sequence[str]) -> ExitCode
      Resolves the group with TicketGroup.resolve (done tickets left out). An approved plan is kept. A plan with a problem goes in refused[id], is printed, and is never approved. The passing awaiting plans are asked about once with console.read(QUESTION) and approved with TicketPlanFile.approve() only on an answer in YES (case-insensitive). Any other answer, or the end of input, approves nothing. Returns ExitCode.FAILURE when any plan is refused, else ExitCode.SUCCESS.

Used: hscaffold.module.ticket.group.group.TicketGroup(root, console=None, roadmap=None, done=None, logger=None) with is_single(refs) -> bool, members(refs), async resolve(refs) -> List[RoadmapTicketRow], left_out: List[str]; hscaffold.module.ticket.plan.planning.TicketPlanning(root, console=None, adapter=None, logger=None).plan(ticket_id) -> ExitCode; hscaffold.module.ticket.plan.document.document.TicketPlanFile.approve(self) -> None (writes APPROVED in place of the status line); hscaffold.module.ticket.run.gate.gate.TicketRunGate.missing_paths(ticket_id, tasks) -> List[str]; hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown (USAGE).

### <a id="k12"></a>K12: Tests of the group run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/group/run/helpers.py`
- `tests/module/ticket/group/run/test_run.py`
- `tests/module/ticket/group/run/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/ticket/group/run -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.group...` and `hscaffold.module.ticket.start...` the interface pins, and `uv run ruff check tests/module/ticket/group/run` passes.

**Brief:**

Write the acceptance tests of `hscaffold ticket run <refs>` at the module level: the group run applies the start rule, starts every ticket it allows, starts a held ticket once what held it is released, and never starts one twice. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: step 6, error flows 3 to 5), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03: a ticket that stops does not stop the others), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09), docs/specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md (D33), docs/specs/05-non-functional/performance.md (NFR-PERF-07). Acceptance criteria 1 to 7 of docs/tickets/T5.11/TICKET.md: (1) a group of five tickets, two on the same source file, never has the two running together, checked on `timeline`; (2) two tickets sharing only `pyproject.toml` both start, the second in a worktree on `feature/<ID>` (the commit and pull request are T5.10's, out of scope); (3) a third ticket sharing a source file with one of them is held; (4) a ticket whose prerequisite is not done is held with the prerequisite named, then starts on a second run once it has been merged (an empty commit `<ID>: merged` on `develop`); (5) a done ticket is in `left_out`; (6) a second run starts nothing twice, since a complete run is left out as in review; (7) an unknown reference raises `SETicketGroupReferenceUnknown` from `initialize` and starts nothing. Also cover: a ticket whose run fails is in `stopped`, the others go on and the exit code is FAILURE; one ticket ID runs through `TicketRunFactory` as before. `helpers.py` holds this folder's builders: a sample roadmap writer (one phase page per phase under `docs/specs/00-vision/roadmap/phases/`, in the format `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` reads: H1 `# 🛣️ P<n>: <title>`, an epic table of 6 cells with the tickets cell fifth, sprint headings `### <a id="s1"></a>S1 ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{"tickets": {"T1.01": {"deps": []}}}`), a Git repository on `develop` with `harness.yaml` (`a_config` and `git` of `tests/module/ticket/run/helpers.py`), a merge as an empty commit, and plans (`write_approved_plan` of the same file). Import nothing from `tests/module/ticket/group/helpers.py`: another task writes it in the same wave. Use the stand-in worker of T5.07's tests (`tests/module/ticket/run/stand_in_worker.py`, `helpers.py` and how `tests/command/ticket/test_run.py` builds its adapter) for the agents, and `a_limit`. Each test file has one class: `TestTicketGroupRun` and `TestTicketGroupRunFactory` (`create()` returns a `TicketGroupRun` with the arguments given). Coroutines run through `asyncio.run` only. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.group.run.run (src/hscaffold/module/ticket/group/run/run.py):
  class TicketGroupRun(AsyncRunnable)  # AsyncRunnable of hscaffold.core.runnable.asynchronous; execute() runs initialize, run and close
    POLL_INTERVAL_S: ClassVar[float] = 5.0
    START_LINE: ClassVar[str] = "{ticket}: started in its {place}"
    HELD_LINE: ClassVar[str] = "{ticket}: held. {reasons}"
    LEFT_OUT_LINE: ClassVar[str] = "{ticket}: {state}, left out"
    STOPPED_LINE: ClassVar[str] = "{ticket}: stopped. {cause}"
    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None
    attributes: exit_code: ExitCode (FAILURE until run() ends with no ticket stopped); started: List[str] (in start order); places: Dict[str, StartPlace]; timeline: List[Tuple[str, str]] (("start" or "end", ticket ID), in the order they happened); held: Dict[str, List[str]] (the reasons of each ticket still held at the end); left_out: List[str] (done tickets, then tickets judged DONE or REVIEW); stopped: List[str] (tickets whose run raised or did not end with SUCCESS)
    async def initialize(self) -> None
      When TicketGroup.is_single(refs) holds, builds TicketRunFactory(root, id, console, adapter, limit=limit).create() for run(). Otherwise loads the configuration, resolves the group (TicketGroup.resolve: its errors, such as SETicketGroupReferenceUnknown, propagate before anything starts), and builds StartRule(root, config, limit) when rule is None. One LimitGate (limit, or LimitGate(MachineMeter(), config.orchestrator)) is shared by every ticket run.
    async def run(self) -> None
      Single ticket: await the TicketRun's execute() and copy its exit_code. Group: loop. Judge each pending ticket in group order with await rule.judge(row, group ids, set of running ids), adding each started ticket to running before judging the next. READY starts the ticket at once as an asyncio task: CHECKOUT in root, WORKTREE in await TicketCheckout(root, id, config.git.development_branch).create(). Either way it runs TicketRunFactory(&lt;that root>, id, console, adapter, limit=&lt;shared gate>).create().execute(), with START_LINE and a ("start", id) timeline entry. HELD records the reasons in held. DONE and REVIEW go to left_out with LEFT_OUT_LINE. When nothing runs: if a ticket is held only by StartRule.LIMIT_REASON, sleep POLL_INTERVAL_S and judge again; otherwise print HELD_LINE for each held ticket and stop. Otherwise wait for the first run to end (asyncio.wait FIRST_COMPLETED), add ("end", id), and record a run that raised or did not end with SUCCESS in stopped with STOPPED_LINE; the others go on. Then judge again. exit_code is SUCCESS when no ticket stopped, else FAILURE. Held tickets are reported but do not fail the run.
    async def close(self) -> None
      Cancels and awaits every run still going. Safe after a failed or partial initialize.

Module hscaffold.module.ticket.group.run.factory.factory (src/hscaffold/module/ticket/group/run/factory/factory.py):
  class TicketGroupRunFactory(RunnableFactory[TicketGroupRun])  # RunnableFactory of hscaffold.core.runnable.factory.factory
    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> TicketGroupRun

Used, pinned by their own tasks: hscaffold.module.ticket.group.group.TicketGroup (is_single, members, async resolve, left_out); hscaffold.module.ticket.start.rule.rule.StartRule(root, config, limit=None, done=None, mergeable=None, record=None, logger=None) with async judge(row, group, running) -> StartVerdict and LIMIT_REASON; hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, ticket_id, development_branch).create() -> Path; hscaffold.model.module.ticket.start.enums.StartPlace (CHECKOUT, WORKTREE) and StartState (DONE, HELD, READY, REVIEW); hscaffold.module.ticket.run.factory.factory.TicketRunFactory(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None).create() -> TicketRun (exit_code attribute); hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown.

### <a id="k13"></a>K13: Command tests of ticket plan, approve and run with references

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/command/ticket/helpers.py`
- `tests/command/ticket/test_group.py`

**Done when:** `uv run pytest tests/command/ticket/test_group.py -n 2 --collect-only -q` collects (the CLI is reached through `invoke`), the new tests fail only because `approve` and the references are not wired yet, and `uv run ruff check tests/command/ticket/test_group.py tests/command/ticket/helpers.py` passes.

**Brief:**

Write the command-line tests of `hscaffold ticket plan|approve|run <refs>`. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, Trigger and Commands: `hscaffold ticket plan|approve|run <refs>` with several references separated by spaces), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03). Acceptance criteria 6, 7 and 8 of docs/tickets/T5.11/TICKET.md at the command line. Read `tests/command/ticket/conftest.py`, `test_ticket.py` and `test_run.py` and reuse their `invoke` and `project` fixtures. Do not change them, nor `tests/command/test_hscaffold.py`, which another ticket holds. Write this test's builders in `tests/command/ticket/helpers.py`: a sample roadmap writer (one phase page per phase under `docs/specs/00-vision/roadmap/phases/`, in the format `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` reads: H1 `# 🛣️ P<n>: <title>`, an epic table of 6 cells with the tickets cell fifth, sprint headings `### <a id="s1"></a>S1 ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{"tickets": {"T1.01": {"deps": []}}}`), a merge as an empty commit `<ID>: merged` on `develop`, and plans (`write_approved_plan` and `git` of `tests/module/ticket/run/helpers.py`). Import nothing from `tests/module/ticket/group/helpers.py`: another task writes it in the same wave. Write one `TestTicketGroupCommand` class. It covers: `ticket --help` lists `approve`; `ticket plan T1.01 T1.02` with plans already present exits 0 and writes nothing; `ticket plan E9.9` and `ticket run P9` exit 2, name the reference and create no file and no worktree; `ticket approve <refs>` with input `yes` approves the passing awaiting plans and exits 0, with input `no` approves none, and with a stale plan exits 1 and names it; `ticket run <two refs>` with a done ticket leaves it out; one ticket ID for `ticket run` keeps its earlier behaviour. Use no mock. The interface is pinned below.

Interface (the tests and the code meet on it): hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand):
  NAME, HELP, OPEN_HELP, PLAN_HELP, RUN_HELP, ID_HELP kept; added APPROVE_HELP: ClassVar[str] and REFS_HELP: ClassVar[str] = "References of the group: tickets, epics or phases, such as T2.04 E2.1 P2."
  def register(self, app: typer.Typer) -> None: the ticket group holds open, plan, approve and run.
  def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)]) -> None: unchanged.
  def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs)); self._leave(ctx, code)
  def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupApproval(self._roots().project).approve(refs)); self._leave(ctx, code)
  def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)]) -> None: run = TicketGroupRunFactory(self._roots().project, refs).create(); asyncio.run(run.execute()); self._leave(ctx, run.exit_code)
  callback() still returns self.plan_ticket.
CLI: `hscaffold ticket plan|approve|run REFS...`. One ticket ID for plan or run behaves as before T5.11. An unknown reference exits 2 (SETicketGroupReferenceUnknown, ExitCode.USAGE), names the reference, and writes and starts nothing. A plan that fails its check exits 1 for approve (ExitCode.FAILURE).
Modules called: hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning(root).plan(refs) -> ExitCode; hscaffold.module.ticket.group.approval.approval.TicketGroupApproval(root).approve(refs) -> ExitCode (asks once through the console; only y or yes approves); hscaffold.module.ticket.group.run.factory.factory.TicketGroupRunFactory(root, refs).create() -> TicketGroupRun (exit_code).

### <a id="k14"></a>K14: MergeableFile model, MergeKind enum and their exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K16](#k16), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/pack/merge/__init__.py`
- `src/hscaffold/model/extension/pack/merge/enums.py`
- `src/hscaffold/model/extension/pack/merge/file/__init__.py`
- `src/hscaffold/model/extension/pack/merge/file/file.py`
- `src/hscaffold/model/extension/pack/merge/file/exception/__init__.py`
- `src/hscaffold/model/extension/pack/merge/file/exception/mergeable_file_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/pack/merge -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/model/extension/pack/merge` and `uv run ruff check src/hscaffold/model/extension/pack/merge` are clean.

**Brief:**

Create the engine's model of a mergeable file, which the language packs import. Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01, `MergeableFile`: name pattern, kind `list` or `generated`, the command that writes a generated one again; Proposed), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/03-technical/repository-layout.md (models in `model/<layer>/<folder>/<entity>/`). Follow AGENT.md: Pydantic models (D37) that import only `hscaffold.model` and `hscaffold.core.exception`, never log, and use no `@classmethod`; every field has a `Field(description=...)` and its `validate_<field>` with `mode="before"`, each raising its own exception as `Exc("Invalid <field>: {value!r}.", "Must be ...")`; use `extra="forbid"`, `frozen=True` and `validate_default=True`; reject a `bool`; enums are `@unique` with members listed under `Attributes:`; exceptions are grouped in `mergeable_file_exceptions.py`, base first, and re-exported by a sorted `__all__`; Google docstrings in British English. Make the tests of task K01 pass as written. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.merge.enums (src/hscaffold/model/extension/pack/merge/enums.py):
  @unique class MergeKind(StrEnum): GENERATED = "generated"; LIST = "list"

Module hscaffold.model.extension.pack.merge.file.file (src/hscaffold/model/extension/pack/merge/file/file.py):
  class MergeableFile(BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
    pattern: str = Field(description="The name pattern, matched with PurePosixPath.match, as pyproject.toml or .graphify/*.")
    kind: MergeKind = Field(description="How the file merges: list or generated.")
    command: Optional[str] = Field(default=None, description="The toolchain command, as install, that writes a generated file again.")
    @field_validator("pattern", mode="before") validate_pattern: a string, stripped, not empty, else SEMergeableFilePatternInvalid is NOT used: raises SEMergeableFileInvalidPattern
    @field_validator("kind", mode="before") validate_kind: a MergeKind or one of its values (a bool is refused), else SEMergeableFileInvalidKind
    @field_validator("command", mode="before") validate_command: None stays None; else a string, stripped, not empty, else SEMergeableFileInvalidCommand
    @model_validator(mode="after"): kind LIST with a command raises SEMergeableFileListWithCommand

Package hscaffold.model.extension.pack.merge.file.exception (__init__.py re-exports in a sorted __all__), file mergeable_file_exceptions.py:
  class SEInvalidMergeableFileException(SEInvalidModelException)  # from hscaffold.core.exception
  class SEMergeableFileInvalidCommand(SEInvalidMergeableFileException)
  class SEMergeableFileInvalidKind(SEInvalidMergeableFileException)
  class SEMergeableFileInvalidPattern(SEInvalidMergeableFileException)
  class SEMergeableFileListWithCommand(SEInvalidMergeableFileException)
  Each is raised as Exc(cause: str, action: str), as "Invalid pattern: {value!r}.", "Must be ...".

### <a id="k15"></a>K15: StartVerdict model, start enums and their exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K28](#k28), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/start/__init__.py`
- `src/hscaffold/model/module/ticket/start/enums.py`
- `src/hscaffold/model/module/ticket/start/verdict/__init__.py`
- `src/hscaffold/model/module/ticket/start/verdict/verdict.py`
- `src/hscaffold/model/module/ticket/start/verdict/exception/__init__.py`
- `src/hscaffold/model/module/ticket/start/verdict/exception/start_verdict_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/start -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/model/module/ticket/start` and `uv run ruff check src/hscaffold/model/module/ticket/start` are clean.

**Brief:**

Create the model of the verdict of the start rule for one ticket. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: a ticket sharing only mergeable files starts in its own worktree), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: a held ticket is reported with what holds it), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01), docs/specs/03-technical/repository-layout.md. Follow AGENT.md, Pydantic models and Exceptions, as for every model of `src/hscaffold/model/`: `mode="before"` validators each raising their own exception, `None` becoming the default, a `bool` refused, strings stripped, cross-field rules in `@model_validator(mode="after")`, `extra="forbid"`, `frozen=True`, `validate_default=True`, `@unique` enums sorted by name in `enums.py`, grouped exceptions re-exported by a sorted `__all__`, and no logging. Make the tests of task K02 pass as written. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.start.enums (src/hscaffold/model/module/ticket/start/enums.py):
  @unique class StartPlace(StrEnum): CHECKOUT = "checkout"; WORKTREE = "worktree"
  @unique class StartState(StrEnum): DONE = "done"; HELD = "held"; READY = "ready"; REVIEW = "review"

Module hscaffold.model.module.ticket.start.verdict.verdict (src/hscaffold/model/module/ticket/start/verdict/verdict.py):
  class StartVerdict(BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    ticket: str = Field(description="The ticket judged, as T5.11.")
    state: StartState = Field(description="Whether the ticket is done, in review, held or ready.")
    place: StartPlace = Field(default=StartPlace.CHECKOUT, description="Where a ready ticket starts.")
    reasons: List[str] = Field(default=[], description="Why a held ticket is held, one sentence each.")
    validate_ticket (mode="before"): a string, stripped, matching ID_PATTERN, else SEStartVerdictInvalidTicket
    validate_state (mode="before"): a StartState or one of its values (a bool is refused), else SEStartVerdictInvalidState
    validate_place (mode="before"): None becomes StartPlace.CHECKOUT; a StartPlace or one of its values, else SEStartVerdictInvalidPlace
    validate_reasons (mode="before"): None becomes []; a list of strings, each stripped and not empty, else SEStartVerdictInvalidReasons
    @model_validator(mode="after"): state HELD with no reason raises SEStartVerdictReasonMissing; place WORKTREE with a state other than READY raises SEStartVerdictPlaceMismatch

Package hscaffold.model.module.ticket.start.verdict.exception (__init__.py re-exports in a sorted __all__), file start_verdict_exceptions.py:
  class SEInvalidStartVerdictException(SEInvalidModelException)  # from hscaffold.core.exception
  class SEStartVerdictInvalidPlace(SEInvalidStartVerdictException)
  class SEStartVerdictInvalidReasons(SEInvalidStartVerdictException)
  class SEStartVerdictInvalidState(SEInvalidStartVerdictException)
  class SEStartVerdictInvalidTicket(SEInvalidStartVerdictException)
  class SEStartVerdictPlaceMismatch(SEInvalidStartVerdictException)
  class SEStartVerdictReasonMissing(SEInvalidStartVerdictException)
  Each is raised as Exc(cause: str, action: str).

### <a id="k17"></a>K17: Roadmap.rows(): every ticket row with its prerequisites

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K21](#k21), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/roadmap/roadmap.py`

**Done when:** `uv run pytest tests/module/ticket/opening -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/opening/roadmap/roadmap.py` and `uv run ruff check` on it are clean.

**Brief:**

Add `rows()` to `Roadmap`, so that a group reads the roadmap's ticket graph once from its files. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, step 2), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Read the ticket graph once, through a private helper that `_prerequisites` can share; keep `ids()` and `find()` and their behaviour unchanged. Sort by phase number then ticket number, as integers. Follow AGENT.md: banners, sync before async, a Google docstring with `Returns:` and `Raises:`, lazy logging at DEBUG for steps and INFO for the result, and ERROR just before each raise. Make the tests of task K04 pass, and keep `tests/module/ticket/opening` passing. The interface is pinned below.

Interface (the tests and the code meet on it): hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap gains:
  def rows(self) -> List[RoadmapTicketRow]
    Every ticket row of every phase page, each with its prerequisites from gantt/ticket-graph.json, the graph read once, sorted by phase number then ticket number (T2.10 after T2.09, T10.01 after T9.01).
    Raises SETicketRoadmapUnreadable (hscaffold.module.ticket.exception) when the phases folder holds no page, a page or the graph cannot be read, or the graph holds no valid entry for a row.
  ids() and find() are unchanged. RoadmapTicketRow is hscaffold.model.module.ticket.row.row.RoadmapTicketRow (id, title, phase_title, phase_page, sprint, epic: Optional[str] as "E5.2 Tickets", delivers, where, done_when, prerequisites: List[str]).

### <a id="k18"></a>K18: TicketPlanFile.approve()

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K24](#k24), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/document/document.py`

**Done when:** `uv run pytest tests/module/ticket/plan -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/plan/document/document.py` and `uv run ruff check` on it are clean.

**Brief:**

Add `approve()` to `TicketPlanFile`. `hscaffold ticket approve <refs>` writes the approval through it once the person confirms. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, step 4: every plan awaiting approval that passes its check is approved, and the person confirms), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Write it beside `void()` with the same shape: replace the status line by `APPROVED` and change nothing else. Use a docstring whose `Notes:` say only the person's confirmation leads to it, and log at INFO. Make the tests of task K05 pass, and keep `tests/module/ticket/plan` passing. The interface is pinned below.

Interface (the tests and the code meet on it): hscaffold.module.ticket.plan.document.document.TicketPlanFile gains:
  def approve(self) -> None
    Writes TicketPlanFile.APPROVED in place of the first (status) line and changes nothing else, as void() does with AWAITING. Logs at INFO. Afterwards approved() is True, and current() and digest() are unchanged.

### <a id="k19"></a>K19: DoneTickets and TicketRunRecord of the start rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K21](#k21), [K20](#k20), [K22](#k22), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/__init__.py`
- `src/hscaffold/module/ticket/start/rule/__init__.py`
- `src/hscaffold/module/ticket/start/rule/done/__init__.py`
- `src/hscaffold/module/ticket/start/rule/done/done.py`
- `src/hscaffold/module/ticket/start/rule/record/__init__.py`
- `src/hscaffold/module/ticket/start/rule/record/record.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/done tests/module/ticket/start/rule/record -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/start` and `uv run ruff check src/hscaffold/module/ticket/start` are clean.

**Brief:**

Create the package of the start rule with its two readers. `DoneTickets` is the one definition of done: merged on the development branch, or finished with its push approved. `TicketRunRecord` reads from the run journal whether a ticket's run started or is complete. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: done is defined once; a finished ticket with its pull request open is done; a live run counts as running), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01), docs/specs/03-technical/repository-layout.md (layers D54: a module uses engine, extension, core and model, and may use another module). Every Git call goes through `GitProcess` as a list of arguments, never a shell. The run journal sits where `TicketRun.initialize` (`src/hscaffold/module/ticket/run/run.py`) puts it. Follow AGENT.md: one class per file, banners, sync methods before async ones, the logger as the last constructor argument stored as `self.logger`, lazy logging at each level that applies, WARNING on each recovered failure, and `error` for a caught exception. Make the tests of task K06 pass. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.done.done (src/hscaffold/module/ticket/start/rule/done/done.py):
  class DoneTickets
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    FINISHED_PUSH: ClassVar[str] = "APPROVED"
    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    def finished(self) -> Set[str]
      The IDs of the folders of &lt;root>/docs/tickets/ whose PLAN.md push line reads APPROVED (TicketPlanFile(folder).push() == FINISHED_PUSH). An unreadable plan is skipped with a WARNING. Empty when there is no tickets folder.
    async def merged(self) -> Set[str]
      BranchTicket().done(subjects) (hscaffold.module.board.branch.ticket.ticket) of `git log --format=%s <ref>` run in root. ref is origin/&lt;development_branch> when `git rev-parse --verify --quiet origin/<development_branch>` succeeds, else &lt;development_branch> when it exists, else no ref and an empty set (WARNING). A Git failure (SEGitError of hscaffold.core.git.exception) gives an empty set with a WARNING.
    async def done(self) -> Set[str]
      merged() | finished(): the one definition of done of BR-F5-08.
  GitProcess is hscaffold.core.git.process.process.GitProcess (async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]).

Module hscaffold.module.ticket.start.rule.record.record (src/hscaffold/module/ticket/start/rule/record/record.py):
  class TicketRunRecord
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    async def started(self, ticket_id: str) -> bool
      True when the ticket's run journal exists: JournalRecorder(state_root, ticket_id).exists(), where state_root = (await HandoffFile(root, ticket_id).folder()).parent.parent.parent, as TicketRun.initialize does. False, logged at DEBUG, when root is no Git checkout (SEGitError).
    async def complete(self, ticket_id: str) -> bool
      True when the journal exists, holds at least one task, and every task is JournalTaskState.INTEGRATED (hscaffold.model.engine.orchestrator.run.journal.enums). An unreadable journal (SEJournalUnreadable of hscaffold.engine.orchestrator.run.journal.exception) is logged at WARNING and gives False.

### <a id="k16"></a>K16: LanguagePack.mergeable_files() and the packs' mergeable files as data

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K14](#k14) | [K20](#k20), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/pack.py`
- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run pytest tests/contract/language/pack -n 2`, `uv run pytest tests/extension/pack -n 2`, `uv run pytest tests/core/config/app -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/pack/pack.py` and `uv run ruff check src/hscaffold/extension/pack/pack.py` are clean.

**Brief:**

Add the optional operation `mergeable_files()` (Proposed) to the language-pack interface. Declare the mergeable files of the Python and TypeScript packs, and those of every project, as data. Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: optional, empty by default; a new optional operation with a default keeps the interface version), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: Python `pyproject.toml`, `uv.lock`, `mkdocs.yml`; TypeScript `package.json`, `pnpm-lock.yaml`; a `README.md` and a file the engine generates, such as a code graph, in every project; a lock file is generated and written again by its command), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable). Do NOT change `src/hscaffold/extension/pack/python/python.py` or anything under `extension/pack/python/`, which ticket T7.01 holds, nor `typescript.py`: the packs declare their lists through their entries of the `pack` catalogue of `app.yaml`, as their hook sets and rules already do. In `pack.py`, add `mergeable_files()` after `tree_languages()`, not abstract and not in `OPERATIONS`, with a `Notes:` bullet saying it is optional. It reads `AppConfigFile().find("pack", self.describe().id, "mergeable-files")`, logs at DEBUG how many it read, and validates each entry with `MergeableFile.model_validate`. In `app.yaml`, add `mergeable-files` under `pack.python` and `pack.typescript`, and a new top-level section `mergeable-files` (kebab-case keys, D38). Make the tests of task K03 pass, and keep `tests/contract/language/pack`, `tests/extension/pack` and `tests/core/config/app` passing. The interface is pinned below.

Interface (the tests and the code meet on it): hscaffold.extension.pack.pack.LanguagePack gains one optional operation (not abstract, not in OPERATIONS, INTERFACE_VERSION stays "1"):
  def mergeable_files(self) -> List[MergeableFile]
    Reads AppConfigFile().find("pack", self.describe().id, "mergeable-files") (hscaffold.core.config.app.file.AppConfigFile). Each mapping of that list is validated with MergeableFile.model_validate, in file order. Returns [] when the key is missing or holds no list. A bad entry raises the MergeableFile model exception.

Models used (hscaffold.model.extension.pack.merge.file.file.MergeableFile with pattern: str, kind: MergeKind, command: Optional[str]; hscaffold.model.extension.pack.merge.enums.MergeKind with GENERATED = "generated", LIST = "list").

Data in src/hscaffold/conf/app.yaml:
  pack.python.mergeable-files: [{pattern: pyproject.toml, kind: list}, {pattern: uv.lock, kind: generated, command: install}, {pattern: mkdocs.yml, kind: list}]
  pack.typescript.mergeable-files: [{pattern: package.json, kind: list}, {pattern: pnpm-lock.yaml, kind: generated, command: install}]
  top-level section mergeable-files (every project, whatever its packs): [{pattern: README.md, kind: list}, {pattern: .graphify, kind: generated}, {pattern: .graphify/*, kind: generated}]

Contract (tests/contract/language/pack/contract.py):
  LanguagePackContract.check_mergeable_files(self, pack: LanguagePack) -> None: every item is a MergeableFile, two calls are equal, a list file names no command, and every command of a generated file is a command name of pack.commands(t) for every toolchain t of pack.describe().toolchains.

### <a id="k21"></a>K21: TicketGroup: resolve references into a group, and the group errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K17](#k17), [K19](#k19) | [K23](#k23), [K24](#k24), [K25](#k25), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/__init__.py`
- `src/hscaffold/module/ticket/group/group.py`
- `src/hscaffold/module/ticket/group/exception/__init__.py`
- `src/hscaffold/module/ticket/group/exception/ticket_group_errors.py`

**Done when:** `uv run pytest tests/module/ticket/group/test_group.py -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/group` and `uv run ruff check src/hscaffold/module/ticket/group` are clean.

**Brief:**

Create the group package: the resolver of references (a ticket, an epic, a phase, or several) into the tickets of a group, and the group's error family. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: step 2, alternative flow 1, error flow 1: an unknown reference is named and nothing starts), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: done tickets are left out), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/03-technical/repository-layout.md. Issue references of a project-management tool are not resolved here. Order the group with a topological sort on the prerequisites inside the group, breaking ties by phase then ticket number as integers. Follow AGENT.md: the error family in `ticket_group_errors.py`, base first, each with `EXIT_CODE` and an `Attributes:` docstring, re-exported by a sorted `__all__`; ERROR logged just before each raise; messages with one sentence per line, the first ending with `# noqa: E501`; `match`/`case` where a reference kind selects behaviour. Make the tests of task K09 pass. The interface is pinned below.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.group.exception (__init__.py re-exports in a sorted __all__), file ticket_group_errors.py, base class first then sorted:
  class SETicketGroupError(SETicketError)  # SETicketError of hscaffold.module.ticket.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SETicketGroupCheckoutFailed(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE
  class SETicketGroupEmpty(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE
  class SETicketGroupMergeConflict(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE
  class SETicketGroupReferenceUnknown(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE
  Each is raised as Error(cause: str, action: str), with .cause and .action.

Module hscaffold.module.ticket.group.group (src/hscaffold/module/ticket/group/group.py):
  class TicketGroup(TicketFlow)  # TicketFlow of hscaffold.module.ticket.flow
    TICKET_REFERENCE: ClassVar[str] = r"^T\d+\.\d{2}$"
    EPIC_REFERENCE: ClassVar[str] = r"^E\d+\.\d+$"
    PHASE_REFERENCE: ClassVar[str] = r"^P\d+$"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None
    attribute left_out: List[str]  # the done members the last resolve left out, in group order
    def is_single(self, refs: Sequence[str]) -> bool
      True when refs holds exactly one reference and it is a ticket ID.
    def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]
      Every ticket the references name, read from Roadmap(root).rows() once. A ticket ID names that ticket. An epic such as E5.2 names every row whose epic's first word is E5.2. A phase such as P5 names every row whose ID starts with "T5.". Each ticket is kept once. Every prerequisite inside the group comes before the tickets that need it, otherwise the order is phase then ticket number.
      Raises SETicketGroupEmpty when refs holds no non-blank reference. Raises SETicketGroupReferenceUnknown when a reference is malformed or names no ticket, its cause naming every unknown reference.
    async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]
      members(refs) without the done tickets of DoneTickets.done(), the done ones listed in left_out. done defaults to DoneTickets(root, self.harness().git.development_branch). Raises as members, and SETicketConfigRefused or SETicketModuleOff from harness().

Used: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None) with async done() -> Set[str] (merged on the development branch or push approved).

### <a id="k20"></a>K20: MergeableFileSet of the start rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K16](#k16), [K19](#k19) | [K22](#k22), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/mergeable/__init__.py`
- `src/hscaffold/module/ticket/start/rule/mergeable/set.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/mergeable -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/start/rule/mergeable` and `uv run ruff check` on it are clean.

**Brief:**

Create the set of mergeable files the start rule consults: the every-project entries of the `mergeable-files` section of `app.yaml` (a `README.md` and the code graph), then those each configured language pack declares through `mergeable_files()`. Specifications: docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: each pack declares its own; two kinds are mergeable in every project; a pack that declares none keeps the lock on its manifest), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01). The set reads the catalogue; it hard-codes no file name. Follow AGENT.md: one class, banners, the logger as the last constructor argument, DEBUG for each decision, a Google docstring with every section. Make the tests of task K07 pass. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.mergeable.set (src/hscaffold/module/ticket/start/rule/mergeable/set.py):
  class MergeableFileSet
    SECTION: ClassVar[str] = "mergeable-files"
    def __init__(self, packs: Sequence[LanguagePack], app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None
    def files(self) -> List[MergeableFile]
      The every-project entries of the top-level SECTION of app.yaml (AppConfigFile().find(SECTION), each validated with MergeableFile.model_validate) first, then each pack's mergeable_files() in pack order, each entry kept once.
    def match(self, path: str) -> Optional[MergeableFile]
      The first file of files() whose pattern matches PurePosixPath(p).match(pattern), where p is path with "\\" written "/" and any trailing "/" removed. None when none matches.
    def is_mergeable(self, path: str) -> bool
      match(path) is not None.

Used: hscaffold.extension.pack.pack.LanguagePack.mergeable_files(self) -> List[MergeableFile] (reads pack.&lt;id>.mergeable-files of app.yaml, [] when absent); hscaffold.model.extension.pack.merge.file.file.MergeableFile (pattern: str, kind: MergeKind, command: Optional[str]); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED, LIST); hscaffold.core.config.app.file.AppConfigFile.
Data in src/hscaffold/conf/app.yaml: pack.python.mergeable-files = pyproject.toml list, uv.lock generated by install, mkdocs.yml list; pack.typescript.mergeable-files = package.json list, pnpm-lock.yaml generated by install; top-level mergeable-files = README.md list, .graphify generated, .graphify/* generated.

### <a id="k23"></a>K23: TicketCheckout and MergeableMerge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10), [K14](#k14), [K21](#k21) | [K25](#k25), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/checkout/__init__.py`
- `src/hscaffold/module/ticket/group/checkout/checkout.py`
- `src/hscaffold/module/ticket/group/merge/__init__.py`
- `src/hscaffold/module/ticket/group/merge/merge.py`

**Done when:** `uv run pytest tests/module/ticket/group/checkout tests/module/ticket/group/merge -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/group` and `uv run ruff check src/hscaffold/module/ticket/group` are clean.

**Brief:**

Create the two parts of D52 that let tickets sharing only mergeable files run at once. `TicketCheckout` gives such a ticket its own worktree, beside the main checkout, on its own branch from the development branch, with its ticket folder copied in. `MergeableMerge` says how a mergeable file merges: a list keeps the lines both sides added, those of the development branch first, and any changed or removed line is a conflict; a generated file takes the development branch's version, then its command writes it again. Specifications: docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52, Choice and Consequences), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: its rows on `pyproject.toml` and `uv.lock`), docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md (BR-F5-05: each ticket keeps its own commit, made later by T5.10), docs/specs/03-technical/repository-layout.md. The worktree is never in the system's temporary folder, and nothing commits, merges or pushes. Every Git call goes through `GitProcess`. Follow AGENT.md: one class per file, banners, sync methods before async ones, `match`/`case` on `MergeKind`, ERROR just before each raise with the cause kept (`from error`), `encoding="utf-8"` on every opened file. Make the tests of task K10 pass. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.group.checkout.checkout (src/hscaffold/module/ticket/group/checkout/checkout.py):
  class TicketCheckout
    FOLDER_SUFFIX: ClassVar[str] = "-tickets"
    BRANCH: ClassVar[str] = "feature/{ticket}"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    def __init__(self, root: Path, ticket_id: str, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    def path(self) -> Path
      &lt;root.parent>/&lt;root.name>-tickets/&lt;ticket_id>, root resolved.
    def branch(self) -> str
      feature/&lt;ticket_id>.
    async def create(self) -> Path
      Idempotent. When path() is already a worktree Git registers, it is returned unchanged. Otherwise runs `git worktree add -b <branch> <path> <base>`, where base is origin/&lt;development_branch> when it exists, else &lt;development_branch>. When the branch already exists, runs `git worktree add <path> <branch>` instead. Then copies &lt;root>/docs/tickets/&lt;ID>/ into the worktree when the worktree lacks it, and &lt;root>/harness.yaml when the worktree lacks it. Never commits, and never moves the main checkout's HEAD or index.
      Raises SETicketGroupCheckoutFailed (from the SEGitError) when Git fails.

Module hscaffold.module.ticket.group.merge.merge (src/hscaffold/module/ticket/group/merge/merge.py):
  class MergeableMerge
    def __init__(self, logger: Optional[Logger] = None) -> None
    def merge(self, file: MergeableFile, base: str, development: str, ticket: str) -> str
      MergeKind.GENERATED: returns development unchanged. The caller runs file.command afterwards.
      MergeKind.LIST: the texts are compared line by line (str.splitlines(keepends=True), difflib.SequenceMatcher against base). When the ticket or development removed or changed a line of base, raises SETicketGroupMergeConflict naming file.pattern. Otherwise returns development, with each block of lines the ticket inserted before base line i placed just before that base line in development, or at the end when i is len(base). The lines development added at the same place therefore come first. A ticket line that development already added at that place is kept once.

Exceptions: hscaffold.module.ticket.group.exception: SETicketGroupError(SETicketError), SETicketGroupCheckoutFailed, SETicketGroupEmpty, SETicketGroupMergeConflict, SETicketGroupReferenceUnknown, each Error(cause: str, action: str).
Models used: hscaffold.model.extension.pack.merge.file.file.MergeableFile(pattern: str, kind: MergeKind, command: Optional[str] = None); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED = "generated", LIST = "list"). GitProcess is hscaffold.core.git.process.process.GitProcess.

### <a id="k24"></a>K24: TicketGroupPlanning and TicketGroupApproval

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K11](#k11), [K18](#k18), [K21](#k21) | [K26](#k26), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/planning/__init__.py`
- `src/hscaffold/module/ticket/group/planning/planning.py`
- `src/hscaffold/module/ticket/group/approval/__init__.py`
- `src/hscaffold/module/ticket/group/approval/approval.py`

**Done when:** `uv run pytest tests/module/ticket/group/planning tests/module/ticket/group/approval -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/group` and `uv run ruff check src/hscaffold/module/ticket/group` are clean.

**Brief:**

Create the flows of `hscaffold ticket plan <refs>` and `hscaffold ticket approve <refs>`. Plan every ticket of the group that has no plan, at once in batches, leaving out the done ones and keeping the plans already there. Then approve once, after the person confirms, every awaiting plan that passes its check. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: steps 2 to 4, alternative flow 4, error flow 2, Non-functional notes: batches within `orchestrator.max-agents`; AI involvement: no agent approves the group), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md (D33). Planning one ticket is T5.06's `TicketPlanning.plan`: call it, never copy it. A single ticket ID goes to it unchanged. Follow AGENT.md: banners, sync methods before async ones, print through the console only (never `print`), DEBUG for each decision and INFO for what was done, never the plan text in logs. Make the tests of task K11 pass. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.group.planning.planning (src/hscaffold/module/ticket/group/planning/planning.py):
  class TicketGroupPlanning(TicketFlow)
    BEING_WRITTEN_LINE: ClassVar[str] = "{ticket}: plan being written"
    KEPT_LINE: ClassVar[str] = "{ticket}: has a plan, kept as it is"
    LEFT_OUT_LINE: ClassVar[str] = "{ticket}: done, left out"
    FAILED_LINE: ClassVar[str] = "{ticket}: no plan written. {cause}"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None
    attributes set by plan(): planned: List[str], kept: List[str], left_out: List[str], failed: List[str]
    async def plan(self, refs: Sequence[str]) -> ExitCode
      When TicketGroup.is_single(refs) holds, returns await TicketPlanning(root, console, adapter).plan(&lt;the ID>) unchanged, and its errors propagate.
      Otherwise: config = self.harness(); rows = await group.resolve(refs), whose errors propagate before any file is written; the left_out of the group is printed with LEFT_OUT_LINE. A ticket whose PLAN.md exists is kept (KEPT_LINE). The others are planned with TicketPlanning(root, console, adapter).plan(id), at most config.orchestrator.max_agents at once (asyncio.gather per batch), each announced first with BEING_WRITTEN_LINE. An SEError of one ticket is printed with FAILED_LINE, the ticket goes in failed, and the others go on. Returns ExitCode.SUCCESS when none failed, else ExitCode.FAILURE.

Module hscaffold.module.ticket.group.approval.approval (src/hscaffold/module/ticket/group/approval/approval.py):
  class TicketGroupApproval(TicketFlow)
    QUESTION: ClassVar[str] = "Approve the plans of {tickets}? Answer yes to approve."
    YES: ClassVar[Tuple[str, ...]] = ("y", "yes")
    NO_PLAN_PROBLEM: ClassVar[str] = "it has no plan"
    STALE_PROBLEM: ClassVar[str] = "its view is not that of its json block"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None
    attributes set by approve(): approved: List[str], refused: Dict[str, str], kept: List[str], left_out: List[str]
    def problem(self, ticket_id: str) -> Optional[str]
      None when the plan passes its check. The check fails with NO_PLAN_PROBLEM without a PLAN.md, with the cause of SETicketPlanUnreadable when tasks() or waves() fails, with STALE_PROBLEM when current() is False, and with a sentence naming the paths when TicketRunGate(root, console).missing_paths(ticket_id, tasks) is not empty.
    async def approve(self, refs: Sequence[str]) -> ExitCode
      Resolves the group with TicketGroup.resolve (done tickets left out). An approved plan is kept. A plan with a problem goes in refused[id], is printed, and is never approved. The passing awaiting plans are asked about once with console.read(QUESTION) and approved with TicketPlanFile.approve() only on an answer in YES (case-insensitive). Any other answer, or the end of input, approves nothing. Returns ExitCode.FAILURE when any plan is refused, else ExitCode.SUCCESS.

Used: hscaffold.module.ticket.group.group.TicketGroup(root, console=None, roadmap=None, done=None, logger=None) with is_single(refs) -> bool, members(refs), async resolve(refs) -> List[RoadmapTicketRow], left_out: List[str]; hscaffold.module.ticket.plan.planning.TicketPlanning(root, console=None, adapter=None, logger=None).plan(ticket_id) -> ExitCode; hscaffold.module.ticket.plan.document.document.TicketPlanFile.approve(self) -> None (writes APPROVED in place of the status line); hscaffold.module.ticket.run.gate.gate.TicketRunGate.missing_paths(ticket_id, tasks) -> List[str]; hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown (USAGE).

### <a id="k28"></a>K28: READMEs of model/module/ticket and conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update two READMEs. In `src/hscaffold/model/module/ticket/`, add the `start/` models: `StartVerdict`, `StartState` and `StartPlace`. In `src/hscaffold/conf/`, add the `mergeable-files` entries of `app.yaml`: the top-level section for every project, and `pack.python.mergeable-files` and `pack.typescript.mergeable-files` for the packs. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: `mergeable_files()` and `MergeableFile`, Proposed). Follow the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md): the root README's shape, prose on how it works, a Mermaid diagram. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Write plain British English with no em dash. Do not touch the READMEs of `src/hscaffold/model/` or `src/hscaffold/extension/pack/`, which are containers.

### <a id="k22"></a>K22: StartRule: the start rule of one ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K15](#k15), [K19](#k19), [K20](#k20) | [K25](#k25), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/rule.py`

**Done when:** `uv run pytest tests/module/ticket/start -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/start` and `uv run ruff check src/hscaffold/module/ticket/start` are clean.

**Brief:**

Create the start rule of BR-F5-08 with the mergeable files of D52. A ticket starts only when every prerequisite is done, its plan is approved, no open ticket or live run holds its files or areas but mergeable ones, and the machine is under its limits. A ticket that shares only mergeable files starts in its own worktree. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: its Examples table), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md (REQ-T06-08), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md (D33), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09). The verified assignee (BR-F5-11, T5.23) and `--force` are not part of this rule. An area is a plan entry ending with `/`, which covers every path below it. Reuse `PlannerFacts.held` for the open tickets and `PackSet().packs(config)` for the configured packs; read each plan's files with `TicketPlanFile(...).tasks()`. Follow AGENT.md: one class, banners, sync methods before async ones, `match`/`case` on enums, DEBUG for each decision and INFO for the verdict, never the ticket text in logs. Make the tests of task K08 pass. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.rule (src/hscaffold/module/ticket/start/rule/rule.py):
  class StartRule
    PLAN_REASON: ClassVar[str] = "The plan of {ticket} is not approved."
    STARTED_REASON: ClassVar[str] = "The run of {ticket} has started before: resume it with hscaffold ticket run {ticket}."
    PREREQUISITE_REASON: ClassVar[str] = "Prerequisite {ticket} is not done."
    UNMERGED_REASON: ClassVar[str] = "Prerequisite {ticket} is finished but not merged, and shares {file}."
    FILE_REASON: ClassVar[str] = "{file} is held by {ticket}."
    LIMIT_REASON: ClassVar[str] = "The machine is over its limits."
    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None
      The defaults are LimitGate(MachineMeter(), config.orchestrator), DoneTickets(root, config.git.development_branch), MergeableFileSet(PackSet().packs(config)) (PackSet of hscaffold.module.setup.generation.pack.set) and TicketRunRecord(root).
    def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]
      Each (own path, held path) pair that overlaps: equal paths, or one ends with "/" and the other starts with it. Sorted, each pair once.
    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict
      group lists the IDs of the tickets of the group, and running the group tickets started by this process (row.id excluded). In order:
      1. row.id in await done.done() gives StartVerdict(state=DONE).
      2. await record.complete(row.id) gives state=REVIEW.
      3. The reasons are gathered. Plan missing or not approved (TicketPlanFile(&lt;root>/docs/tickets/&lt;id>).approved() is False): reasons = [PLAN_REASON] and no other check. Otherwise: STARTED_REASON when await record.started(row.id) and row.id not in running. PREREQUISITE_REASON for each prerequisite not in done(), sorted. UNMERGED_REASON for each prerequisite in done.finished() but not in await done.merged() whose plan files share a mergeable file with the ticket's own plan files. The holders are PlannerFacts(root, &lt;root>/docs/tickets).held(row.id), keeping a holder T when T is not in group, or T in running, or await record.started(T). For each kept holder, each pair of shared(own files, holder files) where either path is not mergeable gives FILE_REASON (file = own path, ticket = holder). LIMIT_REASON when limit.over_machine_limit().
      4. Any reason gives state=HELD with the reasons. Otherwise state=READY, with place=WORKTREE when a kept holder shares only pairs whose two paths are mergeable, else place=CHECKOUT.

Used, pinned by their own tasks:
  hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None): finished() -> Set[str]; async merged() -> Set[str]; async done() -> Set[str]
  hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root, logger=None): async started(ticket_id) -> bool; async complete(ticket_id) -> bool
  hscaffold.module.ticket.start.rule.mergeable.set.MergeableFileSet(packs, app=None, logger=None): files(); match(path); is_mergeable(path) -> bool
  hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict(ticket: str, state: StartState, place: StartPlace = CHECKOUT, reasons: List[str] = [])
  hscaffold.model.module.ticket.start.enums: StartPlace (CHECKOUT, WORKTREE), StartState (DONE, HELD, READY, REVIEW)
  hscaffold.module.ticket.plan.fact.fact.PlannerFacts(root, tickets).held(ticket_id) -> Dict[str, List[str]]
  hscaffold.engine.orchestrator.limit.gate.LimitGate.over_machine_limit() -> bool

### <a id="k25"></a>K25: TicketGroupRun and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K12](#k12), [K21](#k21), [K22](#k22), [K23](#k23) | [K26](#k26), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/run/__init__.py`
- `src/hscaffold/module/ticket/group/run/run.py`
- `src/hscaffold/module/ticket/group/run/factory/__init__.py`
- `src/hscaffold/module/ticket/group/run/factory/factory.py`

**Done when:** `uv run pytest tests/module/ticket/group/run -n 2`, `uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/group` and `uv run ruff check src/hscaffold/module/ticket/group` are clean.

**Brief:**

Create the runnable of `hscaffold ticket run <refs>`. It starts each approved ticket the start rule allows, in the main checkout or, when the ticket shares only mergeable files, in its own worktree. It starts each held ticket once what holds it is released, keeps going when one ticket stops, and never starts a ticket twice. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: step 6, alternative flows 2 and 4, error flows 3 to 5), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md (REQ-T06-08), docs/specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md (D33), docs/specs/05-non-functional/performance.md (NFR-PERF-07). Running one ticket is T5.07's `TicketRun`, built only through `TicketRunFactory`: never copy it. Its commit and pull request are T5.10's, out of scope. Follow AGENT.md, Lifecycle and factories: `TicketGroupRun` subclasses `AsyncRunnable` with only `initialize`, `run` and `close` and no arguments; results are read from its attributes; it is built only by `TicketGroupRunFactory(RunnableFactory[TicketGroupRun])`; `close` is safe after a failed `initialize`; `match`/`case` on `StartState` and `StartPlace`; a broad `except` only where one ticket's failure must be reported rather than end the group, logged at WARNING with `type(error).__name__`. Make the tests of task K12 pass. The interface is pinned below.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.group.run.run (src/hscaffold/module/ticket/group/run/run.py):
  class TicketGroupRun(AsyncRunnable)  # AsyncRunnable of hscaffold.core.runnable.asynchronous; execute() runs initialize, run and close
    POLL_INTERVAL_S: ClassVar[float] = 5.0
    START_LINE: ClassVar[str] = "{ticket}: started in its {place}"
    HELD_LINE: ClassVar[str] = "{ticket}: held. {reasons}"
    LEFT_OUT_LINE: ClassVar[str] = "{ticket}: {state}, left out"
    STOPPED_LINE: ClassVar[str] = "{ticket}: stopped. {cause}"
    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None
    attributes: exit_code: ExitCode (FAILURE until run() ends with no ticket stopped); started: List[str] (in start order); places: Dict[str, StartPlace]; timeline: List[Tuple[str, str]] (("start" or "end", ticket ID), in the order they happened); held: Dict[str, List[str]] (the reasons of each ticket still held at the end); left_out: List[str] (done tickets, then tickets judged DONE or REVIEW); stopped: List[str] (tickets whose run raised or did not end with SUCCESS)
    async def initialize(self) -> None
      When TicketGroup.is_single(refs) holds, builds TicketRunFactory(root, id, console, adapter, limit=limit).create() for run(). Otherwise loads the configuration, resolves the group (TicketGroup.resolve: its errors, such as SETicketGroupReferenceUnknown, propagate before anything starts), and builds StartRule(root, config, limit) when rule is None. One LimitGate (limit, or LimitGate(MachineMeter(), config.orchestrator)) is shared by every ticket run.
    async def run(self) -> None
      Single ticket: await the TicketRun's execute() and copy its exit_code. Group: loop. Judge each pending ticket in group order with await rule.judge(row, group ids, set of running ids), adding each started ticket to running before judging the next. READY starts the ticket at once as an asyncio task: CHECKOUT in root, WORKTREE in await TicketCheckout(root, id, config.git.development_branch).create(). Either way it runs TicketRunFactory(&lt;that root>, id, console, adapter, limit=&lt;shared gate>).create().execute(), with START_LINE and a ("start", id) timeline entry. HELD records the reasons in held. DONE and REVIEW go to left_out with LEFT_OUT_LINE. When nothing runs: if a ticket is held only by StartRule.LIMIT_REASON, sleep POLL_INTERVAL_S and judge again; otherwise print HELD_LINE for each held ticket and stop. Otherwise wait for the first run to end (asyncio.wait FIRST_COMPLETED), add ("end", id), and record a run that raised or did not end with SUCCESS in stopped with STOPPED_LINE; the others go on. Then judge again. exit_code is SUCCESS when no ticket stopped, else FAILURE. Held tickets are reported but do not fail the run.
    async def close(self) -> None
      Cancels and awaits every run still going. Safe after a failed or partial initialize.

Module hscaffold.module.ticket.group.run.factory.factory (src/hscaffold/module/ticket/group/run/factory/factory.py):
  class TicketGroupRunFactory(RunnableFactory[TicketGroupRun])  # RunnableFactory of hscaffold.core.runnable.factory.factory
    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> TicketGroupRun

Used, pinned by their own tasks: hscaffold.module.ticket.group.group.TicketGroup (is_single, members, async resolve, left_out); hscaffold.module.ticket.start.rule.rule.StartRule(root, config, limit=None, done=None, mergeable=None, record=None, logger=None) with async judge(row, group, running) -> StartVerdict and LIMIT_REASON; hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, ticket_id, development_branch).create() -> Path; hscaffold.model.module.ticket.start.enums.StartPlace (CHECKOUT, WORKTREE) and StartState (DONE, HELD, READY, REVIEW); hscaffold.module.ticket.run.factory.factory.TicketRunFactory(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None).create() -> TicketRun (exit_code attribute); hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown.

### <a id="k26"></a>K26: hscaffold ticket plan, approve and run take references

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K13](#k13), [K24](#k24), [K25](#k25) | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/ticket/ticket.py`
- `docs/technical/interfaces/language-pack.md`

**Done when:** `uv run pytest tests/command/ticket -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/command/ticket` and `uv run ruff check src/hscaffold/command/ticket` are clean.

**Brief:**

Wire the group into the command line. `ticket plan` and `ticket run` take one or more references, and the new `ticket approve` takes them too. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, Trigger, and Commands and configuration: `hscaffold ticket plan|approve|run <refs>`; `ticket next` is Proposed and not built here), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). Follow AGENT.md, "The rule that is reversed": Typer only here, the command class holds no logic (no branch, loop, `try`, `with` or comprehension) and only calls the modules; `List` from `typing`; DEBUG log of each call, with no ticket text. Do not change `src/hscaffold/command/hscaffold.py` or `tests/command/test_hscaffold.py`, which ticket T7.01 holds. Make the tests of task K13 pass, and keep `tests/command/ticket` passing. The interface is pinned below.

Interface (the tests and the code meet on it): hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand):
  NAME, HELP, OPEN_HELP, PLAN_HELP, RUN_HELP, ID_HELP kept; added APPROVE_HELP: ClassVar[str] and REFS_HELP: ClassVar[str] = "References of the group: tickets, epics or phases, such as T2.04 E2.1 P2."
  def register(self, app: typer.Typer) -> None: the ticket group holds open, plan, approve and run.
  def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)]) -> None: unchanged.
  def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs)); self._leave(ctx, code)
  def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupApproval(self._roots().project).approve(refs)); self._leave(ctx, code)
  def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)]) -> None: run = TicketGroupRunFactory(self._roots().project, refs).create(); asyncio.run(run.execute()); self._leave(ctx, run.exit_code)
  callback() still returns self.plan_ticket.
CLI: `hscaffold ticket plan|approve|run REFS...`. One ticket ID for plan or run behaves as before T5.11. An unknown reference exits 2 (SETicketGroupReferenceUnknown, ExitCode.USAGE), names the reference, and writes and starts nothing. A plan that fails its check exits 1 for approve (ExitCode.FAILURE).
Modules called: hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning(root).plan(refs) -> ExitCode; hscaffold.module.ticket.group.approval.approval.TicketGroupApproval(root).approve(refs) -> ExitCode (asks once through the console; only y or yes approves); hscaffold.module.ticket.group.run.factory.factory.TicketGroupRunFactory(root, refs).create() -> TicketGroupRun (exit_code).

### <a id="k27"></a>K27: README of module/ticket: groups and the start rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/ticket/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update the README of `src/hscaffold/module/ticket/` for what this ticket adds there. That is the group (`group/`: resolve, plan, approve, run, its own worktree and the merge of mergeable files) and the start rule (`start/rule/`: done, run record, mergeable files, judge). It also covers `Roadmap.rows()` and `TicketPlanFile.approve()`. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09). Follow the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Keep the shape of the root README and the sections in order. Explain in prose how a group is resolved and how the start rule judges a ticket, with a Mermaid diagram of the group run's loop. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`. Write plain British English with no em dash, and state nothing the code and the specifications do not. Do not touch the README of `src/hscaffold/module/`, a container.

### <a id="k29"></a>K29: README of command: ticket approve and references

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K26](#k26) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update the README of `src/hscaffold/command/` for the new `hscaffold ticket approve <refs>` and for `ticket plan` and `ticket run` taking references (tickets, epics, phases, several at once). Say that one ticket ID behaves as before, and that an unknown reference exits 2. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, Trigger and Commands), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). Follow the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`. Tickets T3.37 and T7.01 also change this README. Keep their text, and add only this ticket's lines. Write plain British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the MergeableFile model and the MergeKind enum",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/pack/merge/test_enums.py",
      "tests/model/extension/pack/merge/file/test_file.py"
    ],
    "brief": "Write the tests of the model of a mergeable file: a file two tickets may both change, matched by a name pattern, of kind `list` (the lines both sides added are kept) or `generated` (the development branch's version, then written again by the command named). Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01, `MergeableFile` in Data exchanged, Proposed), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). Follow AGENT.md, Tests: `test_enums.py` has one `TestEnums` class that checks the members and values of `MergeKind` and that it is a `@unique` StrEnum. `test_file.py` has one `TestMergeableFile` class with the six model tests: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrized: an empty or blank pattern, a non-string pattern, an unknown kind, a bool kind, a blank command, each with its own exception), `test_rejects_unknown_keys` and `test_round_trip`. Add `test_a_list_file_naming_a_command_is_refused` (`SEMergeableFileListWithCommand`). Also check that the pattern and the command are stripped and that the model is frozen. Assert the specific exceptions, imported from the `exception` package. Use no mock and no `__init__.py`. The interface is pinned below: test only what it names.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.merge.enums (src/hscaffold/model/extension/pack/merge/enums.py):\n  @unique class MergeKind(StrEnum): GENERATED = \"generated\"; LIST = \"list\"\n\nModule hscaffold.model.extension.pack.merge.file.file (src/hscaffold/model/extension/pack/merge/file/file.py):\n  class MergeableFile(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    pattern: str = Field(description=\"The name pattern, matched with PurePosixPath.match, as pyproject.toml or .graphify/*.\")\n    kind: MergeKind = Field(description=\"How the file merges: list or generated.\")\n    command: Optional[str] = Field(default=None, description=\"The toolchain command, as install, that writes a generated file again.\")\n    @field_validator(\"pattern\", mode=\"before\") validate_pattern: a string, stripped, not empty, else SEMergeableFilePatternInvalid is NOT used: raises SEMergeableFileInvalidPattern\n    @field_validator(\"kind\", mode=\"before\") validate_kind: a MergeKind or one of its values (a bool is refused), else SEMergeableFileInvalidKind\n    @field_validator(\"command\", mode=\"before\") validate_command: None stays None; else a string, stripped, not empty, else SEMergeableFileInvalidCommand\n    @model_validator(mode=\"after\"): kind LIST with a command raises SEMergeableFileListWithCommand\n\nPackage hscaffold.model.extension.pack.merge.file.exception (__init__.py re-exports in a sorted __all__), file mergeable_file_exceptions.py:\n  class SEInvalidMergeableFileException(SEInvalidModelException)  # from hscaffold.core.exception\n  class SEMergeableFileInvalidCommand(SEInvalidMergeableFileException)\n  class SEMergeableFileInvalidKind(SEInvalidMergeableFileException)\n  class SEMergeableFileInvalidPattern(SEInvalidMergeableFileException)\n  class SEMergeableFileListWithCommand(SEInvalidMergeableFileException)\n  Each is raised as Exc(cause: str, action: str), as \"Invalid pattern: {value!r}.\", \"Must be ...\".",
    "done_when": "`uv run pytest tests/model/extension/pack/merge -n 2 --collect-only -q` fails only on the missing modules `hscaffold.model.extension.pack.merge...` the interface pins, and `uv run ruff check tests/model/extension/pack/merge` passes.",
    "interface": "Module hscaffold.model.extension.pack.merge.enums (src/hscaffold/model/extension/pack/merge/enums.py):\n  @unique class MergeKind(StrEnum): GENERATED = \"generated\"; LIST = \"list\"\n\nModule hscaffold.model.extension.pack.merge.file.file (src/hscaffold/model/extension/pack/merge/file/file.py):\n  class MergeableFile(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    pattern: str = Field(description=\"The name pattern, matched with PurePosixPath.match, as pyproject.toml or .graphify/*.\")\n    kind: MergeKind = Field(description=\"How the file merges: list or generated.\")\n    command: Optional[str] = Field(default=None, description=\"The toolchain command, as install, that writes a generated file again.\")\n    @field_validator(\"pattern\", mode=\"before\") validate_pattern: a string, stripped, not empty, else SEMergeableFilePatternInvalid is NOT used: raises SEMergeableFileInvalidPattern\n    @field_validator(\"kind\", mode=\"before\") validate_kind: a MergeKind or one of its values (a bool is refused), else SEMergeableFileInvalidKind\n    @field_validator(\"command\", mode=\"before\") validate_command: None stays None; else a string, stripped, not empty, else SEMergeableFileInvalidCommand\n    @model_validator(mode=\"after\"): kind LIST with a command raises SEMergeableFileListWithCommand\n\nPackage hscaffold.model.extension.pack.merge.file.exception (__init__.py re-exports in a sorted __all__), file mergeable_file_exceptions.py:\n  class SEInvalidMergeableFileException(SEInvalidModelException)  # from hscaffold.core.exception\n  class SEMergeableFileInvalidCommand(SEInvalidMergeableFileException)\n  class SEMergeableFileInvalidKind(SEInvalidMergeableFileException)\n  class SEMergeableFileInvalidPattern(SEInvalidMergeableFileException)\n  class SEMergeableFileListWithCommand(SEInvalidMergeableFileException)\n  Each is raised as Exc(cause: str, action: str), as \"Invalid pattern: {value!r}.\", \"Must be ...\".",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the StartVerdict model and the start enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/start/test_enums.py",
      "tests/model/module/ticket/start/verdict/test_verdict.py"
    ],
    "brief": "Write the tests of the verdict of the start rule for one ticket: done (left out), in review (its run is complete), held (with the reasons that name the prerequisite, ticket, file or limit), or ready (in the main checkout, or in its own worktree when it shares only mergeable files). Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Follow AGENT.md, Tests: `test_enums.py` has one `TestEnums` class for `StartPlace` and `StartState`. `test_verdict.py` has one `TestStartVerdict` class with the six model tests: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrized, each with its own exception), `test_rejects_unknown_keys` and `test_round_trip`. Add `test_a_held_verdict_without_a_reason_is_refused` and `test_only_a_ready_verdict_may_start_in_a_worktree`. Assert the specific exceptions, imported from the `exception` package. Use no mock and no `__init__.py`. The interface is pinned below: test only what it names.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.start.enums (src/hscaffold/model/module/ticket/start/enums.py):\n  @unique class StartPlace(StrEnum): CHECKOUT = \"checkout\"; WORKTREE = \"worktree\"\n  @unique class StartState(StrEnum): DONE = \"done\"; HELD = \"held\"; READY = \"ready\"; REVIEW = \"review\"\n\nModule hscaffold.model.module.ticket.start.verdict.verdict (src/hscaffold/model/module/ticket/start/verdict/verdict.py):\n  class StartVerdict(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    ticket: str = Field(description=\"The ticket judged, as T5.11.\")\n    state: StartState = Field(description=\"Whether the ticket is done, in review, held or ready.\")\n    place: StartPlace = Field(default=StartPlace.CHECKOUT, description=\"Where a ready ticket starts.\")\n    reasons: List[str] = Field(default=[], description=\"Why a held ticket is held, one sentence each.\")\n    validate_ticket (mode=\"before\"): a string, stripped, matching ID_PATTERN, else SEStartVerdictInvalidTicket\n    validate_state (mode=\"before\"): a StartState or one of its values (a bool is refused), else SEStartVerdictInvalidState\n    validate_place (mode=\"before\"): None becomes StartPlace.CHECKOUT; a StartPlace or one of its values, else SEStartVerdictInvalidPlace\n    validate_reasons (mode=\"before\"): None becomes []; a list of strings, each stripped and not empty, else SEStartVerdictInvalidReasons\n    @model_validator(mode=\"after\"): state HELD with no reason raises SEStartVerdictReasonMissing; place WORKTREE with a state other than READY raises SEStartVerdictPlaceMismatch\n\nPackage hscaffold.model.module.ticket.start.verdict.exception (__init__.py re-exports in a sorted __all__), file start_verdict_exceptions.py:\n  class SEInvalidStartVerdictException(SEInvalidModelException)  # from hscaffold.core.exception\n  class SEStartVerdictInvalidPlace(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidReasons(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidState(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidTicket(SEInvalidStartVerdictException)\n  class SEStartVerdictPlaceMismatch(SEInvalidStartVerdictException)\n  class SEStartVerdictReasonMissing(SEInvalidStartVerdictException)\n  Each is raised as Exc(cause: str, action: str).",
    "done_when": "`uv run pytest tests/model/module/ticket/start -n 2 --collect-only -q` fails only on the missing modules `hscaffold.model.module.ticket.start...` the interface pins, and `uv run ruff check tests/model/module/ticket/start` passes.",
    "interface": "Module hscaffold.model.module.ticket.start.enums (src/hscaffold/model/module/ticket/start/enums.py):\n  @unique class StartPlace(StrEnum): CHECKOUT = \"checkout\"; WORKTREE = \"worktree\"\n  @unique class StartState(StrEnum): DONE = \"done\"; HELD = \"held\"; READY = \"ready\"; REVIEW = \"review\"\n\nModule hscaffold.model.module.ticket.start.verdict.verdict (src/hscaffold/model/module/ticket/start/verdict/verdict.py):\n  class StartVerdict(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    ticket: str = Field(description=\"The ticket judged, as T5.11.\")\n    state: StartState = Field(description=\"Whether the ticket is done, in review, held or ready.\")\n    place: StartPlace = Field(default=StartPlace.CHECKOUT, description=\"Where a ready ticket starts.\")\n    reasons: List[str] = Field(default=[], description=\"Why a held ticket is held, one sentence each.\")\n    validate_ticket (mode=\"before\"): a string, stripped, matching ID_PATTERN, else SEStartVerdictInvalidTicket\n    validate_state (mode=\"before\"): a StartState or one of its values (a bool is refused), else SEStartVerdictInvalidState\n    validate_place (mode=\"before\"): None becomes StartPlace.CHECKOUT; a StartPlace or one of its values, else SEStartVerdictInvalidPlace\n    validate_reasons (mode=\"before\"): None becomes []; a list of strings, each stripped and not empty, else SEStartVerdictInvalidReasons\n    @model_validator(mode=\"after\"): state HELD with no reason raises SEStartVerdictReasonMissing; place WORKTREE with a state other than READY raises SEStartVerdictPlaceMismatch\n\nPackage hscaffold.model.module.ticket.start.verdict.exception (__init__.py re-exports in a sorted __all__), file start_verdict_exceptions.py:\n  class SEInvalidStartVerdictException(SEInvalidModelException)  # from hscaffold.core.exception\n  class SEStartVerdictInvalidPlace(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidReasons(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidState(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidTicket(SEInvalidStartVerdictException)\n  class SEStartVerdictPlaceMismatch(SEInvalidStartVerdictException)\n  class SEStartVerdictReasonMissing(SEInvalidStartVerdictException)\n  Each is raised as Exc(cause: str, action: str).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Contract tests of mergeable_files() on every language pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/language/pack/contract.py",
      "tests/contract/language/pack/test_mergeable.py"
    ],
    "brief": "Add the optional operation `mergeable_files()` (Proposed) to the language-pack contract suite. Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: `mergeable_files()` is optional and empty by default; the Tests section says every command it names is one the toolchain declares), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: the Python pack names `pyproject.toml`, `uv.lock` and `mkdocs.yml`, the TypeScript pack `package.json` and `pnpm-lock.yaml`; a pack that declares none keeps the lock on its manifest), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). In `contract.py`, add `LanguagePackContract.check_mergeable_files(self, pack: LanguagePack) -> None` in the style of the other `check_*` methods (it raises an AssertionError naming the pack). It checks that every item is a `MergeableFile`, that two calls are equal, that a `list` file names no command, and that every command a `generated` file names is a command name of `pack.commands(t)` for every toolchain `t` of `describe().toolchains`. Add `mergeable_files` to `check_repeatable`'s calls. Write `test_mergeable.py` with one `TestMergeableFiles` class. It runs the check on every `pack_class` of the existing conftest fixture. It checks the Python pack's list: `pyproject.toml` list, `uv.lock` generated by `install`, `mkdocs.yml` list. It checks the TypeScript pack's list: `package.json` list, `pnpm-lock.yaml` generated by `install`. It checks that a pack the catalogue does not name (the fakes of `tests/contract/language/pack/fake/` and the generic pack) gives `[]`, and that `INTERFACE_VERSION` stays \"1\" and `mergeable_files` is not in `LanguagePack.OPERATIONS`. The folder may hold 5 Python files and holds 4 now: add exactly this one file, and change no fake and no conftest. The interface is pinned below.\n\nInterface (the tests and the code meet on it): hscaffold.extension.pack.pack.LanguagePack gains one optional operation (not abstract, not in OPERATIONS, INTERFACE_VERSION stays \"1\"):\n  def mergeable_files(self) -> List[MergeableFile]\n    Reads AppConfigFile().find(\"pack\", self.describe().id, \"mergeable-files\") (hscaffold.core.config.app.file.AppConfigFile). Each mapping of that list is validated with MergeableFile.model_validate, in file order. Returns [] when the key is missing or holds no list. A bad entry raises the MergeableFile model exception.\n\nModels used (hscaffold.model.extension.pack.merge.file.file.MergeableFile with pattern: str, kind: MergeKind, command: Optional[str]; hscaffold.model.extension.pack.merge.enums.MergeKind with GENERATED = \"generated\", LIST = \"list\").\n\nData in src/hscaffold/conf/app.yaml:\n  pack.python.mergeable-files: [{pattern: pyproject.toml, kind: list}, {pattern: uv.lock, kind: generated, command: install}, {pattern: mkdocs.yml, kind: list}]\n  pack.typescript.mergeable-files: [{pattern: package.json, kind: list}, {pattern: pnpm-lock.yaml, kind: generated, command: install}]\n  top-level section mergeable-files (every project, whatever its packs): [{pattern: README.md, kind: list}, {pattern: .graphify, kind: generated}, {pattern: .graphify/*, kind: generated}]\n\nContract (tests/contract/language/pack/contract.py):\n  LanguagePackContract.check_mergeable_files(self, pack: LanguagePack) -> None: every item is a MergeableFile, two calls are equal, a list file names no command, and every command of a generated file is a command name of pack.commands(t) for every toolchain t of pack.describe().toolchains.",
    "done_when": "`uv run pytest tests/contract/language/pack/test_mergeable.py -n 2 --collect-only -q` fails only on the missing names the interface pins (`hscaffold.model.extension.pack.merge`, `LanguagePack.mergeable_files`), `uv run pytest tests/contract/language/pack/test_contract.py -n 2` keeps passing except for the added mergeable call, and `uv run ruff check tests/contract/language/pack` passes.",
    "interface": "hscaffold.extension.pack.pack.LanguagePack gains one optional operation (not abstract, not in OPERATIONS, INTERFACE_VERSION stays \"1\"):\n  def mergeable_files(self) -> List[MergeableFile]\n    Reads AppConfigFile().find(\"pack\", self.describe().id, \"mergeable-files\") (hscaffold.core.config.app.file.AppConfigFile). Each mapping of that list is validated with MergeableFile.model_validate, in file order. Returns [] when the key is missing or holds no list. A bad entry raises the MergeableFile model exception.\n\nModels used (hscaffold.model.extension.pack.merge.file.file.MergeableFile with pattern: str, kind: MergeKind, command: Optional[str]; hscaffold.model.extension.pack.merge.enums.MergeKind with GENERATED = \"generated\", LIST = \"list\").\n\nData in src/hscaffold/conf/app.yaml:\n  pack.python.mergeable-files: [{pattern: pyproject.toml, kind: list}, {pattern: uv.lock, kind: generated, command: install}, {pattern: mkdocs.yml, kind: list}]\n  pack.typescript.mergeable-files: [{pattern: package.json, kind: list}, {pattern: pnpm-lock.yaml, kind: generated, command: install}]\n  top-level section mergeable-files (every project, whatever its packs): [{pattern: README.md, kind: list}, {pattern: .graphify, kind: generated}, {pattern: .graphify/*, kind: generated}]\n\nContract (tests/contract/language/pack/contract.py):\n  LanguagePackContract.check_mergeable_files(self, pack: LanguagePack) -> None: every item is a MergeableFile, two calls are equal, a list file names no command, and every command of a generated file is a command name of pack.commands(t) for every toolchain t of pack.describe().toolchains.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of Roadmap.rows()",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/opening/roadmap/test_rows.py"
    ],
    "brief": "Write the tests of the new `Roadmap.rows()`. The group resolves its references from it, so the ticket graph of the roadmap is read once from the roadmap's files. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, step 2: resolve the references, prerequisites first), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48: prerequisites come from the ticket graph), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Read `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` and `tests/module/ticket/opening/roadmap/helpers.py` and `test_roadmap.py`, and reuse the helpers that write a sample roadmap. Write one `TestRoadmapRows` class. It covers: every row of two phase pages is returned with its epic and its prerequisites, sorted by phase then ticket number (T2.10 after T2.09, T10.01 after T9.01); a missing graph, or a graph with no entry for a row, raises `SETicketRoadmapUnreadable`; a missing phases folder raises `SETicketRoadmapUnreadable`; two calls give equal answers. Tests run coroutines through `asyncio.run` only. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap gains:\n  def rows(self) -> List[RoadmapTicketRow]\n    Every ticket row of every phase page, each with its prerequisites from gantt/ticket-graph.json, the graph read once, sorted by phase number then ticket number (T2.10 after T2.09, T10.01 after T9.01).\n    Raises SETicketRoadmapUnreadable (hscaffold.module.ticket.exception) when the phases folder holds no page, a page or the graph cannot be read, or the graph holds no valid entry for a row.\n  ids() and find() are unchanged. RoadmapTicketRow is hscaffold.model.module.ticket.row.row.RoadmapTicketRow (id, title, phase_title, phase_page, sprint, epic: Optional[str] as \"E5.2 Tickets\", delivers, where, done_when, prerequisites: List[str]).",
    "done_when": "`uv run pytest tests/module/ticket/opening/roadmap/test_rows.py -n 2` collects, and fails only because `Roadmap.rows` does not exist yet. `uv run ruff check tests/module/ticket/opening/roadmap/test_rows.py` passes.",
    "interface": "hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap gains:\n  def rows(self) -> List[RoadmapTicketRow]\n    Every ticket row of every phase page, each with its prerequisites from gantt/ticket-graph.json, the graph read once, sorted by phase number then ticket number (T2.10 after T2.09, T10.01 after T9.01).\n    Raises SETicketRoadmapUnreadable (hscaffold.module.ticket.exception) when the phases folder holds no page, a page or the graph cannot be read, or the graph holds no valid entry for a row.\n  ids() and find() are unchanged. RoadmapTicketRow is hscaffold.model.module.ticket.row.row.RoadmapTicketRow (id, title, phase_title, phase_page, sprint, epic: Optional[str] as \"E5.2 Tickets\", delivers, where, done_when, prerequisites: List[str]).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of TicketPlanFile.approve()",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/document/test_approve.py"
    ],
    "brief": "Write the tests of `TicketPlanFile.approve()`. `hscaffold ticket approve <refs>` calls it once the person confirms (UC-F5-09 step 4). Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Read `src/hscaffold/module/ticket/plan/document/document.py` (`void()`, `approved()`, `current()`) and the existing `tests/module/ticket/plan/document/test_file.py`, and `tests/module/ticket/run/helpers.py` (`a_task`). Write one `TestTicketPlanFileApprove` class. It covers: after `approve()`, `approved()` is True and the first line is `TicketPlanFile.APPROVED`; every other line is byte for byte unchanged and `current()` is unchanged; approving an approved plan changes nothing; `void()` after `approve()` gives back the awaiting text. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.plan.document.document.TicketPlanFile gains:\n  def approve(self) -> None\n    Writes TicketPlanFile.APPROVED in place of the first (status) line and changes nothing else, as void() does with AWAITING. Logs at INFO. Afterwards approved() is True, and current() and digest() are unchanged.",
    "done_when": "`uv run pytest tests/module/ticket/plan/document/test_approve.py -n 2` collects and fails only because `approve` does not exist yet. `uv run ruff check` on the file passes.",
    "interface": "hscaffold.module.ticket.plan.document.document.TicketPlanFile gains:\n  def approve(self) -> None\n    Writes TicketPlanFile.APPROVED in place of the first (status) line and changes nothing else, as void() does with AWAITING. Logs at INFO. Afterwards approved() is True, and current() and digest() are unchanged.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of DoneTickets and TicketRunRecord",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/done/test_done.py",
      "tests/module/ticket/start/rule/record/test_record.py"
    ],
    "brief": "Write the tests of the two readers the start rule relies on. `DoneTickets` is the one definition of done: merged on the development branch, or finished with its push approved. `TicketRunRecord` tells whether a ticket's run has started or is complete, from its run journal. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: \"A prerequisite merged on the development branch or finished with its pull request open: Done\"; \"Done is defined once\"; a live run counts as running), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Build real Git repositories in `tmp_path`: `git init -b develop`, commits whose subjects start with ticket IDs (`T1.01: ...`), and a bare clone as `origin` for the remote case (reuse `git` of `tests/module/ticket/run/helpers.py`). Write plans with `TicketPlanFile.write` and a push line edited to `**Push:** 🟢 Approved`. For the journal, use `JournalRecorder` of `hscaffold.engine.orchestrator.run.journal.journal` at the place `TicketRun.initialize` uses. `test_done.py` has one `TestDoneTickets` class. It covers: merged read from `origin/develop` when it exists, else from local `develop`; no branch at all gives an empty set and no error; finished from approved push lines; done = merged | finished; an unreadable plan is skipped. `test_record.py` has one `TestTicketRunRecord` class. It covers: no journal, a begun journal (started, not complete), every task integrated (complete), and a folder that is no Git checkout (False). Tests are plain functions that run coroutines with `asyncio.run`, never async tests. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.done.done (src/hscaffold/module/ticket/start/rule/done/done.py):\n  class DoneTickets\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    FINISHED_PUSH: ClassVar[str] = \"APPROVED\"\n    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    def finished(self) -> Set[str]\n      The IDs of the folders of <root>/docs/tickets/ whose PLAN.md push line reads APPROVED (TicketPlanFile(folder).push() == FINISHED_PUSH). An unreadable plan is skipped with a WARNING. Empty when there is no tickets folder.\n    async def merged(self) -> Set[str]\n      BranchTicket().done(subjects) (hscaffold.module.board.branch.ticket.ticket) of `git log --format=%s <ref>` run in root. ref is origin/<development_branch> when `git rev-parse --verify --quiet origin/<development_branch>` succeeds, else <development_branch> when it exists, else no ref and an empty set (WARNING). A Git failure (SEGitError of hscaffold.core.git.exception) gives an empty set with a WARNING.\n    async def done(self) -> Set[str]\n      merged() | finished(): the one definition of done of BR-F5-08.\n  GitProcess is hscaffold.core.git.process.process.GitProcess (async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]).\n\nModule hscaffold.module.ticket.start.rule.record.record (src/hscaffold/module/ticket/start/rule/record/record.py):\n  class TicketRunRecord\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    async def started(self, ticket_id: str) -> bool\n      True when the ticket's run journal exists: JournalRecorder(state_root, ticket_id).exists(), where state_root = (await HandoffFile(root, ticket_id).folder()).parent.parent.parent, as TicketRun.initialize does. False, logged at DEBUG, when root is no Git checkout (SEGitError).\n    async def complete(self, ticket_id: str) -> bool\n      True when the journal exists, holds at least one task, and every task is JournalTaskState.INTEGRATED (hscaffold.model.engine.orchestrator.run.journal.enums). An unreadable journal (SEJournalUnreadable of hscaffold.engine.orchestrator.run.journal.exception) is logged at WARNING and gives False.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/done tests/module/ticket/start/rule/record -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.start.rule.done.done` and `...record.record` the interface pins, and `uv run ruff check` on both files passes.",
    "interface": "Module hscaffold.module.ticket.start.rule.done.done (src/hscaffold/module/ticket/start/rule/done/done.py):\n  class DoneTickets\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    FINISHED_PUSH: ClassVar[str] = \"APPROVED\"\n    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    def finished(self) -> Set[str]\n      The IDs of the folders of <root>/docs/tickets/ whose PLAN.md push line reads APPROVED (TicketPlanFile(folder).push() == FINISHED_PUSH). An unreadable plan is skipped with a WARNING. Empty when there is no tickets folder.\n    async def merged(self) -> Set[str]\n      BranchTicket().done(subjects) (hscaffold.module.board.branch.ticket.ticket) of `git log --format=%s <ref>` run in root. ref is origin/<development_branch> when `git rev-parse --verify --quiet origin/<development_branch>` succeeds, else <development_branch> when it exists, else no ref and an empty set (WARNING). A Git failure (SEGitError of hscaffold.core.git.exception) gives an empty set with a WARNING.\n    async def done(self) -> Set[str]\n      merged() | finished(): the one definition of done of BR-F5-08.\n  GitProcess is hscaffold.core.git.process.process.GitProcess (async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]).\n\nModule hscaffold.module.ticket.start.rule.record.record (src/hscaffold/module/ticket/start/rule/record/record.py):\n  class TicketRunRecord\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    async def started(self, ticket_id: str) -> bool\n      True when the ticket's run journal exists: JournalRecorder(state_root, ticket_id).exists(), where state_root = (await HandoffFile(root, ticket_id).folder()).parent.parent.parent, as TicketRun.initialize does. False, logged at DEBUG, when root is no Git checkout (SEGitError).\n    async def complete(self, ticket_id: str) -> bool\n      True when the journal exists, holds at least one task, and every task is JournalTaskState.INTEGRATED (hscaffold.model.engine.orchestrator.run.journal.enums). An unreadable journal (SEJournalUnreadable of hscaffold.engine.orchestrator.run.journal.exception) is logged at WARNING and gives False.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of MergeableFileSet",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/mergeable/test_set.py"
    ],
    "brief": "Write the tests of the set of mergeable files the start rule consults. It holds the every-project entries (a `README.md` and the files the engine generates, such as a code graph) and the entries each configured language pack declares. Specifications: docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: two kinds are mergeable in every project; a pack that declares none keeps the lock on its manifest), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01). Acceptance criterion 9 of docs/tickets/T5.11/TICKET.md: with a pack that declares no mergeable file, its manifest keeps the lock, while a `README.md` and a generated file are mergeable in every project. Use the real `PythonLanguagePack` and `TypeScriptLanguagePack` (find their classes in `src/hscaffold/extension/pack/python/python.py` and `typescript/typescript.py`), the real `AppConfigFile`, and a pack that declares nothing: reuse a fake of `tests/contract/language/pack/fake/` or the generic pack. Write one `TestMergeableFileSet` class. It covers: with no pack, `README.md`, `src/a/README.md`, `src/a/.graphify` and `src/a/.graphify/graph.svg` are mergeable and `pyproject.toml`, `package.json` and `src/a/b.py` are not; with the Python pack, `pyproject.toml` and `uv.lock` (generated, `install`) are mergeable; with the TypeScript pack, `package.json` and `pnpm-lock.yaml` are; a trailing `/` and a back-slash path are handled; `files()` keeps every-project entries first and each entry once; `match` returns the entry. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.mergeable.set (src/hscaffold/module/ticket/start/rule/mergeable/set.py):\n  class MergeableFileSet\n    SECTION: ClassVar[str] = \"mergeable-files\"\n    def __init__(self, packs: Sequence[LanguagePack], app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n    def files(self) -> List[MergeableFile]\n      The every-project entries of the top-level SECTION of app.yaml (AppConfigFile().find(SECTION), each validated with MergeableFile.model_validate) first, then each pack's mergeable_files() in pack order, each entry kept once.\n    def match(self, path: str) -> Optional[MergeableFile]\n      The first file of files() whose pattern matches PurePosixPath(p).match(pattern), where p is path with \"\\\\\" written \"/\" and any trailing \"/\" removed. None when none matches.\n    def is_mergeable(self, path: str) -> bool\n      match(path) is not None.\n\nUsed: hscaffold.extension.pack.pack.LanguagePack.mergeable_files(self) -> List[MergeableFile] (reads pack.<id>.mergeable-files of app.yaml, [] when absent); hscaffold.model.extension.pack.merge.file.file.MergeableFile (pattern: str, kind: MergeKind, command: Optional[str]); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED, LIST); hscaffold.core.config.app.file.AppConfigFile.\nData in src/hscaffold/conf/app.yaml: pack.python.mergeable-files = pyproject.toml list, uv.lock generated by install, mkdocs.yml list; pack.typescript.mergeable-files = package.json list, pnpm-lock.yaml generated by install; top-level mergeable-files = README.md list, .graphify generated, .graphify/* generated.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/mergeable -n 2 --collect-only -q` fails only on the missing module `hscaffold.module.ticket.start.rule.mergeable.set` the interface pins, and `uv run ruff check` on the file passes.",
    "interface": "Module hscaffold.module.ticket.start.rule.mergeable.set (src/hscaffold/module/ticket/start/rule/mergeable/set.py):\n  class MergeableFileSet\n    SECTION: ClassVar[str] = \"mergeable-files\"\n    def __init__(self, packs: Sequence[LanguagePack], app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n    def files(self) -> List[MergeableFile]\n      The every-project entries of the top-level SECTION of app.yaml (AppConfigFile().find(SECTION), each validated with MergeableFile.model_validate) first, then each pack's mergeable_files() in pack order, each entry kept once.\n    def match(self, path: str) -> Optional[MergeableFile]\n      The first file of files() whose pattern matches PurePosixPath(p).match(pattern), where p is path with \"\\\\\" written \"/\" and any trailing \"/\" removed. None when none matches.\n    def is_mergeable(self, path: str) -> bool\n      match(path) is not None.\n\nUsed: hscaffold.extension.pack.pack.LanguagePack.mergeable_files(self) -> List[MergeableFile] (reads pack.<id>.mergeable-files of app.yaml, [] when absent); hscaffold.model.extension.pack.merge.file.file.MergeableFile (pattern: str, kind: MergeKind, command: Optional[str]); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED, LIST); hscaffold.core.config.app.file.AppConfigFile.\nData in src/hscaffold/conf/app.yaml: pack.python.mergeable-files = pyproject.toml list, uv.lock generated by install, mkdocs.yml list; pack.typescript.mergeable-files = package.json list, pnpm-lock.yaml generated by install; top-level mergeable-files = README.md list, .graphify generated, .graphify/* generated.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the start rule's judge",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/rule/helpers.py",
      "tests/module/ticket/start/rule/rule/conftest.py",
      "tests/module/ticket/start/rule/rule/test_prerequisite.py",
      "tests/module/ticket/start/rule/rule/test_lock.py",
      "tests/module/ticket/start/rule/rule/test_mergeable.py",
      "tests/module/ticket/start/rule/rule/test_state.py"
    ],
    "brief": "Write the tests of `StartRule.judge`, the start rule of one ticket within a group. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: test each row of its Examples table but the assignee and `--force`, which are not built here), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md (REQ-T06-08), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09). Build a real Git repository in `tmp_path` on branch `develop`, with `harness.yaml` (`a_config` of `tests/module/ticket/run/helpers.py`, `languages: [python]` where a test needs the Python pack) and plans written with `TicketPlanFile.write`, approved by editing the status line. Mark a ticket as merged with a commit whose subject starts with its ID. Build each `RoadmapTicketRow` directly. Pass real collaborators: `DoneTickets`, `MergeableFileSet`, `TicketRunRecord`, and a `LimitGate` whose `MachineMeter` reads fixed figures (as `a_limit` does), with one over the limits for the limit test. `helpers.py` holds the shared builders and `conftest.py` the fixtures. Each test file has one class. `test_prerequisite.py` (`TestStartRulePrerequisite`): held with every not-done prerequisite named, ready once it is merged, ready when the prerequisite is finished (push approved), held with `UNMERGED_REASON` when a finished but unmerged prerequisite shares a mergeable file, and a ticket of the previous sprint that is not a prerequisite never holds. `test_lock.py` (`TestStartRuleLock`): an open ticket outside the group on the same source file holds it, naming the file and the ticket; a group ticket not started does not hold; a group ticket in `running`, or with a run journal, holds; a folder entry ending with `/` holds every file below it; `shared` returns the overlapping pairs. `test_mergeable.py` (`TestStartRuleMergeable`): sharing only `pyproject.toml` and a `README.md` gives READY in a WORKTREE; sharing `pyproject.toml` and a source file is HELD by the source file; with a pack that declares no mergeable file, `pyproject.toml` holds (criterion 9). `test_state.py` (`TestStartRuleState`): a merged ticket is DONE, a finished one is DONE, a complete journal gives REVIEW, a missing or unapproved plan gives HELD with `PLAN_REASON`, a started journal not in `running` gives HELD with `STARTED_REASON`, and the machine over its limits gives HELD with `LIMIT_REASON`. Coroutines run through `asyncio.run` only, with no async test. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.rule (src/hscaffold/module/ticket/start/rule/rule.py):\n  class StartRule\n    PLAN_REASON: ClassVar[str] = \"The plan of {ticket} is not approved.\"\n    STARTED_REASON: ClassVar[str] = \"The run of {ticket} has started before: resume it with hscaffold ticket run {ticket}.\"\n    PREREQUISITE_REASON: ClassVar[str] = \"Prerequisite {ticket} is not done.\"\n    UNMERGED_REASON: ClassVar[str] = \"Prerequisite {ticket} is finished but not merged, and shares {file}.\"\n    FILE_REASON: ClassVar[str] = \"{file} is held by {ticket}.\"\n    LIMIT_REASON: ClassVar[str] = \"The machine is over its limits.\"\n    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None\n      The defaults are LimitGate(MachineMeter(), config.orchestrator), DoneTickets(root, config.git.development_branch), MergeableFileSet(PackSet().packs(config)) (PackSet of hscaffold.module.setup.generation.pack.set) and TicketRunRecord(root).\n    def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]\n      Each (own path, held path) pair that overlaps: equal paths, or one ends with \"/\" and the other starts with it. Sorted, each pair once.\n    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict\n      group lists the IDs of the tickets of the group, and running the group tickets started by this process (row.id excluded). In order:\n      1. row.id in await done.done() gives StartVerdict(state=DONE).\n      2. await record.complete(row.id) gives state=REVIEW.\n      3. The reasons are gathered. Plan missing or not approved (TicketPlanFile(<root>/docs/tickets/<id>).approved() is False): reasons = [PLAN_REASON] and no other check. Otherwise: STARTED_REASON when await record.started(row.id) and row.id not in running. PREREQUISITE_REASON for each prerequisite not in done(), sorted. UNMERGED_REASON for each prerequisite in done.finished() but not in await done.merged() whose plan files share a mergeable file with the ticket's own plan files. The holders are PlannerFacts(root, <root>/docs/tickets).held(row.id), keeping a holder T when T is not in group, or T in running, or await record.started(T). For each kept holder, each pair of shared(own files, holder files) where either path is not mergeable gives FILE_REASON (file = own path, ticket = holder). LIMIT_REASON when limit.over_machine_limit().\n      4. Any reason gives state=HELD with the reasons. Otherwise state=READY, with place=WORKTREE when a kept holder shares only pairs whose two paths are mergeable, else place=CHECKOUT.\n\nUsed, pinned by their own tasks:\n  hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None): finished() -> Set[str]; async merged() -> Set[str]; async done() -> Set[str]\n  hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root, logger=None): async started(ticket_id) -> bool; async complete(ticket_id) -> bool\n  hscaffold.module.ticket.start.rule.mergeable.set.MergeableFileSet(packs, app=None, logger=None): files(); match(path); is_mergeable(path) -> bool\n  hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict(ticket: str, state: StartState, place: StartPlace = CHECKOUT, reasons: List[str] = [])\n  hscaffold.model.module.ticket.start.enums: StartPlace (CHECKOUT, WORKTREE), StartState (DONE, HELD, READY, REVIEW)\n  hscaffold.module.ticket.plan.fact.fact.PlannerFacts(root, tickets).held(ticket_id) -> Dict[str, List[str]]\n  hscaffold.engine.orchestrator.limit.gate.LimitGate.over_machine_limit() -> bool",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/rule -n 2 --collect-only -q` fails only on the missing modules the interface pins (`hscaffold.module.ticket.start.rule...`, `hscaffold.model.module.ticket.start...`), and `uv run ruff check tests/module/ticket/start/rule/rule` passes.",
    "interface": "Module hscaffold.module.ticket.start.rule.rule (src/hscaffold/module/ticket/start/rule/rule.py):\n  class StartRule\n    PLAN_REASON: ClassVar[str] = \"The plan of {ticket} is not approved.\"\n    STARTED_REASON: ClassVar[str] = \"The run of {ticket} has started before: resume it with hscaffold ticket run {ticket}.\"\n    PREREQUISITE_REASON: ClassVar[str] = \"Prerequisite {ticket} is not done.\"\n    UNMERGED_REASON: ClassVar[str] = \"Prerequisite {ticket} is finished but not merged, and shares {file}.\"\n    FILE_REASON: ClassVar[str] = \"{file} is held by {ticket}.\"\n    LIMIT_REASON: ClassVar[str] = \"The machine is over its limits.\"\n    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None\n      The defaults are LimitGate(MachineMeter(), config.orchestrator), DoneTickets(root, config.git.development_branch), MergeableFileSet(PackSet().packs(config)) (PackSet of hscaffold.module.setup.generation.pack.set) and TicketRunRecord(root).\n    def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]\n      Each (own path, held path) pair that overlaps: equal paths, or one ends with \"/\" and the other starts with it. Sorted, each pair once.\n    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict\n      group lists the IDs of the tickets of the group, and running the group tickets started by this process (row.id excluded). In order:\n      1. row.id in await done.done() gives StartVerdict(state=DONE).\n      2. await record.complete(row.id) gives state=REVIEW.\n      3. The reasons are gathered. Plan missing or not approved (TicketPlanFile(<root>/docs/tickets/<id>).approved() is False): reasons = [PLAN_REASON] and no other check. Otherwise: STARTED_REASON when await record.started(row.id) and row.id not in running. PREREQUISITE_REASON for each prerequisite not in done(), sorted. UNMERGED_REASON for each prerequisite in done.finished() but not in await done.merged() whose plan files share a mergeable file with the ticket's own plan files. The holders are PlannerFacts(root, <root>/docs/tickets).held(row.id), keeping a holder T when T is not in group, or T in running, or await record.started(T). For each kept holder, each pair of shared(own files, holder files) where either path is not mergeable gives FILE_REASON (file = own path, ticket = holder). LIMIT_REASON when limit.over_machine_limit().\n      4. Any reason gives state=HELD with the reasons. Otherwise state=READY, with place=WORKTREE when a kept holder shares only pairs whose two paths are mergeable, else place=CHECKOUT.\n\nUsed, pinned by their own tasks:\n  hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None): finished() -> Set[str]; async merged() -> Set[str]; async done() -> Set[str]\n  hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root, logger=None): async started(ticket_id) -> bool; async complete(ticket_id) -> bool\n  hscaffold.module.ticket.start.rule.mergeable.set.MergeableFileSet(packs, app=None, logger=None): files(); match(path); is_mergeable(path) -> bool\n  hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict(ticket: str, state: StartState, place: StartPlace = CHECKOUT, reasons: List[str] = [])\n  hscaffold.model.module.ticket.start.enums: StartPlace (CHECKOUT, WORKTREE), StartState (DONE, HELD, READY, REVIEW)\n  hscaffold.module.ticket.plan.fact.fact.PlannerFacts(root, tickets).held(ticket_id) -> Dict[str, List[str]]\n  hscaffold.engine.orchestrator.limit.gate.LimitGate.over_machine_limit() -> bool",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of TicketGroup.resolve and the sample roadmap helper",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/group/helpers.py",
      "tests/module/ticket/group/test_group.py"
    ],
    "brief": "Write the sample-roadmap helper of the group tests, and the tests of `TicketGroup`, which resolves references into the tickets of a group. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: step 2, alternative flow 1, error flow 1), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: done tickets are left out), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48). Read `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` for the page format: H1 `# 🛣️ P<n>: <title>`, an epic table of 6 cells (id, name, then the tickets cell as the fifth), sprint headings `### <a id=\"s1\"></a>S1 ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{\"tickets\": {\"T1.01\": {\"deps\": []}}}`. In `helpers.py`, write: `write_roadmap(root: Path, tickets: Dict[str, List[str]], epics: Optional[Dict[str, List[str]]] = None) -> None`, which writes one phase page per phase of the IDs and the graph under `docs/specs/00-vision/roadmap/phases/`; `init_repository(root: Path) -> None`, which runs `git init -b develop`, writes `harness.yaml` (as `a_config` of `tests/module/ticket/run/helpers.py`) and makes a first commit; `merge_ticket(root: Path, ticket_id: str) -> None`, an empty commit `<ID>: merged` on `develop`; and `write_plan(root: Path, ticket_id: str, files: List[str], approved: bool = True) -> TicketPlanFile`, a plan of one task listing `files`. Only `test_group.py` uses them: the other test-writers of this ticket run in the same wave and write their own builders. `test_group.py` has one `TestTicketGroup` class. It covers: a ticket, an epic and a phase reference; several references, each ticket once; prerequisites inside the group before the tickets that need them, otherwise in phase then number order; done (merged or finished) tickets left out of `resolve` and listed in `left_out`, but kept by `members`; an unknown or malformed reference raises `SETicketGroupReferenceUnknown`, whose cause names each one; no reference raises `SETicketGroupEmpty`; `is_single` is true only for one ticket ID. Both exceptions carry their exit codes. Coroutines run through `asyncio.run` only. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.group.exception (__init__.py re-exports in a sorted __all__), file ticket_group_errors.py, base class first then sorted:\n  class SETicketGroupError(SETicketError)  # SETicketError of hscaffold.module.ticket.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SETicketGroupCheckoutFailed(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE\n  class SETicketGroupEmpty(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE\n  class SETicketGroupMergeConflict(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE\n  class SETicketGroupReferenceUnknown(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE\n  Each is raised as Error(cause: str, action: str), with .cause and .action.\n\nModule hscaffold.module.ticket.group.group (src/hscaffold/module/ticket/group/group.py):\n  class TicketGroup(TicketFlow)  # TicketFlow of hscaffold.module.ticket.flow\n    TICKET_REFERENCE: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    EPIC_REFERENCE: ClassVar[str] = r\"^E\\d+\\.\\d+$\"\n    PHASE_REFERENCE: ClassVar[str] = r\"^P\\d+$\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None\n    attribute left_out: List[str]  # the done members the last resolve left out, in group order\n    def is_single(self, refs: Sequence[str]) -> bool\n      True when refs holds exactly one reference and it is a ticket ID.\n    def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n      Every ticket the references name, read from Roadmap(root).rows() once. A ticket ID names that ticket. An epic such as E5.2 names every row whose epic's first word is E5.2. A phase such as P5 names every row whose ID starts with \"T5.\". Each ticket is kept once. Every prerequisite inside the group comes before the tickets that need it, otherwise the order is phase then ticket number.\n      Raises SETicketGroupEmpty when refs holds no non-blank reference. Raises SETicketGroupReferenceUnknown when a reference is malformed or names no ticket, its cause naming every unknown reference.\n    async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n      members(refs) without the done tickets of DoneTickets.done(), the done ones listed in left_out. done defaults to DoneTickets(root, self.harness().git.development_branch). Raises as members, and SETicketConfigRefused or SETicketModuleOff from harness().\n\nUsed: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None) with async done() -> Set[str] (merged on the development branch or push approved).",
    "done_when": "`uv run pytest tests/module/ticket/group/test_group.py -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.group...` the interface pins, and `uv run ruff check tests/module/ticket/group` passes.",
    "interface": "Package hscaffold.module.ticket.group.exception (__init__.py re-exports in a sorted __all__), file ticket_group_errors.py, base class first then sorted:\n  class SETicketGroupError(SETicketError)  # SETicketError of hscaffold.module.ticket.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SETicketGroupCheckoutFailed(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE\n  class SETicketGroupEmpty(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE\n  class SETicketGroupMergeConflict(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE\n  class SETicketGroupReferenceUnknown(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE\n  Each is raised as Error(cause: str, action: str), with .cause and .action.\n\nModule hscaffold.module.ticket.group.group (src/hscaffold/module/ticket/group/group.py):\n  class TicketGroup(TicketFlow)  # TicketFlow of hscaffold.module.ticket.flow\n    TICKET_REFERENCE: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    EPIC_REFERENCE: ClassVar[str] = r\"^E\\d+\\.\\d+$\"\n    PHASE_REFERENCE: ClassVar[str] = r\"^P\\d+$\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None\n    attribute left_out: List[str]  # the done members the last resolve left out, in group order\n    def is_single(self, refs: Sequence[str]) -> bool\n      True when refs holds exactly one reference and it is a ticket ID.\n    def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n      Every ticket the references name, read from Roadmap(root).rows() once. A ticket ID names that ticket. An epic such as E5.2 names every row whose epic's first word is E5.2. A phase such as P5 names every row whose ID starts with \"T5.\". Each ticket is kept once. Every prerequisite inside the group comes before the tickets that need it, otherwise the order is phase then ticket number.\n      Raises SETicketGroupEmpty when refs holds no non-blank reference. Raises SETicketGroupReferenceUnknown when a reference is malformed or names no ticket, its cause naming every unknown reference.\n    async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n      members(refs) without the done tickets of DoneTickets.done(), the done ones listed in left_out. done defaults to DoneTickets(root, self.harness().git.development_branch). Raises as members, and SETicketConfigRefused or SETicketModuleOff from harness().\n\nUsed: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None) with async done() -> Set[str] (merged on the development branch or push approved).",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of TicketCheckout and MergeableMerge",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/group/checkout/test_checkout.py",
      "tests/module/ticket/group/merge/test_merge.py"
    ],
    "brief": "Write the tests of the two parts of D52 that let tickets sharing only mergeable files run at once. `TicketCheckout` is the worktree and branch of its own that such a ticket runs in. `MergeableMerge` is how a mergeable file merges: a list keeps the lines of both sides, those of the development branch first, and a generated file takes the development branch's version. Specifications: docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52, Choice), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: the rows on `pyproject.toml` at the same place, a changed or removed line, and `uv.lock`), docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md (BR-F5-05). This covers the merge part of acceptance criterion 2 of docs/tickets/T5.11/TICKET.md: once both are merged, the manifest holds the lines of both. `test_checkout.py` has one `TestTicketCheckout` class. In a real repository in `tmp_path / \"project\"` on `develop` (reuse `git` and `worktrees` of `tests/module/ticket/run/helpers.py`), it covers: `create()` adds a worktree at `path()` beside the checkout on branch `feature/<ID>`, from `origin/develop` when there is a remote, else `develop`; it copies `docs/tickets/<ID>/` and `harness.yaml` when untracked; a second `create()` changes nothing and returns the same path; an existing branch is reused; the main checkout's HEAD, index and status are unchanged; a Git failure raises `SETicketGroupCheckoutFailed`. `test_merge.py` has one `TestMergeableMerge` class. It covers, parametrized: lines added by both at the same place give the development lines first, then the ticket's; lines added at different places both stay; a line both added is kept once; a line added at the end; a removed or changed base line raises `SETicketGroupMergeConflict`; a generated file returns the development text unchanged. Coroutines run through `asyncio.run` only. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.group.checkout.checkout (src/hscaffold/module/ticket/group/checkout/checkout.py):\n  class TicketCheckout\n    FOLDER_SUFFIX: ClassVar[str] = \"-tickets\"\n    BRANCH: ClassVar[str] = \"feature/{ticket}\"\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, root: Path, ticket_id: str, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    def path(self) -> Path\n      <root.parent>/<root.name>-tickets/<ticket_id>, root resolved.\n    def branch(self) -> str\n      feature/<ticket_id>.\n    async def create(self) -> Path\n      Idempotent. When path() is already a worktree Git registers, it is returned unchanged. Otherwise runs `git worktree add -b <branch> <path> <base>`, where base is origin/<development_branch> when it exists, else <development_branch>. When the branch already exists, runs `git worktree add <path> <branch>` instead. Then copies <root>/docs/tickets/<ID>/ into the worktree when the worktree lacks it, and <root>/harness.yaml when the worktree lacks it. Never commits, and never moves the main checkout's HEAD or index.\n      Raises SETicketGroupCheckoutFailed (from the SEGitError) when Git fails.\n\nModule hscaffold.module.ticket.group.merge.merge (src/hscaffold/module/ticket/group/merge/merge.py):\n  class MergeableMerge\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def merge(self, file: MergeableFile, base: str, development: str, ticket: str) -> str\n      MergeKind.GENERATED: returns development unchanged. The caller runs file.command afterwards.\n      MergeKind.LIST: the texts are compared line by line (str.splitlines(keepends=True), difflib.SequenceMatcher against base). When the ticket or development removed or changed a line of base, raises SETicketGroupMergeConflict naming file.pattern. Otherwise returns development, with each block of lines the ticket inserted before base line i placed just before that base line in development, or at the end when i is len(base). The lines development added at the same place therefore come first. A ticket line that development already added at that place is kept once.\n\nExceptions: hscaffold.module.ticket.group.exception: SETicketGroupError(SETicketError), SETicketGroupCheckoutFailed, SETicketGroupEmpty, SETicketGroupMergeConflict, SETicketGroupReferenceUnknown, each Error(cause: str, action: str).\nModels used: hscaffold.model.extension.pack.merge.file.file.MergeableFile(pattern: str, kind: MergeKind, command: Optional[str] = None); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED = \"generated\", LIST = \"list\"). GitProcess is hscaffold.core.git.process.process.GitProcess.",
    "done_when": "`uv run pytest tests/module/ticket/group/checkout tests/module/ticket/group/merge -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.group...` and `hscaffold.model.extension.pack.merge...` the interface pins, and `uv run ruff check` on both files passes.",
    "interface": "Module hscaffold.module.ticket.group.checkout.checkout (src/hscaffold/module/ticket/group/checkout/checkout.py):\n  class TicketCheckout\n    FOLDER_SUFFIX: ClassVar[str] = \"-tickets\"\n    BRANCH: ClassVar[str] = \"feature/{ticket}\"\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, root: Path, ticket_id: str, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    def path(self) -> Path\n      <root.parent>/<root.name>-tickets/<ticket_id>, root resolved.\n    def branch(self) -> str\n      feature/<ticket_id>.\n    async def create(self) -> Path\n      Idempotent. When path() is already a worktree Git registers, it is returned unchanged. Otherwise runs `git worktree add -b <branch> <path> <base>`, where base is origin/<development_branch> when it exists, else <development_branch>. When the branch already exists, runs `git worktree add <path> <branch>` instead. Then copies <root>/docs/tickets/<ID>/ into the worktree when the worktree lacks it, and <root>/harness.yaml when the worktree lacks it. Never commits, and never moves the main checkout's HEAD or index.\n      Raises SETicketGroupCheckoutFailed (from the SEGitError) when Git fails.\n\nModule hscaffold.module.ticket.group.merge.merge (src/hscaffold/module/ticket/group/merge/merge.py):\n  class MergeableMerge\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def merge(self, file: MergeableFile, base: str, development: str, ticket: str) -> str\n      MergeKind.GENERATED: returns development unchanged. The caller runs file.command afterwards.\n      MergeKind.LIST: the texts are compared line by line (str.splitlines(keepends=True), difflib.SequenceMatcher against base). When the ticket or development removed or changed a line of base, raises SETicketGroupMergeConflict naming file.pattern. Otherwise returns development, with each block of lines the ticket inserted before base line i placed just before that base line in development, or at the end when i is len(base). The lines development added at the same place therefore come first. A ticket line that development already added at that place is kept once.\n\nExceptions: hscaffold.module.ticket.group.exception: SETicketGroupError(SETicketError), SETicketGroupCheckoutFailed, SETicketGroupEmpty, SETicketGroupMergeConflict, SETicketGroupReferenceUnknown, each Error(cause: str, action: str).\nModels used: hscaffold.model.extension.pack.merge.file.file.MergeableFile(pattern: str, kind: MergeKind, command: Optional[str] = None); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED = \"generated\", LIST = \"list\"). GitProcess is hscaffold.core.git.process.process.GitProcess.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of group planning and group approval",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/group/planning/helpers.py",
      "tests/module/ticket/group/planning/test_planning.py",
      "tests/module/ticket/group/approval/test_approval.py"
    ],
    "brief": "Write the tests of `hscaffold ticket plan <refs>` and `hscaffold ticket approve <refs>` at the module level. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: steps 2 to 4, error flow 2, alternative flow 4, Non-functional notes on batches within `orchestrator.max-agents`), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). Acceptance criteria 5, 6 and 8 of docs/tickets/T5.11/TICKET.md: a done ticket is skipped; running again writes no plan twice; only plans that pass their check are approved, after the person confirms. Write this folder's builders in `tests/module/ticket/group/planning/helpers.py`, which `test_approval.py` imports by its full path. They are: a sample roadmap writer (one phase page per phase under `docs/specs/00-vision/roadmap/phases/`, in the format `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` reads: H1 `# 🛣️ P<n>: <title>`, an epic table of 6 cells with the tickets cell fifth, sprint headings `### <a id=\"s1\"></a>S1 ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{\"tickets\": {\"T1.01\": {\"deps\": []}}}`); a Git repository on `develop` with `harness.yaml` (`a_config` and `git` of `tests/module/ticket/run/helpers.py`); a merge as an empty commit `<ID>: merged` on `develop`; and a plan (`write_approved_plan` of the same file). Import nothing from `tests/module/ticket/group/helpers.py`: another task writes it in the same wave. For a plan to be written, reuse the stand-in planner the T5.06 tests use (read `tests/module/ticket/plan/helpers.py` and the planning tests near it) and pass it as `adapter`. Give answers to the console through its input stream, as the existing console tests do. `test_planning.py` has one `TestTicketGroupPlanning` class. It covers: three tickets with no plan are planned (`planned`) and each announced as `plan being written`; a ticket with a plan is kept, its PLAN.md byte for byte unchanged; a done ticket is in `left_out` and gets no plan; a second call plans nothing; one ticket ID goes to `TicketPlanning.plan` unchanged; an unknown reference raises `SETicketGroupReferenceUnknown` and writes no file. `test_approval.py` has one `TestTicketGroupApproval` class. It covers: the passing awaiting plans are approved only after a `yes`; `no` or the end of input approves nothing; a plan whose view is stale, or whose brief links a missing file, is in `refused` with its problem, is not approved, and the exit code is FAILURE; an approved plan is `kept`; a done ticket is left out; `problem()` for each case. Coroutines run through `asyncio.run` only. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.group.planning.planning (src/hscaffold/module/ticket/group/planning/planning.py):\n  class TicketGroupPlanning(TicketFlow)\n    BEING_WRITTEN_LINE: ClassVar[str] = \"{ticket}: plan being written\"\n    KEPT_LINE: ClassVar[str] = \"{ticket}: has a plan, kept as it is\"\n    LEFT_OUT_LINE: ClassVar[str] = \"{ticket}: done, left out\"\n    FAILED_LINE: ClassVar[str] = \"{ticket}: no plan written. {cause}\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None\n    attributes set by plan(): planned: List[str], kept: List[str], left_out: List[str], failed: List[str]\n    async def plan(self, refs: Sequence[str]) -> ExitCode\n      When TicketGroup.is_single(refs) holds, returns await TicketPlanning(root, console, adapter).plan(<the ID>) unchanged, and its errors propagate.\n      Otherwise: config = self.harness(); rows = await group.resolve(refs), whose errors propagate before any file is written; the left_out of the group is printed with LEFT_OUT_LINE. A ticket whose PLAN.md exists is kept (KEPT_LINE). The others are planned with TicketPlanning(root, console, adapter).plan(id), at most config.orchestrator.max_agents at once (asyncio.gather per batch), each announced first with BEING_WRITTEN_LINE. An SEError of one ticket is printed with FAILED_LINE, the ticket goes in failed, and the others go on. Returns ExitCode.SUCCESS when none failed, else ExitCode.FAILURE.\n\nModule hscaffold.module.ticket.group.approval.approval (src/hscaffold/module/ticket/group/approval/approval.py):\n  class TicketGroupApproval(TicketFlow)\n    QUESTION: ClassVar[str] = \"Approve the plans of {tickets}? Answer yes to approve.\"\n    YES: ClassVar[Tuple[str, ...]] = (\"y\", \"yes\")\n    NO_PLAN_PROBLEM: ClassVar[str] = \"it has no plan\"\n    STALE_PROBLEM: ClassVar[str] = \"its view is not that of its json block\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None\n    attributes set by approve(): approved: List[str], refused: Dict[str, str], kept: List[str], left_out: List[str]\n    def problem(self, ticket_id: str) -> Optional[str]\n      None when the plan passes its check. The check fails with NO_PLAN_PROBLEM without a PLAN.md, with the cause of SETicketPlanUnreadable when tasks() or waves() fails, with STALE_PROBLEM when current() is False, and with a sentence naming the paths when TicketRunGate(root, console).missing_paths(ticket_id, tasks) is not empty.\n    async def approve(self, refs: Sequence[str]) -> ExitCode\n      Resolves the group with TicketGroup.resolve (done tickets left out). An approved plan is kept. A plan with a problem goes in refused[id], is printed, and is never approved. The passing awaiting plans are asked about once with console.read(QUESTION) and approved with TicketPlanFile.approve() only on an answer in YES (case-insensitive). Any other answer, or the end of input, approves nothing. Returns ExitCode.FAILURE when any plan is refused, else ExitCode.SUCCESS.\n\nUsed: hscaffold.module.ticket.group.group.TicketGroup(root, console=None, roadmap=None, done=None, logger=None) with is_single(refs) -> bool, members(refs), async resolve(refs) -> List[RoadmapTicketRow], left_out: List[str]; hscaffold.module.ticket.plan.planning.TicketPlanning(root, console=None, adapter=None, logger=None).plan(ticket_id) -> ExitCode; hscaffold.module.ticket.plan.document.document.TicketPlanFile.approve(self) -> None (writes APPROVED in place of the status line); hscaffold.module.ticket.run.gate.gate.TicketRunGate.missing_paths(ticket_id, tasks) -> List[str]; hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown (USAGE).",
    "done_when": "`uv run pytest tests/module/ticket/group/planning tests/module/ticket/group/approval -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.group...` the interface pins, and `uv run ruff check` on its three files passes.",
    "interface": "Module hscaffold.module.ticket.group.planning.planning (src/hscaffold/module/ticket/group/planning/planning.py):\n  class TicketGroupPlanning(TicketFlow)\n    BEING_WRITTEN_LINE: ClassVar[str] = \"{ticket}: plan being written\"\n    KEPT_LINE: ClassVar[str] = \"{ticket}: has a plan, kept as it is\"\n    LEFT_OUT_LINE: ClassVar[str] = \"{ticket}: done, left out\"\n    FAILED_LINE: ClassVar[str] = \"{ticket}: no plan written. {cause}\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None\n    attributes set by plan(): planned: List[str], kept: List[str], left_out: List[str], failed: List[str]\n    async def plan(self, refs: Sequence[str]) -> ExitCode\n      When TicketGroup.is_single(refs) holds, returns await TicketPlanning(root, console, adapter).plan(<the ID>) unchanged, and its errors propagate.\n      Otherwise: config = self.harness(); rows = await group.resolve(refs), whose errors propagate before any file is written; the left_out of the group is printed with LEFT_OUT_LINE. A ticket whose PLAN.md exists is kept (KEPT_LINE). The others are planned with TicketPlanning(root, console, adapter).plan(id), at most config.orchestrator.max_agents at once (asyncio.gather per batch), each announced first with BEING_WRITTEN_LINE. An SEError of one ticket is printed with FAILED_LINE, the ticket goes in failed, and the others go on. Returns ExitCode.SUCCESS when none failed, else ExitCode.FAILURE.\n\nModule hscaffold.module.ticket.group.approval.approval (src/hscaffold/module/ticket/group/approval/approval.py):\n  class TicketGroupApproval(TicketFlow)\n    QUESTION: ClassVar[str] = \"Approve the plans of {tickets}? Answer yes to approve.\"\n    YES: ClassVar[Tuple[str, ...]] = (\"y\", \"yes\")\n    NO_PLAN_PROBLEM: ClassVar[str] = \"it has no plan\"\n    STALE_PROBLEM: ClassVar[str] = \"its view is not that of its json block\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None\n    attributes set by approve(): approved: List[str], refused: Dict[str, str], kept: List[str], left_out: List[str]\n    def problem(self, ticket_id: str) -> Optional[str]\n      None when the plan passes its check. The check fails with NO_PLAN_PROBLEM without a PLAN.md, with the cause of SETicketPlanUnreadable when tasks() or waves() fails, with STALE_PROBLEM when current() is False, and with a sentence naming the paths when TicketRunGate(root, console).missing_paths(ticket_id, tasks) is not empty.\n    async def approve(self, refs: Sequence[str]) -> ExitCode\n      Resolves the group with TicketGroup.resolve (done tickets left out). An approved plan is kept. A plan with a problem goes in refused[id], is printed, and is never approved. The passing awaiting plans are asked about once with console.read(QUESTION) and approved with TicketPlanFile.approve() only on an answer in YES (case-insensitive). Any other answer, or the end of input, approves nothing. Returns ExitCode.FAILURE when any plan is refused, else ExitCode.SUCCESS.\n\nUsed: hscaffold.module.ticket.group.group.TicketGroup(root, console=None, roadmap=None, done=None, logger=None) with is_single(refs) -> bool, members(refs), async resolve(refs) -> List[RoadmapTicketRow], left_out: List[str]; hscaffold.module.ticket.plan.planning.TicketPlanning(root, console=None, adapter=None, logger=None).plan(ticket_id) -> ExitCode; hscaffold.module.ticket.plan.document.document.TicketPlanFile.approve(self) -> None (writes APPROVED in place of the status line); hscaffold.module.ticket.run.gate.gate.TicketRunGate.missing_paths(ticket_id, tasks) -> List[str]; hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown (USAGE).",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests of the group run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/group/run/helpers.py",
      "tests/module/ticket/group/run/test_run.py",
      "tests/module/ticket/group/run/factory/test_factory.py"
    ],
    "brief": "Write the acceptance tests of `hscaffold ticket run <refs>` at the module level: the group run applies the start rule, starts every ticket it allows, starts a held ticket once what held it is released, and never starts one twice. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: step 6, error flows 3 to 5), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03: a ticket that stops does not stop the others), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09), docs/specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md (D33), docs/specs/05-non-functional/performance.md (NFR-PERF-07). Acceptance criteria 1 to 7 of docs/tickets/T5.11/TICKET.md: (1) a group of five tickets, two on the same source file, never has the two running together, checked on `timeline`; (2) two tickets sharing only `pyproject.toml` both start, the second in a worktree on `feature/<ID>` (the commit and pull request are T5.10's, out of scope); (3) a third ticket sharing a source file with one of them is held; (4) a ticket whose prerequisite is not done is held with the prerequisite named, then starts on a second run once it has been merged (an empty commit `<ID>: merged` on `develop`); (5) a done ticket is in `left_out`; (6) a second run starts nothing twice, since a complete run is left out as in review; (7) an unknown reference raises `SETicketGroupReferenceUnknown` from `initialize` and starts nothing. Also cover: a ticket whose run fails is in `stopped`, the others go on and the exit code is FAILURE; one ticket ID runs through `TicketRunFactory` as before. `helpers.py` holds this folder's builders: a sample roadmap writer (one phase page per phase under `docs/specs/00-vision/roadmap/phases/`, in the format `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` reads: H1 `# 🛣️ P<n>: <title>`, an epic table of 6 cells with the tickets cell fifth, sprint headings `### <a id=\"s1\"></a>S1 ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{\"tickets\": {\"T1.01\": {\"deps\": []}}}`), a Git repository on `develop` with `harness.yaml` (`a_config` and `git` of `tests/module/ticket/run/helpers.py`), a merge as an empty commit, and plans (`write_approved_plan` of the same file). Import nothing from `tests/module/ticket/group/helpers.py`: another task writes it in the same wave. Use the stand-in worker of T5.07's tests (`tests/module/ticket/run/stand_in_worker.py`, `helpers.py` and how `tests/command/ticket/test_run.py` builds its adapter) for the agents, and `a_limit`. Each test file has one class: `TestTicketGroupRun` and `TestTicketGroupRunFactory` (`create()` returns a `TicketGroupRun` with the arguments given). Coroutines run through `asyncio.run` only. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.group.run.run (src/hscaffold/module/ticket/group/run/run.py):\n  class TicketGroupRun(AsyncRunnable)  # AsyncRunnable of hscaffold.core.runnable.asynchronous; execute() runs initialize, run and close\n    POLL_INTERVAL_S: ClassVar[float] = 5.0\n    START_LINE: ClassVar[str] = \"{ticket}: started in its {place}\"\n    HELD_LINE: ClassVar[str] = \"{ticket}: held. {reasons}\"\n    LEFT_OUT_LINE: ClassVar[str] = \"{ticket}: {state}, left out\"\n    STOPPED_LINE: ClassVar[str] = \"{ticket}: stopped. {cause}\"\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n    attributes: exit_code: ExitCode (FAILURE until run() ends with no ticket stopped); started: List[str] (in start order); places: Dict[str, StartPlace]; timeline: List[Tuple[str, str]] ((\"start\" or \"end\", ticket ID), in the order they happened); held: Dict[str, List[str]] (the reasons of each ticket still held at the end); left_out: List[str] (done tickets, then tickets judged DONE or REVIEW); stopped: List[str] (tickets whose run raised or did not end with SUCCESS)\n    async def initialize(self) -> None\n      When TicketGroup.is_single(refs) holds, builds TicketRunFactory(root, id, console, adapter, limit=limit).create() for run(). Otherwise loads the configuration, resolves the group (TicketGroup.resolve: its errors, such as SETicketGroupReferenceUnknown, propagate before anything starts), and builds StartRule(root, config, limit) when rule is None. One LimitGate (limit, or LimitGate(MachineMeter(), config.orchestrator)) is shared by every ticket run.\n    async def run(self) -> None\n      Single ticket: await the TicketRun's execute() and copy its exit_code. Group: loop. Judge each pending ticket in group order with await rule.judge(row, group ids, set of running ids), adding each started ticket to running before judging the next. READY starts the ticket at once as an asyncio task: CHECKOUT in root, WORKTREE in await TicketCheckout(root, id, config.git.development_branch).create(). Either way it runs TicketRunFactory(<that root>, id, console, adapter, limit=<shared gate>).create().execute(), with START_LINE and a (\"start\", id) timeline entry. HELD records the reasons in held. DONE and REVIEW go to left_out with LEFT_OUT_LINE. When nothing runs: if a ticket is held only by StartRule.LIMIT_REASON, sleep POLL_INTERVAL_S and judge again; otherwise print HELD_LINE for each held ticket and stop. Otherwise wait for the first run to end (asyncio.wait FIRST_COMPLETED), add (\"end\", id), and record a run that raised or did not end with SUCCESS in stopped with STOPPED_LINE; the others go on. Then judge again. exit_code is SUCCESS when no ticket stopped, else FAILURE. Held tickets are reported but do not fail the run.\n    async def close(self) -> None\n      Cancels and awaits every run still going. Safe after a failed or partial initialize.\n\nModule hscaffold.module.ticket.group.run.factory.factory (src/hscaffold/module/ticket/group/run/factory/factory.py):\n  class TicketGroupRunFactory(RunnableFactory[TicketGroupRun])  # RunnableFactory of hscaffold.core.runnable.factory.factory\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> TicketGroupRun\n\nUsed, pinned by their own tasks: hscaffold.module.ticket.group.group.TicketGroup (is_single, members, async resolve, left_out); hscaffold.module.ticket.start.rule.rule.StartRule(root, config, limit=None, done=None, mergeable=None, record=None, logger=None) with async judge(row, group, running) -> StartVerdict and LIMIT_REASON; hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, ticket_id, development_branch).create() -> Path; hscaffold.model.module.ticket.start.enums.StartPlace (CHECKOUT, WORKTREE) and StartState (DONE, HELD, READY, REVIEW); hscaffold.module.ticket.run.factory.factory.TicketRunFactory(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None).create() -> TicketRun (exit_code attribute); hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown.",
    "done_when": "`uv run pytest tests/module/ticket/group/run -n 2 --collect-only -q` fails only on the missing modules `hscaffold.module.ticket.group...` and `hscaffold.module.ticket.start...` the interface pins, and `uv run ruff check tests/module/ticket/group/run` passes.",
    "interface": "Module hscaffold.module.ticket.group.run.run (src/hscaffold/module/ticket/group/run/run.py):\n  class TicketGroupRun(AsyncRunnable)  # AsyncRunnable of hscaffold.core.runnable.asynchronous; execute() runs initialize, run and close\n    POLL_INTERVAL_S: ClassVar[float] = 5.0\n    START_LINE: ClassVar[str] = \"{ticket}: started in its {place}\"\n    HELD_LINE: ClassVar[str] = \"{ticket}: held. {reasons}\"\n    LEFT_OUT_LINE: ClassVar[str] = \"{ticket}: {state}, left out\"\n    STOPPED_LINE: ClassVar[str] = \"{ticket}: stopped. {cause}\"\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n    attributes: exit_code: ExitCode (FAILURE until run() ends with no ticket stopped); started: List[str] (in start order); places: Dict[str, StartPlace]; timeline: List[Tuple[str, str]] ((\"start\" or \"end\", ticket ID), in the order they happened); held: Dict[str, List[str]] (the reasons of each ticket still held at the end); left_out: List[str] (done tickets, then tickets judged DONE or REVIEW); stopped: List[str] (tickets whose run raised or did not end with SUCCESS)\n    async def initialize(self) -> None\n      When TicketGroup.is_single(refs) holds, builds TicketRunFactory(root, id, console, adapter, limit=limit).create() for run(). Otherwise loads the configuration, resolves the group (TicketGroup.resolve: its errors, such as SETicketGroupReferenceUnknown, propagate before anything starts), and builds StartRule(root, config, limit) when rule is None. One LimitGate (limit, or LimitGate(MachineMeter(), config.orchestrator)) is shared by every ticket run.\n    async def run(self) -> None\n      Single ticket: await the TicketRun's execute() and copy its exit_code. Group: loop. Judge each pending ticket in group order with await rule.judge(row, group ids, set of running ids), adding each started ticket to running before judging the next. READY starts the ticket at once as an asyncio task: CHECKOUT in root, WORKTREE in await TicketCheckout(root, id, config.git.development_branch).create(). Either way it runs TicketRunFactory(<that root>, id, console, adapter, limit=<shared gate>).create().execute(), with START_LINE and a (\"start\", id) timeline entry. HELD records the reasons in held. DONE and REVIEW go to left_out with LEFT_OUT_LINE. When nothing runs: if a ticket is held only by StartRule.LIMIT_REASON, sleep POLL_INTERVAL_S and judge again; otherwise print HELD_LINE for each held ticket and stop. Otherwise wait for the first run to end (asyncio.wait FIRST_COMPLETED), add (\"end\", id), and record a run that raised or did not end with SUCCESS in stopped with STOPPED_LINE; the others go on. Then judge again. exit_code is SUCCESS when no ticket stopped, else FAILURE. Held tickets are reported but do not fail the run.\n    async def close(self) -> None\n      Cancels and awaits every run still going. Safe after a failed or partial initialize.\n\nModule hscaffold.module.ticket.group.run.factory.factory (src/hscaffold/module/ticket/group/run/factory/factory.py):\n  class TicketGroupRunFactory(RunnableFactory[TicketGroupRun])  # RunnableFactory of hscaffold.core.runnable.factory.factory\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> TicketGroupRun\n\nUsed, pinned by their own tasks: hscaffold.module.ticket.group.group.TicketGroup (is_single, members, async resolve, left_out); hscaffold.module.ticket.start.rule.rule.StartRule(root, config, limit=None, done=None, mergeable=None, record=None, logger=None) with async judge(row, group, running) -> StartVerdict and LIMIT_REASON; hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, ticket_id, development_branch).create() -> Path; hscaffold.model.module.ticket.start.enums.StartPlace (CHECKOUT, WORKTREE) and StartState (DONE, HELD, READY, REVIEW); hscaffold.module.ticket.run.factory.factory.TicketRunFactory(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None).create() -> TicketRun (exit_code attribute); hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Command tests of ticket plan, approve and run with references",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/ticket/helpers.py",
      "tests/command/ticket/test_group.py"
    ],
    "brief": "Write the command-line tests of `hscaffold ticket plan|approve|run <refs>`. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, Trigger and Commands: `hscaffold ticket plan|approve|run <refs>` with several references separated by spaces), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03). Acceptance criteria 6, 7 and 8 of docs/tickets/T5.11/TICKET.md at the command line. Read `tests/command/ticket/conftest.py`, `test_ticket.py` and `test_run.py` and reuse their `invoke` and `project` fixtures. Do not change them, nor `tests/command/test_hscaffold.py`, which another ticket holds. Write this test's builders in `tests/command/ticket/helpers.py`: a sample roadmap writer (one phase page per phase under `docs/specs/00-vision/roadmap/phases/`, in the format `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` reads: H1 `# 🛣️ P<n>: <title>`, an epic table of 6 cells with the tickets cell fifth, sprint headings `### <a id=\"s1\"></a>S1 ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{\"tickets\": {\"T1.01\": {\"deps\": []}}}`), a merge as an empty commit `<ID>: merged` on `develop`, and plans (`write_approved_plan` and `git` of `tests/module/ticket/run/helpers.py`). Import nothing from `tests/module/ticket/group/helpers.py`: another task writes it in the same wave. Write one `TestTicketGroupCommand` class. It covers: `ticket --help` lists `approve`; `ticket plan T1.01 T1.02` with plans already present exits 0 and writes nothing; `ticket plan E9.9` and `ticket run P9` exit 2, name the reference and create no file and no worktree; `ticket approve <refs>` with input `yes` approves the passing awaiting plans and exits 0, with input `no` approves none, and with a stale plan exits 1 and names it; `ticket run <two refs>` with a done ticket leaves it out; one ticket ID for `ticket run` keeps its earlier behaviour. Use no mock. The interface is pinned below.\n\nInterface (the tests and the code meet on it): hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand):\n  NAME, HELP, OPEN_HELP, PLAN_HELP, RUN_HELP, ID_HELP kept; added APPROVE_HELP: ClassVar[str] and REFS_HELP: ClassVar[str] = \"References of the group: tickets, epics or phases, such as T2.04 E2.1 P2.\"\n  def register(self, app: typer.Typer) -> None: the ticket group holds open, plan, approve and run.\n  def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)]) -> None: unchanged.\n  def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs)); self._leave(ctx, code)\n  def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupApproval(self._roots().project).approve(refs)); self._leave(ctx, code)\n  def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: run = TicketGroupRunFactory(self._roots().project, refs).create(); asyncio.run(run.execute()); self._leave(ctx, run.exit_code)\n  callback() still returns self.plan_ticket.\nCLI: `hscaffold ticket plan|approve|run REFS...`. One ticket ID for plan or run behaves as before T5.11. An unknown reference exits 2 (SETicketGroupReferenceUnknown, ExitCode.USAGE), names the reference, and writes and starts nothing. A plan that fails its check exits 1 for approve (ExitCode.FAILURE).\nModules called: hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning(root).plan(refs) -> ExitCode; hscaffold.module.ticket.group.approval.approval.TicketGroupApproval(root).approve(refs) -> ExitCode (asks once through the console; only y or yes approves); hscaffold.module.ticket.group.run.factory.factory.TicketGroupRunFactory(root, refs).create() -> TicketGroupRun (exit_code).",
    "done_when": "`uv run pytest tests/command/ticket/test_group.py -n 2 --collect-only -q` collects (the CLI is reached through `invoke`), the new tests fail only because `approve` and the references are not wired yet, and `uv run ruff check tests/command/ticket/test_group.py tests/command/ticket/helpers.py` passes.",
    "interface": "hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand):\n  NAME, HELP, OPEN_HELP, PLAN_HELP, RUN_HELP, ID_HELP kept; added APPROVE_HELP: ClassVar[str] and REFS_HELP: ClassVar[str] = \"References of the group: tickets, epics or phases, such as T2.04 E2.1 P2.\"\n  def register(self, app: typer.Typer) -> None: the ticket group holds open, plan, approve and run.\n  def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)]) -> None: unchanged.\n  def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs)); self._leave(ctx, code)\n  def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupApproval(self._roots().project).approve(refs)); self._leave(ctx, code)\n  def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: run = TicketGroupRunFactory(self._roots().project, refs).create(); asyncio.run(run.execute()); self._leave(ctx, run.exit_code)\n  callback() still returns self.plan_ticket.\nCLI: `hscaffold ticket plan|approve|run REFS...`. One ticket ID for plan or run behaves as before T5.11. An unknown reference exits 2 (SETicketGroupReferenceUnknown, ExitCode.USAGE), names the reference, and writes and starts nothing. A plan that fails its check exits 1 for approve (ExitCode.FAILURE).\nModules called: hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning(root).plan(refs) -> ExitCode; hscaffold.module.ticket.group.approval.approval.TicketGroupApproval(root).approve(refs) -> ExitCode (asks once through the console; only y or yes approves); hscaffold.module.ticket.group.run.factory.factory.TicketGroupRunFactory(root, refs).create() -> TicketGroupRun (exit_code).",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "MergeableFile model, MergeKind enum and their exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/pack/merge/__init__.py",
      "src/hscaffold/model/extension/pack/merge/enums.py",
      "src/hscaffold/model/extension/pack/merge/file/__init__.py",
      "src/hscaffold/model/extension/pack/merge/file/file.py",
      "src/hscaffold/model/extension/pack/merge/file/exception/__init__.py",
      "src/hscaffold/model/extension/pack/merge/file/exception/mergeable_file_exceptions.py"
    ],
    "brief": "Create the engine's model of a mergeable file, which the language packs import. Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01, `MergeableFile`: name pattern, kind `list` or `generated`, the command that writes a generated one again; Proposed), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/03-technical/repository-layout.md (models in `model/<layer>/<folder>/<entity>/`). Follow AGENT.md: Pydantic models (D37) that import only `hscaffold.model` and `hscaffold.core.exception`, never log, and use no `@classmethod`; every field has a `Field(description=...)` and its `validate_<field>` with `mode=\"before\"`, each raising its own exception as `Exc(\"Invalid <field>: {value!r}.\", \"Must be ...\")`; use `extra=\"forbid\"`, `frozen=True` and `validate_default=True`; reject a `bool`; enums are `@unique` with members listed under `Attributes:`; exceptions are grouped in `mergeable_file_exceptions.py`, base first, and re-exported by a sorted `__all__`; Google docstrings in British English. Make the tests of task K01 pass as written. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.merge.enums (src/hscaffold/model/extension/pack/merge/enums.py):\n  @unique class MergeKind(StrEnum): GENERATED = \"generated\"; LIST = \"list\"\n\nModule hscaffold.model.extension.pack.merge.file.file (src/hscaffold/model/extension/pack/merge/file/file.py):\n  class MergeableFile(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    pattern: str = Field(description=\"The name pattern, matched with PurePosixPath.match, as pyproject.toml or .graphify/*.\")\n    kind: MergeKind = Field(description=\"How the file merges: list or generated.\")\n    command: Optional[str] = Field(default=None, description=\"The toolchain command, as install, that writes a generated file again.\")\n    @field_validator(\"pattern\", mode=\"before\") validate_pattern: a string, stripped, not empty, else SEMergeableFilePatternInvalid is NOT used: raises SEMergeableFileInvalidPattern\n    @field_validator(\"kind\", mode=\"before\") validate_kind: a MergeKind or one of its values (a bool is refused), else SEMergeableFileInvalidKind\n    @field_validator(\"command\", mode=\"before\") validate_command: None stays None; else a string, stripped, not empty, else SEMergeableFileInvalidCommand\n    @model_validator(mode=\"after\"): kind LIST with a command raises SEMergeableFileListWithCommand\n\nPackage hscaffold.model.extension.pack.merge.file.exception (__init__.py re-exports in a sorted __all__), file mergeable_file_exceptions.py:\n  class SEInvalidMergeableFileException(SEInvalidModelException)  # from hscaffold.core.exception\n  class SEMergeableFileInvalidCommand(SEInvalidMergeableFileException)\n  class SEMergeableFileInvalidKind(SEInvalidMergeableFileException)\n  class SEMergeableFileInvalidPattern(SEInvalidMergeableFileException)\n  class SEMergeableFileListWithCommand(SEInvalidMergeableFileException)\n  Each is raised as Exc(cause: str, action: str), as \"Invalid pattern: {value!r}.\", \"Must be ...\".",
    "done_when": "`uv run pytest tests/model/extension/pack/merge -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/model/extension/pack/merge` and `uv run ruff check src/hscaffold/model/extension/pack/merge` are clean.",
    "interface": "Module hscaffold.model.extension.pack.merge.enums (src/hscaffold/model/extension/pack/merge/enums.py):\n  @unique class MergeKind(StrEnum): GENERATED = \"generated\"; LIST = \"list\"\n\nModule hscaffold.model.extension.pack.merge.file.file (src/hscaffold/model/extension/pack/merge/file/file.py):\n  class MergeableFile(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    pattern: str = Field(description=\"The name pattern, matched with PurePosixPath.match, as pyproject.toml or .graphify/*.\")\n    kind: MergeKind = Field(description=\"How the file merges: list or generated.\")\n    command: Optional[str] = Field(default=None, description=\"The toolchain command, as install, that writes a generated file again.\")\n    @field_validator(\"pattern\", mode=\"before\") validate_pattern: a string, stripped, not empty, else SEMergeableFilePatternInvalid is NOT used: raises SEMergeableFileInvalidPattern\n    @field_validator(\"kind\", mode=\"before\") validate_kind: a MergeKind or one of its values (a bool is refused), else SEMergeableFileInvalidKind\n    @field_validator(\"command\", mode=\"before\") validate_command: None stays None; else a string, stripped, not empty, else SEMergeableFileInvalidCommand\n    @model_validator(mode=\"after\"): kind LIST with a command raises SEMergeableFileListWithCommand\n\nPackage hscaffold.model.extension.pack.merge.file.exception (__init__.py re-exports in a sorted __all__), file mergeable_file_exceptions.py:\n  class SEInvalidMergeableFileException(SEInvalidModelException)  # from hscaffold.core.exception\n  class SEMergeableFileInvalidCommand(SEInvalidMergeableFileException)\n  class SEMergeableFileInvalidKind(SEInvalidMergeableFileException)\n  class SEMergeableFileInvalidPattern(SEInvalidMergeableFileException)\n  class SEMergeableFileListWithCommand(SEInvalidMergeableFileException)\n  Each is raised as Exc(cause: str, action: str), as \"Invalid pattern: {value!r}.\", \"Must be ...\".",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "StartVerdict model, start enums and their exceptions",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/start/__init__.py",
      "src/hscaffold/model/module/ticket/start/enums.py",
      "src/hscaffold/model/module/ticket/start/verdict/__init__.py",
      "src/hscaffold/model/module/ticket/start/verdict/verdict.py",
      "src/hscaffold/model/module/ticket/start/verdict/exception/__init__.py",
      "src/hscaffold/model/module/ticket/start/verdict/exception/start_verdict_exceptions.py"
    ],
    "brief": "Create the model of the verdict of the start rule for one ticket. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: a ticket sharing only mergeable files starts in its own worktree), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: a held ticket is reported with what holds it), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01), docs/specs/03-technical/repository-layout.md. Follow AGENT.md, Pydantic models and Exceptions, as for every model of `src/hscaffold/model/`: `mode=\"before\"` validators each raising their own exception, `None` becoming the default, a `bool` refused, strings stripped, cross-field rules in `@model_validator(mode=\"after\")`, `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, `@unique` enums sorted by name in `enums.py`, grouped exceptions re-exported by a sorted `__all__`, and no logging. Make the tests of task K02 pass as written. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.start.enums (src/hscaffold/model/module/ticket/start/enums.py):\n  @unique class StartPlace(StrEnum): CHECKOUT = \"checkout\"; WORKTREE = \"worktree\"\n  @unique class StartState(StrEnum): DONE = \"done\"; HELD = \"held\"; READY = \"ready\"; REVIEW = \"review\"\n\nModule hscaffold.model.module.ticket.start.verdict.verdict (src/hscaffold/model/module/ticket/start/verdict/verdict.py):\n  class StartVerdict(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    ticket: str = Field(description=\"The ticket judged, as T5.11.\")\n    state: StartState = Field(description=\"Whether the ticket is done, in review, held or ready.\")\n    place: StartPlace = Field(default=StartPlace.CHECKOUT, description=\"Where a ready ticket starts.\")\n    reasons: List[str] = Field(default=[], description=\"Why a held ticket is held, one sentence each.\")\n    validate_ticket (mode=\"before\"): a string, stripped, matching ID_PATTERN, else SEStartVerdictInvalidTicket\n    validate_state (mode=\"before\"): a StartState or one of its values (a bool is refused), else SEStartVerdictInvalidState\n    validate_place (mode=\"before\"): None becomes StartPlace.CHECKOUT; a StartPlace or one of its values, else SEStartVerdictInvalidPlace\n    validate_reasons (mode=\"before\"): None becomes []; a list of strings, each stripped and not empty, else SEStartVerdictInvalidReasons\n    @model_validator(mode=\"after\"): state HELD with no reason raises SEStartVerdictReasonMissing; place WORKTREE with a state other than READY raises SEStartVerdictPlaceMismatch\n\nPackage hscaffold.model.module.ticket.start.verdict.exception (__init__.py re-exports in a sorted __all__), file start_verdict_exceptions.py:\n  class SEInvalidStartVerdictException(SEInvalidModelException)  # from hscaffold.core.exception\n  class SEStartVerdictInvalidPlace(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidReasons(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidState(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidTicket(SEInvalidStartVerdictException)\n  class SEStartVerdictPlaceMismatch(SEInvalidStartVerdictException)\n  class SEStartVerdictReasonMissing(SEInvalidStartVerdictException)\n  Each is raised as Exc(cause: str, action: str).",
    "done_when": "`uv run pytest tests/model/module/ticket/start -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/model/module/ticket/start` and `uv run ruff check src/hscaffold/model/module/ticket/start` are clean.",
    "interface": "Module hscaffold.model.module.ticket.start.enums (src/hscaffold/model/module/ticket/start/enums.py):\n  @unique class StartPlace(StrEnum): CHECKOUT = \"checkout\"; WORKTREE = \"worktree\"\n  @unique class StartState(StrEnum): DONE = \"done\"; HELD = \"held\"; READY = \"ready\"; REVIEW = \"review\"\n\nModule hscaffold.model.module.ticket.start.verdict.verdict (src/hscaffold/model/module/ticket/start/verdict/verdict.py):\n  class StartVerdict(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    ticket: str = Field(description=\"The ticket judged, as T5.11.\")\n    state: StartState = Field(description=\"Whether the ticket is done, in review, held or ready.\")\n    place: StartPlace = Field(default=StartPlace.CHECKOUT, description=\"Where a ready ticket starts.\")\n    reasons: List[str] = Field(default=[], description=\"Why a held ticket is held, one sentence each.\")\n    validate_ticket (mode=\"before\"): a string, stripped, matching ID_PATTERN, else SEStartVerdictInvalidTicket\n    validate_state (mode=\"before\"): a StartState or one of its values (a bool is refused), else SEStartVerdictInvalidState\n    validate_place (mode=\"before\"): None becomes StartPlace.CHECKOUT; a StartPlace or one of its values, else SEStartVerdictInvalidPlace\n    validate_reasons (mode=\"before\"): None becomes []; a list of strings, each stripped and not empty, else SEStartVerdictInvalidReasons\n    @model_validator(mode=\"after\"): state HELD with no reason raises SEStartVerdictReasonMissing; place WORKTREE with a state other than READY raises SEStartVerdictPlaceMismatch\n\nPackage hscaffold.model.module.ticket.start.verdict.exception (__init__.py re-exports in a sorted __all__), file start_verdict_exceptions.py:\n  class SEInvalidStartVerdictException(SEInvalidModelException)  # from hscaffold.core.exception\n  class SEStartVerdictInvalidPlace(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidReasons(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidState(SEInvalidStartVerdictException)\n  class SEStartVerdictInvalidTicket(SEInvalidStartVerdictException)\n  class SEStartVerdictPlaceMismatch(SEInvalidStartVerdictException)\n  class SEStartVerdictReasonMissing(SEInvalidStartVerdictException)\n  Each is raised as Exc(cause: str, action: str).",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "Roadmap.rows(): every ticket row with its prerequisites",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/roadmap/roadmap.py"
    ],
    "brief": "Add `rows()` to `Roadmap`, so that a group reads the roadmap's ticket graph once from its files. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, step 2), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Read the ticket graph once, through a private helper that `_prerequisites` can share; keep `ids()` and `find()` and their behaviour unchanged. Sort by phase number then ticket number, as integers. Follow AGENT.md: banners, sync before async, a Google docstring with `Returns:` and `Raises:`, lazy logging at DEBUG for steps and INFO for the result, and ERROR just before each raise. Make the tests of task K04 pass, and keep `tests/module/ticket/opening` passing. The interface is pinned below.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap gains:\n  def rows(self) -> List[RoadmapTicketRow]\n    Every ticket row of every phase page, each with its prerequisites from gantt/ticket-graph.json, the graph read once, sorted by phase number then ticket number (T2.10 after T2.09, T10.01 after T9.01).\n    Raises SETicketRoadmapUnreadable (hscaffold.module.ticket.exception) when the phases folder holds no page, a page or the graph cannot be read, or the graph holds no valid entry for a row.\n  ids() and find() are unchanged. RoadmapTicketRow is hscaffold.model.module.ticket.row.row.RoadmapTicketRow (id, title, phase_title, phase_page, sprint, epic: Optional[str] as \"E5.2 Tickets\", delivers, where, done_when, prerequisites: List[str]).",
    "done_when": "`uv run pytest tests/module/ticket/opening -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/opening/roadmap/roadmap.py` and `uv run ruff check` on it are clean.",
    "interface": "hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap gains:\n  def rows(self) -> List[RoadmapTicketRow]\n    Every ticket row of every phase page, each with its prerequisites from gantt/ticket-graph.json, the graph read once, sorted by phase number then ticket number (T2.10 after T2.09, T10.01 after T9.01).\n    Raises SETicketRoadmapUnreadable (hscaffold.module.ticket.exception) when the phases folder holds no page, a page or the graph cannot be read, or the graph holds no valid entry for a row.\n  ids() and find() are unchanged. RoadmapTicketRow is hscaffold.model.module.ticket.row.row.RoadmapTicketRow (id, title, phase_title, phase_page, sprint, epic: Optional[str] as \"E5.2 Tickets\", delivers, where, done_when, prerequisites: List[str]).",
    "wave": 2
  },
  {
    "id": "K18",
    "title": "TicketPlanFile.approve()",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/document/document.py"
    ],
    "brief": "Add `approve()` to `TicketPlanFile`. `hscaffold ticket approve <refs>` writes the approval through it once the person confirms. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, step 4: every plan awaiting approval that passes its check is approved, and the person confirms), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01). Write it beside `void()` with the same shape: replace the status line by `APPROVED` and change nothing else. Use a docstring whose `Notes:` say only the person's confirmation leads to it, and log at INFO. Make the tests of task K05 pass, and keep `tests/module/ticket/plan` passing. The interface is pinned below.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.plan.document.document.TicketPlanFile gains:\n  def approve(self) -> None\n    Writes TicketPlanFile.APPROVED in place of the first (status) line and changes nothing else, as void() does with AWAITING. Logs at INFO. Afterwards approved() is True, and current() and digest() are unchanged.",
    "done_when": "`uv run pytest tests/module/ticket/plan -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/plan/document/document.py` and `uv run ruff check` on it are clean.",
    "interface": "hscaffold.module.ticket.plan.document.document.TicketPlanFile gains:\n  def approve(self) -> None\n    Writes TicketPlanFile.APPROVED in place of the first (status) line and changes nothing else, as void() does with AWAITING. Logs at INFO. Afterwards approved() is True, and current() and digest() are unchanged.",
    "wave": 2
  },
  {
    "id": "K19",
    "title": "DoneTickets and TicketRunRecord of the start rule",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/__init__.py",
      "src/hscaffold/module/ticket/start/rule/__init__.py",
      "src/hscaffold/module/ticket/start/rule/done/__init__.py",
      "src/hscaffold/module/ticket/start/rule/done/done.py",
      "src/hscaffold/module/ticket/start/rule/record/__init__.py",
      "src/hscaffold/module/ticket/start/rule/record/record.py"
    ],
    "brief": "Create the package of the start rule with its two readers. `DoneTickets` is the one definition of done: merged on the development branch, or finished with its push approved. `TicketRunRecord` reads from the run journal whether a ticket's run started or is complete. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: done is defined once; a finished ticket with its pull request open is done; a live run counts as running), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md (E-F5-01), docs/specs/03-technical/repository-layout.md (layers D54: a module uses engine, extension, core and model, and may use another module). Every Git call goes through `GitProcess` as a list of arguments, never a shell. The run journal sits where `TicketRun.initialize` (`src/hscaffold/module/ticket/run/run.py`) puts it. Follow AGENT.md: one class per file, banners, sync methods before async ones, the logger as the last constructor argument stored as `self.logger`, lazy logging at each level that applies, WARNING on each recovered failure, and `error` for a caught exception. Make the tests of task K06 pass. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.done.done (src/hscaffold/module/ticket/start/rule/done/done.py):\n  class DoneTickets\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    FINISHED_PUSH: ClassVar[str] = \"APPROVED\"\n    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    def finished(self) -> Set[str]\n      The IDs of the folders of <root>/docs/tickets/ whose PLAN.md push line reads APPROVED (TicketPlanFile(folder).push() == FINISHED_PUSH). An unreadable plan is skipped with a WARNING. Empty when there is no tickets folder.\n    async def merged(self) -> Set[str]\n      BranchTicket().done(subjects) (hscaffold.module.board.branch.ticket.ticket) of `git log --format=%s <ref>` run in root. ref is origin/<development_branch> when `git rev-parse --verify --quiet origin/<development_branch>` succeeds, else <development_branch> when it exists, else no ref and an empty set (WARNING). A Git failure (SEGitError of hscaffold.core.git.exception) gives an empty set with a WARNING.\n    async def done(self) -> Set[str]\n      merged() | finished(): the one definition of done of BR-F5-08.\n  GitProcess is hscaffold.core.git.process.process.GitProcess (async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]).\n\nModule hscaffold.module.ticket.start.rule.record.record (src/hscaffold/module/ticket/start/rule/record/record.py):\n  class TicketRunRecord\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    async def started(self, ticket_id: str) -> bool\n      True when the ticket's run journal exists: JournalRecorder(state_root, ticket_id).exists(), where state_root = (await HandoffFile(root, ticket_id).folder()).parent.parent.parent, as TicketRun.initialize does. False, logged at DEBUG, when root is no Git checkout (SEGitError).\n    async def complete(self, ticket_id: str) -> bool\n      True when the journal exists, holds at least one task, and every task is JournalTaskState.INTEGRATED (hscaffold.model.engine.orchestrator.run.journal.enums). An unreadable journal (SEJournalUnreadable of hscaffold.engine.orchestrator.run.journal.exception) is logged at WARNING and gives False.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/done tests/module/ticket/start/rule/record -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/start` and `uv run ruff check src/hscaffold/module/ticket/start` are clean.",
    "interface": "Module hscaffold.module.ticket.start.rule.done.done (src/hscaffold/module/ticket/start/rule/done/done.py):\n  class DoneTickets\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    FINISHED_PUSH: ClassVar[str] = \"APPROVED\"\n    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    def finished(self) -> Set[str]\n      The IDs of the folders of <root>/docs/tickets/ whose PLAN.md push line reads APPROVED (TicketPlanFile(folder).push() == FINISHED_PUSH). An unreadable plan is skipped with a WARNING. Empty when there is no tickets folder.\n    async def merged(self) -> Set[str]\n      BranchTicket().done(subjects) (hscaffold.module.board.branch.ticket.ticket) of `git log --format=%s <ref>` run in root. ref is origin/<development_branch> when `git rev-parse --verify --quiet origin/<development_branch>` succeeds, else <development_branch> when it exists, else no ref and an empty set (WARNING). A Git failure (SEGitError of hscaffold.core.git.exception) gives an empty set with a WARNING.\n    async def done(self) -> Set[str]\n      merged() | finished(): the one definition of done of BR-F5-08.\n  GitProcess is hscaffold.core.git.process.process.GitProcess (async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]).\n\nModule hscaffold.module.ticket.start.rule.record.record (src/hscaffold/module/ticket/start/rule/record/record.py):\n  class TicketRunRecord\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    async def started(self, ticket_id: str) -> bool\n      True when the ticket's run journal exists: JournalRecorder(state_root, ticket_id).exists(), where state_root = (await HandoffFile(root, ticket_id).folder()).parent.parent.parent, as TicketRun.initialize does. False, logged at DEBUG, when root is no Git checkout (SEGitError).\n    async def complete(self, ticket_id: str) -> bool\n      True when the journal exists, holds at least one task, and every task is JournalTaskState.INTEGRATED (hscaffold.model.engine.orchestrator.run.journal.enums). An unreadable journal (SEJournalUnreadable of hscaffold.engine.orchestrator.run.journal.exception) is logged at WARNING and gives False.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "LanguagePack.mergeable_files() and the packs' mergeable files as data",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K14"
    ],
    "files": [
      "src/hscaffold/extension/pack/pack.py",
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Add the optional operation `mergeable_files()` (Proposed) to the language-pack interface. Declare the mergeable files of the Python and TypeScript packs, and those of every project, as data. Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: optional, empty by default; a new optional operation with a default keeps the interface version), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: Python `pyproject.toml`, `uv.lock`, `mkdocs.yml`; TypeScript `package.json`, `pnpm-lock.yaml`; a `README.md` and a file the engine generates, such as a code graph, in every project; a lock file is generated and written again by its command), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable). Do NOT change `src/hscaffold/extension/pack/python/python.py` or anything under `extension/pack/python/`, which ticket T7.01 holds, nor `typescript.py`: the packs declare their lists through their entries of the `pack` catalogue of `app.yaml`, as their hook sets and rules already do. In `pack.py`, add `mergeable_files()` after `tree_languages()`, not abstract and not in `OPERATIONS`, with a `Notes:` bullet saying it is optional. It reads `AppConfigFile().find(\"pack\", self.describe().id, \"mergeable-files\")`, logs at DEBUG how many it read, and validates each entry with `MergeableFile.model_validate`. In `app.yaml`, add `mergeable-files` under `pack.python` and `pack.typescript`, and a new top-level section `mergeable-files` (kebab-case keys, D38). Make the tests of task K03 pass, and keep `tests/contract/language/pack`, `tests/extension/pack` and `tests/core/config/app` passing. The interface is pinned below.\n\nInterface (the tests and the code meet on it): hscaffold.extension.pack.pack.LanguagePack gains one optional operation (not abstract, not in OPERATIONS, INTERFACE_VERSION stays \"1\"):\n  def mergeable_files(self) -> List[MergeableFile]\n    Reads AppConfigFile().find(\"pack\", self.describe().id, \"mergeable-files\") (hscaffold.core.config.app.file.AppConfigFile). Each mapping of that list is validated with MergeableFile.model_validate, in file order. Returns [] when the key is missing or holds no list. A bad entry raises the MergeableFile model exception.\n\nModels used (hscaffold.model.extension.pack.merge.file.file.MergeableFile with pattern: str, kind: MergeKind, command: Optional[str]; hscaffold.model.extension.pack.merge.enums.MergeKind with GENERATED = \"generated\", LIST = \"list\").\n\nData in src/hscaffold/conf/app.yaml:\n  pack.python.mergeable-files: [{pattern: pyproject.toml, kind: list}, {pattern: uv.lock, kind: generated, command: install}, {pattern: mkdocs.yml, kind: list}]\n  pack.typescript.mergeable-files: [{pattern: package.json, kind: list}, {pattern: pnpm-lock.yaml, kind: generated, command: install}]\n  top-level section mergeable-files (every project, whatever its packs): [{pattern: README.md, kind: list}, {pattern: .graphify, kind: generated}, {pattern: .graphify/*, kind: generated}]\n\nContract (tests/contract/language/pack/contract.py):\n  LanguagePackContract.check_mergeable_files(self, pack: LanguagePack) -> None: every item is a MergeableFile, two calls are equal, a list file names no command, and every command of a generated file is a command name of pack.commands(t) for every toolchain t of pack.describe().toolchains.",
    "done_when": "`uv run pytest tests/contract/language/pack -n 2`, `uv run pytest tests/extension/pack -n 2`, `uv run pytest tests/core/config/app -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/pack/pack.py` and `uv run ruff check src/hscaffold/extension/pack/pack.py` are clean.",
    "interface": "hscaffold.extension.pack.pack.LanguagePack gains one optional operation (not abstract, not in OPERATIONS, INTERFACE_VERSION stays \"1\"):\n  def mergeable_files(self) -> List[MergeableFile]\n    Reads AppConfigFile().find(\"pack\", self.describe().id, \"mergeable-files\") (hscaffold.core.config.app.file.AppConfigFile). Each mapping of that list is validated with MergeableFile.model_validate, in file order. Returns [] when the key is missing or holds no list. A bad entry raises the MergeableFile model exception.\n\nModels used (hscaffold.model.extension.pack.merge.file.file.MergeableFile with pattern: str, kind: MergeKind, command: Optional[str]; hscaffold.model.extension.pack.merge.enums.MergeKind with GENERATED = \"generated\", LIST = \"list\").\n\nData in src/hscaffold/conf/app.yaml:\n  pack.python.mergeable-files: [{pattern: pyproject.toml, kind: list}, {pattern: uv.lock, kind: generated, command: install}, {pattern: mkdocs.yml, kind: list}]\n  pack.typescript.mergeable-files: [{pattern: package.json, kind: list}, {pattern: pnpm-lock.yaml, kind: generated, command: install}]\n  top-level section mergeable-files (every project, whatever its packs): [{pattern: README.md, kind: list}, {pattern: .graphify, kind: generated}, {pattern: .graphify/*, kind: generated}]\n\nContract (tests/contract/language/pack/contract.py):\n  LanguagePackContract.check_mergeable_files(self, pack: LanguagePack) -> None: every item is a MergeableFile, two calls are equal, a list file names no command, and every command of a generated file is a command name of pack.commands(t) for every toolchain t of pack.describe().toolchains.",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "TicketGroup: resolve references into a group, and the group errors",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K17",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/__init__.py",
      "src/hscaffold/module/ticket/group/group.py",
      "src/hscaffold/module/ticket/group/exception/__init__.py",
      "src/hscaffold/module/ticket/group/exception/ticket_group_errors.py"
    ],
    "brief": "Create the group package: the resolver of references (a ticket, an epic, a phase, or several) into the tickets of a group, and the group's error family. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: step 2, alternative flow 1, error flow 1: an unknown reference is named and nothing starts), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: done tickets are left out), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/03-technical/repository-layout.md. Issue references of a project-management tool are not resolved here. Order the group with a topological sort on the prerequisites inside the group, breaking ties by phase then ticket number as integers. Follow AGENT.md: the error family in `ticket_group_errors.py`, base first, each with `EXIT_CODE` and an `Attributes:` docstring, re-exported by a sorted `__all__`; ERROR logged just before each raise; messages with one sentence per line, the first ending with `# noqa: E501`; `match`/`case` where a reference kind selects behaviour. Make the tests of task K09 pass. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.group.exception (__init__.py re-exports in a sorted __all__), file ticket_group_errors.py, base class first then sorted:\n  class SETicketGroupError(SETicketError)  # SETicketError of hscaffold.module.ticket.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SETicketGroupCheckoutFailed(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE\n  class SETicketGroupEmpty(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE\n  class SETicketGroupMergeConflict(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE\n  class SETicketGroupReferenceUnknown(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE\n  Each is raised as Error(cause: str, action: str), with .cause and .action.\n\nModule hscaffold.module.ticket.group.group (src/hscaffold/module/ticket/group/group.py):\n  class TicketGroup(TicketFlow)  # TicketFlow of hscaffold.module.ticket.flow\n    TICKET_REFERENCE: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    EPIC_REFERENCE: ClassVar[str] = r\"^E\\d+\\.\\d+$\"\n    PHASE_REFERENCE: ClassVar[str] = r\"^P\\d+$\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None\n    attribute left_out: List[str]  # the done members the last resolve left out, in group order\n    def is_single(self, refs: Sequence[str]) -> bool\n      True when refs holds exactly one reference and it is a ticket ID.\n    def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n      Every ticket the references name, read from Roadmap(root).rows() once. A ticket ID names that ticket. An epic such as E5.2 names every row whose epic's first word is E5.2. A phase such as P5 names every row whose ID starts with \"T5.\". Each ticket is kept once. Every prerequisite inside the group comes before the tickets that need it, otherwise the order is phase then ticket number.\n      Raises SETicketGroupEmpty when refs holds no non-blank reference. Raises SETicketGroupReferenceUnknown when a reference is malformed or names no ticket, its cause naming every unknown reference.\n    async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n      members(refs) without the done tickets of DoneTickets.done(), the done ones listed in left_out. done defaults to DoneTickets(root, self.harness().git.development_branch). Raises as members, and SETicketConfigRefused or SETicketModuleOff from harness().\n\nUsed: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None) with async done() -> Set[str] (merged on the development branch or push approved).",
    "done_when": "`uv run pytest tests/module/ticket/group/test_group.py -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/group` and `uv run ruff check src/hscaffold/module/ticket/group` are clean.",
    "interface": "Package hscaffold.module.ticket.group.exception (__init__.py re-exports in a sorted __all__), file ticket_group_errors.py, base class first then sorted:\n  class SETicketGroupError(SETicketError)  # SETicketError of hscaffold.module.ticket.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SETicketGroupCheckoutFailed(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE\n  class SETicketGroupEmpty(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE\n  class SETicketGroupMergeConflict(SETicketGroupError)  # EXIT_CODE = ExitCode.FAILURE\n  class SETicketGroupReferenceUnknown(SETicketGroupError)  # EXIT_CODE = ExitCode.USAGE\n  Each is raised as Error(cause: str, action: str), with .cause and .action.\n\nModule hscaffold.module.ticket.group.group (src/hscaffold/module/ticket/group/group.py):\n  class TicketGroup(TicketFlow)  # TicketFlow of hscaffold.module.ticket.flow\n    TICKET_REFERENCE: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    EPIC_REFERENCE: ClassVar[str] = r\"^E\\d+\\.\\d+$\"\n    PHASE_REFERENCE: ClassVar[str] = r\"^P\\d+$\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None\n    attribute left_out: List[str]  # the done members the last resolve left out, in group order\n    def is_single(self, refs: Sequence[str]) -> bool\n      True when refs holds exactly one reference and it is a ticket ID.\n    def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n      Every ticket the references name, read from Roadmap(root).rows() once. A ticket ID names that ticket. An epic such as E5.2 names every row whose epic's first word is E5.2. A phase such as P5 names every row whose ID starts with \"T5.\". Each ticket is kept once. Every prerequisite inside the group comes before the tickets that need it, otherwise the order is phase then ticket number.\n      Raises SETicketGroupEmpty when refs holds no non-blank reference. Raises SETicketGroupReferenceUnknown when a reference is malformed or names no ticket, its cause naming every unknown reference.\n    async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n      members(refs) without the done tickets of DoneTickets.done(), the done ones listed in left_out. done defaults to DoneTickets(root, self.harness().git.development_branch). Raises as members, and SETicketConfigRefused or SETicketModuleOff from harness().\n\nUsed: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None) with async done() -> Set[str] (merged on the development branch or push approved).",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "MergeableFileSet of the start rule",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K16",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/mergeable/__init__.py",
      "src/hscaffold/module/ticket/start/rule/mergeable/set.py"
    ],
    "brief": "Create the set of mergeable files the start rule consults: the every-project entries of the `mergeable-files` section of `app.yaml` (a `README.md` and the code graph), then those each configured language pack declares through `mergeable_files()`. Specifications: docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52: each pack declares its own; two kinds are mergeable in every project; a pack that declares none keeps the lock on its manifest), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01). The set reads the catalogue; it hard-codes no file name. Follow AGENT.md: one class, banners, the logger as the last constructor argument, DEBUG for each decision, a Google docstring with every section. Make the tests of task K07 pass. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.mergeable.set (src/hscaffold/module/ticket/start/rule/mergeable/set.py):\n  class MergeableFileSet\n    SECTION: ClassVar[str] = \"mergeable-files\"\n    def __init__(self, packs: Sequence[LanguagePack], app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n    def files(self) -> List[MergeableFile]\n      The every-project entries of the top-level SECTION of app.yaml (AppConfigFile().find(SECTION), each validated with MergeableFile.model_validate) first, then each pack's mergeable_files() in pack order, each entry kept once.\n    def match(self, path: str) -> Optional[MergeableFile]\n      The first file of files() whose pattern matches PurePosixPath(p).match(pattern), where p is path with \"\\\\\" written \"/\" and any trailing \"/\" removed. None when none matches.\n    def is_mergeable(self, path: str) -> bool\n      match(path) is not None.\n\nUsed: hscaffold.extension.pack.pack.LanguagePack.mergeable_files(self) -> List[MergeableFile] (reads pack.<id>.mergeable-files of app.yaml, [] when absent); hscaffold.model.extension.pack.merge.file.file.MergeableFile (pattern: str, kind: MergeKind, command: Optional[str]); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED, LIST); hscaffold.core.config.app.file.AppConfigFile.\nData in src/hscaffold/conf/app.yaml: pack.python.mergeable-files = pyproject.toml list, uv.lock generated by install, mkdocs.yml list; pack.typescript.mergeable-files = package.json list, pnpm-lock.yaml generated by install; top-level mergeable-files = README.md list, .graphify generated, .graphify/* generated.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/mergeable -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/start/rule/mergeable` and `uv run ruff check` on it are clean.",
    "interface": "Module hscaffold.module.ticket.start.rule.mergeable.set (src/hscaffold/module/ticket/start/rule/mergeable/set.py):\n  class MergeableFileSet\n    SECTION: ClassVar[str] = \"mergeable-files\"\n    def __init__(self, packs: Sequence[LanguagePack], app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n    def files(self) -> List[MergeableFile]\n      The every-project entries of the top-level SECTION of app.yaml (AppConfigFile().find(SECTION), each validated with MergeableFile.model_validate) first, then each pack's mergeable_files() in pack order, each entry kept once.\n    def match(self, path: str) -> Optional[MergeableFile]\n      The first file of files() whose pattern matches PurePosixPath(p).match(pattern), where p is path with \"\\\\\" written \"/\" and any trailing \"/\" removed. None when none matches.\n    def is_mergeable(self, path: str) -> bool\n      match(path) is not None.\n\nUsed: hscaffold.extension.pack.pack.LanguagePack.mergeable_files(self) -> List[MergeableFile] (reads pack.<id>.mergeable-files of app.yaml, [] when absent); hscaffold.model.extension.pack.merge.file.file.MergeableFile (pattern: str, kind: MergeKind, command: Optional[str]); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED, LIST); hscaffold.core.config.app.file.AppConfigFile.\nData in src/hscaffold/conf/app.yaml: pack.python.mergeable-files = pyproject.toml list, uv.lock generated by install, mkdocs.yml list; pack.typescript.mergeable-files = package.json list, pnpm-lock.yaml generated by install; top-level mergeable-files = README.md list, .graphify generated, .graphify/* generated.",
    "wave": 4
  },
  {
    "id": "K23",
    "title": "TicketCheckout and MergeableMerge",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K14",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/checkout/__init__.py",
      "src/hscaffold/module/ticket/group/checkout/checkout.py",
      "src/hscaffold/module/ticket/group/merge/__init__.py",
      "src/hscaffold/module/ticket/group/merge/merge.py"
    ],
    "brief": "Create the two parts of D52 that let tickets sharing only mergeable files run at once. `TicketCheckout` gives such a ticket its own worktree, beside the main checkout, on its own branch from the development branch, with its ticket folder copied in. `MergeableMerge` says how a mergeable file merges: a list keeps the lines both sides added, those of the development branch first, and any changed or removed line is a conflict; a generated file takes the development branch's version, then its command writes it again. Specifications: docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52, Choice and Consequences), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: its rows on `pyproject.toml` and `uv.lock`), docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md (BR-F5-05: each ticket keeps its own commit, made later by T5.10), docs/specs/03-technical/repository-layout.md. The worktree is never in the system's temporary folder, and nothing commits, merges or pushes. Every Git call goes through `GitProcess`. Follow AGENT.md: one class per file, banners, sync methods before async ones, `match`/`case` on `MergeKind`, ERROR just before each raise with the cause kept (`from error`), `encoding=\"utf-8\"` on every opened file. Make the tests of task K10 pass. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.group.checkout.checkout (src/hscaffold/module/ticket/group/checkout/checkout.py):\n  class TicketCheckout\n    FOLDER_SUFFIX: ClassVar[str] = \"-tickets\"\n    BRANCH: ClassVar[str] = \"feature/{ticket}\"\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, root: Path, ticket_id: str, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    def path(self) -> Path\n      <root.parent>/<root.name>-tickets/<ticket_id>, root resolved.\n    def branch(self) -> str\n      feature/<ticket_id>.\n    async def create(self) -> Path\n      Idempotent. When path() is already a worktree Git registers, it is returned unchanged. Otherwise runs `git worktree add -b <branch> <path> <base>`, where base is origin/<development_branch> when it exists, else <development_branch>. When the branch already exists, runs `git worktree add <path> <branch>` instead. Then copies <root>/docs/tickets/<ID>/ into the worktree when the worktree lacks it, and <root>/harness.yaml when the worktree lacks it. Never commits, and never moves the main checkout's HEAD or index.\n      Raises SETicketGroupCheckoutFailed (from the SEGitError) when Git fails.\n\nModule hscaffold.module.ticket.group.merge.merge (src/hscaffold/module/ticket/group/merge/merge.py):\n  class MergeableMerge\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def merge(self, file: MergeableFile, base: str, development: str, ticket: str) -> str\n      MergeKind.GENERATED: returns development unchanged. The caller runs file.command afterwards.\n      MergeKind.LIST: the texts are compared line by line (str.splitlines(keepends=True), difflib.SequenceMatcher against base). When the ticket or development removed or changed a line of base, raises SETicketGroupMergeConflict naming file.pattern. Otherwise returns development, with each block of lines the ticket inserted before base line i placed just before that base line in development, or at the end when i is len(base). The lines development added at the same place therefore come first. A ticket line that development already added at that place is kept once.\n\nExceptions: hscaffold.module.ticket.group.exception: SETicketGroupError(SETicketError), SETicketGroupCheckoutFailed, SETicketGroupEmpty, SETicketGroupMergeConflict, SETicketGroupReferenceUnknown, each Error(cause: str, action: str).\nModels used: hscaffold.model.extension.pack.merge.file.file.MergeableFile(pattern: str, kind: MergeKind, command: Optional[str] = None); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED = \"generated\", LIST = \"list\"). GitProcess is hscaffold.core.git.process.process.GitProcess.",
    "done_when": "`uv run pytest tests/module/ticket/group/checkout tests/module/ticket/group/merge -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/group` and `uv run ruff check src/hscaffold/module/ticket/group` are clean.",
    "interface": "Module hscaffold.module.ticket.group.checkout.checkout (src/hscaffold/module/ticket/group/checkout/checkout.py):\n  class TicketCheckout\n    FOLDER_SUFFIX: ClassVar[str] = \"-tickets\"\n    BRANCH: ClassVar[str] = \"feature/{ticket}\"\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, root: Path, ticket_id: str, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    def path(self) -> Path\n      <root.parent>/<root.name>-tickets/<ticket_id>, root resolved.\n    def branch(self) -> str\n      feature/<ticket_id>.\n    async def create(self) -> Path\n      Idempotent. When path() is already a worktree Git registers, it is returned unchanged. Otherwise runs `git worktree add -b <branch> <path> <base>`, where base is origin/<development_branch> when it exists, else <development_branch>. When the branch already exists, runs `git worktree add <path> <branch>` instead. Then copies <root>/docs/tickets/<ID>/ into the worktree when the worktree lacks it, and <root>/harness.yaml when the worktree lacks it. Never commits, and never moves the main checkout's HEAD or index.\n      Raises SETicketGroupCheckoutFailed (from the SEGitError) when Git fails.\n\nModule hscaffold.module.ticket.group.merge.merge (src/hscaffold/module/ticket/group/merge/merge.py):\n  class MergeableMerge\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def merge(self, file: MergeableFile, base: str, development: str, ticket: str) -> str\n      MergeKind.GENERATED: returns development unchanged. The caller runs file.command afterwards.\n      MergeKind.LIST: the texts are compared line by line (str.splitlines(keepends=True), difflib.SequenceMatcher against base). When the ticket or development removed or changed a line of base, raises SETicketGroupMergeConflict naming file.pattern. Otherwise returns development, with each block of lines the ticket inserted before base line i placed just before that base line in development, or at the end when i is len(base). The lines development added at the same place therefore come first. A ticket line that development already added at that place is kept once.\n\nExceptions: hscaffold.module.ticket.group.exception: SETicketGroupError(SETicketError), SETicketGroupCheckoutFailed, SETicketGroupEmpty, SETicketGroupMergeConflict, SETicketGroupReferenceUnknown, each Error(cause: str, action: str).\nModels used: hscaffold.model.extension.pack.merge.file.file.MergeableFile(pattern: str, kind: MergeKind, command: Optional[str] = None); hscaffold.model.extension.pack.merge.enums.MergeKind (GENERATED = \"generated\", LIST = \"list\"). GitProcess is hscaffold.core.git.process.process.GitProcess.",
    "wave": 4
  },
  {
    "id": "K24",
    "title": "TicketGroupPlanning and TicketGroupApproval",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K18",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/planning/__init__.py",
      "src/hscaffold/module/ticket/group/planning/planning.py",
      "src/hscaffold/module/ticket/group/approval/__init__.py",
      "src/hscaffold/module/ticket/group/approval/approval.py"
    ],
    "brief": "Create the flows of `hscaffold ticket plan <refs>` and `hscaffold ticket approve <refs>`. Plan every ticket of the group that has no plan, at once in batches, leaving out the done ones and keeping the plans already there. Then approve once, after the person confirms, every awaiting plan that passes its check. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: steps 2 to 4, alternative flow 4, error flow 2, Non-functional notes: batches within `orchestrator.max-agents`; AI involvement: no agent approves the group), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md (D33). Planning one ticket is T5.06's `TicketPlanning.plan`: call it, never copy it. A single ticket ID goes to it unchanged. Follow AGENT.md: banners, sync methods before async ones, print through the console only (never `print`), DEBUG for each decision and INFO for what was done, never the plan text in logs. Make the tests of task K11 pass. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.group.planning.planning (src/hscaffold/module/ticket/group/planning/planning.py):\n  class TicketGroupPlanning(TicketFlow)\n    BEING_WRITTEN_LINE: ClassVar[str] = \"{ticket}: plan being written\"\n    KEPT_LINE: ClassVar[str] = \"{ticket}: has a plan, kept as it is\"\n    LEFT_OUT_LINE: ClassVar[str] = \"{ticket}: done, left out\"\n    FAILED_LINE: ClassVar[str] = \"{ticket}: no plan written. {cause}\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None\n    attributes set by plan(): planned: List[str], kept: List[str], left_out: List[str], failed: List[str]\n    async def plan(self, refs: Sequence[str]) -> ExitCode\n      When TicketGroup.is_single(refs) holds, returns await TicketPlanning(root, console, adapter).plan(<the ID>) unchanged, and its errors propagate.\n      Otherwise: config = self.harness(); rows = await group.resolve(refs), whose errors propagate before any file is written; the left_out of the group is printed with LEFT_OUT_LINE. A ticket whose PLAN.md exists is kept (KEPT_LINE). The others are planned with TicketPlanning(root, console, adapter).plan(id), at most config.orchestrator.max_agents at once (asyncio.gather per batch), each announced first with BEING_WRITTEN_LINE. An SEError of one ticket is printed with FAILED_LINE, the ticket goes in failed, and the others go on. Returns ExitCode.SUCCESS when none failed, else ExitCode.FAILURE.\n\nModule hscaffold.module.ticket.group.approval.approval (src/hscaffold/module/ticket/group/approval/approval.py):\n  class TicketGroupApproval(TicketFlow)\n    QUESTION: ClassVar[str] = \"Approve the plans of {tickets}? Answer yes to approve.\"\n    YES: ClassVar[Tuple[str, ...]] = (\"y\", \"yes\")\n    NO_PLAN_PROBLEM: ClassVar[str] = \"it has no plan\"\n    STALE_PROBLEM: ClassVar[str] = \"its view is not that of its json block\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None\n    attributes set by approve(): approved: List[str], refused: Dict[str, str], kept: List[str], left_out: List[str]\n    def problem(self, ticket_id: str) -> Optional[str]\n      None when the plan passes its check. The check fails with NO_PLAN_PROBLEM without a PLAN.md, with the cause of SETicketPlanUnreadable when tasks() or waves() fails, with STALE_PROBLEM when current() is False, and with a sentence naming the paths when TicketRunGate(root, console).missing_paths(ticket_id, tasks) is not empty.\n    async def approve(self, refs: Sequence[str]) -> ExitCode\n      Resolves the group with TicketGroup.resolve (done tickets left out). An approved plan is kept. A plan with a problem goes in refused[id], is printed, and is never approved. The passing awaiting plans are asked about once with console.read(QUESTION) and approved with TicketPlanFile.approve() only on an answer in YES (case-insensitive). Any other answer, or the end of input, approves nothing. Returns ExitCode.FAILURE when any plan is refused, else ExitCode.SUCCESS.\n\nUsed: hscaffold.module.ticket.group.group.TicketGroup(root, console=None, roadmap=None, done=None, logger=None) with is_single(refs) -> bool, members(refs), async resolve(refs) -> List[RoadmapTicketRow], left_out: List[str]; hscaffold.module.ticket.plan.planning.TicketPlanning(root, console=None, adapter=None, logger=None).plan(ticket_id) -> ExitCode; hscaffold.module.ticket.plan.document.document.TicketPlanFile.approve(self) -> None (writes APPROVED in place of the status line); hscaffold.module.ticket.run.gate.gate.TicketRunGate.missing_paths(ticket_id, tasks) -> List[str]; hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown (USAGE).",
    "done_when": "`uv run pytest tests/module/ticket/group/planning tests/module/ticket/group/approval -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/group` and `uv run ruff check src/hscaffold/module/ticket/group` are clean.",
    "interface": "Module hscaffold.module.ticket.group.planning.planning (src/hscaffold/module/ticket/group/planning/planning.py):\n  class TicketGroupPlanning(TicketFlow)\n    BEING_WRITTEN_LINE: ClassVar[str] = \"{ticket}: plan being written\"\n    KEPT_LINE: ClassVar[str] = \"{ticket}: has a plan, kept as it is\"\n    LEFT_OUT_LINE: ClassVar[str] = \"{ticket}: done, left out\"\n    FAILED_LINE: ClassVar[str] = \"{ticket}: no plan written. {cause}\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None\n    attributes set by plan(): planned: List[str], kept: List[str], left_out: List[str], failed: List[str]\n    async def plan(self, refs: Sequence[str]) -> ExitCode\n      When TicketGroup.is_single(refs) holds, returns await TicketPlanning(root, console, adapter).plan(<the ID>) unchanged, and its errors propagate.\n      Otherwise: config = self.harness(); rows = await group.resolve(refs), whose errors propagate before any file is written; the left_out of the group is printed with LEFT_OUT_LINE. A ticket whose PLAN.md exists is kept (KEPT_LINE). The others are planned with TicketPlanning(root, console, adapter).plan(id), at most config.orchestrator.max_agents at once (asyncio.gather per batch), each announced first with BEING_WRITTEN_LINE. An SEError of one ticket is printed with FAILED_LINE, the ticket goes in failed, and the others go on. Returns ExitCode.SUCCESS when none failed, else ExitCode.FAILURE.\n\nModule hscaffold.module.ticket.group.approval.approval (src/hscaffold/module/ticket/group/approval/approval.py):\n  class TicketGroupApproval(TicketFlow)\n    QUESTION: ClassVar[str] = \"Approve the plans of {tickets}? Answer yes to approve.\"\n    YES: ClassVar[Tuple[str, ...]] = (\"y\", \"yes\")\n    NO_PLAN_PROBLEM: ClassVar[str] = \"it has no plan\"\n    STALE_PROBLEM: ClassVar[str] = \"its view is not that of its json block\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, logger: Optional[Logger] = None) -> None\n    attributes set by approve(): approved: List[str], refused: Dict[str, str], kept: List[str], left_out: List[str]\n    def problem(self, ticket_id: str) -> Optional[str]\n      None when the plan passes its check. The check fails with NO_PLAN_PROBLEM without a PLAN.md, with the cause of SETicketPlanUnreadable when tasks() or waves() fails, with STALE_PROBLEM when current() is False, and with a sentence naming the paths when TicketRunGate(root, console).missing_paths(ticket_id, tasks) is not empty.\n    async def approve(self, refs: Sequence[str]) -> ExitCode\n      Resolves the group with TicketGroup.resolve (done tickets left out). An approved plan is kept. A plan with a problem goes in refused[id], is printed, and is never approved. The passing awaiting plans are asked about once with console.read(QUESTION) and approved with TicketPlanFile.approve() only on an answer in YES (case-insensitive). Any other answer, or the end of input, approves nothing. Returns ExitCode.FAILURE when any plan is refused, else ExitCode.SUCCESS.\n\nUsed: hscaffold.module.ticket.group.group.TicketGroup(root, console=None, roadmap=None, done=None, logger=None) with is_single(refs) -> bool, members(refs), async resolve(refs) -> List[RoadmapTicketRow], left_out: List[str]; hscaffold.module.ticket.plan.planning.TicketPlanning(root, console=None, adapter=None, logger=None).plan(ticket_id) -> ExitCode; hscaffold.module.ticket.plan.document.document.TicketPlanFile.approve(self) -> None (writes APPROVED in place of the status line); hscaffold.module.ticket.run.gate.gate.TicketRunGate.missing_paths(ticket_id, tasks) -> List[str]; hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown (USAGE).",
    "wave": 4
  },
  {
    "id": "K28",
    "title": "READMEs of model/module/ticket and conf",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/README.md",
      "src/hscaffold/model/module/ticket/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/"
    ],
    "brief": "Update two READMEs. In `src/hscaffold/model/module/ticket/`, add the `start/` models: `StartVerdict`, `StartState` and `StartPlace`. In `src/hscaffold/conf/`, add the `mergeable-files` entries of `app.yaml`: the top-level section for every project, and `pack.python.mergeable-files` and `pack.typescript.mergeable-files` for the packs. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: `mergeable_files()` and `MergeableFile`, Proposed). Follow the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md): the root README's shape, prose on how it works, a Mermaid diagram. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Write plain British English with no em dash. Do not touch the READMEs of `src/hscaffold/model/` or `src/hscaffold/extension/pack/`, which are containers.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "StartRule: the start rule of one ticket",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K15",
      "K19",
      "K20"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/rule.py"
    ],
    "brief": "Create the start rule of BR-F5-08 with the mergeable files of D52. A ticket starts only when every prerequisite is done, its plan is approved, no open ticket or live run holds its files or areas but mergeable ones, and the machine is under its limits. A ticket that shares only mergeable files starts in its own worktree. Specifications: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: its Examples table), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md (REQ-T06-08), docs/specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md (D48), docs/specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md (D33), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09). The verified assignee (BR-F5-11, T5.23) and `--force` are not part of this rule. An area is a plan entry ending with `/`, which covers every path below it. Reuse `PlannerFacts.held` for the open tickets and `PackSet().packs(config)` for the configured packs; read each plan's files with `TicketPlanFile(...).tasks()`. Follow AGENT.md: one class, banners, sync methods before async ones, `match`/`case` on enums, DEBUG for each decision and INFO for the verdict, never the ticket text in logs. Make the tests of task K08 pass. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.start.rule.rule (src/hscaffold/module/ticket/start/rule/rule.py):\n  class StartRule\n    PLAN_REASON: ClassVar[str] = \"The plan of {ticket} is not approved.\"\n    STARTED_REASON: ClassVar[str] = \"The run of {ticket} has started before: resume it with hscaffold ticket run {ticket}.\"\n    PREREQUISITE_REASON: ClassVar[str] = \"Prerequisite {ticket} is not done.\"\n    UNMERGED_REASON: ClassVar[str] = \"Prerequisite {ticket} is finished but not merged, and shares {file}.\"\n    FILE_REASON: ClassVar[str] = \"{file} is held by {ticket}.\"\n    LIMIT_REASON: ClassVar[str] = \"The machine is over its limits.\"\n    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None\n      The defaults are LimitGate(MachineMeter(), config.orchestrator), DoneTickets(root, config.git.development_branch), MergeableFileSet(PackSet().packs(config)) (PackSet of hscaffold.module.setup.generation.pack.set) and TicketRunRecord(root).\n    def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]\n      Each (own path, held path) pair that overlaps: equal paths, or one ends with \"/\" and the other starts with it. Sorted, each pair once.\n    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict\n      group lists the IDs of the tickets of the group, and running the group tickets started by this process (row.id excluded). In order:\n      1. row.id in await done.done() gives StartVerdict(state=DONE).\n      2. await record.complete(row.id) gives state=REVIEW.\n      3. The reasons are gathered. Plan missing or not approved (TicketPlanFile(<root>/docs/tickets/<id>).approved() is False): reasons = [PLAN_REASON] and no other check. Otherwise: STARTED_REASON when await record.started(row.id) and row.id not in running. PREREQUISITE_REASON for each prerequisite not in done(), sorted. UNMERGED_REASON for each prerequisite in done.finished() but not in await done.merged() whose plan files share a mergeable file with the ticket's own plan files. The holders are PlannerFacts(root, <root>/docs/tickets).held(row.id), keeping a holder T when T is not in group, or T in running, or await record.started(T). For each kept holder, each pair of shared(own files, holder files) where either path is not mergeable gives FILE_REASON (file = own path, ticket = holder). LIMIT_REASON when limit.over_machine_limit().\n      4. Any reason gives state=HELD with the reasons. Otherwise state=READY, with place=WORKTREE when a kept holder shares only pairs whose two paths are mergeable, else place=CHECKOUT.\n\nUsed, pinned by their own tasks:\n  hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None): finished() -> Set[str]; async merged() -> Set[str]; async done() -> Set[str]\n  hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root, logger=None): async started(ticket_id) -> bool; async complete(ticket_id) -> bool\n  hscaffold.module.ticket.start.rule.mergeable.set.MergeableFileSet(packs, app=None, logger=None): files(); match(path); is_mergeable(path) -> bool\n  hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict(ticket: str, state: StartState, place: StartPlace = CHECKOUT, reasons: List[str] = [])\n  hscaffold.model.module.ticket.start.enums: StartPlace (CHECKOUT, WORKTREE), StartState (DONE, HELD, READY, REVIEW)\n  hscaffold.module.ticket.plan.fact.fact.PlannerFacts(root, tickets).held(ticket_id) -> Dict[str, List[str]]\n  hscaffold.engine.orchestrator.limit.gate.LimitGate.over_machine_limit() -> bool",
    "done_when": "`uv run pytest tests/module/ticket/start -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/start` and `uv run ruff check src/hscaffold/module/ticket/start` are clean.",
    "interface": "Module hscaffold.module.ticket.start.rule.rule (src/hscaffold/module/ticket/start/rule/rule.py):\n  class StartRule\n    PLAN_REASON: ClassVar[str] = \"The plan of {ticket} is not approved.\"\n    STARTED_REASON: ClassVar[str] = \"The run of {ticket} has started before: resume it with hscaffold ticket run {ticket}.\"\n    PREREQUISITE_REASON: ClassVar[str] = \"Prerequisite {ticket} is not done.\"\n    UNMERGED_REASON: ClassVar[str] = \"Prerequisite {ticket} is finished but not merged, and shares {file}.\"\n    FILE_REASON: ClassVar[str] = \"{file} is held by {ticket}.\"\n    LIMIT_REASON: ClassVar[str] = \"The machine is over its limits.\"\n    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None\n      The defaults are LimitGate(MachineMeter(), config.orchestrator), DoneTickets(root, config.git.development_branch), MergeableFileSet(PackSet().packs(config)) (PackSet of hscaffold.module.setup.generation.pack.set) and TicketRunRecord(root).\n    def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]\n      Each (own path, held path) pair that overlaps: equal paths, or one ends with \"/\" and the other starts with it. Sorted, each pair once.\n    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict\n      group lists the IDs of the tickets of the group, and running the group tickets started by this process (row.id excluded). In order:\n      1. row.id in await done.done() gives StartVerdict(state=DONE).\n      2. await record.complete(row.id) gives state=REVIEW.\n      3. The reasons are gathered. Plan missing or not approved (TicketPlanFile(<root>/docs/tickets/<id>).approved() is False): reasons = [PLAN_REASON] and no other check. Otherwise: STARTED_REASON when await record.started(row.id) and row.id not in running. PREREQUISITE_REASON for each prerequisite not in done(), sorted. UNMERGED_REASON for each prerequisite in done.finished() but not in await done.merged() whose plan files share a mergeable file with the ticket's own plan files. The holders are PlannerFacts(root, <root>/docs/tickets).held(row.id), keeping a holder T when T is not in group, or T in running, or await record.started(T). For each kept holder, each pair of shared(own files, holder files) where either path is not mergeable gives FILE_REASON (file = own path, ticket = holder). LIMIT_REASON when limit.over_machine_limit().\n      4. Any reason gives state=HELD with the reasons. Otherwise state=READY, with place=WORKTREE when a kept holder shares only pairs whose two paths are mergeable, else place=CHECKOUT.\n\nUsed, pinned by their own tasks:\n  hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch, git=None, logger=None): finished() -> Set[str]; async merged() -> Set[str]; async done() -> Set[str]\n  hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root, logger=None): async started(ticket_id) -> bool; async complete(ticket_id) -> bool\n  hscaffold.module.ticket.start.rule.mergeable.set.MergeableFileSet(packs, app=None, logger=None): files(); match(path); is_mergeable(path) -> bool\n  hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict(ticket: str, state: StartState, place: StartPlace = CHECKOUT, reasons: List[str] = [])\n  hscaffold.model.module.ticket.start.enums: StartPlace (CHECKOUT, WORKTREE), StartState (DONE, HELD, READY, REVIEW)\n  hscaffold.module.ticket.plan.fact.fact.PlannerFacts(root, tickets).held(ticket_id) -> Dict[str, List[str]]\n  hscaffold.engine.orchestrator.limit.gate.LimitGate.over_machine_limit() -> bool",
    "wave": 5
  },
  {
    "id": "K25",
    "title": "TicketGroupRun and its factory",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K21",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/run/__init__.py",
      "src/hscaffold/module/ticket/group/run/run.py",
      "src/hscaffold/module/ticket/group/run/factory/__init__.py",
      "src/hscaffold/module/ticket/group/run/factory/factory.py"
    ],
    "brief": "Create the runnable of `hscaffold ticket run <refs>`. It starts each approved ticket the start rule allows, in the main checkout or, when the ticket shares only mergeable files, in its own worktree. It starts each held ticket once what holds it is released, keeps going when one ticket stops, and never starts a ticket twice. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: step 6, alternative flows 2 and 4, error flows 3 to 5), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md (REQ-T06-08), docs/specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md (D33), docs/specs/05-non-functional/performance.md (NFR-PERF-07). Running one ticket is T5.07's `TicketRun`, built only through `TicketRunFactory`: never copy it. Its commit and pull request are T5.10's, out of scope. Follow AGENT.md, Lifecycle and factories: `TicketGroupRun` subclasses `AsyncRunnable` with only `initialize`, `run` and `close` and no arguments; results are read from its attributes; it is built only by `TicketGroupRunFactory(RunnableFactory[TicketGroupRun])`; `close` is safe after a failed `initialize`; `match`/`case` on `StartState` and `StartPlace`; a broad `except` only where one ticket's failure must be reported rather than end the group, logged at WARNING with `type(error).__name__`. Make the tests of task K12 pass. The interface is pinned below.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.group.run.run (src/hscaffold/module/ticket/group/run/run.py):\n  class TicketGroupRun(AsyncRunnable)  # AsyncRunnable of hscaffold.core.runnable.asynchronous; execute() runs initialize, run and close\n    POLL_INTERVAL_S: ClassVar[float] = 5.0\n    START_LINE: ClassVar[str] = \"{ticket}: started in its {place}\"\n    HELD_LINE: ClassVar[str] = \"{ticket}: held. {reasons}\"\n    LEFT_OUT_LINE: ClassVar[str] = \"{ticket}: {state}, left out\"\n    STOPPED_LINE: ClassVar[str] = \"{ticket}: stopped. {cause}\"\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n    attributes: exit_code: ExitCode (FAILURE until run() ends with no ticket stopped); started: List[str] (in start order); places: Dict[str, StartPlace]; timeline: List[Tuple[str, str]] ((\"start\" or \"end\", ticket ID), in the order they happened); held: Dict[str, List[str]] (the reasons of each ticket still held at the end); left_out: List[str] (done tickets, then tickets judged DONE or REVIEW); stopped: List[str] (tickets whose run raised or did not end with SUCCESS)\n    async def initialize(self) -> None\n      When TicketGroup.is_single(refs) holds, builds TicketRunFactory(root, id, console, adapter, limit=limit).create() for run(). Otherwise loads the configuration, resolves the group (TicketGroup.resolve: its errors, such as SETicketGroupReferenceUnknown, propagate before anything starts), and builds StartRule(root, config, limit) when rule is None. One LimitGate (limit, or LimitGate(MachineMeter(), config.orchestrator)) is shared by every ticket run.\n    async def run(self) -> None\n      Single ticket: await the TicketRun's execute() and copy its exit_code. Group: loop. Judge each pending ticket in group order with await rule.judge(row, group ids, set of running ids), adding each started ticket to running before judging the next. READY starts the ticket at once as an asyncio task: CHECKOUT in root, WORKTREE in await TicketCheckout(root, id, config.git.development_branch).create(). Either way it runs TicketRunFactory(<that root>, id, console, adapter, limit=<shared gate>).create().execute(), with START_LINE and a (\"start\", id) timeline entry. HELD records the reasons in held. DONE and REVIEW go to left_out with LEFT_OUT_LINE. When nothing runs: if a ticket is held only by StartRule.LIMIT_REASON, sleep POLL_INTERVAL_S and judge again; otherwise print HELD_LINE for each held ticket and stop. Otherwise wait for the first run to end (asyncio.wait FIRST_COMPLETED), add (\"end\", id), and record a run that raised or did not end with SUCCESS in stopped with STOPPED_LINE; the others go on. Then judge again. exit_code is SUCCESS when no ticket stopped, else FAILURE. Held tickets are reported but do not fail the run.\n    async def close(self) -> None\n      Cancels and awaits every run still going. Safe after a failed or partial initialize.\n\nModule hscaffold.module.ticket.group.run.factory.factory (src/hscaffold/module/ticket/group/run/factory/factory.py):\n  class TicketGroupRunFactory(RunnableFactory[TicketGroupRun])  # RunnableFactory of hscaffold.core.runnable.factory.factory\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> TicketGroupRun\n\nUsed, pinned by their own tasks: hscaffold.module.ticket.group.group.TicketGroup (is_single, members, async resolve, left_out); hscaffold.module.ticket.start.rule.rule.StartRule(root, config, limit=None, done=None, mergeable=None, record=None, logger=None) with async judge(row, group, running) -> StartVerdict and LIMIT_REASON; hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, ticket_id, development_branch).create() -> Path; hscaffold.model.module.ticket.start.enums.StartPlace (CHECKOUT, WORKTREE) and StartState (DONE, HELD, READY, REVIEW); hscaffold.module.ticket.run.factory.factory.TicketRunFactory(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None).create() -> TicketRun (exit_code attribute); hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown.",
    "done_when": "`uv run pytest tests/module/ticket/group/run -n 2`, `uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/group` and `uv run ruff check src/hscaffold/module/ticket/group` are clean.",
    "interface": "Module hscaffold.module.ticket.group.run.run (src/hscaffold/module/ticket/group/run/run.py):\n  class TicketGroupRun(AsyncRunnable)  # AsyncRunnable of hscaffold.core.runnable.asynchronous; execute() runs initialize, run and close\n    POLL_INTERVAL_S: ClassVar[float] = 5.0\n    START_LINE: ClassVar[str] = \"{ticket}: started in its {place}\"\n    HELD_LINE: ClassVar[str] = \"{ticket}: held. {reasons}\"\n    LEFT_OUT_LINE: ClassVar[str] = \"{ticket}: {state}, left out\"\n    STOPPED_LINE: ClassVar[str] = \"{ticket}: stopped. {cause}\"\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n    attributes: exit_code: ExitCode (FAILURE until run() ends with no ticket stopped); started: List[str] (in start order); places: Dict[str, StartPlace]; timeline: List[Tuple[str, str]] ((\"start\" or \"end\", ticket ID), in the order they happened); held: Dict[str, List[str]] (the reasons of each ticket still held at the end); left_out: List[str] (done tickets, then tickets judged DONE or REVIEW); stopped: List[str] (tickets whose run raised or did not end with SUCCESS)\n    async def initialize(self) -> None\n      When TicketGroup.is_single(refs) holds, builds TicketRunFactory(root, id, console, adapter, limit=limit).create() for run(). Otherwise loads the configuration, resolves the group (TicketGroup.resolve: its errors, such as SETicketGroupReferenceUnknown, propagate before anything starts), and builds StartRule(root, config, limit) when rule is None. One LimitGate (limit, or LimitGate(MachineMeter(), config.orchestrator)) is shared by every ticket run.\n    async def run(self) -> None\n      Single ticket: await the TicketRun's execute() and copy its exit_code. Group: loop. Judge each pending ticket in group order with await rule.judge(row, group ids, set of running ids), adding each started ticket to running before judging the next. READY starts the ticket at once as an asyncio task: CHECKOUT in root, WORKTREE in await TicketCheckout(root, id, config.git.development_branch).create(). Either way it runs TicketRunFactory(<that root>, id, console, adapter, limit=<shared gate>).create().execute(), with START_LINE and a (\"start\", id) timeline entry. HELD records the reasons in held. DONE and REVIEW go to left_out with LEFT_OUT_LINE. When nothing runs: if a ticket is held only by StartRule.LIMIT_REASON, sleep POLL_INTERVAL_S and judge again; otherwise print HELD_LINE for each held ticket and stop. Otherwise wait for the first run to end (asyncio.wait FIRST_COMPLETED), add (\"end\", id), and record a run that raised or did not end with SUCCESS in stopped with STOPPED_LINE; the others go on. Then judge again. exit_code is SUCCESS when no ticket stopped, else FAILURE. Held tickets are reported but do not fail the run.\n    async def close(self) -> None\n      Cancels and awaits every run still going. Safe after a failed or partial initialize.\n\nModule hscaffold.module.ticket.group.run.factory.factory (src/hscaffold/module/ticket/group/run/factory/factory.py):\n  class TicketGroupRunFactory(RunnableFactory[TicketGroupRun])  # RunnableFactory of hscaffold.core.runnable.factory.factory\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> TicketGroupRun\n\nUsed, pinned by their own tasks: hscaffold.module.ticket.group.group.TicketGroup (is_single, members, async resolve, left_out); hscaffold.module.ticket.start.rule.rule.StartRule(root, config, limit=None, done=None, mergeable=None, record=None, logger=None) with async judge(row, group, running) -> StartVerdict and LIMIT_REASON; hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, ticket_id, development_branch).create() -> Path; hscaffold.model.module.ticket.start.enums.StartPlace (CHECKOUT, WORKTREE) and StartState (DONE, HELD, READY, REVIEW); hscaffold.module.ticket.run.factory.factory.TicketRunFactory(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None).create() -> TicketRun (exit_code attribute); hscaffold.module.ticket.group.exception.SETicketGroupReferenceUnknown.",
    "wave": 6
  },
  {
    "id": "K26",
    "title": "hscaffold ticket plan, approve and run take references",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/command/ticket/ticket.py",
      "docs/technical/interfaces/language-pack.md"
    ],
    "brief": "Wire the group into the command line. `ticket plan` and `ticket run` take one or more references, and the new `ticket approve` takes them too. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, Trigger, and Commands and configuration: `hscaffold ticket plan|approve|run <refs>`; `ticket next` is Proposed and not built here), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). Follow AGENT.md, \"The rule that is reversed\": Typer only here, the command class holds no logic (no branch, loop, `try`, `with` or comprehension) and only calls the modules; `List` from `typing`; DEBUG log of each call, with no ticket text. Do not change `src/hscaffold/command/hscaffold.py` or `tests/command/test_hscaffold.py`, which ticket T7.01 holds. Make the tests of task K13 pass, and keep `tests/command/ticket` passing. The interface is pinned below.\n\nInterface (the tests and the code meet on it): hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand):\n  NAME, HELP, OPEN_HELP, PLAN_HELP, RUN_HELP, ID_HELP kept; added APPROVE_HELP: ClassVar[str] and REFS_HELP: ClassVar[str] = \"References of the group: tickets, epics or phases, such as T2.04 E2.1 P2.\"\n  def register(self, app: typer.Typer) -> None: the ticket group holds open, plan, approve and run.\n  def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)]) -> None: unchanged.\n  def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs)); self._leave(ctx, code)\n  def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupApproval(self._roots().project).approve(refs)); self._leave(ctx, code)\n  def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: run = TicketGroupRunFactory(self._roots().project, refs).create(); asyncio.run(run.execute()); self._leave(ctx, run.exit_code)\n  callback() still returns self.plan_ticket.\nCLI: `hscaffold ticket plan|approve|run REFS...`. One ticket ID for plan or run behaves as before T5.11. An unknown reference exits 2 (SETicketGroupReferenceUnknown, ExitCode.USAGE), names the reference, and writes and starts nothing. A plan that fails its check exits 1 for approve (ExitCode.FAILURE).\nModules called: hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning(root).plan(refs) -> ExitCode; hscaffold.module.ticket.group.approval.approval.TicketGroupApproval(root).approve(refs) -> ExitCode (asks once through the console; only y or yes approves); hscaffold.module.ticket.group.run.factory.factory.TicketGroupRunFactory(root, refs).create() -> TicketGroupRun (exit_code).",
    "done_when": "`uv run pytest tests/command/ticket -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/command/ticket` and `uv run ruff check src/hscaffold/command/ticket` are clean.",
    "interface": "hscaffold.command.ticket.ticket.TicketCommand(LifecycleCommand):\n  NAME, HELP, OPEN_HELP, PLAN_HELP, RUN_HELP, ID_HELP kept; added APPROVE_HELP: ClassVar[str] and REFS_HELP: ClassVar[str] = \"References of the group: tickets, epics or phases, such as T2.04 E2.1 P2.\"\n  def register(self, app: typer.Typer) -> None: the ticket group holds open, plan, approve and run.\n  def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)]) -> None: unchanged.\n  def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs)); self._leave(ctx, code)\n  def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: code = asyncio.run(TicketGroupApproval(self._roots().project).approve(refs)); self._leave(ctx, code)\n  def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)]) -> None: run = TicketGroupRunFactory(self._roots().project, refs).create(); asyncio.run(run.execute()); self._leave(ctx, run.exit_code)\n  callback() still returns self.plan_ticket.\nCLI: `hscaffold ticket plan|approve|run REFS...`. One ticket ID for plan or run behaves as before T5.11. An unknown reference exits 2 (SETicketGroupReferenceUnknown, ExitCode.USAGE), names the reference, and writes and starts nothing. A plan that fails its check exits 1 for approve (ExitCode.FAILURE).\nModules called: hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning(root).plan(refs) -> ExitCode; hscaffold.module.ticket.group.approval.approval.TicketGroupApproval(root).approve(refs) -> ExitCode (asks once through the console; only y or yes approves); hscaffold.module.ticket.group.run.factory.factory.TicketGroupRunFactory(root, refs).create() -> TicketGroupRun (exit_code).",
    "wave": 7
  },
  {
    "id": "K27",
    "title": "README of module/ticket: groups and the start rule",
    "agent": "doc-writer",
    "depends_on": [
      "K17",
      "K18",
      "K19",
      "K20",
      "K21",
      "K22",
      "K23",
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/ticket/.graphify/"
    ],
    "brief": "Update the README of `src/hscaffold/module/ticket/` for what this ticket adds there. That is the group (`group/`: resolve, plan, approve, run, its own worktree and the merge of mergeable files) and the start rule (`start/rule/`: done, run record, mergeable files, judge). It also covers `Roadmap.rows()` and `TicketPlanFile.approve()`. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09), docs/specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md (FL-F5-03), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md (D52), docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md (BR-F5-09). Follow the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Keep the shape of the root README and the sections in order. Explain in prose how a group is resolved and how the start rule judges a ticket, with a Mermaid diagram of the group run's loop. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`. Write plain British English with no em dash, and state nothing the code and the specifications do not. Do not touch the README of `src/hscaffold/module/`, a container.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K29",
    "title": "README of command: ticket approve and references",
    "agent": "doc-writer",
    "depends_on": [
      "K26"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update the README of `src/hscaffold/command/` for the new `hscaffold ticket approve <refs>` and for `ticket plan` and `ticket run` taking references (tickets, epics, phases, several at once). Say that one ticket ID behaves as before, and that an unknown reference exits 2. Specifications: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09, Trigger and Commands), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08). Follow the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`. Tickets T3.37 and T7.01 also change this README. Keep their text, and add only this ticket's lines. Write plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
