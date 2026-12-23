# 🎫 T6.10: Start rule across every person's tickets

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)
- [📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)
- [📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📜 D52](../../specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)
- [🔀 FL-F9-01](../../specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md)
- [🗃️ E-F9-03 Claim](../../specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md)
- [📜 D27 Several people work on one project with the tool](../../specs/06-decisions/product/d27-several-people-work-with-the-tool.md)
- [Git host interface](../../technical/interfaces/git-host.md#operations)
- [Project-management tool interface](../../technical/interfaces/pm-tool.md#operations)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T6.10 extends the start rule (BR-F5-08) with a team condition (BR-F9-04, UC-F9-04, FL-F9-01). Before a ticket starts, the rule reads every person's open board items, their claimants and the areas and plan files they published as comments, through the project-management adapter. It also reads the changed files of every open pull request through Git in the person's own clone. It refuses an overlap and names the person, the ticket or pull request and the shared file, with the mergeable files left out (D52). It refuses with the reason when the host or the tool cannot be reached. It publishes the record of an allowed start and refuses the start when it cannot. It comments on the other person's item when the start is forced. The project-management interface gains two optional operations, comment and comments, which degrade by default, and GitHub Projects implements them over REST. The work is split into small tasks: four new module classes in a new sub-package start/rule/team/ (PullRequestChanges, StartPublication, StartTeam), the StartRule extension, the interface change, the GitHub adapter, and the READMEs and the interface page. All six test-writer tasks are in wave 1. The stand-ins StartRule's acceptance tests share with StartTeam's tests are pinned in both test-writer interfaces, so the two tasks meet without depending on each other.

## 🧐 Assumptions

- UC-F9-04 reads the changed files of every open pull request, but the Git host interface lists no operation that gives them and the pull request model holds none. The plan has to add the smallest read needed to the interface and its adapters, outside the folders of the roadmap row, for the person to approve.
- UC-F9-04 publishes areas and plan files as a comment on the item (Proposed), but the project-management tool interface lists no operation that writes or reads a comment. The same applies: the plan adds the smallest one needed, for the person to approve.
- The publishing as a comment, the refusal when the host or the tool is unreachable and the comment that `--force` leaves are marked Proposed in UC-F9-04 and BR-F9-04, and are followed as written until the owner says otherwise.
- UC-F9-04 caches the result for 30 seconds in a clone (Proposed) and limits a start to two calls per adapter with a page of 100 items. The roadmap row names neither, so no cache is planned, and the call limit is kept as a design note and not as an acceptance criterion.
- The roadmap row lists only the start rule folder and its tests, so the wiring of `--force` and of `hscaffold ticket next` into commands is taken as already built by P5, and only the rule they call changes.
- UC-F9-04 steps 5 and 8 are Proposed. They are followed as written: the start rule publishes a ticket's areas and plan files as a comment on its board item, and reads the other people's records from theirs.
- The project-management interface gains the smallest operations that need: an optional `comment` and `comments`, which degrade by default like `assignee`. They are not added to `OPERATIONS`, so no existing adapter or contract changes.
- The Git host interface has no read of a pull request's changed files, so the start rule reads them through Git in the person's own clone (fetch, then diff of base...head on the remote). The interface stays unchanged.
- The team condition is active only when `harness.yaml` has a team section. Without one, every verdict of the start rule is what it was before.
- An unreachable host or tool, an unreadable record or unreadable changed files refuse the start with the reason. This is the most conservative choice (TKT-8).
- `tests/module/ticket/start/rule/rule/` is at the folder limit, so the new acceptance tests go in its sub-folder `team/`.
- The stand-ins `StandInGitHost` and `StandInBoardTool` are written by the StartTeam test task (K03) and imported by the StartRule acceptance tests (K04). Both tasks are in wave 1, as TKT-4 requires, so their interface is pinned in both tasks. K04's tests may fail on the import of the stand-ins until wave 1 is integrated.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K09](#k09), [K10](#k10) | 3 of 3 |
| 3 | [K08](#k08), [K11](#k11) | 2 of 2 |
| 4 | [K12](#k12), [K14](#k14) | 2 of 2 |
| 5 | [K13](#k13) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: changed files of an open pull request read through Git | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests: the published record of a ticket's areas and plan files | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests: StartTeam reads every person's open tickets, pull requests and records | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests: the start rule refuses overlaps with another person's ticket or pull request | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests: the optional comment operations of the project-management interface | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K06](#k06) Tests: GitHub Projects writes and reads the comments of an issue | 🧪 test-writer | none | [K08](#k08) |
| 2 | [K07](#k07) Add the optional comment operations to the project-management interface | 🐍 implementer | [K05](#k05) | [K08](#k08), [K11](#k11), [K14](#k14) |
| 2 | [K09](#k09) Read the changed files of an open pull request through Git | 🐍 implementer | [K01](#k01) | [K11](#k11) |
| 2 | [K10](#k10) Write and read the published record of a ticket's areas and plan files | 🐍 implementer | [K02](#k02) | [K11](#k11) |
| 3 | [K08](#k08) GitHub Projects: write and read the comments of an issue over REST | 🐍 implementer | [K06](#k06), [K07](#k07) | [K14](#k14) |
| 3 | [K11](#k11) StartTeam: read every person's open tickets, pull requests and records | 🐍 implementer | [K03](#k03), [K07](#k07), [K09](#k09), [K10](#k10) | [K12](#k12) |
| 4 | [K12](#k12) StartRule: hold a ticket against every person's open tickets and pull requests | 🐍 implementer | [K04](#k04), [K11](#k11) | [K13](#k13) |
| 4 | [K14](#k14) Documents: the comment operations of the project-management interface and of GitHub Projects | 📝 doc-writer | [K07](#k07), [K08](#k08) | none |
| 5 | [K13](#k13) README of module/ticket: the start rule across every person's tickets | 📝 doc-writer | [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: changed files of an open pull request read through Git"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the published record of a ticket's areas and plan files"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: StartTeam reads every person's open tickets, pull requests and records"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the start rule refuses overlaps with another person's ticket or pull request"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the optional comment operations of the project-management interface"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: GitHub Projects writes and reads the comments of an issue"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Add the optional comment operations to the project-management interface"]:::implementer
    K09["K09 · 🐍 implementer<br/>Read the changed files of an open pull request through Git"]:::implementer
    K10["K10 · 🐍 implementer<br/>Write and read the published record of a ticket's areas and plan files"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>GitHub Projects: write and read the comments of an issue over REST"]:::implementer
    K11["K11 · 🐍 implementer<br/>StartTeam: read every person's open tickets, pull requests and records"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>StartRule: hold a ticket against every person's open tickets and pull requests"]:::implementer
    K14["K14 · 📝 doc-writer<br/>Documents: the comment operations of the project-management interface and of GitHub Projects"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>README of module/ticket: the start rule across every person's tickets"]:::doc_writer
  end
  K05 --> K07
  K01 --> K09
  K02 --> K10
  K06 --> K08
  K07 --> K08
  K03 --> K11
  K07 --> K11
  K09 --> K11
  K10 --> K11
  K04 --> K12
  K11 --> K12
  K07 --> K14
  K08 --> K14
  K12 --> K13
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: changed files of an open pull request read through Git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/team/change/test_change.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/team/change -n 2` collects the tests and fails only because `hscaffold.module.ticket.start.rule.team.change.change` does not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `PullRequestChanges`, which reads the files an open pull request changes through Git in the person's own clone. UC-F9-04 step 4 says the start rule reads the changed files of every open pull request. The Git host interface has no such operation, so they are read from the clone's remote. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), the repository layout (docs/specs/03-technical/repository-layout.md), and Platforms (docs/specs/05-non-functional/platforms.md). One class, `TestPullRequestChanges`, in `tests/module/ticket/start/rule/team/change/test_change.py`. Use real Git and no mocks. Build a bare remote in `tmp_path` and a clone with a commit on `develop`. Push a branch `feature/T1.02` that adds `src/a.py` and changes `README.md`, then build a `PullRequest(number=7, address="https://example.test/pr/7", head="feature/T1.02", base="develop")`. Run the coroutine with `asyncio.run`: no async test, no pytest-asyncio. Cover these cases. The changed paths are given sorted and in POSIX form. A head that changes nothing gives `[]`. A head missing on the remote gives `None` and logs one WARNING. A clone with no remote gives `None`. The paths are POSIX even for a nested folder (`src/x/y.py`), so the verdicts are the same on every platform. Name the tests as sentences. Follow the Tests section of AGENT.md: no `__init__.py`, no docstrings needed, `from __future__ import annotations` first. The module does not exist yet, so the tests must fail only on its import.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.change.change` (file `src/hscaffold/module/ticket/start/rule/team/change/change.py`).

class PullRequestChanges  (no base class; it logs)
    REMOTE: ClassVar[str] = "origin"
    GIT_EXECUTABLE: ClassVar[str] = "git"
    GIT_TIMEOUT_S: ClassVar[int] = 120
    root: Path
    logger: Logger

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    async def files(self, request: PullRequest) -> Optional[List[str]]

- `request` is `hscaffold.model.extension.adapter.git.pull.request.request.PullRequest`, which has the fields number, address, head, base, state, draft, labels, checks and approvals.
- `files` runs Git in `root`, each invocation through `hscaffold.core.git.command.factory.factory.GitCommandFactory(GIT_EXECUTABLE, arguments, root, GIT_TIMEOUT_S).create()`, then `await command.execute()`, then it reads `command.exit_code` and `command.stdout` (bytes). The invocations are:
  1. `["fetch", "--quiet", "--no-tags", REMOTE, "+refs/heads/<base>:refs/remotes/<REMOTE>/<base>", "+refs/heads/<head>:refs/remotes/<REMOTE>/<head>"]`
  2. `["diff", "--name-only", "<REMOTE>/<base>...<REMOTE>/<head>"]`
- It returns the changed paths: stripped, POSIX (`/`), unique and sorted. It returns `[]` when the head changes nothing.
- It returns `None` and never raises in three cases: Git cannot start or times out (`hscaffold.core.git.exception.SEGitError` is caught), the fetch exits non-zero, or the diff exits non-zero (an unknown head or base, or no remote). Each case logs one WARNING that names only the pull request number.

### <a id="k02"></a>K02: Tests: the published record of a ticket's areas and plan files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/team/publication/test_publication.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/team/publication -n 2` collects the tests and fails only because `hscaffold.module.ticket.start.rule.team.publication.publication` does not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `StartPublication`. It writes the comment body that publishes a ticket's areas and plan files on its board item, and reads it back from an item's comments. UC-F9-04 steps 5 and 8 (Proposed, followed as written) say this. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), and Platforms (docs/specs/05-non-functional/platforms.md). One class, `TestStartPublication`, in `tests/module/ticket/start/rule/team/publication/test_publication.py`. Cover these cases:
- the body holds the marker, the heading and one path line per path, sorted and unique;
- a Windows path with backslashes is written with `/`;
- `paths` gives back what `body` wrote, so the round trip holds;
- the last record of the ticket wins over an older one;
- a record of another ticket is ignored, and so is an ordinary comment;
- no record gives `None`;
- a record with no path gives `[]`.
Use `pytest.mark.parametrize` for cases of the same behaviour. Follow the Tests section of AGENT.md. The module does not exist yet, so the tests must fail only on its import.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.publication.publication` (file `src/hscaffold/module/ticket/start/rule/team/publication/publication.py`).

class StartPublication  (no base class; it logs)
    MARKER: ClassVar[str] = "&lt;!-- hscaffold-start: {ticket} -->"
    HEADING: ClassVar[str] = "The areas and plan files of {ticket}, published by its start rule:"
    PATH_LINE: ClassVar[str] = "- `{path}`"
    logger: Logger

    def __init__(self, logger: Optional[Logger] = None) -> None
    def body(self, ticket_id: str, paths: Sequence[str]) -> str
    def paths(self, ticket_id: str, comments: Sequence[str]) -> Optional[List[str]]

- `body` gives these lines, joined with `"\n"`, with a trailing `"\n"`: `MARKER.format(ticket=ticket_id)`, `""`, `HEADING.format(ticket=ticket_id)`, `""`, then one `PATH_LINE.format(path=p)` per path. Before they are written, the paths have backslashes turned into `/`, are stripped, lose any empty one, and are made unique and sorted. With no path, the body is the marker, the blank line, the heading and the trailing newline.
- `paths` takes `comments` in the tool's order, oldest first. The record is the LAST comment whose first non-empty line, stripped, equals `MARKER.format(ticket=ticket_id)`. It returns the paths of the record's lines that match `PATH_LINE`, sorted. A record with no path line gives `[]`. It returns `None` when no comment is a record of that ticket, and a record of another ticket is not one. It never raises.

### <a id="k03"></a>K03: Tests: StartTeam reads every person's open tickets, pull requests and records

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/team/stand_in_host.py`
- `tests/module/ticket/start/rule/team/stand_in_tool.py`
- `tests/module/ticket/start/rule/team/team/helpers.py`
- `tests/module/ticket/start/rule/team/team/test_read.py`
- `tests/module/ticket/start/rule/team/team/test_publish.py`
- `tests/module/ticket/start/rule/team/team/test_forced.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/team/team -n 2` collects the tests and fails only because `hscaffold.module.ticket.start.rule.team.team` does not exist yet. The stand-in modules import cleanly and follow the pinned "Stand-ins" interface. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `StartTeam`, the condition of the start rule that spans every person's tickets.

Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md), the Git host interface (docs/technical/interfaces/git-host.md), the project-management tool interface (docs/technical/interfaces/pm-tool.md), and Security (docs/specs/05-non-functional/security.md).

**Stand-ins.** Write two, exactly as the interface section "Stand-ins" pins them. Another task of this wave writes StartRule's acceptance tests on them at the same time, from that same pinned text, so do not change their names, attributes or behaviour. Keep them real objects: no `unittest.mock`.
- `tests/module/ticket/start/rule/team/stand_in_host.py` holds `StandInGitHost(GitHostAdapter)`. It serves a settable list of `PullRequest` from `list_pull_requests`, or a `Degradation`, or raises `SEGitHostUnreachableError` when it is told the host is off. It records its calls in `calls: List[str]`. You may subclass the existing `tests/module/ticket/assignee/host/stand_in_host.py` if it fits, without changing that file.
- `tests/module/ticket/start/rule/team/stand_in_tool.py` holds `StandInBoardTool(ProjectToolAdapter)`. It holds `BoardItem`s and the comments of each item (`Dict[str, List[str]]`). Its `list_items`, `comment` and `comments` raise `SEProjectToolUnreachableError` when it is told the tool is off. It can be told to degrade `comment` or `comments`. Several rules may share one instance, as the board two clones share. You may subclass `tests/extension/adapter/pm/stub_pm_tool.py`, read only.
- Name the classes so that no two classes of one folder differ only in their last word.

**Fixtures.** `helpers.py` builds configs with `tests.module.ticket.run.helpers.a_config`. It also builds items, accounts (`ToolAccount(id=..., display_name="Ana")`), pull requests, and a bare remote plus a clone with a pushed branch for the `PullRequestChanges` reads. Inject `host=`, `tool=` and, where Git is not the subject, a real `PullRequestChanges` on a real clone.

**Test files.**
- `test_read.py`, class `TestStartTeamRead`:
  - another person's Running, Planned or In review item with a published record becomes a holder `"T1.02 of Ana"` with its paths, and In review still counts (AC5);
  - a Done or closed item is ignored;
  - an item held by the person starting (the same assignee as the ticket's own item) is ignored;
  - an unassigned item is ignored;
  - `owners` maps another person's tickets to their names;
  - an open pull request becomes a holder `"open pull request #7"` with its changed files;
  - the ticket's own pull request (head `feature/T1.01`) is left out, and so is that of one of the person's own tickets;
  - an unreachable tool gives `[UNREACHABLE_REASON.format(place=TOOL_PLACE)]`, and an unreachable host the one with `HOST_PLACE` (AC7);
  - an unreadable record gives `UNREAD_RECORD_REASON`;
  - unreadable changed files give `UNREAD_PULL_REASON`;
  - `project-management.tool: none` builds no tool, reads only the pull requests and adds `NOT_VISIBLE_NOTE` to `notes` (AC10);
  - a degraded `list_pull_requests` reads nothing from the host and refuses nothing;
  - no reason or note holds an email or a token.
- `test_publish.py`, class `TestStartTeamPublish`:
  - the record is commented once on the ticket's own item;
  - publishing twice with the same paths comments once (idempotent, TKT-23);
  - a missing own item, a degraded `comment` and an unreachable tool each give `UNPUBLISHED_REASON` (AC8);
  - a `none` tool gives `None` and comments nothing.
- `test_forced.py`, class `TestStartTeamForced`:
  - each other person's ticket named in a reason gets one `FORCED_COMMENT` on its item, and the method returns those tickets, sorted (AC9);
  - a ticket not named gets nothing;
  - a failed comment is skipped and logged at WARNING;
  - a `none` tool gives `[]`.

Run coroutines with `asyncio.run`. Follow the Tests section of AGENT.md. The module does not exist yet, so the tests must fail only on its import.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.team` (file `src/hscaffold/module/ticket/start/rule/team/team.py`).

class StartTeam  (no base class; it logs)
    TICKET_HOLDER: ClassVar[str] = "{ticket} of {person}"
    PULL_HOLDER: ClassVar[str] = "open pull request #{number}"
    PREREQUISITE_REASON: ClassVar[str] = "Prerequisite {ticket} of {person} is not done."
    UNREACHABLE_REASON: ClassVar[str] = "The {place} cannot be reached, so the start is refused."
    HOST_PLACE: ClassVar[str] = "Git host"
    TOOL_PLACE: ClassVar[str] = "project-management tool"
    UNREAD_PULL_REASON: ClassVar[str] = "The changed files of open pull request #{number} cannot be read, so the start is refused."
    UNREAD_RECORD_REASON: ClassVar[str] = "The record of {ticket} cannot be read from its item, so the start is refused."
    UNPUBLISHED_REASON: ClassVar[str] = "The areas and plan files of {ticket} cannot be published on its item, so the start is refused."
    NOT_VISIBLE_NOTE: ClassVar[str] = "Other people's local work is not visible: only the pull requests the Git host shows are read."
    FORCED_COMMENT: ClassVar[str] = "{ticket} of {person} was started with --force although it overlaps this ticket: {reasons}"
    UNKNOWN_PERSON: ClassVar[str] = "the person starting"
    root: Path
    config: HarnessConfig
    host: Optional[GitHostAdapter]
    tool: Optional[ProjectToolAdapter]
    changes: PullRequestChanges
    publication: StartPublication
    holders: List[Tuple[str, List[str]]]
    owners: Dict[str, str]
    notes: List[str]
    person: Optional[str]
    logger: Logger

    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None
    def owner(self, ticket_id: str) -> Optional[str]
    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]
    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]
    async def read(self, ticket_id: str) -> List[str]

Imports it builds on:
- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`. `config.project_management.tool` is a `hscaffold.model.core.config.pm.enums.ProjectManagementTool`, and `NONE` means no tool.
- `GitHostAdapter`: `hscaffold.extension.adapter.git.host`. Its `list_pull_requests(PullRequestState.OPEN)` returns `Union[List[PullRequest], Degradation]` and may raise `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).
- `ProjectToolAdapter`: `hscaffold.extension.adapter.pm.tool`. Its `list_items() -> List[BoardItem]`, `comment(tool_id: str, body: str) -> Optional[Degradation]` and `comments(tool_id: str) -> Union[List[str], Degradation]` may raise `SEProjectToolError` (`hscaffold.model.extension.adapter.pm.exception`).
- `BoardItem` has roadmap_id, tool_id, column (`Optional[TicketState]`), closed and assignee (`Optional[ToolAccount]` with id and display_name). `TicketState` is `hscaffold.model.extension.adapter.pm.enums.TicketState`.
- `PullRequestChanges` (`hscaffold.module.ticket.start.rule.team.change.change`): `async files(request: PullRequest) -> Optional[List[str]]`.
- `StartPublication` (`hscaffold.module.ticket.start.rule.team.publication.publication`): `body(ticket_id, paths) -> str` and `paths(ticket_id, comments) -> Optional[List[str]]`.
- The lookup is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`.

`__init__`
- It calls out to nothing. `changes` defaults to `PullRequestChanges(root)` and `publication` to `StartPublication()`.
- A host or tool left `None` is built by `read` at first use: `AdapterLookup().git_host(config)` and `AdapterLookup().project_tool(config)`.
- The tool is never built when `config.project_management.tool is ProjectManagementTool.NONE`.

`read`
- It first empties holders, owners, notes, person and the items it remembers.
- Tool (unless NONE):
  - It calls `list_items()`. On `SEProjectToolError` it logs a WARNING and returns `[UNREACHABLE_REASON.format(place=TOOL_PLACE)]` at once.
  - The own item is the one with `roadmap_id == ticket_id`. `person` is its assignee's `display_name`, or `None`.
  - Another person's item is one with `roadmap_id != ticket_id`, not closed, `column` not `TicketState.DONE`, and an assignee whose id differs from the own item's assignee id. With no own item, or an unassigned one, every assigned item counts.
  - For each such item, `owners[roadmap_id] = assignee.display_name`.
  - When the item has a `tool_id`, it calls `tool.comments(tool_id)`. A `Degradation` or an `SEProjectToolError` adds `UNREAD_RECORD_REASON.format(ticket=roadmap_id)`. Otherwise `publication.paths(roadmap_id, comments)` is read, and a result that is not `None` adds the holder `(TICKET_HOLDER.format(ticket=roadmap_id, person=name), paths)`.
- Tool NONE: it adds `NOT_VISIBLE_NOTE` to notes.
- Host:
  - It calls `list_pull_requests(PullRequestState.OPEN)`. `SEGitHostError` adds `UNREACHABLE_REASON.format(place=HOST_PLACE)`. A `Degradation` reads nothing and is logged at DEBUG.
  - It leaves out each pull request whose `head.rsplit("/", 1)[-1]` is `ticket_id`, or a roadmap id of an item held by the own item's assignee.
  - For every other pull request it awaits `changes.files(pr)`. `None` adds `UNREAD_PULL_REASON.format(number=pr.number)`. Otherwise it adds the holder `(PULL_HOLDER.format(number=pr.number), files)`.
- holders are sorted by label. It returns the refusal reasons, the tool's first and then the host's, `[]` when everything was read.

`owner`
- It gives `owners.get(ticket_id)` from the last `read`.

`publish`
- Call it after `read`.
- Tool NONE: it returns `None` and writes nothing.
- No own item, or an own item without a `tool_id`: it returns `UNPUBLISHED_REASON.format(ticket=ticket_id)`.
- When `publication.paths(ticket_id, tool.comments(tool_id))` already equals the sorted paths, it returns `None` without writing. A degraded read of the comments is no match.
- Otherwise it calls `tool.comment(tool_id, publication.body(ticket_id, paths))`. A `Degradation` or an `SEProjectToolError` returns `UNPUBLISHED_REASON` (logged at WARNING). Success logs INFO and returns `None`.

`forced`
- Call it after `read`.
- For each ticket of `owners` whose `TICKET_HOLDER` label is a substring of any reason, and whose item has a `tool_id`, it comments `FORCED_COMMENT.format(ticket=ticket_id, person=person or UNKNOWN_PERSON, reasons=" ".join(reasons))`.
- A `Degradation` or an `SEProjectToolError` is logged at WARNING and skipped.
- It returns the tickets commented, sorted. Tool NONE gives `[]`.

What it logs and prints
- Reasons, notes and logs name only tickets, paths, pull request numbers and display names: never an email or a token.

Stand-ins (test modules, written by this task, imported by StartRule's acceptance tests):

Module `tests.module.ticket.start.rule.team.stand_in_host` (file `tests/module/ticket/start/rule/team/stand_in_host.py`).
class StandInGitHost(GitHostAdapter)
    pull_requests: List[PullRequest]   (starts as [])
    degradation: Optional[Degradation]   (starts as None; the Degradation type the Git host interface returns)
    reachable: bool   (starts as True)
    calls: List[str]   (starts as [])
    def __init__(self) -> None   (it passes its base whatever the base needs)
    def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
- `list_pull_requests` appends "list_pull_requests" to `calls`, raises `SEGitHostUnreachableError` when `reachable` is False, returns `degradation` when it is set, and otherwise a copy of `pull_requests`.
- The other abstract operations of `GitHostAdapter` are implemented without calling out.

Module `tests.module.ticket.start.rule.team.stand_in_tool` (file `tests/module/ticket/start/rule/team/stand_in_tool.py`).
class StandInBoardTool(ProjectToolAdapter)
    items: List[BoardItem]   (starts as [])
    item_comments: Dict[str, List[str]]   (tool_id to bodies, oldest first; starts as {})
    reachable: bool   (starts as True)
    degraded: Set[str]   (operation names among "comment" and "comments"; starts as empty)
    calls: List[str]   (starts as [])
    def __init__(self) -> None   (it passes its base whatever the base needs)
    def list_items(self) -> List[BoardItem]
    def comment(self, tool_id: str, body: str) -> Optional[Degradation]
    def comments(self, tool_id: str) -> Union[List[str], Degradation]
- Each of the three appends its name to `calls` and raises `SEProjectToolUnreachableError` when `reachable` is False.
- `comment` returns a `Degradation` when "comment" is in `degraded`; otherwise it appends `body` to `item_comments[tool_id]` and returns None.
- `comments` returns a `Degradation` when "comments" is in `degraded`; otherwise a copy of `item_comments.get(tool_id, [])`.
- `list_items` returns a copy of `items`. The other abstract operations of `ProjectToolAdapter` are implemented without calling out.

### <a id="k04"></a>K04: Tests: the start rule refuses overlaps with another person's ticket or pull request

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/rule/team/conftest.py`
- `tests/module/ticket/start/rule/rule/team/helpers.py`
- `tests/module/ticket/start/rule/rule/team/test_prerequisite.py`
- `tests/module/ticket/start/rule/rule/team/test_force.py`
- `tests/module/ticket/start/rule/rule/team/lock/test_ticket.py`
- `tests/module/ticket/start/rule/rule/team/lock/test_pull.py`
- `tests/module/ticket/start/rule/rule/team/lock/test_plain.py`
- `tests/module/ticket/start/rule/rule/team/refusal/test_unreachable.py`
- `tests/module/ticket/start/rule/rule/team/refusal/test_publish.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/rule/team -n 2` collects the tests and fails only on the team behaviour `StartRule` does not have yet, or on the import of the stand-in and `StartTeam` modules other tasks of this wave write. `uv run pytest tests/module/ticket/start/rule -n 2` still passes for every other test. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the acceptance tests of T6.10 on `StartRule` with its team condition.

Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), D52 (docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md), Security (docs/specs/05-non-functional/security.md) and Platforms (docs/specs/05-non-functional/platforms.md).

`tests/module/ticket/start/rule/rule/` is at the folder limit (5 of 5), so every new test goes in its new sub-folder `team/`.

**Reuse.** Import these and change none of them:
- the stand-ins `StandInGitHost` (`tests/module/ticket/start/rule/team/stand_in_host.py`) and `StandInBoardTool` (`tests/module/ticket/start/rule/team/stand_in_tool.py`). Another task of this same wave writes them, so they may not exist in your worktree yet. Write against their pinned interface, the "Stand-ins" section of your interface, and never create or change those files;
- `tests/module/ticket/start/rule/rule/helpers.py` (`a_repository`, `write_plan`, `a_row`, `judge`, `a_rule`, `TICKET`, `OTHER`).

**Fixtures.** `helpers.py` and `conftest.py` set up two clones of one bare remote, with person A and person B each using their own clone. They share one `StandInBoardTool` and one `StandInGitHost`. Build each rule as `StartRule(root, config, limit=..., team=StartTeam(root, config, host=host, tool=tool))`, where the config carries the languages the test needs (the Python pack for the mergeable cases).

**Test files.** One `Test<Subject>` class per file.
- `lock/test_ticket.py`:
  - AC1: A's ticket `T1.02` is Running and was published on `src/hscaffold/x/`, and B starts `T1.01` whose plan lists a file under it. The verdict is HELD with `FILE_REASON` naming the path and `"T1.02 of Ana"`.
  - AC2: B's ticket on another folder, its prerequisites done, is READY.
  - AC5: A's ticket In review still refuses B.
  - A Done item does not refuse.
  - AC11: the same fixtures with Windows-style backslash paths in the published record give the same verdict.
- `lock/test_pull.py`:
  - AC3: A's open pull request changes a file that is not mergeable and is in B's plan. B's verdict names `"open pull request #7"`.
  - AC4: the pull request shares only `pyproject.toml` (Python pack) with B's plan, and B is READY.
- `lock/test_plain.py`, AC10: with `project-management.tool: none` and a plain host, only the pull requests are read, `rule.notes` holds `StartTeam.NOT_VISIBLE_NOTE`, and the ticket starts when nothing overlaps.
- `refusal/test_unreachable.py`, AC7: an unreachable host or tool gives HELD with `UNREACHABLE_REASON`, and never READY.
- `refusal/test_publish.py`, AC8:
  - an allowed start publishes the record on B's item;
  - a second judge does not publish again;
  - a failed write gives HELD with only `UNPUBLISHED_REASON`.
- `test_prerequisite.py`, AC6: B's ticket depends on A's ticket, which is not merged. B is HELD, and the reason is `StartTeam.PREREQUISITE_REASON` naming Ana.
- `test_force.py`, AC9:
  - `force(row, verdict)` after an overlap logs each reason at WARNING, comments on A's item, publishes B's record and returns `[]`;
  - a failed publication returns `UNPUBLISHED_REASON`;
  - without a team, `force` returns `unforceable(verdict)`.
- Construction, in any of the files above:
  - a config without a team section gives `rule.team is None` and the old verdicts;
  - a config with a team section gives a `StartTeam` without calling out.

Also assert that no reason holds an email. Run coroutines with `asyncio.run`, through `judge` of the existing helpers. Follow the Tests section of AGENT.md.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.rule` (file `src/hscaffold/module/ticket/start/rule/rule.py`), class `StartRule`.

Unchanged: the ClassVars PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON = "Prerequisite {ticket} is not done.", UNMERGED_REASON, FILE_REASON = "{file} is held by {ticket}.", LIMIT_REASON and TICKETS_FOLDER, and the methods `shared` and `unforceable`.

Changed and added:
    team: Optional[StartTeam]
    notes: List[str]

    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None, logger: Optional[Logger] = None) -> None
    def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]
    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict   (signature unchanged)

`__init__`
- A given `team` is always used.
- When `team` is None and `config.team is not None`, `self.team = StartTeam(root, config)`, which calls out to nothing when it is built.
- When `config.team` is None and no team is given, `self.team = None`: there is no team condition and every verdict is what it was before.
- `notes` starts as `[]`.

`judge`, with a team, in the branch where the plan exists and is approved:
1. After the local file locks, and before LIMIT_REASON, it extends the reasons with `await self.team.read(row.id)`, then sets `self.notes = list(self.team.notes)`.
2. Each prerequisite that is not done gives `StartTeam.PREREQUISITE_REASON.format(ticket=name, person=p)` when `self.team.owner(name)` gives a person `p`, and `PREREQUISITE_REASON.format(ticket=name)` otherwise.
3. The own paths are the sorted, unique union of the plan's files and the areas of the row. The areas are the paths between backticks in `row.where`, found with `hscaffold.module.ticket.plan.fact.fact.PlannerFacts.WHERE_PATH`, with backslashes turned into `/`. It adds the reasons of `self._locks(own_paths, self.team.holders)`, which are `FILE_REASON` with the holder label as `{ticket}`: "T1.02 of Ana" or "open pull request #7". The mergeable files are left out as for local holders (D52). A team holder that shares only mergeable files does not change the place.
4. When no reason at all remains, it calls `self.team.publish(row.id, own_paths)`. A result that is not `None` makes the verdict HELD with that one reason. Otherwise the verdict is READY.

`judge`, without a team, is unchanged, and `notes` stays `[]`.

`force`
- Call it after `judge` of the same row. It logs each reason of the verdict at WARNING.
- With a team, it calls `self.team.forced(row.id, verdict.reasons)`, then `self.team.publish(row.id, own_paths)`. It returns `self.unforceable(verdict)`, plus the unpublished reason when the publication fails. `[]` means the ticket starts on the person's word.
- Without a team, it returns `self.unforceable(verdict)`.

StartTeam (`hscaffold.module.ticket.start.rule.team.team`), which this builds on:
    TICKET_HOLDER = "{ticket} of {person}"
    PULL_HOLDER = "open pull request #{number}"
    PREREQUISITE_REASON = "Prerequisite {ticket} of {person} is not done."
    UNREACHABLE_REASON = "The {place} cannot be reached, so the start is refused."
    HOST_PLACE = "Git host"
    TOOL_PLACE = "project-management tool"
    UNPUBLISHED_REASON = "The areas and plan files of {ticket} cannot be published on its item, so the start is refused."
    NOT_VISIBLE_NOTE = "Other people's local work is not visible: only the pull requests the Git host shows are read."
    holders: List[Tuple[str, List[str]]]
    owners: Dict[str, str]
    notes: List[str]

    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None
    def owner(self, ticket_id: str) -> Optional[str]
    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]
    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]
    async def read(self, ticket_id: str) -> List[str]

Stand-ins (test modules written by another test-writer task of this wave, imported here, never changed here):

Module `tests.module.ticket.start.rule.team.stand_in_host` (file `tests/module/ticket/start/rule/team/stand_in_host.py`).
class StandInGitHost(GitHostAdapter)
    pull_requests: List[PullRequest]   (starts as [])
    degradation: Optional[Degradation]   (starts as None; the Degradation type the Git host interface returns)
    reachable: bool   (starts as True)
    calls: List[str]   (starts as [])
    def __init__(self) -> None   (it passes its base whatever the base needs)
    def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
- `list_pull_requests` appends "list_pull_requests" to `calls`, raises `SEGitHostUnreachableError` when `reachable` is False, returns `degradation` when it is set, and otherwise a copy of `pull_requests`.
- The other abstract operations of `GitHostAdapter` are implemented without calling out.

Module `tests.module.ticket.start.rule.team.stand_in_tool` (file `tests/module/ticket/start/rule/team/stand_in_tool.py`).
class StandInBoardTool(ProjectToolAdapter)
    items: List[BoardItem]   (starts as [])
    item_comments: Dict[str, List[str]]   (tool_id to bodies, oldest first; starts as {})
    reachable: bool   (starts as True)
    degraded: Set[str]   (operation names among "comment" and "comments"; starts as empty)
    calls: List[str]   (starts as [])
    def __init__(self) -> None   (it passes its base whatever the base needs)
    def list_items(self) -> List[BoardItem]
    def comment(self, tool_id: str, body: str) -> Optional[Degradation]
    def comments(self, tool_id: str) -> Union[List[str], Degradation]
- Each of the three appends its name to `calls` and raises `SEProjectToolUnreachableError` when `reachable` is False.
- `comment` returns a `Degradation` when "comment" is in `degraded`; otherwise it appends `body` to `item_comments[tool_id]` and returns None.
- `comments` returns a `Degradation` when "comments" is in `degraded`; otherwise a copy of `item_comments.get(tool_id, [])`.
- `list_items` returns a copy of `items`. The other abstract operations of `ProjectToolAdapter` are implemented without calling out.

### <a id="k05"></a>K05: Tests: the optional comment operations of the project-management interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/pm/test_comment.py`

**Done when:** `uv run pytest tests/extension/adapter/pm/test_comment.py -n 2` collects the tests and fails only because `ProjectToolAdapter` has no `comment` or `comments` yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the two optional operations the project-management tool interface gains. `comment` writes a comment on an item and `comments` reads them. The start rule publishes the areas and plan files of a ticket as a comment on its item (UC-F9-04, Proposed, followed as written). They are concrete methods of `ProjectToolAdapter` that degrade by default, like `assignee`. They are not added to `OPERATIONS`, so no existing adapter, contract or test changes. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), and the project-management tool interface (docs/technical/interfaces/pm-tool.md). One class, `TestProjectToolAdapterComment`, in `tests/extension/adapter/pm/test_comment.py`, on `tests.extension.adapter.pm.stub_pm_tool.StubPmToolAdapter` (read only). Cover these cases:
- `comment` returns a `Degradation` with `adapter == "stub"`, `operation == "comment"` and a reason and an instead that are not empty;
- `comments` does the same with `operation == "comments"`;
- each logs one WARNING;
- neither is abstract;
- neither is in `ProjectToolAdapter.OPERATIONS` nor in `CONTRACT.operations`.
Follow the Tests section of AGENT.md.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.pm.tool`, class `ProjectToolAdapter(ABC)`. It gains two concrete (not abstract) public methods under "Publicly Exposed Methods", after `assignee`:

    def comment(self, tool_id: str, body: str) -> Optional[Degradation]
    def comments(self, tool_id: str) -> Union[List[str], Degradation]

- `Degradation` is `hscaffold.model.extension.adapter.pm.degradation.degradation.Degradation`.
- The default `comment` returns `self._degrade("comment", "The adapter cannot write a comment on an item", "Write the comment on the item by hand")`.
- The default `comments` returns `self._degrade("comments", "The adapter cannot read the comments of an item", "Read the comments of the item by hand")`.
- They are NOT added to `OPERATIONS` or `CONTRACT`: they are optional operations with a degrading default, as `assignee` is.
- An adapter that implements them returns `None` from `comment` once the comment is written, and from `comments` the bodies, oldest first. It raises `SEProjectToolError` subclasses on a failed call.

### <a id="k06"></a>K06: Tests: GitHub Projects writes and reads the comments of an issue

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/contract/pm/github/comment/test_comment.py`
- `tests/contract/pm/github/recording/board.py`
- `tests/contract/pm/github/recording/api.py`

**Done when:** `uv run pytest tests/contract/pm/github/comment -n 2` collects the tests and fails only because `GitHubProjectAdapter` does not override `comment` or `comments` yet. `uv run pytest tests/contract/pm -n 2` passes for every other test. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the contract tests of `comment` and `comments` on the GitHub Projects adapter. The start rule publishes a ticket's areas and plan files as a comment on its item, reads the other people's records from theirs, and leaves a comment on a forced overlap (UC-F9-04, BR-F9-04, Proposed, followed as written). Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), the project-management tool interface (docs/technical/interfaces/pm-tool.md), and Security (docs/specs/05-non-functional/security.md). `tests/contract/pm/github/` already holds five test files, so the new one goes in the sub-folder `comment/`. One class, `TestGitHubProjectAdapterComment`, using the fixtures of `tests/contract/pm/github/conftest.py` (`github_adapter`, `recorded_api`), which stays as it is. Extend the recorded API so that it serves the REST comment endpoints of an issue: `RepositoryBoard.rest` in `recording/board.py`, plus a `comments(issue_id)` accessor or a `seed_comment(issue_id, body)` seeder in `recording/api.py` and `board.py`. The endpoints are POST and GET `/repos/{owner}/{repository}/issues/{number}/comments`, with `per_page` and `page` paging. Keep every existing answer unchanged. Cover these cases:
- a written comment reads back;
- the comments come oldest first;
- more than 100 comments are paged;
- an unknown issue id raises `SEProjectToolRefusedError`;
- a failed call (`recorded_api.fail_next`) raises an `SEProjectToolError` subclass;
- the logs never hold the token.
Follow the Tests section of AGENT.md. Run the whole `tests/contract/pm/github` folder to check that the recording still serves the existing tests.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.pm.github.github`, class `GitHubProjectAdapter(ProjectToolAdapter)`. It gains:

    COMMENTS_PAGE: ClassVar[int] = 100

    def comment(self, tool_id: str, body: str) -> Optional[Degradation]
    def comments(self, tool_id: str) -> Union[List[str], Degradation]

`comment`
- It reads the issue with `self._node("comment", tool_id)`, which uses the Issue GraphQL document and its `number`, and takes owner and repository from `self._coordinates("comment")`.
- Then it calls `self._api("comment").rest("comment", "POST", f"/repos/{owner}/{repository}/issues/{number}/comments", {"body": body})`, logs INFO and returns `None`.

`comments`
- It uses the same node and coordinates, with the operation `"comments"`.
- For page = 1, 2, ... it calls `rest("comments", "GET", f"/repos/{owner}/{repository}/issues/{number}/comments?per_page={COMMENTS_PAGE}&page={page}")`, until a page holds fewer than `COMMENTS_PAGE` entries.
- It returns the `body` of every comment, oldest first. An entry's missing body is read as `""`.

Both methods
- They raise `SEProjectToolRefusedError` when there is no such issue (raised by `_node`), and the `SEProjectToolError` subclasses `GitHubApiClient` raises on a failed call.
- They add no GraphQL document.
- The base `ProjectToolAdapter` defaults they override degrade, with the operation names "comment" and "comments". They are not in `OPERATIONS`.

### <a id="k07"></a>K07: Add the optional comment operations to the project-management interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K08](#k08), [K11](#k11), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/pm/tool.py`

**Done when:** `uv run pytest tests/extension/adapter/pm tests/contract/pm -n 2` passes. `uv run ruff check src/hscaffold/extension/adapter/pm/tool.py`, `uv run mypy src/hscaffold/extension/adapter/pm/tool.py` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Add `comment` and `comments` to `ProjectToolAdapter` as concrete methods that degrade by default, like `assignee`, without adding them to `OPERATIONS` or `CONTRACT`. TICKET.md's assumption asks for the smallest operation needed for the start rule to publish and read the records on the items (UC-F9-04, Proposed, followed as written). Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), and the project-management tool interface (docs/technical/interfaces/pm-tool.md). Place both under "Publicly Exposed Methods" after `assignee`, with Google docstrings (Args, Returns) in British English. Follow AGENT.md: typing from `typing`, no `|` union, lazy logging. The `_degrade` call does the WARNING log. Make `tests/extension/adapter/pm/test_comment.py` pass, and keep `tests/extension/adapter/pm/test_project_tool.py` and `tests/contract/pm` passing.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.pm.tool`, class `ProjectToolAdapter(ABC)`. It gains two concrete (not abstract) public methods under "Publicly Exposed Methods", after `assignee`:

    def comment(self, tool_id: str, body: str) -> Optional[Degradation]
    def comments(self, tool_id: str) -> Union[List[str], Degradation]

- `Degradation` is `hscaffold.model.extension.adapter.pm.degradation.degradation.Degradation`.
- The default `comment` returns `self._degrade("comment", "The adapter cannot write a comment on an item", "Write the comment on the item by hand")`.
- The default `comments` returns `self._degrade("comments", "The adapter cannot read the comments of an item", "Read the comments of the item by hand")`.
- They are NOT added to `OPERATIONS` or `CONTRACT`: they are optional operations with a degrading default, as `assignee` is.
- An adapter that implements them returns `None` from `comment` once the comment is written, and from `comments` the bodies, oldest first. It raises `SEProjectToolError` subclasses on a failed call.

### <a id="k09"></a>K09: Read the changed files of an open pull request through Git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/team/__init__.py`
- `src/hscaffold/module/ticket/start/rule/team/change/__init__.py`
- `src/hscaffold/module/ticket/start/rule/team/change/change.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/team/change -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start/rule/team`, `uv run mypy src/hscaffold/module/ticket/start/rule/team` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create the package `hscaffold.module.ticket.start.rule.team` (an empty `__init__.py`) and its sub-package `change` with `PullRequestChanges`. It reads the files an open pull request changes from the person's own clone (UC-F9-04 step 4). The Git host interface has no such read, so Git does it and the interface stays unchanged. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), the repository layout (docs/specs/03-technical/repository-layout.md), Platforms (docs/specs/05-non-functional/platforms.md) and Security (docs/specs/05-non-functional/security.md). Build each Git invocation only through `GitCommandFactory` (the runnable-factory and process-runnable conventions), and await `execute()`. Follow AGENT.md:
- the module layer may import `core` and `model`;
- Google docstrings with an Attributes section that lists the ClassVars;
- the logger is stored in the class and is the last constructor argument;
- DEBUG for each step and WARNING for each failure path, naming only the pull request number;
- no module-level code.
Make `tests/module/ticket/start/rule/team/change/test_change.py` pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.change.change` (file `src/hscaffold/module/ticket/start/rule/team/change/change.py`).

class PullRequestChanges  (no base class; it logs)
    REMOTE: ClassVar[str] = "origin"
    GIT_EXECUTABLE: ClassVar[str] = "git"
    GIT_TIMEOUT_S: ClassVar[int] = 120
    root: Path
    logger: Logger

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    async def files(self, request: PullRequest) -> Optional[List[str]]

- `request` is `hscaffold.model.extension.adapter.git.pull.request.request.PullRequest`, which has the fields number, address, head, base, state, draft, labels, checks and approvals.
- `files` runs Git in `root`, each invocation through `hscaffold.core.git.command.factory.factory.GitCommandFactory(GIT_EXECUTABLE, arguments, root, GIT_TIMEOUT_S).create()`, then `await command.execute()`, then it reads `command.exit_code` and `command.stdout` (bytes). The invocations are:
  1. `["fetch", "--quiet", "--no-tags", REMOTE, "+refs/heads/<base>:refs/remotes/<REMOTE>/<base>", "+refs/heads/<head>:refs/remotes/<REMOTE>/<head>"]`
  2. `["diff", "--name-only", "<REMOTE>/<base>...<REMOTE>/<head>"]`
- It returns the changed paths: stripped, POSIX (`/`), unique and sorted. It returns `[]` when the head changes nothing.
- It returns `None` and never raises in three cases: Git cannot start or times out (`hscaffold.core.git.exception.SEGitError` is caught), the fetch exits non-zero, or the diff exits non-zero (an unknown head or base, or no remote). Each case logs one WARNING that names only the pull request number.

### <a id="k10"></a>K10: Write and read the published record of a ticket's areas and plan files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/team/publication/__init__.py`
- `src/hscaffold/module/ticket/start/rule/team/publication/publication.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/team/publication -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start/rule/team/publication`, `uv run mypy src/hscaffold/module/ticket/start/rule/team/publication` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create `StartPublication` in the sub-package `publication` of `hscaffold.module.ticket.start.rule.team`. It writes the comment body that publishes a ticket's areas and plan files on its item, and reads the last record of a ticket from an item's comments (UC-F9-04 steps 5 and 8, Proposed, followed as written). The parent `team/__init__.py` belongs to another task of this wave. Do not create it: the package imports as a namespace portion until both are integrated. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md) and Platforms (docs/specs/05-non-functional/platforms.md). Follow AGENT.md:
- the texts are ClassVars, listed under Attributes;
- a Google docstring on every method;
- DEBUG logs for the decisions;
- no module-level code, no `|` union.
Make `tests/module/ticket/start/rule/team/publication/test_publication.py` pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.publication.publication` (file `src/hscaffold/module/ticket/start/rule/team/publication/publication.py`).

class StartPublication  (no base class; it logs)
    MARKER: ClassVar[str] = "&lt;!-- hscaffold-start: {ticket} -->"
    HEADING: ClassVar[str] = "The areas and plan files of {ticket}, published by its start rule:"
    PATH_LINE: ClassVar[str] = "- `{path}`"
    logger: Logger

    def __init__(self, logger: Optional[Logger] = None) -> None
    def body(self, ticket_id: str, paths: Sequence[str]) -> str
    def paths(self, ticket_id: str, comments: Sequence[str]) -> Optional[List[str]]

- `body` gives these lines, joined with `"\n"`, with a trailing `"\n"`: `MARKER.format(ticket=ticket_id)`, `""`, `HEADING.format(ticket=ticket_id)`, `""`, then one `PATH_LINE.format(path=p)` per path. Before they are written, the paths have backslashes turned into `/`, are stripped, lose any empty one, and are made unique and sorted. With no path, the body is the marker, the blank line, the heading and the trailing newline.
- `paths` takes `comments` in the tool's order, oldest first. The record is the LAST comment whose first non-empty line, stripped, equals `MARKER.format(ticket=ticket_id)`. It returns the paths of the record's lines that match `PATH_LINE`, sorted. A record with no path line gives `[]`. It returns `None` when no comment is a record of that ticket, and a record of another ticket is not one. It never raises.

### <a id="k08"></a>K08: GitHub Projects: write and read the comments of an issue over REST

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K07](#k07) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/pm/github/github.py`

**Done when:** `uv run pytest tests/contract/pm -n 2` passes. `uv run ruff check src/hscaffold/extension/adapter/pm/github/github.py`, `uv run mypy src/hscaffold/extension/adapter/pm/github/github.py` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Override `comment` and `comments` in `GitHubProjectAdapter` over the REST comments endpoints of an issue, so that a GitHub board carries the start rule's published records and its `--force` comments (UC-F9-04, BR-F9-04, Proposed, followed as written). Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), the project-management tool interface (docs/technical/interfaces/pm-tool.md), and Security (docs/specs/05-non-functional/security.md). Reuse `_node`, `_coordinates` and `_api(...).rest(...)`. Add no GraphQL document: `tests/contract/pm/github/query/test_document.py` counts them. Log INFO for a written comment and DEBUG for each page read, never the token or a body. Write Google docstrings with Args, Returns and Raises. Follow AGENT.md's class layout: the new public methods go under "Publicly Exposed Methods", sync, and `COMMENTS_PAGE` goes with the other ClassVars in the class's Attributes. Make `tests/contract/pm/github/comment/test_comment.py` pass.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.pm.github.github`, class `GitHubProjectAdapter(ProjectToolAdapter)`. It gains:

    COMMENTS_PAGE: ClassVar[int] = 100

    def comment(self, tool_id: str, body: str) -> Optional[Degradation]
    def comments(self, tool_id: str) -> Union[List[str], Degradation]

`comment`
- It reads the issue with `self._node("comment", tool_id)`, which uses the Issue GraphQL document and its `number`, and takes owner and repository from `self._coordinates("comment")`.
- Then it calls `self._api("comment").rest("comment", "POST", f"/repos/{owner}/{repository}/issues/{number}/comments", {"body": body})`, logs INFO and returns `None`.

`comments`
- It uses the same node and coordinates, with the operation `"comments"`.
- For page = 1, 2, ... it calls `rest("comments", "GET", f"/repos/{owner}/{repository}/issues/{number}/comments?per_page={COMMENTS_PAGE}&page={page}")`, until a page holds fewer than `COMMENTS_PAGE` entries.
- It returns the `body` of every comment, oldest first. An entry's missing body is read as `""`.

Both methods
- They raise `SEProjectToolRefusedError` when there is no such issue (raised by `_node`), and the `SEProjectToolError` subclasses `GitHubApiClient` raises on a failed call.
- They add no GraphQL document.
- The base `ProjectToolAdapter` defaults they override degrade, with the operation names "comment" and "comments". They are not in `OPERATIONS`.

### <a id="k11"></a>K11: StartTeam: read every person's open tickets, pull requests and records

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K07](#k07), [K09](#k09), [K10](#k10) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/team/team.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule/team -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start/rule/team`, `uv run mypy src/hscaffold/module/ticket/start/rule/team` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create `StartTeam`, the condition of the start rule across every person's tickets.

Specs:
- UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), steps 3 to 8, 3a, 3b, 6a, 7a and 8b;
- BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md);
- FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md);
- E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md);
- D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md);
- the Git host and project-management interfaces (docs/technical/interfaces/git-host.md, docs/technical/interfaces/pm-tool.md);
- Security (docs/specs/05-non-functional/security.md).

It reads the board's items and their claimants through the project-management adapter, and the records other people published through `comments`. It reads the open pull requests through the Git host adapter, and their changed files through `PullRequestChanges`. It publishes this ticket's record and comments on the other people's items on `--force`.

Layers (D54): `module` may import `extension` (the adapters and `AdapterLookup`), `core` and `model`.

Follow AGENT.md:
- texts as ClassVars, listed under Attributes;
- the sync public methods before the async `read`;
- the logger is the last constructor argument;
- lazy logs, with DEBUG for decisions, INFO for what was published or commented, and WARNING for each degraded or unreachable path;
- never log a token, an email or a comment body.

Catch only `SEProjectToolError` and `SEGitHostError`. Make `tests/module/ticket/start/rule/team/team` pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.team` (file `src/hscaffold/module/ticket/start/rule/team/team.py`).

class StartTeam  (no base class; it logs)
    TICKET_HOLDER: ClassVar[str] = "{ticket} of {person}"
    PULL_HOLDER: ClassVar[str] = "open pull request #{number}"
    PREREQUISITE_REASON: ClassVar[str] = "Prerequisite {ticket} of {person} is not done."
    UNREACHABLE_REASON: ClassVar[str] = "The {place} cannot be reached, so the start is refused."
    HOST_PLACE: ClassVar[str] = "Git host"
    TOOL_PLACE: ClassVar[str] = "project-management tool"
    UNREAD_PULL_REASON: ClassVar[str] = "The changed files of open pull request #{number} cannot be read, so the start is refused."
    UNREAD_RECORD_REASON: ClassVar[str] = "The record of {ticket} cannot be read from its item, so the start is refused."
    UNPUBLISHED_REASON: ClassVar[str] = "The areas and plan files of {ticket} cannot be published on its item, so the start is refused."
    NOT_VISIBLE_NOTE: ClassVar[str] = "Other people's local work is not visible: only the pull requests the Git host shows are read."
    FORCED_COMMENT: ClassVar[str] = "{ticket} of {person} was started with --force although it overlaps this ticket: {reasons}"
    UNKNOWN_PERSON: ClassVar[str] = "the person starting"
    root: Path
    config: HarnessConfig
    host: Optional[GitHostAdapter]
    tool: Optional[ProjectToolAdapter]
    changes: PullRequestChanges
    publication: StartPublication
    holders: List[Tuple[str, List[str]]]
    owners: Dict[str, str]
    notes: List[str]
    person: Optional[str]
    logger: Logger

    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None
    def owner(self, ticket_id: str) -> Optional[str]
    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]
    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]
    async def read(self, ticket_id: str) -> List[str]

Imports it builds on:
- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`. `config.project_management.tool` is a `hscaffold.model.core.config.pm.enums.ProjectManagementTool`, and `NONE` means no tool.
- `GitHostAdapter`: `hscaffold.extension.adapter.git.host`. Its `list_pull_requests(PullRequestState.OPEN)` returns `Union[List[PullRequest], Degradation]` and may raise `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).
- `ProjectToolAdapter`: `hscaffold.extension.adapter.pm.tool`. Its `list_items() -> List[BoardItem]`, `comment(tool_id: str, body: str) -> Optional[Degradation]` and `comments(tool_id: str) -> Union[List[str], Degradation]` may raise `SEProjectToolError` (`hscaffold.model.extension.adapter.pm.exception`).
- `BoardItem` has roadmap_id, tool_id, column (`Optional[TicketState]`), closed and assignee (`Optional[ToolAccount]` with id and display_name). `TicketState` is `hscaffold.model.extension.adapter.pm.enums.TicketState`.
- `PullRequestChanges` (`hscaffold.module.ticket.start.rule.team.change.change`): `async files(request: PullRequest) -> Optional[List[str]]`.
- `StartPublication` (`hscaffold.module.ticket.start.rule.team.publication.publication`): `body(ticket_id, paths) -> str` and `paths(ticket_id, comments) -> Optional[List[str]]`.
- The lookup is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`.

`__init__`
- It calls out to nothing. `changes` defaults to `PullRequestChanges(root)` and `publication` to `StartPublication()`.
- A host or tool left `None` is built by `read` at first use: `AdapterLookup().git_host(config)` and `AdapterLookup().project_tool(config)`.
- The tool is never built when `config.project_management.tool is ProjectManagementTool.NONE`.

`read`
- It first empties holders, owners, notes, person and the items it remembers.
- Tool (unless NONE):
  - It calls `list_items()`. On `SEProjectToolError` it logs a WARNING and returns `[UNREACHABLE_REASON.format(place=TOOL_PLACE)]` at once.
  - The own item is the one with `roadmap_id == ticket_id`. `person` is its assignee's `display_name`, or `None`.
  - Another person's item is one with `roadmap_id != ticket_id`, not closed, `column` not `TicketState.DONE`, and an assignee whose id differs from the own item's assignee id. With no own item, or an unassigned one, every assigned item counts.
  - For each such item, `owners[roadmap_id] = assignee.display_name`.
  - When the item has a `tool_id`, it calls `tool.comments(tool_id)`. A `Degradation` or an `SEProjectToolError` adds `UNREAD_RECORD_REASON.format(ticket=roadmap_id)`. Otherwise `publication.paths(roadmap_id, comments)` is read, and a result that is not `None` adds the holder `(TICKET_HOLDER.format(ticket=roadmap_id, person=name), paths)`.
- Tool NONE: it adds `NOT_VISIBLE_NOTE` to notes.
- Host:
  - It calls `list_pull_requests(PullRequestState.OPEN)`. `SEGitHostError` adds `UNREACHABLE_REASON.format(place=HOST_PLACE)`. A `Degradation` reads nothing and is logged at DEBUG.
  - It leaves out each pull request whose `head.rsplit("/", 1)[-1]` is `ticket_id`, or a roadmap id of an item held by the own item's assignee.
  - For every other pull request it awaits `changes.files(pr)`. `None` adds `UNREAD_PULL_REASON.format(number=pr.number)`. Otherwise it adds the holder `(PULL_HOLDER.format(number=pr.number), files)`.
- holders are sorted by label. It returns the refusal reasons, the tool's first and then the host's, `[]` when everything was read.

`owner`
- It gives `owners.get(ticket_id)` from the last `read`.

`publish`
- Call it after `read`.
- Tool NONE: it returns `None` and writes nothing.
- No own item, or an own item without a `tool_id`: it returns `UNPUBLISHED_REASON.format(ticket=ticket_id)`.
- When `publication.paths(ticket_id, tool.comments(tool_id))` already equals the sorted paths, it returns `None` without writing. A degraded read of the comments is no match.
- Otherwise it calls `tool.comment(tool_id, publication.body(ticket_id, paths))`. A `Degradation` or an `SEProjectToolError` returns `UNPUBLISHED_REASON` (logged at WARNING). Success logs INFO and returns `None`.

`forced`
- Call it after `read`.
- For each ticket of `owners` whose `TICKET_HOLDER` label is a substring of any reason, and whose item has a `tool_id`, it comments `FORCED_COMMENT.format(ticket=ticket_id, person=person or UNKNOWN_PERSON, reasons=" ".join(reasons))`.
- A `Degradation` or an `SEProjectToolError` is logged at WARNING and skipped.
- It returns the tickets commented, sorted. Tool NONE gives `[]`.

What it logs and prints
- Reasons, notes and logs name only tickets, paths, pull request numbers and display names: never an email or a token.

### <a id="k12"></a>K12: StartRule: hold a ticket against every person's open tickets and pull requests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K11](#k11) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/rule.py`

**Done when:** `uv run pytest tests/module/ticket/start/rule -n 2` and `uv run pytest tests/module/ticket/group -n 2` pass. `uv run ruff check src/hscaffold/module/ticket/start/rule`, `uv run mypy src/hscaffold/module/ticket/start/rule` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Extend `StartRule` with the team condition.

Specs: BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), D52 (docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md), Security (docs/specs/05-non-functional/security.md) and Platforms (docs/specs/05-non-functional/platforms.md).

The condition is built from the configuration when `harness.yaml` has a team section, so the callers built by P5 (`TicketGroupRun` builds `StartRule(root, config, limit, assignee=...)`) get it without changing. The rule:
- refuses an overlap with another person's published areas and plan files, or with an open pull request's changed files, leaving the mergeable files out (D52);
- names the person of a prerequisite that is not done;
- refuses with the reason when the host or the tool cannot be reached;
- publishes the record of an allowed start, and refuses the start when it cannot;
- gives `force()` for a start on the person's word.

Keep every existing reason text and the verdicts without a team unchanged. Reuse `_files`, `shared` and `_locks`, and add an `_areas(row)` helper for the areas. Update the class docstring (Attributes, and a `Notes:` bullet for the team condition). Follow AGENT.md's class layout: sync methods before async ones in each banner section, and no `|` union. Make `tests/module/ticket/start/rule/rule/team` pass while every other test of `tests/module/ticket/start/rule` and `tests/module/ticket/group` still passes.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.rule` (file `src/hscaffold/module/ticket/start/rule/rule.py`), class `StartRule`.

Unchanged: the ClassVars PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON = "Prerequisite {ticket} is not done.", UNMERGED_REASON, FILE_REASON = "{file} is held by {ticket}.", LIMIT_REASON and TICKETS_FOLDER, and the methods `shared` and `unforceable`.

Changed and added:
    team: Optional[StartTeam]
    notes: List[str]

    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None, logger: Optional[Logger] = None) -> None
    def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]
    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict   (signature unchanged)

`__init__`
- A given `team` is always used.
- When `team` is None and `config.team is not None`, `self.team = StartTeam(root, config)`, which calls out to nothing when it is built.
- When `config.team` is None and no team is given, `self.team = None`: there is no team condition and every verdict is what it was before.
- `notes` starts as `[]`.

`judge`, with a team, in the branch where the plan exists and is approved:
1. After the local file locks, and before LIMIT_REASON, it extends the reasons with `await self.team.read(row.id)`, then sets `self.notes = list(self.team.notes)`.
2. Each prerequisite that is not done gives `StartTeam.PREREQUISITE_REASON.format(ticket=name, person=p)` when `self.team.owner(name)` gives a person `p`, and `PREREQUISITE_REASON.format(ticket=name)` otherwise.
3. The own paths are the sorted, unique union of the plan's files and the areas of the row. The areas are the paths between backticks in `row.where`, found with `hscaffold.module.ticket.plan.fact.fact.PlannerFacts.WHERE_PATH`, with backslashes turned into `/`. It adds the reasons of `self._locks(own_paths, self.team.holders)`, which are `FILE_REASON` with the holder label as `{ticket}`: "T1.02 of Ana" or "open pull request #7". The mergeable files are left out as for local holders (D52). A team holder that shares only mergeable files does not change the place.
4. When no reason at all remains, it calls `self.team.publish(row.id, own_paths)`. A result that is not `None` makes the verdict HELD with that one reason. Otherwise the verdict is READY.

`judge`, without a team, is unchanged, and `notes` stays `[]`.

`force`
- Call it after `judge` of the same row. It logs each reason of the verdict at WARNING.
- With a team, it calls `self.team.forced(row.id, verdict.reasons)`, then `self.team.publish(row.id, own_paths)`. It returns `self.unforceable(verdict)`, plus the unpublished reason when the publication fails. `[]` means the ticket starts on the person's word.
- Without a team, it returns `self.unforceable(verdict)`.

StartTeam (`hscaffold.module.ticket.start.rule.team.team`), which this builds on:
    TICKET_HOLDER = "{ticket} of {person}"
    PULL_HOLDER = "open pull request #{number}"
    PREREQUISITE_REASON = "Prerequisite {ticket} of {person} is not done."
    UNREACHABLE_REASON = "The {place} cannot be reached, so the start is refused."
    HOST_PLACE = "Git host"
    TOOL_PLACE = "project-management tool"
    UNPUBLISHED_REASON = "The areas and plan files of {ticket} cannot be published on its item, so the start is refused."
    NOT_VISIBLE_NOTE = "Other people's local work is not visible: only the pull requests the Git host shows are read."
    holders: List[Tuple[str, List[str]]]
    owners: Dict[str, str]
    notes: List[str]

    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None
    def owner(self, ticket_id: str) -> Optional[str]
    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]
    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]
    async def read(self, ticket_id: str) -> List[str]

### <a id="k14"></a>K14: Documents: the comment operations of the project-management interface and of GitHub Projects

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K07](#k07), [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/pm/README.md`
- `src/hscaffold/extension/adapter/pm/github/README.md`
- `docs/technical/interfaces/pm-tool.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm/github` print nothing. `docs/technical/interfaces/pm-tool.md` lists `comment` and `comments` with their default degradation.

**Brief:**

Document the two optional operations of the project-management interface.
- `comment(tool_id, body)` writes a comment on an item, and `comments(tool_id)` reads its comments, oldest first.
- They are concrete in `ProjectToolAdapter` and degrade by default (operations "comment" and "comments"), like `assignee`, and they are not in `OPERATIONS`.
- The GitHub Projects adapter implements them over the REST comments endpoints of an issue, paged by 100.
- The start rule uses them to publish a ticket's areas and plan files and to read the other people's records (UC-F9-04, BR-F9-04, Proposed).

Files:
- `docs/technical/interfaces/pm-tool.md`: the Operations section, with the default degradation and what the start rule does when an adapter degrades.
- `src/hscaffold/extension/adapter/pm/README.md` and `src/hscaffold/extension/adapter/pm/github/README.md`: the prose and the Mermaid diagram, in the shape of the `readme` skill (`.claude/skills/readme/`).

Write plain British English with no em dash. Do not draw or touch any `.graphify/` folder. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), and the project-management tool interface page itself (docs/technical/interfaces/pm-tool.md).

### <a id="k13"></a>K13: README of module/ticket: the start rule across every person's tickets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update `src/hscaffold/module/ticket/README.md`, the README of the folder that holds the start rule (TKT-29), to describe the start rule's team condition. Cover these points:
- the new `start/rule/team/` sub-package (`StartTeam`, `PullRequestChanges`, `StartPublication`);
- that it is active only when `harness.yaml` has a team section;
- what it reads: the board's open items and their claimants, the records published as comments, and the open pull requests with their changed files read through Git in the person's own clone;
- what it refuses and how each line names the person, the ticket, the pull request or the shared file, the mergeable files left out (D52);
- the refusal when the host or the tool cannot be reached, and the publication that refuses the start when it fails;
- `force()`, and the note for a project with no project-management tool.
Update the Mermaid diagram so that it shows the flow. Keep the shape the `readme` skill (`.claude/skills/readme/`) gives, and the root README's header. Write plain British English with no em dash. Do not draw or touch any `.graphify/` folder. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) and D52 (docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: changed files of an open pull request read through Git",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/team/change/test_change.py"
    ],
    "brief": "Write the tests of `PullRequestChanges`, which reads the files an open pull request changes through Git in the person's own clone. UC-F9-04 step 4 says the start rule reads the changed files of every open pull request. The Git host interface has no such operation, so they are read from the clone's remote. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), the repository layout (docs/specs/03-technical/repository-layout.md), and Platforms (docs/specs/05-non-functional/platforms.md). One class, `TestPullRequestChanges`, in `tests/module/ticket/start/rule/team/change/test_change.py`. Use real Git and no mocks. Build a bare remote in `tmp_path` and a clone with a commit on `develop`. Push a branch `feature/T1.02` that adds `src/a.py` and changes `README.md`, then build a `PullRequest(number=7, address=\"https://example.test/pr/7\", head=\"feature/T1.02\", base=\"develop\")`. Run the coroutine with `asyncio.run`: no async test, no pytest-asyncio. Cover these cases. The changed paths are given sorted and in POSIX form. A head that changes nothing gives `[]`. A head missing on the remote gives `None` and logs one WARNING. A clone with no remote gives `None`. The paths are POSIX even for a nested folder (`src/x/y.py`), so the verdicts are the same on every platform. Name the tests as sentences. Follow the Tests section of AGENT.md: no `__init__.py`, no docstrings needed, `from __future__ import annotations` first. The module does not exist yet, so the tests must fail only on its import.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.change.change` (file `src/hscaffold/module/ticket/start/rule/team/change/change.py`).\n\nclass PullRequestChanges  (no base class; it logs)\n    REMOTE: ClassVar[str] = \"origin\"\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"\n    GIT_TIMEOUT_S: ClassVar[int] = 120\n    root: Path\n    logger: Logger\n\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    async def files(self, request: PullRequest) -> Optional[List[str]]\n\n- `request` is `hscaffold.model.extension.adapter.git.pull.request.request.PullRequest`, which has the fields number, address, head, base, state, draft, labels, checks and approvals.\n- `files` runs Git in `root`, each invocation through `hscaffold.core.git.command.factory.factory.GitCommandFactory(GIT_EXECUTABLE, arguments, root, GIT_TIMEOUT_S).create()`, then `await command.execute()`, then it reads `command.exit_code` and `command.stdout` (bytes). The invocations are:\n  1. `[\"fetch\", \"--quiet\", \"--no-tags\", REMOTE, \"+refs/heads/<base>:refs/remotes/<REMOTE>/<base>\", \"+refs/heads/<head>:refs/remotes/<REMOTE>/<head>\"]`\n  2. `[\"diff\", \"--name-only\", \"<REMOTE>/<base>...<REMOTE>/<head>\"]`\n- It returns the changed paths: stripped, POSIX (`/`), unique and sorted. It returns `[]` when the head changes nothing.\n- It returns `None` and never raises in three cases: Git cannot start or times out (`hscaffold.core.git.exception.SEGitError` is caught), the fetch exits non-zero, or the diff exits non-zero (an unknown head or base, or no remote). Each case logs one WARNING that names only the pull request number.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/team/change -n 2` collects the tests and fails only because `hscaffold.module.ticket.start.rule.team.change.change` does not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.start.rule.team.change.change` (file `src/hscaffold/module/ticket/start/rule/team/change/change.py`).\n\nclass PullRequestChanges  (no base class; it logs)\n    REMOTE: ClassVar[str] = \"origin\"\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"\n    GIT_TIMEOUT_S: ClassVar[int] = 120\n    root: Path\n    logger: Logger\n\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    async def files(self, request: PullRequest) -> Optional[List[str]]\n\n- `request` is `hscaffold.model.extension.adapter.git.pull.request.request.PullRequest`, which has the fields number, address, head, base, state, draft, labels, checks and approvals.\n- `files` runs Git in `root`, each invocation through `hscaffold.core.git.command.factory.factory.GitCommandFactory(GIT_EXECUTABLE, arguments, root, GIT_TIMEOUT_S).create()`, then `await command.execute()`, then it reads `command.exit_code` and `command.stdout` (bytes). The invocations are:\n  1. `[\"fetch\", \"--quiet\", \"--no-tags\", REMOTE, \"+refs/heads/<base>:refs/remotes/<REMOTE>/<base>\", \"+refs/heads/<head>:refs/remotes/<REMOTE>/<head>\"]`\n  2. `[\"diff\", \"--name-only\", \"<REMOTE>/<base>...<REMOTE>/<head>\"]`\n- It returns the changed paths: stripped, POSIX (`/`), unique and sorted. It returns `[]` when the head changes nothing.\n- It returns `None` and never raises in three cases: Git cannot start or times out (`hscaffold.core.git.exception.SEGitError` is caught), the fetch exits non-zero, or the diff exits non-zero (an unknown head or base, or no remote). Each case logs one WARNING that names only the pull request number.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the published record of a ticket's areas and plan files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/team/publication/test_publication.py"
    ],
    "brief": "Write the tests of `StartPublication`. It writes the comment body that publishes a ticket's areas and plan files on its board item, and reads it back from an item's comments. UC-F9-04 steps 5 and 8 (Proposed, followed as written) say this. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), and Platforms (docs/specs/05-non-functional/platforms.md). One class, `TestStartPublication`, in `tests/module/ticket/start/rule/team/publication/test_publication.py`. Cover these cases:\n- the body holds the marker, the heading and one path line per path, sorted and unique;\n- a Windows path with backslashes is written with `/`;\n- `paths` gives back what `body` wrote, so the round trip holds;\n- the last record of the ticket wins over an older one;\n- a record of another ticket is ignored, and so is an ordinary comment;\n- no record gives `None`;\n- a record with no path gives `[]`.\nUse `pytest.mark.parametrize` for cases of the same behaviour. Follow the Tests section of AGENT.md. The module does not exist yet, so the tests must fail only on its import.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.publication.publication` (file `src/hscaffold/module/ticket/start/rule/team/publication/publication.py`).\n\nclass StartPublication  (no base class; it logs)\n    MARKER: ClassVar[str] = \"<!-- hscaffold-start: {ticket} -->\"\n    HEADING: ClassVar[str] = \"The areas and plan files of {ticket}, published by its start rule:\"\n    PATH_LINE: ClassVar[str] = \"- `{path}`\"\n    logger: Logger\n\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def body(self, ticket_id: str, paths: Sequence[str]) -> str\n    def paths(self, ticket_id: str, comments: Sequence[str]) -> Optional[List[str]]\n\n- `body` gives these lines, joined with `\"\\n\"`, with a trailing `\"\\n\"`: `MARKER.format(ticket=ticket_id)`, `\"\"`, `HEADING.format(ticket=ticket_id)`, `\"\"`, then one `PATH_LINE.format(path=p)` per path. Before they are written, the paths have backslashes turned into `/`, are stripped, lose any empty one, and are made unique and sorted. With no path, the body is the marker, the blank line, the heading and the trailing newline.\n- `paths` takes `comments` in the tool's order, oldest first. The record is the LAST comment whose first non-empty line, stripped, equals `MARKER.format(ticket=ticket_id)`. It returns the paths of the record's lines that match `PATH_LINE`, sorted. A record with no path line gives `[]`. It returns `None` when no comment is a record of that ticket, and a record of another ticket is not one. It never raises.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/team/publication -n 2` collects the tests and fails only because `hscaffold.module.ticket.start.rule.team.publication.publication` does not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.start.rule.team.publication.publication` (file `src/hscaffold/module/ticket/start/rule/team/publication/publication.py`).\n\nclass StartPublication  (no base class; it logs)\n    MARKER: ClassVar[str] = \"<!-- hscaffold-start: {ticket} -->\"\n    HEADING: ClassVar[str] = \"The areas and plan files of {ticket}, published by its start rule:\"\n    PATH_LINE: ClassVar[str] = \"- `{path}`\"\n    logger: Logger\n\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def body(self, ticket_id: str, paths: Sequence[str]) -> str\n    def paths(self, ticket_id: str, comments: Sequence[str]) -> Optional[List[str]]\n\n- `body` gives these lines, joined with `\"\\n\"`, with a trailing `\"\\n\"`: `MARKER.format(ticket=ticket_id)`, `\"\"`, `HEADING.format(ticket=ticket_id)`, `\"\"`, then one `PATH_LINE.format(path=p)` per path. Before they are written, the paths have backslashes turned into `/`, are stripped, lose any empty one, and are made unique and sorted. With no path, the body is the marker, the blank line, the heading and the trailing newline.\n- `paths` takes `comments` in the tool's order, oldest first. The record is the LAST comment whose first non-empty line, stripped, equals `MARKER.format(ticket=ticket_id)`. It returns the paths of the record's lines that match `PATH_LINE`, sorted. A record with no path line gives `[]`. It returns `None` when no comment is a record of that ticket, and a record of another ticket is not one. It never raises.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: StartTeam reads every person's open tickets, pull requests and records",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/team/stand_in_host.py",
      "tests/module/ticket/start/rule/team/stand_in_tool.py",
      "tests/module/ticket/start/rule/team/team/helpers.py",
      "tests/module/ticket/start/rule/team/team/test_read.py",
      "tests/module/ticket/start/rule/team/team/test_publish.py",
      "tests/module/ticket/start/rule/team/team/test_forced.py"
    ],
    "brief": "Write the tests of `StartTeam`, the condition of the start rule that spans every person's tickets.\n\nSpecs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md), E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md), the Git host interface (docs/technical/interfaces/git-host.md), the project-management tool interface (docs/technical/interfaces/pm-tool.md), and Security (docs/specs/05-non-functional/security.md).\n\n**Stand-ins.** Write two, exactly as the interface section \"Stand-ins\" pins them. Another task of this wave writes StartRule's acceptance tests on them at the same time, from that same pinned text, so do not change their names, attributes or behaviour. Keep them real objects: no `unittest.mock`.\n- `tests/module/ticket/start/rule/team/stand_in_host.py` holds `StandInGitHost(GitHostAdapter)`. It serves a settable list of `PullRequest` from `list_pull_requests`, or a `Degradation`, or raises `SEGitHostUnreachableError` when it is told the host is off. It records its calls in `calls: List[str]`. You may subclass the existing `tests/module/ticket/assignee/host/stand_in_host.py` if it fits, without changing that file.\n- `tests/module/ticket/start/rule/team/stand_in_tool.py` holds `StandInBoardTool(ProjectToolAdapter)`. It holds `BoardItem`s and the comments of each item (`Dict[str, List[str]]`). Its `list_items`, `comment` and `comments` raise `SEProjectToolUnreachableError` when it is told the tool is off. It can be told to degrade `comment` or `comments`. Several rules may share one instance, as the board two clones share. You may subclass `tests/extension/adapter/pm/stub_pm_tool.py`, read only.\n- Name the classes so that no two classes of one folder differ only in their last word.\n\n**Fixtures.** `helpers.py` builds configs with `tests.module.ticket.run.helpers.a_config`. It also builds items, accounts (`ToolAccount(id=..., display_name=\"Ana\")`), pull requests, and a bare remote plus a clone with a pushed branch for the `PullRequestChanges` reads. Inject `host=`, `tool=` and, where Git is not the subject, a real `PullRequestChanges` on a real clone.\n\n**Test files.**\n- `test_read.py`, class `TestStartTeamRead`:\n  - another person's Running, Planned or In review item with a published record becomes a holder `\"T1.02 of Ana\"` with its paths, and In review still counts (AC5);\n  - a Done or closed item is ignored;\n  - an item held by the person starting (the same assignee as the ticket's own item) is ignored;\n  - an unassigned item is ignored;\n  - `owners` maps another person's tickets to their names;\n  - an open pull request becomes a holder `\"open pull request #7\"` with its changed files;\n  - the ticket's own pull request (head `feature/T1.01`) is left out, and so is that of one of the person's own tickets;\n  - an unreachable tool gives `[UNREACHABLE_REASON.format(place=TOOL_PLACE)]`, and an unreachable host the one with `HOST_PLACE` (AC7);\n  - an unreadable record gives `UNREAD_RECORD_REASON`;\n  - unreadable changed files give `UNREAD_PULL_REASON`;\n  - `project-management.tool: none` builds no tool, reads only the pull requests and adds `NOT_VISIBLE_NOTE` to `notes` (AC10);\n  - a degraded `list_pull_requests` reads nothing from the host and refuses nothing;\n  - no reason or note holds an email or a token.\n- `test_publish.py`, class `TestStartTeamPublish`:\n  - the record is commented once on the ticket's own item;\n  - publishing twice with the same paths comments once (idempotent, TKT-23);\n  - a missing own item, a degraded `comment` and an unreachable tool each give `UNPUBLISHED_REASON` (AC8);\n  - a `none` tool gives `None` and comments nothing.\n- `test_forced.py`, class `TestStartTeamForced`:\n  - each other person's ticket named in a reason gets one `FORCED_COMMENT` on its item, and the method returns those tickets, sorted (AC9);\n  - a ticket not named gets nothing;\n  - a failed comment is skipped and logged at WARNING;\n  - a `none` tool gives `[]`.\n\nRun coroutines with `asyncio.run`. Follow the Tests section of AGENT.md. The module does not exist yet, so the tests must fail only on its import.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.team` (file `src/hscaffold/module/ticket/start/rule/team/team.py`).\n\nclass StartTeam  (no base class; it logs)\n    TICKET_HOLDER: ClassVar[str] = \"{ticket} of {person}\"\n    PULL_HOLDER: ClassVar[str] = \"open pull request #{number}\"\n    PREREQUISITE_REASON: ClassVar[str] = \"Prerequisite {ticket} of {person} is not done.\"\n    UNREACHABLE_REASON: ClassVar[str] = \"The {place} cannot be reached, so the start is refused.\"\n    HOST_PLACE: ClassVar[str] = \"Git host\"\n    TOOL_PLACE: ClassVar[str] = \"project-management tool\"\n    UNREAD_PULL_REASON: ClassVar[str] = \"The changed files of open pull request #{number} cannot be read, so the start is refused.\"\n    UNREAD_RECORD_REASON: ClassVar[str] = \"The record of {ticket} cannot be read from its item, so the start is refused.\"\n    UNPUBLISHED_REASON: ClassVar[str] = \"The areas and plan files of {ticket} cannot be published on its item, so the start is refused.\"\n    NOT_VISIBLE_NOTE: ClassVar[str] = \"Other people's local work is not visible: only the pull requests the Git host shows are read.\"\n    FORCED_COMMENT: ClassVar[str] = \"{ticket} of {person} was started with --force although it overlaps this ticket: {reasons}\"\n    UNKNOWN_PERSON: ClassVar[str] = \"the person starting\"\n    root: Path\n    config: HarnessConfig\n    host: Optional[GitHostAdapter]\n    tool: Optional[ProjectToolAdapter]\n    changes: PullRequestChanges\n    publication: StartPublication\n    holders: List[Tuple[str, List[str]]]\n    owners: Dict[str, str]\n    notes: List[str]\n    person: Optional[str]\n    logger: Logger\n\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None\n    def owner(self, ticket_id: str) -> Optional[str]\n    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]\n    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]\n    async def read(self, ticket_id: str) -> List[str]\n\nImports it builds on:\n- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`. `config.project_management.tool` is a `hscaffold.model.core.config.pm.enums.ProjectManagementTool`, and `NONE` means no tool.\n- `GitHostAdapter`: `hscaffold.extension.adapter.git.host`. Its `list_pull_requests(PullRequestState.OPEN)` returns `Union[List[PullRequest], Degradation]` and may raise `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).\n- `ProjectToolAdapter`: `hscaffold.extension.adapter.pm.tool`. Its `list_items() -> List[BoardItem]`, `comment(tool_id: str, body: str) -> Optional[Degradation]` and `comments(tool_id: str) -> Union[List[str], Degradation]` may raise `SEProjectToolError` (`hscaffold.model.extension.adapter.pm.exception`).\n- `BoardItem` has roadmap_id, tool_id, column (`Optional[TicketState]`), closed and assignee (`Optional[ToolAccount]` with id and display_name). `TicketState` is `hscaffold.model.extension.adapter.pm.enums.TicketState`.\n- `PullRequestChanges` (`hscaffold.module.ticket.start.rule.team.change.change`): `async files(request: PullRequest) -> Optional[List[str]]`.\n- `StartPublication` (`hscaffold.module.ticket.start.rule.team.publication.publication`): `body(ticket_id, paths) -> str` and `paths(ticket_id, comments) -> Optional[List[str]]`.\n- The lookup is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`.\n\n`__init__`\n- It calls out to nothing. `changes` defaults to `PullRequestChanges(root)` and `publication` to `StartPublication()`.\n- A host or tool left `None` is built by `read` at first use: `AdapterLookup().git_host(config)` and `AdapterLookup().project_tool(config)`.\n- The tool is never built when `config.project_management.tool is ProjectManagementTool.NONE`.\n\n`read`\n- It first empties holders, owners, notes, person and the items it remembers.\n- Tool (unless NONE):\n  - It calls `list_items()`. On `SEProjectToolError` it logs a WARNING and returns `[UNREACHABLE_REASON.format(place=TOOL_PLACE)]` at once.\n  - The own item is the one with `roadmap_id == ticket_id`. `person` is its assignee's `display_name`, or `None`.\n  - Another person's item is one with `roadmap_id != ticket_id`, not closed, `column` not `TicketState.DONE`, and an assignee whose id differs from the own item's assignee id. With no own item, or an unassigned one, every assigned item counts.\n  - For each such item, `owners[roadmap_id] = assignee.display_name`.\n  - When the item has a `tool_id`, it calls `tool.comments(tool_id)`. A `Degradation` or an `SEProjectToolError` adds `UNREAD_RECORD_REASON.format(ticket=roadmap_id)`. Otherwise `publication.paths(roadmap_id, comments)` is read, and a result that is not `None` adds the holder `(TICKET_HOLDER.format(ticket=roadmap_id, person=name), paths)`.\n- Tool NONE: it adds `NOT_VISIBLE_NOTE` to notes.\n- Host:\n  - It calls `list_pull_requests(PullRequestState.OPEN)`. `SEGitHostError` adds `UNREACHABLE_REASON.format(place=HOST_PLACE)`. A `Degradation` reads nothing and is logged at DEBUG.\n  - It leaves out each pull request whose `head.rsplit(\"/\", 1)[-1]` is `ticket_id`, or a roadmap id of an item held by the own item's assignee.\n  - For every other pull request it awaits `changes.files(pr)`. `None` adds `UNREAD_PULL_REASON.format(number=pr.number)`. Otherwise it adds the holder `(PULL_HOLDER.format(number=pr.number), files)`.\n- holders are sorted by label. It returns the refusal reasons, the tool's first and then the host's, `[]` when everything was read.\n\n`owner`\n- It gives `owners.get(ticket_id)` from the last `read`.\n\n`publish`\n- Call it after `read`.\n- Tool NONE: it returns `None` and writes nothing.\n- No own item, or an own item without a `tool_id`: it returns `UNPUBLISHED_REASON.format(ticket=ticket_id)`.\n- When `publication.paths(ticket_id, tool.comments(tool_id))` already equals the sorted paths, it returns `None` without writing. A degraded read of the comments is no match.\n- Otherwise it calls `tool.comment(tool_id, publication.body(ticket_id, paths))`. A `Degradation` or an `SEProjectToolError` returns `UNPUBLISHED_REASON` (logged at WARNING). Success logs INFO and returns `None`.\n\n`forced`\n- Call it after `read`.\n- For each ticket of `owners` whose `TICKET_HOLDER` label is a substring of any reason, and whose item has a `tool_id`, it comments `FORCED_COMMENT.format(ticket=ticket_id, person=person or UNKNOWN_PERSON, reasons=\" \".join(reasons))`.\n- A `Degradation` or an `SEProjectToolError` is logged at WARNING and skipped.\n- It returns the tickets commented, sorted. Tool NONE gives `[]`.\n\nWhat it logs and prints\n- Reasons, notes and logs name only tickets, paths, pull request numbers and display names: never an email or a token.\n\nStand-ins (test modules, written by this task, imported by StartRule's acceptance tests):\n\nModule `tests.module.ticket.start.rule.team.stand_in_host` (file `tests/module/ticket/start/rule/team/stand_in_host.py`).\nclass StandInGitHost(GitHostAdapter)\n    pull_requests: List[PullRequest]   (starts as [])\n    degradation: Optional[Degradation]   (starts as None; the Degradation type the Git host interface returns)\n    reachable: bool   (starts as True)\n    calls: List[str]   (starts as [])\n    def __init__(self) -> None   (it passes its base whatever the base needs)\n    def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n- `list_pull_requests` appends \"list_pull_requests\" to `calls`, raises `SEGitHostUnreachableError` when `reachable` is False, returns `degradation` when it is set, and otherwise a copy of `pull_requests`.\n- The other abstract operations of `GitHostAdapter` are implemented without calling out.\n\nModule `tests.module.ticket.start.rule.team.stand_in_tool` (file `tests/module/ticket/start/rule/team/stand_in_tool.py`).\nclass StandInBoardTool(ProjectToolAdapter)\n    items: List[BoardItem]   (starts as [])\n    item_comments: Dict[str, List[str]]   (tool_id to bodies, oldest first; starts as {})\n    reachable: bool   (starts as True)\n    degraded: Set[str]   (operation names among \"comment\" and \"comments\"; starts as empty)\n    calls: List[str]   (starts as [])\n    def __init__(self) -> None   (it passes its base whatever the base needs)\n    def list_items(self) -> List[BoardItem]\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n- Each of the three appends its name to `calls` and raises `SEProjectToolUnreachableError` when `reachable` is False.\n- `comment` returns a `Degradation` when \"comment\" is in `degraded`; otherwise it appends `body` to `item_comments[tool_id]` and returns None.\n- `comments` returns a `Degradation` when \"comments\" is in `degraded`; otherwise a copy of `item_comments.get(tool_id, [])`.\n- `list_items` returns a copy of `items`. The other abstract operations of `ProjectToolAdapter` are implemented without calling out.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/team/team -n 2` collects the tests and fails only because `hscaffold.module.ticket.start.rule.team.team` does not exist yet. The stand-in modules import cleanly and follow the pinned \"Stand-ins\" interface. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.start.rule.team.team` (file `src/hscaffold/module/ticket/start/rule/team/team.py`).\n\nclass StartTeam  (no base class; it logs)\n    TICKET_HOLDER: ClassVar[str] = \"{ticket} of {person}\"\n    PULL_HOLDER: ClassVar[str] = \"open pull request #{number}\"\n    PREREQUISITE_REASON: ClassVar[str] = \"Prerequisite {ticket} of {person} is not done.\"\n    UNREACHABLE_REASON: ClassVar[str] = \"The {place} cannot be reached, so the start is refused.\"\n    HOST_PLACE: ClassVar[str] = \"Git host\"\n    TOOL_PLACE: ClassVar[str] = \"project-management tool\"\n    UNREAD_PULL_REASON: ClassVar[str] = \"The changed files of open pull request #{number} cannot be read, so the start is refused.\"\n    UNREAD_RECORD_REASON: ClassVar[str] = \"The record of {ticket} cannot be read from its item, so the start is refused.\"\n    UNPUBLISHED_REASON: ClassVar[str] = \"The areas and plan files of {ticket} cannot be published on its item, so the start is refused.\"\n    NOT_VISIBLE_NOTE: ClassVar[str] = \"Other people's local work is not visible: only the pull requests the Git host shows are read.\"\n    FORCED_COMMENT: ClassVar[str] = \"{ticket} of {person} was started with --force although it overlaps this ticket: {reasons}\"\n    UNKNOWN_PERSON: ClassVar[str] = \"the person starting\"\n    root: Path\n    config: HarnessConfig\n    host: Optional[GitHostAdapter]\n    tool: Optional[ProjectToolAdapter]\n    changes: PullRequestChanges\n    publication: StartPublication\n    holders: List[Tuple[str, List[str]]]\n    owners: Dict[str, str]\n    notes: List[str]\n    person: Optional[str]\n    logger: Logger\n\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None\n    def owner(self, ticket_id: str) -> Optional[str]\n    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]\n    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]\n    async def read(self, ticket_id: str) -> List[str]\n\nImports it builds on:\n- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`. `config.project_management.tool` is a `hscaffold.model.core.config.pm.enums.ProjectManagementTool`, and `NONE` means no tool.\n- `GitHostAdapter`: `hscaffold.extension.adapter.git.host`. Its `list_pull_requests(PullRequestState.OPEN)` returns `Union[List[PullRequest], Degradation]` and may raise `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).\n- `ProjectToolAdapter`: `hscaffold.extension.adapter.pm.tool`. Its `list_items() -> List[BoardItem]`, `comment(tool_id: str, body: str) -> Optional[Degradation]` and `comments(tool_id: str) -> Union[List[str], Degradation]` may raise `SEProjectToolError` (`hscaffold.model.extension.adapter.pm.exception`).\n- `BoardItem` has roadmap_id, tool_id, column (`Optional[TicketState]`), closed and assignee (`Optional[ToolAccount]` with id and display_name). `TicketState` is `hscaffold.model.extension.adapter.pm.enums.TicketState`.\n- `PullRequestChanges` (`hscaffold.module.ticket.start.rule.team.change.change`): `async files(request: PullRequest) -> Optional[List[str]]`.\n- `StartPublication` (`hscaffold.module.ticket.start.rule.team.publication.publication`): `body(ticket_id, paths) -> str` and `paths(ticket_id, comments) -> Optional[List[str]]`.\n- The lookup is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`.\n\n`__init__`\n- It calls out to nothing. `changes` defaults to `PullRequestChanges(root)` and `publication` to `StartPublication()`.\n- A host or tool left `None` is built by `read` at first use: `AdapterLookup().git_host(config)` and `AdapterLookup().project_tool(config)`.\n- The tool is never built when `config.project_management.tool is ProjectManagementTool.NONE`.\n\n`read`\n- It first empties holders, owners, notes, person and the items it remembers.\n- Tool (unless NONE):\n  - It calls `list_items()`. On `SEProjectToolError` it logs a WARNING and returns `[UNREACHABLE_REASON.format(place=TOOL_PLACE)]` at once.\n  - The own item is the one with `roadmap_id == ticket_id`. `person` is its assignee's `display_name`, or `None`.\n  - Another person's item is one with `roadmap_id != ticket_id`, not closed, `column` not `TicketState.DONE`, and an assignee whose id differs from the own item's assignee id. With no own item, or an unassigned one, every assigned item counts.\n  - For each such item, `owners[roadmap_id] = assignee.display_name`.\n  - When the item has a `tool_id`, it calls `tool.comments(tool_id)`. A `Degradation` or an `SEProjectToolError` adds `UNREAD_RECORD_REASON.format(ticket=roadmap_id)`. Otherwise `publication.paths(roadmap_id, comments)` is read, and a result that is not `None` adds the holder `(TICKET_HOLDER.format(ticket=roadmap_id, person=name), paths)`.\n- Tool NONE: it adds `NOT_VISIBLE_NOTE` to notes.\n- Host:\n  - It calls `list_pull_requests(PullRequestState.OPEN)`. `SEGitHostError` adds `UNREACHABLE_REASON.format(place=HOST_PLACE)`. A `Degradation` reads nothing and is logged at DEBUG.\n  - It leaves out each pull request whose `head.rsplit(\"/\", 1)[-1]` is `ticket_id`, or a roadmap id of an item held by the own item's assignee.\n  - For every other pull request it awaits `changes.files(pr)`. `None` adds `UNREAD_PULL_REASON.format(number=pr.number)`. Otherwise it adds the holder `(PULL_HOLDER.format(number=pr.number), files)`.\n- holders are sorted by label. It returns the refusal reasons, the tool's first and then the host's, `[]` when everything was read.\n\n`owner`\n- It gives `owners.get(ticket_id)` from the last `read`.\n\n`publish`\n- Call it after `read`.\n- Tool NONE: it returns `None` and writes nothing.\n- No own item, or an own item without a `tool_id`: it returns `UNPUBLISHED_REASON.format(ticket=ticket_id)`.\n- When `publication.paths(ticket_id, tool.comments(tool_id))` already equals the sorted paths, it returns `None` without writing. A degraded read of the comments is no match.\n- Otherwise it calls `tool.comment(tool_id, publication.body(ticket_id, paths))`. A `Degradation` or an `SEProjectToolError` returns `UNPUBLISHED_REASON` (logged at WARNING). Success logs INFO and returns `None`.\n\n`forced`\n- Call it after `read`.\n- For each ticket of `owners` whose `TICKET_HOLDER` label is a substring of any reason, and whose item has a `tool_id`, it comments `FORCED_COMMENT.format(ticket=ticket_id, person=person or UNKNOWN_PERSON, reasons=\" \".join(reasons))`.\n- A `Degradation` or an `SEProjectToolError` is logged at WARNING and skipped.\n- It returns the tickets commented, sorted. Tool NONE gives `[]`.\n\nWhat it logs and prints\n- Reasons, notes and logs name only tickets, paths, pull request numbers and display names: never an email or a token.\n\nStand-ins (test modules, written by this task, imported by StartRule's acceptance tests):\n\nModule `tests.module.ticket.start.rule.team.stand_in_host` (file `tests/module/ticket/start/rule/team/stand_in_host.py`).\nclass StandInGitHost(GitHostAdapter)\n    pull_requests: List[PullRequest]   (starts as [])\n    degradation: Optional[Degradation]   (starts as None; the Degradation type the Git host interface returns)\n    reachable: bool   (starts as True)\n    calls: List[str]   (starts as [])\n    def __init__(self) -> None   (it passes its base whatever the base needs)\n    def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n- `list_pull_requests` appends \"list_pull_requests\" to `calls`, raises `SEGitHostUnreachableError` when `reachable` is False, returns `degradation` when it is set, and otherwise a copy of `pull_requests`.\n- The other abstract operations of `GitHostAdapter` are implemented without calling out.\n\nModule `tests.module.ticket.start.rule.team.stand_in_tool` (file `tests/module/ticket/start/rule/team/stand_in_tool.py`).\nclass StandInBoardTool(ProjectToolAdapter)\n    items: List[BoardItem]   (starts as [])\n    item_comments: Dict[str, List[str]]   (tool_id to bodies, oldest first; starts as {})\n    reachable: bool   (starts as True)\n    degraded: Set[str]   (operation names among \"comment\" and \"comments\"; starts as empty)\n    calls: List[str]   (starts as [])\n    def __init__(self) -> None   (it passes its base whatever the base needs)\n    def list_items(self) -> List[BoardItem]\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n- Each of the three appends its name to `calls` and raises `SEProjectToolUnreachableError` when `reachable` is False.\n- `comment` returns a `Degradation` when \"comment\" is in `degraded`; otherwise it appends `body` to `item_comments[tool_id]` and returns None.\n- `comments` returns a `Degradation` when \"comments\" is in `degraded`; otherwise a copy of `item_comments.get(tool_id, [])`.\n- `list_items` returns a copy of `items`. The other abstract operations of `ProjectToolAdapter` are implemented without calling out.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the start rule refuses overlaps with another person's ticket or pull request",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/rule/team/conftest.py",
      "tests/module/ticket/start/rule/rule/team/helpers.py",
      "tests/module/ticket/start/rule/rule/team/test_prerequisite.py",
      "tests/module/ticket/start/rule/rule/team/test_force.py",
      "tests/module/ticket/start/rule/rule/team/lock/test_ticket.py",
      "tests/module/ticket/start/rule/rule/team/lock/test_pull.py",
      "tests/module/ticket/start/rule/rule/team/lock/test_plain.py",
      "tests/module/ticket/start/rule/rule/team/refusal/test_unreachable.py",
      "tests/module/ticket/start/rule/rule/team/refusal/test_publish.py"
    ],
    "brief": "Write the acceptance tests of T6.10 on `StartRule` with its team condition.\n\nSpecs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), D52 (docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md), Security (docs/specs/05-non-functional/security.md) and Platforms (docs/specs/05-non-functional/platforms.md).\n\n`tests/module/ticket/start/rule/rule/` is at the folder limit (5 of 5), so every new test goes in its new sub-folder `team/`.\n\n**Reuse.** Import these and change none of them:\n- the stand-ins `StandInGitHost` (`tests/module/ticket/start/rule/team/stand_in_host.py`) and `StandInBoardTool` (`tests/module/ticket/start/rule/team/stand_in_tool.py`). Another task of this same wave writes them, so they may not exist in your worktree yet. Write against their pinned interface, the \"Stand-ins\" section of your interface, and never create or change those files;\n- `tests/module/ticket/start/rule/rule/helpers.py` (`a_repository`, `write_plan`, `a_row`, `judge`, `a_rule`, `TICKET`, `OTHER`).\n\n**Fixtures.** `helpers.py` and `conftest.py` set up two clones of one bare remote, with person A and person B each using their own clone. They share one `StandInBoardTool` and one `StandInGitHost`. Build each rule as `StartRule(root, config, limit=..., team=StartTeam(root, config, host=host, tool=tool))`, where the config carries the languages the test needs (the Python pack for the mergeable cases).\n\n**Test files.** One `Test<Subject>` class per file.\n- `lock/test_ticket.py`:\n  - AC1: A's ticket `T1.02` is Running and was published on `src/hscaffold/x/`, and B starts `T1.01` whose plan lists a file under it. The verdict is HELD with `FILE_REASON` naming the path and `\"T1.02 of Ana\"`.\n  - AC2: B's ticket on another folder, its prerequisites done, is READY.\n  - AC5: A's ticket In review still refuses B.\n  - A Done item does not refuse.\n  - AC11: the same fixtures with Windows-style backslash paths in the published record give the same verdict.\n- `lock/test_pull.py`:\n  - AC3: A's open pull request changes a file that is not mergeable and is in B's plan. B's verdict names `\"open pull request #7\"`.\n  - AC4: the pull request shares only `pyproject.toml` (Python pack) with B's plan, and B is READY.\n- `lock/test_plain.py`, AC10: with `project-management.tool: none` and a plain host, only the pull requests are read, `rule.notes` holds `StartTeam.NOT_VISIBLE_NOTE`, and the ticket starts when nothing overlaps.\n- `refusal/test_unreachable.py`, AC7: an unreachable host or tool gives HELD with `UNREACHABLE_REASON`, and never READY.\n- `refusal/test_publish.py`, AC8:\n  - an allowed start publishes the record on B's item;\n  - a second judge does not publish again;\n  - a failed write gives HELD with only `UNPUBLISHED_REASON`.\n- `test_prerequisite.py`, AC6: B's ticket depends on A's ticket, which is not merged. B is HELD, and the reason is `StartTeam.PREREQUISITE_REASON` naming Ana.\n- `test_force.py`, AC9:\n  - `force(row, verdict)` after an overlap logs each reason at WARNING, comments on A's item, publishes B's record and returns `[]`;\n  - a failed publication returns `UNPUBLISHED_REASON`;\n  - without a team, `force` returns `unforceable(verdict)`.\n- Construction, in any of the files above:\n  - a config without a team section gives `rule.team is None` and the old verdicts;\n  - a config with a team section gives a `StartTeam` without calling out.\n\nAlso assert that no reason holds an email. Run coroutines with `asyncio.run`, through `judge` of the existing helpers. Follow the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.rule` (file `src/hscaffold/module/ticket/start/rule/rule.py`), class `StartRule`.\n\nUnchanged: the ClassVars PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON = \"Prerequisite {ticket} is not done.\", UNMERGED_REASON, FILE_REASON = \"{file} is held by {ticket}.\", LIMIT_REASON and TICKETS_FOLDER, and the methods `shared` and `unforceable`.\n\nChanged and added:\n    team: Optional[StartTeam]\n    notes: List[str]\n\n    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None, logger: Optional[Logger] = None) -> None\n    def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]\n    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict   (signature unchanged)\n\n`__init__`\n- A given `team` is always used.\n- When `team` is None and `config.team is not None`, `self.team = StartTeam(root, config)`, which calls out to nothing when it is built.\n- When `config.team` is None and no team is given, `self.team = None`: there is no team condition and every verdict is what it was before.\n- `notes` starts as `[]`.\n\n`judge`, with a team, in the branch where the plan exists and is approved:\n1. After the local file locks, and before LIMIT_REASON, it extends the reasons with `await self.team.read(row.id)`, then sets `self.notes = list(self.team.notes)`.\n2. Each prerequisite that is not done gives `StartTeam.PREREQUISITE_REASON.format(ticket=name, person=p)` when `self.team.owner(name)` gives a person `p`, and `PREREQUISITE_REASON.format(ticket=name)` otherwise.\n3. The own paths are the sorted, unique union of the plan's files and the areas of the row. The areas are the paths between backticks in `row.where`, found with `hscaffold.module.ticket.plan.fact.fact.PlannerFacts.WHERE_PATH`, with backslashes turned into `/`. It adds the reasons of `self._locks(own_paths, self.team.holders)`, which are `FILE_REASON` with the holder label as `{ticket}`: \"T1.02 of Ana\" or \"open pull request #7\". The mergeable files are left out as for local holders (D52). A team holder that shares only mergeable files does not change the place.\n4. When no reason at all remains, it calls `self.team.publish(row.id, own_paths)`. A result that is not `None` makes the verdict HELD with that one reason. Otherwise the verdict is READY.\n\n`judge`, without a team, is unchanged, and `notes` stays `[]`.\n\n`force`\n- Call it after `judge` of the same row. It logs each reason of the verdict at WARNING.\n- With a team, it calls `self.team.forced(row.id, verdict.reasons)`, then `self.team.publish(row.id, own_paths)`. It returns `self.unforceable(verdict)`, plus the unpublished reason when the publication fails. `[]` means the ticket starts on the person's word.\n- Without a team, it returns `self.unforceable(verdict)`.\n\nStartTeam (`hscaffold.module.ticket.start.rule.team.team`), which this builds on:\n    TICKET_HOLDER = \"{ticket} of {person}\"\n    PULL_HOLDER = \"open pull request #{number}\"\n    PREREQUISITE_REASON = \"Prerequisite {ticket} of {person} is not done.\"\n    UNREACHABLE_REASON = \"The {place} cannot be reached, so the start is refused.\"\n    HOST_PLACE = \"Git host\"\n    TOOL_PLACE = \"project-management tool\"\n    UNPUBLISHED_REASON = \"The areas and plan files of {ticket} cannot be published on its item, so the start is refused.\"\n    NOT_VISIBLE_NOTE = \"Other people's local work is not visible: only the pull requests the Git host shows are read.\"\n    holders: List[Tuple[str, List[str]]]\n    owners: Dict[str, str]\n    notes: List[str]\n\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None\n    def owner(self, ticket_id: str) -> Optional[str]\n    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]\n    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]\n    async def read(self, ticket_id: str) -> List[str]\n\nStand-ins (test modules written by another test-writer task of this wave, imported here, never changed here):\n\nModule `tests.module.ticket.start.rule.team.stand_in_host` (file `tests/module/ticket/start/rule/team/stand_in_host.py`).\nclass StandInGitHost(GitHostAdapter)\n    pull_requests: List[PullRequest]   (starts as [])\n    degradation: Optional[Degradation]   (starts as None; the Degradation type the Git host interface returns)\n    reachable: bool   (starts as True)\n    calls: List[str]   (starts as [])\n    def __init__(self) -> None   (it passes its base whatever the base needs)\n    def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n- `list_pull_requests` appends \"list_pull_requests\" to `calls`, raises `SEGitHostUnreachableError` when `reachable` is False, returns `degradation` when it is set, and otherwise a copy of `pull_requests`.\n- The other abstract operations of `GitHostAdapter` are implemented without calling out.\n\nModule `tests.module.ticket.start.rule.team.stand_in_tool` (file `tests/module/ticket/start/rule/team/stand_in_tool.py`).\nclass StandInBoardTool(ProjectToolAdapter)\n    items: List[BoardItem]   (starts as [])\n    item_comments: Dict[str, List[str]]   (tool_id to bodies, oldest first; starts as {})\n    reachable: bool   (starts as True)\n    degraded: Set[str]   (operation names among \"comment\" and \"comments\"; starts as empty)\n    calls: List[str]   (starts as [])\n    def __init__(self) -> None   (it passes its base whatever the base needs)\n    def list_items(self) -> List[BoardItem]\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n- Each of the three appends its name to `calls` and raises `SEProjectToolUnreachableError` when `reachable` is False.\n- `comment` returns a `Degradation` when \"comment\" is in `degraded`; otherwise it appends `body` to `item_comments[tool_id]` and returns None.\n- `comments` returns a `Degradation` when \"comments\" is in `degraded`; otherwise a copy of `item_comments.get(tool_id, [])`.\n- `list_items` returns a copy of `items`. The other abstract operations of `ProjectToolAdapter` are implemented without calling out.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/rule/team -n 2` collects the tests and fails only on the team behaviour `StartRule` does not have yet, or on the import of the stand-in and `StartTeam` modules other tasks of this wave write. `uv run pytest tests/module/ticket/start/rule -n 2` still passes for every other test. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.start.rule.rule` (file `src/hscaffold/module/ticket/start/rule/rule.py`), class `StartRule`.\n\nUnchanged: the ClassVars PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON = \"Prerequisite {ticket} is not done.\", UNMERGED_REASON, FILE_REASON = \"{file} is held by {ticket}.\", LIMIT_REASON and TICKETS_FOLDER, and the methods `shared` and `unforceable`.\n\nChanged and added:\n    team: Optional[StartTeam]\n    notes: List[str]\n\n    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None, logger: Optional[Logger] = None) -> None\n    def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]\n    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict   (signature unchanged)\n\n`__init__`\n- A given `team` is always used.\n- When `team` is None and `config.team is not None`, `self.team = StartTeam(root, config)`, which calls out to nothing when it is built.\n- When `config.team` is None and no team is given, `self.team = None`: there is no team condition and every verdict is what it was before.\n- `notes` starts as `[]`.\n\n`judge`, with a team, in the branch where the plan exists and is approved:\n1. After the local file locks, and before LIMIT_REASON, it extends the reasons with `await self.team.read(row.id)`, then sets `self.notes = list(self.team.notes)`.\n2. Each prerequisite that is not done gives `StartTeam.PREREQUISITE_REASON.format(ticket=name, person=p)` when `self.team.owner(name)` gives a person `p`, and `PREREQUISITE_REASON.format(ticket=name)` otherwise.\n3. The own paths are the sorted, unique union of the plan's files and the areas of the row. The areas are the paths between backticks in `row.where`, found with `hscaffold.module.ticket.plan.fact.fact.PlannerFacts.WHERE_PATH`, with backslashes turned into `/`. It adds the reasons of `self._locks(own_paths, self.team.holders)`, which are `FILE_REASON` with the holder label as `{ticket}`: \"T1.02 of Ana\" or \"open pull request #7\". The mergeable files are left out as for local holders (D52). A team holder that shares only mergeable files does not change the place.\n4. When no reason at all remains, it calls `self.team.publish(row.id, own_paths)`. A result that is not `None` makes the verdict HELD with that one reason. Otherwise the verdict is READY.\n\n`judge`, without a team, is unchanged, and `notes` stays `[]`.\n\n`force`\n- Call it after `judge` of the same row. It logs each reason of the verdict at WARNING.\n- With a team, it calls `self.team.forced(row.id, verdict.reasons)`, then `self.team.publish(row.id, own_paths)`. It returns `self.unforceable(verdict)`, plus the unpublished reason when the publication fails. `[]` means the ticket starts on the person's word.\n- Without a team, it returns `self.unforceable(verdict)`.\n\nStartTeam (`hscaffold.module.ticket.start.rule.team.team`), which this builds on:\n    TICKET_HOLDER = \"{ticket} of {person}\"\n    PULL_HOLDER = \"open pull request #{number}\"\n    PREREQUISITE_REASON = \"Prerequisite {ticket} of {person} is not done.\"\n    UNREACHABLE_REASON = \"The {place} cannot be reached, so the start is refused.\"\n    HOST_PLACE = \"Git host\"\n    TOOL_PLACE = \"project-management tool\"\n    UNPUBLISHED_REASON = \"The areas and plan files of {ticket} cannot be published on its item, so the start is refused.\"\n    NOT_VISIBLE_NOTE = \"Other people's local work is not visible: only the pull requests the Git host shows are read.\"\n    holders: List[Tuple[str, List[str]]]\n    owners: Dict[str, str]\n    notes: List[str]\n\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None\n    def owner(self, ticket_id: str) -> Optional[str]\n    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]\n    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]\n    async def read(self, ticket_id: str) -> List[str]\n\nStand-ins (test modules written by another test-writer task of this wave, imported here, never changed here):\n\nModule `tests.module.ticket.start.rule.team.stand_in_host` (file `tests/module/ticket/start/rule/team/stand_in_host.py`).\nclass StandInGitHost(GitHostAdapter)\n    pull_requests: List[PullRequest]   (starts as [])\n    degradation: Optional[Degradation]   (starts as None; the Degradation type the Git host interface returns)\n    reachable: bool   (starts as True)\n    calls: List[str]   (starts as [])\n    def __init__(self) -> None   (it passes its base whatever the base needs)\n    def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n- `list_pull_requests` appends \"list_pull_requests\" to `calls`, raises `SEGitHostUnreachableError` when `reachable` is False, returns `degradation` when it is set, and otherwise a copy of `pull_requests`.\n- The other abstract operations of `GitHostAdapter` are implemented without calling out.\n\nModule `tests.module.ticket.start.rule.team.stand_in_tool` (file `tests/module/ticket/start/rule/team/stand_in_tool.py`).\nclass StandInBoardTool(ProjectToolAdapter)\n    items: List[BoardItem]   (starts as [])\n    item_comments: Dict[str, List[str]]   (tool_id to bodies, oldest first; starts as {})\n    reachable: bool   (starts as True)\n    degraded: Set[str]   (operation names among \"comment\" and \"comments\"; starts as empty)\n    calls: List[str]   (starts as [])\n    def __init__(self) -> None   (it passes its base whatever the base needs)\n    def list_items(self) -> List[BoardItem]\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n- Each of the three appends its name to `calls` and raises `SEProjectToolUnreachableError` when `reachable` is False.\n- `comment` returns a `Degradation` when \"comment\" is in `degraded`; otherwise it appends `body` to `item_comments[tool_id]` and returns None.\n- `comments` returns a `Degradation` when \"comments\" is in `degraded`; otherwise a copy of `item_comments.get(tool_id, [])`.\n- `list_items` returns a copy of `items`. The other abstract operations of `ProjectToolAdapter` are implemented without calling out.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the optional comment operations of the project-management interface",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/pm/test_comment.py"
    ],
    "brief": "Write the tests of the two optional operations the project-management tool interface gains. `comment` writes a comment on an item and `comments` reads them. The start rule publishes the areas and plan files of a ticket as a comment on its item (UC-F9-04, Proposed, followed as written). They are concrete methods of `ProjectToolAdapter` that degrade by default, like `assignee`. They are not added to `OPERATIONS`, so no existing adapter, contract or test changes. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), and the project-management tool interface (docs/technical/interfaces/pm-tool.md). One class, `TestProjectToolAdapterComment`, in `tests/extension/adapter/pm/test_comment.py`, on `tests.extension.adapter.pm.stub_pm_tool.StubPmToolAdapter` (read only). Cover these cases:\n- `comment` returns a `Degradation` with `adapter == \"stub\"`, `operation == \"comment\"` and a reason and an instead that are not empty;\n- `comments` does the same with `operation == \"comments\"`;\n- each logs one WARNING;\n- neither is abstract;\n- neither is in `ProjectToolAdapter.OPERATIONS` nor in `CONTRACT.operations`.\nFollow the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.pm.tool`, class `ProjectToolAdapter(ABC)`. It gains two concrete (not abstract) public methods under \"Publicly Exposed Methods\", after `assignee`:\n\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n\n- `Degradation` is `hscaffold.model.extension.adapter.pm.degradation.degradation.Degradation`.\n- The default `comment` returns `self._degrade(\"comment\", \"The adapter cannot write a comment on an item\", \"Write the comment on the item by hand\")`.\n- The default `comments` returns `self._degrade(\"comments\", \"The adapter cannot read the comments of an item\", \"Read the comments of the item by hand\")`.\n- They are NOT added to `OPERATIONS` or `CONTRACT`: they are optional operations with a degrading default, as `assignee` is.\n- An adapter that implements them returns `None` from `comment` once the comment is written, and from `comments` the bodies, oldest first. It raises `SEProjectToolError` subclasses on a failed call.",
    "done_when": "`uv run pytest tests/extension/adapter/pm/test_comment.py -n 2` collects the tests and fails only because `ProjectToolAdapter` has no `comment` or `comments` yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.extension.adapter.pm.tool`, class `ProjectToolAdapter(ABC)`. It gains two concrete (not abstract) public methods under \"Publicly Exposed Methods\", after `assignee`:\n\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n\n- `Degradation` is `hscaffold.model.extension.adapter.pm.degradation.degradation.Degradation`.\n- The default `comment` returns `self._degrade(\"comment\", \"The adapter cannot write a comment on an item\", \"Write the comment on the item by hand\")`.\n- The default `comments` returns `self._degrade(\"comments\", \"The adapter cannot read the comments of an item\", \"Read the comments of the item by hand\")`.\n- They are NOT added to `OPERATIONS` or `CONTRACT`: they are optional operations with a degrading default, as `assignee` is.\n- An adapter that implements them returns `None` from `comment` once the comment is written, and from `comments` the bodies, oldest first. It raises `SEProjectToolError` subclasses on a failed call.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: GitHub Projects writes and reads the comments of an issue",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/pm/github/comment/test_comment.py",
      "tests/contract/pm/github/recording/board.py",
      "tests/contract/pm/github/recording/api.py"
    ],
    "brief": "Write the contract tests of `comment` and `comments` on the GitHub Projects adapter. The start rule publishes a ticket's areas and plan files as a comment on its item, reads the other people's records from theirs, and leaves a comment on a forced overlap (UC-F9-04, BR-F9-04, Proposed, followed as written). Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), the project-management tool interface (docs/technical/interfaces/pm-tool.md), and Security (docs/specs/05-non-functional/security.md). `tests/contract/pm/github/` already holds five test files, so the new one goes in the sub-folder `comment/`. One class, `TestGitHubProjectAdapterComment`, using the fixtures of `tests/contract/pm/github/conftest.py` (`github_adapter`, `recorded_api`), which stays as it is. Extend the recorded API so that it serves the REST comment endpoints of an issue: `RepositoryBoard.rest` in `recording/board.py`, plus a `comments(issue_id)` accessor or a `seed_comment(issue_id, body)` seeder in `recording/api.py` and `board.py`. The endpoints are POST and GET `/repos/{owner}/{repository}/issues/{number}/comments`, with `per_page` and `page` paging. Keep every existing answer unchanged. Cover these cases:\n- a written comment reads back;\n- the comments come oldest first;\n- more than 100 comments are paged;\n- an unknown issue id raises `SEProjectToolRefusedError`;\n- a failed call (`recorded_api.fail_next`) raises an `SEProjectToolError` subclass;\n- the logs never hold the token.\nFollow the Tests section of AGENT.md. Run the whole `tests/contract/pm/github` folder to check that the recording still serves the existing tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.pm.github.github`, class `GitHubProjectAdapter(ProjectToolAdapter)`. It gains:\n\n    COMMENTS_PAGE: ClassVar[int] = 100\n\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n\n`comment`\n- It reads the issue with `self._node(\"comment\", tool_id)`, which uses the Issue GraphQL document and its `number`, and takes owner and repository from `self._coordinates(\"comment\")`.\n- Then it calls `self._api(\"comment\").rest(\"comment\", \"POST\", f\"/repos/{owner}/{repository}/issues/{number}/comments\", {\"body\": body})`, logs INFO and returns `None`.\n\n`comments`\n- It uses the same node and coordinates, with the operation `\"comments\"`.\n- For page = 1, 2, ... it calls `rest(\"comments\", \"GET\", f\"/repos/{owner}/{repository}/issues/{number}/comments?per_page={COMMENTS_PAGE}&page={page}\")`, until a page holds fewer than `COMMENTS_PAGE` entries.\n- It returns the `body` of every comment, oldest first. An entry's missing body is read as `\"\"`.\n\nBoth methods\n- They raise `SEProjectToolRefusedError` when there is no such issue (raised by `_node`), and the `SEProjectToolError` subclasses `GitHubApiClient` raises on a failed call.\n- They add no GraphQL document.\n- The base `ProjectToolAdapter` defaults they override degrade, with the operation names \"comment\" and \"comments\". They are not in `OPERATIONS`.",
    "done_when": "`uv run pytest tests/contract/pm/github/comment -n 2` collects the tests and fails only because `GitHubProjectAdapter` does not override `comment` or `comments` yet. `uv run pytest tests/contract/pm -n 2` passes for every other test. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.extension.adapter.pm.github.github`, class `GitHubProjectAdapter(ProjectToolAdapter)`. It gains:\n\n    COMMENTS_PAGE: ClassVar[int] = 100\n\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n\n`comment`\n- It reads the issue with `self._node(\"comment\", tool_id)`, which uses the Issue GraphQL document and its `number`, and takes owner and repository from `self._coordinates(\"comment\")`.\n- Then it calls `self._api(\"comment\").rest(\"comment\", \"POST\", f\"/repos/{owner}/{repository}/issues/{number}/comments\", {\"body\": body})`, logs INFO and returns `None`.\n\n`comments`\n- It uses the same node and coordinates, with the operation `\"comments\"`.\n- For page = 1, 2, ... it calls `rest(\"comments\", \"GET\", f\"/repos/{owner}/{repository}/issues/{number}/comments?per_page={COMMENTS_PAGE}&page={page}\")`, until a page holds fewer than `COMMENTS_PAGE` entries.\n- It returns the `body` of every comment, oldest first. An entry's missing body is read as `\"\"`.\n\nBoth methods\n- They raise `SEProjectToolRefusedError` when there is no such issue (raised by `_node`), and the `SEProjectToolError` subclasses `GitHubApiClient` raises on a failed call.\n- They add no GraphQL document.\n- The base `ProjectToolAdapter` defaults they override degrade, with the operation names \"comment\" and \"comments\". They are not in `OPERATIONS`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Add the optional comment operations to the project-management interface",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/extension/adapter/pm/tool.py"
    ],
    "brief": "Add `comment` and `comments` to `ProjectToolAdapter` as concrete methods that degrade by default, like `assignee`, without adding them to `OPERATIONS` or `CONTRACT`. TICKET.md's assumption asks for the smallest operation needed for the start rule to publish and read the records on the items (UC-F9-04, Proposed, followed as written). Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), and the project-management tool interface (docs/technical/interfaces/pm-tool.md). Place both under \"Publicly Exposed Methods\" after `assignee`, with Google docstrings (Args, Returns) in British English. Follow AGENT.md: typing from `typing`, no `|` union, lazy logging. The `_degrade` call does the WARNING log. Make `tests/extension/adapter/pm/test_comment.py` pass, and keep `tests/extension/adapter/pm/test_project_tool.py` and `tests/contract/pm` passing.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.pm.tool`, class `ProjectToolAdapter(ABC)`. It gains two concrete (not abstract) public methods under \"Publicly Exposed Methods\", after `assignee`:\n\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n\n- `Degradation` is `hscaffold.model.extension.adapter.pm.degradation.degradation.Degradation`.\n- The default `comment` returns `self._degrade(\"comment\", \"The adapter cannot write a comment on an item\", \"Write the comment on the item by hand\")`.\n- The default `comments` returns `self._degrade(\"comments\", \"The adapter cannot read the comments of an item\", \"Read the comments of the item by hand\")`.\n- They are NOT added to `OPERATIONS` or `CONTRACT`: they are optional operations with a degrading default, as `assignee` is.\n- An adapter that implements them returns `None` from `comment` once the comment is written, and from `comments` the bodies, oldest first. It raises `SEProjectToolError` subclasses on a failed call.",
    "done_when": "`uv run pytest tests/extension/adapter/pm tests/contract/pm -n 2` passes. `uv run ruff check src/hscaffold/extension/adapter/pm/tool.py`, `uv run mypy src/hscaffold/extension/adapter/pm/tool.py` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.extension.adapter.pm.tool`, class `ProjectToolAdapter(ABC)`. It gains two concrete (not abstract) public methods under \"Publicly Exposed Methods\", after `assignee`:\n\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n\n- `Degradation` is `hscaffold.model.extension.adapter.pm.degradation.degradation.Degradation`.\n- The default `comment` returns `self._degrade(\"comment\", \"The adapter cannot write a comment on an item\", \"Write the comment on the item by hand\")`.\n- The default `comments` returns `self._degrade(\"comments\", \"The adapter cannot read the comments of an item\", \"Read the comments of the item by hand\")`.\n- They are NOT added to `OPERATIONS` or `CONTRACT`: they are optional operations with a degrading default, as `assignee` is.\n- An adapter that implements them returns `None` from `comment` once the comment is written, and from `comments` the bodies, oldest first. It raises `SEProjectToolError` subclasses on a failed call.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Read the changed files of an open pull request through Git",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/team/__init__.py",
      "src/hscaffold/module/ticket/start/rule/team/change/__init__.py",
      "src/hscaffold/module/ticket/start/rule/team/change/change.py"
    ],
    "brief": "Create the package `hscaffold.module.ticket.start.rule.team` (an empty `__init__.py`) and its sub-package `change` with `PullRequestChanges`. It reads the files an open pull request changes from the person's own clone (UC-F9-04 step 4). The Git host interface has no such read, so Git does it and the interface stays unchanged. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), the repository layout (docs/specs/03-technical/repository-layout.md), Platforms (docs/specs/05-non-functional/platforms.md) and Security (docs/specs/05-non-functional/security.md). Build each Git invocation only through `GitCommandFactory` (the runnable-factory and process-runnable conventions), and await `execute()`. Follow AGENT.md:\n- the module layer may import `core` and `model`;\n- Google docstrings with an Attributes section that lists the ClassVars;\n- the logger is stored in the class and is the last constructor argument;\n- DEBUG for each step and WARNING for each failure path, naming only the pull request number;\n- no module-level code.\nMake `tests/module/ticket/start/rule/team/change/test_change.py` pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.change.change` (file `src/hscaffold/module/ticket/start/rule/team/change/change.py`).\n\nclass PullRequestChanges  (no base class; it logs)\n    REMOTE: ClassVar[str] = \"origin\"\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"\n    GIT_TIMEOUT_S: ClassVar[int] = 120\n    root: Path\n    logger: Logger\n\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    async def files(self, request: PullRequest) -> Optional[List[str]]\n\n- `request` is `hscaffold.model.extension.adapter.git.pull.request.request.PullRequest`, which has the fields number, address, head, base, state, draft, labels, checks and approvals.\n- `files` runs Git in `root`, each invocation through `hscaffold.core.git.command.factory.factory.GitCommandFactory(GIT_EXECUTABLE, arguments, root, GIT_TIMEOUT_S).create()`, then `await command.execute()`, then it reads `command.exit_code` and `command.stdout` (bytes). The invocations are:\n  1. `[\"fetch\", \"--quiet\", \"--no-tags\", REMOTE, \"+refs/heads/<base>:refs/remotes/<REMOTE>/<base>\", \"+refs/heads/<head>:refs/remotes/<REMOTE>/<head>\"]`\n  2. `[\"diff\", \"--name-only\", \"<REMOTE>/<base>...<REMOTE>/<head>\"]`\n- It returns the changed paths: stripped, POSIX (`/`), unique and sorted. It returns `[]` when the head changes nothing.\n- It returns `None` and never raises in three cases: Git cannot start or times out (`hscaffold.core.git.exception.SEGitError` is caught), the fetch exits non-zero, or the diff exits non-zero (an unknown head or base, or no remote). Each case logs one WARNING that names only the pull request number.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/team/change -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start/rule/team`, `uv run mypy src/hscaffold/module/ticket/start/rule/team` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.start.rule.team.change.change` (file `src/hscaffold/module/ticket/start/rule/team/change/change.py`).\n\nclass PullRequestChanges  (no base class; it logs)\n    REMOTE: ClassVar[str] = \"origin\"\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"\n    GIT_TIMEOUT_S: ClassVar[int] = 120\n    root: Path\n    logger: Logger\n\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    async def files(self, request: PullRequest) -> Optional[List[str]]\n\n- `request` is `hscaffold.model.extension.adapter.git.pull.request.request.PullRequest`, which has the fields number, address, head, base, state, draft, labels, checks and approvals.\n- `files` runs Git in `root`, each invocation through `hscaffold.core.git.command.factory.factory.GitCommandFactory(GIT_EXECUTABLE, arguments, root, GIT_TIMEOUT_S).create()`, then `await command.execute()`, then it reads `command.exit_code` and `command.stdout` (bytes). The invocations are:\n  1. `[\"fetch\", \"--quiet\", \"--no-tags\", REMOTE, \"+refs/heads/<base>:refs/remotes/<REMOTE>/<base>\", \"+refs/heads/<head>:refs/remotes/<REMOTE>/<head>\"]`\n  2. `[\"diff\", \"--name-only\", \"<REMOTE>/<base>...<REMOTE>/<head>\"]`\n- It returns the changed paths: stripped, POSIX (`/`), unique and sorted. It returns `[]` when the head changes nothing.\n- It returns `None` and never raises in three cases: Git cannot start or times out (`hscaffold.core.git.exception.SEGitError` is caught), the fetch exits non-zero, or the diff exits non-zero (an unknown head or base, or no remote). Each case logs one WARNING that names only the pull request number.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Write and read the published record of a ticket's areas and plan files",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/team/publication/__init__.py",
      "src/hscaffold/module/ticket/start/rule/team/publication/publication.py"
    ],
    "brief": "Create `StartPublication` in the sub-package `publication` of `hscaffold.module.ticket.start.rule.team`. It writes the comment body that publishes a ticket's areas and plan files on its item, and reads the last record of a ticket from an item's comments (UC-F9-04 steps 5 and 8, Proposed, followed as written). The parent `team/__init__.py` belongs to another task of this wave. Do not create it: the package imports as a namespace portion until both are integrated. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md) and Platforms (docs/specs/05-non-functional/platforms.md). Follow AGENT.md:\n- the texts are ClassVars, listed under Attributes;\n- a Google docstring on every method;\n- DEBUG logs for the decisions;\n- no module-level code, no `|` union.\nMake `tests/module/ticket/start/rule/team/publication/test_publication.py` pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.publication.publication` (file `src/hscaffold/module/ticket/start/rule/team/publication/publication.py`).\n\nclass StartPublication  (no base class; it logs)\n    MARKER: ClassVar[str] = \"<!-- hscaffold-start: {ticket} -->\"\n    HEADING: ClassVar[str] = \"The areas and plan files of {ticket}, published by its start rule:\"\n    PATH_LINE: ClassVar[str] = \"- `{path}`\"\n    logger: Logger\n\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def body(self, ticket_id: str, paths: Sequence[str]) -> str\n    def paths(self, ticket_id: str, comments: Sequence[str]) -> Optional[List[str]]\n\n- `body` gives these lines, joined with `\"\\n\"`, with a trailing `\"\\n\"`: `MARKER.format(ticket=ticket_id)`, `\"\"`, `HEADING.format(ticket=ticket_id)`, `\"\"`, then one `PATH_LINE.format(path=p)` per path. Before they are written, the paths have backslashes turned into `/`, are stripped, lose any empty one, and are made unique and sorted. With no path, the body is the marker, the blank line, the heading and the trailing newline.\n- `paths` takes `comments` in the tool's order, oldest first. The record is the LAST comment whose first non-empty line, stripped, equals `MARKER.format(ticket=ticket_id)`. It returns the paths of the record's lines that match `PATH_LINE`, sorted. A record with no path line gives `[]`. It returns `None` when no comment is a record of that ticket, and a record of another ticket is not one. It never raises.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/team/publication -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start/rule/team/publication`, `uv run mypy src/hscaffold/module/ticket/start/rule/team/publication` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.start.rule.team.publication.publication` (file `src/hscaffold/module/ticket/start/rule/team/publication/publication.py`).\n\nclass StartPublication  (no base class; it logs)\n    MARKER: ClassVar[str] = \"<!-- hscaffold-start: {ticket} -->\"\n    HEADING: ClassVar[str] = \"The areas and plan files of {ticket}, published by its start rule:\"\n    PATH_LINE: ClassVar[str] = \"- `{path}`\"\n    logger: Logger\n\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def body(self, ticket_id: str, paths: Sequence[str]) -> str\n    def paths(self, ticket_id: str, comments: Sequence[str]) -> Optional[List[str]]\n\n- `body` gives these lines, joined with `\"\\n\"`, with a trailing `\"\\n\"`: `MARKER.format(ticket=ticket_id)`, `\"\"`, `HEADING.format(ticket=ticket_id)`, `\"\"`, then one `PATH_LINE.format(path=p)` per path. Before they are written, the paths have backslashes turned into `/`, are stripped, lose any empty one, and are made unique and sorted. With no path, the body is the marker, the blank line, the heading and the trailing newline.\n- `paths` takes `comments` in the tool's order, oldest first. The record is the LAST comment whose first non-empty line, stripped, equals `MARKER.format(ticket=ticket_id)`. It returns the paths of the record's lines that match `PATH_LINE`, sorted. A record with no path line gives `[]`. It returns `None` when no comment is a record of that ticket, and a record of another ticket is not one. It never raises.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "GitHub Projects: write and read the comments of an issue over REST",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K07"
    ],
    "files": [
      "src/hscaffold/extension/adapter/pm/github/github.py"
    ],
    "brief": "Override `comment` and `comments` in `GitHubProjectAdapter` over the REST comments endpoints of an issue, so that a GitHub board carries the start rule's published records and its `--force` comments (UC-F9-04, BR-F9-04, Proposed, followed as written). Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), the project-management tool interface (docs/technical/interfaces/pm-tool.md), and Security (docs/specs/05-non-functional/security.md). Reuse `_node`, `_coordinates` and `_api(...).rest(...)`. Add no GraphQL document: `tests/contract/pm/github/query/test_document.py` counts them. Log INFO for a written comment and DEBUG for each page read, never the token or a body. Write Google docstrings with Args, Returns and Raises. Follow AGENT.md's class layout: the new public methods go under \"Publicly Exposed Methods\", sync, and `COMMENTS_PAGE` goes with the other ClassVars in the class's Attributes. Make `tests/contract/pm/github/comment/test_comment.py` pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.pm.github.github`, class `GitHubProjectAdapter(ProjectToolAdapter)`. It gains:\n\n    COMMENTS_PAGE: ClassVar[int] = 100\n\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n\n`comment`\n- It reads the issue with `self._node(\"comment\", tool_id)`, which uses the Issue GraphQL document and its `number`, and takes owner and repository from `self._coordinates(\"comment\")`.\n- Then it calls `self._api(\"comment\").rest(\"comment\", \"POST\", f\"/repos/{owner}/{repository}/issues/{number}/comments\", {\"body\": body})`, logs INFO and returns `None`.\n\n`comments`\n- It uses the same node and coordinates, with the operation `\"comments\"`.\n- For page = 1, 2, ... it calls `rest(\"comments\", \"GET\", f\"/repos/{owner}/{repository}/issues/{number}/comments?per_page={COMMENTS_PAGE}&page={page}\")`, until a page holds fewer than `COMMENTS_PAGE` entries.\n- It returns the `body` of every comment, oldest first. An entry's missing body is read as `\"\"`.\n\nBoth methods\n- They raise `SEProjectToolRefusedError` when there is no such issue (raised by `_node`), and the `SEProjectToolError` subclasses `GitHubApiClient` raises on a failed call.\n- They add no GraphQL document.\n- The base `ProjectToolAdapter` defaults they override degrade, with the operation names \"comment\" and \"comments\". They are not in `OPERATIONS`.",
    "done_when": "`uv run pytest tests/contract/pm -n 2` passes. `uv run ruff check src/hscaffold/extension/adapter/pm/github/github.py`, `uv run mypy src/hscaffold/extension/adapter/pm/github/github.py` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.extension.adapter.pm.github.github`, class `GitHubProjectAdapter(ProjectToolAdapter)`. It gains:\n\n    COMMENTS_PAGE: ClassVar[int] = 100\n\n    def comment(self, tool_id: str, body: str) -> Optional[Degradation]\n    def comments(self, tool_id: str) -> Union[List[str], Degradation]\n\n`comment`\n- It reads the issue with `self._node(\"comment\", tool_id)`, which uses the Issue GraphQL document and its `number`, and takes owner and repository from `self._coordinates(\"comment\")`.\n- Then it calls `self._api(\"comment\").rest(\"comment\", \"POST\", f\"/repos/{owner}/{repository}/issues/{number}/comments\", {\"body\": body})`, logs INFO and returns `None`.\n\n`comments`\n- It uses the same node and coordinates, with the operation `\"comments\"`.\n- For page = 1, 2, ... it calls `rest(\"comments\", \"GET\", f\"/repos/{owner}/{repository}/issues/{number}/comments?per_page={COMMENTS_PAGE}&page={page}\")`, until a page holds fewer than `COMMENTS_PAGE` entries.\n- It returns the `body` of every comment, oldest first. An entry's missing body is read as `\"\"`.\n\nBoth methods\n- They raise `SEProjectToolRefusedError` when there is no such issue (raised by `_node`), and the `SEProjectToolError` subclasses `GitHubApiClient` raises on a failed call.\n- They add no GraphQL document.\n- The base `ProjectToolAdapter` defaults they override degrade, with the operation names \"comment\" and \"comments\". They are not in `OPERATIONS`.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "StartTeam: read every person's open tickets, pull requests and records",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K07",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/team/team.py"
    ],
    "brief": "Create `StartTeam`, the condition of the start rule across every person's tickets.\n\nSpecs:\n- UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), steps 3 to 8, 3a, 3b, 6a, 7a and 8b;\n- BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md);\n- FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md);\n- E-F9-03 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md);\n- D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md);\n- the Git host and project-management interfaces (docs/technical/interfaces/git-host.md, docs/technical/interfaces/pm-tool.md);\n- Security (docs/specs/05-non-functional/security.md).\n\nIt reads the board's items and their claimants through the project-management adapter, and the records other people published through `comments`. It reads the open pull requests through the Git host adapter, and their changed files through `PullRequestChanges`. It publishes this ticket's record and comments on the other people's items on `--force`.\n\nLayers (D54): `module` may import `extension` (the adapters and `AdapterLookup`), `core` and `model`.\n\nFollow AGENT.md:\n- texts as ClassVars, listed under Attributes;\n- the sync public methods before the async `read`;\n- the logger is the last constructor argument;\n- lazy logs, with DEBUG for decisions, INFO for what was published or commented, and WARNING for each degraded or unreachable path;\n- never log a token, an email or a comment body.\n\nCatch only `SEProjectToolError` and `SEGitHostError`. Make `tests/module/ticket/start/rule/team/team` pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.team.team` (file `src/hscaffold/module/ticket/start/rule/team/team.py`).\n\nclass StartTeam  (no base class; it logs)\n    TICKET_HOLDER: ClassVar[str] = \"{ticket} of {person}\"\n    PULL_HOLDER: ClassVar[str] = \"open pull request #{number}\"\n    PREREQUISITE_REASON: ClassVar[str] = \"Prerequisite {ticket} of {person} is not done.\"\n    UNREACHABLE_REASON: ClassVar[str] = \"The {place} cannot be reached, so the start is refused.\"\n    HOST_PLACE: ClassVar[str] = \"Git host\"\n    TOOL_PLACE: ClassVar[str] = \"project-management tool\"\n    UNREAD_PULL_REASON: ClassVar[str] = \"The changed files of open pull request #{number} cannot be read, so the start is refused.\"\n    UNREAD_RECORD_REASON: ClassVar[str] = \"The record of {ticket} cannot be read from its item, so the start is refused.\"\n    UNPUBLISHED_REASON: ClassVar[str] = \"The areas and plan files of {ticket} cannot be published on its item, so the start is refused.\"\n    NOT_VISIBLE_NOTE: ClassVar[str] = \"Other people's local work is not visible: only the pull requests the Git host shows are read.\"\n    FORCED_COMMENT: ClassVar[str] = \"{ticket} of {person} was started with --force although it overlaps this ticket: {reasons}\"\n    UNKNOWN_PERSON: ClassVar[str] = \"the person starting\"\n    root: Path\n    config: HarnessConfig\n    host: Optional[GitHostAdapter]\n    tool: Optional[ProjectToolAdapter]\n    changes: PullRequestChanges\n    publication: StartPublication\n    holders: List[Tuple[str, List[str]]]\n    owners: Dict[str, str]\n    notes: List[str]\n    person: Optional[str]\n    logger: Logger\n\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None\n    def owner(self, ticket_id: str) -> Optional[str]\n    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]\n    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]\n    async def read(self, ticket_id: str) -> List[str]\n\nImports it builds on:\n- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`. `config.project_management.tool` is a `hscaffold.model.core.config.pm.enums.ProjectManagementTool`, and `NONE` means no tool.\n- `GitHostAdapter`: `hscaffold.extension.adapter.git.host`. Its `list_pull_requests(PullRequestState.OPEN)` returns `Union[List[PullRequest], Degradation]` and may raise `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).\n- `ProjectToolAdapter`: `hscaffold.extension.adapter.pm.tool`. Its `list_items() -> List[BoardItem]`, `comment(tool_id: str, body: str) -> Optional[Degradation]` and `comments(tool_id: str) -> Union[List[str], Degradation]` may raise `SEProjectToolError` (`hscaffold.model.extension.adapter.pm.exception`).\n- `BoardItem` has roadmap_id, tool_id, column (`Optional[TicketState]`), closed and assignee (`Optional[ToolAccount]` with id and display_name). `TicketState` is `hscaffold.model.extension.adapter.pm.enums.TicketState`.\n- `PullRequestChanges` (`hscaffold.module.ticket.start.rule.team.change.change`): `async files(request: PullRequest) -> Optional[List[str]]`.\n- `StartPublication` (`hscaffold.module.ticket.start.rule.team.publication.publication`): `body(ticket_id, paths) -> str` and `paths(ticket_id, comments) -> Optional[List[str]]`.\n- The lookup is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`.\n\n`__init__`\n- It calls out to nothing. `changes` defaults to `PullRequestChanges(root)` and `publication` to `StartPublication()`.\n- A host or tool left `None` is built by `read` at first use: `AdapterLookup().git_host(config)` and `AdapterLookup().project_tool(config)`.\n- The tool is never built when `config.project_management.tool is ProjectManagementTool.NONE`.\n\n`read`\n- It first empties holders, owners, notes, person and the items it remembers.\n- Tool (unless NONE):\n  - It calls `list_items()`. On `SEProjectToolError` it logs a WARNING and returns `[UNREACHABLE_REASON.format(place=TOOL_PLACE)]` at once.\n  - The own item is the one with `roadmap_id == ticket_id`. `person` is its assignee's `display_name`, or `None`.\n  - Another person's item is one with `roadmap_id != ticket_id`, not closed, `column` not `TicketState.DONE`, and an assignee whose id differs from the own item's assignee id. With no own item, or an unassigned one, every assigned item counts.\n  - For each such item, `owners[roadmap_id] = assignee.display_name`.\n  - When the item has a `tool_id`, it calls `tool.comments(tool_id)`. A `Degradation` or an `SEProjectToolError` adds `UNREAD_RECORD_REASON.format(ticket=roadmap_id)`. Otherwise `publication.paths(roadmap_id, comments)` is read, and a result that is not `None` adds the holder `(TICKET_HOLDER.format(ticket=roadmap_id, person=name), paths)`.\n- Tool NONE: it adds `NOT_VISIBLE_NOTE` to notes.\n- Host:\n  - It calls `list_pull_requests(PullRequestState.OPEN)`. `SEGitHostError` adds `UNREACHABLE_REASON.format(place=HOST_PLACE)`. A `Degradation` reads nothing and is logged at DEBUG.\n  - It leaves out each pull request whose `head.rsplit(\"/\", 1)[-1]` is `ticket_id`, or a roadmap id of an item held by the own item's assignee.\n  - For every other pull request it awaits `changes.files(pr)`. `None` adds `UNREAD_PULL_REASON.format(number=pr.number)`. Otherwise it adds the holder `(PULL_HOLDER.format(number=pr.number), files)`.\n- holders are sorted by label. It returns the refusal reasons, the tool's first and then the host's, `[]` when everything was read.\n\n`owner`\n- It gives `owners.get(ticket_id)` from the last `read`.\n\n`publish`\n- Call it after `read`.\n- Tool NONE: it returns `None` and writes nothing.\n- No own item, or an own item without a `tool_id`: it returns `UNPUBLISHED_REASON.format(ticket=ticket_id)`.\n- When `publication.paths(ticket_id, tool.comments(tool_id))` already equals the sorted paths, it returns `None` without writing. A degraded read of the comments is no match.\n- Otherwise it calls `tool.comment(tool_id, publication.body(ticket_id, paths))`. A `Degradation` or an `SEProjectToolError` returns `UNPUBLISHED_REASON` (logged at WARNING). Success logs INFO and returns `None`.\n\n`forced`\n- Call it after `read`.\n- For each ticket of `owners` whose `TICKET_HOLDER` label is a substring of any reason, and whose item has a `tool_id`, it comments `FORCED_COMMENT.format(ticket=ticket_id, person=person or UNKNOWN_PERSON, reasons=\" \".join(reasons))`.\n- A `Degradation` or an `SEProjectToolError` is logged at WARNING and skipped.\n- It returns the tickets commented, sorted. Tool NONE gives `[]`.\n\nWhat it logs and prints\n- Reasons, notes and logs name only tickets, paths, pull request numbers and display names: never an email or a token.",
    "done_when": "`uv run pytest tests/module/ticket/start/rule/team -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/start/rule/team`, `uv run mypy src/hscaffold/module/ticket/start/rule/team` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.start.rule.team.team` (file `src/hscaffold/module/ticket/start/rule/team/team.py`).\n\nclass StartTeam  (no base class; it logs)\n    TICKET_HOLDER: ClassVar[str] = \"{ticket} of {person}\"\n    PULL_HOLDER: ClassVar[str] = \"open pull request #{number}\"\n    PREREQUISITE_REASON: ClassVar[str] = \"Prerequisite {ticket} of {person} is not done.\"\n    UNREACHABLE_REASON: ClassVar[str] = \"The {place} cannot be reached, so the start is refused.\"\n    HOST_PLACE: ClassVar[str] = \"Git host\"\n    TOOL_PLACE: ClassVar[str] = \"project-management tool\"\n    UNREAD_PULL_REASON: ClassVar[str] = \"The changed files of open pull request #{number} cannot be read, so the start is refused.\"\n    UNREAD_RECORD_REASON: ClassVar[str] = \"The record of {ticket} cannot be read from its item, so the start is refused.\"\n    UNPUBLISHED_REASON: ClassVar[str] = \"The areas and plan files of {ticket} cannot be published on its item, so the start is refused.\"\n    NOT_VISIBLE_NOTE: ClassVar[str] = \"Other people's local work is not visible: only the pull requests the Git host shows are read.\"\n    FORCED_COMMENT: ClassVar[str] = \"{ticket} of {person} was started with --force although it overlaps this ticket: {reasons}\"\n    UNKNOWN_PERSON: ClassVar[str] = \"the person starting\"\n    root: Path\n    config: HarnessConfig\n    host: Optional[GitHostAdapter]\n    tool: Optional[ProjectToolAdapter]\n    changes: PullRequestChanges\n    publication: StartPublication\n    holders: List[Tuple[str, List[str]]]\n    owners: Dict[str, str]\n    notes: List[str]\n    person: Optional[str]\n    logger: Logger\n\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None\n    def owner(self, ticket_id: str) -> Optional[str]\n    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]\n    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]\n    async def read(self, ticket_id: str) -> List[str]\n\nImports it builds on:\n- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`. `config.project_management.tool` is a `hscaffold.model.core.config.pm.enums.ProjectManagementTool`, and `NONE` means no tool.\n- `GitHostAdapter`: `hscaffold.extension.adapter.git.host`. Its `list_pull_requests(PullRequestState.OPEN)` returns `Union[List[PullRequest], Degradation]` and may raise `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).\n- `ProjectToolAdapter`: `hscaffold.extension.adapter.pm.tool`. Its `list_items() -> List[BoardItem]`, `comment(tool_id: str, body: str) -> Optional[Degradation]` and `comments(tool_id: str) -> Union[List[str], Degradation]` may raise `SEProjectToolError` (`hscaffold.model.extension.adapter.pm.exception`).\n- `BoardItem` has roadmap_id, tool_id, column (`Optional[TicketState]`), closed and assignee (`Optional[ToolAccount]` with id and display_name). `TicketState` is `hscaffold.model.extension.adapter.pm.enums.TicketState`.\n- `PullRequestChanges` (`hscaffold.module.ticket.start.rule.team.change.change`): `async files(request: PullRequest) -> Optional[List[str]]`.\n- `StartPublication` (`hscaffold.module.ticket.start.rule.team.publication.publication`): `body(ticket_id, paths) -> str` and `paths(ticket_id, comments) -> Optional[List[str]]`.\n- The lookup is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`.\n\n`__init__`\n- It calls out to nothing. `changes` defaults to `PullRequestChanges(root)` and `publication` to `StartPublication()`.\n- A host or tool left `None` is built by `read` at first use: `AdapterLookup().git_host(config)` and `AdapterLookup().project_tool(config)`.\n- The tool is never built when `config.project_management.tool is ProjectManagementTool.NONE`.\n\n`read`\n- It first empties holders, owners, notes, person and the items it remembers.\n- Tool (unless NONE):\n  - It calls `list_items()`. On `SEProjectToolError` it logs a WARNING and returns `[UNREACHABLE_REASON.format(place=TOOL_PLACE)]` at once.\n  - The own item is the one with `roadmap_id == ticket_id`. `person` is its assignee's `display_name`, or `None`.\n  - Another person's item is one with `roadmap_id != ticket_id`, not closed, `column` not `TicketState.DONE`, and an assignee whose id differs from the own item's assignee id. With no own item, or an unassigned one, every assigned item counts.\n  - For each such item, `owners[roadmap_id] = assignee.display_name`.\n  - When the item has a `tool_id`, it calls `tool.comments(tool_id)`. A `Degradation` or an `SEProjectToolError` adds `UNREAD_RECORD_REASON.format(ticket=roadmap_id)`. Otherwise `publication.paths(roadmap_id, comments)` is read, and a result that is not `None` adds the holder `(TICKET_HOLDER.format(ticket=roadmap_id, person=name), paths)`.\n- Tool NONE: it adds `NOT_VISIBLE_NOTE` to notes.\n- Host:\n  - It calls `list_pull_requests(PullRequestState.OPEN)`. `SEGitHostError` adds `UNREACHABLE_REASON.format(place=HOST_PLACE)`. A `Degradation` reads nothing and is logged at DEBUG.\n  - It leaves out each pull request whose `head.rsplit(\"/\", 1)[-1]` is `ticket_id`, or a roadmap id of an item held by the own item's assignee.\n  - For every other pull request it awaits `changes.files(pr)`. `None` adds `UNREAD_PULL_REASON.format(number=pr.number)`. Otherwise it adds the holder `(PULL_HOLDER.format(number=pr.number), files)`.\n- holders are sorted by label. It returns the refusal reasons, the tool's first and then the host's, `[]` when everything was read.\n\n`owner`\n- It gives `owners.get(ticket_id)` from the last `read`.\n\n`publish`\n- Call it after `read`.\n- Tool NONE: it returns `None` and writes nothing.\n- No own item, or an own item without a `tool_id`: it returns `UNPUBLISHED_REASON.format(ticket=ticket_id)`.\n- When `publication.paths(ticket_id, tool.comments(tool_id))` already equals the sorted paths, it returns `None` without writing. A degraded read of the comments is no match.\n- Otherwise it calls `tool.comment(tool_id, publication.body(ticket_id, paths))`. A `Degradation` or an `SEProjectToolError` returns `UNPUBLISHED_REASON` (logged at WARNING). Success logs INFO and returns `None`.\n\n`forced`\n- Call it after `read`.\n- For each ticket of `owners` whose `TICKET_HOLDER` label is a substring of any reason, and whose item has a `tool_id`, it comments `FORCED_COMMENT.format(ticket=ticket_id, person=person or UNKNOWN_PERSON, reasons=\" \".join(reasons))`.\n- A `Degradation` or an `SEProjectToolError` is logged at WARNING and skipped.\n- It returns the tickets commented, sorted. Tool NONE gives `[]`.\n\nWhat it logs and prints\n- Reasons, notes and logs name only tickets, paths, pull request numbers and display names: never an email or a token.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "StartRule: hold a ticket against every person's open tickets and pull requests",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/rule.py"
    ],
    "brief": "Extend `StartRule` with the team condition.\n\nSpecs: BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), D52 (docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md), Security (docs/specs/05-non-functional/security.md) and Platforms (docs/specs/05-non-functional/platforms.md).\n\nThe condition is built from the configuration when `harness.yaml` has a team section, so the callers built by P5 (`TicketGroupRun` builds `StartRule(root, config, limit, assignee=...)`) get it without changing. The rule:\n- refuses an overlap with another person's published areas and plan files, or with an open pull request's changed files, leaving the mergeable files out (D52);\n- names the person of a prerequisite that is not done;\n- refuses with the reason when the host or the tool cannot be reached;\n- publishes the record of an allowed start, and refuses the start when it cannot;\n- gives `force()` for a start on the person's word.\n\nKeep every existing reason text and the verdicts without a team unchanged. Reuse `_files`, `shared` and `_locks`, and add an `_areas(row)` helper for the areas. Update the class docstring (Attributes, and a `Notes:` bullet for the team condition). Follow AGENT.md's class layout: sync methods before async ones in each banner section, and no `|` union. Make `tests/module/ticket/start/rule/rule/team` pass while every other test of `tests/module/ticket/start/rule` and `tests/module/ticket/group` still passes.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.start.rule.rule` (file `src/hscaffold/module/ticket/start/rule/rule.py`), class `StartRule`.\n\nUnchanged: the ClassVars PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON = \"Prerequisite {ticket} is not done.\", UNMERGED_REASON, FILE_REASON = \"{file} is held by {ticket}.\", LIMIT_REASON and TICKETS_FOLDER, and the methods `shared` and `unforceable`.\n\nChanged and added:\n    team: Optional[StartTeam]\n    notes: List[str]\n\n    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None, logger: Optional[Logger] = None) -> None\n    def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]\n    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict   (signature unchanged)\n\n`__init__`\n- A given `team` is always used.\n- When `team` is None and `config.team is not None`, `self.team = StartTeam(root, config)`, which calls out to nothing when it is built.\n- When `config.team` is None and no team is given, `self.team = None`: there is no team condition and every verdict is what it was before.\n- `notes` starts as `[]`.\n\n`judge`, with a team, in the branch where the plan exists and is approved:\n1. After the local file locks, and before LIMIT_REASON, it extends the reasons with `await self.team.read(row.id)`, then sets `self.notes = list(self.team.notes)`.\n2. Each prerequisite that is not done gives `StartTeam.PREREQUISITE_REASON.format(ticket=name, person=p)` when `self.team.owner(name)` gives a person `p`, and `PREREQUISITE_REASON.format(ticket=name)` otherwise.\n3. The own paths are the sorted, unique union of the plan's files and the areas of the row. The areas are the paths between backticks in `row.where`, found with `hscaffold.module.ticket.plan.fact.fact.PlannerFacts.WHERE_PATH`, with backslashes turned into `/`. It adds the reasons of `self._locks(own_paths, self.team.holders)`, which are `FILE_REASON` with the holder label as `{ticket}`: \"T1.02 of Ana\" or \"open pull request #7\". The mergeable files are left out as for local holders (D52). A team holder that shares only mergeable files does not change the place.\n4. When no reason at all remains, it calls `self.team.publish(row.id, own_paths)`. A result that is not `None` makes the verdict HELD with that one reason. Otherwise the verdict is READY.\n\n`judge`, without a team, is unchanged, and `notes` stays `[]`.\n\n`force`\n- Call it after `judge` of the same row. It logs each reason of the verdict at WARNING.\n- With a team, it calls `self.team.forced(row.id, verdict.reasons)`, then `self.team.publish(row.id, own_paths)`. It returns `self.unforceable(verdict)`, plus the unpublished reason when the publication fails. `[]` means the ticket starts on the person's word.\n- Without a team, it returns `self.unforceable(verdict)`.\n\nStartTeam (`hscaffold.module.ticket.start.rule.team.team`), which this builds on:\n    TICKET_HOLDER = \"{ticket} of {person}\"\n    PULL_HOLDER = \"open pull request #{number}\"\n    PREREQUISITE_REASON = \"Prerequisite {ticket} of {person} is not done.\"\n    UNREACHABLE_REASON = \"The {place} cannot be reached, so the start is refused.\"\n    HOST_PLACE = \"Git host\"\n    TOOL_PLACE = \"project-management tool\"\n    UNPUBLISHED_REASON = \"The areas and plan files of {ticket} cannot be published on its item, so the start is refused.\"\n    NOT_VISIBLE_NOTE = \"Other people's local work is not visible: only the pull requests the Git host shows are read.\"\n    holders: List[Tuple[str, List[str]]]\n    owners: Dict[str, str]\n    notes: List[str]\n\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None\n    def owner(self, ticket_id: str) -> Optional[str]\n    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]\n    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]\n    async def read(self, ticket_id: str) -> List[str]",
    "done_when": "`uv run pytest tests/module/ticket/start/rule -n 2` and `uv run pytest tests/module/ticket/group -n 2` pass. `uv run ruff check src/hscaffold/module/ticket/start/rule`, `uv run mypy src/hscaffold/module/ticket/start/rule` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.start.rule.rule` (file `src/hscaffold/module/ticket/start/rule/rule.py`), class `StartRule`.\n\nUnchanged: the ClassVars PLAN_REASON, STARTED_REASON, PREREQUISITE_REASON = \"Prerequisite {ticket} is not done.\", UNMERGED_REASON, FILE_REASON = \"{file} is held by {ticket}.\", LIMIT_REASON and TICKETS_FOLDER, and the methods `shared` and `unforceable`.\n\nChanged and added:\n    team: Optional[StartTeam]\n    notes: List[str]\n\n    def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate] = None, done: Optional[DoneTickets] = None, mergeable: Optional[MergeableFileSet] = None, record: Optional[TicketRunRecord] = None, assignee: Optional[StartAssignee] = None, team: Optional[StartTeam] = None, logger: Optional[Logger] = None) -> None\n    def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]\n    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict   (signature unchanged)\n\n`__init__`\n- A given `team` is always used.\n- When `team` is None and `config.team is not None`, `self.team = StartTeam(root, config)`, which calls out to nothing when it is built.\n- When `config.team` is None and no team is given, `self.team = None`: there is no team condition and every verdict is what it was before.\n- `notes` starts as `[]`.\n\n`judge`, with a team, in the branch where the plan exists and is approved:\n1. After the local file locks, and before LIMIT_REASON, it extends the reasons with `await self.team.read(row.id)`, then sets `self.notes = list(self.team.notes)`.\n2. Each prerequisite that is not done gives `StartTeam.PREREQUISITE_REASON.format(ticket=name, person=p)` when `self.team.owner(name)` gives a person `p`, and `PREREQUISITE_REASON.format(ticket=name)` otherwise.\n3. The own paths are the sorted, unique union of the plan's files and the areas of the row. The areas are the paths between backticks in `row.where`, found with `hscaffold.module.ticket.plan.fact.fact.PlannerFacts.WHERE_PATH`, with backslashes turned into `/`. It adds the reasons of `self._locks(own_paths, self.team.holders)`, which are `FILE_REASON` with the holder label as `{ticket}`: \"T1.02 of Ana\" or \"open pull request #7\". The mergeable files are left out as for local holders (D52). A team holder that shares only mergeable files does not change the place.\n4. When no reason at all remains, it calls `self.team.publish(row.id, own_paths)`. A result that is not `None` makes the verdict HELD with that one reason. Otherwise the verdict is READY.\n\n`judge`, without a team, is unchanged, and `notes` stays `[]`.\n\n`force`\n- Call it after `judge` of the same row. It logs each reason of the verdict at WARNING.\n- With a team, it calls `self.team.forced(row.id, verdict.reasons)`, then `self.team.publish(row.id, own_paths)`. It returns `self.unforceable(verdict)`, plus the unpublished reason when the publication fails. `[]` means the ticket starts on the person's word.\n- Without a team, it returns `self.unforceable(verdict)`.\n\nStartTeam (`hscaffold.module.ticket.start.rule.team.team`), which this builds on:\n    TICKET_HOLDER = \"{ticket} of {person}\"\n    PULL_HOLDER = \"open pull request #{number}\"\n    PREREQUISITE_REASON = \"Prerequisite {ticket} of {person} is not done.\"\n    UNREACHABLE_REASON = \"The {place} cannot be reached, so the start is refused.\"\n    HOST_PLACE = \"Git host\"\n    TOOL_PLACE = \"project-management tool\"\n    UNPUBLISHED_REASON = \"The areas and plan files of {ticket} cannot be published on its item, so the start is refused.\"\n    NOT_VISIBLE_NOTE = \"Other people's local work is not visible: only the pull requests the Git host shows are read.\"\n    holders: List[Tuple[str, List[str]]]\n    owners: Dict[str, str]\n    notes: List[str]\n\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, tool: Optional[ProjectToolAdapter] = None, changes: Optional[PullRequestChanges] = None, publication: Optional[StartPublication] = None, logger: Optional[Logger] = None) -> None\n    def owner(self, ticket_id: str) -> Optional[str]\n    def publish(self, ticket_id: str, paths: Sequence[str]) -> Optional[str]\n    def forced(self, ticket_id: str, reasons: Sequence[str]) -> List[str]\n    async def read(self, ticket_id: str) -> List[str]",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Documents: the comment operations of the project-management interface and of GitHub Projects",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/adapter/pm/README.md",
      "src/hscaffold/extension/adapter/pm/github/README.md",
      "docs/technical/interfaces/pm-tool.md"
    ],
    "brief": "Document the two optional operations of the project-management interface.\n- `comment(tool_id, body)` writes a comment on an item, and `comments(tool_id)` reads its comments, oldest first.\n- They are concrete in `ProjectToolAdapter` and degrade by default (operations \"comment\" and \"comments\"), like `assignee`, and they are not in `OPERATIONS`.\n- The GitHub Projects adapter implements them over the REST comments endpoints of an issue, paged by 100.\n- The start rule uses them to publish a ticket's areas and plan files and to read the other people's records (UC-F9-04, BR-F9-04, Proposed).\n\nFiles:\n- `docs/technical/interfaces/pm-tool.md`: the Operations section, with the default degradation and what the start rule does when an adapter degrades.\n- `src/hscaffold/extension/adapter/pm/README.md` and `src/hscaffold/extension/adapter/pm/github/README.md`: the prose and the Mermaid diagram, in the shape of the `readme` skill (`.claude/skills/readme/`).\n\nWrite plain British English with no em dash. Do not draw or touch any `.graphify/` folder. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), and the project-management tool interface page itself (docs/technical/interfaces/pm-tool.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/pm/github` print nothing. `docs/technical/interfaces/pm-tool.md` lists `comment` and `comments` with their default degradation.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "README of module/ticket: the start rule across every person's tickets",
    "agent": "doc-writer",
    "depends_on": [
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/module/ticket/README.md`, the README of the folder that holds the start rule (TKT-29), to describe the start rule's team condition. Cover these points:\n- the new `start/rule/team/` sub-package (`StartTeam`, `PullRequestChanges`, `StartPublication`);\n- that it is active only when `harness.yaml` has a team section;\n- what it reads: the board's open items and their claimants, the records published as comments, and the open pull requests with their changed files read through Git in the person's own clone;\n- what it refuses and how each line names the person, the ticket, the pull request or the shared file, the mergeable files left out (D52);\n- the refusal when the host or the tool cannot be reached, and the publication that refuses the start when it fails;\n- `force()`, and the note for a project with no project-management tool.\nUpdate the Mermaid diagram so that it shows the flow. Keep the shape the `readme` skill (`.claude/skills/readme/`) gives, and the root README's header. Write plain British English with no em dash. Do not draw or touch any `.graphify/` folder. Specs: UC-F9-04 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), BR-F9-04 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), FL-F9-01 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) and D52 (docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
