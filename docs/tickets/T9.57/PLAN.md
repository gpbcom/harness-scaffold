# 🎫 T9.57: The start rule and groups

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)
- [📏 BR-F5-17](../../specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md)
- [📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [Parity checklist](../../technical/parity.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.57 brings the bootstrap harness's start-rule and group improvements into the engine. It is planned as 26 tasks:
- **Wave 1:** 12 test-writer tasks. One of them removes the six strict xfail marks of the parity tests.
- **Models:** two config sections, `tickets` (`max-running`, `pilots`) and `rules.efficiency` (`required-before-next-phase`).
- **Start-rule classes:** three new ones under `module/ticket/start/rule/`. They are `area/StartArea` (area lock and root-file row), `checkout/StartCheckout` (a checkout behind a merged prerequisite) and `phase/StartPhaseGate` (efficiency report gate).
- **StartRule:** wired with those three, plus public `paths`/`conflicts` and a forced start logged in PROGRESS.md.
- **Groups:** issue references in `TicketGroup`, and two new classes under `module/ticket/group/`: `choice/TicketStartChoice` (largest set, most work after first, cap) and `pilot/TicketPilots`.
- **TicketGroupRun and its factory:** they use all of the above, with `force` and `pilots`.
- **Command:** `ticket run --force --no-pilots`.
- **Documents:** the `module/ticket` and `model/core/config` READMEs, `docs/technical/configuration.md`, and `docs/technical/parity.md` rows turned to carried.

New tests go in sub-folders where a folder is at the five-file limit: `tests/module/ticket/start/rule/rule/` and `tests/command/ticket/`. No container README, `.graphify/` folder or `importers.yaml` is owned by any task.

## 🧐 Assumptions

- BR-F5-16 and BR-F5-17 are proposed. `--no-pilots`, `tickets.pilots` (on by default), `tickets.max-running` and the order by work after a ticket are Proposed. The ticket takes them as written.
- The roadmap row's paths are `module/ticket/start/`, `module/ticket/group/` and their tests. The command options, the configuration keys, any model, the parity tests and `docs/technical/parity.md` are outside them. The plan lists each file it changes there.
- The parity rows the ticket turns are read from D63 and the roadmap row: `TKT-16`, `TKT-20`, `TKT-30` and `tickets-check`. The rows of `tickets-list`, `tickets-setup` and `.claude/scripts/tickets/tickets.py` (done, next and watch) are not taken, since the roadmap row does not name them and no P9 row names them either.
- `tests/e2e/parity/start/` also holds `xfail` tests that no checklist row names (the largest set, a checkout behind its prerequisites, a start checked without starting, the pilot tickets). The ticket removes the mark of each one its behaviour makes pass, since the marks are strict.
- The pilot test calls `hscaffold ticket pilots`, which I-T01-01 does not list, while REQ-T04-12 gives the pilots to `board gantt --pilots` (T9.58). The ticket adds no `ticket pilots` command, and leaves that test marked.
- The specifications do not define a "kind of area". The most conservative reading is the behaviour of the bootstrap harness's `roadmap_gantt.py pilots`. T9.57 and T9.58 need no ticket of each other, so the group run cannot count on T9.58's code.
- The start rule across several people's machines (UC-F9-04) is not named by the roadmap row and is not changed.
- The areas of a ticket are the paths between backticks in its roadmap row's `where`, the same reading PlannerFacts already makes. A path ending with `/`, or naming an existing folder, is a folder. Any other path, a root file such as `mkdocs.yml` included, is one file. BR-F5-08's "areas come from the language packs and the layout" is read this way. The packs still contribute through their mergeable files only, and no pack is given an area hook.
- A row whose `where` names no backticked path locks no area beyond its plan files. The bootstrap's "lock every area" (`*`) for prose is not carried, since it would hold every existing sample ticket.
- BR-F5-16's check runs only for prerequisites merged on the development branch. It reads the newest commit of `origin/<branch>`, else `<branch>`, whose subject names the prerequisite, and asks whether it is an ancestor of HEAD of the folder the ticket would start in. That folder is the main checkout, or the ticket's existing worktree. A worktree not yet made comes from the development branch, so it holds the merge. The command named is `hscaffold board prune --rebase-live`, as BR-F5-16's examples write it.
- The efficiency gate looks only at the phase just before the ticket's own (P<n-1>). That phase is done when it holds at least one ticket and each one is done. Its tickets are its roadmap IDs together with its done IDs, so a project with no readable roadmap still has a gate. The gate applies whether or not the ticket's plan is approved, as the assignee reason does. The command named is `hscaffold rule efficiency check --phase P<n>`, from UC-F7-06.
- `tickets.max-running`, `tickets.pilots` and `rules.efficiency.required-before-next-phase` are new config models: `TicketsConfig` as a new top-level `tickets` section, and `RuleEfficiencyConfig` under `rules`. Both are optional and absent unless written, so existing harness.yaml files and dumps are unchanged. `rules.efficiency.dir` is not added, since nothing in the engine reads it yet.
- A "kind of area" (not defined by the specifications) is the first path segment of a folder area. Files and `docs/` have no kind, as the bootstrap's documents have none. Pilots apply only when a reference of the group is a whole phase `P<n>`. While any new kind has no merged ticket, only the pilots may start. The pilot is chosen as the bootstrap's PilotFinder chooses it: depth in the phase, then fewest areas, then lowest ID.
- The order "the one with the most work after it in the ticket graph" (Proposed) counts the roadmap tickets that need a ticket, directly or transitively. Ties keep the group order. A ready ticket left out of the largest set only by an overlap stays pending without a held line, and the next pass holds it through the file lock.
- An issue reference is `#<id>` or a `KEY-<n>` key, resolved through the board register's `tool_id` to its record's roadmap ID. That ID may be a ticket, an epic or a phase. A missing board file means the reference is unknown.
- A forced start writes one PROGRESS.md event per held reason, through `StartRule.force`, and only when the start goes ahead. Assignee refusals stay unforceable, and done tickets are left out before force applies.
- `tests/module/ticket/start/rule/rule/` and `tests/command/ticket/` are at five Python files, so the new tests go in sub-folders there (`area/`, `checkout/`, `phase/`, `conflict/`, `force/`, `run/`). `tests/module/ticket/group/run/` would pass five, so its new tests go in `start/`.
- The parity tests of `ticket check`, `ticket pilots`, `ticket list`, `ticket setup` and `done`/`next`/`watch` keep their xfail marks, as TICKET.md's assumptions say. Only the six tests this ticket makes pass are unmarked.
- The container READMEs (`src/hscaffold/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/command/README.md`) are left to the run. No task touches a `.graphify/` folder.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | 8 of 12 |
| 2 | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K19](#k19), [K20](#k20) | 6 of 6 |
| 3 | [K17](#k17), [K21](#k21), [K25](#k25) | 3 of 3 |
| 4 | [K18](#k18) | 1 of 1 |
| 5 | [K22](#k22) | 1 of 1 |
| 6 | [K23](#k23) | 1 of 1 |
| 7 | [K24](#k24), [K26](#k26), [K27](#k27) | 3 of 3 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the tickets configuration section | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K02](#k02) Tests of the rules.efficiency configuration section | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K03](#k03) Tests of the area of a ticket | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K04](#k04) Tests of a checkout behind a merged prerequisite | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K05](#k05) Tests of the start gate on a phase's efficiency report | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K06](#k06) Tests of the start rule's area lock, checkout check, phase gate, conflicts and forced start | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K07](#k07) Tests of issue references in a group | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K08](#k08) Tests of the choice of the largest set of tickets | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K09](#k09) Tests of the pilot tickets of a new phase | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K10](#k10) Tests of the group run: largest set, pilots, cap and --force | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K11](#k11) Tests of the --force and --no-pilots options of ticket run | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K12](#k12) Remove the xfail marks of the parity tests this ticket makes pass | 🧪 test-writer | none | [K19](#k19), [K18](#k18), [K22](#k22), [K23](#k23), [K26](#k26) |
| 2 | [K13](#k13) The tickets configuration section | 🐍 implementer | [K01](#k01) | [K25](#k25), [K22](#k22) |
| 2 | [K14](#k14) The rules.efficiency configuration section | 🐍 implementer | [K02](#k02) | [K17](#k17), [K25](#k25), [K18](#k18) |
| 2 | [K15](#k15) The area of a ticket for the start rule | 🐍 implementer | [K03](#k03) | [K21](#k21), [K18](#k18), [K24](#k24) |
| 2 | [K16](#k16) The check of a checkout behind a merged prerequisite | 🐍 implementer | [K04](#k04) | [K18](#k18), [K24](#k24) |
| 2 | [K19](#k19) Issue references in a group | 🐍 implementer | [K07](#k07), [K12](#k12) | [K24](#k24), [K26](#k26) |
| 2 | [K20](#k20) The choice of the largest set of tickets | 🐍 implementer | [K08](#k08) | [K22](#k22), [K24](#k24) |
| 3 | [K17](#k17) The start gate on a done phase's efficiency report | 🐍 implementer | [K05](#k05), [K14](#k14) | [K18](#k18), [K24](#k24) |
| 3 | [K21](#k21) The pilot tickets of a new phase | 🐍 implementer | [K09](#k09), [K15](#k15) | [K22](#k22), [K24](#k24) |
| 3 | [K25](#k25) README of the configuration models and the configuration page | 📝 doc-writer | [K13](#k13), [K14](#k14) | none |
| 4 | [K18](#k18) The start rule: area lock, checkout check, phase gate, conflicts and logged forced starts | 🐍 implementer | [K06](#k06), [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | [K22](#k22), [K24](#k24), [K26](#k26) |
| 5 | [K22](#k22) The group run: largest set, pilots, cap and --force | 🐍 implementer | [K10](#k10), [K12](#k12), [K13](#k13), [K18](#k18), [K20](#k20), [K21](#k21) | [K23](#k23), [K24](#k24), [K26](#k26) |
| 6 | [K23](#k23) The --force and --no-pilots options of ticket run | 🐍 implementer | [K11](#k11), [K12](#k12), [K22](#k22) | [K24](#k24), [K26](#k26), [K27](#k27) |
| 7 | [K24](#k24) README of the ticket module | 📝 doc-writer | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23) | none |
| 7 | [K26](#k26) Turn the parity rows of TKT-16, TKT-20, TKT-30 and tickets-check to carried | 📝 doc-writer | [K12](#k12), [K18](#k18), [K19](#k19), [K22](#k22), [K23](#k23) | none |
| 7 | [K27](#k27) Document the --force and --no-pilots options of ticket run in the user manual | 📝 doc-writer | [K23](#k23) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the tickets configuration section"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the rules.efficiency configuration section"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the area of a ticket"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of a checkout behind a merged prerequisite"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the start gate on a phase's efficiency report"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the start rule's area lock, checkout check, phase gate, conflicts and forced start"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of issue references in a group"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the choice of the largest set of tickets"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the pilot tickets of a new phase"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the group run: largest set, pilots, cap and --force"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of the --force and --no-pilots options of ticket run"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Remove the xfail marks of the parity tests this ticket makes pass"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The tickets configuration section"]:::implementer
    K14["K14 · 🐍 implementer<br/>The rules.efficiency configuration section"]:::implementer
    K15["K15 · 🐍 implementer<br/>The area of a ticket for the start rule"]:::implementer
    K16["K16 · 🐍 implementer<br/>The check of a checkout behind a merged prerequisite"]:::implementer
    K19["K19 · 🐍 implementer<br/>Issue references in a group"]:::implementer
    K20["K20 · 🐍 implementer<br/>The choice of the largest set of tickets"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The start gate on a done phase's efficiency report"]:::implementer
    K21["K21 · 🐍 implementer<br/>The pilot tickets of a new phase"]:::implementer
    K25["K25 · 📝 doc-writer<br/>README of the configuration models and the configuration page"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K18["K18 · 🐍 implementer<br/>The start rule: area lock, checkout check, phase gate, conflicts and logged forced starts"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K22["K22 · 🐍 implementer<br/>The group run: largest set, pilots, cap and --force"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K23["K23 · 🐍 implementer<br/>The --force and --no-pilots options of ticket run"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K24["K24 · 📝 doc-writer<br/>README of the ticket module"]:::doc_writer
    K26["K26 · 📝 doc-writer<br/>Turn the parity rows of TKT-16, TKT-20, TKT-30 and tickets-check to carried"]:::doc_writer
    K27["K27 · 📝 doc-writer<br/>Document the --force and --no-pilots options of ticket run in the user manual"]:::doc_writer
  end
  K01 --> K13
  K02 --> K14
  K03 --> K15
  K04 --> K16
  K07 --> K19
  K12 --> K19
  K08 --> K20
  K05 --> K17
  K14 --> K17
  K09 --> K21
  K15 --> K21
  K13 --> K25
  K14 --> K25
  K06 --> K18
  K12 --> K18
  K14 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  K10 --> K22
  K12 --> K22
  K13 --> K22
  K18 --> K22
  K20 --> K22
  K21 --> K22
  K11 --> K23
  K12 --> K23
  K22 --> K23
  K15 --> K24
  K16 --> K24
  K17 --> K24
  K18 --> K24
  K19 --> K24
  K20 --> K24
  K21 --> K24
  K22 --> K24
  K23 --> K24
  K12 --> K26
  K18 --> K26
  K19 --> K26
  K22 --> K26
  K23 --> K26
  K23 --> K27
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the tickets configuration section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/ticket/test_config.py`
- `tests/model/core/config/harness/config/test_tickets.py`

**Done when:** `uv run pytest --collect-only tests/model/core/config/ticket/test_config.py tests/model/core/config/harness/config/test_tickets.py` collects every test. The tests fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes on the new files.

**Brief:**

~~~~text
Write the tests of the new `tickets` section of harness.yaml, which holds the team's cap on tickets at once (`tickets.max-running`) and the pilot switch (`tickets.pilots`, on by default), as docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable) state, carried by docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

- `tests/model/core/config/ticket/test_config.py`: one `TestTicketsConfig` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Bad values are parametrised: `max-running` 0, -1, `True`, "2"; `pilots` "yes", 1. Use the kebab-case keys.
- `tests/model/core/config/harness/config/test_tickets.py`: one `TestHarnessConfigTickets` class. A harness mapping without `tickets` gives `tickets is None`. A mapping with `tickets: {max-running: 2, pilots: false}` gives a `TicketsConfig`. An unknown key under `tickets` raises `SEHarnessConfigUnknownKey`. Build the base mapping the way `tests/model/core/config/harness/config/test_config.py` does.

Assert the specific exceptions. Write no `__init__.py`. Follow the Tests section of AGENT.md.

Interface (the tests and the code meet on it): Module `src/hscaffold/model/core/config/ticket/config.py`:

```python
class TicketsConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection (extra forbidden, frozen, kebab-case aliases)
    SECTION: ClassVar[str] = "tickets"
    MAX_RUNNING_MIN: ClassVar[int] = 1
    max_running: Optional[int] = Field(default=None, description=...)  # file key "max-running"; None means no cap
    pilots: bool = Field(default=True, description=...)                # file key "pilots"

    @field_validator("max_running", mode="before")
    def validate_max_running(cls, value: JsonValue) -> Optional[int]
        # None -> None; an int (never a bool) >= MAX_RUNNING_MIN -> the int; anything else raises SETicketsConfigInvalidMaxRunning

    @field_validator("pilots", mode="before")
    def validate_pilots(cls, value: JsonValue) -> bool
        # None -> True; a bool -> the bool; anything else raises SETicketsConfigInvalidPilots

    @model_serializer(mode="wrap")
    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]
        # the dump, leaving out "max-running" while it is None
```

Module `src/hscaffold/model/core/config/ticket/exception/tickets_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/ticket/exception/__init__.py` (import from `hscaffold.model.core.config.ticket.exception`):

```python
class SEInvalidTicketsConfigException(SEInvalidModelException)  # hscaffold.core.exception
class SETicketsConfigInvalidMaxRunning(SEInvalidTicketsConfigException)
class SETicketsConfigInvalidPilots(SEInvalidTicketsConfigException)
# each is built as Exc(cause: str, action: str), like the neighbouring config exceptions
```

Module `src/hscaffold/model/core/config/harness/config/config.py`, `HarnessConfig` gains:

```python
tickets: Optional[TicketsConfig] = Field(default=None, description="The tickets section, absent unless written.")  # key "tickets"

@field_validator("tickets", mode="before")
def validate_tickets(cls, value: JsonValue) -> Union[JsonValue, TicketsConfig]  # None -> None, else the value, which TicketsConfig validates
```

An unknown key under `tickets` raises `SEHarnessConfigUnknownKey` (`hscaffold.model.core.config.harness.config.exception`), through `HarnessSection`.
~~~~

### <a id="k02"></a>K02: Tests of the rules.efficiency configuration section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/rule/efficiency/test_config.py`
- `tests/model/core/config/rule/test_efficiency.py`

**Done when:** `uv run pytest --collect-only tests/model/core/config/rule/efficiency/test_config.py tests/model/core/config/rule/test_efficiency.py` collects every test. They fail only for the interface not yet built. `uv run pytest tests/convention -n 2` passes on them.

**Brief:**

~~~~text
Write the tests of the new `rules.efficiency` section of harness.yaml, whose key `required-before-next-phase` (true by default) turns on the start gate on a done phase's efficiency report. See docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08).

- `tests/model/core/config/rule/efficiency/test_config.py`: one `TestRuleEfficiencyConfig` class with the six model tests of AGENT.md. Bad values are parametrised: "yes", 1, [] for `required-before-next-phase`.
- `tests/model/core/config/rule/test_efficiency.py`: one `TestRulesConfigEfficiency` class:
  - `RulesConfig.model_validate({})` has `efficiency is None` and `requires_efficiency_report is True`.
  - `{"efficiency": {"required-before-next-phase": False}}` gives `requires_efficiency_report is False`.
  - The dump of a `RulesConfig` without `efficiency` holds no `efficiency` key.
  - An unknown key under `efficiency` raises `SEHarnessConfigUnknownKey`.

Assert the specific exceptions. No `__init__.py`.

Interface (the tests and the code meet on it): Module `src/hscaffold/model/core/config/rule/efficiency/config.py`:

```python
class RuleEfficiencyConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection
    SECTION: ClassVar[str] = "rules.efficiency"
    required_before_next_phase: bool = Field(default=True, description=...)  # file key "required-before-next-phase"

    @field_validator("required_before_next_phase", mode="before")
    def validate_required_before_next_phase(cls, value: JsonValue) -> bool
        # None -> True; a bool -> the bool; anything else raises SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase
```

Module `src/hscaffold/model/core/config/rule/efficiency/exception/rule_efficiency_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/rule/efficiency/exception/__init__.py` (import from `hscaffold.model.core.config.rule.efficiency.exception`):

```python
class SEInvalidRuleEfficiencyConfigException(SEInvalidModelException)  # hscaffold.core.exception
class SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase(SEInvalidRuleEfficiencyConfigException)
# built as Exc(cause: str, action: str)
```

Module `src/hscaffold/model/core/config/rule/config.py`, `RulesConfig` gains:

```python
efficiency: Optional[RuleEfficiencyConfig] = Field(default=None, description="The efficiency report section.")  # key "efficiency"

@field_validator("efficiency", mode="before")
def validate_efficiency(cls, value: Union[JsonValue, RuleEfficiencyConfig]) -> Union[JsonValue, RuleEfficiencyConfig]  # None stays None, else the value

# serialize_section also leaves out "efficiency" while it is None

@property
def requires_efficiency_report(self) -> bool  # efficiency.required_before_next_phase, True when efficiency is None
```

An unknown key under `efficiency` raises `SEHarnessConfigUnknownKey`, through `HarnessSection`.
~~~~

### <a id="k03"></a>K03: Tests of the area of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/area/test_area.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/start/rule/area/test_area.py` collects the tests. They fail only because `StartArea` is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/module/ticket/start/rule/area/test_area.py`, one `TestStartArea` class, for the areas the start rule locks. The specification pages are:
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: the area lock, and the row "A ticket whose area names a file at the repository root (`mkdocs.yml`) locks that file only");
- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);
- docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

Build rows with `a_row` of `tests/module/ticket/start/rule/rule/helpers.py`, using `model_copy(update={"where": ...})`, in a `tmp_path` root. Write the roadmap with `write_roadmap` of `tests/module/ticket/group/run/helpers.py` when a test needs `held`.

Cases:
- A `where` with no backticks gives `[]`.
- `` `backend/x/` `` gives `["backend/x/"]`.
- `` `backend/x` `` with that folder on disk gives `["backend/x/"]`.
- `` `mkdocs.yml`, `docs/` `` gives `["docs/", "mkdocs.yml"]`, and `mkdocs.yml` stays one file.
- Backslashes and a leading `./` are normalised.
- `*` and empty items are skipped.
- Paths come back sorted and once each.
- `held` of an unknown ticket, or with no roadmap, gives `[]` and raises nothing.

Also assert, with `StartRule.shared` (built with `a_rule` of the helpers), that `mkdocs.yml` overlaps `mkdocs.yml` only, never `docs/index.md`.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/area/area.py`:

```python
class StartArea:
    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None
        # roadmap: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None

    def paths(self, row: RoadmapTicketRow) -> List[str]
        # the areas of the row (hscaffold.model.module.ticket.row.row.RoadmapTicketRow): each path between backticks
        # in row.where (PlannerFacts.WHERE_PATH); "\\" -> "/", a leading "./" removed, empty items and "*" skipped.
        # A path ending with "/", or naming an existing folder below root, is a folder written with one trailing "/"
        # ("backend/x" on disk -> "backend/x/"). Any other path, a file at the repository root such as "mkdocs.yml"
        # included, is kept as written: exactly one file. Sorted, each once.

    def held(self, ticket_id: str) -> List[str]
        # paths() of the roadmap row of ticket_id; [] when the roadmap has no such row or cannot be read
        # (WARNING logged). Never raises.
```

Nothing is raised. Two paths overlap as `StartRule.shared` (`hscaffold.module.ticket.start.rule.rule.StartRule`) says: equal, or a folder path ending with "/" and a path below it. So "mkdocs.yml" overlaps only "mkdocs.yml".
~~~~

### <a id="k04"></a>K04: Tests of a checkout behind a merged prerequisite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/checkout/test_checkout.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/start/rule/checkout/test_checkout.py` collects. The tests fail only because `StartCheckout` is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/module/ticket/start/rule/checkout/test_checkout.py`, one `TestStartCheckout` class, for docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16), within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Use real Git repositories in `tmp_path`: `a_repository` and `merge` of `tests/module/ticket/start/rule/rule/helpers.py`, and `git` of `tests/module/ticket/run/helpers.py`. Skip when git is not on the PATH. Cases:
- A prerequisite merged and held by HEAD is not missing.
- `merge` then `update-ref refs/remotes/origin/develop HEAD` then `reset -q --soft HEAD~1`: the prerequisite is missing from the root, and `merge_commit` gives the origin commit.
- A worktree added from `origin/develop` after the merge holds it.
- A prerequisite with no merge commit (closed issue, or finished with nothing merged) is never missing.
- No prerequisite gives `[]`.
- A folder that is no Git checkout gives `[]` and raises nothing.

The tests must pass on Windows, macOS and Linux: use `Path`, never shell strings.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/checkout/checkout.py`:

```python
class StartCheckout:
    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
        # git: hscaffold.core.git.process.process.GitProcess, a new one when None

    async def merge_commit(self, ticket_id: str) -> Optional[str]
        # the full SHA of the newest commit of origin/<development_branch>, else of the local <development_branch>,
        # whose subject names ticket_id (hscaffold.module.board.branch.ticket.ticket.BranchTicket().of_subject).
        # None when there is no such ref or commit, or when Git fails (SEGitError caught, WARNING logged).

    async def missing(self, prerequisites: Sequence[str], folder: Path) -> List[str]
        # the prerequisites, sorted, whose merge commit exists and is not an ancestor of HEAD in folder
        # (git merge-base --is-ancestor <sha> HEAD run in folder exits non-zero).
        # A prerequisite with no merge commit is never missing.
        # A folder that is no Git checkout gives [] with a WARNING. Never raises.
```
~~~~

### <a id="k05"></a>K05: Tests of the start gate on a phase's efficiency report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/phase/test_phase.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/start/rule/phase/test_phase.py` collects. The tests fail only because `StartPhaseGate` is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/module/ticket/start/rule/phase/test_phase.py`, one `TestStartPhaseGate` class. It tests the start gate of docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06: "The start rule refuses the tickets of the next phase until the report is valid") and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), carried by D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). For the rows of the parity checklist, read docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19).

Reuse what `tests/e2e/parity/progress/test_efficiency.py` builds: its valid `REPORT` text, `EfficiencyReportFile(root).write`, `a_repository` / `merge` / `a_row` of `tests/module/ticket/start/rule/rule/helpers.py`, and `write_roadmap` of `tests/module/ticket/group/run/helpers.py` when a roadmap is needed. Cases:
- `previous("T2.01") == "P1"`, and `previous("T0.05") is None`.
- With no roadmap, done {T1.01} and no report, `reason(T2.01)` names `P1`, holds "efficiency" and names `hscaffold rule efficiency check --phase P1`.
- With a valid report written, `reason` is `None`.
- A report that fails the check gives the reason.
- A previous phase with a ticket not done gives `None`.
- A ticket of phase 1 with no phase-0 ticket gives `None`.
- `required=False` gives `None`.
- `tickets` merges roadmap IDs and done IDs of the phase, sorted.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/phase/phase.py`:

```python
class StartPhaseGate:
    REASON: ClassVar[str] = "Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}."

    def __init__(
        self,
        root: Path,
        required: bool = True,
        roadmap: Optional[Roadmap] = None,               # hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None
        report: Optional[EfficiencyReportFile] = None,   # hscaffold.module.rule.efficiency.report.report.EfficiencyReportFile, EfficiencyReportFile(root) when None
        reader: Optional[PhaseFactsReader] = None,       # hscaffold.module.rule.efficiency.fact.fact.PhaseFactsReader, PhaseFactsReader(root) when None
        logger: Optional[Logger] = None,
    ) -> None

    def previous(self, ticket_id: str) -> Optional[str]
        # "T2.01" -> "P1"; a phase-0 ticket -> None

    def tickets(self, phase: str, done: Set[str]) -> List[str]
        # the roadmap IDs of the phase (Roadmap.ids(); none when the roadmap cannot be read, WARNING logged)
        # together with the IDs of done that belong to the phase; once each, sorted by ticket number

    async def valid(self, phase: str) -> bool
        # True when the report exists (report.exists(phase)) and
        # EfficiencyReportCheck(root, TerminalConsole(), reader).findings(report.read(phase), await reader.read(phase)) == [].
        # Any error of hscaffold.module.rule.efficiency.exception raised while reading gives False, with a WARNING.

    async def reason(self, row: RoadmapTicketRow, done: Set[str]) -> Optional[str]
        # None when required is False, the row has no previous phase, the previous phase has no ticket or a ticket
        # not in done, or its report is valid; else REASON.format(phase=<previous phase>). Never raises.
```
~~~~

### <a id="k06"></a>K06: Tests of the start rule's area lock, checkout check, phase gate, conflicts and forced start

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/rule/area/test_area.py`
- `tests/module/ticket/start/rule/rule/checkout/test_checkout.py`
- `tests/module/ticket/start/rule/rule/phase/test_phase.py`
- `tests/module/ticket/start/rule/rule/conflict/test_conflict.py`
- `tests/module/ticket/start/rule/rule/force/test_progress.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/start/rule/rule` collects every test. The new ones fail only because the interface is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write the tests of what `StartRule.judge`, `conflicts` and `force` add. `tests/module/ticket/start/rule/rule/` already holds five Python files, so each new class goes in a sub-folder, one `Test<Subject>` class per file. The specification pages are:
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);
- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);
- docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06);
- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Use the helpers of `tests/module/ticket/start/rule/rule/helpers.py` and `tests/module/ticket/group/run/helpers.py` (`a_project`, `merge`, `begin_journal`, `a_rule`), as `tests/e2e/parity/start/test_rule.py` does.

The files:
- `area/test_area.py` (`TestStartRuleArea`):
  - A running T1.01 on `backend/x/a.py` holds a T1.02 whose area is `` `backend/x/` `` (FILE_REASON).
  - A T1.02 whose area is `` `mkdocs.yml` `` is not held by a running ticket on `docs/index.md`, and is held by one whose plan holds `mkdocs.yml`.
  - The areas of a running holder's roadmap row hold an overlapping plan file.
- `checkout/test_checkout.py` (`TestStartRuleCheckout`):
  - A merged prerequisite that HEAD lacks gives `BEHIND_REASON` naming it and `hscaffold board prune --rebase-live`.
  - A checkout that holds the merge, no prerequisite, or a prerequisite done by being finished with nothing merged: ready.
- `phase/test_phase.py` (`TestStartRulePhase`):
  - A T2.01 whose P1 is done without a report is held by `StartPhaseGate.REASON`, even without a plan.
  - With `rules.efficiency.required-before-next-phase` false, it is not.
- `conflict/test_conflict.py` (`TestStartRuleConflicts`):
  - `paths(row)` gives plan files and areas.
  - `conflicts` gives the pairs (T1.01, T1.02) and (T1.01, T1.03) for T1.01 (a, b), T1.02 (a) and T1.03 (b).
  - Tickets sharing only `README.md` do not conflict.
- `force/test_progress.py` (`TestStartRuleForcedProgress`):
  - `force` on a ticket held by a prerequisite returns `[]` and writes one `FORCED_EVENT` per reason in `docs/tickets/<ID>/PROGRESS.md` (read with `TicketProgressFile(folder).events()`).

The tests must pass on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/rule.py`, class `StartRule` (no base class):

```python
BEHIND_REASON: ClassVar[str] = "The checkout lacks the merge of prerequisite {ticket}. Bring it up to date with hscaffold board prune --rebase-live."
FORCED_EVENT: ClassVar[str] = "Started with --force past: {reason}"
# PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON, UNMERGED_REASON, FILE_REASON, LIMIT_REASON and TICKETS_FOLDER are unchanged

def __init__(
    self, root: Path, config: HarnessConfig,
    limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None,
    mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None,
    assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None,
    areas: Optional[StartArea] = None,          # StartArea(root) when None
    checkout: Optional[StartCheckout] = None,   # StartCheckout(root, config.git.development_branch) when None
    phase: Optional[StartPhaseGate] = None,     # StartPhaseGate(root, config.rules.requires_efficiency_report if config.rules else True) when None
    logger: Optional[Logger] = None,
) -> None
# attributes: areas (StartArea), checkout (StartCheckout), phase (StartPhaseGate)

def paths(self, row: RoadmapTicketRow) -> List[str]
    # public, replaces _paths: the sorted plan files and areas.paths(row), once each

def conflicts(self, rows: Sequence[RoadmapTicketRow]) -> List[Tuple[str, str]]
    # one (earlier ID, later ID) pair, in the order of rows, for each two rows whose paths() share a pair
    # (shared()) that is not mergeable on both sides (mergeable.is_mergeable); a row with no conflict is in no
    # pair (no public method returns a dictionary)

def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]  # unchanged
def unforceable(self, verdict: StartVerdict) -> List[str]                            # unchanged

def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]
    # as before; when the returned list is empty it also adds, through
    # TicketProgressFile(root / "docs/tickets" / row.id).add_event (the file created first when missing),
    # one event FORCED_EVENT.format(reason=reason) for each reason of the verdict

async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict
    # as before, plus:
    # - paths(row) (plan files and areas) are locked against each kept holder's plan files and areas.held(holder):
    #   FILE_REASON.format(file=<own path>, ticket=<holder>) for each blocking path
    # - each prerequisite that is merged (done.merged()) and that checkout.missing(...) finds missing from the folder
    #   the ticket would start in adds BEHIND_REASON.format(ticket=<prerequisite>). The folder is root for
    #   StartPlace.CHECKOUT; for StartPlace.WORKTREE it is the ticket's existing worktree
    #   (hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, row.id, development branch) path) when
    #   it exists, else none is judged
    # - await phase.reason(row, done) is added when not None, whether or not the plan is approved, as the assignee reason is
```

Collaborators:
- `StartArea` (`hscaffold.module.ticket.start.rule.area.area`): `paths(row) -> List[str]`, `held(ticket_id) -> List[str]`.
- `StartCheckout` (`hscaffold.module.ticket.start.rule.checkout.checkout`): `async merge_commit(ticket_id) -> Optional[str]`, `async missing(prerequisites, folder) -> List[str]`.
- `StartPhaseGate` (`hscaffold.module.ticket.start.rule.phase.phase`):
  - `REASON` = "Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.";
  - `async reason(row, done) -> Optional[str]`.
- `RulesConfig.requires_efficiency_report -> bool` (`hscaffold.model.core.config.rule.config`).
~~~~

### <a id="k07"></a>K07: Tests of issue references in a group

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/group/test_issue.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/group/test_issue.py` collects. The tests fail only for the missing issue references. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/module/ticket/group/test_issue.py`, one `TestTicketGroupIssue` class. It tests that a group may be named by an issue reference of the project-management tool, as docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: "`<refs>` is `T2.04`, `E2.1`, `P2` or an issue reference of the project-management tool") and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08) say, carried by D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Build the roadmap with `init_repository` of `tests/module/ticket/group/planning/helpers.py`. Write the board register with `BoardFile(root).write(BoardRegister(items=[BoardRecord(...)]))`, as `tests/e2e/parity/start/test_group.py` does. Cases:
- `members(["#12"])` names T1.01 when a ticket record has `tool_id` "12".
- A Jira-like key `DEMO-7` names its record's ticket.
- An epic record's issue names the epic's tickets.
- `issue("#12")` gives the roadmap ID.
- `issue("#99")` gives `None`.
- `members(["#99"])` raises `SETicketGroupReferenceUnknown`, whose message names `#99`.
- With no board file, `members(["#12"])` raises `SETicketGroupReferenceUnknown`.
- `is_single(["#12"])` is `False`.
- Mixed references (`["#12", "T1.02"]`) name both once.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/group.py`, class `TicketGroup(TicketFlow)`:

```python
ISSUE_REFERENCE: ClassVar[str] = r"^(#[A-Za-z0-9][A-Za-z0-9-]*|[A-Z][A-Z0-9]*-\d+)$"
# TICKET_REFERENCE, EPIC_REFERENCE and PHASE_REFERENCE are unchanged, and are tried first

def __init__(
    self, root: Path,
    console: Optional[TerminalConsole] = None,
    roadmap: Optional[Roadmap] = None,
    done: Optional[DoneTickets] = None,
    board: Optional[BoardFile] = None,   # hscaffold.module.board.board.file.file.BoardFile, BoardFile(root) when None
    logger: Optional[Logger] = None,
) -> None

def issue(self, reference: str) -> Optional[str]
    # the roadmap_id of the board record (BoardRegister.items, BoardRecord.tool_id) whose tool_id equals the
    # reference without its leading "#"; None when no record holds it or the board file is missing or unreadable
    # (WARNING). Never raises.

def is_single(self, refs: Sequence[str]) -> bool  # unchanged: True only for one T reference

def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]
    # as before; an issue reference names what its record's roadmap ID names (a ticket, an epic or a phase).
    # Raises SETicketGroupEmpty when no reference is given, and SETicketGroupReferenceUnknown
    # (hscaffold.module.ticket.group.exception) when a reference is malformed, names no ticket, or is an issue
    # reference no record holds; the message names each unknown reference

async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]  # unchanged, through members
```
~~~~

### <a id="k08"></a>K08: Tests of the choice of the largest set of tickets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/group/choice/test_choice.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/group/choice/test_choice.py` collects. The tests fail only because `TicketStartChoice` is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/module/ticket/group/choice/test_choice.py`, one `TestTicketStartChoice` class, for docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17: the largest set, the one with the most work after it in the ticket graph first, `tickets.max-running`) within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Build rows with `a_row` of `tests/module/ticket/start/rule/rule/helpers.py`. Use `pytest.mark.parametrize` for the cases of one behaviour.

`largest`:
- T1.01 conflicting with T1.02 and T1.03 gives [T1.02, T1.03].
- Five tickets, two conflicting, gives four.
- A conflict named on one side holds both ways.
- Unknown IDs in conflicts are ignored.
- Among equal sets, the earliest in the given order wins.
- `cap=2` keeps the first two.
- `cap=0` gives [].
- `[]` gives [].

`order` (the work after a ticket is counted from `rows`):
- A chain T1.01 <- T1.02 <- T1.03 orders T1.01, T1.02, T1.03 whatever the given order.
- A diamond counts each dependent once.
- A cycle ends.
- Ties keep the given order.
- An ID with no row counts 0.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/choice/choice.py`:

```python
class TicketStartChoice:
    def __init__(self, logger: Optional[Logger] = None) -> None

    def order(self, tickets: Sequence[str], rows: Sequence[RoadmapTicketRow]) -> List[str]
        # the tickets, most work after them first: the work after a ticket is the number of distinct rows of rows
        # that need it, directly or through others, by row.prerequisites, counted by a private helper
        # (_work_after, never public: no public method returns a dictionary); a cycle is tolerated and ends;
        # ties keep the given order; an ID with no row counts 0

    def largest(self, tickets: Sequence[str], conflicts: Sequence[Tuple[str, str]], cap: Optional[int] = None) -> List[str]
        # the largest set of tickets no two of which conflict (each pair conflicts both ways, in either order; IDs
        # not in tickets are ignored), the earliest in the given order among the largest, returned in the given
        # order; then only its first cap tickets when cap is not None (cap <= 0 gives []). Never raises.
```
~~~~

### <a id="k09"></a>K09: Tests of the pilot tickets of a new phase

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/group/pilot/test_pilot.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/group/pilot/test_pilot.py` collects. The tests fail only because `TicketPilots` is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/module/ticket/group/pilot/test_pilot.py`, one `TestTicketPilots` class, for the pilots of docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17), within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md: "a new phase is rehearsed first by one pilot ticket per new kind of area").

Build rows with `a_row` of `tests/module/ticket/start/rule/rule/helpers.py` plus `model_copy(update={"where": "`frontend/app/`"})`, in a `tmp_path` root.

`kind`:
- `frontend/app/` gives "frontend".
- `docs/` gives "".
- `mkdocs.yml` gives "".
- `src/a.py` gives "".

`pilots`:
- A phase opening `frontend/` and `infra/`, kinds no earlier row has: one pilot per kind, the ticket with the fewest prerequisites in the phase. Ties go to the fewest areas, then the lowest number.
- A kind already in an earlier phase gives no pilot.
- A kind with a merged ticket gives no pilot.
- Every kind rehearsed gives [].
- Pilot IDs are sorted and given once each.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/pilot/pilot.py`:

```python
class TicketPilots:
    UNKINDED: ClassVar[Tuple[str, ...]] = ("docs",)

    def __init__(self, root: Path, areas: Optional[StartArea] = None, logger: Optional[Logger] = None) -> None
        # areas: hscaffold.module.ticket.start.rule.area.area.StartArea, StartArea(root) when None

    def kind(self, area: str) -> str
        # the first segment of a folder area ("frontend/backoffice/" -> "frontend"); "" for a file area (no
        # trailing "/"), a root file, or a folder whose first segment is in UNKINDED

    def kinds(self, row: RoadmapTicketRow) -> Set[str]
        # the kinds of areas.paths(row), "" left out

    def pilots(self, phase_rows: Sequence[RoadmapTicketRow], earlier_rows: Sequence[RoadmapTicketRow], merged: Set[str]) -> List[str]
        # the new kinds are the kinds of phase_rows that no row of earlier_rows has; a new kind is rehearsed once a
        # phase row of that kind is in merged. For each kind not rehearsed, its pilot is the phase row of that kind
        # with the fewest prerequisites of the phase before it along its longest chain, then the fewest areas, then
        # the lowest (phase, number). Returns the pilot IDs once each, sorted by (phase, number); [] when every new
        # kind is rehearsed. Never raises.
```
~~~~

### <a id="k10"></a>K10: Tests of the group run: largest set, pilots, cap and --force

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/group/run/start/test_largest.py`
- `tests/module/ticket/group/run/start/test_pilot.py`
- `tests/module/ticket/group/run/start/test_cap.py`
- `tests/module/ticket/group/run/start/test_force.py`
- `tests/module/ticket/group/run/factory/test_factory.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/group/run` collects every test. The new ones fail only because the interface is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write the tests of how `TicketGroupRun` starts its tickets. The specification pages are:
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, `--force`);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16, a forced start logs the missing prerequisite);
- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);
- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Run real groups as `tests/module/ticket/group/run/test_run.py` and `tests/e2e/parity/start/test_rule.py` do: `a_project` / `overlapped` of `tests/module/ticket/group/run/helpers.py`, `StandInWorkerAdapter`, and `a_console` / `a_limit` of `tests/module/ticket/run/helpers.py`, with `asyncio.run(run.execute())`. Edit `harness.yaml` through `HarnessConfigFile` for the `tickets` section.

The files:
- `start/test_largest.py` (`TestGroupRunLargestSet`):
  - T1.01 (a, b), T1.02 (a), T1.03 (b): `started` is [T1.02, T1.03], and they overlap in time.
  - With T1.01 needed by two other tickets of the roadmap, T1.01 is taken first.
  - Running again starts nothing twice.
- `start/test_pilot.py` (`TestGroupRunPilots`):
  - A group `P1` whose tickets open `frontend/` (areas in the roadmap `where`) starts only the pilot. The others are held with `PILOT_REASON`.
  - With `pilots=False`, or `tickets.pilots: false`, or refs that are an epic, the largest set starts.
- `start/test_cap.py` (`TestGroupRunCap`):
  - Three free tickets and `tickets.max-running: 2`: never more than two run at once (timeline).
  - A ticket left out by the cap is held with `CAP_REASON` when it is never started.
- `start/test_force.py` (`TestGroupRunForce`):
  - With `force=True`, a ticket held by a missing prerequisite starts, is in `forced`, and its PROGRESS.md holds the `FORCED_EVENT` of `StartRule`.
  - A done ticket is still left out.
  - A ticket refused by the assignee condition never starts.
  - The one-ticket path is forced the same way.
- `factory/test_factory.py`: keep its tests, and add that `force` and `pilots` reach the run built by `create()`.

The tests must pass on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/run/run.py`, class `TicketGroupRun(AsyncRunnable)`:

```python
PILOT_REASON: ClassVar[str] = "The pilot tickets of the phase start first: {pilots}."
CAP_REASON: ClassVar[str] = "The team's cap of {cap} tickets at once is reached."
FORCED_LINE: ClassVar[str] = "{ticket}: forced past {count} reasons"
# POLL_INTERVAL_S, START_LINE, HELD_LINE, LEFT_OUT_LINE and STOPPED_LINE are unchanged

def __init__(
    self, root: Path, refs: Sequence[str],
    console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None,
    limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None,
    rule: Optional[StartRule] = None, host: Optional[GitHostAdapter] = None,
    assignee: Optional[TicketAssignee] = None,
    force: bool = False,
    pilots: bool = True,
    choice: Optional[TicketStartChoice] = None,   # hscaffold.module.ticket.group.choice.choice, a new one when None
    pilot: Optional[TicketPilots] = None,         # hscaffold.module.ticket.group.pilot.pilot, TicketPilots(root) when None
    logger: Optional[Logger] = None,
) -> None
# new attributes: force (bool), pilots (bool), choice (TicketStartChoice), pilot (TicketPilots),
#                 forced (List[str], the tickets started past held reasons, in start order)
# unchanged attributes: started, places, timeline, held, left_out, stopped, finished, exit_code
```

A pass of a group:
1. Every pending ticket is judged against `set(self.runs)`. DONE and REVIEW are left out.
2. A HELD ticket:
   - with `force`, `rule.force(row, verdict)`; when it returns [], the ticket starts in `StartPlace.CHECKOUT` and goes to `forced`, and `FORCED_LINE` is printed;
   - otherwise it is held with its reasons, and with the refusals when forced.
3. Pilots are on when `self.pilots` and (`config.tickets is None` or `config.tickets.pilots`), and a reference is a phase `P<n>`. Then `pilot.pilots(group.members(["P<n>"]), <roadmap rows of earlier phases>, await rule.done.merged())`. When it is not empty, each ready ticket that is no pilot is held with `PILOT_REASON.format(pilots=", ".join(pilots))`.
4. The ready tickets are ordered by `choice.order(ids, <every roadmap row>)`.
5. `choice.largest(order, rule.conflicts(<ready rows>), cap)` chooses the set. `cap` is `config.tickets.max_running - len(self.runs)` when `max_running` is set, else `None`.
6. Each chosen ticket is judged again against `set(self.runs)` and started at its verdict's place.
7. A ready ticket left out only by the cap is held with `CAP_REASON.format(cap=max_running)`. One left out by an overlap stays pending, unreported.

One ticket (`is_single`) takes no pilot and no cap. With `force`, its held reasons go through `rule.force`, and it runs when that returns []. A done ticket never runs by force.

Module `src/hscaffold/module/ticket/group/run/factory/factory.py`:

```python
class TicketGroupRunFactory(RunnableFactory[TicketGroupRun]):
    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, force: bool = False, pilots: bool = True, logger: Optional[Logger] = None) -> None
    def create(self) -> TicketGroupRun  # passes force and pilots by keyword
```

Used from the start rule:
- `StartRule.force`;
- `StartRule.conflicts(rows) -> List[Tuple[str, str]]`;
- `StartRule.FORCED_EVENT` = "Started with --force past: {reason}";
- `StartRule.PREREQUISITE_REASON`.

Configuration: `HarnessConfig.tickets: Optional[TicketsConfig]`, whose fields are `max_running: Optional[int]` and `pilots: bool`.
~~~~

### <a id="k11"></a>K11: Tests of the --force and --no-pilots options of ticket run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/command/ticket/run/test_option.py`

**Done when:** `uv run pytest --collect-only tests/command/ticket/run/test_option.py` collects. The tests fail only because the options are missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/command/ticket/run/test_option.py`, one `TestTicketRunOptions` class. `tests/command/ticket/` already holds five Python files, so the test goes in a sub-folder. It tests the command line of docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md (I-T01-01: `ticket run` with `--force`), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: `--force`) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17: `--no-pilots`). The layer rule of docs/specs/03-technical/repository-layout.md applies: `command/` holds no logic.

Like `test_the_person_can_force_a_run_from_the_command_line` of `tests/e2e/parity/start/test_rule.py`, read `typer.main.get_command(HscaffoldCommand().application())`. Assert that:
- `ticket run` has the `--force` and `--no-pilots` flags, both false by default;
- their help texts are `TicketCommand.FORCE_HELP` and `NO_PILOTS_HELP`;
- `hscaffold ticket run --help` lists both, run with `typer.testing.CliRunner`.

Reuse the fixtures of `tests/command/ticket/conftest.py` where they fit. Write no `__init__.py`.

Interface (the tests and the code meet on it): Module `src/hscaffold/command/ticket/ticket.py`, class `TicketCommand(LifecycleCommand)`:

```python
FORCE_HELP: ClassVar[str] = "Start the held tickets on your word, the problems logged in their PROGRESS.md, never a done ticket or one you are not the verified assignee of."
NO_PILOTS_HELP: ClassVar[str] = "Start the largest set of tickets at once, with no pilot ticket first."

def run_ticket(
    self,
    ctx: typer.Context,
    refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)],
    force: Annotated[bool, typer.Option("--force", help=TicketCommand.FORCE_HELP)] = False,
    no_pilots: Annotated[bool, typer.Option("--no-pilots", help=TicketCommand.NO_PILOTS_HELP)] = False,
) -> None
    # calls TicketGroupRunFactory(self._roots().project, refs, force=force, pilots=not no_pilots).create(),
    # runs it with asyncio.run(run.execute()), and leaves with run.exit_code
```

`TicketGroupRunFactory` (`hscaffold.module.ticket.group.run.factory.factory`) is built as `(root, refs, console=None, adapter=None, limit=None, force: bool = False, pilots: bool = True, logger=None)`.
~~~~

### <a id="k12"></a>K12: Remove the xfail marks of the parity tests this ticket makes pass

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19), [K18](#k18), [K22](#k22), [K23](#k23), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/start/test_rule.py`
- `tests/e2e/parity/start/test_group.py`
- `tests/e2e/parity/progress/test_efficiency.py`

**Done when:** The six marks are gone and the other marks stay. `uv run ruff check tests/e2e/parity` passes. `uv run pytest tests/convention -n 2` passes. Once K18, K19, K22 and K23 are integrated, `uv run pytest tests/e2e/parity -n 2` passes.

**Brief:**

Remove the strict `xfail` marks of the parity tests whose behaviour T9.57 builds. These are the rows `TKT-16`, `TKT-20`, `TKT-30` and `tickets-check` of docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19), from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). The behaviour is in:
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);
- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);
- docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06).

Remove the mark, and change nothing else in the test bodies, from:
- `tests/e2e/parity/start/test_rule.py`:
  - `test_two_tickets_of_one_area_do_not_run_in_the_same_checkout`;
  - `test_the_largest_set_of_tickets_that_share_no_file_starts`;
  - `test_a_checkout_without_a_merged_prerequisite_does_not_start_the_ticket`;
  - `test_the_person_can_force_a_run_from_the_command_line`.
- `tests/e2e/parity/start/test_group.py`: `test_an_issue_number_names_its_ticket`.
- `tests/e2e/parity/progress/test_efficiency.py`: `test_a_done_phase_without_its_report_holds_the_next_phase`.

Keep these marked, since T9.57 does not build them (see the ticket's assumptions):
- `test_a_start_can_be_checked_without_starting` (`ticket check`);
- `test_the_pilot_tickets_of_a_new_phase_are_listed` (`ticket pilots`);
- `ticket list`, `ticket setup`, and `done`/`next`/`watch`.

Drop each import left unused.

Interface (the tests and the code meet on it): These tests use the following interfaces, built by other tasks:
- `StartRule.judge(row, group, running) -> StartVerdict` and `StartRule.PREREQUISITE_REASON` (`hscaffold.module.ticket.start.rule.rule`). `judge` holds a ticket whose area overlaps a running ticket's files, and a ticket whose checkout lacks a merged prerequisite. It also adds `StartPhaseGate.REASON`, which holds "efficiency", for a ticket of the phase after a done phase that has no valid report.
- `TicketGroupRun(root, refs, console=..., adapter=..., limit=...)` with its `started` attribute. It starts the largest set.
- `TicketGroup(root).members(["#12"])`. It names the ticket of the board record whose `tool_id` is "12".
- `hscaffold ticket run`, with a `--force` option (`TicketCommand.run_ticket`).

### <a id="k13"></a>K13: The tickets configuration section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K25](#k25), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/ticket/__init__.py`
- `src/hscaffold/model/core/config/ticket/config.py`
- `src/hscaffold/model/core/config/ticket/exception/__init__.py`
- `src/hscaffold/model/core/config/ticket/exception/tickets_config_exceptions.py`
- `src/hscaffold/model/core/config/harness/config/config.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/core/config` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Build the `tickets` section of harness.yaml, `tickets.max-running` and `tickets.pilots`, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17, Configurable) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable) state, from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Then add it to `HarnessConfig`.

Follow the Models rules of AGENT.md (D37) and the shape of `src/hscaffold/model/core/config/rule/budget/` and its exceptions:
- `Field(description=...)` on every field;
- validators `validate_<field>` with `mode="before"` and no `@classmethod`;
- a bool is rejected where a number is expected;
- messages as the `exception-and-log-messages` skill says;
- the model never logs;
- exceptions re-exported in a sorted `__all__`.

The tests are K01's: `tests/model/core/config/ticket/test_config.py` and `tests/model/core/config/harness/config/test_tickets.py`.

Interface (the tests and the code meet on it): Module `src/hscaffold/model/core/config/ticket/config.py`:

```python
class TicketsConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection (extra forbidden, frozen, kebab-case aliases)
    SECTION: ClassVar[str] = "tickets"
    MAX_RUNNING_MIN: ClassVar[int] = 1
    max_running: Optional[int] = Field(default=None, description=...)  # file key "max-running"; None means no cap
    pilots: bool = Field(default=True, description=...)                # file key "pilots"

    @field_validator("max_running", mode="before")
    def validate_max_running(cls, value: JsonValue) -> Optional[int]
        # None -> None; an int (never a bool) >= MAX_RUNNING_MIN -> the int; anything else raises SETicketsConfigInvalidMaxRunning

    @field_validator("pilots", mode="before")
    def validate_pilots(cls, value: JsonValue) -> bool
        # None -> True; a bool -> the bool; anything else raises SETicketsConfigInvalidPilots

    @model_serializer(mode="wrap")
    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]
        # the dump, leaving out "max-running" while it is None
```

Module `src/hscaffold/model/core/config/ticket/exception/tickets_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/ticket/exception/__init__.py` (import from `hscaffold.model.core.config.ticket.exception`):

```python
class SEInvalidTicketsConfigException(SEInvalidModelException)  # hscaffold.core.exception
class SETicketsConfigInvalidMaxRunning(SEInvalidTicketsConfigException)
class SETicketsConfigInvalidPilots(SEInvalidTicketsConfigException)
# each is built as Exc(cause: str, action: str), like the neighbouring config exceptions
```

Module `src/hscaffold/model/core/config/harness/config/config.py`, `HarnessConfig` gains:

```python
tickets: Optional[TicketsConfig] = Field(default=None, description="The tickets section, absent unless written.")  # key "tickets"

@field_validator("tickets", mode="before")
def validate_tickets(cls, value: JsonValue) -> Union[JsonValue, TicketsConfig]  # None -> None, else the value, which TicketsConfig validates
```

An unknown key under `tickets` raises `SEHarnessConfigUnknownKey` (`hscaffold.model.core.config.harness.config.exception`), through `HarnessSection`.
~~~~

### <a id="k14"></a>K14: The rules.efficiency configuration section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K17](#k17), [K25](#k25), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/rule/efficiency/__init__.py`
- `src/hscaffold/model/core/config/rule/efficiency/config.py`
- `src/hscaffold/model/core/config/rule/efficiency/exception/__init__.py`
- `src/hscaffold/model/core/config/rule/efficiency/exception/rule_efficiency_config_exceptions.py`
- `src/hscaffold/model/core/config/rule/config.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/core/config` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Build the `rules.efficiency` section with its key `required-before-next-phase` (true by default), the switch of the start gate of docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Add it to `RulesConfig` with the property `requires_efficiency_report`.

Follow the Models rules of AGENT.md and the shape of `src/hscaffold/model/core/config/rule/budget/`. Extend `RulesConfig.serialize_section` so that an unset `efficiency` is left out of the dump. The tests are K02's: `tests/model/core/config/rule/efficiency/test_config.py` and `tests/model/core/config/rule/test_efficiency.py`. The existing tests of `tests/model/core/config/rule/` must still pass.

Interface (the tests and the code meet on it): Module `src/hscaffold/model/core/config/rule/efficiency/config.py`:

```python
class RuleEfficiencyConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection
    SECTION: ClassVar[str] = "rules.efficiency"
    required_before_next_phase: bool = Field(default=True, description=...)  # file key "required-before-next-phase"

    @field_validator("required_before_next_phase", mode="before")
    def validate_required_before_next_phase(cls, value: JsonValue) -> bool
        # None -> True; a bool -> the bool; anything else raises SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase
```

Module `src/hscaffold/model/core/config/rule/efficiency/exception/rule_efficiency_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/rule/efficiency/exception/__init__.py` (import from `hscaffold.model.core.config.rule.efficiency.exception`):

```python
class SEInvalidRuleEfficiencyConfigException(SEInvalidModelException)  # hscaffold.core.exception
class SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase(SEInvalidRuleEfficiencyConfigException)
# built as Exc(cause: str, action: str)
```

Module `src/hscaffold/model/core/config/rule/config.py`, `RulesConfig` gains:

```python
efficiency: Optional[RuleEfficiencyConfig] = Field(default=None, description="The efficiency report section.")  # key "efficiency"

@field_validator("efficiency", mode="before")
def validate_efficiency(cls, value: Union[JsonValue, RuleEfficiencyConfig]) -> Union[JsonValue, RuleEfficiencyConfig]  # None stays None, else the value

# serialize_section also leaves out "efficiency" while it is None

@property
def requires_efficiency_report(self) -> bool  # efficiency.required_before_next_phase, True when efficiency is None
```

An unknown key under `efficiency` raises `SEHarnessConfigUnknownKey`, through `HarnessSection`.
~~~~

### <a id="k15"></a>K15: The area of a ticket for the start rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K21](#k21), [K18](#k18), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/area/__init__.py`
- `src/hscaffold/module/ticket/start/rule/area/area.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/area -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Build `StartArea`, which reads the areas a ticket locks from its roadmap row, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08) states:
- the area lock;
- "A ticket whose area names a file at the repository root (`mkdocs.yml`) locks that file only, never the folders of the area's other paths".

The lock serves docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Read the paths between backticks with `PlannerFacts.WHERE_PATH` (`hscaffold.module.ticket.plan.fact.fact`), and the rows with `Roadmap` (`hscaffold.module.ticket.opening.roadmap.roadmap`). In `held`, catch the exceptions `Roadmap` raises for a missing or unreadable roadmap (`hscaffold.module.ticket.exception`).

Follow AGENT.md: one class, banners, Google docstrings, the logger as the last argument, every function logging at its levels, no module constants. The tests are K03's: `tests/module/ticket/start/rule/area/test_area.py`.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/area/area.py`:

```python
class StartArea:
    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None
        # roadmap: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None

    def paths(self, row: RoadmapTicketRow) -> List[str]
        # the areas of the row (hscaffold.model.module.ticket.row.row.RoadmapTicketRow): each path between backticks
        # in row.where (PlannerFacts.WHERE_PATH); "\\" -> "/", a leading "./" removed, empty items and "*" skipped.
        # A path ending with "/", or naming an existing folder below root, is a folder written with one trailing "/"
        # ("backend/x" on disk -> "backend/x/"). Any other path, a file at the repository root such as "mkdocs.yml"
        # included, is kept as written: exactly one file. Sorted, each once.

    def held(self, ticket_id: str) -> List[str]
        # paths() of the roadmap row of ticket_id; [] when the roadmap has no such row or cannot be read
        # (WARNING logged). Never raises.
```

Nothing is raised. Two paths overlap as `StartRule.shared` (`hscaffold.module.ticket.start.rule.rule.StartRule`) says: equal, or a folder path ending with "/" and a path below it. So "mkdocs.yml" overlaps only "mkdocs.yml".
~~~~

### <a id="k16"></a>K16: The check of a checkout behind a merged prerequisite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K18](#k18), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/checkout/__init__.py`
- `src/hscaffold/module/ticket/start/rule/checkout/checkout.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/checkout -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Build `StartCheckout`, which tells which merged prerequisites a checkout lacks, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) states, within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Run Git through `GitProcess`:
- `probe(arguments, folder) -> (code, output)`;
- `call(arguments, folder) -> str`;
- it raises `SEGitError` (`hscaffold.core.git.exception`).

Pick the reference as `DoneTickets._ref` does (`origin/<branch>`, else `<branch>`), and read each subject's ticket with `BranchTicket().of_subject` (`hscaffold.module.board.branch.ticket.ticket`). Never use a shell. The code must work on Windows, macOS and Linux.

Follow AGENT.md: async methods after the sync ones, logging, docstrings. The tests are K04's: `tests/module/ticket/start/rule/checkout/test_checkout.py`.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/checkout/checkout.py`:

```python
class StartCheckout:
    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
        # git: hscaffold.core.git.process.process.GitProcess, a new one when None

    async def merge_commit(self, ticket_id: str) -> Optional[str]
        # the full SHA of the newest commit of origin/<development_branch>, else of the local <development_branch>,
        # whose subject names ticket_id (hscaffold.module.board.branch.ticket.ticket.BranchTicket().of_subject).
        # None when there is no such ref or commit, or when Git fails (SEGitError caught, WARNING logged).

    async def missing(self, prerequisites: Sequence[str], folder: Path) -> List[str]
        # the prerequisites, sorted, whose merge commit exists and is not an ancestor of HEAD in folder
        # (git merge-base --is-ancestor <sha> HEAD run in folder exits non-zero).
        # A prerequisite with no merge commit is never missing.
        # A folder that is no Git checkout gives [] with a WARNING. Never raises.
```
~~~~

### <a id="k19"></a>K19: Issue references in a group

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07), [K12](#k12) | [K24](#k24), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/group.py`

**Done when:** `uv run pytest tests/module/ticket/group/test_issue.py tests/module/ticket/group/test_group.py tests/e2e/parity/start/test_group.py -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/group` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Let `TicketGroup` resolve an issue reference of the project-management tool to the ticket, epic or phase its board record names, as docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08) say, from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Read the register with `BoardFile(root).read()` (`hscaffold.module.board.board.file.file`, giving a `BoardRegister` whose `items` are `BoardRecord`s with `roadmap_id` and `tool_id`). Catch its errors for a missing or unreadable file, and treat them as "no record". Branch on the reference kind with `match`/`case`, as `_named` does. Update the action text of `SETicketGroupReferenceUnknown` to name issue references too, and remove the class's Notes bullet that says issue references are not resolved.

The tests are K07's (`tests/module/ticket/group/test_issue.py`) and the parity test `test_an_issue_number_names_its_ticket` of `tests/e2e/parity/start/test_group.py` (K12). Every existing test of `tests/module/ticket/group/` must still pass.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/group.py`, class `TicketGroup(TicketFlow)`:

```python
ISSUE_REFERENCE: ClassVar[str] = r"^(#[A-Za-z0-9][A-Za-z0-9-]*|[A-Z][A-Z0-9]*-\d+)$"
# TICKET_REFERENCE, EPIC_REFERENCE and PHASE_REFERENCE are unchanged, and are tried first

def __init__(
    self, root: Path,
    console: Optional[TerminalConsole] = None,
    roadmap: Optional[Roadmap] = None,
    done: Optional[DoneTickets] = None,
    board: Optional[BoardFile] = None,   # hscaffold.module.board.board.file.file.BoardFile, BoardFile(root) when None
    logger: Optional[Logger] = None,
) -> None

def issue(self, reference: str) -> Optional[str]
    # the roadmap_id of the board record (BoardRegister.items, BoardRecord.tool_id) whose tool_id equals the
    # reference without its leading "#"; None when no record holds it or the board file is missing or unreadable
    # (WARNING). Never raises.

def is_single(self, refs: Sequence[str]) -> bool  # unchanged: True only for one T reference

def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]
    # as before; an issue reference names what its record's roadmap ID names (a ticket, an epic or a phase).
    # Raises SETicketGroupEmpty when no reference is given, and SETicketGroupReferenceUnknown
    # (hscaffold.module.ticket.group.exception) when a reference is malformed, names no ticket, or is an issue
    # reference no record holds; the message names each unknown reference

async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]  # unchanged, through members
```
~~~~

### <a id="k20"></a>K20: The choice of the largest set of tickets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K22](#k22), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/choice/__init__.py`
- `src/hscaffold/module/ticket/group/choice/choice.py`
- `tests/module/ticket/group/choice/test_choice.py`

**Done when:** `uv run pytest tests/module/ticket/group/choice -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/group` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Build `TicketStartChoice`, which chooses the largest set of tickets that can run together, the one with the most work after it in the ticket graph first, capped by the team, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17) states, within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

The bootstrap's `StartChoice.largest` (`.claude/scripts/bootstrap_harness/tickets/group/start_choice.py`) is the reference: a branch-and-bound search on bitmasks that keeps the earliest largest set. Write it in the engine's style:
- its recursive helper is a private method whose Notes mark it as running for every event;
- no module-level code;
- `typing` generics;
- logging at each level.

The tests are K08's: `tests/module/ticket/group/choice/test_choice.py`. This task now owns that file too (plan change, TKT-11): rewrite its `work_after` and `order` tests for `order(tickets, rows)`, and its `largest` tests for conflicts given as pairs, as the interface below says. The rest of K08's cases stay. `uv run pytest tests/convention -n 2` must pass, `public-raw-dict` included.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/choice/choice.py`:

```python
class TicketStartChoice:
    def __init__(self, logger: Optional[Logger] = None) -> None

    def order(self, tickets: Sequence[str], rows: Sequence[RoadmapTicketRow]) -> List[str]
        # the tickets, most work after them first: the work after a ticket is the number of distinct rows of rows
        # that need it, directly or through others, by row.prerequisites, counted by a private helper
        # (_work_after, never public: no public method returns a dictionary); a cycle is tolerated and ends;
        # ties keep the given order; an ID with no row counts 0

    def largest(self, tickets: Sequence[str], conflicts: Sequence[Tuple[str, str]], cap: Optional[int] = None) -> List[str]
        # the largest set of tickets no two of which conflict (each pair conflicts both ways, in either order; IDs
        # not in tickets are ignored), the earliest in the given order among the largest, returned in the given
        # order; then only its first cap tickets when cap is not None (cap <= 0 gives []). Never raises.
```
~~~~

### <a id="k17"></a>K17: The start gate on a done phase's efficiency report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K14](#k14) | [K18](#k18), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/phase/__init__.py`
- `src/hscaffold/module/ticket/start/rule/phase/phase.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/phase -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Build `StartPhaseGate`, which refuses a ticket of the phase after a done phase until that phase's efficiency report is valid. See docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Reuse the efficiency module rather than checking the report again:
- `EfficiencyReportFile` (`exists`, `read`);
- `PhaseFactsReader.read`;
- `EfficiencyReportCheck(root, console, reader).findings(text, facts)`, with a `TerminalConsole()`;
- the errors of `hscaffold.module.rule.efficiency.exception`.

Read `Roadmap.ids()` for the tickets of a phase. When there is no roadmap, the done tickets of the phase alone make it.

Follow AGENT.md. The tests are K05's: `tests/module/ticket/start/rule/phase/test_phase.py`.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/phase/phase.py`:

```python
class StartPhaseGate:
    REASON: ClassVar[str] = "Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}."

    def __init__(
        self,
        root: Path,
        required: bool = True,
        roadmap: Optional[Roadmap] = None,               # hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None
        report: Optional[EfficiencyReportFile] = None,   # hscaffold.module.rule.efficiency.report.report.EfficiencyReportFile, EfficiencyReportFile(root) when None
        reader: Optional[PhaseFactsReader] = None,       # hscaffold.module.rule.efficiency.fact.fact.PhaseFactsReader, PhaseFactsReader(root) when None
        logger: Optional[Logger] = None,
    ) -> None

    def previous(self, ticket_id: str) -> Optional[str]
        # "T2.01" -> "P1"; a phase-0 ticket -> None

    def tickets(self, phase: str, done: Set[str]) -> List[str]
        # the roadmap IDs of the phase (Roadmap.ids(); none when the roadmap cannot be read, WARNING logged)
        # together with the IDs of done that belong to the phase; once each, sorted by ticket number

    async def valid(self, phase: str) -> bool
        # True when the report exists (report.exists(phase)) and
        # EfficiencyReportCheck(root, TerminalConsole(), reader).findings(report.read(phase), await reader.read(phase)) == [].
        # Any error of hscaffold.module.rule.efficiency.exception raised while reading gives False, with a WARNING.

    async def reason(self, row: RoadmapTicketRow, done: Set[str]) -> Optional[str]
        # None when required is False, the row has no previous phase, the previous phase has no ticket or a ticket
        # not in done, or its report is valid; else REASON.format(phase=<previous phase>). Never raises.
```
~~~~

### <a id="k21"></a>K21: The pilot tickets of a new phase

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K15](#k15) | [K22](#k22), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/pilot/__init__.py`
- `src/hscaffold/module/ticket/group/pilot/pilot.py`

**Done when:** `uv run pytest tests/module/ticket/group/pilot -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/group` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Build `TicketPilots`, which names one pilot ticket for each kind of area that a phase opens and no earlier phase has, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17) states, within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

The bootstrap's `PilotFinder.pilots` (`.claude/scripts/bootstrap_harness/reports/gantt/pilots/pilot_finder.py`) is the reference for the choice: the depth along the longest chain of prerequisites in the phase, then the fewest areas, then the lowest ID. Its kinds from the source project are replaced by the generic `kind` of the interface. Read areas through `StartArea.paths`.

Follow AGENT.md. The tests are K09's: `tests/module/ticket/group/pilot/test_pilot.py`.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/pilot/pilot.py`:

```python
class TicketPilots:
    UNKINDED: ClassVar[Tuple[str, ...]] = ("docs",)

    def __init__(self, root: Path, areas: Optional[StartArea] = None, logger: Optional[Logger] = None) -> None
        # areas: hscaffold.module.ticket.start.rule.area.area.StartArea, StartArea(root) when None

    def kind(self, area: str) -> str
        # the first segment of a folder area ("frontend/backoffice/" -> "frontend"); "" for a file area (no
        # trailing "/"), a root file, or a folder whose first segment is in UNKINDED

    def kinds(self, row: RoadmapTicketRow) -> Set[str]
        # the kinds of areas.paths(row), "" left out

    def pilots(self, phase_rows: Sequence[RoadmapTicketRow], earlier_rows: Sequence[RoadmapTicketRow], merged: Set[str]) -> List[str]
        # the new kinds are the kinds of phase_rows that no row of earlier_rows has; a new kind is rehearsed once a
        # phase row of that kind is in merged. For each kind not rehearsed, its pilot is the phase row of that kind
        # with the fewest prerequisites of the phase before it along its longest chain, then the fewest areas, then
        # the lowest (phase, number). Returns the pilot IDs once each, sorted by (phase, number); [] when every new
        # kind is rehearsed. Never raises.
```
~~~~

### <a id="k25"></a>K25: README of the configuration models and the configuration page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `docs/technical/configuration.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing. `docs/technical/configuration.md` lists `tickets.max-running`, `tickets.pilots` and `rules.efficiency.required-before-next-phase`.

**Brief:**

Document the two new sections of harness.yaml in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29: docs/harness/rules/tkt-29.md):
- `tickets` (`max-running`, no cap by default; `pilots`, true by default), model `TicketsConfig` in `src/hscaffold/model/core/config/ticket/`;
- `rules.efficiency` (`required-before-next-phase`, true by default), model `RuleEfficiencyConfig` in `src/hscaffold/model/core/config/rule/efficiency/`.

The pages to change:
- `src/hscaffold/model/core/config/README.md`: its tree, its table of models and its prose.
- `docs/technical/configuration.md`: add a `### tickets` section among the top-level keys and the efficiency keys under `### rules`, in the page's style, with GitHub links to the model files.

Link these, as repository-relative paths where the page does so:
- BR-F5-17 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md);
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Say that `max-running`, `pilots` and the order by work after a ticket are Proposed in the specifications. No `.graphify/` change, and no container README (`src/hscaffold/model/README.md`). Plain British English, no em dash.

### <a id="k18"></a>K18: The start rule: area lock, checkout check, phase gate, conflicts and logged forced starts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | [K22](#k22), [K24](#k24), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/rule.py`
- `tests/module/ticket/start/rule/rule/conflict/test_conflict.py`

**Done when:** `uv run pytest tests/module/ticket/start -n 2` passes. `uv run pytest tests/e2e/parity/progress/test_efficiency.py -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Wire `StartArea`, `StartCheckout` and `StartPhaseGate` into `StartRule`. Make `paths` public, add `conflicts` for the group's largest set, and log a forced start in the ticket's PROGRESS.md. The specification pages are:
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);
- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);
- docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06);
- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Keep every existing behaviour and reason text:
- `_files` and `_unmerged` keep using the plan files;
- the team condition uses `paths`;
- a ticket sharing only mergeable files still starts in its worktree.

Write events with `TicketProgressFile` (`hscaffold.module.ticket.progress.progress`: `create()`, `add_event(text)`).

This task now owns `tests/module/ticket/start/rule/rule/conflict/test_conflict.py` too (plan change, TKT-11): change its assertions on `conflicts` to the list of pairs of the interface below; its cases stay. The tests are those of K06 (`tests/module/ticket/start/rule/rule/{area,checkout,phase,conflict,force}/`), plus the parity tests of K12 that `StartRule` decides (`tests/e2e/parity/start/test_rule.py`, `tests/e2e/parity/progress/test_efficiency.py`). Every existing test of `tests/module/ticket/start/` and `tests/module/ticket/group/` must still pass. If an existing test breaks only because the phase gate now holds a next-phase ticket, report that test in `blocked_by` and do not change it.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/rule.py`, class `StartRule` (no base class):

```python
BEHIND_REASON: ClassVar[str] = "The checkout lacks the merge of prerequisite {ticket}. Bring it up to date with hscaffold board prune --rebase-live."
FORCED_EVENT: ClassVar[str] = "Started with --force past: {reason}"
# PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON, UNMERGED_REASON, FILE_REASON, LIMIT_REASON and TICKETS_FOLDER are unchanged

def __init__(
    self, root: Path, config: HarnessConfig,
    limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None,
    mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None,
    assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None,
    areas: Optional[StartArea] = None,          # StartArea(root) when None
    checkout: Optional[StartCheckout] = None,   # StartCheckout(root, config.git.development_branch) when None
    phase: Optional[StartPhaseGate] = None,     # StartPhaseGate(root, config.rules.requires_efficiency_report if config.rules else True) when None
    logger: Optional[Logger] = None,
) -> None
# attributes: areas (StartArea), checkout (StartCheckout), phase (StartPhaseGate)

def paths(self, row: RoadmapTicketRow) -> List[str]
    # public, replaces _paths: the sorted plan files and areas.paths(row), once each

def conflicts(self, rows: Sequence[RoadmapTicketRow]) -> List[Tuple[str, str]]
    # one (earlier ID, later ID) pair, in the order of rows, for each two rows whose paths() share a pair
    # (shared()) that is not mergeable on both sides (mergeable.is_mergeable); a row with no conflict is in no
    # pair (no public method returns a dictionary)

def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]  # unchanged
def unforceable(self, verdict: StartVerdict) -> List[str]                            # unchanged

def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]
    # as before; when the returned list is empty it also adds, through
    # TicketProgressFile(root / "docs/tickets" / row.id).add_event (the file created first when missing),
    # one event FORCED_EVENT.format(reason=reason) for each reason of the verdict

async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict
    # as before, plus:
    # - paths(row) (plan files and areas) are locked against each kept holder's plan files and areas.held(holder):
    #   FILE_REASON.format(file=<own path>, ticket=<holder>) for each blocking path
    # - each prerequisite that is merged (done.merged()) and that checkout.missing(...) finds missing from the folder
    #   the ticket would start in adds BEHIND_REASON.format(ticket=<prerequisite>). The folder is root for
    #   StartPlace.CHECKOUT; for StartPlace.WORKTREE it is the ticket's existing worktree
    #   (hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, row.id, development branch) path) when
    #   it exists, else none is judged
    # - await phase.reason(row, done) is added when not None, whether or not the plan is approved, as the assignee reason is
```

Collaborators:
- `StartArea` (`hscaffold.module.ticket.start.rule.area.area`): `paths(row) -> List[str]`, `held(ticket_id) -> List[str]`.
- `StartCheckout` (`hscaffold.module.ticket.start.rule.checkout.checkout`): `async merge_commit(ticket_id) -> Optional[str]`, `async missing(prerequisites, folder) -> List[str]`.
- `StartPhaseGate` (`hscaffold.module.ticket.start.rule.phase.phase`):
  - `REASON` = "Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.";
  - `async reason(row, done) -> Optional[str]`.
- `RulesConfig.requires_efficiency_report -> bool` (`hscaffold.model.core.config.rule.config`).
~~~~

### <a id="k22"></a>K22: The group run: largest set, pilots, cap and --force

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K10](#k10), [K12](#k12), [K13](#k13), [K18](#k18), [K20](#k20), [K21](#k21) | [K23](#k23), [K24](#k24), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/run/run.py`
- `src/hscaffold/module/ticket/group/run/factory/factory.py`

**Done when:** `uv run pytest tests/module/ticket/group -n 2` passes. `uv run pytest tests/e2e/parity/start -n 2` passes (except the `--force` command test, which waits for K23). `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/group` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Make `TicketGroupRun` start the largest set its start rule allows together, the pilots of a new phase first and within the team's cap, and start held tickets with `force`. The specification pages are:
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: `--force` never for a done ticket nor the assignee; `tickets.max-running`);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);
- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);
- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Add `force` and `pilots` to `TicketGroupRunFactory`.

Keep these as they are:
- the claim in `initialize`;
- the finish and review gates;
- the timeline;
- "never started twice";
- the printed lines.

Read the roadmap rows through `group.roadmap.rows()`. The method is long: split it into private helpers, sync ones before async ones, each with its docstring and logs. Use `match`/`case` on `StartState` and `StartPlace`.

The tests are:
- K10's (`tests/module/ticket/group/run/start/`, `tests/module/ticket/group/run/factory/test_factory.py`);
- the parity tests of K12 in `tests/e2e/parity/start/test_rule.py`;
- every existing test of `tests/module/ticket/group/run/`, `tests/command/ticket/` and `tests/e2e/parity/start/`, which must still pass.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/run/run.py`, class `TicketGroupRun(AsyncRunnable)`:

```python
PILOT_REASON: ClassVar[str] = "The pilot tickets of the phase start first: {pilots}."
CAP_REASON: ClassVar[str] = "The team's cap of {cap} tickets at once is reached."
FORCED_LINE: ClassVar[str] = "{ticket}: forced past {count} reasons"
# POLL_INTERVAL_S, START_LINE, HELD_LINE, LEFT_OUT_LINE and STOPPED_LINE are unchanged

def __init__(
    self, root: Path, refs: Sequence[str],
    console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None,
    limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None,
    rule: Optional[StartRule] = None, host: Optional[GitHostAdapter] = None,
    assignee: Optional[TicketAssignee] = None,
    force: bool = False,
    pilots: bool = True,
    choice: Optional[TicketStartChoice] = None,   # hscaffold.module.ticket.group.choice.choice, a new one when None
    pilot: Optional[TicketPilots] = None,         # hscaffold.module.ticket.group.pilot.pilot, TicketPilots(root) when None
    logger: Optional[Logger] = None,
) -> None
# new attributes: force (bool), pilots (bool), choice (TicketStartChoice), pilot (TicketPilots),
#                 forced (List[str], the tickets started past held reasons, in start order)
# unchanged attributes: started, places, timeline, held, left_out, stopped, finished, exit_code
```

A pass of a group:
1. Every pending ticket is judged against `set(self.runs)`. DONE and REVIEW are left out.
2. A HELD ticket:
   - with `force`, `rule.force(row, verdict)`; when it returns [], the ticket starts in `StartPlace.CHECKOUT` and goes to `forced`, and `FORCED_LINE` is printed;
   - otherwise it is held with its reasons, and with the refusals when forced.
3. Pilots are on when `self.pilots` and (`config.tickets is None` or `config.tickets.pilots`), and a reference is a phase `P<n>`. Then `pilot.pilots(group.members(["P<n>"]), <roadmap rows of earlier phases>, await rule.done.merged())`. When it is not empty, each ready ticket that is no pilot is held with `PILOT_REASON.format(pilots=", ".join(pilots))`.
4. The ready tickets are ordered by `choice.order(ids, <every roadmap row>)`.
5. `choice.largest(order, rule.conflicts(<ready rows>), cap)` chooses the set. `cap` is `config.tickets.max_running - len(self.runs)` when `max_running` is set, else `None`.
6. Each chosen ticket is judged again against `set(self.runs)` and started at its verdict's place.
7. A ready ticket left out only by the cap is held with `CAP_REASON.format(cap=max_running)`. One left out by an overlap stays pending, unreported.

One ticket (`is_single`) takes no pilot and no cap. With `force`, its held reasons go through `rule.force`, and it runs when that returns []. A done ticket never runs by force.

Module `src/hscaffold/module/ticket/group/run/factory/factory.py`:

```python
class TicketGroupRunFactory(RunnableFactory[TicketGroupRun]):
    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, force: bool = False, pilots: bool = True, logger: Optional[Logger] = None) -> None
    def create(self) -> TicketGroupRun  # passes force and pilots by keyword
```

Used from the start rule:
- `StartRule.force`;
- `StartRule.conflicts(rows) -> List[Tuple[str, str]]`;
- `StartRule.FORCED_EVENT` = "Started with --force past: {reason}";
- `StartRule.PREREQUISITE_REASON`.

Configuration: `HarnessConfig.tickets: Optional[TicketsConfig]`, whose fields are `max_running: Optional[int]` and `pilots: bool`.
~~~~

### <a id="k23"></a>K23: The --force and --no-pilots options of ticket run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K11](#k11), [K12](#k12), [K22](#k22) | [K24](#k24), [K26](#k26), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/ticket/ticket.py`

**Done when:** `uv run pytest tests/command/ticket tests/e2e/parity/start -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/command` passes. `uv run mypy src` passes.

**Brief:**

~~~~text
Add `--force` and `--no-pilots` to `hscaffold ticket run`, as docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md (I-T01-01: `ticket` lists `run` ... with `--force`), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17, `--no-pilots`) state. The use case is docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09).

The command class holds no logic: no branch, loop, `try`, `with` or comprehension (docs/specs/03-technical/repository-layout.md, the `command-logic` convention). It passes both flags to `TicketGroupRunFactory`. Add both help constants to the class docstring's `Attributes:`, and document the new parameters under `Args:`.

The tests are:
- K11's (`tests/command/ticket/run/test_option.py`);
- `test_the_person_can_force_a_run_from_the_command_line` of `tests/e2e/parity/start/test_rule.py` (K12);
- every existing test of `tests/command/ticket/`, which must still pass.

Interface (the tests and the code meet on it): Module `src/hscaffold/command/ticket/ticket.py`, class `TicketCommand(LifecycleCommand)`:

```python
FORCE_HELP: ClassVar[str] = "Start the held tickets on your word, the problems logged in their PROGRESS.md, never a done ticket or one you are not the verified assignee of."
NO_PILOTS_HELP: ClassVar[str] = "Start the largest set of tickets at once, with no pilot ticket first."

def run_ticket(
    self,
    ctx: typer.Context,
    refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)],
    force: Annotated[bool, typer.Option("--force", help=TicketCommand.FORCE_HELP)] = False,
    no_pilots: Annotated[bool, typer.Option("--no-pilots", help=TicketCommand.NO_PILOTS_HELP)] = False,
) -> None
    # calls TicketGroupRunFactory(self._roots().project, refs, force=force, pilots=not no_pilots).create(),
    # runs it with asyncio.run(run.execute()), and leaves with run.exit_code
```

`TicketGroupRunFactory` (`hscaffold.module.ticket.group.run.factory.factory`) is built as `(root, refs, console=None, adapter=None, limit=None, force: bool = False, pilots: bool = True, logger=None)`.
~~~~

### <a id="k24"></a>K24: README of the ticket module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update `src/hscaffold/module/ticket/README.md` for what T9.57 adds, in the shape of the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md):
- the area lock, with the root-file row (`start/rule/area/`, `StartArea`);
- the check of a checkout behind a merged prerequisite (`start/rule/checkout/`, `StartCheckout`);
- the start gate on a done phase's efficiency report (`start/rule/phase/`, `StartPhaseGate`);
- `StartRule.paths` / `conflicts` and the forced start logged in PROGRESS.md;
- issue references of a group (`TicketGroup.issue`);
- the largest set (`group/choice/`, `TicketStartChoice`), the pilots (`group/pilot/`, `TicketPilots`) and the team's cap in `TicketGroupRun`;
- `ticket run --force --no-pilots`.

Cover these in the prose of how it works, in the folder tree, and in the table of classes and methods. Update the Mermaid diagram of the start of a group: judge, pilots, largest set, start.

Link the pages it describes, as repository-relative paths:
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- BR-F5-16 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md);
- BR-F5-17 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md);
- UC-F5-09 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Do not draw or change any `.graphify/` graph. Do not touch a container README (`src/hscaffold/module/README.md`, `src/hscaffold/README.md`). Plain British English, no em dash.

### <a id="k26"></a>K26: Turn the parity rows of TKT-16, TKT-20, TKT-30 and tickets-check to carried

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K12](#k12), [K18](#k18), [K19](#k19), [K22](#k22), [K23](#k23) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`

**Done when:** `uv run pytest tests/e2e/parity -n 2` passes, the checklist and check tests included. The four rows read `carried` with their engine classes.

**Brief:**

In `docs/technical/parity.md`, turn the checklist rows whose tests K12 unmarked from `failing` to `carried`, as the roadmap row of T9.57 and docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19) state, from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). The rows are:
- `TKT-16`: an area lock between the tickets of one checkout. Its engine column becomes `hscaffold.module.ticket.start.rule.area.area.StartArea`.
- `TKT-20`: issue references in a group. Its engine column becomes `hscaffold.module.ticket.group.group.TicketGroup`.
- `TKT-30`: a start gate on the report of a done phase. Its engine column becomes `hscaffold.module.ticket.start.rule.phase.phase.StartPhaseGate`.
- `tickets-check`: --force on ticket run. Its engine column becomes `hscaffold.command.ticket.ticket.TicketCommand`.

Write them like the carried rows already in the table: the engine class's dotted path in the third column and `carried` in the state column. Remove their four lines from the list of failing reasons below the table. Leave every other row, including the `TKT-16`/`TKT-20` rows of other tests if any, as they are.

The behaviour is that of:
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- BR-F5-16 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md);
- BR-F5-17 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md);
- UC-F5-09 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).

### <a id="k27"></a>K27: Document the --force and --no-pilots options of ticket run in the user manual

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K23](#k23) | none |

**Files** (only this task may change them in its wave):

- `docs/manual/f05-tickets.md`

**Done when:** `uv run pytest tests/layout/documentation/manual -n 2` passes, including help/test_coverage.py and run/test_run.py.

**Brief:**

~~~~text
In `docs/manual/f05-tickets.md`, section `## Run a ticket`, bring the `$ hscaffold ticket run --help` console block up to date with the two options T9.57 adds to `hscaffold ticket run` in `src/hscaffold/command/ticket/ticket.py` (task K23). Replace the lines from `Options:` to the closing fence of that block with exactly what the command prints:

```
Options:
  --force      Start the held tickets on your word, the problems logged in
               their PROGRESS.md, never a done ticket or one you are not the
               verified assignee of.
  --no-pilots  Start the largest set of tickets at once, with no pilot ticket
               first.
  --help       Show this message and exit.
```

Check it against the real output of `uv run hscaffold ticket run --help` in the ticket's tree before writing it, and copy that output if it differs.

In the prose of the section, add one sentence for each option, saying what it does:
- `--force`: BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- `--no-pilots`: BR-F5-17 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md).

Link each rule as the page already links its use case. Change nothing else in the page.
~~~~

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the tickets configuration section",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/ticket/test_config.py",
      "tests/model/core/config/harness/config/test_tickets.py"
    ],
    "brief": "Write the tests of the new `tickets` section of harness.yaml, which holds the team's cap on tickets at once (`tickets.max-running`) and the pilot switch (`tickets.pilots`, on by default), as docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable) state, carried by docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\n- `tests/model/core/config/ticket/test_config.py`: one `TestTicketsConfig` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Bad values are parametrised: `max-running` 0, -1, `True`, \"2\"; `pilots` \"yes\", 1. Use the kebab-case keys.\n- `tests/model/core/config/harness/config/test_tickets.py`: one `TestHarnessConfigTickets` class. A harness mapping without `tickets` gives `tickets is None`. A mapping with `tickets: {max-running: 2, pilots: false}` gives a `TicketsConfig`. An unknown key under `tickets` raises `SEHarnessConfigUnknownKey`. Build the base mapping the way `tests/model/core/config/harness/config/test_config.py` does.\n\nAssert the specific exceptions. Write no `__init__.py`. Follow the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/model/core/config/ticket/config.py`:\n\n```python\nclass TicketsConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection (extra forbidden, frozen, kebab-case aliases)\n    SECTION: ClassVar[str] = \"tickets\"\n    MAX_RUNNING_MIN: ClassVar[int] = 1\n    max_running: Optional[int] = Field(default=None, description=...)  # file key \"max-running\"; None means no cap\n    pilots: bool = Field(default=True, description=...)                # file key \"pilots\"\n\n    @field_validator(\"max_running\", mode=\"before\")\n    def validate_max_running(cls, value: JsonValue) -> Optional[int]\n        # None -> None; an int (never a bool) >= MAX_RUNNING_MIN -> the int; anything else raises SETicketsConfigInvalidMaxRunning\n\n    @field_validator(\"pilots\", mode=\"before\")\n    def validate_pilots(cls, value: JsonValue) -> bool\n        # None -> True; a bool -> the bool; anything else raises SETicketsConfigInvalidPilots\n\n    @model_serializer(mode=\"wrap\")\n    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]\n        # the dump, leaving out \"max-running\" while it is None\n```\n\nModule `src/hscaffold/model/core/config/ticket/exception/tickets_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/ticket/exception/__init__.py` (import from `hscaffold.model.core.config.ticket.exception`):\n\n```python\nclass SEInvalidTicketsConfigException(SEInvalidModelException)  # hscaffold.core.exception\nclass SETicketsConfigInvalidMaxRunning(SEInvalidTicketsConfigException)\nclass SETicketsConfigInvalidPilots(SEInvalidTicketsConfigException)\n# each is built as Exc(cause: str, action: str), like the neighbouring config exceptions\n```\n\nModule `src/hscaffold/model/core/config/harness/config/config.py`, `HarnessConfig` gains:\n\n```python\ntickets: Optional[TicketsConfig] = Field(default=None, description=\"The tickets section, absent unless written.\")  # key \"tickets\"\n\n@field_validator(\"tickets\", mode=\"before\")\ndef validate_tickets(cls, value: JsonValue) -> Union[JsonValue, TicketsConfig]  # None -> None, else the value, which TicketsConfig validates\n```\n\nAn unknown key under `tickets` raises `SEHarnessConfigUnknownKey` (`hscaffold.model.core.config.harness.config.exception`), through `HarnessSection`.",
    "done_when": "`uv run pytest --collect-only tests/model/core/config/ticket/test_config.py tests/model/core/config/harness/config/test_tickets.py` collects every test. The tests fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes on the new files.",
    "interface": "Module `src/hscaffold/model/core/config/ticket/config.py`:\n\n```python\nclass TicketsConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection (extra forbidden, frozen, kebab-case aliases)\n    SECTION: ClassVar[str] = \"tickets\"\n    MAX_RUNNING_MIN: ClassVar[int] = 1\n    max_running: Optional[int] = Field(default=None, description=...)  # file key \"max-running\"; None means no cap\n    pilots: bool = Field(default=True, description=...)                # file key \"pilots\"\n\n    @field_validator(\"max_running\", mode=\"before\")\n    def validate_max_running(cls, value: JsonValue) -> Optional[int]\n        # None -> None; an int (never a bool) >= MAX_RUNNING_MIN -> the int; anything else raises SETicketsConfigInvalidMaxRunning\n\n    @field_validator(\"pilots\", mode=\"before\")\n    def validate_pilots(cls, value: JsonValue) -> bool\n        # None -> True; a bool -> the bool; anything else raises SETicketsConfigInvalidPilots\n\n    @model_serializer(mode=\"wrap\")\n    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]\n        # the dump, leaving out \"max-running\" while it is None\n```\n\nModule `src/hscaffold/model/core/config/ticket/exception/tickets_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/ticket/exception/__init__.py` (import from `hscaffold.model.core.config.ticket.exception`):\n\n```python\nclass SEInvalidTicketsConfigException(SEInvalidModelException)  # hscaffold.core.exception\nclass SETicketsConfigInvalidMaxRunning(SEInvalidTicketsConfigException)\nclass SETicketsConfigInvalidPilots(SEInvalidTicketsConfigException)\n# each is built as Exc(cause: str, action: str), like the neighbouring config exceptions\n```\n\nModule `src/hscaffold/model/core/config/harness/config/config.py`, `HarnessConfig` gains:\n\n```python\ntickets: Optional[TicketsConfig] = Field(default=None, description=\"The tickets section, absent unless written.\")  # key \"tickets\"\n\n@field_validator(\"tickets\", mode=\"before\")\ndef validate_tickets(cls, value: JsonValue) -> Union[JsonValue, TicketsConfig]  # None -> None, else the value, which TicketsConfig validates\n```\n\nAn unknown key under `tickets` raises `SEHarnessConfigUnknownKey` (`hscaffold.model.core.config.harness.config.exception`), through `HarnessSection`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the rules.efficiency configuration section",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/rule/efficiency/test_config.py",
      "tests/model/core/config/rule/test_efficiency.py"
    ],
    "brief": "Write the tests of the new `rules.efficiency` section of harness.yaml, whose key `required-before-next-phase` (true by default) turns on the start gate on a done phase's efficiency report. See docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08).\n\n- `tests/model/core/config/rule/efficiency/test_config.py`: one `TestRuleEfficiencyConfig` class with the six model tests of AGENT.md. Bad values are parametrised: \"yes\", 1, [] for `required-before-next-phase`.\n- `tests/model/core/config/rule/test_efficiency.py`: one `TestRulesConfigEfficiency` class:\n  - `RulesConfig.model_validate({})` has `efficiency is None` and `requires_efficiency_report is True`.\n  - `{\"efficiency\": {\"required-before-next-phase\": False}}` gives `requires_efficiency_report is False`.\n  - The dump of a `RulesConfig` without `efficiency` holds no `efficiency` key.\n  - An unknown key under `efficiency` raises `SEHarnessConfigUnknownKey`.\n\nAssert the specific exceptions. No `__init__.py`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/model/core/config/rule/efficiency/config.py`:\n\n```python\nclass RuleEfficiencyConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection\n    SECTION: ClassVar[str] = \"rules.efficiency\"\n    required_before_next_phase: bool = Field(default=True, description=...)  # file key \"required-before-next-phase\"\n\n    @field_validator(\"required_before_next_phase\", mode=\"before\")\n    def validate_required_before_next_phase(cls, value: JsonValue) -> bool\n        # None -> True; a bool -> the bool; anything else raises SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase\n```\n\nModule `src/hscaffold/model/core/config/rule/efficiency/exception/rule_efficiency_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/rule/efficiency/exception/__init__.py` (import from `hscaffold.model.core.config.rule.efficiency.exception`):\n\n```python\nclass SEInvalidRuleEfficiencyConfigException(SEInvalidModelException)  # hscaffold.core.exception\nclass SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase(SEInvalidRuleEfficiencyConfigException)\n# built as Exc(cause: str, action: str)\n```\n\nModule `src/hscaffold/model/core/config/rule/config.py`, `RulesConfig` gains:\n\n```python\nefficiency: Optional[RuleEfficiencyConfig] = Field(default=None, description=\"The efficiency report section.\")  # key \"efficiency\"\n\n@field_validator(\"efficiency\", mode=\"before\")\ndef validate_efficiency(cls, value: Union[JsonValue, RuleEfficiencyConfig]) -> Union[JsonValue, RuleEfficiencyConfig]  # None stays None, else the value\n\n# serialize_section also leaves out \"efficiency\" while it is None\n\n@property\ndef requires_efficiency_report(self) -> bool  # efficiency.required_before_next_phase, True when efficiency is None\n```\n\nAn unknown key under `efficiency` raises `SEHarnessConfigUnknownKey`, through `HarnessSection`.",
    "done_when": "`uv run pytest --collect-only tests/model/core/config/rule/efficiency/test_config.py tests/model/core/config/rule/test_efficiency.py` collects every test. They fail only for the interface not yet built. `uv run pytest tests/convention -n 2` passes on them.",
    "interface": "Module `src/hscaffold/model/core/config/rule/efficiency/config.py`:\n\n```python\nclass RuleEfficiencyConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection\n    SECTION: ClassVar[str] = \"rules.efficiency\"\n    required_before_next_phase: bool = Field(default=True, description=...)  # file key \"required-before-next-phase\"\n\n    @field_validator(\"required_before_next_phase\", mode=\"before\")\n    def validate_required_before_next_phase(cls, value: JsonValue) -> bool\n        # None -> True; a bool -> the bool; anything else raises SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase\n```\n\nModule `src/hscaffold/model/core/config/rule/efficiency/exception/rule_efficiency_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/rule/efficiency/exception/__init__.py` (import from `hscaffold.model.core.config.rule.efficiency.exception`):\n\n```python\nclass SEInvalidRuleEfficiencyConfigException(SEInvalidModelException)  # hscaffold.core.exception\nclass SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase(SEInvalidRuleEfficiencyConfigException)\n# built as Exc(cause: str, action: str)\n```\n\nModule `src/hscaffold/model/core/config/rule/config.py`, `RulesConfig` gains:\n\n```python\nefficiency: Optional[RuleEfficiencyConfig] = Field(default=None, description=\"The efficiency report section.\")  # key \"efficiency\"\n\n@field_validator(\"efficiency\", mode=\"before\")\ndef validate_efficiency(cls, value: Union[JsonValue, RuleEfficiencyConfig]) -> Union[JsonValue, RuleEfficiencyConfig]  # None stays None, else the value\n\n# serialize_section also leaves out \"efficiency\" while it is None\n\n@property\ndef requires_efficiency_report(self) -> bool  # efficiency.required_before_next_phase, True when efficiency is None\n```\n\nAn unknown key under `efficiency` raises `SEHarnessConfigUnknownKey`, through `HarnessSection`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the area of a ticket",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/area/test_area.py"
    ],
    "brief": "Write `tests/module/ticket/start/rule/area/test_area.py`, one `TestStartArea` class, for the areas the start rule locks. The specification pages are:\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: the area lock, and the row \"A ticket whose area names a file at the repository root (`mkdocs.yml`) locks that file only\");\n- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);\n- docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\nBuild rows with `a_row` of `tests/module/ticket/start/rule/rule/helpers.py`, using `model_copy(update={\"where\": ...})`, in a `tmp_path` root. Write the roadmap with `write_roadmap` of `tests/module/ticket/group/run/helpers.py` when a test needs `held`.\n\nCases:\n- A `where` with no backticks gives `[]`.\n- `` `backend/x/` `` gives `[\"backend/x/\"]`.\n- `` `backend/x` `` with that folder on disk gives `[\"backend/x/\"]`.\n- `` `mkdocs.yml`, `docs/` `` gives `[\"docs/\", \"mkdocs.yml\"]`, and `mkdocs.yml` stays one file.\n- Backslashes and a leading `./` are normalised.\n- `*` and empty items are skipped.\n- Paths come back sorted and once each.\n- `held` of an unknown ticket, or with no roadmap, gives `[]` and raises nothing.\n\nAlso assert, with `StartRule.shared` (built with `a_rule` of the helpers), that `mkdocs.yml` overlaps `mkdocs.yml` only, never `docs/index.md`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/area/area.py`:\n\n```python\nclass StartArea:\n    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None\n        # roadmap: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None\n\n    def paths(self, row: RoadmapTicketRow) -> List[str]\n        # the areas of the row (hscaffold.model.module.ticket.row.row.RoadmapTicketRow): each path between backticks\n        # in row.where (PlannerFacts.WHERE_PATH); \"\\\\\" -> \"/\", a leading \"./\" removed, empty items and \"*\" skipped.\n        # A path ending with \"/\", or naming an existing folder below root, is a folder written with one trailing \"/\"\n        # (\"backend/x\" on disk -> \"backend/x/\"). Any other path, a file at the repository root such as \"mkdocs.yml\"\n        # included, is kept as written: exactly one file. Sorted, each once.\n\n    def held(self, ticket_id: str) -> List[str]\n        # paths() of the roadmap row of ticket_id; [] when the roadmap has no such row or cannot be read\n        # (WARNING logged). Never raises.\n```\n\nNothing is raised. Two paths overlap as `StartRule.shared` (`hscaffold.module.ticket.start.rule.rule.StartRule`) says: equal, or a folder path ending with \"/\" and a path below it. So \"mkdocs.yml\" overlaps only \"mkdocs.yml\".",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/start/rule/area/test_area.py` collects the tests. They fail only because `StartArea` is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/module/ticket/start/rule/area/area.py`:\n\n```python\nclass StartArea:\n    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None\n        # roadmap: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None\n\n    def paths(self, row: RoadmapTicketRow) -> List[str]\n        # the areas of the row (hscaffold.model.module.ticket.row.row.RoadmapTicketRow): each path between backticks\n        # in row.where (PlannerFacts.WHERE_PATH); \"\\\\\" -> \"/\", a leading \"./\" removed, empty items and \"*\" skipped.\n        # A path ending with \"/\", or naming an existing folder below root, is a folder written with one trailing \"/\"\n        # (\"backend/x\" on disk -> \"backend/x/\"). Any other path, a file at the repository root such as \"mkdocs.yml\"\n        # included, is kept as written: exactly one file. Sorted, each once.\n\n    def held(self, ticket_id: str) -> List[str]\n        # paths() of the roadmap row of ticket_id; [] when the roadmap has no such row or cannot be read\n        # (WARNING logged). Never raises.\n```\n\nNothing is raised. Two paths overlap as `StartRule.shared` (`hscaffold.module.ticket.start.rule.rule.StartRule`) says: equal, or a folder path ending with \"/\" and a path below it. So \"mkdocs.yml\" overlaps only \"mkdocs.yml\".",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of a checkout behind a merged prerequisite",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/checkout/test_checkout.py"
    ],
    "brief": "Write `tests/module/ticket/start/rule/checkout/test_checkout.py`, one `TestStartCheckout` class, for docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16), within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nUse real Git repositories in `tmp_path`: `a_repository` and `merge` of `tests/module/ticket/start/rule/rule/helpers.py`, and `git` of `tests/module/ticket/run/helpers.py`. Skip when git is not on the PATH. Cases:\n- A prerequisite merged and held by HEAD is not missing.\n- `merge` then `update-ref refs/remotes/origin/develop HEAD` then `reset -q --soft HEAD~1`: the prerequisite is missing from the root, and `merge_commit` gives the origin commit.\n- A worktree added from `origin/develop` after the merge holds it.\n- A prerequisite with no merge commit (closed issue, or finished with nothing merged) is never missing.\n- No prerequisite gives `[]`.\n- A folder that is no Git checkout gives `[]` and raises nothing.\n\nThe tests must pass on Windows, macOS and Linux: use `Path`, never shell strings.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/checkout/checkout.py`:\n\n```python\nclass StartCheckout:\n    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n        # git: hscaffold.core.git.process.process.GitProcess, a new one when None\n\n    async def merge_commit(self, ticket_id: str) -> Optional[str]\n        # the full SHA of the newest commit of origin/<development_branch>, else of the local <development_branch>,\n        # whose subject names ticket_id (hscaffold.module.board.branch.ticket.ticket.BranchTicket().of_subject).\n        # None when there is no such ref or commit, or when Git fails (SEGitError caught, WARNING logged).\n\n    async def missing(self, prerequisites: Sequence[str], folder: Path) -> List[str]\n        # the prerequisites, sorted, whose merge commit exists and is not an ancestor of HEAD in folder\n        # (git merge-base --is-ancestor <sha> HEAD run in folder exits non-zero).\n        # A prerequisite with no merge commit is never missing.\n        # A folder that is no Git checkout gives [] with a WARNING. Never raises.\n```",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/start/rule/checkout/test_checkout.py` collects. The tests fail only because `StartCheckout` is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/module/ticket/start/rule/checkout/checkout.py`:\n\n```python\nclass StartCheckout:\n    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n        # git: hscaffold.core.git.process.process.GitProcess, a new one when None\n\n    async def merge_commit(self, ticket_id: str) -> Optional[str]\n        # the full SHA of the newest commit of origin/<development_branch>, else of the local <development_branch>,\n        # whose subject names ticket_id (hscaffold.module.board.branch.ticket.ticket.BranchTicket().of_subject).\n        # None when there is no such ref or commit, or when Git fails (SEGitError caught, WARNING logged).\n\n    async def missing(self, prerequisites: Sequence[str], folder: Path) -> List[str]\n        # the prerequisites, sorted, whose merge commit exists and is not an ancestor of HEAD in folder\n        # (git merge-base --is-ancestor <sha> HEAD run in folder exits non-zero).\n        # A prerequisite with no merge commit is never missing.\n        # A folder that is no Git checkout gives [] with a WARNING. Never raises.\n```",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the start gate on a phase's efficiency report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/phase/test_phase.py"
    ],
    "brief": "Write `tests/module/ticket/start/rule/phase/test_phase.py`, one `TestStartPhaseGate` class. It tests the start gate of docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06: \"The start rule refuses the tickets of the next phase until the report is valid\") and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), carried by D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). For the rows of the parity checklist, read docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19).\n\nReuse what `tests/e2e/parity/progress/test_efficiency.py` builds: its valid `REPORT` text, `EfficiencyReportFile(root).write`, `a_repository` / `merge` / `a_row` of `tests/module/ticket/start/rule/rule/helpers.py`, and `write_roadmap` of `tests/module/ticket/group/run/helpers.py` when a roadmap is needed. Cases:\n- `previous(\"T2.01\") == \"P1\"`, and `previous(\"T0.05\") is None`.\n- With no roadmap, done {T1.01} and no report, `reason(T2.01)` names `P1`, holds \"efficiency\" and names `hscaffold rule efficiency check --phase P1`.\n- With a valid report written, `reason` is `None`.\n- A report that fails the check gives the reason.\n- A previous phase with a ticket not done gives `None`.\n- A ticket of phase 1 with no phase-0 ticket gives `None`.\n- `required=False` gives `None`.\n- `tickets` merges roadmap IDs and done IDs of the phase, sorted.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/phase/phase.py`:\n\n```python\nclass StartPhaseGate:\n    REASON: ClassVar[str] = \"Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.\"\n\n    def __init__(\n        self,\n        root: Path,\n        required: bool = True,\n        roadmap: Optional[Roadmap] = None,               # hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None\n        report: Optional[EfficiencyReportFile] = None,   # hscaffold.module.rule.efficiency.report.report.EfficiencyReportFile, EfficiencyReportFile(root) when None\n        reader: Optional[PhaseFactsReader] = None,       # hscaffold.module.rule.efficiency.fact.fact.PhaseFactsReader, PhaseFactsReader(root) when None\n        logger: Optional[Logger] = None,\n    ) -> None\n\n    def previous(self, ticket_id: str) -> Optional[str]\n        # \"T2.01\" -> \"P1\"; a phase-0 ticket -> None\n\n    def tickets(self, phase: str, done: Set[str]) -> List[str]\n        # the roadmap IDs of the phase (Roadmap.ids(); none when the roadmap cannot be read, WARNING logged)\n        # together with the IDs of done that belong to the phase; once each, sorted by ticket number\n\n    async def valid(self, phase: str) -> bool\n        # True when the report exists (report.exists(phase)) and\n        # EfficiencyReportCheck(root, TerminalConsole(), reader).findings(report.read(phase), await reader.read(phase)) == [].\n        # Any error of hscaffold.module.rule.efficiency.exception raised while reading gives False, with a WARNING.\n\n    async def reason(self, row: RoadmapTicketRow, done: Set[str]) -> Optional[str]\n        # None when required is False, the row has no previous phase, the previous phase has no ticket or a ticket\n        # not in done, or its report is valid; else REASON.format(phase=<previous phase>). Never raises.\n```",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/start/rule/phase/test_phase.py` collects. The tests fail only because `StartPhaseGate` is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/module/ticket/start/rule/phase/phase.py`:\n\n```python\nclass StartPhaseGate:\n    REASON: ClassVar[str] = \"Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.\"\n\n    def __init__(\n        self,\n        root: Path,\n        required: bool = True,\n        roadmap: Optional[Roadmap] = None,               # hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None\n        report: Optional[EfficiencyReportFile] = None,   # hscaffold.module.rule.efficiency.report.report.EfficiencyReportFile, EfficiencyReportFile(root) when None\n        reader: Optional[PhaseFactsReader] = None,       # hscaffold.module.rule.efficiency.fact.fact.PhaseFactsReader, PhaseFactsReader(root) when None\n        logger: Optional[Logger] = None,\n    ) -> None\n\n    def previous(self, ticket_id: str) -> Optional[str]\n        # \"T2.01\" -> \"P1\"; a phase-0 ticket -> None\n\n    def tickets(self, phase: str, done: Set[str]) -> List[str]\n        # the roadmap IDs of the phase (Roadmap.ids(); none when the roadmap cannot be read, WARNING logged)\n        # together with the IDs of done that belong to the phase; once each, sorted by ticket number\n\n    async def valid(self, phase: str) -> bool\n        # True when the report exists (report.exists(phase)) and\n        # EfficiencyReportCheck(root, TerminalConsole(), reader).findings(report.read(phase), await reader.read(phase)) == [].\n        # Any error of hscaffold.module.rule.efficiency.exception raised while reading gives False, with a WARNING.\n\n    async def reason(self, row: RoadmapTicketRow, done: Set[str]) -> Optional[str]\n        # None when required is False, the row has no previous phase, the previous phase has no ticket or a ticket\n        # not in done, or its report is valid; else REASON.format(phase=<previous phase>). Never raises.\n```",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the start rule's area lock, checkout check, phase gate, conflicts and forced start",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/rule/area/test_area.py",
      "tests/module/ticket/start/rule/rule/checkout/test_checkout.py",
      "tests/module/ticket/start/rule/rule/phase/test_phase.py",
      "tests/module/ticket/start/rule/rule/conflict/test_conflict.py",
      "tests/module/ticket/start/rule/rule/force/test_progress.py"
    ],
    "brief": "Write the tests of what `StartRule.judge`, `conflicts` and `force` add. `tests/module/ticket/start/rule/rule/` already holds five Python files, so each new class goes in a sub-folder, one `Test<Subject>` class per file. The specification pages are:\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);\n- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);\n- docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06);\n- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nUse the helpers of `tests/module/ticket/start/rule/rule/helpers.py` and `tests/module/ticket/group/run/helpers.py` (`a_project`, `merge`, `begin_journal`, `a_rule`), as `tests/e2e/parity/start/test_rule.py` does.\n\nThe files:\n- `area/test_area.py` (`TestStartRuleArea`):\n  - A running T1.01 on `backend/x/a.py` holds a T1.02 whose area is `` `backend/x/` `` (FILE_REASON).\n  - A T1.02 whose area is `` `mkdocs.yml` `` is not held by a running ticket on `docs/index.md`, and is held by one whose plan holds `mkdocs.yml`.\n  - The areas of a running holder's roadmap row hold an overlapping plan file.\n- `checkout/test_checkout.py` (`TestStartRuleCheckout`):\n  - A merged prerequisite that HEAD lacks gives `BEHIND_REASON` naming it and `hscaffold board prune --rebase-live`.\n  - A checkout that holds the merge, no prerequisite, or a prerequisite done by being finished with nothing merged: ready.\n- `phase/test_phase.py` (`TestStartRulePhase`):\n  - A T2.01 whose P1 is done without a report is held by `StartPhaseGate.REASON`, even without a plan.\n  - With `rules.efficiency.required-before-next-phase` false, it is not.\n- `conflict/test_conflict.py` (`TestStartRuleConflicts`):\n  - `paths(row)` gives plan files and areas.\n  - `conflicts` gives the pairs (T1.01, T1.02) and (T1.01, T1.03) for T1.01 (a, b), T1.02 (a) and T1.03 (b).\n  - Tickets sharing only `README.md` do not conflict.\n- `force/test_progress.py` (`TestStartRuleForcedProgress`):\n  - `force` on a ticket held by a prerequisite returns `[]` and writes one `FORCED_EVENT` per reason in `docs/tickets/<ID>/PROGRESS.md` (read with `TicketProgressFile(folder).events()`).\n\nThe tests must pass on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/rule.py`, class `StartRule` (no base class):\n\n```python\nBEHIND_REASON: ClassVar[str] = \"The checkout lacks the merge of prerequisite {ticket}. Bring it up to date with hscaffold board prune --rebase-live.\"\nFORCED_EVENT: ClassVar[str] = \"Started with --force past: {reason}\"\n# PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON, UNMERGED_REASON, FILE_REASON, LIMIT_REASON and TICKETS_FOLDER are unchanged\n\ndef __init__(\n    self, root: Path, config: HarnessConfig,\n    limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None,\n    mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None,\n    assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None,\n    areas: Optional[StartArea] = None,          # StartArea(root) when None\n    checkout: Optional[StartCheckout] = None,   # StartCheckout(root, config.git.development_branch) when None\n    phase: Optional[StartPhaseGate] = None,     # StartPhaseGate(root, config.rules.requires_efficiency_report if config.rules else True) when None\n    logger: Optional[Logger] = None,\n) -> None\n# attributes: areas (StartArea), checkout (StartCheckout), phase (StartPhaseGate)\n\ndef paths(self, row: RoadmapTicketRow) -> List[str]\n    # public, replaces _paths: the sorted plan files and areas.paths(row), once each\n\ndef conflicts(self, rows: Sequence[RoadmapTicketRow]) -> List[Tuple[str, str]]\n    # one (earlier ID, later ID) pair, in the order of rows, for each two rows whose paths() share a pair\n    # (shared()) that is not mergeable on both sides (mergeable.is_mergeable); a row with no conflict is in no\n    # pair (no public method returns a dictionary)\n\ndef shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]  # unchanged\ndef unforceable(self, verdict: StartVerdict) -> List[str]                            # unchanged\n\ndef force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]\n    # as before; when the returned list is empty it also adds, through\n    # TicketProgressFile(root / \"docs/tickets\" / row.id).add_event (the file created first when missing),\n    # one event FORCED_EVENT.format(reason=reason) for each reason of the verdict\n\nasync def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict\n    # as before, plus:\n    # - paths(row) (plan files and areas) are locked against each kept holder's plan files and areas.held(holder):\n    #   FILE_REASON.format(file=<own path>, ticket=<holder>) for each blocking path\n    # - each prerequisite that is merged (done.merged()) and that checkout.missing(...) finds missing from the folder\n    #   the ticket would start in adds BEHIND_REASON.format(ticket=<prerequisite>). The folder is root for\n    #   StartPlace.CHECKOUT; for StartPlace.WORKTREE it is the ticket's existing worktree\n    #   (hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, row.id, development branch) path) when\n    #   it exists, else none is judged\n    # - await phase.reason(row, done) is added when not None, whether or not the plan is approved, as the assignee reason is\n```\n\nCollaborators:\n- `StartArea` (`hscaffold.module.ticket.start.rule.area.area`): `paths(row) -> List[str]`, `held(ticket_id) -> List[str]`.\n- `StartCheckout` (`hscaffold.module.ticket.start.rule.checkout.checkout`): `async merge_commit(ticket_id) -> Optional[str]`, `async missing(prerequisites, folder) -> List[str]`.\n- `StartPhaseGate` (`hscaffold.module.ticket.start.rule.phase.phase`):\n  - `REASON` = \"Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.\";\n  - `async reason(row, done) -> Optional[str]`.\n- `RulesConfig.requires_efficiency_report -> bool` (`hscaffold.model.core.config.rule.config`).",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/start/rule/rule` collects every test. The new ones fail only because the interface is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/module/ticket/start/rule/rule.py`, class `StartRule` (no base class):\n\n```python\nBEHIND_REASON: ClassVar[str] = \"The checkout lacks the merge of prerequisite {ticket}. Bring it up to date with hscaffold board prune --rebase-live.\"\nFORCED_EVENT: ClassVar[str] = \"Started with --force past: {reason}\"\n# PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON, UNMERGED_REASON, FILE_REASON, LIMIT_REASON and TICKETS_FOLDER are unchanged\n\ndef __init__(\n    self, root: Path, config: HarnessConfig,\n    limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None,\n    mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None,\n    assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None,\n    areas: Optional[StartArea] = None,          # StartArea(root) when None\n    checkout: Optional[StartCheckout] = None,   # StartCheckout(root, config.git.development_branch) when None\n    phase: Optional[StartPhaseGate] = None,     # StartPhaseGate(root, config.rules.requires_efficiency_report if config.rules else True) when None\n    logger: Optional[Logger] = None,\n) -> None\n# attributes: areas (StartArea), checkout (StartCheckout), phase (StartPhaseGate)\n\ndef paths(self, row: RoadmapTicketRow) -> List[str]\n    # public, replaces _paths: the sorted plan files and areas.paths(row), once each\n\ndef conflicts(self, rows: Sequence[RoadmapTicketRow]) -> List[Tuple[str, str]]\n    # one (earlier ID, later ID) pair, in the order of rows, for each two rows whose paths() share a pair\n    # (shared()) that is not mergeable on both sides (mergeable.is_mergeable); a row with no conflict is in no\n    # pair (no public method returns a dictionary)\n\ndef shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]  # unchanged\ndef unforceable(self, verdict: StartVerdict) -> List[str]                            # unchanged\n\ndef force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]\n    # as before; when the returned list is empty it also adds, through\n    # TicketProgressFile(root / \"docs/tickets\" / row.id).add_event (the file created first when missing),\n    # one event FORCED_EVENT.format(reason=reason) for each reason of the verdict\n\nasync def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict\n    # as before, plus:\n    # - paths(row) (plan files and areas) are locked against each kept holder's plan files and areas.held(holder):\n    #   FILE_REASON.format(file=<own path>, ticket=<holder>) for each blocking path\n    # - each prerequisite that is merged (done.merged()) and that checkout.missing(...) finds missing from the folder\n    #   the ticket would start in adds BEHIND_REASON.format(ticket=<prerequisite>). The folder is root for\n    #   StartPlace.CHECKOUT; for StartPlace.WORKTREE it is the ticket's existing worktree\n    #   (hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, row.id, development branch) path) when\n    #   it exists, else none is judged\n    # - await phase.reason(row, done) is added when not None, whether or not the plan is approved, as the assignee reason is\n```\n\nCollaborators:\n- `StartArea` (`hscaffold.module.ticket.start.rule.area.area`): `paths(row) -> List[str]`, `held(ticket_id) -> List[str]`.\n- `StartCheckout` (`hscaffold.module.ticket.start.rule.checkout.checkout`): `async merge_commit(ticket_id) -> Optional[str]`, `async missing(prerequisites, folder) -> List[str]`.\n- `StartPhaseGate` (`hscaffold.module.ticket.start.rule.phase.phase`):\n  - `REASON` = \"Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.\";\n  - `async reason(row, done) -> Optional[str]`.\n- `RulesConfig.requires_efficiency_report -> bool` (`hscaffold.model.core.config.rule.config`).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of issue references in a group",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/group/test_issue.py"
    ],
    "brief": "Write `tests/module/ticket/group/test_issue.py`, one `TestTicketGroupIssue` class. It tests that a group may be named by an issue reference of the project-management tool, as docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09: \"`<refs>` is `T2.04`, `E2.1`, `P2` or an issue reference of the project-management tool\") and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08) say, carried by D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nBuild the roadmap with `init_repository` of `tests/module/ticket/group/planning/helpers.py`. Write the board register with `BoardFile(root).write(BoardRegister(items=[BoardRecord(...)]))`, as `tests/e2e/parity/start/test_group.py` does. Cases:\n- `members([\"#12\"])` names T1.01 when a ticket record has `tool_id` \"12\".\n- A Jira-like key `DEMO-7` names its record's ticket.\n- An epic record's issue names the epic's tickets.\n- `issue(\"#12\")` gives the roadmap ID.\n- `issue(\"#99\")` gives `None`.\n- `members([\"#99\"])` raises `SETicketGroupReferenceUnknown`, whose message names `#99`.\n- With no board file, `members([\"#12\"])` raises `SETicketGroupReferenceUnknown`.\n- `is_single([\"#12\"])` is `False`.\n- Mixed references (`[\"#12\", \"T1.02\"]`) name both once.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/group.py`, class `TicketGroup(TicketFlow)`:\n\n```python\nISSUE_REFERENCE: ClassVar[str] = r\"^(#[A-Za-z0-9][A-Za-z0-9-]*|[A-Z][A-Z0-9]*-\\d+)$\"\n# TICKET_REFERENCE, EPIC_REFERENCE and PHASE_REFERENCE are unchanged, and are tried first\n\ndef __init__(\n    self, root: Path,\n    console: Optional[TerminalConsole] = None,\n    roadmap: Optional[Roadmap] = None,\n    done: Optional[DoneTickets] = None,\n    board: Optional[BoardFile] = None,   # hscaffold.module.board.board.file.file.BoardFile, BoardFile(root) when None\n    logger: Optional[Logger] = None,\n) -> None\n\ndef issue(self, reference: str) -> Optional[str]\n    # the roadmap_id of the board record (BoardRegister.items, BoardRecord.tool_id) whose tool_id equals the\n    # reference without its leading \"#\"; None when no record holds it or the board file is missing or unreadable\n    # (WARNING). Never raises.\n\ndef is_single(self, refs: Sequence[str]) -> bool  # unchanged: True only for one T reference\n\ndef members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n    # as before; an issue reference names what its record's roadmap ID names (a ticket, an epic or a phase).\n    # Raises SETicketGroupEmpty when no reference is given, and SETicketGroupReferenceUnknown\n    # (hscaffold.module.ticket.group.exception) when a reference is malformed, names no ticket, or is an issue\n    # reference no record holds; the message names each unknown reference\n\nasync def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]  # unchanged, through members\n```",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/group/test_issue.py` collects. The tests fail only for the missing issue references. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/module/ticket/group/group.py`, class `TicketGroup(TicketFlow)`:\n\n```python\nISSUE_REFERENCE: ClassVar[str] = r\"^(#[A-Za-z0-9][A-Za-z0-9-]*|[A-Z][A-Z0-9]*-\\d+)$\"\n# TICKET_REFERENCE, EPIC_REFERENCE and PHASE_REFERENCE are unchanged, and are tried first\n\ndef __init__(\n    self, root: Path,\n    console: Optional[TerminalConsole] = None,\n    roadmap: Optional[Roadmap] = None,\n    done: Optional[DoneTickets] = None,\n    board: Optional[BoardFile] = None,   # hscaffold.module.board.board.file.file.BoardFile, BoardFile(root) when None\n    logger: Optional[Logger] = None,\n) -> None\n\ndef issue(self, reference: str) -> Optional[str]\n    # the roadmap_id of the board record (BoardRegister.items, BoardRecord.tool_id) whose tool_id equals the\n    # reference without its leading \"#\"; None when no record holds it or the board file is missing or unreadable\n    # (WARNING). Never raises.\n\ndef is_single(self, refs: Sequence[str]) -> bool  # unchanged: True only for one T reference\n\ndef members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n    # as before; an issue reference names what its record's roadmap ID names (a ticket, an epic or a phase).\n    # Raises SETicketGroupEmpty when no reference is given, and SETicketGroupReferenceUnknown\n    # (hscaffold.module.ticket.group.exception) when a reference is malformed, names no ticket, or is an issue\n    # reference no record holds; the message names each unknown reference\n\nasync def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]  # unchanged, through members\n```",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the choice of the largest set of tickets",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/group/choice/test_choice.py"
    ],
    "brief": "Write `tests/module/ticket/group/choice/test_choice.py`, one `TestTicketStartChoice` class, for docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17: the largest set, the one with the most work after it in the ticket graph first, `tickets.max-running`) within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nBuild rows with `a_row` of `tests/module/ticket/start/rule/rule/helpers.py`. Use `pytest.mark.parametrize` for the cases of one behaviour.\n\n`largest`:\n- T1.01 conflicting with T1.02 and T1.03 gives [T1.02, T1.03].\n- Five tickets, two conflicting, gives four.\n- A conflict named on one side holds both ways.\n- Unknown IDs in conflicts are ignored.\n- Among equal sets, the earliest in the given order wins.\n- `cap=2` keeps the first two.\n- `cap=0` gives [].\n- `[]` gives [].\n\n`order` (the work after a ticket is counted from `rows`):\n- A chain T1.01 <- T1.02 <- T1.03 orders T1.01, T1.02, T1.03 whatever the given order.\n- A diamond counts each dependent once.\n- A cycle ends.\n- Ties keep the given order.\n- An ID with no row counts 0.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/choice/choice.py`:\n\n```python\nclass TicketStartChoice:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n\n    def order(self, tickets: Sequence[str], rows: Sequence[RoadmapTicketRow]) -> List[str]\n        # the tickets, most work after them first: the work after a ticket is the number of distinct rows of rows\n        # that need it, directly or through others, by row.prerequisites, counted by a private helper\n        # (_work_after, never public: no public method returns a dictionary); a cycle is tolerated and ends;\n        # ties keep the given order; an ID with no row counts 0\n\n    def largest(self, tickets: Sequence[str], conflicts: Sequence[Tuple[str, str]], cap: Optional[int] = None) -> List[str]\n        # the largest set of tickets no two of which conflict (each pair conflicts both ways, in either order; IDs\n        # not in tickets are ignored), the earliest in the given order among the largest, returned in the given\n        # order; then only its first cap tickets when cap is not None (cap <= 0 gives []). Never raises.\n```",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/group/choice/test_choice.py` collects. The tests fail only because `TicketStartChoice` is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/module/ticket/group/choice/choice.py`:\n\n```python\nclass TicketStartChoice:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n\n    def order(self, tickets: Sequence[str], rows: Sequence[RoadmapTicketRow]) -> List[str]\n        # the tickets, most work after them first: the work after a ticket is the number of distinct rows of rows\n        # that need it, directly or through others, by row.prerequisites, counted by a private helper\n        # (_work_after, never public: no public method returns a dictionary); a cycle is tolerated and ends;\n        # ties keep the given order; an ID with no row counts 0\n\n    def largest(self, tickets: Sequence[str], conflicts: Sequence[Tuple[str, str]], cap: Optional[int] = None) -> List[str]\n        # the largest set of tickets no two of which conflict (each pair conflicts both ways, in either order; IDs\n        # not in tickets are ignored), the earliest in the given order among the largest, returned in the given\n        # order; then only its first cap tickets when cap is not None (cap <= 0 gives []). Never raises.\n```",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the pilot tickets of a new phase",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/group/pilot/test_pilot.py"
    ],
    "brief": "Write `tests/module/ticket/group/pilot/test_pilot.py`, one `TestTicketPilots` class, for the pilots of docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17), within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md: \"a new phase is rehearsed first by one pilot ticket per new kind of area\").\n\nBuild rows with `a_row` of `tests/module/ticket/start/rule/rule/helpers.py` plus `model_copy(update={\"where\": \"`frontend/app/`\"})`, in a `tmp_path` root.\n\n`kind`:\n- `frontend/app/` gives \"frontend\".\n- `docs/` gives \"\".\n- `mkdocs.yml` gives \"\".\n- `src/a.py` gives \"\".\n\n`pilots`:\n- A phase opening `frontend/` and `infra/`, kinds no earlier row has: one pilot per kind, the ticket with the fewest prerequisites in the phase. Ties go to the fewest areas, then the lowest number.\n- A kind already in an earlier phase gives no pilot.\n- A kind with a merged ticket gives no pilot.\n- Every kind rehearsed gives [].\n- Pilot IDs are sorted and given once each.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/pilot/pilot.py`:\n\n```python\nclass TicketPilots:\n    UNKINDED: ClassVar[Tuple[str, ...]] = (\"docs\",)\n\n    def __init__(self, root: Path, areas: Optional[StartArea] = None, logger: Optional[Logger] = None) -> None\n        # areas: hscaffold.module.ticket.start.rule.area.area.StartArea, StartArea(root) when None\n\n    def kind(self, area: str) -> str\n        # the first segment of a folder area (\"frontend/backoffice/\" -> \"frontend\"); \"\" for a file area (no\n        # trailing \"/\"), a root file, or a folder whose first segment is in UNKINDED\n\n    def kinds(self, row: RoadmapTicketRow) -> Set[str]\n        # the kinds of areas.paths(row), \"\" left out\n\n    def pilots(self, phase_rows: Sequence[RoadmapTicketRow], earlier_rows: Sequence[RoadmapTicketRow], merged: Set[str]) -> List[str]\n        # the new kinds are the kinds of phase_rows that no row of earlier_rows has; a new kind is rehearsed once a\n        # phase row of that kind is in merged. For each kind not rehearsed, its pilot is the phase row of that kind\n        # with the fewest prerequisites of the phase before it along its longest chain, then the fewest areas, then\n        # the lowest (phase, number). Returns the pilot IDs once each, sorted by (phase, number); [] when every new\n        # kind is rehearsed. Never raises.\n```",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/group/pilot/test_pilot.py` collects. The tests fail only because `TicketPilots` is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/module/ticket/group/pilot/pilot.py`:\n\n```python\nclass TicketPilots:\n    UNKINDED: ClassVar[Tuple[str, ...]] = (\"docs\",)\n\n    def __init__(self, root: Path, areas: Optional[StartArea] = None, logger: Optional[Logger] = None) -> None\n        # areas: hscaffold.module.ticket.start.rule.area.area.StartArea, StartArea(root) when None\n\n    def kind(self, area: str) -> str\n        # the first segment of a folder area (\"frontend/backoffice/\" -> \"frontend\"); \"\" for a file area (no\n        # trailing \"/\"), a root file, or a folder whose first segment is in UNKINDED\n\n    def kinds(self, row: RoadmapTicketRow) -> Set[str]\n        # the kinds of areas.paths(row), \"\" left out\n\n    def pilots(self, phase_rows: Sequence[RoadmapTicketRow], earlier_rows: Sequence[RoadmapTicketRow], merged: Set[str]) -> List[str]\n        # the new kinds are the kinds of phase_rows that no row of earlier_rows has; a new kind is rehearsed once a\n        # phase row of that kind is in merged. For each kind not rehearsed, its pilot is the phase row of that kind\n        # with the fewest prerequisites of the phase before it along its longest chain, then the fewest areas, then\n        # the lowest (phase, number). Returns the pilot IDs once each, sorted by (phase, number); [] when every new\n        # kind is rehearsed. Never raises.\n```",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the group run: largest set, pilots, cap and --force",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/group/run/start/test_largest.py",
      "tests/module/ticket/group/run/start/test_pilot.py",
      "tests/module/ticket/group/run/start/test_cap.py",
      "tests/module/ticket/group/run/start/test_force.py",
      "tests/module/ticket/group/run/factory/test_factory.py"
    ],
    "brief": "Write the tests of how `TicketGroupRun` starts its tickets. The specification pages are:\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, `--force`);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16, a forced start logs the missing prerequisite);\n- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);\n- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nRun real groups as `tests/module/ticket/group/run/test_run.py` and `tests/e2e/parity/start/test_rule.py` do: `a_project` / `overlapped` of `tests/module/ticket/group/run/helpers.py`, `StandInWorkerAdapter`, and `a_console` / `a_limit` of `tests/module/ticket/run/helpers.py`, with `asyncio.run(run.execute())`. Edit `harness.yaml` through `HarnessConfigFile` for the `tickets` section.\n\nThe files:\n- `start/test_largest.py` (`TestGroupRunLargestSet`):\n  - T1.01 (a, b), T1.02 (a), T1.03 (b): `started` is [T1.02, T1.03], and they overlap in time.\n  - With T1.01 needed by two other tickets of the roadmap, T1.01 is taken first.\n  - Running again starts nothing twice.\n- `start/test_pilot.py` (`TestGroupRunPilots`):\n  - A group `P1` whose tickets open `frontend/` (areas in the roadmap `where`) starts only the pilot. The others are held with `PILOT_REASON`.\n  - With `pilots=False`, or `tickets.pilots: false`, or refs that are an epic, the largest set starts.\n- `start/test_cap.py` (`TestGroupRunCap`):\n  - Three free tickets and `tickets.max-running: 2`: never more than two run at once (timeline).\n  - A ticket left out by the cap is held with `CAP_REASON` when it is never started.\n- `start/test_force.py` (`TestGroupRunForce`):\n  - With `force=True`, a ticket held by a missing prerequisite starts, is in `forced`, and its PROGRESS.md holds the `FORCED_EVENT` of `StartRule`.\n  - A done ticket is still left out.\n  - A ticket refused by the assignee condition never starts.\n  - The one-ticket path is forced the same way.\n- `factory/test_factory.py`: keep its tests, and add that `force` and `pilots` reach the run built by `create()`.\n\nThe tests must pass on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/run/run.py`, class `TicketGroupRun(AsyncRunnable)`:\n\n```python\nPILOT_REASON: ClassVar[str] = \"The pilot tickets of the phase start first: {pilots}.\"\nCAP_REASON: ClassVar[str] = \"The team's cap of {cap} tickets at once is reached.\"\nFORCED_LINE: ClassVar[str] = \"{ticket}: forced past {count} reasons\"\n# POLL_INTERVAL_S, START_LINE, HELD_LINE, LEFT_OUT_LINE and STOPPED_LINE are unchanged\n\ndef __init__(\n    self, root: Path, refs: Sequence[str],\n    console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None,\n    limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None,\n    rule: Optional[StartRule] = None, host: Optional[GitHostAdapter] = None,\n    assignee: Optional[TicketAssignee] = None,\n    force: bool = False,\n    pilots: bool = True,\n    choice: Optional[TicketStartChoice] = None,   # hscaffold.module.ticket.group.choice.choice, a new one when None\n    pilot: Optional[TicketPilots] = None,         # hscaffold.module.ticket.group.pilot.pilot, TicketPilots(root) when None\n    logger: Optional[Logger] = None,\n) -> None\n# new attributes: force (bool), pilots (bool), choice (TicketStartChoice), pilot (TicketPilots),\n#                 forced (List[str], the tickets started past held reasons, in start order)\n# unchanged attributes: started, places, timeline, held, left_out, stopped, finished, exit_code\n```\n\nA pass of a group:\n1. Every pending ticket is judged against `set(self.runs)`. DONE and REVIEW are left out.\n2. A HELD ticket:\n   - with `force`, `rule.force(row, verdict)`; when it returns [], the ticket starts in `StartPlace.CHECKOUT` and goes to `forced`, and `FORCED_LINE` is printed;\n   - otherwise it is held with its reasons, and with the refusals when forced.\n3. Pilots are on when `self.pilots` and (`config.tickets is None` or `config.tickets.pilots`), and a reference is a phase `P<n>`. Then `pilot.pilots(group.members([\"P<n>\"]), <roadmap rows of earlier phases>, await rule.done.merged())`. When it is not empty, each ready ticket that is no pilot is held with `PILOT_REASON.format(pilots=\", \".join(pilots))`.\n4. The ready tickets are ordered by `choice.order(ids, <every roadmap row>)`.\n5. `choice.largest(order, rule.conflicts(<ready rows>), cap)` chooses the set. `cap` is `config.tickets.max_running - len(self.runs)` when `max_running` is set, else `None`.\n6. Each chosen ticket is judged again against `set(self.runs)` and started at its verdict's place.\n7. A ready ticket left out only by the cap is held with `CAP_REASON.format(cap=max_running)`. One left out by an overlap stays pending, unreported.\n\nOne ticket (`is_single`) takes no pilot and no cap. With `force`, its held reasons go through `rule.force`, and it runs when that returns []. A done ticket never runs by force.\n\nModule `src/hscaffold/module/ticket/group/run/factory/factory.py`:\n\n```python\nclass TicketGroupRunFactory(RunnableFactory[TicketGroupRun]):\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, force: bool = False, pilots: bool = True, logger: Optional[Logger] = None) -> None\n    def create(self) -> TicketGroupRun  # passes force and pilots by keyword\n```\n\nUsed from the start rule:\n- `StartRule.force`;\n- `StartRule.conflicts(rows) -> List[Tuple[str, str]]`;\n- `StartRule.FORCED_EVENT` = \"Started with --force past: {reason}\";\n- `StartRule.PREREQUISITE_REASON`.\n\nConfiguration: `HarnessConfig.tickets: Optional[TicketsConfig]`, whose fields are `max_running: Optional[int]` and `pilots: bool`.",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/group/run` collects every test. The new ones fail only because the interface is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/module/ticket/group/run/run.py`, class `TicketGroupRun(AsyncRunnable)`:\n\n```python\nPILOT_REASON: ClassVar[str] = \"The pilot tickets of the phase start first: {pilots}.\"\nCAP_REASON: ClassVar[str] = \"The team's cap of {cap} tickets at once is reached.\"\nFORCED_LINE: ClassVar[str] = \"{ticket}: forced past {count} reasons\"\n# POLL_INTERVAL_S, START_LINE, HELD_LINE, LEFT_OUT_LINE and STOPPED_LINE are unchanged\n\ndef __init__(\n    self, root: Path, refs: Sequence[str],\n    console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None,\n    limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None,\n    rule: Optional[StartRule] = None, host: Optional[GitHostAdapter] = None,\n    assignee: Optional[TicketAssignee] = None,\n    force: bool = False,\n    pilots: bool = True,\n    choice: Optional[TicketStartChoice] = None,   # hscaffold.module.ticket.group.choice.choice, a new one when None\n    pilot: Optional[TicketPilots] = None,         # hscaffold.module.ticket.group.pilot.pilot, TicketPilots(root) when None\n    logger: Optional[Logger] = None,\n) -> None\n# new attributes: force (bool), pilots (bool), choice (TicketStartChoice), pilot (TicketPilots),\n#                 forced (List[str], the tickets started past held reasons, in start order)\n# unchanged attributes: started, places, timeline, held, left_out, stopped, finished, exit_code\n```\n\nA pass of a group:\n1. Every pending ticket is judged against `set(self.runs)`. DONE and REVIEW are left out.\n2. A HELD ticket:\n   - with `force`, `rule.force(row, verdict)`; when it returns [], the ticket starts in `StartPlace.CHECKOUT` and goes to `forced`, and `FORCED_LINE` is printed;\n   - otherwise it is held with its reasons, and with the refusals when forced.\n3. Pilots are on when `self.pilots` and (`config.tickets is None` or `config.tickets.pilots`), and a reference is a phase `P<n>`. Then `pilot.pilots(group.members([\"P<n>\"]), <roadmap rows of earlier phases>, await rule.done.merged())`. When it is not empty, each ready ticket that is no pilot is held with `PILOT_REASON.format(pilots=\", \".join(pilots))`.\n4. The ready tickets are ordered by `choice.order(ids, <every roadmap row>)`.\n5. `choice.largest(order, rule.conflicts(<ready rows>), cap)` chooses the set. `cap` is `config.tickets.max_running - len(self.runs)` when `max_running` is set, else `None`.\n6. Each chosen ticket is judged again against `set(self.runs)` and started at its verdict's place.\n7. A ready ticket left out only by the cap is held with `CAP_REASON.format(cap=max_running)`. One left out by an overlap stays pending, unreported.\n\nOne ticket (`is_single`) takes no pilot and no cap. With `force`, its held reasons go through `rule.force`, and it runs when that returns []. A done ticket never runs by force.\n\nModule `src/hscaffold/module/ticket/group/run/factory/factory.py`:\n\n```python\nclass TicketGroupRunFactory(RunnableFactory[TicketGroupRun]):\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, force: bool = False, pilots: bool = True, logger: Optional[Logger] = None) -> None\n    def create(self) -> TicketGroupRun  # passes force and pilots by keyword\n```\n\nUsed from the start rule:\n- `StartRule.force`;\n- `StartRule.conflicts(rows) -> List[Tuple[str, str]]`;\n- `StartRule.FORCED_EVENT` = \"Started with --force past: {reason}\";\n- `StartRule.PREREQUISITE_REASON`.\n\nConfiguration: `HarnessConfig.tickets: Optional[TicketsConfig]`, whose fields are `max_running: Optional[int]` and `pilots: bool`.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of the --force and --no-pilots options of ticket run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/ticket/run/test_option.py"
    ],
    "brief": "Write `tests/command/ticket/run/test_option.py`, one `TestTicketRunOptions` class. `tests/command/ticket/` already holds five Python files, so the test goes in a sub-folder. It tests the command line of docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md (I-T01-01: `ticket run` with `--force`), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: `--force`) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17: `--no-pilots`). The layer rule of docs/specs/03-technical/repository-layout.md applies: `command/` holds no logic.\n\nLike `test_the_person_can_force_a_run_from_the_command_line` of `tests/e2e/parity/start/test_rule.py`, read `typer.main.get_command(HscaffoldCommand().application())`. Assert that:\n- `ticket run` has the `--force` and `--no-pilots` flags, both false by default;\n- their help texts are `TicketCommand.FORCE_HELP` and `NO_PILOTS_HELP`;\n- `hscaffold ticket run --help` lists both, run with `typer.testing.CliRunner`.\n\nReuse the fixtures of `tests/command/ticket/conftest.py` where they fit. Write no `__init__.py`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/command/ticket/ticket.py`, class `TicketCommand(LifecycleCommand)`:\n\n```python\nFORCE_HELP: ClassVar[str] = \"Start the held tickets on your word, the problems logged in their PROGRESS.md, never a done ticket or one you are not the verified assignee of.\"\nNO_PILOTS_HELP: ClassVar[str] = \"Start the largest set of tickets at once, with no pilot ticket first.\"\n\ndef run_ticket(\n    self,\n    ctx: typer.Context,\n    refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)],\n    force: Annotated[bool, typer.Option(\"--force\", help=TicketCommand.FORCE_HELP)] = False,\n    no_pilots: Annotated[bool, typer.Option(\"--no-pilots\", help=TicketCommand.NO_PILOTS_HELP)] = False,\n) -> None\n    # calls TicketGroupRunFactory(self._roots().project, refs, force=force, pilots=not no_pilots).create(),\n    # runs it with asyncio.run(run.execute()), and leaves with run.exit_code\n```\n\n`TicketGroupRunFactory` (`hscaffold.module.ticket.group.run.factory.factory`) is built as `(root, refs, console=None, adapter=None, limit=None, force: bool = False, pilots: bool = True, logger=None)`.",
    "done_when": "`uv run pytest --collect-only tests/command/ticket/run/test_option.py` collects. The tests fail only because the options are missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `src/hscaffold/command/ticket/ticket.py`, class `TicketCommand(LifecycleCommand)`:\n\n```python\nFORCE_HELP: ClassVar[str] = \"Start the held tickets on your word, the problems logged in their PROGRESS.md, never a done ticket or one you are not the verified assignee of.\"\nNO_PILOTS_HELP: ClassVar[str] = \"Start the largest set of tickets at once, with no pilot ticket first.\"\n\ndef run_ticket(\n    self,\n    ctx: typer.Context,\n    refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)],\n    force: Annotated[bool, typer.Option(\"--force\", help=TicketCommand.FORCE_HELP)] = False,\n    no_pilots: Annotated[bool, typer.Option(\"--no-pilots\", help=TicketCommand.NO_PILOTS_HELP)] = False,\n) -> None\n    # calls TicketGroupRunFactory(self._roots().project, refs, force=force, pilots=not no_pilots).create(),\n    # runs it with asyncio.run(run.execute()), and leaves with run.exit_code\n```\n\n`TicketGroupRunFactory` (`hscaffold.module.ticket.group.run.factory.factory`) is built as `(root, refs, console=None, adapter=None, limit=None, force: bool = False, pilots: bool = True, logger=None)`.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Remove the xfail marks of the parity tests this ticket makes pass",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/start/test_rule.py",
      "tests/e2e/parity/start/test_group.py",
      "tests/e2e/parity/progress/test_efficiency.py"
    ],
    "brief": "Remove the strict `xfail` marks of the parity tests whose behaviour T9.57 builds. These are the rows `TKT-16`, `TKT-20`, `TKT-30` and `tickets-check` of docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19), from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). The behaviour is in:\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);\n- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);\n- docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06).\n\nRemove the mark, and change nothing else in the test bodies, from:\n- `tests/e2e/parity/start/test_rule.py`:\n  - `test_two_tickets_of_one_area_do_not_run_in_the_same_checkout`;\n  - `test_the_largest_set_of_tickets_that_share_no_file_starts`;\n  - `test_a_checkout_without_a_merged_prerequisite_does_not_start_the_ticket`;\n  - `test_the_person_can_force_a_run_from_the_command_line`.\n- `tests/e2e/parity/start/test_group.py`: `test_an_issue_number_names_its_ticket`.\n- `tests/e2e/parity/progress/test_efficiency.py`: `test_a_done_phase_without_its_report_holds_the_next_phase`.\n\nKeep these marked, since T9.57 does not build them (see the ticket's assumptions):\n- `test_a_start_can_be_checked_without_starting` (`ticket check`);\n- `test_the_pilot_tickets_of_a_new_phase_are_listed` (`ticket pilots`);\n- `ticket list`, `ticket setup`, and `done`/`next`/`watch`.\n\nDrop each import left unused.\n\nInterface (the tests and the code meet on it): These tests use the following interfaces, built by other tasks:\n- `StartRule.judge(row, group, running) -> StartVerdict` and `StartRule.PREREQUISITE_REASON` (`hscaffold.module.ticket.start.rule.rule`). `judge` holds a ticket whose area overlaps a running ticket's files, and a ticket whose checkout lacks a merged prerequisite. It also adds `StartPhaseGate.REASON`, which holds \"efficiency\", for a ticket of the phase after a done phase that has no valid report.\n- `TicketGroupRun(root, refs, console=..., adapter=..., limit=...)` with its `started` attribute. It starts the largest set.\n- `TicketGroup(root).members([\"#12\"])`. It names the ticket of the board record whose `tool_id` is \"12\".\n- `hscaffold ticket run`, with a `--force` option (`TicketCommand.run_ticket`).",
    "done_when": "The six marks are gone and the other marks stay. `uv run ruff check tests/e2e/parity` passes. `uv run pytest tests/convention -n 2` passes. Once K18, K19, K22 and K23 are integrated, `uv run pytest tests/e2e/parity -n 2` passes.",
    "interface": "These tests use the following interfaces, built by other tasks:\n- `StartRule.judge(row, group, running) -> StartVerdict` and `StartRule.PREREQUISITE_REASON` (`hscaffold.module.ticket.start.rule.rule`). `judge` holds a ticket whose area overlaps a running ticket's files, and a ticket whose checkout lacks a merged prerequisite. It also adds `StartPhaseGate.REASON`, which holds \"efficiency\", for a ticket of the phase after a done phase that has no valid report.\n- `TicketGroupRun(root, refs, console=..., adapter=..., limit=...)` with its `started` attribute. It starts the largest set.\n- `TicketGroup(root).members([\"#12\"])`. It names the ticket of the board record whose `tool_id` is \"12\".\n- `hscaffold ticket run`, with a `--force` option (`TicketCommand.run_ticket`).",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "The tickets configuration section",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/ticket/__init__.py",
      "src/hscaffold/model/core/config/ticket/config.py",
      "src/hscaffold/model/core/config/ticket/exception/__init__.py",
      "src/hscaffold/model/core/config/ticket/exception/tickets_config_exceptions.py",
      "src/hscaffold/model/core/config/harness/config/config.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Build the `tickets` section of harness.yaml, `tickets.max-running` and `tickets.pilots`, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17, Configurable) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08, Configurable) state, from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Then add it to `HarnessConfig`.\n\nFollow the Models rules of AGENT.md (D37) and the shape of `src/hscaffold/model/core/config/rule/budget/` and its exceptions:\n- `Field(description=...)` on every field;\n- validators `validate_<field>` with `mode=\"before\"` and no `@classmethod`;\n- a bool is rejected where a number is expected;\n- messages as the `exception-and-log-messages` skill says;\n- the model never logs;\n- exceptions re-exported in a sorted `__all__`.\n\nThe tests are K01's: `tests/model/core/config/ticket/test_config.py` and `tests/model/core/config/harness/config/test_tickets.py`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/model/core/config/ticket/config.py`:\n\n```python\nclass TicketsConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection (extra forbidden, frozen, kebab-case aliases)\n    SECTION: ClassVar[str] = \"tickets\"\n    MAX_RUNNING_MIN: ClassVar[int] = 1\n    max_running: Optional[int] = Field(default=None, description=...)  # file key \"max-running\"; None means no cap\n    pilots: bool = Field(default=True, description=...)                # file key \"pilots\"\n\n    @field_validator(\"max_running\", mode=\"before\")\n    def validate_max_running(cls, value: JsonValue) -> Optional[int]\n        # None -> None; an int (never a bool) >= MAX_RUNNING_MIN -> the int; anything else raises SETicketsConfigInvalidMaxRunning\n\n    @field_validator(\"pilots\", mode=\"before\")\n    def validate_pilots(cls, value: JsonValue) -> bool\n        # None -> True; a bool -> the bool; anything else raises SETicketsConfigInvalidPilots\n\n    @model_serializer(mode=\"wrap\")\n    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]\n        # the dump, leaving out \"max-running\" while it is None\n```\n\nModule `src/hscaffold/model/core/config/ticket/exception/tickets_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/ticket/exception/__init__.py` (import from `hscaffold.model.core.config.ticket.exception`):\n\n```python\nclass SEInvalidTicketsConfigException(SEInvalidModelException)  # hscaffold.core.exception\nclass SETicketsConfigInvalidMaxRunning(SEInvalidTicketsConfigException)\nclass SETicketsConfigInvalidPilots(SEInvalidTicketsConfigException)\n# each is built as Exc(cause: str, action: str), like the neighbouring config exceptions\n```\n\nModule `src/hscaffold/model/core/config/harness/config/config.py`, `HarnessConfig` gains:\n\n```python\ntickets: Optional[TicketsConfig] = Field(default=None, description=\"The tickets section, absent unless written.\")  # key \"tickets\"\n\n@field_validator(\"tickets\", mode=\"before\")\ndef validate_tickets(cls, value: JsonValue) -> Union[JsonValue, TicketsConfig]  # None -> None, else the value, which TicketsConfig validates\n```\n\nAn unknown key under `tickets` raises `SEHarnessConfigUnknownKey` (`hscaffold.model.core.config.harness.config.exception`), through `HarnessSection`.",
    "done_when": "`uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/core/config` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/model/core/config/ticket/config.py`:\n\n```python\nclass TicketsConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection (extra forbidden, frozen, kebab-case aliases)\n    SECTION: ClassVar[str] = \"tickets\"\n    MAX_RUNNING_MIN: ClassVar[int] = 1\n    max_running: Optional[int] = Field(default=None, description=...)  # file key \"max-running\"; None means no cap\n    pilots: bool = Field(default=True, description=...)                # file key \"pilots\"\n\n    @field_validator(\"max_running\", mode=\"before\")\n    def validate_max_running(cls, value: JsonValue) -> Optional[int]\n        # None -> None; an int (never a bool) >= MAX_RUNNING_MIN -> the int; anything else raises SETicketsConfigInvalidMaxRunning\n\n    @field_validator(\"pilots\", mode=\"before\")\n    def validate_pilots(cls, value: JsonValue) -> bool\n        # None -> True; a bool -> the bool; anything else raises SETicketsConfigInvalidPilots\n\n    @model_serializer(mode=\"wrap\")\n    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]\n        # the dump, leaving out \"max-running\" while it is None\n```\n\nModule `src/hscaffold/model/core/config/ticket/exception/tickets_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/ticket/exception/__init__.py` (import from `hscaffold.model.core.config.ticket.exception`):\n\n```python\nclass SEInvalidTicketsConfigException(SEInvalidModelException)  # hscaffold.core.exception\nclass SETicketsConfigInvalidMaxRunning(SEInvalidTicketsConfigException)\nclass SETicketsConfigInvalidPilots(SEInvalidTicketsConfigException)\n# each is built as Exc(cause: str, action: str), like the neighbouring config exceptions\n```\n\nModule `src/hscaffold/model/core/config/harness/config/config.py`, `HarnessConfig` gains:\n\n```python\ntickets: Optional[TicketsConfig] = Field(default=None, description=\"The tickets section, absent unless written.\")  # key \"tickets\"\n\n@field_validator(\"tickets\", mode=\"before\")\ndef validate_tickets(cls, value: JsonValue) -> Union[JsonValue, TicketsConfig]  # None -> None, else the value, which TicketsConfig validates\n```\n\nAn unknown key under `tickets` raises `SEHarnessConfigUnknownKey` (`hscaffold.model.core.config.harness.config.exception`), through `HarnessSection`.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The rules.efficiency configuration section",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/core/config/rule/efficiency/__init__.py",
      "src/hscaffold/model/core/config/rule/efficiency/config.py",
      "src/hscaffold/model/core/config/rule/efficiency/exception/__init__.py",
      "src/hscaffold/model/core/config/rule/efficiency/exception/rule_efficiency_config_exceptions.py",
      "src/hscaffold/model/core/config/rule/config.py"
    ],
    "brief": "Build the `rules.efficiency` section with its key `required-before-next-phase` (true by default), the switch of the start gate of docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Add it to `RulesConfig` with the property `requires_efficiency_report`.\n\nFollow the Models rules of AGENT.md and the shape of `src/hscaffold/model/core/config/rule/budget/`. Extend `RulesConfig.serialize_section` so that an unset `efficiency` is left out of the dump. The tests are K02's: `tests/model/core/config/rule/efficiency/test_config.py` and `tests/model/core/config/rule/test_efficiency.py`. The existing tests of `tests/model/core/config/rule/` must still pass.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/model/core/config/rule/efficiency/config.py`:\n\n```python\nclass RuleEfficiencyConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection\n    SECTION: ClassVar[str] = \"rules.efficiency\"\n    required_before_next_phase: bool = Field(default=True, description=...)  # file key \"required-before-next-phase\"\n\n    @field_validator(\"required_before_next_phase\", mode=\"before\")\n    def validate_required_before_next_phase(cls, value: JsonValue) -> bool\n        # None -> True; a bool -> the bool; anything else raises SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase\n```\n\nModule `src/hscaffold/model/core/config/rule/efficiency/exception/rule_efficiency_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/rule/efficiency/exception/__init__.py` (import from `hscaffold.model.core.config.rule.efficiency.exception`):\n\n```python\nclass SEInvalidRuleEfficiencyConfigException(SEInvalidModelException)  # hscaffold.core.exception\nclass SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase(SEInvalidRuleEfficiencyConfigException)\n# built as Exc(cause: str, action: str)\n```\n\nModule `src/hscaffold/model/core/config/rule/config.py`, `RulesConfig` gains:\n\n```python\nefficiency: Optional[RuleEfficiencyConfig] = Field(default=None, description=\"The efficiency report section.\")  # key \"efficiency\"\n\n@field_validator(\"efficiency\", mode=\"before\")\ndef validate_efficiency(cls, value: Union[JsonValue, RuleEfficiencyConfig]) -> Union[JsonValue, RuleEfficiencyConfig]  # None stays None, else the value\n\n# serialize_section also leaves out \"efficiency\" while it is None\n\n@property\ndef requires_efficiency_report(self) -> bool  # efficiency.required_before_next_phase, True when efficiency is None\n```\n\nAn unknown key under `efficiency` raises `SEHarnessConfigUnknownKey`, through `HarnessSection`.",
    "done_when": "`uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/core/config` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/model/core/config/rule/efficiency/config.py`:\n\n```python\nclass RuleEfficiencyConfig(HarnessSection):  # hscaffold.model.core.config.harness_section.HarnessSection\n    SECTION: ClassVar[str] = \"rules.efficiency\"\n    required_before_next_phase: bool = Field(default=True, description=...)  # file key \"required-before-next-phase\"\n\n    @field_validator(\"required_before_next_phase\", mode=\"before\")\n    def validate_required_before_next_phase(cls, value: JsonValue) -> bool\n        # None -> True; a bool -> the bool; anything else raises SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase\n```\n\nModule `src/hscaffold/model/core/config/rule/efficiency/exception/rule_efficiency_config_exceptions.py`, re-exported in a sorted `__all__` by `src/hscaffold/model/core/config/rule/efficiency/exception/__init__.py` (import from `hscaffold.model.core.config.rule.efficiency.exception`):\n\n```python\nclass SEInvalidRuleEfficiencyConfigException(SEInvalidModelException)  # hscaffold.core.exception\nclass SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase(SEInvalidRuleEfficiencyConfigException)\n# built as Exc(cause: str, action: str)\n```\n\nModule `src/hscaffold/model/core/config/rule/config.py`, `RulesConfig` gains:\n\n```python\nefficiency: Optional[RuleEfficiencyConfig] = Field(default=None, description=\"The efficiency report section.\")  # key \"efficiency\"\n\n@field_validator(\"efficiency\", mode=\"before\")\ndef validate_efficiency(cls, value: Union[JsonValue, RuleEfficiencyConfig]) -> Union[JsonValue, RuleEfficiencyConfig]  # None stays None, else the value\n\n# serialize_section also leaves out \"efficiency\" while it is None\n\n@property\ndef requires_efficiency_report(self) -> bool  # efficiency.required_before_next_phase, True when efficiency is None\n```\n\nAn unknown key under `efficiency` raises `SEHarnessConfigUnknownKey`, through `HarnessSection`.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "The area of a ticket for the start rule",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/area/__init__.py",
      "src/hscaffold/module/ticket/start/rule/area/area.py"
    ],
    "brief": "Build `StartArea`, which reads the areas a ticket locks from its roadmap row, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08) states:\n- the area lock;\n- \"A ticket whose area names a file at the repository root (`mkdocs.yml`) locks that file only, never the folders of the area's other paths\".\n\nThe lock serves docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Read the paths between backticks with `PlannerFacts.WHERE_PATH` (`hscaffold.module.ticket.plan.fact.fact`), and the rows with `Roadmap` (`hscaffold.module.ticket.opening.roadmap.roadmap`). In `held`, catch the exceptions `Roadmap` raises for a missing or unreadable roadmap (`hscaffold.module.ticket.exception`).\n\nFollow AGENT.md: one class, banners, Google docstrings, the logger as the last argument, every function logging at its levels, no module constants. The tests are K03's: `tests/module/ticket/start/rule/area/test_area.py`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/area/area.py`:\n\n```python\nclass StartArea:\n    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None\n        # roadmap: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None\n\n    def paths(self, row: RoadmapTicketRow) -> List[str]\n        # the areas of the row (hscaffold.model.module.ticket.row.row.RoadmapTicketRow): each path between backticks\n        # in row.where (PlannerFacts.WHERE_PATH); \"\\\\\" -> \"/\", a leading \"./\" removed, empty items and \"*\" skipped.\n        # A path ending with \"/\", or naming an existing folder below root, is a folder written with one trailing \"/\"\n        # (\"backend/x\" on disk -> \"backend/x/\"). Any other path, a file at the repository root such as \"mkdocs.yml\"\n        # included, is kept as written: exactly one file. Sorted, each once.\n\n    def held(self, ticket_id: str) -> List[str]\n        # paths() of the roadmap row of ticket_id; [] when the roadmap has no such row or cannot be read\n        # (WARNING logged). Never raises.\n```\n\nNothing is raised. Two paths overlap as `StartRule.shared` (`hscaffold.module.ticket.start.rule.rule.StartRule`) says: equal, or a folder path ending with \"/\" and a path below it. So \"mkdocs.yml\" overlaps only \"mkdocs.yml\".",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/area -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/module/ticket/start/rule/area/area.py`:\n\n```python\nclass StartArea:\n    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None\n        # roadmap: hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None\n\n    def paths(self, row: RoadmapTicketRow) -> List[str]\n        # the areas of the row (hscaffold.model.module.ticket.row.row.RoadmapTicketRow): each path between backticks\n        # in row.where (PlannerFacts.WHERE_PATH); \"\\\\\" -> \"/\", a leading \"./\" removed, empty items and \"*\" skipped.\n        # A path ending with \"/\", or naming an existing folder below root, is a folder written with one trailing \"/\"\n        # (\"backend/x\" on disk -> \"backend/x/\"). Any other path, a file at the repository root such as \"mkdocs.yml\"\n        # included, is kept as written: exactly one file. Sorted, each once.\n\n    def held(self, ticket_id: str) -> List[str]\n        # paths() of the roadmap row of ticket_id; [] when the roadmap has no such row or cannot be read\n        # (WARNING logged). Never raises.\n```\n\nNothing is raised. Two paths overlap as `StartRule.shared` (`hscaffold.module.ticket.start.rule.rule.StartRule`) says: equal, or a folder path ending with \"/\" and a path below it. So \"mkdocs.yml\" overlaps only \"mkdocs.yml\".",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "The check of a checkout behind a merged prerequisite",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/checkout/__init__.py",
      "src/hscaffold/module/ticket/start/rule/checkout/checkout.py"
    ],
    "brief": "Build `StartCheckout`, which tells which merged prerequisites a checkout lacks, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) states, within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nRun Git through `GitProcess`:\n- `probe(arguments, folder) -> (code, output)`;\n- `call(arguments, folder) -> str`;\n- it raises `SEGitError` (`hscaffold.core.git.exception`).\n\nPick the reference as `DoneTickets._ref` does (`origin/<branch>`, else `<branch>`), and read each subject's ticket with `BranchTicket().of_subject` (`hscaffold.module.board.branch.ticket.ticket`). Never use a shell. The code must work on Windows, macOS and Linux.\n\nFollow AGENT.md: async methods after the sync ones, logging, docstrings. The tests are K04's: `tests/module/ticket/start/rule/checkout/test_checkout.py`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/checkout/checkout.py`:\n\n```python\nclass StartCheckout:\n    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n        # git: hscaffold.core.git.process.process.GitProcess, a new one when None\n\n    async def merge_commit(self, ticket_id: str) -> Optional[str]\n        # the full SHA of the newest commit of origin/<development_branch>, else of the local <development_branch>,\n        # whose subject names ticket_id (hscaffold.module.board.branch.ticket.ticket.BranchTicket().of_subject).\n        # None when there is no such ref or commit, or when Git fails (SEGitError caught, WARNING logged).\n\n    async def missing(self, prerequisites: Sequence[str], folder: Path) -> List[str]\n        # the prerequisites, sorted, whose merge commit exists and is not an ancestor of HEAD in folder\n        # (git merge-base --is-ancestor <sha> HEAD run in folder exits non-zero).\n        # A prerequisite with no merge commit is never missing.\n        # A folder that is no Git checkout gives [] with a WARNING. Never raises.\n```",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/checkout -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/module/ticket/start/rule/checkout/checkout.py`:\n\n```python\nclass StartCheckout:\n    def __init__(self, root: Path, development_branch: str, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n        # git: hscaffold.core.git.process.process.GitProcess, a new one when None\n\n    async def merge_commit(self, ticket_id: str) -> Optional[str]\n        # the full SHA of the newest commit of origin/<development_branch>, else of the local <development_branch>,\n        # whose subject names ticket_id (hscaffold.module.board.branch.ticket.ticket.BranchTicket().of_subject).\n        # None when there is no such ref or commit, or when Git fails (SEGitError caught, WARNING logged).\n\n    async def missing(self, prerequisites: Sequence[str], folder: Path) -> List[str]\n        # the prerequisites, sorted, whose merge commit exists and is not an ancestor of HEAD in folder\n        # (git merge-base --is-ancestor <sha> HEAD run in folder exits non-zero).\n        # A prerequisite with no merge commit is never missing.\n        # A folder that is no Git checkout gives [] with a WARNING. Never raises.\n```",
    "wave": 2
  },
  {
    "id": "K19",
    "title": "Issue references in a group",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/group.py"
    ],
    "brief": "Let `TicketGroup` resolve an issue reference of the project-management tool to the ticket, epic or phase its board record names, as docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08) say, from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nRead the register with `BoardFile(root).read()` (`hscaffold.module.board.board.file.file`, giving a `BoardRegister` whose `items` are `BoardRecord`s with `roadmap_id` and `tool_id`). Catch its errors for a missing or unreadable file, and treat them as \"no record\". Branch on the reference kind with `match`/`case`, as `_named` does. Update the action text of `SETicketGroupReferenceUnknown` to name issue references too, and remove the class's Notes bullet that says issue references are not resolved.\n\nThe tests are K07's (`tests/module/ticket/group/test_issue.py`) and the parity test `test_an_issue_number_names_its_ticket` of `tests/e2e/parity/start/test_group.py` (K12). Every existing test of `tests/module/ticket/group/` must still pass.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/group.py`, class `TicketGroup(TicketFlow)`:\n\n```python\nISSUE_REFERENCE: ClassVar[str] = r\"^(#[A-Za-z0-9][A-Za-z0-9-]*|[A-Z][A-Z0-9]*-\\d+)$\"\n# TICKET_REFERENCE, EPIC_REFERENCE and PHASE_REFERENCE are unchanged, and are tried first\n\ndef __init__(\n    self, root: Path,\n    console: Optional[TerminalConsole] = None,\n    roadmap: Optional[Roadmap] = None,\n    done: Optional[DoneTickets] = None,\n    board: Optional[BoardFile] = None,   # hscaffold.module.board.board.file.file.BoardFile, BoardFile(root) when None\n    logger: Optional[Logger] = None,\n) -> None\n\ndef issue(self, reference: str) -> Optional[str]\n    # the roadmap_id of the board record (BoardRegister.items, BoardRecord.tool_id) whose tool_id equals the\n    # reference without its leading \"#\"; None when no record holds it or the board file is missing or unreadable\n    # (WARNING). Never raises.\n\ndef is_single(self, refs: Sequence[str]) -> bool  # unchanged: True only for one T reference\n\ndef members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n    # as before; an issue reference names what its record's roadmap ID names (a ticket, an epic or a phase).\n    # Raises SETicketGroupEmpty when no reference is given, and SETicketGroupReferenceUnknown\n    # (hscaffold.module.ticket.group.exception) when a reference is malformed, names no ticket, or is an issue\n    # reference no record holds; the message names each unknown reference\n\nasync def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]  # unchanged, through members\n```",
    "done_when": "`uv run pytest tests/module/ticket/group/test_issue.py tests/module/ticket/group/test_group.py tests/e2e/parity/start/test_group.py -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/group` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/module/ticket/group/group.py`, class `TicketGroup(TicketFlow)`:\n\n```python\nISSUE_REFERENCE: ClassVar[str] = r\"^(#[A-Za-z0-9][A-Za-z0-9-]*|[A-Z][A-Z0-9]*-\\d+)$\"\n# TICKET_REFERENCE, EPIC_REFERENCE and PHASE_REFERENCE are unchanged, and are tried first\n\ndef __init__(\n    self, root: Path,\n    console: Optional[TerminalConsole] = None,\n    roadmap: Optional[Roadmap] = None,\n    done: Optional[DoneTickets] = None,\n    board: Optional[BoardFile] = None,   # hscaffold.module.board.board.file.file.BoardFile, BoardFile(root) when None\n    logger: Optional[Logger] = None,\n) -> None\n\ndef issue(self, reference: str) -> Optional[str]\n    # the roadmap_id of the board record (BoardRegister.items, BoardRecord.tool_id) whose tool_id equals the\n    # reference without its leading \"#\"; None when no record holds it or the board file is missing or unreadable\n    # (WARNING). Never raises.\n\ndef is_single(self, refs: Sequence[str]) -> bool  # unchanged: True only for one T reference\n\ndef members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]\n    # as before; an issue reference names what its record's roadmap ID names (a ticket, an epic or a phase).\n    # Raises SETicketGroupEmpty when no reference is given, and SETicketGroupReferenceUnknown\n    # (hscaffold.module.ticket.group.exception) when a reference is malformed, names no ticket, or is an issue\n    # reference no record holds; the message names each unknown reference\n\nasync def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]  # unchanged, through members\n```",
    "wave": 2
  },
  {
    "id": "K20",
    "title": "The choice of the largest set of tickets",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/choice/__init__.py",
      "src/hscaffold/module/ticket/group/choice/choice.py",
      "tests/module/ticket/group/choice/test_choice.py"
    ],
    "brief": "Build `TicketStartChoice`, which chooses the largest set of tickets that can run together, the one with the most work after it in the ticket graph first, capped by the team, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17) states, within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nThe bootstrap's `StartChoice.largest` (`.claude/scripts/bootstrap_harness/tickets/group/start_choice.py`) is the reference: a branch-and-bound search on bitmasks that keeps the earliest largest set. Write it in the engine's style:\n- its recursive helper is a private method whose Notes mark it as running for every event;\n- no module-level code;\n- `typing` generics;\n- logging at each level.\n\nThe tests are K08's: `tests/module/ticket/group/choice/test_choice.py`. This task now owns that file too (plan change, TKT-11): rewrite its `work_after` and `order` tests for `order(tickets, rows)`, and its `largest` tests for conflicts given as pairs, as the interface below says. The rest of K08's cases stay. `uv run pytest tests/convention -n 2` must pass, `public-raw-dict` included.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/choice/choice.py`:\n\n```python\nclass TicketStartChoice:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n\n    def order(self, tickets: Sequence[str], rows: Sequence[RoadmapTicketRow]) -> List[str]\n        # the tickets, most work after them first: the work after a ticket is the number of distinct rows of rows\n        # that need it, directly or through others, by row.prerequisites, counted by a private helper\n        # (_work_after, never public: no public method returns a dictionary); a cycle is tolerated and ends;\n        # ties keep the given order; an ID with no row counts 0\n\n    def largest(self, tickets: Sequence[str], conflicts: Sequence[Tuple[str, str]], cap: Optional[int] = None) -> List[str]\n        # the largest set of tickets no two of which conflict (each pair conflicts both ways, in either order; IDs\n        # not in tickets are ignored), the earliest in the given order among the largest, returned in the given\n        # order; then only its first cap tickets when cap is not None (cap <= 0 gives []). Never raises.\n```",
    "done_when": "`uv run pytest tests/module/ticket/group/choice -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/group` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/module/ticket/group/choice/choice.py`:\n\n```python\nclass TicketStartChoice:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n\n    def order(self, tickets: Sequence[str], rows: Sequence[RoadmapTicketRow]) -> List[str]\n        # the tickets, most work after them first: the work after a ticket is the number of distinct rows of rows\n        # that need it, directly or through others, by row.prerequisites, counted by a private helper\n        # (_work_after, never public: no public method returns a dictionary); a cycle is tolerated and ends;\n        # ties keep the given order; an ID with no row counts 0\n\n    def largest(self, tickets: Sequence[str], conflicts: Sequence[Tuple[str, str]], cap: Optional[int] = None) -> List[str]\n        # the largest set of tickets no two of which conflict (each pair conflicts both ways, in either order; IDs\n        # not in tickets are ignored), the earliest in the given order among the largest, returned in the given\n        # order; then only its first cap tickets when cap is not None (cap <= 0 gives []). Never raises.\n```",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "The start gate on a done phase's efficiency report",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/phase/__init__.py",
      "src/hscaffold/module/ticket/start/rule/phase/phase.py"
    ],
    "brief": "Build `StartPhaseGate`, which refuses a ticket of the phase after a done phase until that phase's efficiency report is valid. See docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08), from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nReuse the efficiency module rather than checking the report again:\n- `EfficiencyReportFile` (`exists`, `read`);\n- `PhaseFactsReader.read`;\n- `EfficiencyReportCheck(root, console, reader).findings(text, facts)`, with a `TerminalConsole()`;\n- the errors of `hscaffold.module.rule.efficiency.exception`.\n\nRead `Roadmap.ids()` for the tickets of a phase. When there is no roadmap, the done tickets of the phase alone make it.\n\nFollow AGENT.md. The tests are K05's: `tests/module/ticket/start/rule/phase/test_phase.py`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/phase/phase.py`:\n\n```python\nclass StartPhaseGate:\n    REASON: ClassVar[str] = \"Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.\"\n\n    def __init__(\n        self,\n        root: Path,\n        required: bool = True,\n        roadmap: Optional[Roadmap] = None,               # hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None\n        report: Optional[EfficiencyReportFile] = None,   # hscaffold.module.rule.efficiency.report.report.EfficiencyReportFile, EfficiencyReportFile(root) when None\n        reader: Optional[PhaseFactsReader] = None,       # hscaffold.module.rule.efficiency.fact.fact.PhaseFactsReader, PhaseFactsReader(root) when None\n        logger: Optional[Logger] = None,\n    ) -> None\n\n    def previous(self, ticket_id: str) -> Optional[str]\n        # \"T2.01\" -> \"P1\"; a phase-0 ticket -> None\n\n    def tickets(self, phase: str, done: Set[str]) -> List[str]\n        # the roadmap IDs of the phase (Roadmap.ids(); none when the roadmap cannot be read, WARNING logged)\n        # together with the IDs of done that belong to the phase; once each, sorted by ticket number\n\n    async def valid(self, phase: str) -> bool\n        # True when the report exists (report.exists(phase)) and\n        # EfficiencyReportCheck(root, TerminalConsole(), reader).findings(report.read(phase), await reader.read(phase)) == [].\n        # Any error of hscaffold.module.rule.efficiency.exception raised while reading gives False, with a WARNING.\n\n    async def reason(self, row: RoadmapTicketRow, done: Set[str]) -> Optional[str]\n        # None when required is False, the row has no previous phase, the previous phase has no ticket or a ticket\n        # not in done, or its report is valid; else REASON.format(phase=<previous phase>). Never raises.\n```",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/phase -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/module/ticket/start/rule/phase/phase.py`:\n\n```python\nclass StartPhaseGate:\n    REASON: ClassVar[str] = \"Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.\"\n\n    def __init__(\n        self,\n        root: Path,\n        required: bool = True,\n        roadmap: Optional[Roadmap] = None,               # hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, Roadmap(root) when None\n        report: Optional[EfficiencyReportFile] = None,   # hscaffold.module.rule.efficiency.report.report.EfficiencyReportFile, EfficiencyReportFile(root) when None\n        reader: Optional[PhaseFactsReader] = None,       # hscaffold.module.rule.efficiency.fact.fact.PhaseFactsReader, PhaseFactsReader(root) when None\n        logger: Optional[Logger] = None,\n    ) -> None\n\n    def previous(self, ticket_id: str) -> Optional[str]\n        # \"T2.01\" -> \"P1\"; a phase-0 ticket -> None\n\n    def tickets(self, phase: str, done: Set[str]) -> List[str]\n        # the roadmap IDs of the phase (Roadmap.ids(); none when the roadmap cannot be read, WARNING logged)\n        # together with the IDs of done that belong to the phase; once each, sorted by ticket number\n\n    async def valid(self, phase: str) -> bool\n        # True when the report exists (report.exists(phase)) and\n        # EfficiencyReportCheck(root, TerminalConsole(), reader).findings(report.read(phase), await reader.read(phase)) == [].\n        # Any error of hscaffold.module.rule.efficiency.exception raised while reading gives False, with a WARNING.\n\n    async def reason(self, row: RoadmapTicketRow, done: Set[str]) -> Optional[str]\n        # None when required is False, the row has no previous phase, the previous phase has no ticket or a ticket\n        # not in done, or its report is valid; else REASON.format(phase=<previous phase>). Never raises.\n```",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "The pilot tickets of a new phase",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/pilot/__init__.py",
      "src/hscaffold/module/ticket/group/pilot/pilot.py"
    ],
    "brief": "Build `TicketPilots`, which names one pilot ticket for each kind of area that a phase opens and no earlier phase has, as docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17) states, within docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nThe bootstrap's `PilotFinder.pilots` (`.claude/scripts/bootstrap_harness/reports/gantt/pilots/pilot_finder.py`) is the reference for the choice: the depth along the longest chain of prerequisites in the phase, then the fewest areas, then the lowest ID. Its kinds from the source project are replaced by the generic `kind` of the interface. Read areas through `StartArea.paths`.\n\nFollow AGENT.md. The tests are K09's: `tests/module/ticket/group/pilot/test_pilot.py`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/pilot/pilot.py`:\n\n```python\nclass TicketPilots:\n    UNKINDED: ClassVar[Tuple[str, ...]] = (\"docs\",)\n\n    def __init__(self, root: Path, areas: Optional[StartArea] = None, logger: Optional[Logger] = None) -> None\n        # areas: hscaffold.module.ticket.start.rule.area.area.StartArea, StartArea(root) when None\n\n    def kind(self, area: str) -> str\n        # the first segment of a folder area (\"frontend/backoffice/\" -> \"frontend\"); \"\" for a file area (no\n        # trailing \"/\"), a root file, or a folder whose first segment is in UNKINDED\n\n    def kinds(self, row: RoadmapTicketRow) -> Set[str]\n        # the kinds of areas.paths(row), \"\" left out\n\n    def pilots(self, phase_rows: Sequence[RoadmapTicketRow], earlier_rows: Sequence[RoadmapTicketRow], merged: Set[str]) -> List[str]\n        # the new kinds are the kinds of phase_rows that no row of earlier_rows has; a new kind is rehearsed once a\n        # phase row of that kind is in merged. For each kind not rehearsed, its pilot is the phase row of that kind\n        # with the fewest prerequisites of the phase before it along its longest chain, then the fewest areas, then\n        # the lowest (phase, number). Returns the pilot IDs once each, sorted by (phase, number); [] when every new\n        # kind is rehearsed. Never raises.\n```",
    "done_when": "`uv run pytest tests/module/ticket/group/pilot -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/group` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/module/ticket/group/pilot/pilot.py`:\n\n```python\nclass TicketPilots:\n    UNKINDED: ClassVar[Tuple[str, ...]] = (\"docs\",)\n\n    def __init__(self, root: Path, areas: Optional[StartArea] = None, logger: Optional[Logger] = None) -> None\n        # areas: hscaffold.module.ticket.start.rule.area.area.StartArea, StartArea(root) when None\n\n    def kind(self, area: str) -> str\n        # the first segment of a folder area (\"frontend/backoffice/\" -> \"frontend\"); \"\" for a file area (no\n        # trailing \"/\"), a root file, or a folder whose first segment is in UNKINDED\n\n    def kinds(self, row: RoadmapTicketRow) -> Set[str]\n        # the kinds of areas.paths(row), \"\" left out\n\n    def pilots(self, phase_rows: Sequence[RoadmapTicketRow], earlier_rows: Sequence[RoadmapTicketRow], merged: Set[str]) -> List[str]\n        # the new kinds are the kinds of phase_rows that no row of earlier_rows has; a new kind is rehearsed once a\n        # phase row of that kind is in merged. For each kind not rehearsed, its pilot is the phase row of that kind\n        # with the fewest prerequisites of the phase before it along its longest chain, then the fewest areas, then\n        # the lowest (phase, number). Returns the pilot IDs once each, sorted by (phase, number); [] when every new\n        # kind is rehearsed. Never raises.\n```",
    "wave": 3
  },
  {
    "id": "K25",
    "title": "README of the configuration models and the configuration page",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "docs/technical/configuration.md"
    ],
    "brief": "Document the two new sections of harness.yaml in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29: docs/harness/rules/tkt-29.md):\n- `tickets` (`max-running`, no cap by default; `pilots`, true by default), model `TicketsConfig` in `src/hscaffold/model/core/config/ticket/`;\n- `rules.efficiency` (`required-before-next-phase`, true by default), model `RuleEfficiencyConfig` in `src/hscaffold/model/core/config/rule/efficiency/`.\n\nThe pages to change:\n- `src/hscaffold/model/core/config/README.md`: its tree, its table of models and its prose.\n- `docs/technical/configuration.md`: add a `### tickets` section among the top-level keys and the efficiency keys under `### rules`, in the page's style, with GitHub links to the model files.\n\nLink these, as repository-relative paths where the page does so:\n- BR-F5-17 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md);\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nSay that `max-running`, `pilots` and the order by work after a ticket are Proposed in the specifications. No `.graphify/` change, and no container README (`src/hscaffold/model/README.md`). Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing. `docs/technical/configuration.md` lists `tickets.max-running`, `tickets.pilots` and `rules.efficiency.required-before-next-phase`.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "The start rule: area lock, checkout check, phase gate, conflicts and logged forced starts",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12",
      "K14",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/rule.py",
      "tests/module/ticket/start/rule/rule/conflict/test_conflict.py"
    ],
    "brief": "Wire `StartArea`, `StartCheckout` and `StartPhaseGate` into `StartRule`. Make `paths` public, add `conflicts` for the group's largest set, and log a forced start in the ticket's PROGRESS.md. The specification pages are:\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);\n- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);\n- docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md (UC-F7-06);\n- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nKeep every existing behaviour and reason text:\n- `_files` and `_unmerged` keep using the plan files;\n- the team condition uses `paths`;\n- a ticket sharing only mergeable files still starts in its worktree.\n\nWrite events with `TicketProgressFile` (`hscaffold.module.ticket.progress.progress`: `create()`, `add_event(text)`).\n\nThis task now owns `tests/module/ticket/start/rule/rule/conflict/test_conflict.py` too (plan change, TKT-11): change its assertions on `conflicts` to the list of pairs of the interface below; its cases stay. The tests are those of K06 (`tests/module/ticket/start/rule/rule/{area,checkout,phase,conflict,force}/`), plus the parity tests of K12 that `StartRule` decides (`tests/e2e/parity/start/test_rule.py`, `tests/e2e/parity/progress/test_efficiency.py`). Every existing test of `tests/module/ticket/start/` and `tests/module/ticket/group/` must still pass. If an existing test breaks only because the phase gate now holds a next-phase ticket, report that test in `blocked_by` and do not change it.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/start/rule/rule.py`, class `StartRule` (no base class):\n\n```python\nBEHIND_REASON: ClassVar[str] = \"The checkout lacks the merge of prerequisite {ticket}. Bring it up to date with hscaffold board prune --rebase-live.\"\nFORCED_EVENT: ClassVar[str] = \"Started with --force past: {reason}\"\n# PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON, UNMERGED_REASON, FILE_REASON, LIMIT_REASON and TICKETS_FOLDER are unchanged\n\ndef __init__(\n    self, root: Path, config: HarnessConfig,\n    limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None,\n    mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None,\n    assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None,\n    areas: Optional[StartArea] = None,          # StartArea(root) when None\n    checkout: Optional[StartCheckout] = None,   # StartCheckout(root, config.git.development_branch) when None\n    phase: Optional[StartPhaseGate] = None,     # StartPhaseGate(root, config.rules.requires_efficiency_report if config.rules else True) when None\n    logger: Optional[Logger] = None,\n) -> None\n# attributes: areas (StartArea), checkout (StartCheckout), phase (StartPhaseGate)\n\ndef paths(self, row: RoadmapTicketRow) -> List[str]\n    # public, replaces _paths: the sorted plan files and areas.paths(row), once each\n\ndef conflicts(self, rows: Sequence[RoadmapTicketRow]) -> List[Tuple[str, str]]\n    # one (earlier ID, later ID) pair, in the order of rows, for each two rows whose paths() share a pair\n    # (shared()) that is not mergeable on both sides (mergeable.is_mergeable); a row with no conflict is in no\n    # pair (no public method returns a dictionary)\n\ndef shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]  # unchanged\ndef unforceable(self, verdict: StartVerdict) -> List[str]                            # unchanged\n\ndef force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]\n    # as before; when the returned list is empty it also adds, through\n    # TicketProgressFile(root / \"docs/tickets\" / row.id).add_event (the file created first when missing),\n    # one event FORCED_EVENT.format(reason=reason) for each reason of the verdict\n\nasync def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict\n    # as before, plus:\n    # - paths(row) (plan files and areas) are locked against each kept holder's plan files and areas.held(holder):\n    #   FILE_REASON.format(file=<own path>, ticket=<holder>) for each blocking path\n    # - each prerequisite that is merged (done.merged()) and that checkout.missing(...) finds missing from the folder\n    #   the ticket would start in adds BEHIND_REASON.format(ticket=<prerequisite>). The folder is root for\n    #   StartPlace.CHECKOUT; for StartPlace.WORKTREE it is the ticket's existing worktree\n    #   (hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, row.id, development branch) path) when\n    #   it exists, else none is judged\n    # - await phase.reason(row, done) is added when not None, whether or not the plan is approved, as the assignee reason is\n```\n\nCollaborators:\n- `StartArea` (`hscaffold.module.ticket.start.rule.area.area`): `paths(row) -> List[str]`, `held(ticket_id) -> List[str]`.\n- `StartCheckout` (`hscaffold.module.ticket.start.rule.checkout.checkout`): `async merge_commit(ticket_id) -> Optional[str]`, `async missing(prerequisites, folder) -> List[str]`.\n- `StartPhaseGate` (`hscaffold.module.ticket.start.rule.phase.phase`):\n  - `REASON` = \"Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.\";\n  - `async reason(row, done) -> Optional[str]`.\n- `RulesConfig.requires_efficiency_report -> bool` (`hscaffold.model.core.config.rule.config`).",
    "done_when": "`uv run pytest tests/module/ticket/start -n 2` passes. `uv run pytest tests/e2e/parity/progress/test_efficiency.py -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/module/ticket/start/rule/rule.py`, class `StartRule` (no base class):\n\n```python\nBEHIND_REASON: ClassVar[str] = \"The checkout lacks the merge of prerequisite {ticket}. Bring it up to date with hscaffold board prune --rebase-live.\"\nFORCED_EVENT: ClassVar[str] = \"Started with --force past: {reason}\"\n# PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON, UNMERGED_REASON, FILE_REASON, LIMIT_REASON and TICKETS_FOLDER are unchanged\n\ndef __init__(\n    self, root: Path, config: HarnessConfig,\n    limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None,\n    mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None,\n    assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None,\n    areas: Optional[StartArea] = None,          # StartArea(root) when None\n    checkout: Optional[StartCheckout] = None,   # StartCheckout(root, config.git.development_branch) when None\n    phase: Optional[StartPhaseGate] = None,     # StartPhaseGate(root, config.rules.requires_efficiency_report if config.rules else True) when None\n    logger: Optional[Logger] = None,\n) -> None\n# attributes: areas (StartArea), checkout (StartCheckout), phase (StartPhaseGate)\n\ndef paths(self, row: RoadmapTicketRow) -> List[str]\n    # public, replaces _paths: the sorted plan files and areas.paths(row), once each\n\ndef conflicts(self, rows: Sequence[RoadmapTicketRow]) -> List[Tuple[str, str]]\n    # one (earlier ID, later ID) pair, in the order of rows, for each two rows whose paths() share a pair\n    # (shared()) that is not mergeable on both sides (mergeable.is_mergeable); a row with no conflict is in no\n    # pair (no public method returns a dictionary)\n\ndef shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]  # unchanged\ndef unforceable(self, verdict: StartVerdict) -> List[str]                            # unchanged\n\ndef force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]\n    # as before; when the returned list is empty it also adds, through\n    # TicketProgressFile(root / \"docs/tickets\" / row.id).add_event (the file created first when missing),\n    # one event FORCED_EVENT.format(reason=reason) for each reason of the verdict\n\nasync def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict\n    # as before, plus:\n    # - paths(row) (plan files and areas) are locked against each kept holder's plan files and areas.held(holder):\n    #   FILE_REASON.format(file=<own path>, ticket=<holder>) for each blocking path\n    # - each prerequisite that is merged (done.merged()) and that checkout.missing(...) finds missing from the folder\n    #   the ticket would start in adds BEHIND_REASON.format(ticket=<prerequisite>). The folder is root for\n    #   StartPlace.CHECKOUT; for StartPlace.WORKTREE it is the ticket's existing worktree\n    #   (hscaffold.module.ticket.group.checkout.checkout.TicketCheckout(root, row.id, development branch) path) when\n    #   it exists, else none is judged\n    # - await phase.reason(row, done) is added when not None, whether or not the plan is approved, as the assignee reason is\n```\n\nCollaborators:\n- `StartArea` (`hscaffold.module.ticket.start.rule.area.area`): `paths(row) -> List[str]`, `held(ticket_id) -> List[str]`.\n- `StartCheckout` (`hscaffold.module.ticket.start.rule.checkout.checkout`): `async merge_commit(ticket_id) -> Optional[str]`, `async missing(prerequisites, folder) -> List[str]`.\n- `StartPhaseGate` (`hscaffold.module.ticket.start.rule.phase.phase`):\n  - `REASON` = \"Phase {phase} is done, but its efficiency report is missing or not valid. Write it, then check it with hscaffold rule efficiency check --phase {phase}.\";\n  - `async reason(row, done) -> Optional[str]`.\n- `RulesConfig.requires_efficiency_report -> bool` (`hscaffold.model.core.config.rule.config`).",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "The group run: largest set, pilots, cap and --force",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K12",
      "K13",
      "K18",
      "K20",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/run/run.py",
      "src/hscaffold/module/ticket/group/run/factory/factory.py"
    ],
    "brief": "Make `TicketGroupRun` start the largest set its start rule allows together, the pilots of a new phase first and within the team's cap, and start held tickets with `force`. The specification pages are:\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08: `--force` never for a done ticket nor the assignee; `tickets.max-running`);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);\n- docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09);\n- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nAdd `force` and `pilots` to `TicketGroupRunFactory`.\n\nKeep these as they are:\n- the claim in `initialize`;\n- the finish and review gates;\n- the timeline;\n- \"never started twice\";\n- the printed lines.\n\nRead the roadmap rows through `group.roadmap.rows()`. The method is long: split it into private helpers, sync ones before async ones, each with its docstring and logs. Use `match`/`case` on `StartState` and `StartPlace`.\n\nThe tests are:\n- K10's (`tests/module/ticket/group/run/start/`, `tests/module/ticket/group/run/factory/test_factory.py`);\n- the parity tests of K12 in `tests/e2e/parity/start/test_rule.py`;\n- every existing test of `tests/module/ticket/group/run/`, `tests/command/ticket/` and `tests/e2e/parity/start/`, which must still pass.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/group/run/run.py`, class `TicketGroupRun(AsyncRunnable)`:\n\n```python\nPILOT_REASON: ClassVar[str] = \"The pilot tickets of the phase start first: {pilots}.\"\nCAP_REASON: ClassVar[str] = \"The team's cap of {cap} tickets at once is reached.\"\nFORCED_LINE: ClassVar[str] = \"{ticket}: forced past {count} reasons\"\n# POLL_INTERVAL_S, START_LINE, HELD_LINE, LEFT_OUT_LINE and STOPPED_LINE are unchanged\n\ndef __init__(\n    self, root: Path, refs: Sequence[str],\n    console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None,\n    limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None,\n    rule: Optional[StartRule] = None, host: Optional[GitHostAdapter] = None,\n    assignee: Optional[TicketAssignee] = None,\n    force: bool = False,\n    pilots: bool = True,\n    choice: Optional[TicketStartChoice] = None,   # hscaffold.module.ticket.group.choice.choice, a new one when None\n    pilot: Optional[TicketPilots] = None,         # hscaffold.module.ticket.group.pilot.pilot, TicketPilots(root) when None\n    logger: Optional[Logger] = None,\n) -> None\n# new attributes: force (bool), pilots (bool), choice (TicketStartChoice), pilot (TicketPilots),\n#                 forced (List[str], the tickets started past held reasons, in start order)\n# unchanged attributes: started, places, timeline, held, left_out, stopped, finished, exit_code\n```\n\nA pass of a group:\n1. Every pending ticket is judged against `set(self.runs)`. DONE and REVIEW are left out.\n2. A HELD ticket:\n   - with `force`, `rule.force(row, verdict)`; when it returns [], the ticket starts in `StartPlace.CHECKOUT` and goes to `forced`, and `FORCED_LINE` is printed;\n   - otherwise it is held with its reasons, and with the refusals when forced.\n3. Pilots are on when `self.pilots` and (`config.tickets is None` or `config.tickets.pilots`), and a reference is a phase `P<n>`. Then `pilot.pilots(group.members([\"P<n>\"]), <roadmap rows of earlier phases>, await rule.done.merged())`. When it is not empty, each ready ticket that is no pilot is held with `PILOT_REASON.format(pilots=\", \".join(pilots))`.\n4. The ready tickets are ordered by `choice.order(ids, <every roadmap row>)`.\n5. `choice.largest(order, rule.conflicts(<ready rows>), cap)` chooses the set. `cap` is `config.tickets.max_running - len(self.runs)` when `max_running` is set, else `None`.\n6. Each chosen ticket is judged again against `set(self.runs)` and started at its verdict's place.\n7. A ready ticket left out only by the cap is held with `CAP_REASON.format(cap=max_running)`. One left out by an overlap stays pending, unreported.\n\nOne ticket (`is_single`) takes no pilot and no cap. With `force`, its held reasons go through `rule.force`, and it runs when that returns []. A done ticket never runs by force.\n\nModule `src/hscaffold/module/ticket/group/run/factory/factory.py`:\n\n```python\nclass TicketGroupRunFactory(RunnableFactory[TicketGroupRun]):\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, force: bool = False, pilots: bool = True, logger: Optional[Logger] = None) -> None\n    def create(self) -> TicketGroupRun  # passes force and pilots by keyword\n```\n\nUsed from the start rule:\n- `StartRule.force`;\n- `StartRule.conflicts(rows) -> List[Tuple[str, str]]`;\n- `StartRule.FORCED_EVENT` = \"Started with --force past: {reason}\";\n- `StartRule.PREREQUISITE_REASON`.\n\nConfiguration: `HarnessConfig.tickets: Optional[TicketsConfig]`, whose fields are `max_running: Optional[int]` and `pilots: bool`.",
    "done_when": "`uv run pytest tests/module/ticket/group -n 2` passes. `uv run pytest tests/e2e/parity/start -n 2` passes (except the `--force` command test, which waits for K23). `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/group` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/module/ticket/group/run/run.py`, class `TicketGroupRun(AsyncRunnable)`:\n\n```python\nPILOT_REASON: ClassVar[str] = \"The pilot tickets of the phase start first: {pilots}.\"\nCAP_REASON: ClassVar[str] = \"The team's cap of {cap} tickets at once is reached.\"\nFORCED_LINE: ClassVar[str] = \"{ticket}: forced past {count} reasons\"\n# POLL_INTERVAL_S, START_LINE, HELD_LINE, LEFT_OUT_LINE and STOPPED_LINE are unchanged\n\ndef __init__(\n    self, root: Path, refs: Sequence[str],\n    console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None,\n    limit: Optional[LimitGate] = None, group: Optional[TicketGroup] = None,\n    rule: Optional[StartRule] = None, host: Optional[GitHostAdapter] = None,\n    assignee: Optional[TicketAssignee] = None,\n    force: bool = False,\n    pilots: bool = True,\n    choice: Optional[TicketStartChoice] = None,   # hscaffold.module.ticket.group.choice.choice, a new one when None\n    pilot: Optional[TicketPilots] = None,         # hscaffold.module.ticket.group.pilot.pilot, TicketPilots(root) when None\n    logger: Optional[Logger] = None,\n) -> None\n# new attributes: force (bool), pilots (bool), choice (TicketStartChoice), pilot (TicketPilots),\n#                 forced (List[str], the tickets started past held reasons, in start order)\n# unchanged attributes: started, places, timeline, held, left_out, stopped, finished, exit_code\n```\n\nA pass of a group:\n1. Every pending ticket is judged against `set(self.runs)`. DONE and REVIEW are left out.\n2. A HELD ticket:\n   - with `force`, `rule.force(row, verdict)`; when it returns [], the ticket starts in `StartPlace.CHECKOUT` and goes to `forced`, and `FORCED_LINE` is printed;\n   - otherwise it is held with its reasons, and with the refusals when forced.\n3. Pilots are on when `self.pilots` and (`config.tickets is None` or `config.tickets.pilots`), and a reference is a phase `P<n>`. Then `pilot.pilots(group.members([\"P<n>\"]), <roadmap rows of earlier phases>, await rule.done.merged())`. When it is not empty, each ready ticket that is no pilot is held with `PILOT_REASON.format(pilots=\", \".join(pilots))`.\n4. The ready tickets are ordered by `choice.order(ids, <every roadmap row>)`.\n5. `choice.largest(order, rule.conflicts(<ready rows>), cap)` chooses the set. `cap` is `config.tickets.max_running - len(self.runs)` when `max_running` is set, else `None`.\n6. Each chosen ticket is judged again against `set(self.runs)` and started at its verdict's place.\n7. A ready ticket left out only by the cap is held with `CAP_REASON.format(cap=max_running)`. One left out by an overlap stays pending, unreported.\n\nOne ticket (`is_single`) takes no pilot and no cap. With `force`, its held reasons go through `rule.force`, and it runs when that returns []. A done ticket never runs by force.\n\nModule `src/hscaffold/module/ticket/group/run/factory/factory.py`:\n\n```python\nclass TicketGroupRunFactory(RunnableFactory[TicketGroupRun]):\n    def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, limit: Optional[LimitGate] = None, force: bool = False, pilots: bool = True, logger: Optional[Logger] = None) -> None\n    def create(self) -> TicketGroupRun  # passes force and pilots by keyword\n```\n\nUsed from the start rule:\n- `StartRule.force`;\n- `StartRule.conflicts(rows) -> List[Tuple[str, str]]`;\n- `StartRule.FORCED_EVENT` = \"Started with --force past: {reason}\";\n- `StartRule.PREREQUISITE_REASON`.\n\nConfiguration: `HarnessConfig.tickets: Optional[TicketsConfig]`, whose fields are `max_running: Optional[int]` and `pilots: bool`.",
    "wave": 5
  },
  {
    "id": "K23",
    "title": "The --force and --no-pilots options of ticket run",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K12",
      "K22"
    ],
    "files": [
      "src/hscaffold/command/ticket/ticket.py"
    ],
    "brief": "Add `--force` and `--no-pilots` to `hscaffold ticket run`, as docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md (I-T01-01: `ticket` lists `run` ... with `--force`), docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md (BR-F5-08) and docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md (BR-F5-17, `--no-pilots`) state. The use case is docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md (UC-F5-09).\n\nThe command class holds no logic: no branch, loop, `try`, `with` or comprehension (docs/specs/03-technical/repository-layout.md, the `command-logic` convention). It passes both flags to `TicketGroupRunFactory`. Add both help constants to the class docstring's `Attributes:`, and document the new parameters under `Args:`.\n\nThe tests are:\n- K11's (`tests/command/ticket/run/test_option.py`);\n- `test_the_person_can_force_a_run_from_the_command_line` of `tests/e2e/parity/start/test_rule.py` (K12);\n- every existing test of `tests/command/ticket/`, which must still pass.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/command/ticket/ticket.py`, class `TicketCommand(LifecycleCommand)`:\n\n```python\nFORCE_HELP: ClassVar[str] = \"Start the held tickets on your word, the problems logged in their PROGRESS.md, never a done ticket or one you are not the verified assignee of.\"\nNO_PILOTS_HELP: ClassVar[str] = \"Start the largest set of tickets at once, with no pilot ticket first.\"\n\ndef run_ticket(\n    self,\n    ctx: typer.Context,\n    refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)],\n    force: Annotated[bool, typer.Option(\"--force\", help=TicketCommand.FORCE_HELP)] = False,\n    no_pilots: Annotated[bool, typer.Option(\"--no-pilots\", help=TicketCommand.NO_PILOTS_HELP)] = False,\n) -> None\n    # calls TicketGroupRunFactory(self._roots().project, refs, force=force, pilots=not no_pilots).create(),\n    # runs it with asyncio.run(run.execute()), and leaves with run.exit_code\n```\n\n`TicketGroupRunFactory` (`hscaffold.module.ticket.group.run.factory.factory`) is built as `(root, refs, console=None, adapter=None, limit=None, force: bool = False, pilots: bool = True, logger=None)`.",
    "done_when": "`uv run pytest tests/command/ticket tests/e2e/parity/start -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/command` passes. `uv run mypy src` passes.",
    "interface": "Module `src/hscaffold/command/ticket/ticket.py`, class `TicketCommand(LifecycleCommand)`:\n\n```python\nFORCE_HELP: ClassVar[str] = \"Start the held tickets on your word, the problems logged in their PROGRESS.md, never a done ticket or one you are not the verified assignee of.\"\nNO_PILOTS_HELP: ClassVar[str] = \"Start the largest set of tickets at once, with no pilot ticket first.\"\n\ndef run_ticket(\n    self,\n    ctx: typer.Context,\n    refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)],\n    force: Annotated[bool, typer.Option(\"--force\", help=TicketCommand.FORCE_HELP)] = False,\n    no_pilots: Annotated[bool, typer.Option(\"--no-pilots\", help=TicketCommand.NO_PILOTS_HELP)] = False,\n) -> None\n    # calls TicketGroupRunFactory(self._roots().project, refs, force=force, pilots=not no_pilots).create(),\n    # runs it with asyncio.run(run.execute()), and leaves with run.exit_code\n```\n\n`TicketGroupRunFactory` (`hscaffold.module.ticket.group.run.factory.factory`) is built as `(root, refs, console=None, adapter=None, limit=None, force: bool = False, pilots: bool = True, logger=None)`.",
    "wave": 6
  },
  {
    "id": "K24",
    "title": "README of the ticket module",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16",
      "K17",
      "K18",
      "K19",
      "K20",
      "K21",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/module/ticket/README.md` for what T9.57 adds, in the shape of the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md):\n- the area lock, with the root-file row (`start/rule/area/`, `StartArea`);\n- the check of a checkout behind a merged prerequisite (`start/rule/checkout/`, `StartCheckout`);\n- the start gate on a done phase's efficiency report (`start/rule/phase/`, `StartPhaseGate`);\n- `StartRule.paths` / `conflicts` and the forced start logged in PROGRESS.md;\n- issue references of a group (`TicketGroup.issue`);\n- the largest set (`group/choice/`, `TicketStartChoice`), the pilots (`group/pilot/`, `TicketPilots`) and the team's cap in `TicketGroupRun`;\n- `ticket run --force --no-pilots`.\n\nCover these in the prose of how it works, in the folder tree, and in the table of classes and methods. Update the Mermaid diagram of the start of a group: judge, pilots, largest set, start.\n\nLink the pages it describes, as repository-relative paths:\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- BR-F5-16 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md);\n- BR-F5-17 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md);\n- UC-F5-09 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nDo not draw or change any `.graphify/` graph. Do not touch a container README (`src/hscaffold/module/README.md`, `src/hscaffold/README.md`). Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K26",
    "title": "Turn the parity rows of TKT-16, TKT-20, TKT-30 and tickets-check to carried",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K18",
      "K19",
      "K22",
      "K23"
    ],
    "files": [
      "docs/technical/parity.md"
    ],
    "brief": "In `docs/technical/parity.md`, turn the checklist rows whose tests K12 unmarked from `failing` to `carried`, as the roadmap row of T9.57 and docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19) state, from D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). The rows are:\n- `TKT-16`: an area lock between the tickets of one checkout. Its engine column becomes `hscaffold.module.ticket.start.rule.area.area.StartArea`.\n- `TKT-20`: issue references in a group. Its engine column becomes `hscaffold.module.ticket.group.group.TicketGroup`.\n- `TKT-30`: a start gate on the report of a done phase. Its engine column becomes `hscaffold.module.ticket.start.rule.phase.phase.StartPhaseGate`.\n- `tickets-check`: --force on ticket run. Its engine column becomes `hscaffold.command.ticket.ticket.TicketCommand`.\n\nWrite them like the carried rows already in the table: the engine class's dotted path in the third column and `carried` in the state column. Remove their four lines from the list of failing reasons below the table. Leave every other row, including the `TKT-16`/`TKT-20` rows of other tests if any, as they are.\n\nThe behaviour is that of:\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- BR-F5-16 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md);\n- BR-F5-17 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md);\n- UC-F5-09 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).",
    "done_when": "`uv run pytest tests/e2e/parity -n 2` passes, the checklist and check tests included. The four rows read `carried` with their engine classes.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K27",
    "title": "Document the --force and --no-pilots options of ticket run in the user manual",
    "agent": "doc-writer",
    "depends_on": [
      "K23"
    ],
    "files": [
      "docs/manual/f05-tickets.md"
    ],
    "brief": "In `docs/manual/f05-tickets.md`, section `## Run a ticket`, bring the `$ hscaffold ticket run --help` console block up to date with the two options T9.57 adds to `hscaffold ticket run` in `src/hscaffold/command/ticket/ticket.py` (task K23). Replace the lines from `Options:` to the closing fence of that block with exactly what the command prints:\n\n```\nOptions:\n  --force      Start the held tickets on your word, the problems logged in\n               their PROGRESS.md, never a done ticket or one you are not the\n               verified assignee of.\n  --no-pilots  Start the largest set of tickets at once, with no pilot ticket\n               first.\n  --help       Show this message and exit.\n```\n\nCheck it against the real output of `uv run hscaffold ticket run --help` in the ticket's tree before writing it, and copy that output if it differs.\n\nIn the prose of the section, add one sentence for each option, saying what it does:\n- `--force`: BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- `--no-pilots`: BR-F5-17 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md).\n\nLink each rule as the page already links its use case. Change nothing else in the page.",
    "done_when": "`uv run pytest tests/layout/documentation/manual -n 2` passes, including help/test_coverage.py and run/test_run.py.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
