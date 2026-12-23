# 🎫 T6.09: Claim a ticket

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)
- [🗃️ E-F9-03](../../specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md)
- [🖥️ S-F9-02](../../specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md)
- [📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)
- [📝 UC-F9-06](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)
- [📏 BR-F9-07](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)
- [📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [the project-management tool interface](../../technical/interfaces/pm-tool.md#operations)
- [📜 D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [🏗️ GitLab issues and boards adapter](../../technical/adapters/gitlab-issues.md#how-the-board-and-the-items-map-to-gitlab)
- [🏗️ GitHub Projects adapter](../../technical/adapters/github-projects.md#notes)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T6.09 (claim a ticket) is planned as 22 tasks. The project-management adapters already have `assign`, `unassign` and `find_account`. The ticket adds the following:

- **The `assignee` read:** a concrete `ProjectToolAdapter.assignee` method.
- **A shared holder check:** an `ItemAssignee` base class, with one subclass in each of `github/assignee/`, `jira/assignee/` and `gitlab/assignee/`. The `assign` method of each of those three adapters delegates to it.
- **Claim models:** `ClaimRecord` (E-F9-03), `ClaimRegister` and `ClaimConflict`, with their enums, in `model/module/board/claim/`.
- **The claim module in `module/board/claim/`:**
  - errors and an untracked claims file;
  - the idle rule (BR-F9-07);
  - the verified claimant, never read from `git config` (D44);
  - item access through the adapter, with a read-back after each write;
  - the S-F9-02 conflict screen;
  - the `TicketClaim` flow: take, hand over, release, release idle.
- **The command:** `ClaimCommand` in `command/claim.py`, registered in `hscaffold.py`.

**Waves:**
- Wave 1: all ten test-writer tasks (K01-K10). K07 and K08 use the stand-in tool and the project of K06 only through the fixtures of K06's conftest files, named in their briefs, and import no test module of K06; K10 builds its own project and stand-in in `tests/command/claim/`. So every test task loads in wave 1.
- Then the implementers. The adapter tasks run in parallel after the base class (K12).
- Then three doc-writer tasks for the adapter READMEs and `pm-tool.md`, the board READMEs, and the command README.

The interface each test task and its implementer share is written out in full in both.

**Two things to know first:**
- **Wrong ticket?** The relayed message says "Change T5.09's plan", but the workflow asked me to plan T6.09. I planned T6.09 only and changed nothing for T5.09.
- **The ticket will wait.** It must update three READMEs that open tickets still hold: `src/hscaffold/command/README.md` (T3.11, T5.13, T7.11, T8.05), and `src/hscaffold/module/board/README.md` and `src/hscaffold/model/module/board/README.md` (T6.07). It cannot start until those are done.

## 🧐 Assumptions

- The default idle time of a claim is 7 days, recorded here as an assumption as the roadmap row asks: BR-F9-07 and `team.claim-idle-days` give it as Proposed and nobody has confirmed it.
- The roadmap row lists `src/hscaffold/command/claim.py`, while the use cases write `hscaffold ticket claim`, `handover` and `release` (Proposed); the roadmap row's path is followed and the command names stay Proposed.
- The roadmap row names the adapters of GitHub, Jira and GitLab only; the other project-management adapters and the files-only fallback in `TICKET.md` of UC-F9-03 are not built here.
- The roadmap row says that on a tool with no assignee "the lack is reported"; UC-F9-03 and REQ-T04-07 (Proposed) write the assignee in `TICKET.md` instead. The roadmap row is followed: the lack is reported.
- No design page of `docs/technical/` describes the claim; the adapter and interface pages above are the closest, and the use cases, entity and requirement carry the rules.
- The default idle time of a claim is 7 days, recorded here as an assumption as the roadmap row asks: BR-F9-07 and `team.claim-idle-days` give it as Proposed and nobody has confirmed it.
- The roadmap row lists `src/hscaffold/command/claim.py`, while the use cases write `hscaffold ticket claim`, `handover` and `release` (Proposed); the roadmap row's path is followed and the command names stay Proposed.
- The roadmap row names the adapters of GitHub, Jira and GitLab only; the other project-management adapters and the files-only fallback in `TICKET.md` of UC-F9-03 are not built here.
- The roadmap row says that on a tool with no assignee "the lack is reported"; UC-F9-03 and REQ-T04-07 (Proposed) write the assignee in `TICKET.md` instead. The roadmap row is followed: the lack is reported.
- No design page of `docs/technical/` describes the claim; the adapter and interface pages above are the closest, and the use cases, entity and requirement carry the rules.
- The relayed user message says 'Change T5.09's plan', but the workflow's task is to plan T6.09. I planned T6.09 only and changed nothing for T5.09. If T5.09's plan is what was meant, the coordinator has to start that separately (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K23](#k23), [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 8 of 11 |
| 2 | [K24](#k24), [K11](#k11), [K12](#k12) | 3 of 3 |
| 3 | [K25](#k25), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | 5 of 5 |
| 4 | [K17](#k17), [K20](#k20) | 2 of 2 |
| 5 | [K18](#k18) | 1 of 1 |
| 6 | [K19](#k19), [K21](#k21) | 2 of 2 |
| 7 | [K22](#k22) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K23](#k23) People merge: tests of the one People class | 🧪 test-writer | none | [K24](#k24) |
| 2 | [K24](#k24) People merge: one People class in people/people.py | 🐍 implementer | [K23](#k23) | [K25](#k25) |
| 3 | [K25](#k25) People merge: the READMEs of core/config and module/lifecycle | 📝 doc-writer | [K24](#k24) | none |
| 1 | [K01](#k01) Tests of the claim models and enums | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K02](#k02) Tests of the assignee read and of the ItemAssignee base | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K03](#k03) Tests of the GitHub Projects assignee | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K04](#k04) Tests of the Jira assignee | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K05](#k05) Tests of the GitLab issues assignee | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Tests of taking a claim, with the stand-in tool | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K07](#k07) Tests of hand-over, release and idle release | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K08](#k08) Tests of the claim errors, the claimant and the claim item | 🧪 test-writer | none | [K16](#k16), [K17](#k17) |
| 1 | [K09](#k09) Tests of the claims file, the idle rule and the claim conflict screen | 🧪 test-writer | none | [K16](#k16), [K17](#k17) |
| 1 | [K10](#k10) Tests of the hscaffold claim command | 🧪 test-writer | none | [K19](#k19) |
| 2 | [K11](#k11) Claim models and enums | 🐍 implementer | [K01](#k01) | [K16](#k16), [K17](#k17), [K18](#k18), [K21](#k21) |
| 2 | [K12](#k12) Assignee read on the adapter interface and the ItemAssignee base | 🐍 implementer | [K02](#k02) | [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17), [K20](#k20) |
| 3 | [K13](#k13) GitHub Projects assignee | 🐍 implementer | [K03](#k03), [K12](#k12) | [K20](#k20) |
| 3 | [K14](#k14) Jira assignee | 🐍 implementer | [K04](#k04), [K12](#k12) | [K20](#k20) |
| 3 | [K15](#k15) GitLab issues assignee | 🐍 implementer | [K05](#k05), [K12](#k12) | [K20](#k20) |
| 3 | [K16](#k16) Claim errors, claims file and idle rule | 🐍 implementer | [K08](#k08), [K09](#k09), [K11](#k11) | [K17](#k17), [K18](#k18), [K21](#k21) |
| 4 | [K17](#k17) Claimant, claim item and claim conflict screen | 🐍 implementer | [K08](#k08), [K09](#k09), [K11](#k11), [K12](#k12), [K16](#k16) | [K18](#k18), [K21](#k21) |
| 4 | [K20](#k20) READMEs of the project-management adapters and the interface page | 📝 doc-writer | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |
| 5 | [K18](#k18) TicketClaim flow: take, hand over, release, release idle | 🐍 implementer | [K06](#k06), [K07](#k07), [K11](#k11), [K16](#k16), [K17](#k17) | [K19](#k19), [K21](#k21) |
| 6 | [K19](#k19) hscaffold claim command | 🐍 implementer | [K10](#k10), [K18](#k18) | [K22](#k22) |
| 6 | [K21](#k21) READMEs of the board module and the board models | 📝 doc-writer | [K11](#k11), [K16](#k16), [K17](#k17), [K18](#k18) | none |
| 7 | [K22](#k22) README of the command layer | 📝 doc-writer | [K19](#k19) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K23["K23 · 🧪 test-writer<br/>People merge: tests of the one People class"]:::test_writer
    K01["K01 · 🧪 test-writer<br/>Tests of the claim models and enums"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the assignee read and of the ItemAssignee base"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the GitHub Projects assignee"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the Jira assignee"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the GitLab issues assignee"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of taking a claim, with the stand-in tool"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of hand-over, release and idle release"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the claim errors, the claimant and the claim item"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the claims file, the idle rule and the claim conflict screen"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the hscaffold claim command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K24["K24 · 🐍 implementer<br/>People merge: one People class in people/people.py"]:::implementer
    K11["K11 · 🐍 implementer<br/>Claim models and enums"]:::implementer
    K12["K12 · 🐍 implementer<br/>Assignee read on the adapter interface and the ItemAssignee base"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K25["K25 · 📝 doc-writer<br/>People merge: the READMEs of core/config and module/lifecycle"]:::doc_writer
    K13["K13 · 🐍 implementer<br/>GitHub Projects assignee"]:::implementer
    K14["K14 · 🐍 implementer<br/>Jira assignee"]:::implementer
    K15["K15 · 🐍 implementer<br/>GitLab issues assignee"]:::implementer
    K16["K16 · 🐍 implementer<br/>Claim errors, claims file and idle rule"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Claimant, claim item and claim conflict screen"]:::implementer
    K20["K20 · 📝 doc-writer<br/>READMEs of the project-management adapters and the interface page"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K18["K18 · 🐍 implementer<br/>TicketClaim flow: take, hand over, release, release idle"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K19["K19 · 🐍 implementer<br/>hscaffold claim command"]:::implementer
    K21["K21 · 📝 doc-writer<br/>READMEs of the board module and the board models"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K22["K22 · 📝 doc-writer<br/>README of the command layer"]:::doc_writer
  end
  K23 --> K24
  K24 --> K25
  K01 --> K11
  K02 --> K12
  K03 --> K13
  K12 --> K13
  K04 --> K14
  K12 --> K14
  K05 --> K15
  K12 --> K15
  K08 --> K16
  K09 --> K16
  K11 --> K16
  K08 --> K17
  K09 --> K17
  K11 --> K17
  K12 --> K17
  K16 --> K17
  K12 --> K20
  K13 --> K20
  K14 --> K20
  K15 --> K20
  K06 --> K18
  K07 --> K18
  K11 --> K18
  K16 --> K18
  K17 --> K18
  K10 --> K19
  K18 --> K19
  K11 --> K21
  K16 --> K21
  K17 --> K21
  K18 --> K21
  K19 --> K22
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k23"></a>K23: People merge: tests of the one People class

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/core/config/people/test_people.py`
- `tests/core/config/people/account/test_account.py`
- `tests/core/config/people/line/test_line.py`

**Done when:** tests/core/config/people/test_people.py holds every case of the two old test files, written against People, and fails only because hscaffold.core.config.people.people does not exist yet; the two old test files are deleted.

**Brief:**

The person asked for one class and one file per entity (AGENT.md, "One class and one file per entity"): the people of harness.yaml are one entity, so PeopleAccounts (src/hscaffold/core/config/people/account/account.py) and PeopleLine (src/hscaffold/core/config/people/line/line.py) become one class, People, in src/hscaffold/core/config/people/people.py.
Write tests/core/config/people/test_people.py, one TestPeople class, by moving every test of tests/core/config/people/account/test_account.py and tests/core/config/people/line/test_line.py into it, unchanged in what they check, written against People; then delete those two files (and their folders). Test names stay sentences; no mocks, no async test. The tests fail until the implementer task writes People.

Interface (the tests and the code meet on it): Module hscaffold.core.config.people.people, class People:
- __init__(self, path: Path, logger: Optional[Logger] = None): path is the harness.yaml the people come from; the logger is stored as self.logger = logger if logger else getLogger(__name__).
- find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleLine.find does today (the line, from 1, of the key or list item a location leads to, None for an empty location, a missing first step or a text with no YAML node).
- line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleAccounts.line_of does today: reads path as UTF-8, None with a WARNING when it cannot be read, then find.
- check(self, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]]) -> None: exactly what PeopleAccounts.check does today, the team and the host look-up now given as arguments; it raises SEPeopleAccountUnknown and SEPeopleAccountAutomation with the same messages, each naming the path and the line.
The folders account/ and line/ (their __init__.py included) are removed, and nothing imports hscaffold.core.config.people.account or hscaffold.core.config.people.line any more.

### <a id="k24"></a>K24: People merge: one People class in people/people.py

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K23](#k23) | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/people/people.py`
- `src/hscaffold/core/config/people/account/__init__.py`
- `src/hscaffold/core/config/people/account/account.py`
- `src/hscaffold/core/config/people/line/__init__.py`
- `src/hscaffold/core/config/people/line/line.py`
- `src/hscaffold/core/config/file.py`
- `src/hscaffold/module/lifecycle/doctor/team/team.py`

**Done when:** uv run pytest tests/core/config tests/module/lifecycle/doctor tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/command/test_whoami.py -n 2 and uv run pytest tests/convention -n 2 pass; grep finds no PeopleAccounts, PeopleLine, people.account or people.line in src/ or tests/.

**Brief:**

The person asked for one class and one file per entity (AGENT.md, "One class and one file per entity"): the people of harness.yaml are one entity, so PeopleAccounts (src/hscaffold/core/config/people/account/account.py) and PeopleLine (src/hscaffold/core/config/people/line/line.py) become one class, People, in src/hscaffold/core/config/people/people.py.
Write People in src/hscaffold/core/config/people/people.py from the code of the two classes, with no change of behaviour, then delete account/ and line/ with their __init__.py. Update the callers: src/hscaffold/core/config/file.py (PeopleLine().find(text, location) becomes People(path).find(text, location)) and src/hscaffold/module/lifecycle/doctor/team/team.py (self.accounts = PeopleAccounts(...) becomes self.people = People(path), and its line_of call and the Attributes: of its docstring follow). Follow AGENT.md: Google docstrings with every Args:, Returns: and Raises:, the two banners, lazy logs, ERROR before each raise, no value of the file or token logged. The tests of K23 are in tests/core/config/people/test_people.py; tests/module/lifecycle/doctor/team/ and tests/core/config/ must still pass.

Interface (the tests and the code meet on it): Module hscaffold.core.config.people.people, class People:
- __init__(self, path: Path, logger: Optional[Logger] = None): path is the harness.yaml the people come from; the logger is stored as self.logger = logger if logger else getLogger(__name__).
- find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleLine.find does today (the line, from 1, of the key or list item a location leads to, None for an empty location, a missing first step or a text with no YAML node).
- line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleAccounts.line_of does today: reads path as UTF-8, None with a WARNING when it cannot be read, then find.
- check(self, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]]) -> None: exactly what PeopleAccounts.check does today, the team and the host look-up now given as arguments; it raises SEPeopleAccountUnknown and SEPeopleAccountAutomation with the same messages, each naming the path and the line.
The folders account/ and line/ (their __init__.py included) are removed, and nothing imports hscaffold.core.config.people.account or hscaffold.core.config.people.line any more.

### <a id="k25"></a>K25: People merge: the READMEs of core/config and module/lifecycle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K24](#k24) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/README.md`
- `src/hscaffold/module/lifecycle/README.md`

**Done when:** Both READMEs name only People and people/people.py for the people of the team, every link works, and python3 .claude/scripts/docs/readmes.py check prints nothing about them.

**Brief:**

Update the READMEs of the two folders the People merge (K24) changes, in the shape of the root README (TKT-29), drawing no graph:
- src/hscaffold/core/config/README.md, section "The people of the team": the people/ folder now holds one class, People, in people/people.py, which finds the line of a location of harness.yaml (find, line_of) and checks the git account of each active person (check); the bullets of line/ and account/ go, and every link works.
- src/hscaffold/module/lifecycle/README.md: wherever it names PeopleAccounts, PeopleLine or their files, it names People and people/people.py instead.
Write plain British English, no em dash. python3 .claude/scripts/docs/readmes.py check prints nothing about these two files.

### <a id="k01"></a>K01: Tests of the claim models and enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/claim/test_enums.py`
- `tests/model/module/board/claim/record/test_record.py`
- `tests/model/module/board/claim/register/test_register.py`
- `tests/model/module/board/claim/conflict/test_conflict.py`

**Done when:** `uv run pytest tests/model/module/board/claim -n 2` loads (collection succeeds) and fails only because the hscaffold.model.module.board.claim modules do not exist yet. `uv run ruff check tests/model/module/board/claim` passes.

**Brief:**

Write the tests of the claim models before they exist, against the interface below. Specifications: E-F9-03 Claim (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md) for the fields and their rules; S-F9-02 Claim conflict (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md) for the fields of the conflict screen; BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md) for idle days, where 0 means never; D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) for the `verified` values, which are never `git config`. Repository layout: docs/specs/03-technical/repository-layout.md. Follow AGENT.md, Tests and Pydantic models:
- one `Test<Model>` class per file, each with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip` (a dump by alias, kebab-case keys, then a validate);
- one `TestEnums` class in `test_enums.py`;
- assert the exact `SE...` exception;
- add tests for a naive datetime being refused, a `last_activity_at` before `claimed_at`, a ticket twice in a register, and `of`, `with_claim` and `without` (with_claim gives a new register sorted by ticket).
Model the tests on tests/model/module/board/record/ if it exists. No mocks, no `__init__.py`, no async tests.

Interface (the tests and the code meet on it): Module hscaffold.model.module.board.claim.enums (one enums.py, enums sorted by name, each with @unique):
- class ClaimReleaseReason(StrEnum): DONE = "done", HANDED_OVER = "handed-over", IDLE = "idle", MANUAL = "manual".
- class ClaimVerification(StrEnum): HOST_CREDENTIAL = "host-credential", STATED = "stated".

Module hscaffold.model.module.board.claim.record.record:
- class ClaimRecord(BaseModel): one claim of one ticket by one person (E-F9-03). model_config: extra="forbid", frozen=True, populate_by_name=True, and kebab-case aliases for dumps and loads (claimed-at, last-activity-at, handed-over-from, release-reason).
  - ticket: str. A roadmap ticket id matching ^T\d+\.\d+$, stripped. Anything else raises SEClaimRecordInvalidTicket.
  - person: str. A non-empty person id, stripped. Anything else raises SEClaimRecordInvalidPerson.
  - verified: ClaimVerification, or its string value. Anything else raises SEClaimRecordInvalidVerified.
  - claimed_at: datetime. Timezone-aware, either a datetime or an ISO 8601 string with an offset, normalised to UTC. A naive value, a bool or another type raises SEClaimRecordInvalidClaimedAt.
  - last_activity_at: datetime. Same rule, raising SEClaimRecordInvalidLastActivityAt.
  - handed_over_from: Optional[str] = None. A non-empty person id or None. Anything else raises SEClaimRecordInvalidHandedOverFrom.
  - release_reason: Optional[ClaimReleaseReason] = None. Anything else raises SEClaimRecordInvalidReleaseReason.
  - @model_validator(mode="after"): last_activity_at before claimed_at raises SEClaimRecordActivityBeforeClaim.
- Package hscaffold.model.module.board.claim.record.exception re-exports, in a sorted __all__, everything in claim_record_exceptions.py: SEInvalidClaimRecordException(SEInvalidModelException) first, then its subclasses SEClaimRecordActivityBeforeClaim, SEClaimRecordInvalidClaimedAt, SEClaimRecordInvalidHandedOverFrom, SEClaimRecordInvalidLastActivityAt, SEClaimRecordInvalidPerson, SEClaimRecordInvalidReleaseReason, SEClaimRecordInvalidTicket and SEClaimRecordInvalidVerified. Each is raised as SEX(f"Invalid &lt;field>: {value!r}.", "Must be ..."), the way hscaffold.model.extension.adapter.pm.board.item.item raises its errors.

Module hscaffold.model.module.board.claim.register.register:
- class ClaimRegister(BaseModel): the claims of one clone. model_config: extra="forbid", frozen=True.
  - claims: List[ClaimRecord] = []. Each entry is a ClaimRecord or its mapping. None becomes []. A non-list or a bad entry raises SEClaimRegisterInvalidClaims. One ticket twice raises SEClaimRegisterDuplicateTicket, from a model_validator(mode="after").
  - def of(self, ticket: str) -> Optional[ClaimRecord]: the record of the ticket, or None.
  - def with_claim(self, record: ClaimRecord) -> ClaimRegister: a new register, with the record of the same ticket replaced or the record added, sorted by ticket.
  - def without(self, ticket: str) -> ClaimRegister: a new register without that ticket's record. It is unchanged when the ticket is absent.
- Package hscaffold.model.module.board.claim.register.exception (claim_register_exceptions.py): SEInvalidClaimRegisterException(SEInvalidModelException), SEClaimRegisterDuplicateTicket, SEClaimRegisterInvalidClaims.

Module hscaffold.model.module.board.claim.conflict.conflict:
- class ClaimConflict(BaseModel): what the claim conflict screen S-F9-02 shows. model_config: extra="forbid", frozen=True.
  - ticket: str, the roadmap ticket id; otherwise SEClaimConflictInvalidTicket.
  - title: str, non-empty and stripped; otherwise SEClaimConflictInvalidTitle.
  - holder_id: Optional[str] = None. The person id, or None when the holder is in no person of team.people.
  - holder_name: str, non-empty: the person's name, or the tool account's display name. Otherwise SEClaimConflictInvalidHolderName.
  - holder_account: str, the non-empty tool account id; otherwise SEClaimConflictInvalidHolderAccount.
  - since: Optional[datetime] = None, timezone-aware.
  - state: Optional[str] = None. None prints `unknown`.
  - pull_request: Optional[str] = None.
  - last_activity_at: Optional[datetime] = None, timezone-aware.
  - idle_days: int, an int >= 0 and not a bool, where 0 means never released. Otherwise SEClaimConflictInvalidIdleDays.
  - can_take_over: bool = False.
  - ready: List[str] = [], the ticket ids to suggest.
- Package hscaffold.model.module.board.claim.conflict.exception (claim_conflict_exceptions.py): SEInvalidClaimConflictException(SEInvalidModelException), SEClaimConflictInvalidHolderAccount, SEClaimConflictInvalidHolderName, SEClaimConflictInvalidIdleDays, SEClaimConflictInvalidTicket, SEClaimConflictInvalidTitle.

SEInvalidModelException comes from hscaffold.core.exception.base_exceptions. The models import only hscaffold.model and hscaffold.core.exception, and never log.

### <a id="k02"></a>K02: Tests of the assignee read and of the ItemAssignee base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/pm/assignee/test_assignee.py`
- `tests/extension/adapter/pm/assignee/stand_in_assignee.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/assignee/test_assignee.py -n 2` loads and fails only on the missing hscaffold.extension.adapter.pm.assignee module and ProjectToolAdapter.assignee. `uv run ruff check tests/extension/adapter/pm/assignee` passes.

**Brief:**

Write the tests of the shared assignee logic of the project-management adapters, against the interface below. Specifications:
- REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): criteria 2 and 4 (an assignee read, and a second claim refused with the claimant named);
- BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md);
- the interface page docs/technical/interfaces/pm-tool.md#operations.

In stand_in_assignee.py, write StandInAssignee(ItemAssignee), whose holder reads {"holder": {"id", "name"}} from a dict. In test_assignee.py, write one TestItemAssignee class that covers:
- `check` with a free item, with the same account, and with another account. The last one raises SEProjectToolClaimedError, whose message names the display name and the id, with adapter_id and operation set.
- ProjectToolAdapter.assignee, through the existing stub of tests/extension/adapter/pm/stub_pm_tool.py (read it; do not change it). It returns the item's assignee, None for no assignee, and the Degradation that read_item returns.

No mocks, no async tests, no `__init__.py`.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.pm.tool, class ProjectToolAdapter(ABC) (it exists already). Add one concrete public method, and leave OPERATIONS and CONTRACT unchanged:
- def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: reads the item with self.read_item(tool_id). It returns the Degradation that read_item returns, or else BoardItem.assignee (None when the item has no assignee). It raises what read_item raises (subclasses of SEProjectToolError) and logs at DEBUG.

New module hscaffold.extension.adapter.pm.assignee, class ItemAssignee(ABC): the assignee logic each adapter shares.
- ADAPTER_ID: ClassVar[str]: each subclass sets it to its adapter's ID.
- def __init__(self, logger: Optional[Logger] = None) -> None
- @abstractmethod def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the account that holds one raw issue of the tool, or None when it has no assignee.
- def check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool: True when holder is not None and holder.id == account.id (the account holds it already); False when holder is None (free). When another account holds the item it logs at ERROR, then raises SEProjectToolClaimedError(self.ADAPTER_ID, operation, f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder to hand it over or release it.").

Imports: ToolAccount from hscaffold.model.extension.adapter.pm.tool.account.account, with the fields id, display_name and handle; Degradation from hscaffold.model.extension.adapter.pm.degradation.degradation; BoardItem from hscaffold.model.extension.adapter.pm.board.item.item; SEProjectToolClaimedError from hscaffold.model.extension.adapter.pm.exception, whose constructor is (adapter_id: str, operation: str, cause: str, action: str); JsonValue from pydantic.

### <a id="k03"></a>K03: Tests of the GitHub Projects assignee

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/pm/assignee/test_github.py`
- `tests/contract/pm/github/recording/handler.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/assignee/test_github.py -n 2` loads and fails only on the missing hscaffold.extension.adapter.pm.github.assignee module or the missing assignee method. `uv run pytest tests/contract/pm/github -n 2` still passes. `uv run ruff check` passes on both files.

**Brief:**

Write one TestGitHubAssignee class that tests the assignee of the GitHub Projects adapter against the stand-in of tests/contract/pm/github/. Read its conftest.py, recording/api.py and recording/handler.py, and build the adapter the way those tests do. Change recording/handler.py only if the stand-in cannot answer the AddAssignees and RemoveAssignees mutations, or an issue node's assignees. Cover:
- GitHubAssignee.holder on raw issue nodes: none, one, several;
- assign on a free issue, which names the account;
- assign by the holder again, which changes nothing;
- assign while another account holds the issue: SEProjectToolClaimedError, the item unchanged;
- assignee returning the account and None;
- unassign;
- find_account with an unknown login, which gives None;
- move_item, update_item and close_item leaving the assignee as it is.

Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), criteria 1 to 6; UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md); BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md); docs/technical/adapters/github-projects.md#notes. No token or email appears in a message. No mocks, no async tests.

Interface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with
- ADAPTER_ID: ClassVar[str];
- __init__(self, logger: Optional[Logger] = None) -> None;
- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];
- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder to hand it over or release it.").

ProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.

New module hscaffold.extension.adapter.pm.github.assignee.assignee, class GitHubAssignee(ItemAssignee):
- ADAPTER_ID: ClassVar[str]: the same value as GitHubProjectAdapter.ID.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first node of issue["assignees"]["nodes"], read the way GitHubProjectAdapter reads an account today (ToolAccount id = the node id, display_name = the name or else the login). None when there is no node.

Module hscaffold.extension.adapter.pm.github.github, class GitHubProjectAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):
- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitHubAssignee.holder and check. It returns the item unchanged when the account holds it, and raises SEProjectToolClaimedError when another account holds it.
- unassign(self, tool_id: str) -> Optional[Degradation]: removes every assignee and returns None.
- find_account(self, handle: str) -> Optional[ToolAccount]: None for an unknown login.
- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.
- move_item, update_item, close_item and link never change the assignee.

### <a id="k04"></a>K04: Tests of the Jira assignee

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/pm/assignee/test_jira.py`
- `tests/contract/pm/jira/api/handler.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/assignee/test_jira.py -n 2` loads and fails only on the missing hscaffold.extension.adapter.pm.jira.assignee module or the missing assignee method. `uv run pytest tests/contract/pm/jira -n 2` still passes. `uv run ruff check` passes on both files.

**Brief:**

Write one TestJiraAssignee class that tests the assignee of the Jira adapter against the stand-in of tests/contract/pm/jira/. Read its conftest.py, api/server.py and api/handler.py, and build the adapter the way those tests do. Change api/handler.py only if the stand-in cannot answer PUT /issue/&lt;key>/assignee, an issue's fields.assignee, or /user/search. Cover:
- JiraAssignee.holder on raw issues: no assignee, and one;
- assign on a free issue;
- assign by the holder again, which makes no write;
- assign while another account holds the issue: SEProjectToolClaimedError, the issue unchanged;
- assignee returning the account and None;
- unassign;
- find_account with no matching account, which gives None;
- move_item and close_item leaving the assignee as it is.

Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), criteria 1 to 6; UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md); BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md); docs/technical/interfaces/pm-tool.md#operations. No token or email appears in a message. No mocks, no async tests.

Interface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with
- ADAPTER_ID: ClassVar[str];
- __init__(self, logger: Optional[Logger] = None) -> None;
- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];
- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder to hand it over or release it.").

ProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.

New module hscaffold.extension.adapter.pm.jira.assignee.assignee, class JiraAssignee(ItemAssignee):
- ADAPTER_ID: ClassVar[str]: the same value as JiraAdapter.ID.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: issue["fields"]["assignee"], read the way JiraReader reads an account today (id = accountId, display_name = displayName). None when it is null or absent.

Module hscaffold.extension.adapter.pm.jira.jira, class JiraAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):
- assign(self, tool_id: str, account: ToolAccount) -> BoardItem: uses JiraAssignee.holder and check. It makes no write when the account holds the issue, and raises SEProjectToolClaimedError when another account holds it.
- unassign(self, tool_id: str) -> None.
- find_account(self, handle: str) -> Optional[ToolAccount].
- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.
- move_item and close_item never change the assignee.

### <a id="k05"></a>K05: Tests of the GitLab issues assignee

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/pm/assignee/test_gitlab.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/assignee/test_gitlab.py -n 2` loads and fails only on the missing hscaffold.extension.adapter.pm.gitlab.assignee module or the missing assignee method. `uv run ruff check tests/extension/adapter/pm/assignee/test_gitlab.py` passes.

**Brief:**

Write one TestGitLabAssignee class that tests the assignee of the GitLab issues adapter against the stand-in GitLabStandIn of tests/contract/pm/gitlab/fake/server.py. Build it the way tests/extension/adapter/pm/gitlab/conftest.py and tests/contract/pm/gitlab/item/test_assignee.py do, but write your own fixtures as methods of the test class (do not change those files). Cover:
- GitLabAssignee.holder on raw issues: assignees empty, one assignee, the legacy `assignee` field;
- assign on a free issue;
- assign by the holder again, which changes nothing;
- assign while another account holds the issue: SEProjectToolClaimedError, the issue unchanged;
- assignee returning the account and None;
- unassign;
- find_account with an unknown username, which gives None;
- move_item and close_item leaving the assignee as it is.

Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), criteria 1 to 6; UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md); BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md); docs/technical/adapters/gitlab-issues.md#how-the-board-and-the-items-map-to-gitlab. No mocks, no async tests.

Interface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with
- ADAPTER_ID: ClassVar[str];
- __init__(self, logger: Optional[Logger] = None) -> None;
- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];
- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder to hand it over or release it.").

ProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.

New module hscaffold.extension.adapter.pm.gitlab.assignee.assignee, class GitLabAssignee(ItemAssignee):
- ADAPTER_ID: ClassVar[str]: the same value as GitLabIssueAdapter.ID.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first entry of issue["assignees"], or else issue["assignee"], read the way GitLabIssueReader.account_of reads a user today. None when there is none.

Module hscaffold.extension.adapter.pm.gitlab.gitlab, class GitLabIssueAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):
- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitLabAssignee.holder and check.
- unassign(self, tool_id: str) -> Optional[Degradation].
- find_account(self, handle: str) -> Optional[ToolAccount].
- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.
- No write other than assign and unassign changes the assignee.

### <a id="k06"></a>K06: Tests of taking a claim, with the stand-in tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/board/claim/stand_in_tool.py`
- `tests/module/board/claim/conftest.py`
- `tests/module/board/claim/claim/conftest.py`
- `tests/module/board/claim/claim/helpers.py`
- `tests/module/board/claim/claim/test_take.py`

**Done when:** `uv run pytest tests/module/board/claim/claim/test_take.py -n 2` loads and fails only on the missing hscaffold.module.board.claim modules. `uv run ruff check tests/module/board/claim` passes.

**Brief:**

TicketClaim is K18's: it lives in src/hscaffold/module/board/claim/claim.py, already integrated. Import it as `from hscaffold.module.board.claim.claim import TicketClaim`, and never add a folder src/hscaffold/module/board/claim/claim/ nor a second TicketClaim. Change only tests/module/board/claim/stand_in_tool.py: race_with sets self.racing, and assign does `self.raced, self.racing = self.racing, None`, so that the race applies to the read-back of the next assign only. The other files of this task are already integrated: leave them as they are unless a test of yours fails on them.

Write the stand-in tool, the fixtures the other claim tests share, and the tests of TicketClaim.take.

Two other test tasks of the same wave (K07 in tests/module/board/claim/claim/, K08 in tests/module/board/claim/item/) use your stand-in and your project only through the fixtures below, requested by name: they import no test module of yours. So write the stand-in and the fixtures exactly as pinned here.

stand_in_tool.py holds one class, StandInTool(ProjectToolAdapter): an in-memory tool. Read tests/extension/adapter/pm/stub_pm_tool.py for the abstract methods. Its public surface:
- def add_item(self, item: BoardItem) -> None: stores an item by its tool_id.
- def add_account(self, account: ToolAccount) -> None: stores an account by its handle, for find_account.
- no_assignee: bool = False. When True, assign, unassign and assignee return a Degradation (a tool with no assignee); read_item still answers.
- def race_with(self, account: ToolAccount) -> None: the next assignee read returns that account (a race on the read-back).
- def fail_with(self, error: SEProjectToolError) -> None: the next read_item, assign or unassign raises that error.
- calls: List[str]: one entry per write, `assign <tool_id> <account id>` or `unassign <tool_id>`.
- assign raises SEProjectToolClaimedError when another account holds the item, as the real adapters do, and changes nothing when the same account holds it. read_item of an unknown tool id raises SEProjectToolError.

tests/module/board/claim/conftest.py holds one fixture:
- stand_in_tool() -> StandInTool: a fresh, empty stand-in.

tests/module/board/claim/claim/conftest.py holds these fixtures (helpers.py holds what they share):
- project(tmp_path) -> Path: a project folder with a .git folder, a harness.yaml with modules.board true, a team section (people ana and ben, active, role developer; lea, active, role lead; old, inactive; roles developer with take-over false and lead with take-over true) and the project-management section, and a tracked .hscaffold/board.json (read hscaffold.module.board.board.file.file.BoardFile) mapping T9.97, T9.98 and T9.99 to the tool ids item-97, item-98 and item-99.
- tool(stand_in_tool) -> StandInTool: the stand-in holding item-97 (closed), item-98 and item-99 (open, no assignee), and one ToolAccount per active person, whose handle is that person's pm_account.
- now() -> datetime: the fixed clock, 2026-12-01T09:00:00+00:00.
- claim_as(project, tool, now, tmp_path) -> Callable[..., TicketClaim]: claim_as(person_id: Optional[str], at: Optional[datetime] = None, idle_days: Optional[int] = None) builds TicketClaim(root=project, home=&lt;a home folder of that person under tmp_path>, lookup=&lt;an AdapterLookup that hands back tool and a plain git host>, clock=&lt;returns at, or else now>, idle_days=idle_days). The person is stated through PersonalSettingsFile(home=...).record_me(person_id), never through git config; None states nobody.

One TestTake class covers:
1. a ticket with no claimant: the item names the person, exit 0, a ClaimRecord with verified=stated is written to the claims file, and the output says `T.. claimed by ana` and gives the next command;
2. a ticket held by ana claimed by ben: exit non-zero, the conflict screen names ana, the item is unchanged, nothing is written;
3. ana again: no write, exit 0;
4. a group of tickets: the free ones are claimed, the held ones are reported, exit non-zero when any is left;
5. a tool with no assignee: SEClaimNoAssignee, nothing written;
6. no verified account and nothing stated: SEClaimAccountUnverified, nothing written, and git config is never read (assert no `git config` process: run with a PATH holding no git, or a GIT_CONFIG_GLOBAL pointing at a file that would name another person);
7. a person not in the team: SEClaimPersonUnknown;
8. a closed item: SEClaimTicketDone;
9. an unknown ticket: SEClaimItemMissing;
10. take_over=True by the lead: the item names the lead, and the record keeps handed_over_from;
11. take_over=True by a non-lead: SEClaimTakeOverRefused;
12. a holder idle past the idle days: released, then claimed;
13. a race on the read-back: SEClaimRaced.

Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md). Tests are the same on Windows, macOS and Linux: use pathlib, and no shell. No mocks (unittest.mock is not used), no async tests, no `__init__.py`.

Interface (the tests and the code meet on it): Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.
- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).
- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.
- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:
  - no holder: ClaimItem.assign, then a ClaimRecord is written;
  - the person holds it already: no write;
  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;
  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;
  - otherwise ClaimConflictScreen.show, and the ticket is left.
  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.
- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.
- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.
- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.
- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).
- Never reads git config. Never prints or logs an email or a token.

Support classes used, in hscaffold.module.board.claim:
- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.
- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.
- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.
- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.
- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.

Models: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.

### <a id="k07"></a>K07: Tests of hand-over, release and idle release

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/board/claim/claim/test_hand_over.py`
- `tests/module/board/claim/claim/test_release.py`
- `tests/module/board/claim/claim/test_release_idle.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/board/claim/claim/test_hand_over.py tests/module/board/claim/claim/test_release.py tests/module/board/claim/claim/test_release_idle.py` fails only on the missing hscaffold.module.board.claim modules, and none of the three files imports a module of tests.module.board.claim. `uv run ruff check` passes on the three files.

**Brief:**

Write one test class per file. K06 writes, in the same wave, the stand-in tool and the fixtures of tests/module/board/claim/claim/conftest.py: use them only by requesting the fixtures by name, and import nothing from tests.module.board.claim (that test module is not in your worktree yet, and importing it would break the collection). Import the hscaffold modules of the interface below directly (for example ClaimFile to read the claims file). The fixtures, as K06 writes them:
- project -> Path: a project with a .git folder, a harness.yaml whose team has ana and ben (active, role developer), lea (active, role lead, whose role has take-over true) and old (inactive), and a .hscaffold/board.json mapping T9.97, T9.98 and T9.99 to item-97 (closed), item-98 and item-99 (open, no assignee).
- tool -> StandInTool: the in-memory tool, a ProjectToolAdapter holding those items and one account per active person. Besides the adapter's methods it has add_item(item), add_account(account), no_assignee (bool), race_with(account), fail_with(error) and calls (List[str], one `assign <tool_id> <account id>` or `unassign <tool_id>` per write).
- now -> datetime: the fixed clock, 2026-12-01T09:00:00+00:00.
- claim_as -> Callable[..., TicketClaim]: claim_as(person_id: Optional[str], at: Optional[datetime] = None, idle_days: Optional[int] = None) gives a TicketClaim of that stated person on project and tool, with the clock at `at` (or else now).

TestHandOver:
- ana hands over to ben: the item names ben, and the record keeps handed_over_from ana;
- a hand-over by someone who is not the holder: SEClaimNotHolder, and the item is unchanged;
- a receiver who is unknown or inactive: SEClaimPersonUnknown, nothing changed;
- a hand-over to oneself: nothing written, exit 0.

TestRelease:
- the holder releases: the item has no assignee and the record is dropped;
- a non-holder without take-over: SEClaimNotHolder;
- a lead with take-over releases;
- an item with no assignee: exit 0.

TestReleaseIdle, with a fixed clock:
- a claim idle past idle_days: released, with a line naming the person;
- activity within the time (a recent PROGRESS.md under docs/tickets/&lt;ID>/): kept;
- idle_days 0: never released;
- an item In review, or with a pull request: never released;
- the released claimant claims it again.

Specifications: UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md). The same on the three systems. No mocks, no async tests.

Interface (the tests and the code meet on it): Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.
- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).
- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.
- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:
  - no holder: ClaimItem.assign, then a ClaimRecord is written;
  - the person holds it already: no write;
  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;
  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;
  - otherwise ClaimConflictScreen.show, and the ticket is left.
  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.
- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.
- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.
- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.
- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).
- Never reads git config. Never prints or logs an email or a token.

Support classes used, in hscaffold.module.board.claim:
- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.
- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.
- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.
- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.
- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.

Models: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.

### <a id="k08"></a>K08: Tests of the claim errors, the claimant and the claim item

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/board/claim/exception/test_claim_errors.py`
- `tests/module/board/claim/person/test_person.py`
- `tests/module/board/claim/item/test_item.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/board/claim/exception tests/module/board/claim/person tests/module/board/claim/item` fails only on the missing hscaffold.module.board.claim modules, and none of the three files imports a module of tests.module.board.claim. `uv run ruff check` passes on those folders.

**Brief:**

Write one class per file.

TestClaimErrors: every error subclasses SEClaimError, which subclasses SEBoardError, with EXIT_CODE ExitCode.FAILURE, and the package's __all__ is sorted and complete.

TestClaimant, with a TeamConfig built in the test and a real Identity on a plain git host with a stated person (PersonalSettingsFile in tmp_path):
- verified gives the person and STATED;
- a host account that resolves gives HOST_CREDENTIAL (use the plain adapter or the git host stand-ins the lifecycle tests use; read tests/module/lifecycle/);
- nothing stated: SEClaimAccountUnverified, whose action names `hscaffold whoami --set`;
- an inactive or unknown person: SEClaimPersonUnknown;
- receiver of an inactive id: SEClaimPersonUnknown, listing the active ids;
- can_take_over is True only for a role with take_over.

TestClaimItem uses a BoardFile in tmp_path and the in-memory tool that K06 writes in the same wave. Request it only through the fixture `stand_in_tool` of tests/module/board/claim/conftest.py (K06's), and import nothing from tests.module.board.claim: that test module is not in your worktree yet, and importing it would break the collection. The fixture gives a fresh, empty StandInTool, a ProjectToolAdapter whose surface beyond the adapter's methods is:
- add_item(item: BoardItem) -> None and add_account(account: ToolAccount) -> None (find_account looks an account up by its handle);
- no_assignee: bool = False, which makes assign, unassign and assignee return a Degradation;
- race_with(account: ToolAccount) -> None: the next assignee read returns that account;
- fail_with(error: SEProjectToolError) -> None: the next read_item, assign or unassign raises it;
- calls: List[str], one `assign <tool_id> <account id>` or `unassign <tool_id>` per write;
- assign raises SEProjectToolClaimedError when another account holds the item.
Cover:
- read finds the tool id from board.json and reads through the tool;
- no record or no tool id: SEClaimItemMissing;
- a Degradation: SEClaimNoAssignee;
- an SEProjectToolError: SEClaimToolUnreachable, keeping the cause;
- account_of uses pm_account first, then git_account; None gives SEClaimAccountMissing;
- assign writes, then reads back with tool.assignee; a different account on the read-back gives SEClaimRaced;
- SEProjectToolClaimedError passes through unchanged;
- unassign.

No email appears in any message. Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md). No mocks, no async tests.

Interface (the tests and the code meet on it): Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:
- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.
- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.

Module hscaffold.module.board.claim.file.file, class ClaimFile:
- FOLDER: ClassVar[str] = "hscaffold"; NAME: ClassVar[str] = "claims.json".
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def path(self) -> Path: &lt;git-dir>/hscaffold/claims.json. &lt;git-dir> is root/".git" when that is a folder, or else the folder named by the `gitdir:` line of the root/".git" file, resolved against root. It is never a tracked file.
- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.
- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.

Module hscaffold.module.board.claim.idle.idle, class IdleClaim:
- PROGRESS_FILE: ClassVar[str] = "docs/tickets/{ticket}/PROGRESS.md".
- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None
- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.
- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).

Module hscaffold.module.board.claim.person.person, class Claimant:
- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.
- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.
- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.
- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.

Module hscaffold.module.board.claim.item.item, class ClaimItem:
- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).
- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.
- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.
- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.
- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.

Module hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.
- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:
  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;
  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where &lt;age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;
  - the State, Pull request and Last activity lines, each `unknown` when None;
  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;
  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;
  - a last line saying the claim was refused on a claim conflict and nothing was changed.
  It never prints an email.

These use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.

### <a id="k09"></a>K09: Tests of the claims file, the idle rule and the claim conflict screen

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/board/claim/file/test_file.py`
- `tests/module/board/claim/idle/test_idle.py`
- `tests/module/board/claim/conflict/test_conflict.py`

**Done when:** `uv run pytest tests/module/board/claim/file tests/module/board/claim/idle tests/module/board/claim/conflict -n 2` loads and fails only on the missing hscaffold.module.board.claim modules. `uv run ruff check` passes on those folders.

**Brief:**

Write one class per file.

TestClaimFile:
- path is under &lt;root>/.git/hscaffold/claims.json for a .git folder, and under the gitdir of a .git file (a worktree);
- read of a missing file is an empty register;
- write then read is a round trip with kebab-case keys and LF line ends, the same bytes on every system;
- invalid JSON gives SEClaimFileInvalid;
- an unwritable path gives SEClaimFileUnwritable (for example, a file where the folder should be).

TestIdleClaim, with fixed datetimes and os.utime on a docs/tickets/&lt;ID>/PROGRESS.md:
- idle past idle_days;
- not idle within the time;
- a newer PROGRESS.md resets the time;
- idle_days 0 is never idle;
- an item In review, or with a pull request, is never idle.

TestClaimConflictScreen (the terminal screen S-F9-02, one test per state its page lists). Capture the console output the way the other screen tests do (read tests/core/terminal/ or tests/module/lifecycle/). Cover:
- Done: holder, since, the release time and options 1 to 2, the word `refused` on the first line, the return value ExitCode.FAILURE;
- Partial: state and pull request None print `unknown`;
- Error: a holder outside team.people prints `who is in no person of team.people`;
- option 3 only when can_take_over;
- idle_days 0 prints that the claim is never released by time;
- plain output (NO_COLOR, or no TTY) has no box drawing and no colour codes;
- no email ever appears.

Specifications: S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md). No mocks, no async tests.

Interface (the tests and the code meet on it): Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:
- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.
- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.

Module hscaffold.module.board.claim.file.file, class ClaimFile:
- FOLDER: ClassVar[str] = "hscaffold"; NAME: ClassVar[str] = "claims.json".
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def path(self) -> Path: &lt;git-dir>/hscaffold/claims.json. &lt;git-dir> is root/".git" when that is a folder, or else the folder named by the `gitdir:` line of the root/".git" file, resolved against root. It is never a tracked file.
- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.
- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.

Module hscaffold.module.board.claim.idle.idle, class IdleClaim:
- PROGRESS_FILE: ClassVar[str] = "docs/tickets/{ticket}/PROGRESS.md".
- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None
- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.
- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).

Module hscaffold.module.board.claim.person.person, class Claimant:
- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.
- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.
- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.
- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.

Module hscaffold.module.board.claim.item.item, class ClaimItem:
- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).
- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.
- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.
- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.
- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.

Module hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.
- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:
  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;
  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where &lt;age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;
  - the State, Pull request and Last activity lines, each `unknown` when None;
  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;
  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;
  - a last line saying the claim was refused on a claim conflict and nothing was changed.
  It never prints an email.

These use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.

### <a id="k10"></a>K10: Tests of the hscaffold claim command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/command/claim/test_claim.py`
- `tests/command/claim/conftest.py`
- `tests/command/claim/stand_in_tool.py`

**Done when:** `uv run pytest tests/command/claim -n 2` loads and fails only on the missing hscaffold.command.claim and hscaffold.module.board.claim modules, and no file of tests/command/claim imports a module of tests.module.board.claim. `uv run ruff check tests/command/claim` passes.

**Brief:**

Write one TestClaimCommand class that runs the Typer application of HscaffoldCommand().application() with typer.testing.CliRunner.

The claim tests of tests/module/board/claim/ are written in the same wave by another task, so import nothing from tests.module.board.claim: build what the command tests need in your own files.
- stand_in_tool.py holds one class, StandInTool(ProjectToolAdapter): an in-memory tool with items by tool id, accounts by handle, assign (which raises SEProjectToolClaimedError when another account holds the item), unassign, find_account and read_item. Read tests/extension/adapter/pm/stub_pm_tool.py for the abstract methods; you may subclass its StubPmToolAdapter.
- conftest.py builds, in tmp_path, a project with a .git folder, a harness.yaml with modules.board true, a team (ana and ben active; a role with take-over) and the project-management section, and a tracked .hscaffold/board.json mapping T9.99 to a tool id (read hscaffold.module.board.board.file.file.BoardFile). It states the person through PersonalSettingsFile.record_me in a home folder of tmp_path, never through git config, and gives an AdapterLookup that hands back the StandInTool and a plain git host.
Set the working folder to that project, and inject the lookup through ClaimCommand(lookup=...) registered on a fresh Typer app where needed, the way tests/command/ tests whoami.

Cover:
- `hscaffold claim take T9.99`: exit 0, and the output names the person;
- a held ticket: non-zero exit, and the output names the holder and opens with `refused`;
- `claim handover T9.99 --to ben`: exit 0;
- `claim release T9.99`: exit 0;
- `claim idle`: exit 0;
- `claim --help` lists take, handover, release and idle;
- the command class holds no logic: one call per method (read tests/convention/ for the command-logic rule; do not duplicate it).

Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md). The same outcome on Windows, macOS and Linux. No mocks, no async tests, no `__init__.py`.

Interface (the tests and the code meet on it): Module hscaffold.command.claim, class ClaimCommand(LifecycleCommand). LifecycleCommand is in hscaffold.command.lifecycle.lifecycle, with _roots() -> ScopeRoots(project, home), _leave(ctx, code) and register(app). The class holds no logic: no branch, loop, try, with or comprehension.
- NAME: ClassVar[str] = "claim"; HELP: ClassVar[str]; TAKE_OVER_HELP: ClassVar[str]; TO_HELP: ClassVar[str].
- def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
- def callback(self) -> Callable[..., None]: returns self.take.
- def take(self, ctx: typer.Context, tickets: Annotated[List[str], typer.Argument(help=...)], take_over: Annotated[bool, typer.Option("--take-over", help=ClaimCommand.TAKE_OVER_HELP)] = False) -> None: calls TicketClaim(roots.project, roots.home, self.lookup).take(tickets, take_over), then self._leave(ctx, code).
- def handover(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)], to: Annotated[str, typer.Option("--to", help=ClaimCommand.TO_HELP)]) -> None: TicketClaim(...).hand_over(ticket, to), then _leave.
- def release(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)]) -> None: TicketClaim(...).release(ticket), then _leave.
- def idle(self, ctx: typer.Context) -> None: TicketClaim(...).release_idle(), then _leave.
- def register(self, app: typer.Typer) -> None: adds the Typer group `claim` (no_args_is_help=True) with the commands `take`, `handover`, `release` and `idle`, then app.add_typer(group, name=NAME, help=HELP).

Module hscaffold.command.hscaffold, class HscaffoldCommand: application() also runs ClaimCommand().register(app).

TicketClaim is in hscaffold.module.board.claim.claim, with __init__(root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, ...), take(ticket_ids: List[str], take_over: bool = False) -> ExitCode, hand_over(ticket_id: str, to: str) -> ExitCode, release(ticket_id: str) -> ExitCode and release_idle() -> ExitCode. An SEClaimError raised by the module reaches the application's error report and leaves with its EXIT_CODE.

### <a id="k11"></a>K11: Claim models and enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K16](#k16), [K17](#k17), [K18](#k18), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/claim/__init__.py`
- `src/hscaffold/model/module/board/claim/enums.py`
- `src/hscaffold/model/module/board/claim/record/__init__.py`
- `src/hscaffold/model/module/board/claim/record/record.py`
- `src/hscaffold/model/module/board/claim/record/exception/__init__.py`
- `src/hscaffold/model/module/board/claim/record/exception/claim_record_exceptions.py`
- `src/hscaffold/model/module/board/claim/register/__init__.py`
- `src/hscaffold/model/module/board/claim/register/register.py`
- `src/hscaffold/model/module/board/claim/register/exception/__init__.py`
- `src/hscaffold/model/module/board/claim/register/exception/claim_register_exceptions.py`
- `src/hscaffold/model/module/board/claim/conflict/__init__.py`
- `src/hscaffold/model/module/board/claim/conflict/conflict.py`
- `src/hscaffold/model/module/board/claim/conflict/exception/__init__.py`
- `src/hscaffold/model/module/board/claim/conflict/exception/claim_conflict_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/claim -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/board/claim` and `uv run mypy src/hscaffold/model/module/board/claim` pass.

**Brief:**

Write the Pydantic models of the claim (E-F9-03, docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md) and of the claim conflict screen (S-F9-02, docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), with their enums and grouped exceptions, exactly as the interface below says. Model them on hscaffold.model.module.board.record.record (BoardRecord) and its exceptions. Rules (AGENT.md, Pydantic models and Models; D37, D38):
- every field has Field(description=...) and a validate_&lt;field> with mode="before" that raises its own exception;
- no @classmethod;
- None becomes the default;
- reject a bool where an int is expected;
- strip strings;
- extra="forbid";
- kebab-case aliases for the data keys;
- the models import only hscaffold.model and hscaffold.core.exception, and never log;
- Google docstrings with Attributes:.
The tests of K01 are in tests/model/module/board/claim/. Layout: docs/specs/03-technical/repository-layout.md.

Interface (the tests and the code meet on it): Module hscaffold.model.module.board.claim.enums (one enums.py, enums sorted by name, each with @unique):
- class ClaimReleaseReason(StrEnum): DONE = "done", HANDED_OVER = "handed-over", IDLE = "idle", MANUAL = "manual".
- class ClaimVerification(StrEnum): HOST_CREDENTIAL = "host-credential", STATED = "stated".

Module hscaffold.model.module.board.claim.record.record:
- class ClaimRecord(BaseModel): one claim of one ticket by one person (E-F9-03). model_config: extra="forbid", frozen=True, populate_by_name=True, and kebab-case aliases for dumps and loads (claimed-at, last-activity-at, handed-over-from, release-reason).
  - ticket: str. A roadmap ticket id matching ^T\d+\.\d+$, stripped. Anything else raises SEClaimRecordInvalidTicket.
  - person: str. A non-empty person id, stripped. Anything else raises SEClaimRecordInvalidPerson.
  - verified: ClaimVerification, or its string value. Anything else raises SEClaimRecordInvalidVerified.
  - claimed_at: datetime. Timezone-aware, either a datetime or an ISO 8601 string with an offset, normalised to UTC. A naive value, a bool or another type raises SEClaimRecordInvalidClaimedAt.
  - last_activity_at: datetime. Same rule, raising SEClaimRecordInvalidLastActivityAt.
  - handed_over_from: Optional[str] = None. A non-empty person id or None. Anything else raises SEClaimRecordInvalidHandedOverFrom.
  - release_reason: Optional[ClaimReleaseReason] = None. Anything else raises SEClaimRecordInvalidReleaseReason.
  - @model_validator(mode="after"): last_activity_at before claimed_at raises SEClaimRecordActivityBeforeClaim.
- Package hscaffold.model.module.board.claim.record.exception re-exports, in a sorted __all__, everything in claim_record_exceptions.py: SEInvalidClaimRecordException(SEInvalidModelException) first, then its subclasses SEClaimRecordActivityBeforeClaim, SEClaimRecordInvalidClaimedAt, SEClaimRecordInvalidHandedOverFrom, SEClaimRecordInvalidLastActivityAt, SEClaimRecordInvalidPerson, SEClaimRecordInvalidReleaseReason, SEClaimRecordInvalidTicket and SEClaimRecordInvalidVerified. Each is raised as SEX(f"Invalid &lt;field>: {value!r}.", "Must be ..."), the way hscaffold.model.extension.adapter.pm.board.item.item raises its errors.

Module hscaffold.model.module.board.claim.register.register:
- class ClaimRegister(BaseModel): the claims of one clone. model_config: extra="forbid", frozen=True.
  - claims: List[ClaimRecord] = []. Each entry is a ClaimRecord or its mapping. None becomes []. A non-list or a bad entry raises SEClaimRegisterInvalidClaims. One ticket twice raises SEClaimRegisterDuplicateTicket, from a model_validator(mode="after").
  - def of(self, ticket: str) -> Optional[ClaimRecord]: the record of the ticket, or None.
  - def with_claim(self, record: ClaimRecord) -> ClaimRegister: a new register, with the record of the same ticket replaced or the record added, sorted by ticket.
  - def without(self, ticket: str) -> ClaimRegister: a new register without that ticket's record. It is unchanged when the ticket is absent.
- Package hscaffold.model.module.board.claim.register.exception (claim_register_exceptions.py): SEInvalidClaimRegisterException(SEInvalidModelException), SEClaimRegisterDuplicateTicket, SEClaimRegisterInvalidClaims.

Module hscaffold.model.module.board.claim.conflict.conflict:
- class ClaimConflict(BaseModel): what the claim conflict screen S-F9-02 shows. model_config: extra="forbid", frozen=True.
  - ticket: str, the roadmap ticket id; otherwise SEClaimConflictInvalidTicket.
  - title: str, non-empty and stripped; otherwise SEClaimConflictInvalidTitle.
  - holder_id: Optional[str] = None. The person id, or None when the holder is in no person of team.people.
  - holder_name: str, non-empty: the person's name, or the tool account's display name. Otherwise SEClaimConflictInvalidHolderName.
  - holder_account: str, the non-empty tool account id; otherwise SEClaimConflictInvalidHolderAccount.
  - since: Optional[datetime] = None, timezone-aware.
  - state: Optional[str] = None. None prints `unknown`.
  - pull_request: Optional[str] = None.
  - last_activity_at: Optional[datetime] = None, timezone-aware.
  - idle_days: int, an int >= 0 and not a bool, where 0 means never released. Otherwise SEClaimConflictInvalidIdleDays.
  - can_take_over: bool = False.
  - ready: List[str] = [], the ticket ids to suggest.
- Package hscaffold.model.module.board.claim.conflict.exception (claim_conflict_exceptions.py): SEInvalidClaimConflictException(SEInvalidModelException), SEClaimConflictInvalidHolderAccount, SEClaimConflictInvalidHolderName, SEClaimConflictInvalidIdleDays, SEClaimConflictInvalidTicket, SEClaimConflictInvalidTitle.

SEInvalidModelException comes from hscaffold.core.exception.base_exceptions. The models import only hscaffold.model and hscaffold.core.exception, and never log.

### <a id="k12"></a>K12: Assignee read on the adapter interface and the ItemAssignee base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/pm/tool.py`
- `src/hscaffold/extension/adapter/pm/assignee.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/assignee/test_assignee.py tests/extension/adapter/pm/test_project_tool.py tests/contract -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on both files.

**Brief:**

Add the concrete `assignee` read to ProjectToolAdapter, and create the ItemAssignee base the GitHub, Jira and GitLab adapters will subclass, exactly as the interface below says.
- Do not add `assignee` to OPERATIONS or CONTRACT: every adapter, third-party ones included, gets it from read_item, and the registry contract stays at version 1.
- check logs at DEBUG for a free item and for one the account holds already, and at ERROR just before it raises.
- Lazy log arguments. Never log a token.
- Google docstrings with Raises:.
Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/interfaces/pm-tool.md#operations. Layout rule: an adapter imports the engine's interfaces, never another adapter (AGENT.md). The tests of K02 are in tests/extension/adapter/pm/assignee/test_assignee.py.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.pm.tool, class ProjectToolAdapter(ABC) (it exists already). Add one concrete public method, and leave OPERATIONS and CONTRACT unchanged:
- def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: reads the item with self.read_item(tool_id). It returns the Degradation that read_item returns, or else BoardItem.assignee (None when the item has no assignee). It raises what read_item raises (subclasses of SEProjectToolError) and logs at DEBUG.

New module hscaffold.extension.adapter.pm.assignee, class ItemAssignee(ABC): the assignee logic each adapter shares.
- ADAPTER_ID: ClassVar[str]: each subclass sets it to its adapter's ID.
- def __init__(self, logger: Optional[Logger] = None) -> None
- @abstractmethod def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the account that holds one raw issue of the tool, or None when it has no assignee.
- def check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool: True when holder is not None and holder.id == account.id (the account holds it already); False when holder is None (free). When another account holds the item it logs at ERROR, then raises SEProjectToolClaimedError(self.ADAPTER_ID, operation, f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder to hand it over or release it.").

Imports: ToolAccount from hscaffold.model.extension.adapter.pm.tool.account.account, with the fields id, display_name and handle; Degradation from hscaffold.model.extension.adapter.pm.degradation.degradation; BoardItem from hscaffold.model.extension.adapter.pm.board.item.item; SEProjectToolClaimedError from hscaffold.model.extension.adapter.pm.exception, whose constructor is (adapter_id: str, operation: str, cause: str, action: str); JsonValue from pydantic.

### <a id="k13"></a>K13: GitHub Projects assignee

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K12](#k12) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/pm/github/assignee/__init__.py`
- `src/hscaffold/extension/adapter/pm/github/assignee/assignee.py`
- `src/hscaffold/extension/adapter/pm/github/github.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/assignee/test_github.py tests/contract/pm/github -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on the three files.

**Brief:**

Create GitHubAssignee in src/hscaffold/extension/adapter/pm/github/assignee/. Make GitHubProjectAdapter.assign use its holder and check instead of its inline holder logic, keeping every public signature. The adapter's own account reading moves to, or is shared with, GitHubAssignee.holder. Check that unassign, move_item, update_item, close_item and link never clear an assignee. Logging: DEBUG for decisions, INFO for writes, ERROR before each raise. Never a token or an email. Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/adapters/github-projects.md#notes, docs/technical/interfaces/pm-tool.md#operations. The tests of K03 are in tests/extension/adapter/pm/assignee/test_github.py. Keep tests/contract/pm/github passing. If an existing test asserts the old wording of the claimed error, report it in blocked_by instead of changing it.

Interface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with
- ADAPTER_ID: ClassVar[str];
- __init__(self, logger: Optional[Logger] = None) -> None;
- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];
- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder to hand it over or release it.").

ProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.

New module hscaffold.extension.adapter.pm.github.assignee.assignee, class GitHubAssignee(ItemAssignee):
- ADAPTER_ID: ClassVar[str]: the same value as GitHubProjectAdapter.ID.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first node of issue["assignees"]["nodes"], read the way GitHubProjectAdapter reads an account today (ToolAccount id = the node id, display_name = the name or else the login). None when there is no node.

Module hscaffold.extension.adapter.pm.github.github, class GitHubProjectAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):
- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitHubAssignee.holder and check. It returns the item unchanged when the account holds it, and raises SEProjectToolClaimedError when another account holds it.
- unassign(self, tool_id: str) -> Optional[Degradation]: removes every assignee and returns None.
- find_account(self, handle: str) -> Optional[ToolAccount]: None for an unknown login.
- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.
- move_item, update_item, close_item and link never change the assignee.

### <a id="k14"></a>K14: Jira assignee

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K12](#k12) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/pm/jira/assignee/__init__.py`
- `src/hscaffold/extension/adapter/pm/jira/assignee/assignee.py`
- `src/hscaffold/extension/adapter/pm/jira/jira.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/assignee/test_jira.py tests/contract/pm/jira tests/extension/adapter/pm/jira -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on the three files.

**Brief:**

Create JiraAssignee in src/hscaffold/extension/adapter/pm/jira/assignee/. Make JiraAdapter.assign use its holder and check instead of its inline holder logic, keeping every public signature. JiraAssignee.holder reads the raw issue the way JiraReader reads an account. Check that move_item and close_item never clear an assignee. Logging per AGENT.md. Never a token or an email. Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/interfaces/pm-tool.md#operations. The tests of K04 are in tests/extension/adapter/pm/assignee/test_jira.py. Keep tests/contract/pm/jira and tests/extension/adapter/pm/jira passing. If an existing test asserts the old wording of the claimed error, report it in blocked_by.

Interface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with
- ADAPTER_ID: ClassVar[str];
- __init__(self, logger: Optional[Logger] = None) -> None;
- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];
- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder to hand it over or release it.").

ProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.

New module hscaffold.extension.adapter.pm.jira.assignee.assignee, class JiraAssignee(ItemAssignee):
- ADAPTER_ID: ClassVar[str]: the same value as JiraAdapter.ID.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: issue["fields"]["assignee"], read the way JiraReader reads an account today (id = accountId, display_name = displayName). None when it is null or absent.

Module hscaffold.extension.adapter.pm.jira.jira, class JiraAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):
- assign(self, tool_id: str, account: ToolAccount) -> BoardItem: uses JiraAssignee.holder and check. It makes no write when the account holds the issue, and raises SEProjectToolClaimedError when another account holds it.
- unassign(self, tool_id: str) -> None.
- find_account(self, handle: str) -> Optional[ToolAccount].
- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.
- move_item and close_item never change the assignee.

### <a id="k15"></a>K15: GitLab issues assignee

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K12](#k12) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/pm/gitlab/assignee/__init__.py`
- `src/hscaffold/extension/adapter/pm/gitlab/assignee/assignee.py`
- `src/hscaffold/extension/adapter/pm/gitlab/gitlab.py`
- `tests/extension/adapter/pm/gitlab/test_gitlab.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/assignee/test_gitlab.py tests/contract/pm/gitlab tests/extension/adapter/pm/gitlab -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on the three files.

**Brief:**

Create GitLabAssignee in src/hscaffold/extension/adapter/pm/gitlab/assignee/. Make GitLabIssueAdapter.assign use its holder and check instead of its inline holder logic, keeping every public signature. GitLabAssignee.holder may delegate to GitLabIssueReader.account_of. Check that no write other than assign and unassign changes the assignee. Logging per AGENT.md. Never a token or an email. Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/adapters/gitlab-issues.md#how-the-board-and-the-items-map-to-gitlab. The tests of K05 are in tests/extension/adapter/pm/assignee/test_gitlab.py. Keep tests/contract/pm/gitlab and tests/extension/adapter/pm/gitlab passing. If an existing test asserts the old wording of the claimed error, report it in blocked_by.

Interface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with
- ADAPTER_ID: ClassVar[str];
- __init__(self, logger: Optional[Logger] = None) -> None;
- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];
- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder to hand it over or release it.").

ProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.

New module hscaffold.extension.adapter.pm.gitlab.assignee.assignee, class GitLabAssignee(ItemAssignee):
- ADAPTER_ID: ClassVar[str]: the same value as GitLabIssueAdapter.ID.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first entry of issue["assignees"], or else issue["assignee"], read the way GitLabIssueReader.account_of reads a user today. None when there is none.

Module hscaffold.extension.adapter.pm.gitlab.gitlab, class GitLabIssueAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):
- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitLabAssignee.holder and check.
- unassign(self, tool_id: str) -> Optional[Degradation].
- find_account(self, handle: str) -> Optional[ToolAccount].
- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.
- No write other than assign and unassign changes the assignee.

### <a id="k16"></a>K16: Claim errors, claims file and idle rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K09](#k09), [K11](#k11) | [K17](#k17), [K18](#k18), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/claim/__init__.py`
- `src/hscaffold/module/board/claim/exception/__init__.py`
- `src/hscaffold/module/board/claim/exception/claim_errors.py`
- `src/hscaffold/module/board/claim/file/__init__.py`
- `src/hscaffold/module/board/claim/file/file.py`
- `src/hscaffold/module/board/claim/idle/__init__.py`
- `src/hscaffold/module/board/claim/idle/idle.py`

**Done when:** `uv run pytest tests/module/board/claim/exception tests/module/board/claim/file tests/module/board/claim/idle -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on these files.

**Brief:**

Write the claim error family, the untracked claims file and the idle rule, exactly as the interface below says.
- Model ClaimFile on hscaffold.module.board.board.file.file.BoardFile: the same bytes on every system, UTF-8 and LF, and no content logged, only the path and the error type.
- The claims file is never tracked: it lives in the Git folder (E-F9-03 places the claim copy in the untracked per-clone cache).
- IdleClaim reads only the record and the PROGRESS.md modification time. It starts no process.
- Log at ERROR before each raise, with lazy arguments.
Specifications: E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md). The tests of K08 and K09 are in tests/module/board/claim/exception, file and idle. Only the classes in the files of this task are written here: Claimant, ClaimItem and ClaimConflictScreen belong to another task.

Interface (the tests and the code meet on it): Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:
- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.
- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.

Module hscaffold.module.board.claim.file.file, class ClaimFile:
- FOLDER: ClassVar[str] = "hscaffold"; NAME: ClassVar[str] = "claims.json".
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def path(self) -> Path: &lt;git-dir>/hscaffold/claims.json. &lt;git-dir> is root/".git" when that is a folder, or else the folder named by the `gitdir:` line of the root/".git" file, resolved against root. It is never a tracked file.
- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.
- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.

Module hscaffold.module.board.claim.idle.idle, class IdleClaim:
- PROGRESS_FILE: ClassVar[str] = "docs/tickets/{ticket}/PROGRESS.md".
- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None
- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.
- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).

Module hscaffold.module.board.claim.person.person, class Claimant:
- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.
- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.
- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.
- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.

Module hscaffold.module.board.claim.item.item, class ClaimItem:
- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).
- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.
- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.
- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.
- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.

Module hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.
- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:
  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;
  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where &lt;age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;
  - the State, Pull request and Last activity lines, each `unknown` when None;
  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;
  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;
  - a last line saying the claim was refused on a claim conflict and nothing was changed.
  It never prints an email.

These use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.

### <a id="k17"></a>K17: Claimant, claim item and claim conflict screen

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K09](#k09), [K11](#k11), [K12](#k12), [K16](#k16) | [K18](#k18), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/claim/person/__init__.py`
- `src/hscaffold/module/board/claim/person/person.py`
- `src/hscaffold/module/board/claim/item/__init__.py`
- `src/hscaffold/module/board/claim/item/item.py`
- `src/hscaffold/module/board/claim/conflict/__init__.py`
- `src/hscaffold/module/board/claim/conflict/conflict.py`

**Done when:** `uv run pytest tests/module/board/claim/person tests/module/board/claim/item tests/module/board/claim/conflict -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on these files.

**Brief:**

Write Claimant, ClaimItem and ClaimConflictScreen, exactly as the interface below says.
- Claimant takes the verified person from Identity (hscaffold.module.lifecycle.identity.identity), the way Whoami does, and never from git config (D44, docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md).
- ClaimItem always reads through the adapter and reads back after each write (UC-F9-03, docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md).
- ClaimConflictScreen prints S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md) through TerminalConsole lines (read hscaffold.core.terminal.output.console.console and the LineKind of hscaffold.core.terminal.output.theme.enums). It has plain output with no colour under NO_COLOR or with no TTY, and each detail on its own line.
- Never print or log an email or a token. Log at ERROR before each raise, with lazy arguments.
Other specifications: BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md). The tests of K08 and K09 are in tests/module/board/claim/person, item and conflict. The errors, ClaimFile and IdleClaim already exist (K16): import them, do not change them.

Interface (the tests and the code meet on it): Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:
- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.
- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.

Module hscaffold.module.board.claim.file.file, class ClaimFile:
- FOLDER: ClassVar[str] = "hscaffold"; NAME: ClassVar[str] = "claims.json".
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def path(self) -> Path: &lt;git-dir>/hscaffold/claims.json. &lt;git-dir> is root/".git" when that is a folder, or else the folder named by the `gitdir:` line of the root/".git" file, resolved against root. It is never a tracked file.
- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.
- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.

Module hscaffold.module.board.claim.idle.idle, class IdleClaim:
- PROGRESS_FILE: ClassVar[str] = "docs/tickets/{ticket}/PROGRESS.md".
- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None
- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.
- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).

Module hscaffold.module.board.claim.person.person, class Claimant:
- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.
- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.
- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.
- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.

Module hscaffold.module.board.claim.item.item, class ClaimItem:
- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).
- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.
- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.
- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.
- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.

Module hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.
- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:
  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;
  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where &lt;age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;
  - the State, Pull request and Last activity lines, each `unknown` when None;
  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;
  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;
  - a last line saying the claim was refused on a claim conflict and nothing was changed.
  It never prints an email.

These use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.

### <a id="k20"></a>K20: READMEs of the project-management adapters and the interface page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/pm/README.md`
- `src/hscaffold/extension/adapter/pm/github/README.md`
- `src/hscaffold/extension/adapter/pm/jira/README.md`
- `src/hscaffold/extension/adapter/pm/gitlab/README.md`
- `docs/technical/interfaces/pm-tool.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm/github`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm/jira` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm/gitlab` each print nothing.

**Brief:**

Update the READMEs of src/hscaffold/extension/adapter/pm/ and of its github/, jira/ and gitlab/ adapters for the assignee work. Cover:
- the concrete `assignee` read of ProjectToolAdapter;
- the ItemAssignee base and each adapter's assignee/ folder;
- assign refusing a second holder and naming them;
- moves, updates and closes never clearing an assignee.

Also update docs/technical/interfaces/pm-tool.md#operations: `assignee` is a read every adapter gets from read_item, and is not one of the 21 OPERATIONS of the contract.

Follow the `readme` skill (.claude/skills/readme/): the root README's shape, prose on how it works, and a Mermaid diagram. Do not draw or touch any `.graphify/` folder (TKT-29). Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/adapters/github-projects.md and docs/technical/adapters/gitlab-issues.md (read only). British English, no em dash.

### <a id="k18"></a>K18: TicketClaim flow: take, hand over, release, release idle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K07](#k07), [K11](#k11), [K16](#k16), [K17](#k17) | [K19](#k19), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/claim/claim.py`

**Done when:** `uv run pytest tests/module/board/claim -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on src/hscaffold/module/board/claim.

**Brief:**

Write TicketClaim, the claim flow, on BoardFlow (hscaffold.module.board.flow), exactly as the interface below says. Wire the support classes that already exist (ClaimFile, IdleClaim, Claimant, ClaimItem, ClaimConflictScreen; do not change them):
- harness() gives the config. No team section raises SEClaimTeamMissing.
- Identity is built from team, lookup.git_host(config) and the settings, as Whoami does.
- The tool is lookup.project_tool(config). The board is BoardFile(root).
- For each ticket: read the item. A closed item, or one in the Done column, raises SEClaimTicketDone. Then act on its holder: free; the person (no write); another person whose local record is idle (release first, release_reason idle); a take-over by a role with take_over; or the conflict screen, built from ClaimConflict with holder_id from TeamConfig (a ToolAccount.handle, or a person whose pm_account or git_account matches the account), since and last activity from the local record when there is one, the state from item.column, the pull request from item.pull_request, idle_days and can_take_over.
- Write the ClaimRecord through ClaimFile, with the clock for claimed_at and last_activity_at.
- Print `<ticket> claimed by <person id>` and the next step `hscaffold ticket plan <ticket>`.
- hand_over, release and release_idle follow UC-F9-06 and BR-F9-07.
- Lazy logs: INFO for what was done, DEBUG for decisions, WARNING for a left ticket of a group, ERROR before raising. Never an email or a token.
- The class is not a runnable and starts no process.
Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md). The tests of K06 and K07 are in tests/module/board/claim/claim/.

Interface (the tests and the code meet on it): Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.
- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).
- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.
- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:
  - no holder: ClaimItem.assign, then a ClaimRecord is written;
  - the person holds it already: no write;
  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;
  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;
  - otherwise ClaimConflictScreen.show, and the ticket is left.
  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.
- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.
- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.
- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.
- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).
- Never reads git config. Never prints or logs an email or a token.

Support classes used, in hscaffold.module.board.claim:
- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.
- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.
- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.
- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.
- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.

Models: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.

### <a id="k19"></a>K19: hscaffold claim command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K10](#k10), [K18](#k18) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/claim.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command/claim tests/command -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on both files.

**Brief:**

Write ClaimCommand in src/hscaffold/command/claim.py, the path the roadmap row names, on LifecycleCommand. Model it on hscaffold.command.whoami for the methods and hscaffold.command.board.board for the group. Register it in HscaffoldCommand.application() and update that method's docstring. The class holds no logic (AGENT.md, the reversed rule: no branch, loop, try, with or comprehension). Typer is imported only in command/, and nothing reads sys.argv. Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), the command line I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md). The tests of K10 are in tests/command/claim/test_claim.py.

Interface (the tests and the code meet on it): Module hscaffold.command.claim, class ClaimCommand(LifecycleCommand). LifecycleCommand is in hscaffold.command.lifecycle.lifecycle, with _roots() -> ScopeRoots(project, home), _leave(ctx, code) and register(app). The class holds no logic: no branch, loop, try, with or comprehension.
- NAME: ClassVar[str] = "claim"; HELP: ClassVar[str]; TAKE_OVER_HELP: ClassVar[str]; TO_HELP: ClassVar[str].
- def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
- def callback(self) -> Callable[..., None]: returns self.take.
- def take(self, ctx: typer.Context, tickets: Annotated[List[str], typer.Argument(help=...)], take_over: Annotated[bool, typer.Option("--take-over", help=ClaimCommand.TAKE_OVER_HELP)] = False) -> None: calls TicketClaim(roots.project, roots.home, self.lookup).take(tickets, take_over), then self._leave(ctx, code).
- def handover(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)], to: Annotated[str, typer.Option("--to", help=ClaimCommand.TO_HELP)]) -> None: TicketClaim(...).hand_over(ticket, to), then _leave.
- def release(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)]) -> None: TicketClaim(...).release(ticket), then _leave.
- def idle(self, ctx: typer.Context) -> None: TicketClaim(...).release_idle(), then _leave.
- def register(self, app: typer.Typer) -> None: adds the Typer group `claim` (no_args_is_help=True) with the commands `take`, `handover`, `release` and `idle`, then app.add_typer(group, name=NAME, help=HELP).

Module hscaffold.command.hscaffold, class HscaffoldCommand: application() also runs ClaimCommand().register(app).

TicketClaim is in hscaffold.module.board.claim.claim, with __init__(root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, ...), take(ticket_ids: List[str], take_over: bool = False) -> ExitCode, hand_over(ticket_id: str, to: str) -> ExitCode, release(ticket_id: str) -> ExitCode and release_idle() -> ExitCode. An SEClaimError raised by the module reaches the application's error report and leaves with its EXIT_CODE.

### <a id="k21"></a>K21: READMEs of the board module and the board models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K16](#k16), [K17](#k17), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/model/module/board/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.

**Brief:**

Update src/hscaffold/module/board/README.md with the claim/ package. Cover:
- TicketClaim's take, hand-over, release and idle release;
- the verified claimant, never from git config;
- the read-back after each write;
- the conflict screen;
- the untracked claims file in the Git folder;
- the idle rule and its 7-day default.

Update src/hscaffold/model/module/board/README.md with the claim models: ClaimRecord, ClaimRegister, ClaimConflict and the two enums.

Follow the `readme` skill (.claude/skills/readme/), with a Mermaid diagram of the claim flow. Do not draw or touch any `.graphify/` folder (TKT-29). Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md). Both files are held by the open ticket T6.07: the ticket waits for it before this task runs (TKT-16). British English, no em dash.

### <a id="k22"></a>K22: README of the command layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update src/hscaffold/command/README.md with the `hscaffold claim` group (take, handover, release, idle) and its command class ClaimCommand, which holds no logic and calls TicketClaim. Add it to the list of commands and to the Mermaid diagram. Follow the `readme` skill (.claude/skills/readme/). Do not draw or touch any `.graphify/` folder (TKT-29). Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md). The file is held by the open tickets T3.11, T5.13, T7.11 and T8.05: the ticket waits for them before this task runs (TKT-16). British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K23",
    "title": "People merge: tests of the one People class",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/config/people/test_people.py",
      "tests/core/config/people/account/test_account.py",
      "tests/core/config/people/line/test_line.py"
    ],
    "brief": "The person asked for one class and one file per entity (AGENT.md, \"One class and one file per entity\"): the people of harness.yaml are one entity, so PeopleAccounts (src/hscaffold/core/config/people/account/account.py) and PeopleLine (src/hscaffold/core/config/people/line/line.py) become one class, People, in src/hscaffold/core/config/people/people.py.\nWrite tests/core/config/people/test_people.py, one TestPeople class, by moving every test of tests/core/config/people/account/test_account.py and tests/core/config/people/line/test_line.py into it, unchanged in what they check, written against People; then delete those two files (and their folders). Test names stay sentences; no mocks, no async test. The tests fail until the implementer task writes People.\n\nInterface (the tests and the code meet on it): Module hscaffold.core.config.people.people, class People:\n- __init__(self, path: Path, logger: Optional[Logger] = None): path is the harness.yaml the people come from; the logger is stored as self.logger = logger if logger else getLogger(__name__).\n- find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleLine.find does today (the line, from 1, of the key or list item a location leads to, None for an empty location, a missing first step or a text with no YAML node).\n- line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleAccounts.line_of does today: reads path as UTF-8, None with a WARNING when it cannot be read, then find.\n- check(self, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]]) -> None: exactly what PeopleAccounts.check does today, the team and the host look-up now given as arguments; it raises SEPeopleAccountUnknown and SEPeopleAccountAutomation with the same messages, each naming the path and the line.\nThe folders account/ and line/ (their __init__.py included) are removed, and nothing imports hscaffold.core.config.people.account or hscaffold.core.config.people.line any more.",
    "done_when": "tests/core/config/people/test_people.py holds every case of the two old test files, written against People, and fails only because hscaffold.core.config.people.people does not exist yet; the two old test files are deleted.",
    "interface": "Interface (the tests and the code meet on it): Module hscaffold.core.config.people.people, class People:\n- __init__(self, path: Path, logger: Optional[Logger] = None): path is the harness.yaml the people come from; the logger is stored as self.logger = logger if logger else getLogger(__name__).\n- find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleLine.find does today (the line, from 1, of the key or list item a location leads to, None for an empty location, a missing first step or a text with no YAML node).\n- line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleAccounts.line_of does today: reads path as UTF-8, None with a WARNING when it cannot be read, then find.\n- check(self, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]]) -> None: exactly what PeopleAccounts.check does today, the team and the host look-up now given as arguments; it raises SEPeopleAccountUnknown and SEPeopleAccountAutomation with the same messages, each naming the path and the line.\nThe folders account/ and line/ (their __init__.py included) are removed, and nothing imports hscaffold.core.config.people.account or hscaffold.core.config.people.line any more.",
    "wave": 1
  },
  {
    "id": "K24",
    "title": "People merge: one People class in people/people.py",
    "agent": "implementer",
    "depends_on": [
      "K23"
    ],
    "files": [
      "src/hscaffold/core/config/people/people.py",
      "src/hscaffold/core/config/people/account/__init__.py",
      "src/hscaffold/core/config/people/account/account.py",
      "src/hscaffold/core/config/people/line/__init__.py",
      "src/hscaffold/core/config/people/line/line.py",
      "src/hscaffold/core/config/file.py",
      "src/hscaffold/module/lifecycle/doctor/team/team.py"
    ],
    "brief": "The person asked for one class and one file per entity (AGENT.md, \"One class and one file per entity\"): the people of harness.yaml are one entity, so PeopleAccounts (src/hscaffold/core/config/people/account/account.py) and PeopleLine (src/hscaffold/core/config/people/line/line.py) become one class, People, in src/hscaffold/core/config/people/people.py.\nWrite People in src/hscaffold/core/config/people/people.py from the code of the two classes, with no change of behaviour, then delete account/ and line/ with their __init__.py. Update the callers: src/hscaffold/core/config/file.py (PeopleLine().find(text, location) becomes People(path).find(text, location)) and src/hscaffold/module/lifecycle/doctor/team/team.py (self.accounts = PeopleAccounts(...) becomes self.people = People(path), and its line_of call and the Attributes: of its docstring follow). Follow AGENT.md: Google docstrings with every Args:, Returns: and Raises:, the two banners, lazy logs, ERROR before each raise, no value of the file or token logged. The tests of K23 are in tests/core/config/people/test_people.py; tests/module/lifecycle/doctor/team/ and tests/core/config/ must still pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.core.config.people.people, class People:\n- __init__(self, path: Path, logger: Optional[Logger] = None): path is the harness.yaml the people come from; the logger is stored as self.logger = logger if logger else getLogger(__name__).\n- find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleLine.find does today (the line, from 1, of the key or list item a location leads to, None for an empty location, a missing first step or a text with no YAML node).\n- line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleAccounts.line_of does today: reads path as UTF-8, None with a WARNING when it cannot be read, then find.\n- check(self, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]]) -> None: exactly what PeopleAccounts.check does today, the team and the host look-up now given as arguments; it raises SEPeopleAccountUnknown and SEPeopleAccountAutomation with the same messages, each naming the path and the line.\nThe folders account/ and line/ (their __init__.py included) are removed, and nothing imports hscaffold.core.config.people.account or hscaffold.core.config.people.line any more.",
    "done_when": "uv run pytest tests/core/config tests/module/lifecycle/doctor tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/command/test_whoami.py -n 2 and uv run pytest tests/convention -n 2 pass; grep finds no PeopleAccounts, PeopleLine, people.account or people.line in src/ or tests/.",
    "interface": "Interface (the tests and the code meet on it): Module hscaffold.core.config.people.people, class People:\n- __init__(self, path: Path, logger: Optional[Logger] = None): path is the harness.yaml the people come from; the logger is stored as self.logger = logger if logger else getLogger(__name__).\n- find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleLine.find does today (the line, from 1, of the key or list item a location leads to, None for an empty location, a missing first step or a text with no YAML node).\n- line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: exactly what PeopleAccounts.line_of does today: reads path as UTF-8, None with a WARNING when it cannot be read, then find.\n- check(self, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]]) -> None: exactly what PeopleAccounts.check does today, the team and the host look-up now given as arguments; it raises SEPeopleAccountUnknown and SEPeopleAccountAutomation with the same messages, each naming the path and the line.\nThe folders account/ and line/ (their __init__.py included) are removed, and nothing imports hscaffold.core.config.people.account or hscaffold.core.config.people.line any more.",
    "wave": 2
  },
  {
    "id": "K25",
    "title": "People merge: the READMEs of core/config and module/lifecycle",
    "agent": "doc-writer",
    "depends_on": [
      "K24"
    ],
    "wave": 3,
    "files": [
      "src/hscaffold/core/config/README.md",
      "src/hscaffold/module/lifecycle/README.md"
    ],
    "brief": "Update the READMEs of the two folders the People merge (K24) changes, in the shape of the root README (TKT-29), drawing no graph:\n- src/hscaffold/core/config/README.md, section \"The people of the team\": the people/ folder now holds one class, People, in people/people.py, which finds the line of a location of harness.yaml (find, line_of) and checks the git account of each active person (check); the bullets of line/ and account/ go, and every link works.\n- src/hscaffold/module/lifecycle/README.md: wherever it names PeopleAccounts, PeopleLine or their files, it names People and people/people.py instead.\nWrite plain British English, no em dash. python3 .claude/scripts/docs/readmes.py check prints nothing about these two files.",
    "done_when": "Both READMEs name only People and people/people.py for the people of the team, every link works, and python3 .claude/scripts/docs/readmes.py check prints nothing about them.",
    "interface": "None: documentation only."
  },
  {
    "id": "K01",
    "title": "Tests of the claim models and enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/claim/test_enums.py",
      "tests/model/module/board/claim/record/test_record.py",
      "tests/model/module/board/claim/register/test_register.py",
      "tests/model/module/board/claim/conflict/test_conflict.py"
    ],
    "brief": "Write the tests of the claim models before they exist, against the interface below. Specifications: E-F9-03 Claim (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md) for the fields and their rules; S-F9-02 Claim conflict (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md) for the fields of the conflict screen; BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md) for idle days, where 0 means never; D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) for the `verified` values, which are never `git config`. Repository layout: docs/specs/03-technical/repository-layout.md. Follow AGENT.md, Tests and Pydantic models:\n- one `Test<Model>` class per file, each with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip` (a dump by alias, kebab-case keys, then a validate);\n- one `TestEnums` class in `test_enums.py`;\n- assert the exact `SE...` exception;\n- add tests for a naive datetime being refused, a `last_activity_at` before `claimed_at`, a ticket twice in a register, and `of`, `with_claim` and `without` (with_claim gives a new register sorted by ticket).\nModel the tests on tests/model/module/board/record/ if it exists. No mocks, no `__init__.py`, no async tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.board.claim.enums (one enums.py, enums sorted by name, each with @unique):\n- class ClaimReleaseReason(StrEnum): DONE = \"done\", HANDED_OVER = \"handed-over\", IDLE = \"idle\", MANUAL = \"manual\".\n- class ClaimVerification(StrEnum): HOST_CREDENTIAL = \"host-credential\", STATED = \"stated\".\n\nModule hscaffold.model.module.board.claim.record.record:\n- class ClaimRecord(BaseModel): one claim of one ticket by one person (E-F9-03). model_config: extra=\"forbid\", frozen=True, populate_by_name=True, and kebab-case aliases for dumps and loads (claimed-at, last-activity-at, handed-over-from, release-reason).\n  - ticket: str. A roadmap ticket id matching ^T\\d+\\.\\d+$, stripped. Anything else raises SEClaimRecordInvalidTicket.\n  - person: str. A non-empty person id, stripped. Anything else raises SEClaimRecordInvalidPerson.\n  - verified: ClaimVerification, or its string value. Anything else raises SEClaimRecordInvalidVerified.\n  - claimed_at: datetime. Timezone-aware, either a datetime or an ISO 8601 string with an offset, normalised to UTC. A naive value, a bool or another type raises SEClaimRecordInvalidClaimedAt.\n  - last_activity_at: datetime. Same rule, raising SEClaimRecordInvalidLastActivityAt.\n  - handed_over_from: Optional[str] = None. A non-empty person id or None. Anything else raises SEClaimRecordInvalidHandedOverFrom.\n  - release_reason: Optional[ClaimReleaseReason] = None. Anything else raises SEClaimRecordInvalidReleaseReason.\n  - @model_validator(mode=\"after\"): last_activity_at before claimed_at raises SEClaimRecordActivityBeforeClaim.\n- Package hscaffold.model.module.board.claim.record.exception re-exports, in a sorted __all__, everything in claim_record_exceptions.py: SEInvalidClaimRecordException(SEInvalidModelException) first, then its subclasses SEClaimRecordActivityBeforeClaim, SEClaimRecordInvalidClaimedAt, SEClaimRecordInvalidHandedOverFrom, SEClaimRecordInvalidLastActivityAt, SEClaimRecordInvalidPerson, SEClaimRecordInvalidReleaseReason, SEClaimRecordInvalidTicket and SEClaimRecordInvalidVerified. Each is raised as SEX(f\"Invalid <field>: {value!r}.\", \"Must be ...\"), the way hscaffold.model.extension.adapter.pm.board.item.item raises its errors.\n\nModule hscaffold.model.module.board.claim.register.register:\n- class ClaimRegister(BaseModel): the claims of one clone. model_config: extra=\"forbid\", frozen=True.\n  - claims: List[ClaimRecord] = []. Each entry is a ClaimRecord or its mapping. None becomes []. A non-list or a bad entry raises SEClaimRegisterInvalidClaims. One ticket twice raises SEClaimRegisterDuplicateTicket, from a model_validator(mode=\"after\").\n  - def of(self, ticket: str) -> Optional[ClaimRecord]: the record of the ticket, or None.\n  - def with_claim(self, record: ClaimRecord) -> ClaimRegister: a new register, with the record of the same ticket replaced or the record added, sorted by ticket.\n  - def without(self, ticket: str) -> ClaimRegister: a new register without that ticket's record. It is unchanged when the ticket is absent.\n- Package hscaffold.model.module.board.claim.register.exception (claim_register_exceptions.py): SEInvalidClaimRegisterException(SEInvalidModelException), SEClaimRegisterDuplicateTicket, SEClaimRegisterInvalidClaims.\n\nModule hscaffold.model.module.board.claim.conflict.conflict:\n- class ClaimConflict(BaseModel): what the claim conflict screen S-F9-02 shows. model_config: extra=\"forbid\", frozen=True.\n  - ticket: str, the roadmap ticket id; otherwise SEClaimConflictInvalidTicket.\n  - title: str, non-empty and stripped; otherwise SEClaimConflictInvalidTitle.\n  - holder_id: Optional[str] = None. The person id, or None when the holder is in no person of team.people.\n  - holder_name: str, non-empty: the person's name, or the tool account's display name. Otherwise SEClaimConflictInvalidHolderName.\n  - holder_account: str, the non-empty tool account id; otherwise SEClaimConflictInvalidHolderAccount.\n  - since: Optional[datetime] = None, timezone-aware.\n  - state: Optional[str] = None. None prints `unknown`.\n  - pull_request: Optional[str] = None.\n  - last_activity_at: Optional[datetime] = None, timezone-aware.\n  - idle_days: int, an int >= 0 and not a bool, where 0 means never released. Otherwise SEClaimConflictInvalidIdleDays.\n  - can_take_over: bool = False.\n  - ready: List[str] = [], the ticket ids to suggest.\n- Package hscaffold.model.module.board.claim.conflict.exception (claim_conflict_exceptions.py): SEInvalidClaimConflictException(SEInvalidModelException), SEClaimConflictInvalidHolderAccount, SEClaimConflictInvalidHolderName, SEClaimConflictInvalidIdleDays, SEClaimConflictInvalidTicket, SEClaimConflictInvalidTitle.\n\nSEInvalidModelException comes from hscaffold.core.exception.base_exceptions. The models import only hscaffold.model and hscaffold.core.exception, and never log.",
    "done_when": "`uv run pytest tests/model/module/board/claim -n 2` loads (collection succeeds) and fails only because the hscaffold.model.module.board.claim modules do not exist yet. `uv run ruff check tests/model/module/board/claim` passes.",
    "interface": "Module hscaffold.model.module.board.claim.enums (one enums.py, enums sorted by name, each with @unique):\n- class ClaimReleaseReason(StrEnum): DONE = \"done\", HANDED_OVER = \"handed-over\", IDLE = \"idle\", MANUAL = \"manual\".\n- class ClaimVerification(StrEnum): HOST_CREDENTIAL = \"host-credential\", STATED = \"stated\".\n\nModule hscaffold.model.module.board.claim.record.record:\n- class ClaimRecord(BaseModel): one claim of one ticket by one person (E-F9-03). model_config: extra=\"forbid\", frozen=True, populate_by_name=True, and kebab-case aliases for dumps and loads (claimed-at, last-activity-at, handed-over-from, release-reason).\n  - ticket: str. A roadmap ticket id matching ^T\\d+\\.\\d+$, stripped. Anything else raises SEClaimRecordInvalidTicket.\n  - person: str. A non-empty person id, stripped. Anything else raises SEClaimRecordInvalidPerson.\n  - verified: ClaimVerification, or its string value. Anything else raises SEClaimRecordInvalidVerified.\n  - claimed_at: datetime. Timezone-aware, either a datetime or an ISO 8601 string with an offset, normalised to UTC. A naive value, a bool or another type raises SEClaimRecordInvalidClaimedAt.\n  - last_activity_at: datetime. Same rule, raising SEClaimRecordInvalidLastActivityAt.\n  - handed_over_from: Optional[str] = None. A non-empty person id or None. Anything else raises SEClaimRecordInvalidHandedOverFrom.\n  - release_reason: Optional[ClaimReleaseReason] = None. Anything else raises SEClaimRecordInvalidReleaseReason.\n  - @model_validator(mode=\"after\"): last_activity_at before claimed_at raises SEClaimRecordActivityBeforeClaim.\n- Package hscaffold.model.module.board.claim.record.exception re-exports, in a sorted __all__, everything in claim_record_exceptions.py: SEInvalidClaimRecordException(SEInvalidModelException) first, then its subclasses SEClaimRecordActivityBeforeClaim, SEClaimRecordInvalidClaimedAt, SEClaimRecordInvalidHandedOverFrom, SEClaimRecordInvalidLastActivityAt, SEClaimRecordInvalidPerson, SEClaimRecordInvalidReleaseReason, SEClaimRecordInvalidTicket and SEClaimRecordInvalidVerified. Each is raised as SEX(f\"Invalid <field>: {value!r}.\", \"Must be ...\"), the way hscaffold.model.extension.adapter.pm.board.item.item raises its errors.\n\nModule hscaffold.model.module.board.claim.register.register:\n- class ClaimRegister(BaseModel): the claims of one clone. model_config: extra=\"forbid\", frozen=True.\n  - claims: List[ClaimRecord] = []. Each entry is a ClaimRecord or its mapping. None becomes []. A non-list or a bad entry raises SEClaimRegisterInvalidClaims. One ticket twice raises SEClaimRegisterDuplicateTicket, from a model_validator(mode=\"after\").\n  - def of(self, ticket: str) -> Optional[ClaimRecord]: the record of the ticket, or None.\n  - def with_claim(self, record: ClaimRecord) -> ClaimRegister: a new register, with the record of the same ticket replaced or the record added, sorted by ticket.\n  - def without(self, ticket: str) -> ClaimRegister: a new register without that ticket's record. It is unchanged when the ticket is absent.\n- Package hscaffold.model.module.board.claim.register.exception (claim_register_exceptions.py): SEInvalidClaimRegisterException(SEInvalidModelException), SEClaimRegisterDuplicateTicket, SEClaimRegisterInvalidClaims.\n\nModule hscaffold.model.module.board.claim.conflict.conflict:\n- class ClaimConflict(BaseModel): what the claim conflict screen S-F9-02 shows. model_config: extra=\"forbid\", frozen=True.\n  - ticket: str, the roadmap ticket id; otherwise SEClaimConflictInvalidTicket.\n  - title: str, non-empty and stripped; otherwise SEClaimConflictInvalidTitle.\n  - holder_id: Optional[str] = None. The person id, or None when the holder is in no person of team.people.\n  - holder_name: str, non-empty: the person's name, or the tool account's display name. Otherwise SEClaimConflictInvalidHolderName.\n  - holder_account: str, the non-empty tool account id; otherwise SEClaimConflictInvalidHolderAccount.\n  - since: Optional[datetime] = None, timezone-aware.\n  - state: Optional[str] = None. None prints `unknown`.\n  - pull_request: Optional[str] = None.\n  - last_activity_at: Optional[datetime] = None, timezone-aware.\n  - idle_days: int, an int >= 0 and not a bool, where 0 means never released. Otherwise SEClaimConflictInvalidIdleDays.\n  - can_take_over: bool = False.\n  - ready: List[str] = [], the ticket ids to suggest.\n- Package hscaffold.model.module.board.claim.conflict.exception (claim_conflict_exceptions.py): SEInvalidClaimConflictException(SEInvalidModelException), SEClaimConflictInvalidHolderAccount, SEClaimConflictInvalidHolderName, SEClaimConflictInvalidIdleDays, SEClaimConflictInvalidTicket, SEClaimConflictInvalidTitle.\n\nSEInvalidModelException comes from hscaffold.core.exception.base_exceptions. The models import only hscaffold.model and hscaffold.core.exception, and never log.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the assignee read and of the ItemAssignee base",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/pm/assignee/test_assignee.py",
      "tests/extension/adapter/pm/assignee/stand_in_assignee.py"
    ],
    "brief": "Write the tests of the shared assignee logic of the project-management adapters, against the interface below. Specifications:\n- REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): criteria 2 and 4 (an assignee read, and a second claim refused with the claimant named);\n- BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md);\n- the interface page docs/technical/interfaces/pm-tool.md#operations.\n\nIn stand_in_assignee.py, write StandInAssignee(ItemAssignee), whose holder reads {\"holder\": {\"id\", \"name\"}} from a dict. In test_assignee.py, write one TestItemAssignee class that covers:\n- `check` with a free item, with the same account, and with another account. The last one raises SEProjectToolClaimedError, whose message names the display name and the id, with adapter_id and operation set.\n- ProjectToolAdapter.assignee, through the existing stub of tests/extension/adapter/pm/stub_pm_tool.py (read it; do not change it). It returns the item's assignee, None for no assignee, and the Degradation that read_item returns.\n\nNo mocks, no async tests, no `__init__.py`.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.pm.tool, class ProjectToolAdapter(ABC) (it exists already). Add one concrete public method, and leave OPERATIONS and CONTRACT unchanged:\n- def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: reads the item with self.read_item(tool_id). It returns the Degradation that read_item returns, or else BoardItem.assignee (None when the item has no assignee). It raises what read_item raises (subclasses of SEProjectToolError) and logs at DEBUG.\n\nNew module hscaffold.extension.adapter.pm.assignee, class ItemAssignee(ABC): the assignee logic each adapter shares.\n- ADAPTER_ID: ClassVar[str]: each subclass sets it to its adapter's ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the account that holds one raw issue of the tool, or None when it has no assignee.\n- def check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool: True when holder is not None and holder.id == account.id (the account holds it already); False when holder is None (free). When another account holds the item it logs at ERROR, then raises SEProjectToolClaimedError(self.ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nImports: ToolAccount from hscaffold.model.extension.adapter.pm.tool.account.account, with the fields id, display_name and handle; Degradation from hscaffold.model.extension.adapter.pm.degradation.degradation; BoardItem from hscaffold.model.extension.adapter.pm.board.item.item; SEProjectToolClaimedError from hscaffold.model.extension.adapter.pm.exception, whose constructor is (adapter_id: str, operation: str, cause: str, action: str); JsonValue from pydantic.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/assignee/test_assignee.py -n 2` loads and fails only on the missing hscaffold.extension.adapter.pm.assignee module and ProjectToolAdapter.assignee. `uv run ruff check tests/extension/adapter/pm/assignee` passes.",
    "interface": "Module hscaffold.extension.adapter.pm.tool, class ProjectToolAdapter(ABC) (it exists already). Add one concrete public method, and leave OPERATIONS and CONTRACT unchanged:\n- def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: reads the item with self.read_item(tool_id). It returns the Degradation that read_item returns, or else BoardItem.assignee (None when the item has no assignee). It raises what read_item raises (subclasses of SEProjectToolError) and logs at DEBUG.\n\nNew module hscaffold.extension.adapter.pm.assignee, class ItemAssignee(ABC): the assignee logic each adapter shares.\n- ADAPTER_ID: ClassVar[str]: each subclass sets it to its adapter's ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the account that holds one raw issue of the tool, or None when it has no assignee.\n- def check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool: True when holder is not None and holder.id == account.id (the account holds it already); False when holder is None (free). When another account holds the item it logs at ERROR, then raises SEProjectToolClaimedError(self.ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nImports: ToolAccount from hscaffold.model.extension.adapter.pm.tool.account.account, with the fields id, display_name and handle; Degradation from hscaffold.model.extension.adapter.pm.degradation.degradation; BoardItem from hscaffold.model.extension.adapter.pm.board.item.item; SEProjectToolClaimedError from hscaffold.model.extension.adapter.pm.exception, whose constructor is (adapter_id: str, operation: str, cause: str, action: str); JsonValue from pydantic.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the GitHub Projects assignee",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/pm/assignee/test_github.py",
      "tests/contract/pm/github/recording/handler.py"
    ],
    "brief": "Write one TestGitHubAssignee class that tests the assignee of the GitHub Projects adapter against the stand-in of tests/contract/pm/github/. Read its conftest.py, recording/api.py and recording/handler.py, and build the adapter the way those tests do. Change recording/handler.py only if the stand-in cannot answer the AddAssignees and RemoveAssignees mutations, or an issue node's assignees. Cover:\n- GitHubAssignee.holder on raw issue nodes: none, one, several;\n- assign on a free issue, which names the account;\n- assign by the holder again, which changes nothing;\n- assign while another account holds the issue: SEProjectToolClaimedError, the item unchanged;\n- assignee returning the account and None;\n- unassign;\n- find_account with an unknown login, which gives None;\n- move_item, update_item and close_item leaving the assignee as it is.\n\nSpecifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), criteria 1 to 6; UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md); BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md); docs/technical/adapters/github-projects.md#notes. No token or email appears in a message. No mocks, no async tests.\n\nInterface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.github.assignee.assignee, class GitHubAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as GitHubProjectAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first node of issue[\"assignees\"][\"nodes\"], read the way GitHubProjectAdapter reads an account today (ToolAccount id = the node id, display_name = the name or else the login). None when there is no node.\n\nModule hscaffold.extension.adapter.pm.github.github, class GitHubProjectAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitHubAssignee.holder and check. It returns the item unchanged when the account holds it, and raises SEProjectToolClaimedError when another account holds it.\n- unassign(self, tool_id: str) -> Optional[Degradation]: removes every assignee and returns None.\n- find_account(self, handle: str) -> Optional[ToolAccount]: None for an unknown login.\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- move_item, update_item, close_item and link never change the assignee.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/assignee/test_github.py -n 2` loads and fails only on the missing hscaffold.extension.adapter.pm.github.assignee module or the missing assignee method. `uv run pytest tests/contract/pm/github -n 2` still passes. `uv run ruff check` passes on both files.",
    "interface": "Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.github.assignee.assignee, class GitHubAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as GitHubProjectAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first node of issue[\"assignees\"][\"nodes\"], read the way GitHubProjectAdapter reads an account today (ToolAccount id = the node id, display_name = the name or else the login). None when there is no node.\n\nModule hscaffold.extension.adapter.pm.github.github, class GitHubProjectAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitHubAssignee.holder and check. It returns the item unchanged when the account holds it, and raises SEProjectToolClaimedError when another account holds it.\n- unassign(self, tool_id: str) -> Optional[Degradation]: removes every assignee and returns None.\n- find_account(self, handle: str) -> Optional[ToolAccount]: None for an unknown login.\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- move_item, update_item, close_item and link never change the assignee.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the Jira assignee",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/pm/assignee/test_jira.py",
      "tests/contract/pm/jira/api/handler.py"
    ],
    "brief": "Write one TestJiraAssignee class that tests the assignee of the Jira adapter against the stand-in of tests/contract/pm/jira/. Read its conftest.py, api/server.py and api/handler.py, and build the adapter the way those tests do. Change api/handler.py only if the stand-in cannot answer PUT /issue/<key>/assignee, an issue's fields.assignee, or /user/search. Cover:\n- JiraAssignee.holder on raw issues: no assignee, and one;\n- assign on a free issue;\n- assign by the holder again, which makes no write;\n- assign while another account holds the issue: SEProjectToolClaimedError, the issue unchanged;\n- assignee returning the account and None;\n- unassign;\n- find_account with no matching account, which gives None;\n- move_item and close_item leaving the assignee as it is.\n\nSpecifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), criteria 1 to 6; UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md); BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md); docs/technical/interfaces/pm-tool.md#operations. No token or email appears in a message. No mocks, no async tests.\n\nInterface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.jira.assignee.assignee, class JiraAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as JiraAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: issue[\"fields\"][\"assignee\"], read the way JiraReader reads an account today (id = accountId, display_name = displayName). None when it is null or absent.\n\nModule hscaffold.extension.adapter.pm.jira.jira, class JiraAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> BoardItem: uses JiraAssignee.holder and check. It makes no write when the account holds the issue, and raises SEProjectToolClaimedError when another account holds it.\n- unassign(self, tool_id: str) -> None.\n- find_account(self, handle: str) -> Optional[ToolAccount].\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- move_item and close_item never change the assignee.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/assignee/test_jira.py -n 2` loads and fails only on the missing hscaffold.extension.adapter.pm.jira.assignee module or the missing assignee method. `uv run pytest tests/contract/pm/jira -n 2` still passes. `uv run ruff check` passes on both files.",
    "interface": "Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.jira.assignee.assignee, class JiraAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as JiraAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: issue[\"fields\"][\"assignee\"], read the way JiraReader reads an account today (id = accountId, display_name = displayName). None when it is null or absent.\n\nModule hscaffold.extension.adapter.pm.jira.jira, class JiraAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> BoardItem: uses JiraAssignee.holder and check. It makes no write when the account holds the issue, and raises SEProjectToolClaimedError when another account holds it.\n- unassign(self, tool_id: str) -> None.\n- find_account(self, handle: str) -> Optional[ToolAccount].\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- move_item and close_item never change the assignee.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the GitLab issues assignee",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/pm/assignee/test_gitlab.py"
    ],
    "brief": "Write one TestGitLabAssignee class that tests the assignee of the GitLab issues adapter against the stand-in GitLabStandIn of tests/contract/pm/gitlab/fake/server.py. Build it the way tests/extension/adapter/pm/gitlab/conftest.py and tests/contract/pm/gitlab/item/test_assignee.py do, but write your own fixtures as methods of the test class (do not change those files). Cover:\n- GitLabAssignee.holder on raw issues: assignees empty, one assignee, the legacy `assignee` field;\n- assign on a free issue;\n- assign by the holder again, which changes nothing;\n- assign while another account holds the issue: SEProjectToolClaimedError, the issue unchanged;\n- assignee returning the account and None;\n- unassign;\n- find_account with an unknown username, which gives None;\n- move_item and close_item leaving the assignee as it is.\n\nSpecifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), criteria 1 to 6; UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md); BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md); docs/technical/adapters/gitlab-issues.md#how-the-board-and-the-items-map-to-gitlab. No mocks, no async tests.\n\nInterface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.gitlab.assignee.assignee, class GitLabAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as GitLabIssueAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first entry of issue[\"assignees\"], or else issue[\"assignee\"], read the way GitLabIssueReader.account_of reads a user today. None when there is none.\n\nModule hscaffold.extension.adapter.pm.gitlab.gitlab, class GitLabIssueAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitLabAssignee.holder and check.\n- unassign(self, tool_id: str) -> Optional[Degradation].\n- find_account(self, handle: str) -> Optional[ToolAccount].\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- No write other than assign and unassign changes the assignee.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/assignee/test_gitlab.py -n 2` loads and fails only on the missing hscaffold.extension.adapter.pm.gitlab.assignee module or the missing assignee method. `uv run ruff check tests/extension/adapter/pm/assignee/test_gitlab.py` passes.",
    "interface": "Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.gitlab.assignee.assignee, class GitLabAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as GitLabIssueAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first entry of issue[\"assignees\"], or else issue[\"assignee\"], read the way GitLabIssueReader.account_of reads a user today. None when there is none.\n\nModule hscaffold.extension.adapter.pm.gitlab.gitlab, class GitLabIssueAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitLabAssignee.holder and check.\n- unassign(self, tool_id: str) -> Optional[Degradation].\n- find_account(self, handle: str) -> Optional[ToolAccount].\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- No write other than assign and unassign changes the assignee.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of taking a claim, with the stand-in tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/claim/stand_in_tool.py",
      "tests/module/board/claim/conftest.py",
      "tests/module/board/claim/claim/conftest.py",
      "tests/module/board/claim/claim/helpers.py",
      "tests/module/board/claim/claim/test_take.py"
    ],
    "brief": "TicketClaim is K18's: it lives in src/hscaffold/module/board/claim/claim.py, already integrated. Import it as `from hscaffold.module.board.claim.claim import TicketClaim`, and never add a folder src/hscaffold/module/board/claim/claim/ nor a second TicketClaim. Change only tests/module/board/claim/stand_in_tool.py: race_with sets self.racing, and assign does `self.raced, self.racing = self.racing, None`, so that the race applies to the read-back of the next assign only. The other files of this task are already integrated: leave them as they are unless a test of yours fails on them.\n\nWrite the stand-in tool, the fixtures the other claim tests share, and the tests of TicketClaim.take.\n\nTwo other test tasks of the same wave (K07 in tests/module/board/claim/claim/, K08 in tests/module/board/claim/item/) use your stand-in and your project only through the fixtures below, requested by name: they import no test module of yours. So write the stand-in and the fixtures exactly as pinned here.\n\nstand_in_tool.py holds one class, StandInTool(ProjectToolAdapter): an in-memory tool. Read tests/extension/adapter/pm/stub_pm_tool.py for the abstract methods. Its public surface:\n- def add_item(self, item: BoardItem) -> None: stores an item by its tool_id.\n- def add_account(self, account: ToolAccount) -> None: stores an account by its handle, for find_account.\n- no_assignee: bool = False. When True, assign, unassign and assignee return a Degradation (a tool with no assignee); read_item still answers.\n- def race_with(self, account: ToolAccount) -> None: the next assignee read returns that account (a race on the read-back).\n- def fail_with(self, error: SEProjectToolError) -> None: the next read_item, assign or unassign raises that error.\n- calls: List[str]: one entry per write, `assign <tool_id> <account id>` or `unassign <tool_id>`.\n- assign raises SEProjectToolClaimedError when another account holds the item, as the real adapters do, and changes nothing when the same account holds it. read_item of an unknown tool id raises SEProjectToolError.\n\ntests/module/board/claim/conftest.py holds one fixture:\n- stand_in_tool() -> StandInTool: a fresh, empty stand-in.\n\ntests/module/board/claim/claim/conftest.py holds these fixtures (helpers.py holds what they share):\n- project(tmp_path) -> Path: a project folder with a .git folder, a harness.yaml with modules.board true, a team section (people ana and ben, active, role developer; lea, active, role lead; old, inactive; roles developer with take-over false and lead with take-over true) and the project-management section, and a tracked .hscaffold/board.json (read hscaffold.module.board.board.file.file.BoardFile) mapping T9.97, T9.98 and T9.99 to the tool ids item-97, item-98 and item-99.\n- tool(stand_in_tool) -> StandInTool: the stand-in holding item-97 (closed), item-98 and item-99 (open, no assignee), and one ToolAccount per active person, whose handle is that person's pm_account.\n- now() -> datetime: the fixed clock, 2026-12-01T09:00:00+00:00.\n- claim_as(project, tool, now, tmp_path) -> Callable[..., TicketClaim]: claim_as(person_id: Optional[str], at: Optional[datetime] = None, idle_days: Optional[int] = None) builds TicketClaim(root=project, home=<a home folder of that person under tmp_path>, lookup=<an AdapterLookup that hands back tool and a plain git host>, clock=<returns at, or else now>, idle_days=idle_days). The person is stated through PersonalSettingsFile(home=...).record_me(person_id), never through git config; None states nobody.\n\nOne TestTake class covers:\n1. a ticket with no claimant: the item names the person, exit 0, a ClaimRecord with verified=stated is written to the claims file, and the output says `T.. claimed by ana` and gives the next command;\n2. a ticket held by ana claimed by ben: exit non-zero, the conflict screen names ana, the item is unchanged, nothing is written;\n3. ana again: no write, exit 0;\n4. a group of tickets: the free ones are claimed, the held ones are reported, exit non-zero when any is left;\n5. a tool with no assignee: SEClaimNoAssignee, nothing written;\n6. no verified account and nothing stated: SEClaimAccountUnverified, nothing written, and git config is never read (assert no `git config` process: run with a PATH holding no git, or a GIT_CONFIG_GLOBAL pointing at a file that would name another person);\n7. a person not in the team: SEClaimPersonUnknown;\n8. a closed item: SEClaimTicketDone;\n9. an unknown ticket: SEClaimItemMissing;\n10. take_over=True by the lead: the item names the lead, and the record keeps handed_over_from;\n11. take_over=True by a non-lead: SEClaimTakeOverRefused;\n12. a holder idle past the idle days: released, then claimed;\n13. a race on the read-back: SEClaimRaced.\n\nSpecifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md). Tests are the same on Windows, macOS and Linux: use pathlib, and no shell. No mocks (unittest.mock is not used), no async tests, no `__init__.py`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.\n- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).\n- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.\n- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:\n  - no holder: ClaimItem.assign, then a ClaimRecord is written;\n  - the person holds it already: no write;\n  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;\n  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;\n  - otherwise ClaimConflictScreen.show, and the ticket is left.\n  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.\n- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.\n- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.\n- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.\n- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).\n- Never reads git config. Never prints or logs an email or a token.\n\nSupport classes used, in hscaffold.module.board.claim:\n- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.\n- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.\n- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.\n- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.\n- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.\n\nModels: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/module/board/claim/claim/test_take.py -n 2` loads and fails only on the missing hscaffold.module.board.claim modules. `uv run ruff check tests/module/board/claim` passes.",
    "interface": "Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.\n- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).\n- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.\n- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:\n  - no holder: ClaimItem.assign, then a ClaimRecord is written;\n  - the person holds it already: no write;\n  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;\n  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;\n  - otherwise ClaimConflictScreen.show, and the ticket is left.\n  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.\n- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.\n- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.\n- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.\n- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).\n- Never reads git config. Never prints or logs an email or a token.\n\nSupport classes used, in hscaffold.module.board.claim:\n- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.\n- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.\n- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.\n- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.\n- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.\n\nModels: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of hand-over, release and idle release",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/claim/claim/test_hand_over.py",
      "tests/module/board/claim/claim/test_release.py",
      "tests/module/board/claim/claim/test_release_idle.py"
    ],
    "brief": "Write one test class per file. K06 writes, in the same wave, the stand-in tool and the fixtures of tests/module/board/claim/claim/conftest.py: use them only by requesting the fixtures by name, and import nothing from tests.module.board.claim (that test module is not in your worktree yet, and importing it would break the collection). Import the hscaffold modules of the interface below directly (for example ClaimFile to read the claims file). The fixtures, as K06 writes them:\n- project -> Path: a project with a .git folder, a harness.yaml whose team has ana and ben (active, role developer), lea (active, role lead, whose role has take-over true) and old (inactive), and a .hscaffold/board.json mapping T9.97, T9.98 and T9.99 to item-97 (closed), item-98 and item-99 (open, no assignee).\n- tool -> StandInTool: the in-memory tool, a ProjectToolAdapter holding those items and one account per active person. Besides the adapter's methods it has add_item(item), add_account(account), no_assignee (bool), race_with(account), fail_with(error) and calls (List[str], one `assign <tool_id> <account id>` or `unassign <tool_id>` per write).\n- now -> datetime: the fixed clock, 2026-12-01T09:00:00+00:00.\n- claim_as -> Callable[..., TicketClaim]: claim_as(person_id: Optional[str], at: Optional[datetime] = None, idle_days: Optional[int] = None) gives a TicketClaim of that stated person on project and tool, with the clock at `at` (or else now).\n\nTestHandOver:\n- ana hands over to ben: the item names ben, and the record keeps handed_over_from ana;\n- a hand-over by someone who is not the holder: SEClaimNotHolder, and the item is unchanged;\n- a receiver who is unknown or inactive: SEClaimPersonUnknown, nothing changed;\n- a hand-over to oneself: nothing written, exit 0.\n\nTestRelease:\n- the holder releases: the item has no assignee and the record is dropped;\n- a non-holder without take-over: SEClaimNotHolder;\n- a lead with take-over releases;\n- an item with no assignee: exit 0.\n\nTestReleaseIdle, with a fixed clock:\n- a claim idle past idle_days: released, with a line naming the person;\n- activity within the time (a recent PROGRESS.md under docs/tickets/<ID>/): kept;\n- idle_days 0: never released;\n- an item In review, or with a pull request: never released;\n- the released claimant claims it again.\n\nSpecifications: UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md). The same on the three systems. No mocks, no async tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.\n- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).\n- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.\n- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:\n  - no holder: ClaimItem.assign, then a ClaimRecord is written;\n  - the person holds it already: no write;\n  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;\n  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;\n  - otherwise ClaimConflictScreen.show, and the ticket is left.\n  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.\n- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.\n- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.\n- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.\n- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).\n- Never reads git config. Never prints or logs an email or a token.\n\nSupport classes used, in hscaffold.module.board.claim:\n- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.\n- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.\n- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.\n- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.\n- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.\n\nModels: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/board/claim/claim/test_hand_over.py tests/module/board/claim/claim/test_release.py tests/module/board/claim/claim/test_release_idle.py` fails only on the missing hscaffold.module.board.claim modules, and none of the three files imports a module of tests.module.board.claim. `uv run ruff check` passes on the three files.",
    "interface": "Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.\n- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).\n- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.\n- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:\n  - no holder: ClaimItem.assign, then a ClaimRecord is written;\n  - the person holds it already: no write;\n  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;\n  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;\n  - otherwise ClaimConflictScreen.show, and the ticket is left.\n  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.\n- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.\n- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.\n- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.\n- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).\n- Never reads git config. Never prints or logs an email or a token.\n\nSupport classes used, in hscaffold.module.board.claim:\n- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.\n- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.\n- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.\n- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.\n- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.\n\nModels: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the claim errors, the claimant and the claim item",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/claim/exception/test_claim_errors.py",
      "tests/module/board/claim/person/test_person.py",
      "tests/module/board/claim/item/test_item.py"
    ],
    "brief": "Write one class per file.\n\nTestClaimErrors: every error subclasses SEClaimError, which subclasses SEBoardError, with EXIT_CODE ExitCode.FAILURE, and the package's __all__ is sorted and complete.\n\nTestClaimant, with a TeamConfig built in the test and a real Identity on a plain git host with a stated person (PersonalSettingsFile in tmp_path):\n- verified gives the person and STATED;\n- a host account that resolves gives HOST_CREDENTIAL (use the plain adapter or the git host stand-ins the lifecycle tests use; read tests/module/lifecycle/);\n- nothing stated: SEClaimAccountUnverified, whose action names `hscaffold whoami --set`;\n- an inactive or unknown person: SEClaimPersonUnknown;\n- receiver of an inactive id: SEClaimPersonUnknown, listing the active ids;\n- can_take_over is True only for a role with take_over.\n\nTestClaimItem uses a BoardFile in tmp_path and the in-memory tool that K06 writes in the same wave. Request it only through the fixture `stand_in_tool` of tests/module/board/claim/conftest.py (K06's), and import nothing from tests.module.board.claim: that test module is not in your worktree yet, and importing it would break the collection. The fixture gives a fresh, empty StandInTool, a ProjectToolAdapter whose surface beyond the adapter's methods is:\n- add_item(item: BoardItem) -> None and add_account(account: ToolAccount) -> None (find_account looks an account up by its handle);\n- no_assignee: bool = False, which makes assign, unassign and assignee return a Degradation;\n- race_with(account: ToolAccount) -> None: the next assignee read returns that account;\n- fail_with(error: SEProjectToolError) -> None: the next read_item, assign or unassign raises it;\n- calls: List[str], one `assign <tool_id> <account id>` or `unassign <tool_id>` per write;\n- assign raises SEProjectToolClaimedError when another account holds the item.\nCover:\n- read finds the tool id from board.json and reads through the tool;\n- no record or no tool id: SEClaimItemMissing;\n- a Degradation: SEClaimNoAssignee;\n- an SEProjectToolError: SEClaimToolUnreachable, keeping the cause;\n- account_of uses pm_account first, then git_account; None gives SEClaimAccountMissing;\n- assign writes, then reads back with tool.assignee; a different account on the read-back gives SEClaimRaced;\n- SEProjectToolClaimedError passes through unchanged;\n- unassign.\n\nNo email appears in any message. Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md). No mocks, no async tests.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:\n- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.\n- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.\n\nModule hscaffold.module.board.claim.file.file, class ClaimFile:\n- FOLDER: ClassVar[str] = \"hscaffold\"; NAME: ClassVar[str] = \"claims.json\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def path(self) -> Path: <git-dir>/hscaffold/claims.json. <git-dir> is root/\".git\" when that is a folder, or else the folder named by the `gitdir:` line of the root/\".git\" file, resolved against root. It is never a tracked file.\n- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.\n- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.\n\nModule hscaffold.module.board.claim.idle.idle, class IdleClaim:\n- PROGRESS_FILE: ClassVar[str] = \"docs/tickets/{ticket}/PROGRESS.md\".\n- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None\n- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.\n- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).\n\nModule hscaffold.module.board.claim.person.person, class Claimant:\n- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.\n- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.\n- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.\n- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.\n\nModule hscaffold.module.board.claim.item.item, class ClaimItem:\n- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).\n- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.\n- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.\n- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.\n- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.\n\nModule hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.\n- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:\n  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;\n  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where <age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;\n  - the State, Pull request and Last activity lines, each `unknown` when None;\n  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;\n  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;\n  - a last line saying the claim was refused on a claim conflict and nothing was changed.\n  It never prints an email.\n\nThese use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/board/claim/exception tests/module/board/claim/person tests/module/board/claim/item` fails only on the missing hscaffold.module.board.claim modules, and none of the three files imports a module of tests.module.board.claim. `uv run ruff check` passes on those folders.",
    "interface": "Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:\n- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.\n- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.\n\nModule hscaffold.module.board.claim.file.file, class ClaimFile:\n- FOLDER: ClassVar[str] = \"hscaffold\"; NAME: ClassVar[str] = \"claims.json\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def path(self) -> Path: <git-dir>/hscaffold/claims.json. <git-dir> is root/\".git\" when that is a folder, or else the folder named by the `gitdir:` line of the root/\".git\" file, resolved against root. It is never a tracked file.\n- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.\n- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.\n\nModule hscaffold.module.board.claim.idle.idle, class IdleClaim:\n- PROGRESS_FILE: ClassVar[str] = \"docs/tickets/{ticket}/PROGRESS.md\".\n- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None\n- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.\n- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).\n\nModule hscaffold.module.board.claim.person.person, class Claimant:\n- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.\n- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.\n- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.\n- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.\n\nModule hscaffold.module.board.claim.item.item, class ClaimItem:\n- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).\n- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.\n- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.\n- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.\n- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.\n\nModule hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.\n- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:\n  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;\n  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where <age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;\n  - the State, Pull request and Last activity lines, each `unknown` when None;\n  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;\n  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;\n  - a last line saying the claim was refused on a claim conflict and nothing was changed.\n  It never prints an email.\n\nThese use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the claims file, the idle rule and the claim conflict screen",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/claim/file/test_file.py",
      "tests/module/board/claim/idle/test_idle.py",
      "tests/module/board/claim/conflict/test_conflict.py"
    ],
    "brief": "Write one class per file.\n\nTestClaimFile:\n- path is under <root>/.git/hscaffold/claims.json for a .git folder, and under the gitdir of a .git file (a worktree);\n- read of a missing file is an empty register;\n- write then read is a round trip with kebab-case keys and LF line ends, the same bytes on every system;\n- invalid JSON gives SEClaimFileInvalid;\n- an unwritable path gives SEClaimFileUnwritable (for example, a file where the folder should be).\n\nTestIdleClaim, with fixed datetimes and os.utime on a docs/tickets/<ID>/PROGRESS.md:\n- idle past idle_days;\n- not idle within the time;\n- a newer PROGRESS.md resets the time;\n- idle_days 0 is never idle;\n- an item In review, or with a pull request, is never idle.\n\nTestClaimConflictScreen (the terminal screen S-F9-02, one test per state its page lists). Capture the console output the way the other screen tests do (read tests/core/terminal/ or tests/module/lifecycle/). Cover:\n- Done: holder, since, the release time and options 1 to 2, the word `refused` on the first line, the return value ExitCode.FAILURE;\n- Partial: state and pull request None print `unknown`;\n- Error: a holder outside team.people prints `who is in no person of team.people`;\n- option 3 only when can_take_over;\n- idle_days 0 prints that the claim is never released by time;\n- plain output (NO_COLOR, or no TTY) has no box drawing and no colour codes;\n- no email ever appears.\n\nSpecifications: S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md). No mocks, no async tests.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:\n- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.\n- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.\n\nModule hscaffold.module.board.claim.file.file, class ClaimFile:\n- FOLDER: ClassVar[str] = \"hscaffold\"; NAME: ClassVar[str] = \"claims.json\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def path(self) -> Path: <git-dir>/hscaffold/claims.json. <git-dir> is root/\".git\" when that is a folder, or else the folder named by the `gitdir:` line of the root/\".git\" file, resolved against root. It is never a tracked file.\n- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.\n- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.\n\nModule hscaffold.module.board.claim.idle.idle, class IdleClaim:\n- PROGRESS_FILE: ClassVar[str] = \"docs/tickets/{ticket}/PROGRESS.md\".\n- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None\n- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.\n- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).\n\nModule hscaffold.module.board.claim.person.person, class Claimant:\n- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.\n- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.\n- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.\n- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.\n\nModule hscaffold.module.board.claim.item.item, class ClaimItem:\n- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).\n- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.\n- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.\n- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.\n- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.\n\nModule hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.\n- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:\n  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;\n  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where <age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;\n  - the State, Pull request and Last activity lines, each `unknown` when None;\n  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;\n  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;\n  - a last line saying the claim was refused on a claim conflict and nothing was changed.\n  It never prints an email.\n\nThese use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/module/board/claim/file tests/module/board/claim/idle tests/module/board/claim/conflict -n 2` loads and fails only on the missing hscaffold.module.board.claim modules. `uv run ruff check` passes on those folders.",
    "interface": "Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:\n- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.\n- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.\n\nModule hscaffold.module.board.claim.file.file, class ClaimFile:\n- FOLDER: ClassVar[str] = \"hscaffold\"; NAME: ClassVar[str] = \"claims.json\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def path(self) -> Path: <git-dir>/hscaffold/claims.json. <git-dir> is root/\".git\" when that is a folder, or else the folder named by the `gitdir:` line of the root/\".git\" file, resolved against root. It is never a tracked file.\n- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.\n- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.\n\nModule hscaffold.module.board.claim.idle.idle, class IdleClaim:\n- PROGRESS_FILE: ClassVar[str] = \"docs/tickets/{ticket}/PROGRESS.md\".\n- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None\n- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.\n- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).\n\nModule hscaffold.module.board.claim.person.person, class Claimant:\n- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.\n- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.\n- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.\n- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.\n\nModule hscaffold.module.board.claim.item.item, class ClaimItem:\n- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).\n- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.\n- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.\n- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.\n- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.\n\nModule hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.\n- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:\n  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;\n  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where <age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;\n  - the State, Pull request and Last activity lines, each `unknown` when None;\n  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;\n  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;\n  - a last line saying the claim was refused on a claim conflict and nothing was changed.\n  It never prints an email.\n\nThese use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the hscaffold claim command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/claim/test_claim.py",
      "tests/command/claim/conftest.py",
      "tests/command/claim/stand_in_tool.py"
    ],
    "brief": "Write one TestClaimCommand class that runs the Typer application of HscaffoldCommand().application() with typer.testing.CliRunner.\n\nThe claim tests of tests/module/board/claim/ are written in the same wave by another task, so import nothing from tests.module.board.claim: build what the command tests need in your own files.\n- stand_in_tool.py holds one class, StandInTool(ProjectToolAdapter): an in-memory tool with items by tool id, accounts by handle, assign (which raises SEProjectToolClaimedError when another account holds the item), unassign, find_account and read_item. Read tests/extension/adapter/pm/stub_pm_tool.py for the abstract methods; you may subclass its StubPmToolAdapter.\n- conftest.py builds, in tmp_path, a project with a .git folder, a harness.yaml with modules.board true, a team (ana and ben active; a role with take-over) and the project-management section, and a tracked .hscaffold/board.json mapping T9.99 to a tool id (read hscaffold.module.board.board.file.file.BoardFile). It states the person through PersonalSettingsFile.record_me in a home folder of tmp_path, never through git config, and gives an AdapterLookup that hands back the StandInTool and a plain git host.\nSet the working folder to that project, and inject the lookup through ClaimCommand(lookup=...) registered on a fresh Typer app where needed, the way tests/command/ tests whoami.\n\nCover:\n- `hscaffold claim take T9.99`: exit 0, and the output names the person;\n- a held ticket: non-zero exit, and the output names the holder and opens with `refused`;\n- `claim handover T9.99 --to ben`: exit 0;\n- `claim release T9.99`: exit 0;\n- `claim idle`: exit 0;\n- `claim --help` lists take, handover, release and idle;\n- the command class holds no logic: one call per method (read tests/convention/ for the command-logic rule; do not duplicate it).\n\nSpecifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md). The same outcome on Windows, macOS and Linux. No mocks, no async tests, no `__init__.py`.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.claim, class ClaimCommand(LifecycleCommand). LifecycleCommand is in hscaffold.command.lifecycle.lifecycle, with _roots() -> ScopeRoots(project, home), _leave(ctx, code) and register(app). The class holds no logic: no branch, loop, try, with or comprehension.\n- NAME: ClassVar[str] = \"claim\"; HELP: ClassVar[str]; TAKE_OVER_HELP: ClassVar[str]; TO_HELP: ClassVar[str].\n- def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: returns self.take.\n- def take(self, ctx: typer.Context, tickets: Annotated[List[str], typer.Argument(help=...)], take_over: Annotated[bool, typer.Option(\"--take-over\", help=ClaimCommand.TAKE_OVER_HELP)] = False) -> None: calls TicketClaim(roots.project, roots.home, self.lookup).take(tickets, take_over), then self._leave(ctx, code).\n- def handover(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)], to: Annotated[str, typer.Option(\"--to\", help=ClaimCommand.TO_HELP)]) -> None: TicketClaim(...).hand_over(ticket, to), then _leave.\n- def release(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)]) -> None: TicketClaim(...).release(ticket), then _leave.\n- def idle(self, ctx: typer.Context) -> None: TicketClaim(...).release_idle(), then _leave.\n- def register(self, app: typer.Typer) -> None: adds the Typer group `claim` (no_args_is_help=True) with the commands `take`, `handover`, `release` and `idle`, then app.add_typer(group, name=NAME, help=HELP).\n\nModule hscaffold.command.hscaffold, class HscaffoldCommand: application() also runs ClaimCommand().register(app).\n\nTicketClaim is in hscaffold.module.board.claim.claim, with __init__(root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, ...), take(ticket_ids: List[str], take_over: bool = False) -> ExitCode, hand_over(ticket_id: str, to: str) -> ExitCode, release(ticket_id: str) -> ExitCode and release_idle() -> ExitCode. An SEClaimError raised by the module reaches the application's error report and leaves with its EXIT_CODE.",
    "done_when": "`uv run pytest tests/command/claim -n 2` loads and fails only on the missing hscaffold.command.claim and hscaffold.module.board.claim modules, and no file of tests/command/claim imports a module of tests.module.board.claim. `uv run ruff check tests/command/claim` passes.",
    "interface": "Module hscaffold.command.claim, class ClaimCommand(LifecycleCommand). LifecycleCommand is in hscaffold.command.lifecycle.lifecycle, with _roots() -> ScopeRoots(project, home), _leave(ctx, code) and register(app). The class holds no logic: no branch, loop, try, with or comprehension.\n- NAME: ClassVar[str] = \"claim\"; HELP: ClassVar[str]; TAKE_OVER_HELP: ClassVar[str]; TO_HELP: ClassVar[str].\n- def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: returns self.take.\n- def take(self, ctx: typer.Context, tickets: Annotated[List[str], typer.Argument(help=...)], take_over: Annotated[bool, typer.Option(\"--take-over\", help=ClaimCommand.TAKE_OVER_HELP)] = False) -> None: calls TicketClaim(roots.project, roots.home, self.lookup).take(tickets, take_over), then self._leave(ctx, code).\n- def handover(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)], to: Annotated[str, typer.Option(\"--to\", help=ClaimCommand.TO_HELP)]) -> None: TicketClaim(...).hand_over(ticket, to), then _leave.\n- def release(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)]) -> None: TicketClaim(...).release(ticket), then _leave.\n- def idle(self, ctx: typer.Context) -> None: TicketClaim(...).release_idle(), then _leave.\n- def register(self, app: typer.Typer) -> None: adds the Typer group `claim` (no_args_is_help=True) with the commands `take`, `handover`, `release` and `idle`, then app.add_typer(group, name=NAME, help=HELP).\n\nModule hscaffold.command.hscaffold, class HscaffoldCommand: application() also runs ClaimCommand().register(app).\n\nTicketClaim is in hscaffold.module.board.claim.claim, with __init__(root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, ...), take(ticket_ids: List[str], take_over: bool = False) -> ExitCode, hand_over(ticket_id: str, to: str) -> ExitCode, release(ticket_id: str) -> ExitCode and release_idle() -> ExitCode. An SEClaimError raised by the module reaches the application's error report and leaves with its EXIT_CODE.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Claim models and enums",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/board/claim/__init__.py",
      "src/hscaffold/model/module/board/claim/enums.py",
      "src/hscaffold/model/module/board/claim/record/__init__.py",
      "src/hscaffold/model/module/board/claim/record/record.py",
      "src/hscaffold/model/module/board/claim/record/exception/__init__.py",
      "src/hscaffold/model/module/board/claim/record/exception/claim_record_exceptions.py",
      "src/hscaffold/model/module/board/claim/register/__init__.py",
      "src/hscaffold/model/module/board/claim/register/register.py",
      "src/hscaffold/model/module/board/claim/register/exception/__init__.py",
      "src/hscaffold/model/module/board/claim/register/exception/claim_register_exceptions.py",
      "src/hscaffold/model/module/board/claim/conflict/__init__.py",
      "src/hscaffold/model/module/board/claim/conflict/conflict.py",
      "src/hscaffold/model/module/board/claim/conflict/exception/__init__.py",
      "src/hscaffold/model/module/board/claim/conflict/exception/claim_conflict_exceptions.py"
    ],
    "brief": "Write the Pydantic models of the claim (E-F9-03, docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md) and of the claim conflict screen (S-F9-02, docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), with their enums and grouped exceptions, exactly as the interface below says. Model them on hscaffold.model.module.board.record.record (BoardRecord) and its exceptions. Rules (AGENT.md, Pydantic models and Models; D37, D38):\n- every field has Field(description=...) and a validate_<field> with mode=\"before\" that raises its own exception;\n- no @classmethod;\n- None becomes the default;\n- reject a bool where an int is expected;\n- strip strings;\n- extra=\"forbid\";\n- kebab-case aliases for the data keys;\n- the models import only hscaffold.model and hscaffold.core.exception, and never log;\n- Google docstrings with Attributes:.\nThe tests of K01 are in tests/model/module/board/claim/. Layout: docs/specs/03-technical/repository-layout.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.board.claim.enums (one enums.py, enums sorted by name, each with @unique):\n- class ClaimReleaseReason(StrEnum): DONE = \"done\", HANDED_OVER = \"handed-over\", IDLE = \"idle\", MANUAL = \"manual\".\n- class ClaimVerification(StrEnum): HOST_CREDENTIAL = \"host-credential\", STATED = \"stated\".\n\nModule hscaffold.model.module.board.claim.record.record:\n- class ClaimRecord(BaseModel): one claim of one ticket by one person (E-F9-03). model_config: extra=\"forbid\", frozen=True, populate_by_name=True, and kebab-case aliases for dumps and loads (claimed-at, last-activity-at, handed-over-from, release-reason).\n  - ticket: str. A roadmap ticket id matching ^T\\d+\\.\\d+$, stripped. Anything else raises SEClaimRecordInvalidTicket.\n  - person: str. A non-empty person id, stripped. Anything else raises SEClaimRecordInvalidPerson.\n  - verified: ClaimVerification, or its string value. Anything else raises SEClaimRecordInvalidVerified.\n  - claimed_at: datetime. Timezone-aware, either a datetime or an ISO 8601 string with an offset, normalised to UTC. A naive value, a bool or another type raises SEClaimRecordInvalidClaimedAt.\n  - last_activity_at: datetime. Same rule, raising SEClaimRecordInvalidLastActivityAt.\n  - handed_over_from: Optional[str] = None. A non-empty person id or None. Anything else raises SEClaimRecordInvalidHandedOverFrom.\n  - release_reason: Optional[ClaimReleaseReason] = None. Anything else raises SEClaimRecordInvalidReleaseReason.\n  - @model_validator(mode=\"after\"): last_activity_at before claimed_at raises SEClaimRecordActivityBeforeClaim.\n- Package hscaffold.model.module.board.claim.record.exception re-exports, in a sorted __all__, everything in claim_record_exceptions.py: SEInvalidClaimRecordException(SEInvalidModelException) first, then its subclasses SEClaimRecordActivityBeforeClaim, SEClaimRecordInvalidClaimedAt, SEClaimRecordInvalidHandedOverFrom, SEClaimRecordInvalidLastActivityAt, SEClaimRecordInvalidPerson, SEClaimRecordInvalidReleaseReason, SEClaimRecordInvalidTicket and SEClaimRecordInvalidVerified. Each is raised as SEX(f\"Invalid <field>: {value!r}.\", \"Must be ...\"), the way hscaffold.model.extension.adapter.pm.board.item.item raises its errors.\n\nModule hscaffold.model.module.board.claim.register.register:\n- class ClaimRegister(BaseModel): the claims of one clone. model_config: extra=\"forbid\", frozen=True.\n  - claims: List[ClaimRecord] = []. Each entry is a ClaimRecord or its mapping. None becomes []. A non-list or a bad entry raises SEClaimRegisterInvalidClaims. One ticket twice raises SEClaimRegisterDuplicateTicket, from a model_validator(mode=\"after\").\n  - def of(self, ticket: str) -> Optional[ClaimRecord]: the record of the ticket, or None.\n  - def with_claim(self, record: ClaimRecord) -> ClaimRegister: a new register, with the record of the same ticket replaced or the record added, sorted by ticket.\n  - def without(self, ticket: str) -> ClaimRegister: a new register without that ticket's record. It is unchanged when the ticket is absent.\n- Package hscaffold.model.module.board.claim.register.exception (claim_register_exceptions.py): SEInvalidClaimRegisterException(SEInvalidModelException), SEClaimRegisterDuplicateTicket, SEClaimRegisterInvalidClaims.\n\nModule hscaffold.model.module.board.claim.conflict.conflict:\n- class ClaimConflict(BaseModel): what the claim conflict screen S-F9-02 shows. model_config: extra=\"forbid\", frozen=True.\n  - ticket: str, the roadmap ticket id; otherwise SEClaimConflictInvalidTicket.\n  - title: str, non-empty and stripped; otherwise SEClaimConflictInvalidTitle.\n  - holder_id: Optional[str] = None. The person id, or None when the holder is in no person of team.people.\n  - holder_name: str, non-empty: the person's name, or the tool account's display name. Otherwise SEClaimConflictInvalidHolderName.\n  - holder_account: str, the non-empty tool account id; otherwise SEClaimConflictInvalidHolderAccount.\n  - since: Optional[datetime] = None, timezone-aware.\n  - state: Optional[str] = None. None prints `unknown`.\n  - pull_request: Optional[str] = None.\n  - last_activity_at: Optional[datetime] = None, timezone-aware.\n  - idle_days: int, an int >= 0 and not a bool, where 0 means never released. Otherwise SEClaimConflictInvalidIdleDays.\n  - can_take_over: bool = False.\n  - ready: List[str] = [], the ticket ids to suggest.\n- Package hscaffold.model.module.board.claim.conflict.exception (claim_conflict_exceptions.py): SEInvalidClaimConflictException(SEInvalidModelException), SEClaimConflictInvalidHolderAccount, SEClaimConflictInvalidHolderName, SEClaimConflictInvalidIdleDays, SEClaimConflictInvalidTicket, SEClaimConflictInvalidTitle.\n\nSEInvalidModelException comes from hscaffold.core.exception.base_exceptions. The models import only hscaffold.model and hscaffold.core.exception, and never log.",
    "done_when": "`uv run pytest tests/model/module/board/claim -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/board/claim` and `uv run mypy src/hscaffold/model/module/board/claim` pass.",
    "interface": "Module hscaffold.model.module.board.claim.enums (one enums.py, enums sorted by name, each with @unique):\n- class ClaimReleaseReason(StrEnum): DONE = \"done\", HANDED_OVER = \"handed-over\", IDLE = \"idle\", MANUAL = \"manual\".\n- class ClaimVerification(StrEnum): HOST_CREDENTIAL = \"host-credential\", STATED = \"stated\".\n\nModule hscaffold.model.module.board.claim.record.record:\n- class ClaimRecord(BaseModel): one claim of one ticket by one person (E-F9-03). model_config: extra=\"forbid\", frozen=True, populate_by_name=True, and kebab-case aliases for dumps and loads (claimed-at, last-activity-at, handed-over-from, release-reason).\n  - ticket: str. A roadmap ticket id matching ^T\\d+\\.\\d+$, stripped. Anything else raises SEClaimRecordInvalidTicket.\n  - person: str. A non-empty person id, stripped. Anything else raises SEClaimRecordInvalidPerson.\n  - verified: ClaimVerification, or its string value. Anything else raises SEClaimRecordInvalidVerified.\n  - claimed_at: datetime. Timezone-aware, either a datetime or an ISO 8601 string with an offset, normalised to UTC. A naive value, a bool or another type raises SEClaimRecordInvalidClaimedAt.\n  - last_activity_at: datetime. Same rule, raising SEClaimRecordInvalidLastActivityAt.\n  - handed_over_from: Optional[str] = None. A non-empty person id or None. Anything else raises SEClaimRecordInvalidHandedOverFrom.\n  - release_reason: Optional[ClaimReleaseReason] = None. Anything else raises SEClaimRecordInvalidReleaseReason.\n  - @model_validator(mode=\"after\"): last_activity_at before claimed_at raises SEClaimRecordActivityBeforeClaim.\n- Package hscaffold.model.module.board.claim.record.exception re-exports, in a sorted __all__, everything in claim_record_exceptions.py: SEInvalidClaimRecordException(SEInvalidModelException) first, then its subclasses SEClaimRecordActivityBeforeClaim, SEClaimRecordInvalidClaimedAt, SEClaimRecordInvalidHandedOverFrom, SEClaimRecordInvalidLastActivityAt, SEClaimRecordInvalidPerson, SEClaimRecordInvalidReleaseReason, SEClaimRecordInvalidTicket and SEClaimRecordInvalidVerified. Each is raised as SEX(f\"Invalid <field>: {value!r}.\", \"Must be ...\"), the way hscaffold.model.extension.adapter.pm.board.item.item raises its errors.\n\nModule hscaffold.model.module.board.claim.register.register:\n- class ClaimRegister(BaseModel): the claims of one clone. model_config: extra=\"forbid\", frozen=True.\n  - claims: List[ClaimRecord] = []. Each entry is a ClaimRecord or its mapping. None becomes []. A non-list or a bad entry raises SEClaimRegisterInvalidClaims. One ticket twice raises SEClaimRegisterDuplicateTicket, from a model_validator(mode=\"after\").\n  - def of(self, ticket: str) -> Optional[ClaimRecord]: the record of the ticket, or None.\n  - def with_claim(self, record: ClaimRecord) -> ClaimRegister: a new register, with the record of the same ticket replaced or the record added, sorted by ticket.\n  - def without(self, ticket: str) -> ClaimRegister: a new register without that ticket's record. It is unchanged when the ticket is absent.\n- Package hscaffold.model.module.board.claim.register.exception (claim_register_exceptions.py): SEInvalidClaimRegisterException(SEInvalidModelException), SEClaimRegisterDuplicateTicket, SEClaimRegisterInvalidClaims.\n\nModule hscaffold.model.module.board.claim.conflict.conflict:\n- class ClaimConflict(BaseModel): what the claim conflict screen S-F9-02 shows. model_config: extra=\"forbid\", frozen=True.\n  - ticket: str, the roadmap ticket id; otherwise SEClaimConflictInvalidTicket.\n  - title: str, non-empty and stripped; otherwise SEClaimConflictInvalidTitle.\n  - holder_id: Optional[str] = None. The person id, or None when the holder is in no person of team.people.\n  - holder_name: str, non-empty: the person's name, or the tool account's display name. Otherwise SEClaimConflictInvalidHolderName.\n  - holder_account: str, the non-empty tool account id; otherwise SEClaimConflictInvalidHolderAccount.\n  - since: Optional[datetime] = None, timezone-aware.\n  - state: Optional[str] = None. None prints `unknown`.\n  - pull_request: Optional[str] = None.\n  - last_activity_at: Optional[datetime] = None, timezone-aware.\n  - idle_days: int, an int >= 0 and not a bool, where 0 means never released. Otherwise SEClaimConflictInvalidIdleDays.\n  - can_take_over: bool = False.\n  - ready: List[str] = [], the ticket ids to suggest.\n- Package hscaffold.model.module.board.claim.conflict.exception (claim_conflict_exceptions.py): SEInvalidClaimConflictException(SEInvalidModelException), SEClaimConflictInvalidHolderAccount, SEClaimConflictInvalidHolderName, SEClaimConflictInvalidIdleDays, SEClaimConflictInvalidTicket, SEClaimConflictInvalidTitle.\n\nSEInvalidModelException comes from hscaffold.core.exception.base_exceptions. The models import only hscaffold.model and hscaffold.core.exception, and never log.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Assignee read on the adapter interface and the ItemAssignee base",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/extension/adapter/pm/tool.py",
      "src/hscaffold/extension/adapter/pm/assignee.py"
    ],
    "brief": "Add the concrete `assignee` read to ProjectToolAdapter, and create the ItemAssignee base the GitHub, Jira and GitLab adapters will subclass, exactly as the interface below says.\n- Do not add `assignee` to OPERATIONS or CONTRACT: every adapter, third-party ones included, gets it from read_item, and the registry contract stays at version 1.\n- check logs at DEBUG for a free item and for one the account holds already, and at ERROR just before it raises.\n- Lazy log arguments. Never log a token.\n- Google docstrings with Raises:.\nSpecifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/interfaces/pm-tool.md#operations. Layout rule: an adapter imports the engine's interfaces, never another adapter (AGENT.md). The tests of K02 are in tests/extension/adapter/pm/assignee/test_assignee.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.pm.tool, class ProjectToolAdapter(ABC) (it exists already). Add one concrete public method, and leave OPERATIONS and CONTRACT unchanged:\n- def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: reads the item with self.read_item(tool_id). It returns the Degradation that read_item returns, or else BoardItem.assignee (None when the item has no assignee). It raises what read_item raises (subclasses of SEProjectToolError) and logs at DEBUG.\n\nNew module hscaffold.extension.adapter.pm.assignee, class ItemAssignee(ABC): the assignee logic each adapter shares.\n- ADAPTER_ID: ClassVar[str]: each subclass sets it to its adapter's ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the account that holds one raw issue of the tool, or None when it has no assignee.\n- def check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool: True when holder is not None and holder.id == account.id (the account holds it already); False when holder is None (free). When another account holds the item it logs at ERROR, then raises SEProjectToolClaimedError(self.ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nImports: ToolAccount from hscaffold.model.extension.adapter.pm.tool.account.account, with the fields id, display_name and handle; Degradation from hscaffold.model.extension.adapter.pm.degradation.degradation; BoardItem from hscaffold.model.extension.adapter.pm.board.item.item; SEProjectToolClaimedError from hscaffold.model.extension.adapter.pm.exception, whose constructor is (adapter_id: str, operation: str, cause: str, action: str); JsonValue from pydantic.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/assignee/test_assignee.py tests/extension/adapter/pm/test_project_tool.py tests/contract -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on both files.",
    "interface": "Module hscaffold.extension.adapter.pm.tool, class ProjectToolAdapter(ABC) (it exists already). Add one concrete public method, and leave OPERATIONS and CONTRACT unchanged:\n- def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: reads the item with self.read_item(tool_id). It returns the Degradation that read_item returns, or else BoardItem.assignee (None when the item has no assignee). It raises what read_item raises (subclasses of SEProjectToolError) and logs at DEBUG.\n\nNew module hscaffold.extension.adapter.pm.assignee, class ItemAssignee(ABC): the assignee logic each adapter shares.\n- ADAPTER_ID: ClassVar[str]: each subclass sets it to its adapter's ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the account that holds one raw issue of the tool, or None when it has no assignee.\n- def check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool: True when holder is not None and holder.id == account.id (the account holds it already); False when holder is None (free). When another account holds the item it logs at ERROR, then raises SEProjectToolClaimedError(self.ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nImports: ToolAccount from hscaffold.model.extension.adapter.pm.tool.account.account, with the fields id, display_name and handle; Degradation from hscaffold.model.extension.adapter.pm.degradation.degradation; BoardItem from hscaffold.model.extension.adapter.pm.board.item.item; SEProjectToolClaimedError from hscaffold.model.extension.adapter.pm.exception, whose constructor is (adapter_id: str, operation: str, cause: str, action: str); JsonValue from pydantic.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "GitHub Projects assignee",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K12"
    ],
    "files": [
      "src/hscaffold/extension/adapter/pm/github/assignee/__init__.py",
      "src/hscaffold/extension/adapter/pm/github/assignee/assignee.py",
      "src/hscaffold/extension/adapter/pm/github/github.py"
    ],
    "brief": "Create GitHubAssignee in src/hscaffold/extension/adapter/pm/github/assignee/. Make GitHubProjectAdapter.assign use its holder and check instead of its inline holder logic, keeping every public signature. The adapter's own account reading moves to, or is shared with, GitHubAssignee.holder. Check that unassign, move_item, update_item, close_item and link never clear an assignee. Logging: DEBUG for decisions, INFO for writes, ERROR before each raise. Never a token or an email. Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/adapters/github-projects.md#notes, docs/technical/interfaces/pm-tool.md#operations. The tests of K03 are in tests/extension/adapter/pm/assignee/test_github.py. Keep tests/contract/pm/github passing. If an existing test asserts the old wording of the claimed error, report it in blocked_by instead of changing it.\n\nInterface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.github.assignee.assignee, class GitHubAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as GitHubProjectAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first node of issue[\"assignees\"][\"nodes\"], read the way GitHubProjectAdapter reads an account today (ToolAccount id = the node id, display_name = the name or else the login). None when there is no node.\n\nModule hscaffold.extension.adapter.pm.github.github, class GitHubProjectAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitHubAssignee.holder and check. It returns the item unchanged when the account holds it, and raises SEProjectToolClaimedError when another account holds it.\n- unassign(self, tool_id: str) -> Optional[Degradation]: removes every assignee and returns None.\n- find_account(self, handle: str) -> Optional[ToolAccount]: None for an unknown login.\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- move_item, update_item, close_item and link never change the assignee.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/assignee/test_github.py tests/contract/pm/github -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on the three files.",
    "interface": "Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.github.assignee.assignee, class GitHubAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as GitHubProjectAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first node of issue[\"assignees\"][\"nodes\"], read the way GitHubProjectAdapter reads an account today (ToolAccount id = the node id, display_name = the name or else the login). None when there is no node.\n\nModule hscaffold.extension.adapter.pm.github.github, class GitHubProjectAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitHubAssignee.holder and check. It returns the item unchanged when the account holds it, and raises SEProjectToolClaimedError when another account holds it.\n- unassign(self, tool_id: str) -> Optional[Degradation]: removes every assignee and returns None.\n- find_account(self, handle: str) -> Optional[ToolAccount]: None for an unknown login.\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- move_item, update_item, close_item and link never change the assignee.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Jira assignee",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K12"
    ],
    "files": [
      "src/hscaffold/extension/adapter/pm/jira/assignee/__init__.py",
      "src/hscaffold/extension/adapter/pm/jira/assignee/assignee.py",
      "src/hscaffold/extension/adapter/pm/jira/jira.py"
    ],
    "brief": "Create JiraAssignee in src/hscaffold/extension/adapter/pm/jira/assignee/. Make JiraAdapter.assign use its holder and check instead of its inline holder logic, keeping every public signature. JiraAssignee.holder reads the raw issue the way JiraReader reads an account. Check that move_item and close_item never clear an assignee. Logging per AGENT.md. Never a token or an email. Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/interfaces/pm-tool.md#operations. The tests of K04 are in tests/extension/adapter/pm/assignee/test_jira.py. Keep tests/contract/pm/jira and tests/extension/adapter/pm/jira passing. If an existing test asserts the old wording of the claimed error, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.jira.assignee.assignee, class JiraAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as JiraAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: issue[\"fields\"][\"assignee\"], read the way JiraReader reads an account today (id = accountId, display_name = displayName). None when it is null or absent.\n\nModule hscaffold.extension.adapter.pm.jira.jira, class JiraAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> BoardItem: uses JiraAssignee.holder and check. It makes no write when the account holds the issue, and raises SEProjectToolClaimedError when another account holds it.\n- unassign(self, tool_id: str) -> None.\n- find_account(self, handle: str) -> Optional[ToolAccount].\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- move_item and close_item never change the assignee.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/assignee/test_jira.py tests/contract/pm/jira tests/extension/adapter/pm/jira -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on the three files.",
    "interface": "Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.jira.assignee.assignee, class JiraAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as JiraAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: issue[\"fields\"][\"assignee\"], read the way JiraReader reads an account today (id = accountId, display_name = displayName). None when it is null or absent.\n\nModule hscaffold.extension.adapter.pm.jira.jira, class JiraAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> BoardItem: uses JiraAssignee.holder and check. It makes no write when the account holds the issue, and raises SEProjectToolClaimedError when another account holds it.\n- unassign(self, tool_id: str) -> None.\n- find_account(self, handle: str) -> Optional[ToolAccount].\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- move_item and close_item never change the assignee.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "GitLab issues assignee",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12"
    ],
    "files": [
      "src/hscaffold/extension/adapter/pm/gitlab/assignee/__init__.py",
      "src/hscaffold/extension/adapter/pm/gitlab/assignee/assignee.py",
      "src/hscaffold/extension/adapter/pm/gitlab/gitlab.py",
      "tests/extension/adapter/pm/gitlab/test_gitlab.py"
    ],
    "brief": "Create GitLabAssignee in src/hscaffold/extension/adapter/pm/gitlab/assignee/. Make GitLabIssueAdapter.assign use its holder and check instead of its inline holder logic, keeping every public signature. GitLabAssignee.holder may delegate to GitLabIssueReader.account_of. Check that no write other than assign and unassign changes the assignee. Logging per AGENT.md. Never a token or an email. Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/adapters/gitlab-issues.md#how-the-board-and-the-items-map-to-gitlab. The tests of K05 are in tests/extension/adapter/pm/assignee/test_gitlab.py. Keep tests/contract/pm/gitlab and tests/extension/adapter/pm/gitlab passing. If an existing test asserts the old wording of the claimed error, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.gitlab.assignee.assignee, class GitLabAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as GitLabIssueAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first entry of issue[\"assignees\"], or else issue[\"assignee\"], read the way GitLabIssueReader.account_of reads a user today. None when there is none.\n\nModule hscaffold.extension.adapter.pm.gitlab.gitlab, class GitLabIssueAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitLabAssignee.holder and check.\n- unassign(self, tool_id: str) -> Optional[Degradation].\n- find_account(self, handle: str) -> Optional[ToolAccount].\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- No write other than assign and unassign changes the assignee.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/assignee/test_gitlab.py tests/contract/pm/gitlab tests/extension/adapter/pm/gitlab -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on the three files.",
    "interface": "Base, new, in module hscaffold.extension.adapter.pm.assignee: class ItemAssignee(ABC), with\n- ADAPTER_ID: ClassVar[str];\n- __init__(self, logger: Optional[Logger] = None) -> None;\n- @abstractmethod holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount];\n- check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool. It returns True when the account holds the item already and False when the item is free. When another account holds it, it raises SEProjectToolClaimedError(ADAPTER_ID, operation, f\"{tool_id} is held by {holder.display_name} ({holder.id}).\", \"Ask the holder to hand it over or release it.\").\n\nProjectToolAdapter (hscaffold.extension.adapter.pm.tool) gains the concrete method assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]. It reads read_item(tool_id) and returns the Degradation, or else the item's assignee.\n\nNew module hscaffold.extension.adapter.pm.gitlab.assignee.assignee, class GitLabAssignee(ItemAssignee):\n- ADAPTER_ID: ClassVar[str]: the same value as GitLabIssueAdapter.ID.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]: the first entry of issue[\"assignees\"], or else issue[\"assignee\"], read the way GitLabIssueReader.account_of reads a user today. None when there is none.\n\nModule hscaffold.extension.adapter.pm.gitlab.gitlab, class GitLabIssueAdapter(ProjectToolAdapter) (it exists already, and its public signatures do not change):\n- assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: uses GitLabAssignee.holder and check.\n- unassign(self, tool_id: str) -> Optional[Degradation].\n- find_account(self, handle: str) -> Optional[ToolAccount].\n- assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: inherited from the base.\n- No write other than assign and unassign changes the assignee.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Claim errors, claims file and idle rule",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K09",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/board/claim/__init__.py",
      "src/hscaffold/module/board/claim/exception/__init__.py",
      "src/hscaffold/module/board/claim/exception/claim_errors.py",
      "src/hscaffold/module/board/claim/file/__init__.py",
      "src/hscaffold/module/board/claim/file/file.py",
      "src/hscaffold/module/board/claim/idle/__init__.py",
      "src/hscaffold/module/board/claim/idle/idle.py"
    ],
    "brief": "Write the claim error family, the untracked claims file and the idle rule, exactly as the interface below says.\n- Model ClaimFile on hscaffold.module.board.board.file.file.BoardFile: the same bytes on every system, UTF-8 and LF, and no content logged, only the path and the error type.\n- The claims file is never tracked: it lives in the Git folder (E-F9-03 places the claim copy in the untracked per-clone cache).\n- IdleClaim reads only the record and the PROGRESS.md modification time. It starts no process.\n- Log at ERROR before each raise, with lazy arguments.\nSpecifications: E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md). The tests of K08 and K09 are in tests/module/board/claim/exception, file and idle. Only the classes in the files of this task are written here: Claimant, ClaimItem and ClaimConflictScreen belong to another task.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:\n- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.\n- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.\n\nModule hscaffold.module.board.claim.file.file, class ClaimFile:\n- FOLDER: ClassVar[str] = \"hscaffold\"; NAME: ClassVar[str] = \"claims.json\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def path(self) -> Path: <git-dir>/hscaffold/claims.json. <git-dir> is root/\".git\" when that is a folder, or else the folder named by the `gitdir:` line of the root/\".git\" file, resolved against root. It is never a tracked file.\n- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.\n- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.\n\nModule hscaffold.module.board.claim.idle.idle, class IdleClaim:\n- PROGRESS_FILE: ClassVar[str] = \"docs/tickets/{ticket}/PROGRESS.md\".\n- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None\n- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.\n- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).\n\nModule hscaffold.module.board.claim.person.person, class Claimant:\n- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.\n- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.\n- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.\n- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.\n\nModule hscaffold.module.board.claim.item.item, class ClaimItem:\n- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).\n- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.\n- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.\n- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.\n- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.\n\nModule hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.\n- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:\n  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;\n  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where <age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;\n  - the State, Pull request and Last activity lines, each `unknown` when None;\n  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;\n  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;\n  - a last line saying the claim was refused on a claim conflict and nothing was changed.\n  It never prints an email.\n\nThese use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/module/board/claim/exception tests/module/board/claim/file tests/module/board/claim/idle -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on these files.",
    "interface": "Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:\n- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.\n- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.\n\nModule hscaffold.module.board.claim.file.file, class ClaimFile:\n- FOLDER: ClassVar[str] = \"hscaffold\"; NAME: ClassVar[str] = \"claims.json\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def path(self) -> Path: <git-dir>/hscaffold/claims.json. <git-dir> is root/\".git\" when that is a folder, or else the folder named by the `gitdir:` line of the root/\".git\" file, resolved against root. It is never a tracked file.\n- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.\n- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.\n\nModule hscaffold.module.board.claim.idle.idle, class IdleClaim:\n- PROGRESS_FILE: ClassVar[str] = \"docs/tickets/{ticket}/PROGRESS.md\".\n- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None\n- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.\n- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).\n\nModule hscaffold.module.board.claim.person.person, class Claimant:\n- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.\n- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.\n- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.\n- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.\n\nModule hscaffold.module.board.claim.item.item, class ClaimItem:\n- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).\n- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.\n- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.\n- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.\n- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.\n\nModule hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.\n- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:\n  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;\n  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where <age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;\n  - the State, Pull request and Last activity lines, each `unknown` when None;\n  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;\n  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;\n  - a last line saying the claim was refused on a claim conflict and nothing was changed.\n  It never prints an email.\n\nThese use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "Claimant, claim item and claim conflict screen",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K09",
      "K11",
      "K12",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/board/claim/person/__init__.py",
      "src/hscaffold/module/board/claim/person/person.py",
      "src/hscaffold/module/board/claim/item/__init__.py",
      "src/hscaffold/module/board/claim/item/item.py",
      "src/hscaffold/module/board/claim/conflict/__init__.py",
      "src/hscaffold/module/board/claim/conflict/conflict.py"
    ],
    "brief": "Write Claimant, ClaimItem and ClaimConflictScreen, exactly as the interface below says.\n- Claimant takes the verified person from Identity (hscaffold.module.lifecycle.identity.identity), the way Whoami does, and never from git config (D44, docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md).\n- ClaimItem always reads through the adapter and reads back after each write (UC-F9-03, docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md).\n- ClaimConflictScreen prints S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md) through TerminalConsole lines (read hscaffold.core.terminal.output.console.console and the LineKind of hscaffold.core.terminal.output.theme.enums). It has plain output with no colour under NO_COLOR or with no TTY, and each detail on its own line.\n- Never print or log an email or a token. Log at ERROR before each raise, with lazy arguments.\nOther specifications: BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md). The tests of K08 and K09 are in tests/module/board/claim/person, item and conflict. The errors, ClaimFile and IdleClaim already exist (K16): import them, do not change them.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:\n- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.\n- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.\n\nModule hscaffold.module.board.claim.file.file, class ClaimFile:\n- FOLDER: ClassVar[str] = \"hscaffold\"; NAME: ClassVar[str] = \"claims.json\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def path(self) -> Path: <git-dir>/hscaffold/claims.json. <git-dir> is root/\".git\" when that is a folder, or else the folder named by the `gitdir:` line of the root/\".git\" file, resolved against root. It is never a tracked file.\n- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.\n- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.\n\nModule hscaffold.module.board.claim.idle.idle, class IdleClaim:\n- PROGRESS_FILE: ClassVar[str] = \"docs/tickets/{ticket}/PROGRESS.md\".\n- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None\n- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.\n- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).\n\nModule hscaffold.module.board.claim.person.person, class Claimant:\n- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.\n- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.\n- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.\n- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.\n\nModule hscaffold.module.board.claim.item.item, class ClaimItem:\n- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).\n- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.\n- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.\n- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.\n- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.\n\nModule hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.\n- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:\n  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;\n  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where <age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;\n  - the State, Pull request and Last activity lines, each `unknown` when None;\n  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;\n  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;\n  - a last line saying the claim was refused on a claim conflict and nothing was changed.\n  It never prints an email.\n\nThese use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/module/board/claim/person tests/module/board/claim/item tests/module/board/claim/conflict -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on these files.",
    "interface": "Package hscaffold.module.board.claim.exception. It re-exports, in a sorted __all__, everything in claim_errors.py:\n- SEClaimError(SEBoardError): the family base, first in the file. SEBoardError is in hscaffold.module.board.exception and carries EXIT_CODE ExitCode.FAILURE. The constructor is (cause: str, action: str), as SEError's.\n- Then, sorted by name: SEClaimAccountMissing, SEClaimAccountUnverified, SEClaimFileInvalid, SEClaimFileUnwritable, SEClaimItemMissing, SEClaimNoAssignee, SEClaimNotHolder, SEClaimPersonUnknown, SEClaimRaced, SEClaimTakeOverRefused, SEClaimTeamMissing, SEClaimTicketDone, SEClaimToolUnreachable. Each subclasses SEClaimError.\n\nModule hscaffold.module.board.claim.file.file, class ClaimFile:\n- FOLDER: ClassVar[str] = \"hscaffold\"; NAME: ClassVar[str] = \"claims.json\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def path(self) -> Path: <git-dir>/hscaffold/claims.json. <git-dir> is root/\".git\" when that is a folder, or else the folder named by the `gitdir:` line of the root/\".git\" file, resolved against root. It is never a tracked file.\n- def read(self) -> ClaimRegister: an empty register when the file is missing. Raises SEClaimFileInvalid when the file is unreadable, is not JSON or does not validate.\n- def write(self, register: ClaimRegister) -> None: UTF-8, LF, kebab-case keys (by_alias), sorted keys, parent folders created. Raises SEClaimFileUnwritable.\n\nModule hscaffold.module.board.claim.idle.idle, class IdleClaim:\n- PROGRESS_FILE: ClassVar[str] = \"docs/tickets/{ticket}/PROGRESS.md\".\n- def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None\n- def last_activity(self, record: ClaimRecord) -> datetime: the newest of record.last_activity_at and the modification time, in UTC, of the ticket's PROGRESS.md when it exists.\n- def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool: False when idle_days is 0, when item.pull_request is set, or when item.column is the In review member of TicketState (hscaffold.model.extension.adapter.pm.enums). Otherwise True when now - last_activity(record) > timedelta(days=idle_days).\n\nModule hscaffold.module.board.claim.person.person, class Claimant:\n- def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None. Identity is from hscaffold.module.lifecycle.identity.identity, with resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]] and self_stated() -> bool.\n- def verified(self) -> Tuple[TeamPerson, ClaimVerification]: the person comes from identity.resolve(). The verification is STATED when identity.self_stated(), else HOST_CREDENTIAL. No person and nothing stated, or no account, raises SEClaimAccountUnverified, whose action names `hscaffold whoami --set <id>`. An account of no active person, or an inactive person, raises SEClaimPersonUnknown. It never reads git config.\n- def receiver(self, person_id: str) -> TeamPerson: the active person of that id. Otherwise SEClaimPersonUnknown, whose action lists the active ids.\n- def can_take_over(self, person: TeamPerson) -> bool: True when one of the person's roles (TeamConfig.roles) has take_over True.\n\nModule hscaffold.module.board.claim.item.item, class ClaimItem:\n- def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None. BoardFile is hscaffold.module.board.board.file.file.BoardFile, whose read() -> BoardRegister has items of BoardRecord(roadmap_id, tool_id, ...).\n- def read(self, ticket_id: str) -> BoardItem: the tool id comes from the board record of the roadmap id, then the item is read with tool.read_item(tool_id), always through the adapter. No record or no tool id raises SEClaimItemMissing. A Degradation raises SEClaimNoAssignee. An SEProjectToolError raises SEClaimToolUnreachable, `from error`.\n- def account_of(self, person: TeamPerson) -> ToolAccount: tool.find_account(person.pm_account or person.git_account). None raises SEClaimAccountMissing, naming the person id.\n- def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem: tool.assign(item.tool_id, account). A Degradation raises SEClaimNoAssignee. SEProjectToolClaimedError propagates unchanged. Any other SEProjectToolError raises SEClaimToolUnreachable. It then reads back tool.assignee(item.tool_id), and another account raises SEClaimRaced. It returns the item that assign returned.\n- def unassign(self, item: BoardItem) -> None: tool.unassign(item.tool_id). A Degradation raises SEClaimNoAssignee, and an SEProjectToolError raises SEClaimToolUnreachable.\n\nModule hscaffold.module.board.claim.conflict.conflict, class ClaimConflictScreen:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole is from hscaffold.core.terminal.output.console.console.\n- def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode: prints S-F9-02 and returns ExitCode.FAILURE. The text, in order:\n  - a title line opening with the word `refused`: `Claim refused  <ticket> <title>`;\n  - `<ticket> is claimed by <holder_id> (<holder_name>), since <age>.`, where <age> is like `2 days ago` and is `unknown` when since is None. A holder outside the team (holder_id None) prints `<ticket> is claimed by <holder_account>, who is in no person of team.people.`;\n  - the State, Pull request and Last activity lines, each `unknown` when None;\n  - the Release line: `the claim is released after <idle_days> days with no activity`, or `the claim is never released by time` when idle_days is 0;\n  - the options: 1 `take another ticket` (with the ready ids), 2 `ask <holder> to hand it over: hscaffold claim handover <ticket> --to <you>`, and 3 `take it over (lead only): hscaffold claim take <ticket> --take-over`, only when can_take_over;\n  - a last line saying the claim was refused on a claim conflict and nothing was changed.\n  It never prints an email.\n\nThese use: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification from hscaffold.model.module.board.claim.enums; BoardItem, ToolAccount and Degradation from hscaffold.model.extension.adapter.pm; ProjectToolAdapter, whose assignee(tool_id) -> Union[Optional[ToolAccount], Degradation] is added by this ticket; TeamConfig and TeamPerson from hscaffold.model.core.config.team; ExitCode from hscaffold.core.exception.enums.",
    "wave": 4
  },
  {
    "id": "K20",
    "title": "READMEs of the project-management adapters and the interface page",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/extension/adapter/pm/README.md",
      "src/hscaffold/extension/adapter/pm/github/README.md",
      "src/hscaffold/extension/adapter/pm/jira/README.md",
      "src/hscaffold/extension/adapter/pm/gitlab/README.md",
      "docs/technical/interfaces/pm-tool.md"
    ],
    "brief": "Update the READMEs of src/hscaffold/extension/adapter/pm/ and of its github/, jira/ and gitlab/ adapters for the assignee work. Cover:\n- the concrete `assignee` read of ProjectToolAdapter;\n- the ItemAssignee base and each adapter's assignee/ folder;\n- assign refusing a second holder and naming them;\n- moves, updates and closes never clearing an assignee.\n\nAlso update docs/technical/interfaces/pm-tool.md#operations: `assignee` is a read every adapter gets from read_item, and is not one of the 21 OPERATIONS of the contract.\n\nFollow the `readme` skill (.claude/skills/readme/): the root README's shape, prose on how it works, and a Mermaid diagram. Do not draw or touch any `.graphify/` folder (TKT-29). Specifications: REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), docs/technical/adapters/github-projects.md and docs/technical/adapters/gitlab-issues.md (read only). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm/github`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm/jira` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm/gitlab` each print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "TicketClaim flow: take, hand over, release, release idle",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K07",
      "K11",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/board/claim/claim.py"
    ],
    "brief": "Write TicketClaim, the claim flow, on BoardFlow (hscaffold.module.board.flow), exactly as the interface below says. Wire the support classes that already exist (ClaimFile, IdleClaim, Claimant, ClaimItem, ClaimConflictScreen; do not change them):\n- harness() gives the config. No team section raises SEClaimTeamMissing.\n- Identity is built from team, lookup.git_host(config) and the settings, as Whoami does.\n- The tool is lookup.project_tool(config). The board is BoardFile(root).\n- For each ticket: read the item. A closed item, or one in the Done column, raises SEClaimTicketDone. Then act on its holder: free; the person (no write); another person whose local record is idle (release first, release_reason idle); a take-over by a role with take_over; or the conflict screen, built from ClaimConflict with holder_id from TeamConfig (a ToolAccount.handle, or a person whose pm_account or git_account matches the account), since and last activity from the local record when there is one, the state from item.column, the pull request from item.pull_request, idle_days and can_take_over.\n- Write the ClaimRecord through ClaimFile, with the clock for claimed_at and last_activity_at.\n- Print `<ticket> claimed by <person id>` and the next step `hscaffold ticket plan <ticket>`.\n- hand_over, release and release_idle follow UC-F9-06 and BR-F9-07.\n- Lazy logs: INFO for what was done, DEBUG for decisions, WARNING for a left ticket of a group, ERROR before raising. Never an email or a token.\n- The class is not a runnable and starts no process.\nSpecifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md). The tests of K06 and K07 are in tests/module/board/claim/claim/.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.\n- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).\n- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.\n- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:\n  - no holder: ClaimItem.assign, then a ClaimRecord is written;\n  - the person holds it already: no write;\n  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;\n  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;\n  - otherwise ClaimConflictScreen.show, and the ticket is left.\n  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.\n- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.\n- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.\n- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.\n- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).\n- Never reads git config. Never prints or logs an email or a token.\n\nSupport classes used, in hscaffold.module.board.claim:\n- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.\n- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.\n- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.\n- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.\n- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.\n\nModels: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/module/board/claim -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on src/hscaffold/module/board/claim.",
    "interface": "Module hscaffold.module.board.claim.claim, class TicketClaim(BoardFlow). BoardFlow is in hscaffold.module.board.flow and provides root, console and harness() -> HarnessConfig.\n- IDLE_DAYS: ClassVar[int] = 7: the default idle time of a claim, in days (BR-F9-07; 0 means never).\n- def __init__(self, root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, clock: Optional[Callable[[], datetime]] = None, idle_days: Optional[int] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. home defaults to Path.home(). lookup defaults to AdapterLookup(). settings defaults to PersonalSettingsFile(home=home). claims defaults to ClaimFile(root). clock defaults to now in UTC. idle_days defaults to IDLE_DAYS.\n- def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode: claims each ticket for the verified person (Claimant.verified). It reads each item through the adapter (ClaimItem.read). Then:\n  - no holder: ClaimItem.assign, then a ClaimRecord is written;\n  - the person holds it already: no write;\n  - another holder whose local record is idle (IdleClaim.is_idle): unassign, then assign, with release_reason idle on the old record;\n  - take_over and a role with take_over: unassign, then assign, keeping handed_over_from; without such a role, SEClaimTakeOverRefused;\n  - otherwise ClaimConflictScreen.show, and the ticket is left.\n  It prints `<ticket> claimed by <person id>`, then the next step `hscaffold ticket plan <ticket>`. It returns ExitCode.SUCCESS when every ticket is claimed or held already, and ExitCode.FAILURE when any is left on a conflict.\n- def hand_over(self, ticket_id: str, to: str) -> ExitCode: the caller must hold the claim, else SEClaimNotHolder naming the holder. The receiver is Claimant.receiver(to), else SEClaimPersonUnknown. A hand-over to oneself does nothing and returns SUCCESS. Otherwise it unassigns, then assigns the receiver's account, and writes a record whose person is the receiver, with handed_over_from the caller.\n- def release(self, ticket_id: str) -> ExitCode: the caller must hold the claim, or hold a role with take_over, else SEClaimNotHolder. It unassigns and drops the record. It returns SUCCESS, and also when the item had no assignee.\n- def release_idle(self) -> ExitCode: for each record of the claims file it reads the item. When IdleClaim.is_idle, it unassigns, drops the record and prints a line naming the person and the ticket. It returns SUCCESS.\n- Raises from the support classes: SEClaimTeamMissing, SEClaimAccountUnverified, SEClaimPersonUnknown, SEClaimItemMissing, SEClaimTicketDone (item.closed, or the column is the Done TicketState), SEClaimNoAssignee, SEClaimAccountMissing, SEClaimToolUnreachable, SEClaimRaced, SEClaimTakeOverRefused, SEClaimNotHolder, SEClaimFileInvalid, SEClaimFileUnwritable. All of them are in hscaffold.module.board.claim.exception and subclass SEClaimError(SEBoardError).\n- Never reads git config. Never prints or logs an email or a token.\n\nSupport classes used, in hscaffold.module.board.claim:\n- file.file.ClaimFile(root: Path, logger=None), with path() -> Path, read() -> ClaimRegister and write(register: ClaimRegister) -> None.\n- idle.idle.IdleClaim(root: Path, idle_days: int, logger=None), with last_activity(record: ClaimRecord) -> datetime and is_idle(record: ClaimRecord, item: BoardItem, now: datetime) -> bool.\n- person.person.Claimant(team: TeamConfig, identity: Identity, logger=None), with verified() -> Tuple[TeamPerson, ClaimVerification], receiver(person_id: str) -> TeamPerson and can_take_over(person: TeamPerson) -> bool.\n- item.item.ClaimItem(tool: ProjectToolAdapter, board: BoardFile, logger=None), with read(ticket_id: str) -> BoardItem, account_of(person: TeamPerson) -> ToolAccount, assign(item: BoardItem, account: ToolAccount) -> BoardItem and unassign(item: BoardItem) -> None.\n- conflict.conflict.ClaimConflictScreen(console: Optional[TerminalConsole] = None, logger=None), with show(conflict: ClaimConflict, now: datetime) -> ExitCode.\n\nModels: ClaimRecord, ClaimRegister and ClaimConflict from hscaffold.model.module.board.claim.{record.record, register.register, conflict.conflict}; ClaimVerification and ClaimReleaseReason from hscaffold.model.module.board.claim.enums. Other types: Identity from hscaffold.module.lifecycle.identity.identity; PersonalSettingsFile from hscaffold.core.config.people.settings.settings; AdapterLookup from hscaffold.extension.adapter.lookup.lookup; BoardFile from hscaffold.module.board.board.file.file; ExitCode from hscaffold.core.exception.enums.",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "hscaffold claim command",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K18"
    ],
    "files": [
      "src/hscaffold/command/claim.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Write ClaimCommand in src/hscaffold/command/claim.py, the path the roadmap row names, on LifecycleCommand. Model it on hscaffold.command.whoami for the methods and hscaffold.command.board.board for the group. Register it in HscaffoldCommand.application() and update that method's docstring. The class holds no logic (AGENT.md, the reversed rule: no branch, loop, try, with or comprehension). Typer is imported only in command/, and nothing reads sys.argv. Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), the command line I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md). The tests of K10 are in tests/command/claim/test_claim.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.claim, class ClaimCommand(LifecycleCommand). LifecycleCommand is in hscaffold.command.lifecycle.lifecycle, with _roots() -> ScopeRoots(project, home), _leave(ctx, code) and register(app). The class holds no logic: no branch, loop, try, with or comprehension.\n- NAME: ClassVar[str] = \"claim\"; HELP: ClassVar[str]; TAKE_OVER_HELP: ClassVar[str]; TO_HELP: ClassVar[str].\n- def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: returns self.take.\n- def take(self, ctx: typer.Context, tickets: Annotated[List[str], typer.Argument(help=...)], take_over: Annotated[bool, typer.Option(\"--take-over\", help=ClaimCommand.TAKE_OVER_HELP)] = False) -> None: calls TicketClaim(roots.project, roots.home, self.lookup).take(tickets, take_over), then self._leave(ctx, code).\n- def handover(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)], to: Annotated[str, typer.Option(\"--to\", help=ClaimCommand.TO_HELP)]) -> None: TicketClaim(...).hand_over(ticket, to), then _leave.\n- def release(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)]) -> None: TicketClaim(...).release(ticket), then _leave.\n- def idle(self, ctx: typer.Context) -> None: TicketClaim(...).release_idle(), then _leave.\n- def register(self, app: typer.Typer) -> None: adds the Typer group `claim` (no_args_is_help=True) with the commands `take`, `handover`, `release` and `idle`, then app.add_typer(group, name=NAME, help=HELP).\n\nModule hscaffold.command.hscaffold, class HscaffoldCommand: application() also runs ClaimCommand().register(app).\n\nTicketClaim is in hscaffold.module.board.claim.claim, with __init__(root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, ...), take(ticket_ids: List[str], take_over: bool = False) -> ExitCode, hand_over(ticket_id: str, to: str) -> ExitCode, release(ticket_id: str) -> ExitCode and release_idle() -> ExitCode. An SEClaimError raised by the module reaches the application's error report and leaves with its EXIT_CODE.",
    "done_when": "`uv run pytest tests/command/claim tests/command -n 2` passes. `uv run pytest tests/convention -n 2` passes. ruff and mypy pass on both files.",
    "interface": "Module hscaffold.command.claim, class ClaimCommand(LifecycleCommand). LifecycleCommand is in hscaffold.command.lifecycle.lifecycle, with _roots() -> ScopeRoots(project, home), _leave(ctx, code) and register(app). The class holds no logic: no branch, loop, try, with or comprehension.\n- NAME: ClassVar[str] = \"claim\"; HELP: ClassVar[str]; TAKE_OVER_HELP: ClassVar[str]; TO_HELP: ClassVar[str].\n- def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: returns self.take.\n- def take(self, ctx: typer.Context, tickets: Annotated[List[str], typer.Argument(help=...)], take_over: Annotated[bool, typer.Option(\"--take-over\", help=ClaimCommand.TAKE_OVER_HELP)] = False) -> None: calls TicketClaim(roots.project, roots.home, self.lookup).take(tickets, take_over), then self._leave(ctx, code).\n- def handover(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)], to: Annotated[str, typer.Option(\"--to\", help=ClaimCommand.TO_HELP)]) -> None: TicketClaim(...).hand_over(ticket, to), then _leave.\n- def release(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=...)]) -> None: TicketClaim(...).release(ticket), then _leave.\n- def idle(self, ctx: typer.Context) -> None: TicketClaim(...).release_idle(), then _leave.\n- def register(self, app: typer.Typer) -> None: adds the Typer group `claim` (no_args_is_help=True) with the commands `take`, `handover`, `release` and `idle`, then app.add_typer(group, name=NAME, help=HELP).\n\nModule hscaffold.command.hscaffold, class HscaffoldCommand: application() also runs ClaimCommand().register(app).\n\nTicketClaim is in hscaffold.module.board.claim.claim, with __init__(root: Path, home: Optional[Path] = None, lookup: Optional[AdapterLookup] = None, ...), take(ticket_ids: List[str], take_over: bool = False) -> ExitCode, hand_over(ticket_id: str, to: str) -> ExitCode, release(ticket_id: str) -> ExitCode and release_idle() -> ExitCode. An SEClaimError raised by the module reaches the application's error report and leaves with its EXIT_CODE.",
    "wave": 6
  },
  {
    "id": "K21",
    "title": "READMEs of the board module and the board models",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/model/module/board/README.md"
    ],
    "brief": "Update src/hscaffold/module/board/README.md with the claim/ package. Cover:\n- TicketClaim's take, hand-over, release and idle release;\n- the verified claimant, never from git config;\n- the read-back after each write;\n- the conflict screen;\n- the untracked claims file in the Git folder;\n- the idle rule and its 7-day default.\n\nUpdate src/hscaffold/model/module/board/README.md with the claim models: ClaimRecord, ClaimRegister, ClaimConflict and the two enums.\n\nFollow the `readme` skill (.claude/skills/readme/), with a Mermaid diagram of the claim flow. Do not draw or touch any `.graphify/` folder (TKT-29). Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md), BR-F9-01 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), BR-F9-07 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md). Both files are held by the open ticket T6.07: the ticket waits for it before this task runs (TKT-16). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K22",
    "title": "README of the command layer",
    "agent": "doc-writer",
    "depends_on": [
      "K19"
    ],
    "files": [
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update src/hscaffold/command/README.md with the `hscaffold claim` group (take, handover, release, idle) and its command class ClaimCommand, which holds no logic and calls TicketClaim. Add it to the list of commands and to the Mermaid diagram. Follow the `readme` skill (.claude/skills/readme/). Do not draw or touch any `.graphify/` folder (TKT-29). Specifications: UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F9-06 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), S-F9-02 (docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md). The file is held by the open tickets T3.11, T5.13, T7.11 and T8.05: the ticket waits for them before this task runs (TKT-16). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
