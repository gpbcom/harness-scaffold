# 🎫 T6.05: Branch verdicts and prune

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md)
- [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)
- [📏 BR-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md)
- [📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T6.05 gives every branch, local and on the host, one verdict (keep, merged, abandoned or live) and adds `hscaffold board branches` and `hscaffold board prune [--dry-run] [--rebase-live] [--force]`. The plan has 24 tasks: 11 test-writer tasks in wave 1, 11 implementer tasks behind them, and 2 doc-writer tasks at the end.

Layers:
- `core/git` gains an optional environment, so that the backup can stage a worktree on an index of its own.
- `model/module/board/branch/` holds the verdict and the report.
- `module/board/` holds the shared board flow. `module/board/branch/` holds the Git reads and writes, the judge, the survey, the backup, the rebase, the table, the listing and the prune.
- `command/board/` holds the group and its two commands, with no logic.

Order that protects the work: `prune` writes and verifies the bundle before any deletion, and nothing is deleted when the bundle fails. The host's copy goes first, so a refusal keeps the local branch too.

The ticket waits for T5.07 under the start rule: K24 must own `src/hscaffold/command/README.md` and its graph, which T5.07 holds until its pull request is merged.

## 🧐 Assumptions

- The verdict names (live, merged, abandoned, keep), the command names `board branches` and `board prune`, `--dry-run` and the option `--rebase-live` are Proposed in the specifications; the ticket builds them as the roadmap row says.
- [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) lists six verdict reasons (protected, open, merged, integrated, superseded, live) while [E-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) groups them in four verdicts; the entity page is followed.
- The backup folder `board.backup-dir` and the keep list `git.keep-branches` are Proposed; the default `.git/hscaffold/backups/` is used.
- `docs/technical/` holds no design page for branch verdicts; the repository layout and the requirement above are the technical pages.
- Keeping a branch of another person's claim (A6 of the use case) depends on the claim of T6.09, which is not a prerequisite here; it is left out unless that ticket is merged.
- `src/hscaffold/command/README.md` and `src/hscaffold/command/.graphify/` are held by T5.07 (committed, not merged). TKT-29 and check_plan.py require one task of this plan to own them, because the ticket changes the code of `command/`. K24 owns them, so the ticket starts only once T5.07 is merged.
- `--force` is named by BR-F6-04 and by UC-F6-05 (7b and its third criterion), but no page says what it widens. Most conservative reading: it widens nothing. `prune --force` deletes exactly what the verdicts allow, prints that the long-lived branches are refused, and exits 1, since 7b is an error flow. The person should confirm this.
- The configuration keys `git.keep-branches` and `board.backup-dir` are Proposed and are not added: TICKET.md uses the default folder `.git/hscaffold/backups/`. The `--json` output of E-F6-02 is Proposed, is not in TICKET.md, and is left out.
- A ticket is done when a commit of the base branch has a subject that starts with its ID (UC-F5-08: the message is the ticket ID and title). The other definition of E-F5-01, an issue that is closed, is not read, because UC-F6-05 says the verdicts read Git only.
- A branch whose name holds the ID of a ticket that is not done is kept with the reason open, even when the ticket has no folder in this checkout. This is the conservative reading of UC-F6-05 A2 and A6. The claim of another person (T6.09) is not read.
- When the local branch and the host's branch of the same name differ, the branch still gets one verdict: the one that keeps the most (live, then abandoned, then merged).
- A branch checked out in the checkout the command runs from, or in a locked worktree, is kept like the one of the main checkout.
- In a shallow clone nothing is deepened: UC-F6-05 A4 allows either, and a branch that cannot be compared is live with the added reason `not-comparable` and no action.
- Integrated means patch equivalence through `git cherry`, as the non-functional note of UC-F6-05 says. A branch with merge commits of its own, or several commits squashed into one on the base, is therefore live and never deleted.
- `--rebase-live` rebases the local copies only and pushes nothing: no page allows a force-push of a live branch. A live branch that exists only on the host, or whose worktree holds uncommitted work, is reported and skipped. A conflict aborts that rebase, leaves the branch as it was, and gives exit code 1.
- The leftover folders of done tickets named in E-F6-02 have no branch, while a verdict requires one. They are left to the ticket run, which removes its own worktrees. Files ignored by Git in a removed worktree are not in the bundle, since they are not uncommitted work.
- The host's branches count as not read when the fetch fails, when the adapter raises a host or credential error, or when it returns a degradation. Only the local branches are then judged, and the output says so (UC-F6-05, 2a).
- `core/git` gets an optional environment argument, because a worktree can be saved without touching its own index only through GIT_INDEX_FILE. Existing callers do not change.
- The board group does not exist yet, as T6.01, T6.03 and T6.04 are not built. This ticket creates `command/board/board.py` and the shared `module/board/flow.py`, which those tickets can extend.
- The README texts of the container folders (`module`, `model`, `src/hscaffold`, `tests`) belong to no task, as TKT-29 says: their graphs are redrawn at integration.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | 8 of 11 |
| 2 | [K12](#k12), [K13](#k13), [K14](#k14) | 3 of 3 |
| 3 | [K15](#k15) | 1 of 1 |
| 4 | [K16](#k16), [K18](#k18), [K19](#k19) | 3 of 3 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K20](#k20), [K21](#k21) | 2 of 2 |
| 7 | [K22](#k22) | 1 of 1 |
| 8 | [K23](#k23), [K24](#k24) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: a Git call takes extra environment variables | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K02](#k02) Tests: the branch verdict and report models | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K03](#k03) Tests: the board flow and the error families | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K04](#k04) Tests: the Git reads and writes on branches | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K05](#k05) Tests: the judge and the ticket of a branch | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K06](#k06) Tests: the survey of every branch | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K07](#k07) Tests: the backup bundle | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K08](#k08) Tests: the rebase of the live branches | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K09](#k09) Tests: the table of verdicts and its flow | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K10](#k10) Tests: the prune | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K11](#k11) Tests: the commands board branches and board prune | 🧪 test-writer | none | [K22](#k22) |
| 2 | [K12](#k12) Give a Git call extra environment variables | 🐍 implementer | [K01](#k01) | [K18](#k18) |
| 2 | [K13](#k13) Write the branch verdict and report models | 🐍 implementer | [K02](#k02) | [K16](#k16), [K18](#k18), [K19](#k19), [K17](#k17), [K20](#k20), [K21](#k21) |
| 2 | [K14](#k14) Write the board flow and the error families | 🐍 implementer | [K03](#k03) | [K15](#k15), [K18](#k18), [K17](#k17), [K20](#k20), [K21](#k21) |
| 3 | [K15](#k15) Read and delete branches through Git | 🐍 implementer | [K04](#k04), [K14](#k14) | [K16](#k16), [K18](#k18), [K19](#k19), [K17](#k17), [K21](#k21) |
| 4 | [K16](#k16) Judge one branch | 🐍 implementer | [K05](#k05), [K13](#k13), [K15](#k15) | [K17](#k17) |
| 4 | [K18](#k18) Write the backup bundle | 🐍 implementer | [K07](#k07), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | [K21](#k21) |
| 4 | [K19](#k19) Rebase the live branches | 🐍 implementer | [K08](#k08), [K13](#k13), [K15](#k15) | [K21](#k21) |
| 5 | [K17](#k17) Survey the local and the host's branches | 🐍 implementer | [K06](#k06), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | [K20](#k20), [K21](#k21) |
| 6 | [K20](#k20) Print the table of verdicts | 🐍 implementer | [K09](#k09), [K13](#k13), [K14](#k14), [K17](#k17) | [K22](#k22) |
| 6 | [K21](#k21) Prune the branches after the backup | 🐍 implementer | [K10](#k10), [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17), [K18](#k18), [K19](#k19) | [K22](#k22) |
| 7 | [K22](#k22) Add the commands board branches and board prune | 🐍 implementer | [K11](#k11), [K20](#k20), [K21](#k21) | [K23](#k23), [K24](#k24) |
| 8 | [K23](#k23) Document the board module and its models | 📝 doc-writer | [K22](#k22) | none |
| 8 | [K24](#k24) Document the board commands | 📝 doc-writer | [K22](#k22) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: a Git call takes extra environment variables"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the branch verdict and report models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the board flow and the error families"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the Git reads and writes on branches"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the judge and the ticket of a branch"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the survey of every branch"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the backup bundle"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the rebase of the live branches"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests: the table of verdicts and its flow"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests: the prune"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests: the commands board branches and board prune"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Give a Git call extra environment variables"]:::implementer
    K13["K13 · 🐍 implementer<br/>Write the branch verdict and report models"]:::implementer
    K14["K14 · 🐍 implementer<br/>Write the board flow and the error families"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Read and delete branches through Git"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Judge one branch"]:::implementer
    K18["K18 · 🐍 implementer<br/>Write the backup bundle"]:::implementer
    K19["K19 · 🐍 implementer<br/>Rebase the live branches"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Survey the local and the host's branches"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K20["K20 · 🐍 implementer<br/>Print the table of verdicts"]:::implementer
    K21["K21 · 🐍 implementer<br/>Prune the branches after the backup"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K22["K22 · 🐍 implementer<br/>Add the commands board branches and board prune"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K23["K23 · 📝 doc-writer<br/>Document the board module and its models"]:::doc_writer
    K24["K24 · 📝 doc-writer<br/>Document the board commands"]:::doc_writer
  end
  K01 --> K12
  K02 --> K13
  K03 --> K14
  K04 --> K15
  K14 --> K15
  K05 --> K16
  K13 --> K16
  K15 --> K16
  K07 --> K18
  K12 --> K18
  K13 --> K18
  K14 --> K18
  K15 --> K18
  K08 --> K19
  K13 --> K19
  K15 --> K19
  K06 --> K17
  K13 --> K17
  K14 --> K17
  K15 --> K17
  K16 --> K17
  K09 --> K20
  K13 --> K20
  K14 --> K20
  K17 --> K20
  K10 --> K21
  K13 --> K21
  K14 --> K21
  K15 --> K21
  K17 --> K21
  K18 --> K21
  K19 --> K21
  K11 --> K22
  K20 --> K22
  K21 --> K22
  K22 --> K23
  K22 --> K24
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: a Git call takes extra environment variables

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/core/git/command/test_command.py`
- `tests/core/git/command/factory/test_factory.py`
- `tests/core/git/process/test_process.py`

**Done when:** `uv run ruff check tests/core/git` passes, the existing tests of `uv run pytest tests/core/git -n 2` still pass, and the new ones fail only because the `environment` argument does not exist yet.

**Brief:**

Add tests to the three existing files, and keep every existing test unchanged and passing. The backup of T6.05 stages a worktree on an index of its own through GIT_INDEX_FILE, so a Git call must accept extra environment variables.

Specification: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), step 6 and error flow 6b.

Cases to cover, with the fixture `sample_repository` of `tests/core/git/conftest.py`:
- a command given `{"GIT_INDEX_FILE": <path>}` writes that index file (`read-tree HEAD`) and leaves the repository's own index as it was;
- without an environment the command behaves as before, and `environment` is an empty dictionary;
- GIT_TERMINAL_PROMPT stays `0` even when the given environment sets it to `1`;
- the factory hands its environment to the command it creates, and copies the dictionary;
- `GitProcess.call`, `call_bytes` and `probe` pass the environment on.

Rules: AGENT.md, sections Tests, Imports and Typing. One Test class per file, coroutines run through `asyncio.run`, no mock, no `Any`, no `|` union.

Interface (the tests and the code meet on it): Module hscaffold.core.git.command.command
class GitCommand(AsyncRunnable):
    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None
    environment: Dict[str, str]  # a copy of the argument, {} when None
    # the process environment is {**os.environ, **environment, "GIT_TERMINAL_PROMPT": "0"}

Module hscaffold.core.git.command.factory.factory
class GitCommandFactory(RunnableFactory[GitCommand]):
    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None
    environment: Dict[str, str]  # a copy of the argument, {} when None
    def create(self) -> GitCommand

Module hscaffold.core.git.process.process
class GitProcess:
    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str          # raises SEGitError
    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes  # raises SEGitError
    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]  # raises SEGitError only when Git cannot run

### <a id="k02"></a>K02: Tests: the branch verdict and report models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/branch/test_enums.py`
- `tests/model/module/board/branch/verdict/test_verdict.py`
- `tests/model/module/board/branch/report/test_report.py`

**Done when:** `uv run ruff check tests/model/module/board` passes, and `uv run pytest tests/model/module/board -n 2` fails only because `hscaffold.model.module.board` does not exist yet.

**Brief:**

Write the tests of the models of a branch verdict and of the report that holds them.

Specifications: [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) (the fields, the four verdicts and their actions) and [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md).

Cover:
- `test_enums.py`: one `TestEnums` class that checks the members and values of the four enums;
- `TestBranchVerdict` and `TestBranchReport`, each with the six tests AGENT.md asks of a model: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised, each field with its own exception), `test_rejects_unknown_keys` and `test_round_trip`;
- the action rule: `keep` with `delete` or `rebase`, `merged` with `none`, and `live` with `delete` are refused;
- `accepts`: `feature/billing` and `feature/été` are accepted; an empty name, a name with a space, with `..`, with one of `~^:?*[\`, starting with `-` or `/`, ending with `/`, `.` or `.lock`, or holding a character that cannot be printed is not.

Look at `tests/model/module/rule/` for the style. Rules: AGENT.md, sections Tests and Pydantic models.

Interface (the tests and the code meet on it): Module hscaffold.model.module.board.branch.enums (StrEnum, @unique, sorted by name)
class BranchAction: DELETE = "delete", NONE = "none", REBASE = "rebase"
class BranchLocation: BOTH = "both", LOCAL = "local", REMOTE = "remote"
class BranchReason: ANCESTOR = "ancestor", INTEGRATED = "integrated", NOT_COMPARABLE = "not-comparable", OPEN = "open", OWN_COMMITS = "own-commits", PROTECTED = "protected", SUPERSEDED = "superseded"
class BranchVerdictKind: ABANDONED = "abandoned", KEEP = "keep", LIVE = "live", MERGED = "merged"

Module hscaffold.model.module.board.branch.verdict.verdict
class BranchVerdict(BaseModel):  # extra="forbid", frozen=True
    branch: str
    location: BranchLocation
    verdict: BranchVerdictKind
    reason: BranchReason
    base: str
    worktree: Optional[Path] = None
    ticket: Optional[str] = None   # T&lt;phase>.&lt;nn>
    action: BranchAction
    @staticmethod
    def accepts(name: str) -> bool   # whether a branch name holds only allowed characters
    # after validation: KEEP needs NONE; MERGED and ABANDONED need DELETE; LIVE needs REBASE or NONE

Package hscaffold.model.module.board.branch.verdict.exception (file branch_verdict_exceptions.py)
SEInvalidBranchVerdictException(SEInvalidModelException), and its subclasses SEBranchVerdictActionMismatch, SEBranchVerdictInvalidAction, SEBranchVerdictInvalidBase, SEBranchVerdictInvalidBranch, SEBranchVerdictInvalidLocation, SEBranchVerdictInvalidReason, SEBranchVerdictInvalidTicket, SEBranchVerdictInvalidVerdict, SEBranchVerdictInvalidWorktree

Module hscaffold.model.module.board.branch.report.report
class BranchReport(BaseModel):  # extra="forbid", frozen=True
    base: str                        # the name of the branch judged against, such as develop
    base_reference: str              # its full reference, such as refs/remotes/origin/develop
    remote: Optional[str] = None     # the remote whose branches were read, None when none were
    notes: List[str] = []            # sentences to print before the table
    verdicts: List[BranchVerdict] = []
    def doomed(self) -> List[BranchVerdict]   # the verdicts whose action is DELETE, in order
    def live(self) -> List[BranchVerdict]     # the verdicts whose action is REBASE, in order

Package hscaffold.model.module.board.branch.report.exception (file branch_report_exceptions.py)
SEInvalidBranchReportException(SEInvalidModelException), and its subclasses SEBranchReportInvalidBase, SEBranchReportInvalidBaseReference, SEBranchReportInvalidNotes, SEBranchReportInvalidRemote, SEBranchReportInvalidVerdicts

### <a id="k03"></a>K03: Tests: the board flow and the error families

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/board/test_flow.py`
- `tests/module/board/exception/test_board_errors.py`
- `tests/module/board/branch/exception/test_branch_errors.py`

**Done when:** `uv run ruff check tests/module/board` passes, and `uv run pytest tests/module/board/test_flow.py tests/module/board/exception tests/module/board/branch/exception` fails only because the modules do not exist yet.

**Brief:**

Write the tests of the flow every board command shares, and of the two error families.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (commands, configuration and error flows) and the [repository layout](docs/specs/03-technical/repository-layout.md).

Cover:
- `harness()` loads a valid `harness.yaml` written in `tmp_path`;
- a missing, an unparsable and an invalid `harness.yaml` raise `SEBoardConfigRefused`, with the original error as its cause (`__cause__`);
- `modules.board: false` raises `SEBoardModuleOff`, and a `harness.yaml` with no `board` key is accepted, as the module is on by default;
- each exception's base and `EXIT_CODE`.

`src/hscaffold/module/ticket/flow.py` and its tests show the same pattern. A minimal valid `harness.yaml` is the `HARNESS_YAML` constant of `tests/command/ticket/conftest.py`: copy its text into your test and do not import it. Rules: AGENT.md, sections Tests and Exceptions.

Interface (the tests and the code meet on it): Module hscaffold.module.board.flow
class BoardFlow:
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    root: Path; console: TerminalConsole
    def harness(self) -> HarnessConfig   # raises SEBoardConfigRefused, SEBoardModuleOff

Package hscaffold.module.board.exception (file board_errors.py)
class SEBoardError(SEError): EXIT_CODE = ExitCode.FAILURE
class SEBoardConfigRefused(SEBoardError): EXIT_CODE = ExitCode.USAGE
class SEBoardModuleOff(SEBoardError): EXIT_CODE = ExitCode.USAGE

Package hscaffold.module.board.branch.exception (file branch_errors.py)
class SEBranchError(SEError): EXIT_CODE = ExitCode.FAILURE
class SEBranchBackupFailed(SEBranchError): EXIT_CODE = ExitCode.FAILURE       # the bundle cannot be written
class SEBranchBaseMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE        # neither the development nor the main branch exists
class SEBranchRepositoryMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE  # the folder is in no Git repository

Every exception takes (cause: str, action: str), as SEException does.

### <a id="k04"></a>K04: Tests: the Git reads and writes on branches

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/board/branch/repository/conftest.py`
- `tests/module/board/branch/repository/test_reading.py`
- `tests/module/board/branch/repository/test_comparison.py`
- `tests/module/board/branch/repository/test_worktree.py`
- `tests/module/board/branch/repository/test_deletion.py`

**Done when:** `uv run ruff check tests/module/board/branch/repository` passes, and `uv run pytest tests/module/board/branch/repository -n 2` fails only because `hscaffold.module.board.branch.repository.repository` does not exist yet.

**Brief:**

Write the tests of `BranchRepository`, the only class that reads and deletes branches through Git. Use real repositories.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 2, 3 and 7, A3, A4, A5 and error flows 2a, 3a), [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) and [platforms](docs/specs/05-non-functional/platforms.md).

Build each repository on the existing helper `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, whose folder name holds spaces and accents, then run `git branch -M main` and `git branch develop`. Write the fixtures you need in your own `conftest.py`: a local bare remote added as `origin`, and a shallow clone made with `git clone --depth 1` from a `file://` address (`Path.as_uri()`).

Cover:
- `check` on a repository, and on a folder that is none;
- `remote`: none, `origin`, several;
- `fetch`: it brings a branch pushed by another clone, also in a single-branch shallow clone; it returns False when the remote folder is gone; it moves no local branch;
- `heads` and `tracked`, without the remote's `HEAD`;
- `compared`: False for an orphan branch and for an unknown commit; `ancestor`;
- `own_subjects`: empty for a cherry-picked commit; the subjects of commits with a change of their own; the subject of a merge commit of the branch;
- `worktrees` and `in_use`: a linked worktree is listed; the main checkout's branch, the branch of the worktree given as root and a locked worktree's branch are in use and not listed; a detached worktree is in neither;
- `common_folder` from a linked worktree is the main `.git`;
- deletions: a local branch, a tracking reference, and a worktree that holds uncommitted files.

One Test class per file. Rules: AGENT.md, section Tests: coroutines run through `asyncio.run`, no mock, no POSIX-only path.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.repository.repository
class BranchRepository:
    HEADS: ClassVar[str] = "refs/heads/"
    REMOTES: ClassVar[str] = "refs/remotes/"
    PREFERRED_REMOTE: ClassVar[str] = "origin"
    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    root: Path; git: GitProcess
    async def check(self) -> None                              # raises SEBranchRepositoryMissing when root is in no repository
    async def remote(self) -> Optional[str]                    # "origin" when listed, else the first name sorted, else None
    async def fetch(self, remote: str) -> bool                 # fetch --quiet --no-tags &lt;remote> +refs/heads/*:refs/remotes/&lt;remote>/*; False when Git refuses or times out
    async def shallow(self) -> bool
    async def heads(self) -> Dict[str, str]                    # local branch name -> full commit
    async def tracked(self, remote: str) -> Dict[str, str]     # branch name -> full commit of refs/remotes/&lt;remote>/, without HEAD
    async def resolves(self, reference: str) -> bool           # the reference or hash names a commit that is here
    async def compared(self, base: str, reference: str) -> bool  # both are here and share a common history
    async def ancestor(self, reference: str, base: str) -> bool  # reference is reachable from base
    async def own_subjects(self, base: str, reference: str) -> List[str]  # subjects of the commits git cherry marks with +, then those of the branch's own merge commits
    async def subjects(self, reference: str) -> List[str]      # every commit subject reachable from the reference
    async def worktrees(self) -> Dict[str, Path]               # branch -> resolved path of each linked worktree whose branch is not in use
    async def in_use(self) -> Set[str]                         # branches checked out in the main checkout, in the worktree that holds root, or in a locked worktree
    async def common_folder(self) -> Path                      # the resolved common Git folder
    async def delete_local(self, name: str) -> None            # git branch -D; raises SEGitError
    async def delete_tracked(self, remote: str, name: str) -> None  # does nothing when the reference is already gone; raises SEGitError
    async def remove_worktree(self, path: Path) -> None        # with its uncommitted files; raises SEGitError or OSError when the folder stays

Package hscaffold.module.board.branch.exception: SEBranchRepositoryMissing(cause: str, action: str)
Package hscaffold.core.git.exception: SEGitError
Module hscaffold.core.git.process.process: GitProcess()

### <a id="k05"></a>K05: Tests: the judge and the ticket of a branch

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/board/branch/ticket/test_ticket.py`
- `tests/module/board/branch/judge/conftest.py`
- `tests/module/board/branch/judge/test_keep.py`
- `tests/module/board/branch/judge/test_deletion.py`
- `tests/module/board/branch/judge/test_live.py`

**Done when:** `uv run ruff check tests/module/board/branch/judge tests/module/board/branch/ticket` passes, and `uv run pytest tests/module/board/branch/judge tests/module/board/branch/ticket -n 2` fails only because the modules do not exist yet.

**Brief:**

Write the tests of the verdict itself: one verdict per branch, in a fixed order of checks.

Specifications: [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) (its table of examples), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (A2, 3a, acceptance criteria 1, 5, 9).

Build real repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`.

Cover:
- keep, protected: main and develop, and `Develop` too, since the comparison ignores case;
- keep, open: a branch in use; a branch whose name holds the ID of a ticket that is not done, even when it is an ancestor of the base;
- merged, ancestor; merged, integrated (a cherry-picked commit);
- abandoned, superseded: `feature/T1.01` with own commits that all start with the ID of a done ticket; live when one commit does not, and live when the branch name holds no ticket;
- live, own-commits, with action rebase; live, not-comparable, with action none, for an orphan branch and for a hash that is not here;
- two references that differ: merged locally and own commits on the host give live; abandoned and merged give abandoned;
- the ticket, the base and the worktree are in the verdict;
- the ticket patterns: `feature/T6.05`, `feature/T6.05-verdicts` and `team/T6.05/qa` give `T6.05`; `feature/T6.051`, `feature/xT6.05` and `feature/billing` give None; the subjects `T6.05: Title` and `T6.05 Title` give `T6.05`, and `Revert "T6.05: Title"` gives None.

One Test class per file. Rules: AGENT.md, section Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.ticket.ticket
class BranchTicket:
    NAME_PATTERN: ClassVar[str]      # a ticket ID T&lt;phase>.&lt;nn> anywhere in a branch name, with no letter, digit or dot before it and no digit after it
    SUBJECT_PATTERN: ClassVar[str]   # a ticket ID at the start of a subject, followed by a colon or a space
    def __init__(self, logger: Optional[Logger] = None) -> None
    def of_branch(self, name: str) -> Optional[str]
    def of_subject(self, subject: str) -> Optional[str]
    def done(self, subjects: List[str]) -> Set[str]   # the IDs the subjects start with

Module hscaffold.module.board.branch.judge.judge
class BranchJudge:
    def __init__(self, repository: BranchRepository, config: GitConfig, base: str, base_reference: str, logger: Optional[Logger] = None) -> None
    async def judge(self, name: str, references: List[str], location: BranchLocation, done: Set[str], in_use: Set[str], worktree: Optional[Path] = None) -> BranchVerdict
    # references: the full references or hashes of the branch, the local one first
    # order: protected (main and development branch, ignoring case), in use, ticket not done, then each reference: not comparable, ancestor, integrated, superseded, own commits
    # several references: LIVE wins over ABANDONED, which wins over MERGED
    # actions: KEEP none; MERGED and ABANDONED delete; LIVE rebase, but none when not comparable

Uses:
hscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)
hscaffold.model.core.config.git.config.GitConfig(host="plain", main_branch="main", development_branch="develop")
hscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen, with branch: str, location, verdict, reason, base: str, worktree: Optional[Path], ticket: Optional[str], action

### <a id="k06"></a>K06: Tests: the survey of every branch

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/board/branch/survey/conftest.py`
- `tests/module/board/branch/survey/test_survey.py`
- `tests/module/board/branch/survey/test_remote.py`
- `tests/module/board/branch/survey/test_base.py`
- `tests/module/board/branch/survey/stand_in_host.py`

**Done when:** `uv run ruff check tests/module/board/branch/survey` passes, and `uv run pytest tests/module/board/branch/survey -n 2` fails only because `hscaffold.module.board.branch.survey.survey` does not exist yet.

**Brief:**

Write the tests of the survey, which lists the local and the host's branches, chooses the base, judges each branch and returns a report.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 2 and 3, A3, A4, A5, A7, 2a), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).

Build the repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main`, `git branch develop`, and a local bare repository as `origin`. `stand_in_host.py` holds one class, a subclass of the existing `hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter`, whose `list_branches` raises the `SEGitHostError` subclass or returns the `Degradation` it was built with.

Cover:
- the location of a local, a remote and a both branch; the verdicts sorted by branch name, one per name;
- no remote: local branches only, `remote` is None, no note, and the host is never asked;
- an unreachable remote (its folder is gone), a host that raises, and a host that degrades: local branches only, `remote` is None and the note NOT_READ;
- plain Git read with success: the note NO_PULL_REQUEST;
- a host branch whose commit is not here is live and not comparable;
- a branch the host already deleted is judged on its local copy, with the location local;
- the base: origin's develop before the local one; main with the note NO_DEVELOPMENT when there is no develop; `SEBranchBaseMissing` when there is neither;
- a shallow clone: no error, the note SHALLOW, and a branch that cannot be compared is live;
- a folder that is no repository raises `SEBranchRepositoryMissing`;
- no local branch and no file of the checkout changes during a survey.

One class per file. Rules: AGENT.md, section Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.survey.survey
class BranchSurvey:
    NO_DEVELOPMENT: ClassVar[str] = "The repository has no branch {development}: the verdicts are given against {main}."
    NOT_READ: ClassVar[str] = "The branches of the remote {remote} were not read: only the local branches are judged."
    NO_PULL_REQUEST: ClassVar[str] = "The host has no pull request to consult: the branches are read through Git alone."
    SHALLOW: ClassVar[str] = "The clone is shallow: a branch that cannot be compared is left as live."
    SKIPPED: ClassVar[str] = "The branch {branch} was skipped: its name holds characters that are not allowed."
    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None
    repository: BranchRepository
    def adapter(self) -> GitHostAdapter     # the host given, else AdapterLookup().git_host(config), built once and only when asked
    async def survey(self) -> BranchReport  # raises SEBranchRepositoryMissing, SEBranchBaseMissing

Uses:
hscaffold.model.module.board.branch.report.report.BranchReport, frozen: base: str, base_reference: str, remote: Optional[str], notes: List[str], verdicts: List[BranchVerdict], doomed() and live() -> List[BranchVerdict]
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen: branch, location, verdict, reason, base, worktree, ticket, action
hscaffold.model.module.board.branch.enums: BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)
hscaffold.module.board.branch.exception: SEBranchBaseMissing, SEBranchRepositoryMissing
hscaffold.core.config.file.HarnessConfigFile().load(path) -> HarnessConfig, to build the configuration from a harness.yaml whose git.host is plain
hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=&lt;Path>), with list_branches() -> Union[List[GitBranch], Degradation]

### <a id="k07"></a>K07: Tests: the backup bundle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/board/branch/backup/conftest.py`
- `tests/module/board/branch/backup/test_bundle.py`
- `tests/module/board/branch/backup/test_worktree.py`
- `tests/module/board/branch/backup/test_failure.py`

**Done when:** `uv run ruff check tests/module/board/branch/backup` passes, and `uv run pytest tests/module/board/branch/backup -n 2` fails only because `hscaffold.module.board.branch.backup.backup` does not exist yet.

**Brief:**

Write the tests of the backup that comes before any deletion.

Specifications: [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) and [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 6 and 8, 6a, 6b, acceptance criteria 2, 7, 8).

Build the repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`. Build the verdicts by hand.

Cover:
- the bundle is in `<common Git folder>/hscaffold/backups/`, its name holds no colon, and two bundles written in a row have two names;
- `git bundle list-heads` shows `refs/heads/<name>` for a local branch, `refs/remotes/origin/<name>` for a remote one, and both for a branch that is in both places;
- after `git branch -D`, the restore command, split with `shlex` and run in the repository, brings the branch back at the same commit;
- a worktree with a changed, a deleted and an untracked file: its work is in the bundle under `refs/hscaffold-backup/`, and the status and the index of the worktree are unchanged;
- a clean worktree adds no such reference;
- it works with no `user.name` or `user.email` configured;
- no `refs/hscaffold-backup/` reference and no temporary index is left in the repository, after a success and after a failure;
- failure: the path `hscaffold/backups` exists as a file, or a verdict names a branch that does not exist: `SEBranchBackupFailed`, no bundle left, every branch still there.

One Test class per file. Rules: AGENT.md, section Tests; no POSIX-only permission trick, so that the tests pass on Windows.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.backup.backup
class BranchBackup:
    FOLDER: ClassVar[str] = "hscaffold/backups"             # below the common Git folder
    REFERENCES: ClassVar[str] = "refs/hscaffold-backup/"     # the reserved namespace of the uncommitted work
    def __init__(self, repository: BranchRepository, logger: Optional[Logger] = None) -> None
    def restore_command(self, bundle: Path) -> str   # git fetch "&lt;bundle, written with />" "refs/*:refs/*"
    async def write(self, doomed: List[BranchVerdict], remote: Optional[str]) -> Path   # the verified bundle; raises SEBranchBackupFailed

Uses:
hscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)
hscaffold.module.board.branch.exception.SEBranchBackupFailed
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch="feature/x", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.MERGED, reason=BranchReason.ANCESTOR, base="develop", worktree=None, ticket=None, action=BranchAction.DELETE)
hscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind

### <a id="k08"></a>K08: Tests: the rebase of the live branches

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/board/branch/rebase/conftest.py`
- `tests/module/board/branch/rebase/test_rebase.py`
- `tests/module/board/branch/rebase/test_conflict.py`

**Done when:** `uv run ruff check tests/module/board/branch/rebase` passes, and `uv run pytest tests/module/board/branch/rebase -n 2` fails only because `hscaffold.module.board.branch.rebase.rebase` does not exist yet.

**Brief:**

Write the tests of the rebase of the live branches onto the base.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (step 9), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) (a live branch is the only one rebased) and [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).

Build the repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`. Build the verdicts by hand. Print through `TerminalConsole()` and read the output with `capsys`.

Cover:
- a live branch behind the base is rebased: the base is its ancestor, its own commit is kept, and the HEAD, the index and the files of the main checkout do not change;
- a live branch in a clean linked worktree is rebased in that worktree;
- a branch already on top of the base keeps its commit;
- a worktree with uncommitted work is skipped, with its files untouched;
- a verdict whose location is remote is skipped;
- a verdict whose action is not rebase is ignored, a protected one included;
- a conflict: the branch keeps its commit, no rebase stays in progress, no temporary worktree is left, the next branch is still rebased, and the answer is False;
- nothing is pushed: the branch of a bare `origin` keeps its commit.

One Test class per file. Rules: AGENT.md, section Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.rebase.rebase
class BranchRebase:
    REBASED: ClassVar[str] = "Rebased {branch} onto {base}."
    CURRENT: ClassVar[str] = "{branch} is already on top of {base}."
    REMOTE_ONLY: ClassVar[str] = "Left {branch} as it is: it has no local copy."
    DIRTY: ClassVar[str] = "Left {branch} as it is: its worktree holds uncommitted work."
    CONFLICT: ClassVar[str] = "Left {branch} as it is: it does not rebase onto {base} without a conflict."
    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    async def rebase(self, verdicts: List[BranchVerdict], base: str, base_reference: str) -> bool   # True when no rebase failed; a skipped branch is no failure

Uses:
hscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)
hscaffold.core.terminal.output.console.console.TerminalConsole()
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch="feature/x", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.LIVE, reason=BranchReason.OWN_COMMITS, base="develop", worktree=None, ticket=None, action=BranchAction.REBASE)
hscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind

### <a id="k09"></a>K09: Tests: the table of verdicts and its flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/board/branch/table/test_table.py`
- `tests/module/board/branch/listing/test_listing.py`

**Done when:** `uv run ruff check tests/module/board/branch/table tests/module/board/branch/listing` passes, and `uv run pytest tests/module/board/branch/table tests/module/board/branch/listing` fails only because the modules do not exist yet.

**Brief:**

Write the tests of the table of verdicts and of the flow behind `hscaffold board branches`.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 1 to 4, Terminal screens, acceptance criteria 1 and 4) and [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md).

For the table, build the verdicts by hand and read the plain output with `capsys` (NO_COLOR=1, TERM=dumb, COLUMNS=200 through `monkeypatch.setenv`). For the listing, build a repository on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`, with a `harness.yaml` whose `git.host` is `plain`.

Cover:
- one line per verdict, in the order given, with the exact text of the interface, with and without a worktree and a ticket, and for each action;
- no verdict prints EMPTY;
- the listing prints the notes first, then the table, and answers `ExitCode.SUCCESS`;
- a repository with a protected, an open, a merged and a live branch shows `keep (protected)`, `keep (open)`, `merged (ancestor)` and `live (own-commits)`;
- a repository without develop says the verdicts are given against main;
- the listing deletes nothing, writes no bundle, and gives the same output on a second run.

One Test class per file. Rules: AGENT.md, section Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.table.table
class BranchTable:
    HEADERS: ClassVar[Tuple[str, str]] = ("Branch", "Verdict")
    EMPTY: ClassVar[str] = "There is no branch to judge."
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def describe(self, verdict: BranchVerdict) -> str
        # "&lt;verdict> (&lt;reason>), &lt;place>, &lt;what happens>", then ", worktree &lt;path written with />" and ", ticket &lt;ID>" when they are set
        # place: "local", "on the host" or "local and on the host"
        # what happens: "left alone" for NONE, "rebased by prune --rebase-live" for REBASE, "deleted by prune after a backup" for DELETE
        # example: "merged (ancestor), local, deleted by prune after a backup"
    def show(self, verdicts: List[BranchVerdict]) -> None   # through TerminalConsole.table, one row (branch, describe) per verdict

Module hscaffold.module.board.branch.listing.listing
class BranchListing(BoardFlow):
    def __init__(self, root: Path, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    async def branches(self) -> ExitCode   # prints the notes with LineKind.INFORMATION, then the table; ExitCode.SUCCESS

Uses:
hscaffold.core.terminal.output.console.console.TerminalConsole()
hscaffold.core.exception.enums.ExitCode
hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=&lt;Path>)
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch, location, verdict, reason, base, worktree=None, ticket=None, action)
hscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)

### <a id="k10"></a>K10: Tests: the prune

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/board/branch/prune/conftest.py`
- `tests/module/board/branch/prune/stand_in_host.py`
- `tests/module/board/branch/prune/test_deletion.py`
- `tests/module/board/branch/prune/test_refusal.py`
- `tests/module/board/branch/prune/test_option.py`

**Done when:** `uv run ruff check tests/module/board/branch/prune` passes, and `uv run pytest tests/module/board/branch/prune -n 2` fails only because `hscaffold.module.board.branch.prune.prune` does not exist yet.

**Brief:**

Write the tests of the prune flow: survey, backup, deletion, restore command, then the optional rebase.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 5 to 9, A1, A5, A7, 6a, 6b, 7a, 7b), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).

Build the repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main`, `git branch develop`, a bare `origin`, and a `harness.yaml` whose `git.host` is `plain`. `stand_in_host.py` holds one class, a subclass of the existing `hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter`, which refuses to delete the branches it was given (it raises `SEGitHostRefusedError(adapter_id, operation, cause, action)`) and records whether a bundle existed when `_delete_branch` was called.

Cover:
- the merged and the abandoned branches go, locally and on `origin`, with their worktree; the live, open and protected ones stay;
- the bundle exists before the first deletion;
- the restore command printed on its own line brings a deleted branch back with its commits;
- the uncommitted work of a removed worktree is in the bundle;
- `dry_run`: nothing is deleted, no bundle and no backup folder is written, and the branches that would go are named;
- a bundle that cannot be written (the path `.git/hscaffold/backups` is a file): `SEBranchBackupFailed`, and every branch and worktree is still there;
- a host that refuses one branch: that branch is kept locally and on the host with its worktree, the others go, and the answer is FAILURE;
- `force`: main and develop survive, the refusal is printed, a live and an open branch survive, the merged branches still go, and the answer is FAILURE;
- `rebase_live` rebases the live branches after the deletions, and with `dry_run` it only names them;
- nothing to delete: NOTHING is printed, no bundle is written, SUCCESS; a second run right after a prune gives that.

One class per file. Rules: AGENT.md, section Tests; nothing POSIX-only.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.prune.prune
class BranchPrune(BoardFlow):
    NOTHING: ClassVar[str] = "There is no branch to delete."
    DRY_RUN: ClassVar[str] = "Dry run: no bundle is written and no branch is deleted."
    WOULD_DELETE: ClassVar[str] = "Would delete {branch} ({reason})."
    WOULD_REBASE: ClassVar[str] = "Would rebase {branch} onto {base}."
    DELETED: ClassVar[str] = "Deleted {branch}."
    KEPT: ClassVar[str] = "Kept {branch}: {cause}"
    BUNDLE: ClassVar[str] = "Backup bundle: {path}"
    RESTORE: ClassVar[str] = "Restore the deleted branches with: {command}"
    FORCE_REFUSED: ClassVar[str] = "Refused: {main} and {development} are never rebased, reset, force-pushed or deleted, even with --force."
    def __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    async def prune(self) -> ExitCode
        # SUCCESS, or FAILURE when a deletion or a rebase failed or when force was given
        # raises SEBranchBackupFailed (nothing deleted), SEBranchBaseMissing, SEBranchRepositoryMissing, SEBoardConfigRefused, SEBoardModuleOff
    # BUNDLE and RESTORE are written with console.write, so that they are never wrapped; the other lines with console.line
    # order for one branch: the host's copy, the worktree, the local branch, the tracking reference; a failure keeps what is left and goes on with the next branch

Uses:
hscaffold.core.exception.enums.ExitCode
hscaffold.core.terminal.output.console.console.TerminalConsole()
hscaffold.module.board.branch.exception.SEBranchBackupFailed
hscaffold.model.extension.adapter.git.exception.SEGitHostRefusedError
hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=&lt;Path>), with the hook _delete_branch(self, name: str) -> Optional[Degradation]
The bundles are in &lt;common Git folder>/hscaffold/backups/, and the uncommitted work under refs/hscaffold-backup/

### <a id="k11"></a>K11: Tests: the commands board branches and board prune

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/command/board/conftest.py`
- `tests/command/board/test_board.py`
- `tests/command/board/test_branches.py`
- `tests/command/board/test_prune.py`
- `tests/command/test_hscaffold.py`

**Done when:** `uv run ruff check tests/command/board tests/command/test_hscaffold.py` passes, the existing tests of `tests/command/test_hscaffold.py` still pass, and the new tests fail only because the board commands do not exist yet.

**Brief:**

Write the tests of the two commands from end to end, one per acceptance criterion of `docs/tickets/T6.05/TICKET.md`, and add one test to `tests/command/test_hscaffold.py` that the `board` group is registered with its help and listed, as the test of the ticket group does. Keep its other tests unchanged.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [platforms](docs/specs/05-non-functional/platforms.md).

`conftest.py` builds a repository on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`, with an open branch (`feature/T9.01`), a merged one and a live one, a `harness.yaml` whose `git.host` is `plain` (copy the `HARNESS_YAML` text of `tests/command/ticket/conftest.py` and change the host), and `monkeypatch.chdir`. Invoke with `CliRunner` and the environment NO_COLOR=1, TERM=dumb, COLUMNS=200, as that conftest does.

Cover:
1. `board branches`: each of the four kinds of branch has its verdict, exit 0;
2. `board prune`: the bundle exists and the printed command restores the deleted branch;
3. `board prune --force`: main and develop survive;
4. no develop: both commands work and say main is the base;
5. a shallow clone: no error, and a branch that cannot be compared is live;
6. a bundle that cannot be written: nothing is deleted, and `SEBranchBackupFailed` is raised, whose exit code is not 0;
7. `--dry-run`: nothing is deleted and no bundle is written;
8. the output holds no `\\` path separator and lists the branches in the same order on a second run.
Also: the group's help lists `branches` and `prune`, and the options `--dry-run`, `--rebase-live` and `--force` are in the help of `prune`.

One Test class per file. Rules: AGENT.md, section Tests.

Interface (the tests and the code meet on it): Module hscaffold.command.board.board
class BoardCommand(LifecycleCommand):
    NAME: ClassVar[str] = "board"
    HELP: ClassVar[str] = "Give each branch its verdict, and delete the ones that are done."
    def __init__(self, logger: Optional[Logger] = None) -> None
    branches: BranchesCommand
    def callback(self) -> Callable[..., None]      # the callback of the branches command
    def register(self, app: typer.Typer) -> None   # adds the group board, whose commands BranchesCommand registers

Module hscaffold.command.board.branches
class BranchesCommand(LifecycleCommand):
    NAME: ClassVar[str] = "branches"
    HELP: ClassVar[str] = "Print the verdict of every branch, local and on the host."
    PRUNE_NAME: ClassVar[str] = "prune"
    PRUNE_HELP: ClassVar[str] = "Delete the branches whose verdict allows it, after a backup bundle."
    DRY_RUN_HELP: ClassVar[str] = "Show what would be deleted, write no bundle and delete nothing."
    REBASE_LIVE_HELP: ClassVar[str] = "Rebase the live branches onto the base branch afterwards."
    FORCE_HELP: ClassVar[str] = "Changes no verdict: the main and the development branches are always refused."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]      # the bound method branches
    def register(self, app: typer.Typer) -> None   # adds the commands branches and prune to the group it is given
    def branches(self, ctx: typer.Context) -> None
    def prune(self, ctx: typer.Context, dry_run: bool = False, rebase_live: bool = False, force: bool = False) -> None   # --dry-run, --rebase-live, --force

hscaffold.command.hscaffold.HscaffoldCommand.application() registers BoardCommand()
hscaffold.module.board.branch.exception.SEBranchBackupFailed, with EXIT_CODE ExitCode.FAILURE
The bundles are in &lt;common Git folder>/hscaffold/backups/

### <a id="k12"></a>K12: Give a Git call extra environment variables

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/git/command/command.py`
- `src/hscaffold/core/git/command/factory/factory.py`
- `src/hscaffold/core/git/process/process.py`

**Done when:** `uv run pytest tests/core/git tests/engine/orchestrator/worktree tests/extension/adapter/git -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Add an optional `environment` to `GitCommand`, `GitCommandFactory` and the three public methods of `GitProcess`, as the interface pins it, and change nothing else: every existing caller passes four positional arguments and must keep working. The backup of T6.05 needs it to stage a worktree on an index of its own through GIT_INDEX_FILE.

Specification: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), step 6 and error flow 6b.

- The given variables win over those of the process, but GIT_TERMINAL_PROMPT stays `0`.
- Copy the dictionary, so that a later change by the caller has no effect.
- Never log a value of the environment, only the number of variables.
- Update the docstrings (`Attributes:`, `Args:`).

Rules: AGENT.md, sections Docstrings, Logging and Typing.

Interface (the tests and the code meet on it): Module hscaffold.core.git.command.command
class GitCommand(AsyncRunnable):
    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None
    environment: Dict[str, str]  # a copy of the argument, {} when None
    # the process environment is {**os.environ, **environment, "GIT_TERMINAL_PROMPT": "0"}

Module hscaffold.core.git.command.factory.factory
class GitCommandFactory(RunnableFactory[GitCommand]):
    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None
    environment: Dict[str, str]  # a copy of the argument, {} when None
    def create(self) -> GitCommand

Module hscaffold.core.git.process.process
class GitProcess:
    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str          # raises SEGitError
    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes  # raises SEGitError
    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]  # raises SEGitError only when Git cannot run

### <a id="k13"></a>K13: Write the branch verdict and report models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K16](#k16), [K18](#k18), [K19](#k19), [K17](#k17), [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/__init__.py`
- `src/hscaffold/model/module/board/branch/__init__.py`
- `src/hscaffold/model/module/board/branch/enums.py`
- `src/hscaffold/model/module/board/branch/verdict/__init__.py`
- `src/hscaffold/model/module/board/branch/verdict/verdict.py`
- `src/hscaffold/model/module/board/branch/verdict/exception/__init__.py`
- `src/hscaffold/model/module/board/branch/verdict/exception/branch_verdict_exceptions.py`
- `src/hscaffold/model/module/board/branch/report/__init__.py`
- `src/hscaffold/model/module/board/branch/report/report.py`
- `src/hscaffold/model/module/board/branch/report/exception/__init__.py`
- `src/hscaffold/model/module/board/branch/report/exception/branch_report_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the models the interface pins, in the style of `src/hscaffold/model/module/rule/`.

Specifications: [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) (fields, verdicts, actions) and [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md). `not-comparable` is the reason of a live branch that cannot be compared, which E-F6-02 asks for under Format and validation.

- Every field has a `Field(description=...)` and a `@field_validator(mode="before")` that raises its own exception. `None` becomes the default where there is one. Strip strings and refuse empty ones.
- The rule between verdict and action is a `@model_validator(mode="after")` that raises `SEBranchVerdictActionMismatch`. It is the safety that no kept or live branch is ever given the action delete.
- `accepts` refuses what `GitConfig` refuses in a branch name: whitespace, `..`, and its constants FORBIDDEN_CHARACTERS, FORBIDDEN_STARTS and FORBIDDEN_ENDS, which you import from `hscaffold.model.core.config.git.config`. It also refuses a character that cannot be printed (`str.isprintable`). The validator of `branch` uses it.
- Models never log and import only `hscaffold.model` and `hscaffold.core.exception`. No `@classmethod`: a static method sits under the public banner.
- `exception/__init__.py` re-exports every exception in a sorted `__all__`, the other `__init__.py` files are empty.

Rules: AGENT.md, sections Pydantic models, Exceptions, Data and enums.

Interface (the tests and the code meet on it): Module hscaffold.model.module.board.branch.enums (StrEnum, @unique, sorted by name)
class BranchAction: DELETE = "delete", NONE = "none", REBASE = "rebase"
class BranchLocation: BOTH = "both", LOCAL = "local", REMOTE = "remote"
class BranchReason: ANCESTOR = "ancestor", INTEGRATED = "integrated", NOT_COMPARABLE = "not-comparable", OPEN = "open", OWN_COMMITS = "own-commits", PROTECTED = "protected", SUPERSEDED = "superseded"
class BranchVerdictKind: ABANDONED = "abandoned", KEEP = "keep", LIVE = "live", MERGED = "merged"

Module hscaffold.model.module.board.branch.verdict.verdict
class BranchVerdict(BaseModel):  # extra="forbid", frozen=True
    branch: str
    location: BranchLocation
    verdict: BranchVerdictKind
    reason: BranchReason
    base: str
    worktree: Optional[Path] = None
    ticket: Optional[str] = None   # T&lt;phase>.&lt;nn>
    action: BranchAction
    @staticmethod
    def accepts(name: str) -> bool   # whether a branch name holds only allowed characters
    # after validation: KEEP needs NONE; MERGED and ABANDONED need DELETE; LIVE needs REBASE or NONE

Package hscaffold.model.module.board.branch.verdict.exception (file branch_verdict_exceptions.py)
SEInvalidBranchVerdictException(SEInvalidModelException), and its subclasses SEBranchVerdictActionMismatch, SEBranchVerdictInvalidAction, SEBranchVerdictInvalidBase, SEBranchVerdictInvalidBranch, SEBranchVerdictInvalidLocation, SEBranchVerdictInvalidReason, SEBranchVerdictInvalidTicket, SEBranchVerdictInvalidVerdict, SEBranchVerdictInvalidWorktree

Module hscaffold.model.module.board.branch.report.report
class BranchReport(BaseModel):  # extra="forbid", frozen=True
    base: str                        # the name of the branch judged against, such as develop
    base_reference: str              # its full reference, such as refs/remotes/origin/develop
    remote: Optional[str] = None     # the remote whose branches were read, None when none were
    notes: List[str] = []            # sentences to print before the table
    verdicts: List[BranchVerdict] = []
    def doomed(self) -> List[BranchVerdict]   # the verdicts whose action is DELETE, in order
    def live(self) -> List[BranchVerdict]     # the verdicts whose action is REBASE, in order

Package hscaffold.model.module.board.branch.report.exception (file branch_report_exceptions.py)
SEInvalidBranchReportException(SEInvalidModelException), and its subclasses SEBranchReportInvalidBase, SEBranchReportInvalidBaseReference, SEBranchReportInvalidNotes, SEBranchReportInvalidRemote, SEBranchReportInvalidVerdicts

### <a id="k14"></a>K14: Write the board flow and the error families

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K15](#k15), [K18](#k18), [K17](#k17), [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/flow.py`
- `src/hscaffold/module/board/exception/__init__.py`
- `src/hscaffold/module/board/exception/board_errors.py`
- `src/hscaffold/module/board/branch/__init__.py`
- `src/hscaffold/module/board/branch/exception/__init__.py`
- `src/hscaffold/module/board/branch/exception/branch_errors.py`

**Done when:** `uv run pytest tests/module/board/test_flow.py tests/module/board/exception tests/module/board/branch/exception`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write what every board command shares, on the pattern of `src/hscaffold/module/ticket/flow.py` and `src/hscaffold/module/ticket/exception/`.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (Commands and configuration, Error flows) and the [repository layout](docs/specs/03-technical/repository-layout.md), which puts the board code in `src/hscaffold/module/board/`.

- `harness()` loads `<root>/harness.yaml` with `HarnessConfigFile().load(path)`, turns `SEHarnessFileError` and `SEInvalidHarnessConfigException` into `SEBoardConfigRefused` (`raise ... from error`, with the cause and the action of the error), and raises `SEBoardModuleOff` when `config.modules.board` is false.
- Log at ERROR just before each raise, and never the content of the file.
- The grouped exception files have the base class first, then the others sorted by name. Each `exception/__init__.py` re-exports them in a sorted `__all__`. `branch/__init__.py` is empty.
- `src/hscaffold/module/board/__init__.py` exists already: leave it.

Rules: AGENT.md, sections Exceptions, Messages and Logging.

Interface (the tests and the code meet on it): Module hscaffold.module.board.flow
class BoardFlow:
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    root: Path; console: TerminalConsole
    def harness(self) -> HarnessConfig   # raises SEBoardConfigRefused, SEBoardModuleOff

Package hscaffold.module.board.exception (file board_errors.py)
class SEBoardError(SEError): EXIT_CODE = ExitCode.FAILURE
class SEBoardConfigRefused(SEBoardError): EXIT_CODE = ExitCode.USAGE
class SEBoardModuleOff(SEBoardError): EXIT_CODE = ExitCode.USAGE

Package hscaffold.module.board.branch.exception (file branch_errors.py)
class SEBranchError(SEError): EXIT_CODE = ExitCode.FAILURE
class SEBranchBackupFailed(SEBranchError): EXIT_CODE = ExitCode.FAILURE       # the bundle cannot be written
class SEBranchBaseMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE        # neither the development nor the main branch exists
class SEBranchRepositoryMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE  # the folder is in no Git repository

Every exception takes (cause: str, action: str), as SEException does.

### <a id="k15"></a>K15: Read and delete branches through Git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K14](#k14) | [K16](#k16), [K18](#k18), [K19](#k19), [K17](#k17), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/branch/repository/__init__.py`
- `src/hscaffold/module/board/branch/repository/repository.py`

**Done when:** `uv run pytest tests/module/board/branch/repository -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `BranchRepository`, the one class that reads, compares and deletes branches through Git.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 2, 3 and 7, A3, A4, A5, 2a, 3a), [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) and [platforms](docs/specs/05-non-functional/platforms.md).

- Every call goes through `GitProcess` of `hscaffold.core.git.process.process` (`call` raises on a non-zero exit, `probe` gives the exit code), with each argument as one list item. Put `--` before names where Git allows it.
- `fetch` gives the explicit refspec of the interface, because a shallow clone tracks one branch only. It writes only `refs/remotes/<remote>/`. A failure is logged at WARNING and answers False.
- Read the references with `for-each-ref` and a tab-separated format, the worktrees with `worktree list --porcelain -z`. The first worktree listed is the main checkout. Compare paths once resolved.
- `compared` is `git merge-base` after both names resolve. `ancestor` is `git merge-base --is-ancestor`.
- `own_subjects` reads `git cherry -v <base> <reference>` (the lines that start with `+`), then `git log --merges --format=%s <base>..<reference>`, because `git cherry` leaves merge commits out and their resolution would otherwise be lost.
- `remove_worktree` runs `git worktree remove --force`, removes a folder that stays with `FileTree` of `hscaffold.core.file.tree.tree`, then runs `git worktree prune`, as `WorktreeFolder._discard` does in `src/hscaffold/engine/orchestrator/worktree/worktree.py`.
- Nothing here judges a branch. Say in the `Notes:` that the callers never give a long-lived branch to a deletion.

Rules: AGENT.md; the sync methods before the async ones; a log in every method of several statements.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.repository.repository
class BranchRepository:
    HEADS: ClassVar[str] = "refs/heads/"
    REMOTES: ClassVar[str] = "refs/remotes/"
    PREFERRED_REMOTE: ClassVar[str] = "origin"
    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    root: Path; git: GitProcess
    async def check(self) -> None                              # raises SEBranchRepositoryMissing when root is in no repository
    async def remote(self) -> Optional[str]                    # "origin" when listed, else the first name sorted, else None
    async def fetch(self, remote: str) -> bool                 # fetch --quiet --no-tags &lt;remote> +refs/heads/*:refs/remotes/&lt;remote>/*; False when Git refuses or times out
    async def shallow(self) -> bool
    async def heads(self) -> Dict[str, str]                    # local branch name -> full commit
    async def tracked(self, remote: str) -> Dict[str, str]     # branch name -> full commit of refs/remotes/&lt;remote>/, without HEAD
    async def resolves(self, reference: str) -> bool           # the reference or hash names a commit that is here
    async def compared(self, base: str, reference: str) -> bool  # both are here and share a common history
    async def ancestor(self, reference: str, base: str) -> bool  # reference is reachable from base
    async def own_subjects(self, base: str, reference: str) -> List[str]  # subjects of the commits git cherry marks with +, then those of the branch's own merge commits
    async def subjects(self, reference: str) -> List[str]      # every commit subject reachable from the reference
    async def worktrees(self) -> Dict[str, Path]               # branch -> resolved path of each linked worktree whose branch is not in use
    async def in_use(self) -> Set[str]                         # branches checked out in the main checkout, in the worktree that holds root, or in a locked worktree
    async def common_folder(self) -> Path                      # the resolved common Git folder
    async def delete_local(self, name: str) -> None            # git branch -D; raises SEGitError
    async def delete_tracked(self, remote: str, name: str) -> None  # does nothing when the reference is already gone; raises SEGitError
    async def remove_worktree(self, path: Path) -> None        # with its uncommitted files; raises SEGitError or OSError when the folder stays

Package hscaffold.module.board.branch.exception: SEBranchRepositoryMissing(cause: str, action: str)
Package hscaffold.core.git.exception: SEGitError
Module hscaffold.core.git.process.process: GitProcess()

### <a id="k16"></a>K16: Judge one branch

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K13](#k13), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/branch/ticket/__init__.py`
- `src/hscaffold/module/board/branch/ticket/ticket.py`
- `src/hscaffold/module/board/branch/judge/__init__.py`
- `src/hscaffold/module/board/branch/judge/judge.py`

**Done when:** `uv run pytest tests/module/board/branch/judge tests/module/board/branch/ticket -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the verdict of one branch and the reading of its ticket.

Specifications: [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (step 3, A2, 3a).

The order of the checks is the safety of the command, so keep it:
1. the main or the development branch, compared with `casefold()` so that Windows, macOS and Linux agree: keep, protected, none;
2. a name in `in_use`: keep, open, none;
3. a branch name that holds a ticket ID missing from `done`: keep, open, none;
4. then each reference, against `base_reference`: not comparable gives live, not-comparable, none; an ancestor gives merged, ancestor, delete; no own subject gives merged, integrated, delete; a branch of a done ticket whose own subjects all start with the ID of a done ticket gives abandoned, superseded, delete; anything else gives live, own-commits, rebase;
5. with several references, the verdict that keeps the most wins: live, then abandoned, then merged. Between two live ones, not-comparable wins, so that nothing is rebased blindly.

An ancestor must never come before the ticket check: a new branch of an open ticket has no commit yet.

Rules: AGENT.md; patterns are `ClassVar` strings; log the verdict and its reason at DEBUG.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.ticket.ticket
class BranchTicket:
    NAME_PATTERN: ClassVar[str]      # a ticket ID T&lt;phase>.&lt;nn> anywhere in a branch name, with no letter, digit or dot before it and no digit after it
    SUBJECT_PATTERN: ClassVar[str]   # a ticket ID at the start of a subject, followed by a colon or a space
    def __init__(self, logger: Optional[Logger] = None) -> None
    def of_branch(self, name: str) -> Optional[str]
    def of_subject(self, subject: str) -> Optional[str]
    def done(self, subjects: List[str]) -> Set[str]   # the IDs the subjects start with

Module hscaffold.module.board.branch.judge.judge
class BranchJudge:
    def __init__(self, repository: BranchRepository, config: GitConfig, base: str, base_reference: str, logger: Optional[Logger] = None) -> None
    async def judge(self, name: str, references: List[str], location: BranchLocation, done: Set[str], in_use: Set[str], worktree: Optional[Path] = None) -> BranchVerdict
    # references: the full references or hashes of the branch, the local one first
    # order: protected (main and development branch, ignoring case), in use, ticket not done, then each reference: not comparable, ancestor, integrated, superseded, own commits
    # several references: LIVE wins over ABANDONED, which wins over MERGED
    # actions: KEEP none; MERGED and ABANDONED delete; LIVE rebase, but none when not comparable

Uses:
hscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)
hscaffold.model.core.config.git.config.GitConfig(host="plain", main_branch="main", development_branch="develop")
hscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen, with branch: str, location, verdict, reason, base: str, worktree: Optional[Path], ticket: Optional[str], action

### <a id="k18"></a>K18: Write the backup bundle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/branch/backup/__init__.py`
- `src/hscaffold/module/board/branch/backup/backup.py`

**Done when:** `uv run pytest tests/module/board/branch/backup -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the bundle that holds every branch about to be deleted and the uncommitted work of every worktree about to be removed.

Specifications: [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) and [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 6 and 8, 6a, 6b, Files written).

- The folder is `hscaffold/backups` below `repository.common_folder()`, never a temporary folder of the system. The name is `branches-<UTC stamp>.bundle`, with microseconds and no colon, so that Windows accepts it.
- The references: `refs/heads/<name>` for a local copy, `refs/remotes/<remote>/<name>` for a remote one.
- A worktree with uncommitted work (`git status --porcelain`) is saved as a commit on an index of its own: set GIT_INDEX_FILE to a file of the backup folder through the `environment` argument of `GitProcess`, then `read-tree HEAD`, `add -A -- .`, `write-tree` and `commit-tree <tree> -p HEAD -m ...` in the worktree. Its own index and files never change.
- Turn the large-file filter off for `status` and `add` with `-c filter.lfs.process= -c filter.lfs.clean= -c filter.lfs.smudge= -c filter.lfs.required=false`, as 6b asks.
- Give `commit-tree` the variables GIT_AUTHOR_NAME, GIT_AUTHOR_EMAIL, GIT_COMMITTER_NAME and GIT_COMMITTER_EMAIL, so that a machine with no Git identity can write a backup.
- Keep that commit under `refs/hscaffold-backup/<stamp>/<n>` while `git bundle create` runs, then run `git bundle verify`. Delete these references and the index file in a `finally`.
- Any `SEGitError` or `OSError` removes a partial bundle, is logged at ERROR and becomes `SEBranchBackupFailed` (`from error`), whose message says that nothing was deleted.
- The restore command uses double quotes, which bash, PowerShell and cmd all accept.

Say in the `Notes:` that files ignored by Git are not saved. Rules: AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.backup.backup
class BranchBackup:
    FOLDER: ClassVar[str] = "hscaffold/backups"             # below the common Git folder
    REFERENCES: ClassVar[str] = "refs/hscaffold-backup/"     # the reserved namespace of the uncommitted work
    def __init__(self, repository: BranchRepository, logger: Optional[Logger] = None) -> None
    def restore_command(self, bundle: Path) -> str   # git fetch "&lt;bundle, written with />" "refs/*:refs/*"
    async def write(self, doomed: List[BranchVerdict], remote: Optional[str]) -> Path   # the verified bundle; raises SEBranchBackupFailed

Uses:
hscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)
hscaffold.module.board.branch.exception.SEBranchBackupFailed
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch="feature/x", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.MERGED, reason=BranchReason.ANCESTOR, base="develop", worktree=None, ticket=None, action=BranchAction.DELETE)
hscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind

### <a id="k19"></a>K19: Rebase the live branches

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K13](#k13), [K15](#k15) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/branch/rebase/__init__.py`
- `src/hscaffold/module/board/branch/rebase/rebase.py`

**Done when:** `uv run pytest tests/module/board/branch/rebase -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the rebase of the live branches onto the base, one after the other.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (step 9), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) and [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).

- Only a verdict whose action is REBASE is touched. Any other is ignored, so a long-lived branch is never rebased.
- A remote-only branch prints REMOTE_ONLY, a worktree with uncommitted work prints DIRTY, and a branch that already holds the base prints CURRENT. None of the three is a failure.
- A branch with a worktree is rebased there. Another is rebased in a temporary worktree, so that the HEAD, the index and the files of the main checkout never change: place it beside the checkout with `WorktreeFolder(root, "rebase").worktree_path(...)` of `hscaffold.engine.orchestrator.worktree.worktree`, which is never a temporary folder of the system, and remove it in a `finally` with `repository.remove_worktree`. Remove the parent folder when it is empty.
- Run `git -c rebase.updateRefs=false -c rebase.autoStash=false rebase <base_reference>`: a setting of the person must not move another branch.
- When it fails, run `git rebase --abort`, log at WARNING, print CONFLICT and go on with the next branch.
- Nothing is pushed. Say so in the `Notes:`.

Print with `console.line`: DONE for a rebased branch, INFORMATION for a current one, SKIPPED for a skipped one, FAILED for a conflict. Rules: AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.rebase.rebase
class BranchRebase:
    REBASED: ClassVar[str] = "Rebased {branch} onto {base}."
    CURRENT: ClassVar[str] = "{branch} is already on top of {base}."
    REMOTE_ONLY: ClassVar[str] = "Left {branch} as it is: it has no local copy."
    DIRTY: ClassVar[str] = "Left {branch} as it is: its worktree holds uncommitted work."
    CONFLICT: ClassVar[str] = "Left {branch} as it is: it does not rebase onto {base} without a conflict."
    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    async def rebase(self, verdicts: List[BranchVerdict], base: str, base_reference: str) -> bool   # True when no rebase failed; a skipped branch is no failure

Uses:
hscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)
hscaffold.core.terminal.output.console.console.TerminalConsole()
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch="feature/x", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.LIVE, reason=BranchReason.OWN_COMMITS, base="develop", worktree=None, ticket=None, action=BranchAction.REBASE)
hscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind

### <a id="k17"></a>K17: Survey the local and the host's branches

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/branch/survey/__init__.py`
- `src/hscaffold/module/board/branch/survey/survey.py`

**Done when:** `uv run pytest tests/module/board/branch/survey -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the survey: list every branch, choose the base, judge each one and return a `BranchReport`.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 2 and 3, A3, A4, A5, A7, 2a), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).

1. `repository.check()`, then the remote. With no remote, the host is never asked: `PlainGitAdapter.list_branches` gives the local branches when there is none.
2. With a remote, fetch first. If the fetch fails, do not ask the host, for the same reason, and add NOT_READ.
3. Ask `adapter().list_branches()` through `asyncio.to_thread`, since an adapter is synchronous and may run its own event loop. A `SEGitHostError`, a `SECredentialError` or a `Degradation` is logged at WARNING and adds NOT_READ.
4. Add NO_PULL_REQUEST when the host was read and `GitHostCapability.PULL_REQUESTS` is not in the adapter's CAPABILITIES, SHALLOW for a shallow clone, and SKIPPED for a name `BranchVerdict.accepts` refuses.
5. The base is the first that exists of: the development branch on the remote, the local one, the main branch on the remote, the local one. Add NO_DEVELOPMENT when it is the main branch. None of them raises `SEBranchBaseMissing`, whose action names `git.main-branch` of `harness.yaml`.
6. The done tickets are `BranchTicket().done(...)` of the subjects of the base.
7. Judge each name once, sorted. Its references are `refs/heads/<name>` when it is local, then the commit the host gave (the tracking reference when the host gave none). A host commit that was not fetched is then not comparable, so it is live.

Nothing else is written in the repository. `AdapterLookup().git_host(config)` keeps its default caller, the least privileged one. Rules: AGENT.md; layers: `module` may use `extension`, `core` and `model`.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.survey.survey
class BranchSurvey:
    NO_DEVELOPMENT: ClassVar[str] = "The repository has no branch {development}: the verdicts are given against {main}."
    NOT_READ: ClassVar[str] = "The branches of the remote {remote} were not read: only the local branches are judged."
    NO_PULL_REQUEST: ClassVar[str] = "The host has no pull request to consult: the branches are read through Git alone."
    SHALLOW: ClassVar[str] = "The clone is shallow: a branch that cannot be compared is left as live."
    SKIPPED: ClassVar[str] = "The branch {branch} was skipped: its name holds characters that are not allowed."
    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None
    repository: BranchRepository
    def adapter(self) -> GitHostAdapter     # the host given, else AdapterLookup().git_host(config), built once and only when asked
    async def survey(self) -> BranchReport  # raises SEBranchRepositoryMissing, SEBranchBaseMissing

Uses:
hscaffold.model.module.board.branch.report.report.BranchReport, frozen: base: str, base_reference: str, remote: Optional[str], notes: List[str], verdicts: List[BranchVerdict], doomed() and live() -> List[BranchVerdict]
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen: branch, location, verdict, reason, base, worktree, ticket, action
hscaffold.model.module.board.branch.enums: BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)
hscaffold.module.board.branch.exception: SEBranchBaseMissing, SEBranchRepositoryMissing
hscaffold.core.config.file.HarnessConfigFile().load(path) -> HarnessConfig, to build the configuration from a harness.yaml whose git.host is plain
hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=&lt;Path>), with list_branches() -> Union[List[GitBranch], Degradation]

### <a id="k20"></a>K20: Print the table of verdicts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K09](#k09), [K13](#k13), [K14](#k14), [K17](#k17) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/branch/table/__init__.py`
- `src/hscaffold/module/board/branch/table/table.py`
- `src/hscaffold/module/board/branch/listing/__init__.py`
- `src/hscaffold/module/board/branch/listing/listing.py`

**Done when:** `uv run pytest tests/module/board/branch/table tests/module/board/branch/listing`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the table of verdicts and the flow behind `hscaffold board branches`.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 1 to 4 and Terminal screens: a table printed by the terminal kit) and [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md).

- `BranchTable` prints through `TerminalConsole.table(rows, headers)`, which has two columns and falls back to `name: value` lines in plain mode. Do not change the console.
- Branch on `BranchLocation` and `BranchAction` with `match`/`case`. Write paths with `as_posix()`, so that the output is the same on the three systems.
- `BranchListing.branches` loads the configuration with `self.harness()`, runs `BranchSurvey(self.root, config, self.host).survey()`, prints each note with `console.line(LineKind.INFORMATION, note)`, then the table. It deletes and writes nothing.
- Hand no logger to a class you build, nor to `super().__init__`.

Rules: AGENT.md, sections File shape, Logging and Docstrings.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.table.table
class BranchTable:
    HEADERS: ClassVar[Tuple[str, str]] = ("Branch", "Verdict")
    EMPTY: ClassVar[str] = "There is no branch to judge."
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def describe(self, verdict: BranchVerdict) -> str
        # "&lt;verdict> (&lt;reason>), &lt;place>, &lt;what happens>", then ", worktree &lt;path written with />" and ", ticket &lt;ID>" when they are set
        # place: "local", "on the host" or "local and on the host"
        # what happens: "left alone" for NONE, "rebased by prune --rebase-live" for REBASE, "deleted by prune after a backup" for DELETE
        # example: "merged (ancestor), local, deleted by prune after a backup"
    def show(self, verdicts: List[BranchVerdict]) -> None   # through TerminalConsole.table, one row (branch, describe) per verdict

Module hscaffold.module.board.branch.listing.listing
class BranchListing(BoardFlow):
    def __init__(self, root: Path, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    async def branches(self) -> ExitCode   # prints the notes with LineKind.INFORMATION, then the table; ExitCode.SUCCESS

Uses:
hscaffold.core.terminal.output.console.console.TerminalConsole()
hscaffold.core.exception.enums.ExitCode
hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=&lt;Path>)
hscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch, location, verdict, reason, base, worktree=None, ticket=None, action)
hscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)

### <a id="k21"></a>K21: Prune the branches after the backup

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K10](#k10), [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17), [K18](#k18), [K19](#k19) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/branch/prune/__init__.py`
- `src/hscaffold/module/board/branch/prune/prune.py`

**Done when:** `uv run pytest tests/module/board -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the flow behind `hscaffold board prune`, on the classes already in `src/hscaffold/module/board/branch/`: `BranchSurvey`, `BranchBackup`, `BranchRebase` and `BranchRepository`.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 5 to 9, A1, A5, 6a, 7a, 7b), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).

1. Load the configuration, run the survey, print its notes.
2. With `force`, print FORCE_REFUSED with `LineKind.REFUSED`. It changes no verdict: it deletes nothing more, and the answer is FAILURE at the end.
3. With `dry_run`, print DRY_RUN and what would be deleted, and what would be rebased with `rebase_live`. Write and delete nothing.
4. With nothing to delete, print NOTHING and write no bundle.
5. Otherwise write the bundle first, for `report.doomed()` only. `SEBranchBackupFailed` goes up untouched, so nothing is deleted.
6. Delete one branch at a time, in this order: the host's copy with `survey.adapter().delete_branch(name)` through `asyncio.to_thread` when the location is remote or both; the worktree; the local branch; the tracking reference. When the host refuses (`SEGitHostError`, `SECredentialError` or a `Degradation`), the local branch and its worktree are kept too. A `SEGitError` or an `OSError` keeps what is left. Each failure is logged at WARNING and printed with KEPT, and the next branch goes on.
7. Print the bundle and the restore command with `console.write`, so that they are never wrapped and can be copied.
8. With `rebase_live`, rebase `report.live()` afterwards.

Split the steps into private helpers. Hand no logger to a class you build. Rules: AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.module.board.branch.prune.prune
class BranchPrune(BoardFlow):
    NOTHING: ClassVar[str] = "There is no branch to delete."
    DRY_RUN: ClassVar[str] = "Dry run: no bundle is written and no branch is deleted."
    WOULD_DELETE: ClassVar[str] = "Would delete {branch} ({reason})."
    WOULD_REBASE: ClassVar[str] = "Would rebase {branch} onto {base}."
    DELETED: ClassVar[str] = "Deleted {branch}."
    KEPT: ClassVar[str] = "Kept {branch}: {cause}"
    BUNDLE: ClassVar[str] = "Backup bundle: {path}"
    RESTORE: ClassVar[str] = "Restore the deleted branches with: {command}"
    FORCE_REFUSED: ClassVar[str] = "Refused: {main} and {development} are never rebased, reset, force-pushed or deleted, even with --force."
    def __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    async def prune(self) -> ExitCode
        # SUCCESS, or FAILURE when a deletion or a rebase failed or when force was given
        # raises SEBranchBackupFailed (nothing deleted), SEBranchBaseMissing, SEBranchRepositoryMissing, SEBoardConfigRefused, SEBoardModuleOff
    # BUNDLE and RESTORE are written with console.write, so that they are never wrapped; the other lines with console.line
    # order for one branch: the host's copy, the worktree, the local branch, the tracking reference; a failure keeps what is left and goes on with the next branch

Uses:
hscaffold.core.exception.enums.ExitCode
hscaffold.core.terminal.output.console.console.TerminalConsole()
hscaffold.module.board.branch.exception.SEBranchBackupFailed
hscaffold.model.extension.adapter.git.exception.SEGitHostRefusedError
hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=&lt;Path>), with the hook _delete_branch(self, name: str) -> Optional[Degradation]
The bundles are in &lt;common Git folder>/hscaffold/backups/, and the uncommitted work under refs/hscaffold-backup/

### <a id="k22"></a>K22: Add the commands board branches and board prune

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K11](#k11), [K20](#k20), [K21](#k21) | [K23](#k23), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/board/__init__.py`
- `src/hscaffold/command/board/board.py`
- `src/hscaffold/command/board/branches.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command tests/module/board -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass, and `uv run hscaffold board --help` lists `branches` and `prune`.

**Brief:**

Add the group `board` to the command line, with its commands `branches` and `prune`.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (Commands and configuration), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md).

- A command class holds no logic: no branch, loop, `try`, `with` or comprehension. `branches` runs `asyncio.run(BranchListing(self._roots().project).branches())` and `prune` runs `asyncio.run(BranchPrune(self._roots().project, dry_run, rebase_live, force).prune())`. Both end with `self._leave(ctx, code)`.
- The options use `Annotated[bool, typer.Option("--dry-run", help=...)]`, as `src/hscaffold/command/lifecycle/uninstall.py` does.
- `BoardCommand.register` builds the group with `no_args_is_help=True`, as `src/hscaffold/command/ticket/ticket.py` does, lets `BranchesCommand` register its two commands in it, then adds it to the application. The later board commands of P6 will be registered there too.
- In `hscaffold.py`, import `BoardCommand`, register it after `TicketCommand`, and name the group in the docstring of `application()`. Change nothing else.

Rules: the section of Harness-Scaffold at the top of AGENT.md (Typer only in `command/`), and the section File shape.

Interface (the tests and the code meet on it): Module hscaffold.command.board.board
class BoardCommand(LifecycleCommand):
    NAME: ClassVar[str] = "board"
    HELP: ClassVar[str] = "Give each branch its verdict, and delete the ones that are done."
    def __init__(self, logger: Optional[Logger] = None) -> None
    branches: BranchesCommand
    def callback(self) -> Callable[..., None]      # the callback of the branches command
    def register(self, app: typer.Typer) -> None   # adds the group board, whose commands BranchesCommand registers

Module hscaffold.command.board.branches
class BranchesCommand(LifecycleCommand):
    NAME: ClassVar[str] = "branches"
    HELP: ClassVar[str] = "Print the verdict of every branch, local and on the host."
    PRUNE_NAME: ClassVar[str] = "prune"
    PRUNE_HELP: ClassVar[str] = "Delete the branches whose verdict allows it, after a backup bundle."
    DRY_RUN_HELP: ClassVar[str] = "Show what would be deleted, write no bundle and delete nothing."
    REBASE_LIVE_HELP: ClassVar[str] = "Rebase the live branches onto the base branch afterwards."
    FORCE_HELP: ClassVar[str] = "Changes no verdict: the main and the development branches are always refused."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]      # the bound method branches
    def register(self, app: typer.Typer) -> None   # adds the commands branches and prune to the group it is given
    def branches(self, ctx: typer.Context) -> None
    def prune(self, ctx: typer.Context, dry_run: bool = False, rebase_live: bool = False, force: bool = False) -> None   # --dry-run, --rebase-live, --force

hscaffold.command.hscaffold.HscaffoldCommand.application() registers BoardCommand()
hscaffold.module.board.branch.exception.SEBranchBackupFailed, with EXIT_CODE ExitCode.FAILURE
The bundles are in &lt;common Git folder>/hscaffold/backups/

### <a id="k23"></a>K23: Document the board module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/module/board/.graphify/graph.svg`
- `src/hscaffold/model/module/board/README.md`
- `src/hscaffold/model/module/board/.graphify/graph.svg`
- `src/hscaffold/README.md`
- `src/hscaffold/model/README.md`
- `src/hscaffold/module/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.

**Brief:**

Update the README of the board module, which says today that nothing is built, and write the README of the new models folder. Use the `readme` skill (`.claude/skills/readme/`) and follow [TKT-29](docs/harness/rules/tkt-29.md). `src/hscaffold/model/module/lifecycle/README.md` is an example of a models README.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).

Read the code first and state only what it does. For `module/board/`:
- the status: the branch verdicts and the prune are built by T6.05, and the rest of P6 is still to come;
- how a verdict is given, in the order of the checks, how the base is chosen, and what happens without a remote, without a development branch and in a shallow clone;
- how the prune works: the bundle first, then the deletions, the restore command, `--dry-run`, `--rebase-live`, and `--force`, which widens nothing;
- the limits: a squashed branch is live, ignored files are not saved, nothing is pushed by a rebase;
- a Mermaid diagram of the classes as they are, the tree, and how to run the tests.

For `model/module/board/`: the two models, the four enums, and the rule between verdict and action.

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Leave the READMEs of `src/hscaffold/module/` and `src/hscaffold/model/`, which are containers.

### <a id="k24"></a>K24: Document the board commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update the README of the command line for the group `board`, built by T6.05, and redraw its graph. Follow [TKT-29](docs/harness/rules/tkt-29.md) and the `readme` skill (`.claude/skills/readme/`). T5.07 changed this README before this ticket: keep what it wrote.

Specifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) and [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).

Read `src/hscaffold/command/board/` and the flows it calls first, then update:
- the status callout: `board` is no longer to come, though only `branches` and `prune` are built, and both names are Proposed;
- the table of what the folder delivers, the Mermaid diagram, the list and the number of the registered commands, and the numbered step of the new group with its options and exit codes: `0`; `1` for a failed backup, a deletion or a rebase that failed, or `--force`; `2` for a `harness.yaml` that cannot be used or a board module switched off;
- the table of classes (`BoardCommand`, `BranchesCommand`), the tree, the usage examples (`board branches`, `board prune --dry-run`, `board prune --rebase-live`) and the related documentation.

Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`, and update the names of its most connected nodes from what that command prints.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: a Git call takes extra environment variables",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/git/command/test_command.py",
      "tests/core/git/command/factory/test_factory.py",
      "tests/core/git/process/test_process.py"
    ],
    "brief": "Add tests to the three existing files, and keep every existing test unchanged and passing. The backup of T6.05 stages a worktree on an index of its own through GIT_INDEX_FILE, so a Git call must accept extra environment variables.\n\nSpecification: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), step 6 and error flow 6b.\n\nCases to cover, with the fixture `sample_repository` of `tests/core/git/conftest.py`:\n- a command given `{\"GIT_INDEX_FILE\": <path>}` writes that index file (`read-tree HEAD`) and leaves the repository's own index as it was;\n- without an environment the command behaves as before, and `environment` is an empty dictionary;\n- GIT_TERMINAL_PROMPT stays `0` even when the given environment sets it to `1`;\n- the factory hands its environment to the command it creates, and copies the dictionary;\n- `GitProcess.call`, `call_bytes` and `probe` pass the environment on.\n\nRules: AGENT.md, sections Tests, Imports and Typing. One Test class per file, coroutines run through `asyncio.run`, no mock, no `Any`, no `|` union.\n\nInterface (the tests and the code meet on it): Module hscaffold.core.git.command.command\nclass GitCommand(AsyncRunnable):\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    environment: Dict[str, str]  # a copy of the argument, {} when None\n    # the process environment is {**os.environ, **environment, \"GIT_TERMINAL_PROMPT\": \"0\"}\n\nModule hscaffold.core.git.command.factory.factory\nclass GitCommandFactory(RunnableFactory[GitCommand]):\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    environment: Dict[str, str]  # a copy of the argument, {} when None\n    def create(self) -> GitCommand\n\nModule hscaffold.core.git.process.process\nclass GitProcess:\n    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str          # raises SEGitError\n    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes  # raises SEGitError\n    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]  # raises SEGitError only when Git cannot run",
    "done_when": "`uv run ruff check tests/core/git` passes, the existing tests of `uv run pytest tests/core/git -n 2` still pass, and the new ones fail only because the `environment` argument does not exist yet.",
    "interface": "Module hscaffold.core.git.command.command\nclass GitCommand(AsyncRunnable):\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    environment: Dict[str, str]  # a copy of the argument, {} when None\n    # the process environment is {**os.environ, **environment, \"GIT_TERMINAL_PROMPT\": \"0\"}\n\nModule hscaffold.core.git.command.factory.factory\nclass GitCommandFactory(RunnableFactory[GitCommand]):\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    environment: Dict[str, str]  # a copy of the argument, {} when None\n    def create(self) -> GitCommand\n\nModule hscaffold.core.git.process.process\nclass GitProcess:\n    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str          # raises SEGitError\n    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes  # raises SEGitError\n    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]  # raises SEGitError only when Git cannot run",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the branch verdict and report models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/branch/test_enums.py",
      "tests/model/module/board/branch/verdict/test_verdict.py",
      "tests/model/module/board/branch/report/test_report.py"
    ],
    "brief": "Write the tests of the models of a branch verdict and of the report that holds them.\n\nSpecifications: [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) (the fields, the four verdicts and their actions) and [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md).\n\nCover:\n- `test_enums.py`: one `TestEnums` class that checks the members and values of the four enums;\n- `TestBranchVerdict` and `TestBranchReport`, each with the six tests AGENT.md asks of a model: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised, each field with its own exception), `test_rejects_unknown_keys` and `test_round_trip`;\n- the action rule: `keep` with `delete` or `rebase`, `merged` with `none`, and `live` with `delete` are refused;\n- `accepts`: `feature/billing` and `feature/été` are accepted; an empty name, a name with a space, with `..`, with one of `~^:?*[\\`, starting with `-` or `/`, ending with `/`, `.` or `.lock`, or holding a character that cannot be printed is not.\n\nLook at `tests/model/module/rule/` for the style. Rules: AGENT.md, sections Tests and Pydantic models.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.board.branch.enums (StrEnum, @unique, sorted by name)\nclass BranchAction: DELETE = \"delete\", NONE = \"none\", REBASE = \"rebase\"\nclass BranchLocation: BOTH = \"both\", LOCAL = \"local\", REMOTE = \"remote\"\nclass BranchReason: ANCESTOR = \"ancestor\", INTEGRATED = \"integrated\", NOT_COMPARABLE = \"not-comparable\", OPEN = \"open\", OWN_COMMITS = \"own-commits\", PROTECTED = \"protected\", SUPERSEDED = \"superseded\"\nclass BranchVerdictKind: ABANDONED = \"abandoned\", KEEP = \"keep\", LIVE = \"live\", MERGED = \"merged\"\n\nModule hscaffold.model.module.board.branch.verdict.verdict\nclass BranchVerdict(BaseModel):  # extra=\"forbid\", frozen=True\n    branch: str\n    location: BranchLocation\n    verdict: BranchVerdictKind\n    reason: BranchReason\n    base: str\n    worktree: Optional[Path] = None\n    ticket: Optional[str] = None   # T<phase>.<nn>\n    action: BranchAction\n    @staticmethod\n    def accepts(name: str) -> bool   # whether a branch name holds only allowed characters\n    # after validation: KEEP needs NONE; MERGED and ABANDONED need DELETE; LIVE needs REBASE or NONE\n\nPackage hscaffold.model.module.board.branch.verdict.exception (file branch_verdict_exceptions.py)\nSEInvalidBranchVerdictException(SEInvalidModelException), and its subclasses SEBranchVerdictActionMismatch, SEBranchVerdictInvalidAction, SEBranchVerdictInvalidBase, SEBranchVerdictInvalidBranch, SEBranchVerdictInvalidLocation, SEBranchVerdictInvalidReason, SEBranchVerdictInvalidTicket, SEBranchVerdictInvalidVerdict, SEBranchVerdictInvalidWorktree\n\nModule hscaffold.model.module.board.branch.report.report\nclass BranchReport(BaseModel):  # extra=\"forbid\", frozen=True\n    base: str                        # the name of the branch judged against, such as develop\n    base_reference: str              # its full reference, such as refs/remotes/origin/develop\n    remote: Optional[str] = None     # the remote whose branches were read, None when none were\n    notes: List[str] = []            # sentences to print before the table\n    verdicts: List[BranchVerdict] = []\n    def doomed(self) -> List[BranchVerdict]   # the verdicts whose action is DELETE, in order\n    def live(self) -> List[BranchVerdict]     # the verdicts whose action is REBASE, in order\n\nPackage hscaffold.model.module.board.branch.report.exception (file branch_report_exceptions.py)\nSEInvalidBranchReportException(SEInvalidModelException), and its subclasses SEBranchReportInvalidBase, SEBranchReportInvalidBaseReference, SEBranchReportInvalidNotes, SEBranchReportInvalidRemote, SEBranchReportInvalidVerdicts",
    "done_when": "`uv run ruff check tests/model/module/board` passes, and `uv run pytest tests/model/module/board -n 2` fails only because `hscaffold.model.module.board` does not exist yet.",
    "interface": "Module hscaffold.model.module.board.branch.enums (StrEnum, @unique, sorted by name)\nclass BranchAction: DELETE = \"delete\", NONE = \"none\", REBASE = \"rebase\"\nclass BranchLocation: BOTH = \"both\", LOCAL = \"local\", REMOTE = \"remote\"\nclass BranchReason: ANCESTOR = \"ancestor\", INTEGRATED = \"integrated\", NOT_COMPARABLE = \"not-comparable\", OPEN = \"open\", OWN_COMMITS = \"own-commits\", PROTECTED = \"protected\", SUPERSEDED = \"superseded\"\nclass BranchVerdictKind: ABANDONED = \"abandoned\", KEEP = \"keep\", LIVE = \"live\", MERGED = \"merged\"\n\nModule hscaffold.model.module.board.branch.verdict.verdict\nclass BranchVerdict(BaseModel):  # extra=\"forbid\", frozen=True\n    branch: str\n    location: BranchLocation\n    verdict: BranchVerdictKind\n    reason: BranchReason\n    base: str\n    worktree: Optional[Path] = None\n    ticket: Optional[str] = None   # T<phase>.<nn>\n    action: BranchAction\n    @staticmethod\n    def accepts(name: str) -> bool   # whether a branch name holds only allowed characters\n    # after validation: KEEP needs NONE; MERGED and ABANDONED need DELETE; LIVE needs REBASE or NONE\n\nPackage hscaffold.model.module.board.branch.verdict.exception (file branch_verdict_exceptions.py)\nSEInvalidBranchVerdictException(SEInvalidModelException), and its subclasses SEBranchVerdictActionMismatch, SEBranchVerdictInvalidAction, SEBranchVerdictInvalidBase, SEBranchVerdictInvalidBranch, SEBranchVerdictInvalidLocation, SEBranchVerdictInvalidReason, SEBranchVerdictInvalidTicket, SEBranchVerdictInvalidVerdict, SEBranchVerdictInvalidWorktree\n\nModule hscaffold.model.module.board.branch.report.report\nclass BranchReport(BaseModel):  # extra=\"forbid\", frozen=True\n    base: str                        # the name of the branch judged against, such as develop\n    base_reference: str              # its full reference, such as refs/remotes/origin/develop\n    remote: Optional[str] = None     # the remote whose branches were read, None when none were\n    notes: List[str] = []            # sentences to print before the table\n    verdicts: List[BranchVerdict] = []\n    def doomed(self) -> List[BranchVerdict]   # the verdicts whose action is DELETE, in order\n    def live(self) -> List[BranchVerdict]     # the verdicts whose action is REBASE, in order\n\nPackage hscaffold.model.module.board.branch.report.exception (file branch_report_exceptions.py)\nSEInvalidBranchReportException(SEInvalidModelException), and its subclasses SEBranchReportInvalidBase, SEBranchReportInvalidBaseReference, SEBranchReportInvalidNotes, SEBranchReportInvalidRemote, SEBranchReportInvalidVerdicts",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the board flow and the error families",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/test_flow.py",
      "tests/module/board/exception/test_board_errors.py",
      "tests/module/board/branch/exception/test_branch_errors.py"
    ],
    "brief": "Write the tests of the flow every board command shares, and of the two error families.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (commands, configuration and error flows) and the [repository layout](docs/specs/03-technical/repository-layout.md).\n\nCover:\n- `harness()` loads a valid `harness.yaml` written in `tmp_path`;\n- a missing, an unparsable and an invalid `harness.yaml` raise `SEBoardConfigRefused`, with the original error as its cause (`__cause__`);\n- `modules.board: false` raises `SEBoardModuleOff`, and a `harness.yaml` with no `board` key is accepted, as the module is on by default;\n- each exception's base and `EXIT_CODE`.\n\n`src/hscaffold/module/ticket/flow.py` and its tests show the same pattern. A minimal valid `harness.yaml` is the `HARNESS_YAML` constant of `tests/command/ticket/conftest.py`: copy its text into your test and do not import it. Rules: AGENT.md, sections Tests and Exceptions.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.flow\nclass BoardFlow:\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    root: Path; console: TerminalConsole\n    def harness(self) -> HarnessConfig   # raises SEBoardConfigRefused, SEBoardModuleOff\n\nPackage hscaffold.module.board.exception (file board_errors.py)\nclass SEBoardError(SEError): EXIT_CODE = ExitCode.FAILURE\nclass SEBoardConfigRefused(SEBoardError): EXIT_CODE = ExitCode.USAGE\nclass SEBoardModuleOff(SEBoardError): EXIT_CODE = ExitCode.USAGE\n\nPackage hscaffold.module.board.branch.exception (file branch_errors.py)\nclass SEBranchError(SEError): EXIT_CODE = ExitCode.FAILURE\nclass SEBranchBackupFailed(SEBranchError): EXIT_CODE = ExitCode.FAILURE       # the bundle cannot be written\nclass SEBranchBaseMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE        # neither the development nor the main branch exists\nclass SEBranchRepositoryMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE  # the folder is in no Git repository\n\nEvery exception takes (cause: str, action: str), as SEException does.",
    "done_when": "`uv run ruff check tests/module/board` passes, and `uv run pytest tests/module/board/test_flow.py tests/module/board/exception tests/module/board/branch/exception` fails only because the modules do not exist yet.",
    "interface": "Module hscaffold.module.board.flow\nclass BoardFlow:\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    root: Path; console: TerminalConsole\n    def harness(self) -> HarnessConfig   # raises SEBoardConfigRefused, SEBoardModuleOff\n\nPackage hscaffold.module.board.exception (file board_errors.py)\nclass SEBoardError(SEError): EXIT_CODE = ExitCode.FAILURE\nclass SEBoardConfigRefused(SEBoardError): EXIT_CODE = ExitCode.USAGE\nclass SEBoardModuleOff(SEBoardError): EXIT_CODE = ExitCode.USAGE\n\nPackage hscaffold.module.board.branch.exception (file branch_errors.py)\nclass SEBranchError(SEError): EXIT_CODE = ExitCode.FAILURE\nclass SEBranchBackupFailed(SEBranchError): EXIT_CODE = ExitCode.FAILURE       # the bundle cannot be written\nclass SEBranchBaseMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE        # neither the development nor the main branch exists\nclass SEBranchRepositoryMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE  # the folder is in no Git repository\n\nEvery exception takes (cause: str, action: str), as SEException does.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the Git reads and writes on branches",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/branch/repository/conftest.py",
      "tests/module/board/branch/repository/test_reading.py",
      "tests/module/board/branch/repository/test_comparison.py",
      "tests/module/board/branch/repository/test_worktree.py",
      "tests/module/board/branch/repository/test_deletion.py"
    ],
    "brief": "Write the tests of `BranchRepository`, the only class that reads and deletes branches through Git. Use real repositories.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 2, 3 and 7, A3, A4, A5 and error flows 2a, 3a), [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) and [platforms](docs/specs/05-non-functional/platforms.md).\n\nBuild each repository on the existing helper `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, whose folder name holds spaces and accents, then run `git branch -M main` and `git branch develop`. Write the fixtures you need in your own `conftest.py`: a local bare remote added as `origin`, and a shallow clone made with `git clone --depth 1` from a `file://` address (`Path.as_uri()`).\n\nCover:\n- `check` on a repository, and on a folder that is none;\n- `remote`: none, `origin`, several;\n- `fetch`: it brings a branch pushed by another clone, also in a single-branch shallow clone; it returns False when the remote folder is gone; it moves no local branch;\n- `heads` and `tracked`, without the remote's `HEAD`;\n- `compared`: False for an orphan branch and for an unknown commit; `ancestor`;\n- `own_subjects`: empty for a cherry-picked commit; the subjects of commits with a change of their own; the subject of a merge commit of the branch;\n- `worktrees` and `in_use`: a linked worktree is listed; the main checkout's branch, the branch of the worktree given as root and a locked worktree's branch are in use and not listed; a detached worktree is in neither;\n- `common_folder` from a linked worktree is the main `.git`;\n- deletions: a local branch, a tracking reference, and a worktree that holds uncommitted files.\n\nOne Test class per file. Rules: AGENT.md, section Tests: coroutines run through `asyncio.run`, no mock, no POSIX-only path.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.repository.repository\nclass BranchRepository:\n    HEADS: ClassVar[str] = \"refs/heads/\"\n    REMOTES: ClassVar[str] = \"refs/remotes/\"\n    PREFERRED_REMOTE: ClassVar[str] = \"origin\"\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    root: Path; git: GitProcess\n    async def check(self) -> None                              # raises SEBranchRepositoryMissing when root is in no repository\n    async def remote(self) -> Optional[str]                    # \"origin\" when listed, else the first name sorted, else None\n    async def fetch(self, remote: str) -> bool                 # fetch --quiet --no-tags <remote> +refs/heads/*:refs/remotes/<remote>/*; False when Git refuses or times out\n    async def shallow(self) -> bool\n    async def heads(self) -> Dict[str, str]                    # local branch name -> full commit\n    async def tracked(self, remote: str) -> Dict[str, str]     # branch name -> full commit of refs/remotes/<remote>/, without HEAD\n    async def resolves(self, reference: str) -> bool           # the reference or hash names a commit that is here\n    async def compared(self, base: str, reference: str) -> bool  # both are here and share a common history\n    async def ancestor(self, reference: str, base: str) -> bool  # reference is reachable from base\n    async def own_subjects(self, base: str, reference: str) -> List[str]  # subjects of the commits git cherry marks with +, then those of the branch's own merge commits\n    async def subjects(self, reference: str) -> List[str]      # every commit subject reachable from the reference\n    async def worktrees(self) -> Dict[str, Path]               # branch -> resolved path of each linked worktree whose branch is not in use\n    async def in_use(self) -> Set[str]                         # branches checked out in the main checkout, in the worktree that holds root, or in a locked worktree\n    async def common_folder(self) -> Path                      # the resolved common Git folder\n    async def delete_local(self, name: str) -> None            # git branch -D; raises SEGitError\n    async def delete_tracked(self, remote: str, name: str) -> None  # does nothing when the reference is already gone; raises SEGitError\n    async def remove_worktree(self, path: Path) -> None        # with its uncommitted files; raises SEGitError or OSError when the folder stays\n\nPackage hscaffold.module.board.branch.exception: SEBranchRepositoryMissing(cause: str, action: str)\nPackage hscaffold.core.git.exception: SEGitError\nModule hscaffold.core.git.process.process: GitProcess()",
    "done_when": "`uv run ruff check tests/module/board/branch/repository` passes, and `uv run pytest tests/module/board/branch/repository -n 2` fails only because `hscaffold.module.board.branch.repository.repository` does not exist yet.",
    "interface": "Module hscaffold.module.board.branch.repository.repository\nclass BranchRepository:\n    HEADS: ClassVar[str] = \"refs/heads/\"\n    REMOTES: ClassVar[str] = \"refs/remotes/\"\n    PREFERRED_REMOTE: ClassVar[str] = \"origin\"\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    root: Path; git: GitProcess\n    async def check(self) -> None                              # raises SEBranchRepositoryMissing when root is in no repository\n    async def remote(self) -> Optional[str]                    # \"origin\" when listed, else the first name sorted, else None\n    async def fetch(self, remote: str) -> bool                 # fetch --quiet --no-tags <remote> +refs/heads/*:refs/remotes/<remote>/*; False when Git refuses or times out\n    async def shallow(self) -> bool\n    async def heads(self) -> Dict[str, str]                    # local branch name -> full commit\n    async def tracked(self, remote: str) -> Dict[str, str]     # branch name -> full commit of refs/remotes/<remote>/, without HEAD\n    async def resolves(self, reference: str) -> bool           # the reference or hash names a commit that is here\n    async def compared(self, base: str, reference: str) -> bool  # both are here and share a common history\n    async def ancestor(self, reference: str, base: str) -> bool  # reference is reachable from base\n    async def own_subjects(self, base: str, reference: str) -> List[str]  # subjects of the commits git cherry marks with +, then those of the branch's own merge commits\n    async def subjects(self, reference: str) -> List[str]      # every commit subject reachable from the reference\n    async def worktrees(self) -> Dict[str, Path]               # branch -> resolved path of each linked worktree whose branch is not in use\n    async def in_use(self) -> Set[str]                         # branches checked out in the main checkout, in the worktree that holds root, or in a locked worktree\n    async def common_folder(self) -> Path                      # the resolved common Git folder\n    async def delete_local(self, name: str) -> None            # git branch -D; raises SEGitError\n    async def delete_tracked(self, remote: str, name: str) -> None  # does nothing when the reference is already gone; raises SEGitError\n    async def remove_worktree(self, path: Path) -> None        # with its uncommitted files; raises SEGitError or OSError when the folder stays\n\nPackage hscaffold.module.board.branch.exception: SEBranchRepositoryMissing(cause: str, action: str)\nPackage hscaffold.core.git.exception: SEGitError\nModule hscaffold.core.git.process.process: GitProcess()",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the judge and the ticket of a branch",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/branch/ticket/test_ticket.py",
      "tests/module/board/branch/judge/conftest.py",
      "tests/module/board/branch/judge/test_keep.py",
      "tests/module/board/branch/judge/test_deletion.py",
      "tests/module/board/branch/judge/test_live.py"
    ],
    "brief": "Write the tests of the verdict itself: one verdict per branch, in a fixed order of checks.\n\nSpecifications: [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) (its table of examples), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (A2, 3a, acceptance criteria 1, 5, 9).\n\nBuild real repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`.\n\nCover:\n- keep, protected: main and develop, and `Develop` too, since the comparison ignores case;\n- keep, open: a branch in use; a branch whose name holds the ID of a ticket that is not done, even when it is an ancestor of the base;\n- merged, ancestor; merged, integrated (a cherry-picked commit);\n- abandoned, superseded: `feature/T1.01` with own commits that all start with the ID of a done ticket; live when one commit does not, and live when the branch name holds no ticket;\n- live, own-commits, with action rebase; live, not-comparable, with action none, for an orphan branch and for a hash that is not here;\n- two references that differ: merged locally and own commits on the host give live; abandoned and merged give abandoned;\n- the ticket, the base and the worktree are in the verdict;\n- the ticket patterns: `feature/T6.05`, `feature/T6.05-verdicts` and `team/T6.05/qa` give `T6.05`; `feature/T6.051`, `feature/xT6.05` and `feature/billing` give None; the subjects `T6.05: Title` and `T6.05 Title` give `T6.05`, and `Revert \"T6.05: Title\"` gives None.\n\nOne Test class per file. Rules: AGENT.md, section Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.ticket.ticket\nclass BranchTicket:\n    NAME_PATTERN: ClassVar[str]      # a ticket ID T<phase>.<nn> anywhere in a branch name, with no letter, digit or dot before it and no digit after it\n    SUBJECT_PATTERN: ClassVar[str]   # a ticket ID at the start of a subject, followed by a colon or a space\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def of_branch(self, name: str) -> Optional[str]\n    def of_subject(self, subject: str) -> Optional[str]\n    def done(self, subjects: List[str]) -> Set[str]   # the IDs the subjects start with\n\nModule hscaffold.module.board.branch.judge.judge\nclass BranchJudge:\n    def __init__(self, repository: BranchRepository, config: GitConfig, base: str, base_reference: str, logger: Optional[Logger] = None) -> None\n    async def judge(self, name: str, references: List[str], location: BranchLocation, done: Set[str], in_use: Set[str], worktree: Optional[Path] = None) -> BranchVerdict\n    # references: the full references or hashes of the branch, the local one first\n    # order: protected (main and development branch, ignoring case), in use, ticket not done, then each reference: not comparable, ancestor, integrated, superseded, own commits\n    # several references: LIVE wins over ABANDONED, which wins over MERGED\n    # actions: KEEP none; MERGED and ABANDONED delete; LIVE rebase, but none when not comparable\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.model.core.config.git.config.GitConfig(host=\"plain\", main_branch=\"main\", development_branch=\"develop\")\nhscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen, with branch: str, location, verdict, reason, base: str, worktree: Optional[Path], ticket: Optional[str], action",
    "done_when": "`uv run ruff check tests/module/board/branch/judge tests/module/board/branch/ticket` passes, and `uv run pytest tests/module/board/branch/judge tests/module/board/branch/ticket -n 2` fails only because the modules do not exist yet.",
    "interface": "Module hscaffold.module.board.branch.ticket.ticket\nclass BranchTicket:\n    NAME_PATTERN: ClassVar[str]      # a ticket ID T<phase>.<nn> anywhere in a branch name, with no letter, digit or dot before it and no digit after it\n    SUBJECT_PATTERN: ClassVar[str]   # a ticket ID at the start of a subject, followed by a colon or a space\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def of_branch(self, name: str) -> Optional[str]\n    def of_subject(self, subject: str) -> Optional[str]\n    def done(self, subjects: List[str]) -> Set[str]   # the IDs the subjects start with\n\nModule hscaffold.module.board.branch.judge.judge\nclass BranchJudge:\n    def __init__(self, repository: BranchRepository, config: GitConfig, base: str, base_reference: str, logger: Optional[Logger] = None) -> None\n    async def judge(self, name: str, references: List[str], location: BranchLocation, done: Set[str], in_use: Set[str], worktree: Optional[Path] = None) -> BranchVerdict\n    # references: the full references or hashes of the branch, the local one first\n    # order: protected (main and development branch, ignoring case), in use, ticket not done, then each reference: not comparable, ancestor, integrated, superseded, own commits\n    # several references: LIVE wins over ABANDONED, which wins over MERGED\n    # actions: KEEP none; MERGED and ABANDONED delete; LIVE rebase, but none when not comparable\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.model.core.config.git.config.GitConfig(host=\"plain\", main_branch=\"main\", development_branch=\"develop\")\nhscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen, with branch: str, location, verdict, reason, base: str, worktree: Optional[Path], ticket: Optional[str], action",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the survey of every branch",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/branch/survey/conftest.py",
      "tests/module/board/branch/survey/test_survey.py",
      "tests/module/board/branch/survey/test_remote.py",
      "tests/module/board/branch/survey/test_base.py",
      "tests/module/board/branch/survey/stand_in_host.py"
    ],
    "brief": "Write the tests of the survey, which lists the local and the host's branches, chooses the base, judges each branch and returns a report.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 2 and 3, A3, A4, A5, A7, 2a), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).\n\nBuild the repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main`, `git branch develop`, and a local bare repository as `origin`. `stand_in_host.py` holds one class, a subclass of the existing `hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter`, whose `list_branches` raises the `SEGitHostError` subclass or returns the `Degradation` it was built with.\n\nCover:\n- the location of a local, a remote and a both branch; the verdicts sorted by branch name, one per name;\n- no remote: local branches only, `remote` is None, no note, and the host is never asked;\n- an unreachable remote (its folder is gone), a host that raises, and a host that degrades: local branches only, `remote` is None and the note NOT_READ;\n- plain Git read with success: the note NO_PULL_REQUEST;\n- a host branch whose commit is not here is live and not comparable;\n- a branch the host already deleted is judged on its local copy, with the location local;\n- the base: origin's develop before the local one; main with the note NO_DEVELOPMENT when there is no develop; `SEBranchBaseMissing` when there is neither;\n- a shallow clone: no error, the note SHALLOW, and a branch that cannot be compared is live;\n- a folder that is no repository raises `SEBranchRepositoryMissing`;\n- no local branch and no file of the checkout changes during a survey.\n\nOne class per file. Rules: AGENT.md, section Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.survey.survey\nclass BranchSurvey:\n    NO_DEVELOPMENT: ClassVar[str] = \"The repository has no branch {development}: the verdicts are given against {main}.\"\n    NOT_READ: ClassVar[str] = \"The branches of the remote {remote} were not read: only the local branches are judged.\"\n    NO_PULL_REQUEST: ClassVar[str] = \"The host has no pull request to consult: the branches are read through Git alone.\"\n    SHALLOW: ClassVar[str] = \"The clone is shallow: a branch that cannot be compared is left as live.\"\n    SKIPPED: ClassVar[str] = \"The branch {branch} was skipped: its name holds characters that are not allowed.\"\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None\n    repository: BranchRepository\n    def adapter(self) -> GitHostAdapter     # the host given, else AdapterLookup().git_host(config), built once and only when asked\n    async def survey(self) -> BranchReport  # raises SEBranchRepositoryMissing, SEBranchBaseMissing\n\nUses:\nhscaffold.model.module.board.branch.report.report.BranchReport, frozen: base: str, base_reference: str, remote: Optional[str], notes: List[str], verdicts: List[BranchVerdict], doomed() and live() -> List[BranchVerdict]\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen: branch, location, verdict, reason, base, worktree, ticket, action\nhscaffold.model.module.board.branch.enums: BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)\nhscaffold.module.board.branch.exception: SEBranchBaseMissing, SEBranchRepositoryMissing\nhscaffold.core.config.file.HarnessConfigFile().load(path) -> HarnessConfig, to build the configuration from a harness.yaml whose git.host is plain\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>), with list_branches() -> Union[List[GitBranch], Degradation]",
    "done_when": "`uv run ruff check tests/module/board/branch/survey` passes, and `uv run pytest tests/module/board/branch/survey -n 2` fails only because `hscaffold.module.board.branch.survey.survey` does not exist yet.",
    "interface": "Module hscaffold.module.board.branch.survey.survey\nclass BranchSurvey:\n    NO_DEVELOPMENT: ClassVar[str] = \"The repository has no branch {development}: the verdicts are given against {main}.\"\n    NOT_READ: ClassVar[str] = \"The branches of the remote {remote} were not read: only the local branches are judged.\"\n    NO_PULL_REQUEST: ClassVar[str] = \"The host has no pull request to consult: the branches are read through Git alone.\"\n    SHALLOW: ClassVar[str] = \"The clone is shallow: a branch that cannot be compared is left as live.\"\n    SKIPPED: ClassVar[str] = \"The branch {branch} was skipped: its name holds characters that are not allowed.\"\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None\n    repository: BranchRepository\n    def adapter(self) -> GitHostAdapter     # the host given, else AdapterLookup().git_host(config), built once and only when asked\n    async def survey(self) -> BranchReport  # raises SEBranchRepositoryMissing, SEBranchBaseMissing\n\nUses:\nhscaffold.model.module.board.branch.report.report.BranchReport, frozen: base: str, base_reference: str, remote: Optional[str], notes: List[str], verdicts: List[BranchVerdict], doomed() and live() -> List[BranchVerdict]\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen: branch, location, verdict, reason, base, worktree, ticket, action\nhscaffold.model.module.board.branch.enums: BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)\nhscaffold.module.board.branch.exception: SEBranchBaseMissing, SEBranchRepositoryMissing\nhscaffold.core.config.file.HarnessConfigFile().load(path) -> HarnessConfig, to build the configuration from a harness.yaml whose git.host is plain\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>), with list_branches() -> Union[List[GitBranch], Degradation]",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the backup bundle",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/branch/backup/conftest.py",
      "tests/module/board/branch/backup/test_bundle.py",
      "tests/module/board/branch/backup/test_worktree.py",
      "tests/module/board/branch/backup/test_failure.py"
    ],
    "brief": "Write the tests of the backup that comes before any deletion.\n\nSpecifications: [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) and [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 6 and 8, 6a, 6b, acceptance criteria 2, 7, 8).\n\nBuild the repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`. Build the verdicts by hand.\n\nCover:\n- the bundle is in `<common Git folder>/hscaffold/backups/`, its name holds no colon, and two bundles written in a row have two names;\n- `git bundle list-heads` shows `refs/heads/<name>` for a local branch, `refs/remotes/origin/<name>` for a remote one, and both for a branch that is in both places;\n- after `git branch -D`, the restore command, split with `shlex` and run in the repository, brings the branch back at the same commit;\n- a worktree with a changed, a deleted and an untracked file: its work is in the bundle under `refs/hscaffold-backup/`, and the status and the index of the worktree are unchanged;\n- a clean worktree adds no such reference;\n- it works with no `user.name` or `user.email` configured;\n- no `refs/hscaffold-backup/` reference and no temporary index is left in the repository, after a success and after a failure;\n- failure: the path `hscaffold/backups` exists as a file, or a verdict names a branch that does not exist: `SEBranchBackupFailed`, no bundle left, every branch still there.\n\nOne Test class per file. Rules: AGENT.md, section Tests; no POSIX-only permission trick, so that the tests pass on Windows.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.backup.backup\nclass BranchBackup:\n    FOLDER: ClassVar[str] = \"hscaffold/backups\"             # below the common Git folder\n    REFERENCES: ClassVar[str] = \"refs/hscaffold-backup/\"     # the reserved namespace of the uncommitted work\n    def __init__(self, repository: BranchRepository, logger: Optional[Logger] = None) -> None\n    def restore_command(self, bundle: Path) -> str   # git fetch \"<bundle, written with />\" \"refs/*:refs/*\"\n    async def write(self, doomed: List[BranchVerdict], remote: Optional[str]) -> Path   # the verified bundle; raises SEBranchBackupFailed\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.module.board.branch.exception.SEBranchBackupFailed\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch=\"feature/x\", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.MERGED, reason=BranchReason.ANCESTOR, base=\"develop\", worktree=None, ticket=None, action=BranchAction.DELETE)\nhscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind",
    "done_when": "`uv run ruff check tests/module/board/branch/backup` passes, and `uv run pytest tests/module/board/branch/backup -n 2` fails only because `hscaffold.module.board.branch.backup.backup` does not exist yet.",
    "interface": "Module hscaffold.module.board.branch.backup.backup\nclass BranchBackup:\n    FOLDER: ClassVar[str] = \"hscaffold/backups\"             # below the common Git folder\n    REFERENCES: ClassVar[str] = \"refs/hscaffold-backup/\"     # the reserved namespace of the uncommitted work\n    def __init__(self, repository: BranchRepository, logger: Optional[Logger] = None) -> None\n    def restore_command(self, bundle: Path) -> str   # git fetch \"<bundle, written with />\" \"refs/*:refs/*\"\n    async def write(self, doomed: List[BranchVerdict], remote: Optional[str]) -> Path   # the verified bundle; raises SEBranchBackupFailed\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.module.board.branch.exception.SEBranchBackupFailed\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch=\"feature/x\", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.MERGED, reason=BranchReason.ANCESTOR, base=\"develop\", worktree=None, ticket=None, action=BranchAction.DELETE)\nhscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the rebase of the live branches",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/branch/rebase/conftest.py",
      "tests/module/board/branch/rebase/test_rebase.py",
      "tests/module/board/branch/rebase/test_conflict.py"
    ],
    "brief": "Write the tests of the rebase of the live branches onto the base.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (step 9), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) (a live branch is the only one rebased) and [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).\n\nBuild the repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`. Build the verdicts by hand. Print through `TerminalConsole()` and read the output with `capsys`.\n\nCover:\n- a live branch behind the base is rebased: the base is its ancestor, its own commit is kept, and the HEAD, the index and the files of the main checkout do not change;\n- a live branch in a clean linked worktree is rebased in that worktree;\n- a branch already on top of the base keeps its commit;\n- a worktree with uncommitted work is skipped, with its files untouched;\n- a verdict whose location is remote is skipped;\n- a verdict whose action is not rebase is ignored, a protected one included;\n- a conflict: the branch keeps its commit, no rebase stays in progress, no temporary worktree is left, the next branch is still rebased, and the answer is False;\n- nothing is pushed: the branch of a bare `origin` keeps its commit.\n\nOne Test class per file. Rules: AGENT.md, section Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.rebase.rebase\nclass BranchRebase:\n    REBASED: ClassVar[str] = \"Rebased {branch} onto {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} is already on top of {base}.\"\n    REMOTE_ONLY: ClassVar[str] = \"Left {branch} as it is: it has no local copy.\"\n    DIRTY: ClassVar[str] = \"Left {branch} as it is: its worktree holds uncommitted work.\"\n    CONFLICT: ClassVar[str] = \"Left {branch} as it is: it does not rebase onto {base} without a conflict.\"\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def rebase(self, verdicts: List[BranchVerdict], base: str, base_reference: str) -> bool   # True when no rebase failed; a skipped branch is no failure\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch=\"feature/x\", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.LIVE, reason=BranchReason.OWN_COMMITS, base=\"develop\", worktree=None, ticket=None, action=BranchAction.REBASE)\nhscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind",
    "done_when": "`uv run ruff check tests/module/board/branch/rebase` passes, and `uv run pytest tests/module/board/branch/rebase -n 2` fails only because `hscaffold.module.board.branch.rebase.rebase` does not exist yet.",
    "interface": "Module hscaffold.module.board.branch.rebase.rebase\nclass BranchRebase:\n    REBASED: ClassVar[str] = \"Rebased {branch} onto {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} is already on top of {base}.\"\n    REMOTE_ONLY: ClassVar[str] = \"Left {branch} as it is: it has no local copy.\"\n    DIRTY: ClassVar[str] = \"Left {branch} as it is: its worktree holds uncommitted work.\"\n    CONFLICT: ClassVar[str] = \"Left {branch} as it is: it does not rebase onto {base} without a conflict.\"\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def rebase(self, verdicts: List[BranchVerdict], base: str, base_reference: str) -> bool   # True when no rebase failed; a skipped branch is no failure\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch=\"feature/x\", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.LIVE, reason=BranchReason.OWN_COMMITS, base=\"develop\", worktree=None, ticket=None, action=BranchAction.REBASE)\nhscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests: the table of verdicts and its flow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/branch/table/test_table.py",
      "tests/module/board/branch/listing/test_listing.py"
    ],
    "brief": "Write the tests of the table of verdicts and of the flow behind `hscaffold board branches`.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 1 to 4, Terminal screens, acceptance criteria 1 and 4) and [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md).\n\nFor the table, build the verdicts by hand and read the plain output with `capsys` (NO_COLOR=1, TERM=dumb, COLUMNS=200 through `monkeypatch.setenv`). For the listing, build a repository on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`, with a `harness.yaml` whose `git.host` is `plain`.\n\nCover:\n- one line per verdict, in the order given, with the exact text of the interface, with and without a worktree and a ticket, and for each action;\n- no verdict prints EMPTY;\n- the listing prints the notes first, then the table, and answers `ExitCode.SUCCESS`;\n- a repository with a protected, an open, a merged and a live branch shows `keep (protected)`, `keep (open)`, `merged (ancestor)` and `live (own-commits)`;\n- a repository without develop says the verdicts are given against main;\n- the listing deletes nothing, writes no bundle, and gives the same output on a second run.\n\nOne Test class per file. Rules: AGENT.md, section Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.table.table\nclass BranchTable:\n    HEADERS: ClassVar[Tuple[str, str]] = (\"Branch\", \"Verdict\")\n    EMPTY: ClassVar[str] = \"There is no branch to judge.\"\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, verdict: BranchVerdict) -> str\n        # \"<verdict> (<reason>), <place>, <what happens>\", then \", worktree <path written with />\" and \", ticket <ID>\" when they are set\n        # place: \"local\", \"on the host\" or \"local and on the host\"\n        # what happens: \"left alone\" for NONE, \"rebased by prune --rebase-live\" for REBASE, \"deleted by prune after a backup\" for DELETE\n        # example: \"merged (ancestor), local, deleted by prune after a backup\"\n    def show(self, verdicts: List[BranchVerdict]) -> None   # through TerminalConsole.table, one row (branch, describe) per verdict\n\nModule hscaffold.module.board.branch.listing.listing\nclass BranchListing(BoardFlow):\n    def __init__(self, root: Path, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    async def branches(self) -> ExitCode   # prints the notes with LineKind.INFORMATION, then the table; ExitCode.SUCCESS\n\nUses:\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.core.exception.enums.ExitCode\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>)\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch, location, verdict, reason, base, worktree=None, ticket=None, action)\nhscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)",
    "done_when": "`uv run ruff check tests/module/board/branch/table tests/module/board/branch/listing` passes, and `uv run pytest tests/module/board/branch/table tests/module/board/branch/listing` fails only because the modules do not exist yet.",
    "interface": "Module hscaffold.module.board.branch.table.table\nclass BranchTable:\n    HEADERS: ClassVar[Tuple[str, str]] = (\"Branch\", \"Verdict\")\n    EMPTY: ClassVar[str] = \"There is no branch to judge.\"\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, verdict: BranchVerdict) -> str\n        # \"<verdict> (<reason>), <place>, <what happens>\", then \", worktree <path written with />\" and \", ticket <ID>\" when they are set\n        # place: \"local\", \"on the host\" or \"local and on the host\"\n        # what happens: \"left alone\" for NONE, \"rebased by prune --rebase-live\" for REBASE, \"deleted by prune after a backup\" for DELETE\n        # example: \"merged (ancestor), local, deleted by prune after a backup\"\n    def show(self, verdicts: List[BranchVerdict]) -> None   # through TerminalConsole.table, one row (branch, describe) per verdict\n\nModule hscaffold.module.board.branch.listing.listing\nclass BranchListing(BoardFlow):\n    def __init__(self, root: Path, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    async def branches(self) -> ExitCode   # prints the notes with LineKind.INFORMATION, then the table; ExitCode.SUCCESS\n\nUses:\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.core.exception.enums.ExitCode\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>)\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch, location, verdict, reason, base, worktree=None, ticket=None, action)\nhscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests: the prune",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/branch/prune/conftest.py",
      "tests/module/board/branch/prune/stand_in_host.py",
      "tests/module/board/branch/prune/test_deletion.py",
      "tests/module/board/branch/prune/test_refusal.py",
      "tests/module/board/branch/prune/test_option.py"
    ],
    "brief": "Write the tests of the prune flow: survey, backup, deletion, restore command, then the optional rebase.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 5 to 9, A1, A5, A7, 6a, 6b, 7a, 7b), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).\n\nBuild the repositories on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main`, `git branch develop`, a bare `origin`, and a `harness.yaml` whose `git.host` is `plain`. `stand_in_host.py` holds one class, a subclass of the existing `hscaffold.extension.adapter.git.plain.plain.PlainGitAdapter`, which refuses to delete the branches it was given (it raises `SEGitHostRefusedError(adapter_id, operation, cause, action)`) and records whether a bundle existed when `_delete_branch` was called.\n\nCover:\n- the merged and the abandoned branches go, locally and on `origin`, with their worktree; the live, open and protected ones stay;\n- the bundle exists before the first deletion;\n- the restore command printed on its own line brings a deleted branch back with its commits;\n- the uncommitted work of a removed worktree is in the bundle;\n- `dry_run`: nothing is deleted, no bundle and no backup folder is written, and the branches that would go are named;\n- a bundle that cannot be written (the path `.git/hscaffold/backups` is a file): `SEBranchBackupFailed`, and every branch and worktree is still there;\n- a host that refuses one branch: that branch is kept locally and on the host with its worktree, the others go, and the answer is FAILURE;\n- `force`: main and develop survive, the refusal is printed, a live and an open branch survive, the merged branches still go, and the answer is FAILURE;\n- `rebase_live` rebases the live branches after the deletions, and with `dry_run` it only names them;\n- nothing to delete: NOTHING is printed, no bundle is written, SUCCESS; a second run right after a prune gives that.\n\nOne class per file. Rules: AGENT.md, section Tests; nothing POSIX-only.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.prune.prune\nclass BranchPrune(BoardFlow):\n    NOTHING: ClassVar[str] = \"There is no branch to delete.\"\n    DRY_RUN: ClassVar[str] = \"Dry run: no bundle is written and no branch is deleted.\"\n    WOULD_DELETE: ClassVar[str] = \"Would delete {branch} ({reason}).\"\n    WOULD_REBASE: ClassVar[str] = \"Would rebase {branch} onto {base}.\"\n    DELETED: ClassVar[str] = \"Deleted {branch}.\"\n    KEPT: ClassVar[str] = \"Kept {branch}: {cause}\"\n    BUNDLE: ClassVar[str] = \"Backup bundle: {path}\"\n    RESTORE: ClassVar[str] = \"Restore the deleted branches with: {command}\"\n    FORCE_REFUSED: ClassVar[str] = \"Refused: {main} and {development} are never rebased, reset, force-pushed or deleted, even with --force.\"\n    def __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    async def prune(self) -> ExitCode\n        # SUCCESS, or FAILURE when a deletion or a rebase failed or when force was given\n        # raises SEBranchBackupFailed (nothing deleted), SEBranchBaseMissing, SEBranchRepositoryMissing, SEBoardConfigRefused, SEBoardModuleOff\n    # BUNDLE and RESTORE are written with console.write, so that they are never wrapped; the other lines with console.line\n    # order for one branch: the host's copy, the worktree, the local branch, the tracking reference; a failure keeps what is left and goes on with the next branch\n\nUses:\nhscaffold.core.exception.enums.ExitCode\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.module.board.branch.exception.SEBranchBackupFailed\nhscaffold.model.extension.adapter.git.exception.SEGitHostRefusedError\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>), with the hook _delete_branch(self, name: str) -> Optional[Degradation]\nThe bundles are in <common Git folder>/hscaffold/backups/, and the uncommitted work under refs/hscaffold-backup/",
    "done_when": "`uv run ruff check tests/module/board/branch/prune` passes, and `uv run pytest tests/module/board/branch/prune -n 2` fails only because `hscaffold.module.board.branch.prune.prune` does not exist yet.",
    "interface": "Module hscaffold.module.board.branch.prune.prune\nclass BranchPrune(BoardFlow):\n    NOTHING: ClassVar[str] = \"There is no branch to delete.\"\n    DRY_RUN: ClassVar[str] = \"Dry run: no bundle is written and no branch is deleted.\"\n    WOULD_DELETE: ClassVar[str] = \"Would delete {branch} ({reason}).\"\n    WOULD_REBASE: ClassVar[str] = \"Would rebase {branch} onto {base}.\"\n    DELETED: ClassVar[str] = \"Deleted {branch}.\"\n    KEPT: ClassVar[str] = \"Kept {branch}: {cause}\"\n    BUNDLE: ClassVar[str] = \"Backup bundle: {path}\"\n    RESTORE: ClassVar[str] = \"Restore the deleted branches with: {command}\"\n    FORCE_REFUSED: ClassVar[str] = \"Refused: {main} and {development} are never rebased, reset, force-pushed or deleted, even with --force.\"\n    def __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    async def prune(self) -> ExitCode\n        # SUCCESS, or FAILURE when a deletion or a rebase failed or when force was given\n        # raises SEBranchBackupFailed (nothing deleted), SEBranchBaseMissing, SEBranchRepositoryMissing, SEBoardConfigRefused, SEBoardModuleOff\n    # BUNDLE and RESTORE are written with console.write, so that they are never wrapped; the other lines with console.line\n    # order for one branch: the host's copy, the worktree, the local branch, the tracking reference; a failure keeps what is left and goes on with the next branch\n\nUses:\nhscaffold.core.exception.enums.ExitCode\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.module.board.branch.exception.SEBranchBackupFailed\nhscaffold.model.extension.adapter.git.exception.SEGitHostRefusedError\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>), with the hook _delete_branch(self, name: str) -> Optional[Degradation]\nThe bundles are in <common Git folder>/hscaffold/backups/, and the uncommitted work under refs/hscaffold-backup/",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests: the commands board branches and board prune",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/board/conftest.py",
      "tests/command/board/test_board.py",
      "tests/command/board/test_branches.py",
      "tests/command/board/test_prune.py",
      "tests/command/test_hscaffold.py"
    ],
    "brief": "Write the tests of the two commands from end to end, one per acceptance criterion of `docs/tickets/T6.05/TICKET.md`, and add one test to `tests/command/test_hscaffold.py` that the `board` group is registered with its help and listed, as the test of the ticket group does. Keep its other tests unchanged.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [platforms](docs/specs/05-non-functional/platforms.md).\n\n`conftest.py` builds a repository on `tests.core.git.sample_repository.SampleRepository().create(tmp_path)`, then `git branch -M main` and `git branch develop`, with an open branch (`feature/T9.01`), a merged one and a live one, a `harness.yaml` whose `git.host` is `plain` (copy the `HARNESS_YAML` text of `tests/command/ticket/conftest.py` and change the host), and `monkeypatch.chdir`. Invoke with `CliRunner` and the environment NO_COLOR=1, TERM=dumb, COLUMNS=200, as that conftest does.\n\nCover:\n1. `board branches`: each of the four kinds of branch has its verdict, exit 0;\n2. `board prune`: the bundle exists and the printed command restores the deleted branch;\n3. `board prune --force`: main and develop survive;\n4. no develop: both commands work and say main is the base;\n5. a shallow clone: no error, and a branch that cannot be compared is live;\n6. a bundle that cannot be written: nothing is deleted, and `SEBranchBackupFailed` is raised, whose exit code is not 0;\n7. `--dry-run`: nothing is deleted and no bundle is written;\n8. the output holds no `\\\\` path separator and lists the branches in the same order on a second run.\nAlso: the group's help lists `branches` and `prune`, and the options `--dry-run`, `--rebase-live` and `--force` are in the help of `prune`.\n\nOne Test class per file. Rules: AGENT.md, section Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.board.board\nclass BoardCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"board\"\n    HELP: ClassVar[str] = \"Give each branch its verdict, and delete the ones that are done.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    branches: BranchesCommand\n    def callback(self) -> Callable[..., None]      # the callback of the branches command\n    def register(self, app: typer.Typer) -> None   # adds the group board, whose commands BranchesCommand registers\n\nModule hscaffold.command.board.branches\nclass BranchesCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"branches\"\n    HELP: ClassVar[str] = \"Print the verdict of every branch, local and on the host.\"\n    PRUNE_NAME: ClassVar[str] = \"prune\"\n    PRUNE_HELP: ClassVar[str] = \"Delete the branches whose verdict allows it, after a backup bundle.\"\n    DRY_RUN_HELP: ClassVar[str] = \"Show what would be deleted, write no bundle and delete nothing.\"\n    REBASE_LIVE_HELP: ClassVar[str] = \"Rebase the live branches onto the base branch afterwards.\"\n    FORCE_HELP: ClassVar[str] = \"Changes no verdict: the main and the development branches are always refused.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]      # the bound method branches\n    def register(self, app: typer.Typer) -> None   # adds the commands branches and prune to the group it is given\n    def branches(self, ctx: typer.Context) -> None\n    def prune(self, ctx: typer.Context, dry_run: bool = False, rebase_live: bool = False, force: bool = False) -> None   # --dry-run, --rebase-live, --force\n\nhscaffold.command.hscaffold.HscaffoldCommand.application() registers BoardCommand()\nhscaffold.module.board.branch.exception.SEBranchBackupFailed, with EXIT_CODE ExitCode.FAILURE\nThe bundles are in <common Git folder>/hscaffold/backups/",
    "done_when": "`uv run ruff check tests/command/board tests/command/test_hscaffold.py` passes, the existing tests of `tests/command/test_hscaffold.py` still pass, and the new tests fail only because the board commands do not exist yet.",
    "interface": "Module hscaffold.command.board.board\nclass BoardCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"board\"\n    HELP: ClassVar[str] = \"Give each branch its verdict, and delete the ones that are done.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    branches: BranchesCommand\n    def callback(self) -> Callable[..., None]      # the callback of the branches command\n    def register(self, app: typer.Typer) -> None   # adds the group board, whose commands BranchesCommand registers\n\nModule hscaffold.command.board.branches\nclass BranchesCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"branches\"\n    HELP: ClassVar[str] = \"Print the verdict of every branch, local and on the host.\"\n    PRUNE_NAME: ClassVar[str] = \"prune\"\n    PRUNE_HELP: ClassVar[str] = \"Delete the branches whose verdict allows it, after a backup bundle.\"\n    DRY_RUN_HELP: ClassVar[str] = \"Show what would be deleted, write no bundle and delete nothing.\"\n    REBASE_LIVE_HELP: ClassVar[str] = \"Rebase the live branches onto the base branch afterwards.\"\n    FORCE_HELP: ClassVar[str] = \"Changes no verdict: the main and the development branches are always refused.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]      # the bound method branches\n    def register(self, app: typer.Typer) -> None   # adds the commands branches and prune to the group it is given\n    def branches(self, ctx: typer.Context) -> None\n    def prune(self, ctx: typer.Context, dry_run: bool = False, rebase_live: bool = False, force: bool = False) -> None   # --dry-run, --rebase-live, --force\n\nhscaffold.command.hscaffold.HscaffoldCommand.application() registers BoardCommand()\nhscaffold.module.board.branch.exception.SEBranchBackupFailed, with EXIT_CODE ExitCode.FAILURE\nThe bundles are in <common Git folder>/hscaffold/backups/",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Give a Git call extra environment variables",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/core/git/command/command.py",
      "src/hscaffold/core/git/command/factory/factory.py",
      "src/hscaffold/core/git/process/process.py"
    ],
    "brief": "Add an optional `environment` to `GitCommand`, `GitCommandFactory` and the three public methods of `GitProcess`, as the interface pins it, and change nothing else: every existing caller passes four positional arguments and must keep working. The backup of T6.05 needs it to stage a worktree on an index of its own through GIT_INDEX_FILE.\n\nSpecification: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), step 6 and error flow 6b.\n\n- The given variables win over those of the process, but GIT_TERMINAL_PROMPT stays `0`.\n- Copy the dictionary, so that a later change by the caller has no effect.\n- Never log a value of the environment, only the number of variables.\n- Update the docstrings (`Attributes:`, `Args:`).\n\nRules: AGENT.md, sections Docstrings, Logging and Typing.\n\nInterface (the tests and the code meet on it): Module hscaffold.core.git.command.command\nclass GitCommand(AsyncRunnable):\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    environment: Dict[str, str]  # a copy of the argument, {} when None\n    # the process environment is {**os.environ, **environment, \"GIT_TERMINAL_PROMPT\": \"0\"}\n\nModule hscaffold.core.git.command.factory.factory\nclass GitCommandFactory(RunnableFactory[GitCommand]):\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    environment: Dict[str, str]  # a copy of the argument, {} when None\n    def create(self) -> GitCommand\n\nModule hscaffold.core.git.process.process\nclass GitProcess:\n    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str          # raises SEGitError\n    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes  # raises SEGitError\n    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]  # raises SEGitError only when Git cannot run",
    "done_when": "`uv run pytest tests/core/git tests/engine/orchestrator/worktree tests/extension/adapter/git -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.core.git.command.command\nclass GitCommand(AsyncRunnable):\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    environment: Dict[str, str]  # a copy of the argument, {} when None\n    # the process environment is {**os.environ, **environment, \"GIT_TERMINAL_PROMPT\": \"0\"}\n\nModule hscaffold.core.git.command.factory.factory\nclass GitCommandFactory(RunnableFactory[GitCommand]):\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    environment: Dict[str, str]  # a copy of the argument, {} when None\n    def create(self) -> GitCommand\n\nModule hscaffold.core.git.process.process\nclass GitProcess:\n    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str          # raises SEGitError\n    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes  # raises SEGitError\n    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]  # raises SEGitError only when Git cannot run",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Write the branch verdict and report models",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/board/__init__.py",
      "src/hscaffold/model/module/board/branch/__init__.py",
      "src/hscaffold/model/module/board/branch/enums.py",
      "src/hscaffold/model/module/board/branch/verdict/__init__.py",
      "src/hscaffold/model/module/board/branch/verdict/verdict.py",
      "src/hscaffold/model/module/board/branch/verdict/exception/__init__.py",
      "src/hscaffold/model/module/board/branch/verdict/exception/branch_verdict_exceptions.py",
      "src/hscaffold/model/module/board/branch/report/__init__.py",
      "src/hscaffold/model/module/board/branch/report/report.py",
      "src/hscaffold/model/module/board/branch/report/exception/__init__.py",
      "src/hscaffold/model/module/board/branch/report/exception/branch_report_exceptions.py"
    ],
    "brief": "Write the models the interface pins, in the style of `src/hscaffold/model/module/rule/`.\n\nSpecifications: [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) (fields, verdicts, actions) and [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md). `not-comparable` is the reason of a live branch that cannot be compared, which E-F6-02 asks for under Format and validation.\n\n- Every field has a `Field(description=...)` and a `@field_validator(mode=\"before\")` that raises its own exception. `None` becomes the default where there is one. Strip strings and refuse empty ones.\n- The rule between verdict and action is a `@model_validator(mode=\"after\")` that raises `SEBranchVerdictActionMismatch`. It is the safety that no kept or live branch is ever given the action delete.\n- `accepts` refuses what `GitConfig` refuses in a branch name: whitespace, `..`, and its constants FORBIDDEN_CHARACTERS, FORBIDDEN_STARTS and FORBIDDEN_ENDS, which you import from `hscaffold.model.core.config.git.config`. It also refuses a character that cannot be printed (`str.isprintable`). The validator of `branch` uses it.\n- Models never log and import only `hscaffold.model` and `hscaffold.core.exception`. No `@classmethod`: a static method sits under the public banner.\n- `exception/__init__.py` re-exports every exception in a sorted `__all__`, the other `__init__.py` files are empty.\n\nRules: AGENT.md, sections Pydantic models, Exceptions, Data and enums.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.board.branch.enums (StrEnum, @unique, sorted by name)\nclass BranchAction: DELETE = \"delete\", NONE = \"none\", REBASE = \"rebase\"\nclass BranchLocation: BOTH = \"both\", LOCAL = \"local\", REMOTE = \"remote\"\nclass BranchReason: ANCESTOR = \"ancestor\", INTEGRATED = \"integrated\", NOT_COMPARABLE = \"not-comparable\", OPEN = \"open\", OWN_COMMITS = \"own-commits\", PROTECTED = \"protected\", SUPERSEDED = \"superseded\"\nclass BranchVerdictKind: ABANDONED = \"abandoned\", KEEP = \"keep\", LIVE = \"live\", MERGED = \"merged\"\n\nModule hscaffold.model.module.board.branch.verdict.verdict\nclass BranchVerdict(BaseModel):  # extra=\"forbid\", frozen=True\n    branch: str\n    location: BranchLocation\n    verdict: BranchVerdictKind\n    reason: BranchReason\n    base: str\n    worktree: Optional[Path] = None\n    ticket: Optional[str] = None   # T<phase>.<nn>\n    action: BranchAction\n    @staticmethod\n    def accepts(name: str) -> bool   # whether a branch name holds only allowed characters\n    # after validation: KEEP needs NONE; MERGED and ABANDONED need DELETE; LIVE needs REBASE or NONE\n\nPackage hscaffold.model.module.board.branch.verdict.exception (file branch_verdict_exceptions.py)\nSEInvalidBranchVerdictException(SEInvalidModelException), and its subclasses SEBranchVerdictActionMismatch, SEBranchVerdictInvalidAction, SEBranchVerdictInvalidBase, SEBranchVerdictInvalidBranch, SEBranchVerdictInvalidLocation, SEBranchVerdictInvalidReason, SEBranchVerdictInvalidTicket, SEBranchVerdictInvalidVerdict, SEBranchVerdictInvalidWorktree\n\nModule hscaffold.model.module.board.branch.report.report\nclass BranchReport(BaseModel):  # extra=\"forbid\", frozen=True\n    base: str                        # the name of the branch judged against, such as develop\n    base_reference: str              # its full reference, such as refs/remotes/origin/develop\n    remote: Optional[str] = None     # the remote whose branches were read, None when none were\n    notes: List[str] = []            # sentences to print before the table\n    verdicts: List[BranchVerdict] = []\n    def doomed(self) -> List[BranchVerdict]   # the verdicts whose action is DELETE, in order\n    def live(self) -> List[BranchVerdict]     # the verdicts whose action is REBASE, in order\n\nPackage hscaffold.model.module.board.branch.report.exception (file branch_report_exceptions.py)\nSEInvalidBranchReportException(SEInvalidModelException), and its subclasses SEBranchReportInvalidBase, SEBranchReportInvalidBaseReference, SEBranchReportInvalidNotes, SEBranchReportInvalidRemote, SEBranchReportInvalidVerdicts",
    "done_when": "`uv run pytest tests/model/module/board -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.model.module.board.branch.enums (StrEnum, @unique, sorted by name)\nclass BranchAction: DELETE = \"delete\", NONE = \"none\", REBASE = \"rebase\"\nclass BranchLocation: BOTH = \"both\", LOCAL = \"local\", REMOTE = \"remote\"\nclass BranchReason: ANCESTOR = \"ancestor\", INTEGRATED = \"integrated\", NOT_COMPARABLE = \"not-comparable\", OPEN = \"open\", OWN_COMMITS = \"own-commits\", PROTECTED = \"protected\", SUPERSEDED = \"superseded\"\nclass BranchVerdictKind: ABANDONED = \"abandoned\", KEEP = \"keep\", LIVE = \"live\", MERGED = \"merged\"\n\nModule hscaffold.model.module.board.branch.verdict.verdict\nclass BranchVerdict(BaseModel):  # extra=\"forbid\", frozen=True\n    branch: str\n    location: BranchLocation\n    verdict: BranchVerdictKind\n    reason: BranchReason\n    base: str\n    worktree: Optional[Path] = None\n    ticket: Optional[str] = None   # T<phase>.<nn>\n    action: BranchAction\n    @staticmethod\n    def accepts(name: str) -> bool   # whether a branch name holds only allowed characters\n    # after validation: KEEP needs NONE; MERGED and ABANDONED need DELETE; LIVE needs REBASE or NONE\n\nPackage hscaffold.model.module.board.branch.verdict.exception (file branch_verdict_exceptions.py)\nSEInvalidBranchVerdictException(SEInvalidModelException), and its subclasses SEBranchVerdictActionMismatch, SEBranchVerdictInvalidAction, SEBranchVerdictInvalidBase, SEBranchVerdictInvalidBranch, SEBranchVerdictInvalidLocation, SEBranchVerdictInvalidReason, SEBranchVerdictInvalidTicket, SEBranchVerdictInvalidVerdict, SEBranchVerdictInvalidWorktree\n\nModule hscaffold.model.module.board.branch.report.report\nclass BranchReport(BaseModel):  # extra=\"forbid\", frozen=True\n    base: str                        # the name of the branch judged against, such as develop\n    base_reference: str              # its full reference, such as refs/remotes/origin/develop\n    remote: Optional[str] = None     # the remote whose branches were read, None when none were\n    notes: List[str] = []            # sentences to print before the table\n    verdicts: List[BranchVerdict] = []\n    def doomed(self) -> List[BranchVerdict]   # the verdicts whose action is DELETE, in order\n    def live(self) -> List[BranchVerdict]     # the verdicts whose action is REBASE, in order\n\nPackage hscaffold.model.module.board.branch.report.exception (file branch_report_exceptions.py)\nSEInvalidBranchReportException(SEInvalidModelException), and its subclasses SEBranchReportInvalidBase, SEBranchReportInvalidBaseReference, SEBranchReportInvalidNotes, SEBranchReportInvalidRemote, SEBranchReportInvalidVerdicts",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Write the board flow and the error families",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/board/flow.py",
      "src/hscaffold/module/board/exception/__init__.py",
      "src/hscaffold/module/board/exception/board_errors.py",
      "src/hscaffold/module/board/branch/__init__.py",
      "src/hscaffold/module/board/branch/exception/__init__.py",
      "src/hscaffold/module/board/branch/exception/branch_errors.py"
    ],
    "brief": "Write what every board command shares, on the pattern of `src/hscaffold/module/ticket/flow.py` and `src/hscaffold/module/ticket/exception/`.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (Commands and configuration, Error flows) and the [repository layout](docs/specs/03-technical/repository-layout.md), which puts the board code in `src/hscaffold/module/board/`.\n\n- `harness()` loads `<root>/harness.yaml` with `HarnessConfigFile().load(path)`, turns `SEHarnessFileError` and `SEInvalidHarnessConfigException` into `SEBoardConfigRefused` (`raise ... from error`, with the cause and the action of the error), and raises `SEBoardModuleOff` when `config.modules.board` is false.\n- Log at ERROR just before each raise, and never the content of the file.\n- The grouped exception files have the base class first, then the others sorted by name. Each `exception/__init__.py` re-exports them in a sorted `__all__`. `branch/__init__.py` is empty.\n- `src/hscaffold/module/board/__init__.py` exists already: leave it.\n\nRules: AGENT.md, sections Exceptions, Messages and Logging.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.flow\nclass BoardFlow:\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    root: Path; console: TerminalConsole\n    def harness(self) -> HarnessConfig   # raises SEBoardConfigRefused, SEBoardModuleOff\n\nPackage hscaffold.module.board.exception (file board_errors.py)\nclass SEBoardError(SEError): EXIT_CODE = ExitCode.FAILURE\nclass SEBoardConfigRefused(SEBoardError): EXIT_CODE = ExitCode.USAGE\nclass SEBoardModuleOff(SEBoardError): EXIT_CODE = ExitCode.USAGE\n\nPackage hscaffold.module.board.branch.exception (file branch_errors.py)\nclass SEBranchError(SEError): EXIT_CODE = ExitCode.FAILURE\nclass SEBranchBackupFailed(SEBranchError): EXIT_CODE = ExitCode.FAILURE       # the bundle cannot be written\nclass SEBranchBaseMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE        # neither the development nor the main branch exists\nclass SEBranchRepositoryMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE  # the folder is in no Git repository\n\nEvery exception takes (cause: str, action: str), as SEException does.",
    "done_when": "`uv run pytest tests/module/board/test_flow.py tests/module/board/exception tests/module/board/branch/exception`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.board.flow\nclass BoardFlow:\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    root: Path; console: TerminalConsole\n    def harness(self) -> HarnessConfig   # raises SEBoardConfigRefused, SEBoardModuleOff\n\nPackage hscaffold.module.board.exception (file board_errors.py)\nclass SEBoardError(SEError): EXIT_CODE = ExitCode.FAILURE\nclass SEBoardConfigRefused(SEBoardError): EXIT_CODE = ExitCode.USAGE\nclass SEBoardModuleOff(SEBoardError): EXIT_CODE = ExitCode.USAGE\n\nPackage hscaffold.module.board.branch.exception (file branch_errors.py)\nclass SEBranchError(SEError): EXIT_CODE = ExitCode.FAILURE\nclass SEBranchBackupFailed(SEBranchError): EXIT_CODE = ExitCode.FAILURE       # the bundle cannot be written\nclass SEBranchBaseMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE        # neither the development nor the main branch exists\nclass SEBranchRepositoryMissing(SEBranchError): EXIT_CODE = ExitCode.FAILURE  # the folder is in no Git repository\n\nEvery exception takes (cause: str, action: str), as SEException does.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Read and delete branches through Git",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/board/branch/repository/__init__.py",
      "src/hscaffold/module/board/branch/repository/repository.py"
    ],
    "brief": "Write `BranchRepository`, the one class that reads, compares and deletes branches through Git.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 2, 3 and 7, A3, A4, A5, 2a, 3a), [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) and [platforms](docs/specs/05-non-functional/platforms.md).\n\n- Every call goes through `GitProcess` of `hscaffold.core.git.process.process` (`call` raises on a non-zero exit, `probe` gives the exit code), with each argument as one list item. Put `--` before names where Git allows it.\n- `fetch` gives the explicit refspec of the interface, because a shallow clone tracks one branch only. It writes only `refs/remotes/<remote>/`. A failure is logged at WARNING and answers False.\n- Read the references with `for-each-ref` and a tab-separated format, the worktrees with `worktree list --porcelain -z`. The first worktree listed is the main checkout. Compare paths once resolved.\n- `compared` is `git merge-base` after both names resolve. `ancestor` is `git merge-base --is-ancestor`.\n- `own_subjects` reads `git cherry -v <base> <reference>` (the lines that start with `+`), then `git log --merges --format=%s <base>..<reference>`, because `git cherry` leaves merge commits out and their resolution would otherwise be lost.\n- `remove_worktree` runs `git worktree remove --force`, removes a folder that stays with `FileTree` of `hscaffold.core.file.tree.tree`, then runs `git worktree prune`, as `WorktreeFolder._discard` does in `src/hscaffold/engine/orchestrator/worktree/worktree.py`.\n- Nothing here judges a branch. Say in the `Notes:` that the callers never give a long-lived branch to a deletion.\n\nRules: AGENT.md; the sync methods before the async ones; a log in every method of several statements.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.repository.repository\nclass BranchRepository:\n    HEADS: ClassVar[str] = \"refs/heads/\"\n    REMOTES: ClassVar[str] = \"refs/remotes/\"\n    PREFERRED_REMOTE: ClassVar[str] = \"origin\"\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    root: Path; git: GitProcess\n    async def check(self) -> None                              # raises SEBranchRepositoryMissing when root is in no repository\n    async def remote(self) -> Optional[str]                    # \"origin\" when listed, else the first name sorted, else None\n    async def fetch(self, remote: str) -> bool                 # fetch --quiet --no-tags <remote> +refs/heads/*:refs/remotes/<remote>/*; False when Git refuses or times out\n    async def shallow(self) -> bool\n    async def heads(self) -> Dict[str, str]                    # local branch name -> full commit\n    async def tracked(self, remote: str) -> Dict[str, str]     # branch name -> full commit of refs/remotes/<remote>/, without HEAD\n    async def resolves(self, reference: str) -> bool           # the reference or hash names a commit that is here\n    async def compared(self, base: str, reference: str) -> bool  # both are here and share a common history\n    async def ancestor(self, reference: str, base: str) -> bool  # reference is reachable from base\n    async def own_subjects(self, base: str, reference: str) -> List[str]  # subjects of the commits git cherry marks with +, then those of the branch's own merge commits\n    async def subjects(self, reference: str) -> List[str]      # every commit subject reachable from the reference\n    async def worktrees(self) -> Dict[str, Path]               # branch -> resolved path of each linked worktree whose branch is not in use\n    async def in_use(self) -> Set[str]                         # branches checked out in the main checkout, in the worktree that holds root, or in a locked worktree\n    async def common_folder(self) -> Path                      # the resolved common Git folder\n    async def delete_local(self, name: str) -> None            # git branch -D; raises SEGitError\n    async def delete_tracked(self, remote: str, name: str) -> None  # does nothing when the reference is already gone; raises SEGitError\n    async def remove_worktree(self, path: Path) -> None        # with its uncommitted files; raises SEGitError or OSError when the folder stays\n\nPackage hscaffold.module.board.branch.exception: SEBranchRepositoryMissing(cause: str, action: str)\nPackage hscaffold.core.git.exception: SEGitError\nModule hscaffold.core.git.process.process: GitProcess()",
    "done_when": "`uv run pytest tests/module/board/branch/repository -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.board.branch.repository.repository\nclass BranchRepository:\n    HEADS: ClassVar[str] = \"refs/heads/\"\n    REMOTES: ClassVar[str] = \"refs/remotes/\"\n    PREFERRED_REMOTE: ClassVar[str] = \"origin\"\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    root: Path; git: GitProcess\n    async def check(self) -> None                              # raises SEBranchRepositoryMissing when root is in no repository\n    async def remote(self) -> Optional[str]                    # \"origin\" when listed, else the first name sorted, else None\n    async def fetch(self, remote: str) -> bool                 # fetch --quiet --no-tags <remote> +refs/heads/*:refs/remotes/<remote>/*; False when Git refuses or times out\n    async def shallow(self) -> bool\n    async def heads(self) -> Dict[str, str]                    # local branch name -> full commit\n    async def tracked(self, remote: str) -> Dict[str, str]     # branch name -> full commit of refs/remotes/<remote>/, without HEAD\n    async def resolves(self, reference: str) -> bool           # the reference or hash names a commit that is here\n    async def compared(self, base: str, reference: str) -> bool  # both are here and share a common history\n    async def ancestor(self, reference: str, base: str) -> bool  # reference is reachable from base\n    async def own_subjects(self, base: str, reference: str) -> List[str]  # subjects of the commits git cherry marks with +, then those of the branch's own merge commits\n    async def subjects(self, reference: str) -> List[str]      # every commit subject reachable from the reference\n    async def worktrees(self) -> Dict[str, Path]               # branch -> resolved path of each linked worktree whose branch is not in use\n    async def in_use(self) -> Set[str]                         # branches checked out in the main checkout, in the worktree that holds root, or in a locked worktree\n    async def common_folder(self) -> Path                      # the resolved common Git folder\n    async def delete_local(self, name: str) -> None            # git branch -D; raises SEGitError\n    async def delete_tracked(self, remote: str, name: str) -> None  # does nothing when the reference is already gone; raises SEGitError\n    async def remove_worktree(self, path: Path) -> None        # with its uncommitted files; raises SEGitError or OSError when the folder stays\n\nPackage hscaffold.module.board.branch.exception: SEBranchRepositoryMissing(cause: str, action: str)\nPackage hscaffold.core.git.exception: SEGitError\nModule hscaffold.core.git.process.process: GitProcess()",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Judge one branch",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K13",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/board/branch/ticket/__init__.py",
      "src/hscaffold/module/board/branch/ticket/ticket.py",
      "src/hscaffold/module/board/branch/judge/__init__.py",
      "src/hscaffold/module/board/branch/judge/judge.py"
    ],
    "brief": "Write the verdict of one branch and the reading of its ticket.\n\nSpecifications: [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (step 3, A2, 3a).\n\nThe order of the checks is the safety of the command, so keep it:\n1. the main or the development branch, compared with `casefold()` so that Windows, macOS and Linux agree: keep, protected, none;\n2. a name in `in_use`: keep, open, none;\n3. a branch name that holds a ticket ID missing from `done`: keep, open, none;\n4. then each reference, against `base_reference`: not comparable gives live, not-comparable, none; an ancestor gives merged, ancestor, delete; no own subject gives merged, integrated, delete; a branch of a done ticket whose own subjects all start with the ID of a done ticket gives abandoned, superseded, delete; anything else gives live, own-commits, rebase;\n5. with several references, the verdict that keeps the most wins: live, then abandoned, then merged. Between two live ones, not-comparable wins, so that nothing is rebased blindly.\n\nAn ancestor must never come before the ticket check: a new branch of an open ticket has no commit yet.\n\nRules: AGENT.md; patterns are `ClassVar` strings; log the verdict and its reason at DEBUG.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.ticket.ticket\nclass BranchTicket:\n    NAME_PATTERN: ClassVar[str]      # a ticket ID T<phase>.<nn> anywhere in a branch name, with no letter, digit or dot before it and no digit after it\n    SUBJECT_PATTERN: ClassVar[str]   # a ticket ID at the start of a subject, followed by a colon or a space\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def of_branch(self, name: str) -> Optional[str]\n    def of_subject(self, subject: str) -> Optional[str]\n    def done(self, subjects: List[str]) -> Set[str]   # the IDs the subjects start with\n\nModule hscaffold.module.board.branch.judge.judge\nclass BranchJudge:\n    def __init__(self, repository: BranchRepository, config: GitConfig, base: str, base_reference: str, logger: Optional[Logger] = None) -> None\n    async def judge(self, name: str, references: List[str], location: BranchLocation, done: Set[str], in_use: Set[str], worktree: Optional[Path] = None) -> BranchVerdict\n    # references: the full references or hashes of the branch, the local one first\n    # order: protected (main and development branch, ignoring case), in use, ticket not done, then each reference: not comparable, ancestor, integrated, superseded, own commits\n    # several references: LIVE wins over ABANDONED, which wins over MERGED\n    # actions: KEEP none; MERGED and ABANDONED delete; LIVE rebase, but none when not comparable\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.model.core.config.git.config.GitConfig(host=\"plain\", main_branch=\"main\", development_branch=\"develop\")\nhscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen, with branch: str, location, verdict, reason, base: str, worktree: Optional[Path], ticket: Optional[str], action",
    "done_when": "`uv run pytest tests/module/board/branch/judge tests/module/board/branch/ticket -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.board.branch.ticket.ticket\nclass BranchTicket:\n    NAME_PATTERN: ClassVar[str]      # a ticket ID T<phase>.<nn> anywhere in a branch name, with no letter, digit or dot before it and no digit after it\n    SUBJECT_PATTERN: ClassVar[str]   # a ticket ID at the start of a subject, followed by a colon or a space\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def of_branch(self, name: str) -> Optional[str]\n    def of_subject(self, subject: str) -> Optional[str]\n    def done(self, subjects: List[str]) -> Set[str]   # the IDs the subjects start with\n\nModule hscaffold.module.board.branch.judge.judge\nclass BranchJudge:\n    def __init__(self, repository: BranchRepository, config: GitConfig, base: str, base_reference: str, logger: Optional[Logger] = None) -> None\n    async def judge(self, name: str, references: List[str], location: BranchLocation, done: Set[str], in_use: Set[str], worktree: Optional[Path] = None) -> BranchVerdict\n    # references: the full references or hashes of the branch, the local one first\n    # order: protected (main and development branch, ignoring case), in use, ticket not done, then each reference: not comparable, ancestor, integrated, superseded, own commits\n    # several references: LIVE wins over ABANDONED, which wins over MERGED\n    # actions: KEEP none; MERGED and ABANDONED delete; LIVE rebase, but none when not comparable\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.model.core.config.git.config.GitConfig(host=\"plain\", main_branch=\"main\", development_branch=\"develop\")\nhscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen, with branch: str, location, verdict, reason, base: str, worktree: Optional[Path], ticket: Optional[str], action",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "Write the backup bundle",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/board/branch/backup/__init__.py",
      "src/hscaffold/module/board/branch/backup/backup.py"
    ],
    "brief": "Write the bundle that holds every branch about to be deleted and the uncommitted work of every worktree about to be removed.\n\nSpecifications: [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) and [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 6 and 8, 6a, 6b, Files written).\n\n- The folder is `hscaffold/backups` below `repository.common_folder()`, never a temporary folder of the system. The name is `branches-<UTC stamp>.bundle`, with microseconds and no colon, so that Windows accepts it.\n- The references: `refs/heads/<name>` for a local copy, `refs/remotes/<remote>/<name>` for a remote one.\n- A worktree with uncommitted work (`git status --porcelain`) is saved as a commit on an index of its own: set GIT_INDEX_FILE to a file of the backup folder through the `environment` argument of `GitProcess`, then `read-tree HEAD`, `add -A -- .`, `write-tree` and `commit-tree <tree> -p HEAD -m ...` in the worktree. Its own index and files never change.\n- Turn the large-file filter off for `status` and `add` with `-c filter.lfs.process= -c filter.lfs.clean= -c filter.lfs.smudge= -c filter.lfs.required=false`, as 6b asks.\n- Give `commit-tree` the variables GIT_AUTHOR_NAME, GIT_AUTHOR_EMAIL, GIT_COMMITTER_NAME and GIT_COMMITTER_EMAIL, so that a machine with no Git identity can write a backup.\n- Keep that commit under `refs/hscaffold-backup/<stamp>/<n>` while `git bundle create` runs, then run `git bundle verify`. Delete these references and the index file in a `finally`.\n- Any `SEGitError` or `OSError` removes a partial bundle, is logged at ERROR and becomes `SEBranchBackupFailed` (`from error`), whose message says that nothing was deleted.\n- The restore command uses double quotes, which bash, PowerShell and cmd all accept.\n\nSay in the `Notes:` that files ignored by Git are not saved. Rules: AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.backup.backup\nclass BranchBackup:\n    FOLDER: ClassVar[str] = \"hscaffold/backups\"             # below the common Git folder\n    REFERENCES: ClassVar[str] = \"refs/hscaffold-backup/\"     # the reserved namespace of the uncommitted work\n    def __init__(self, repository: BranchRepository, logger: Optional[Logger] = None) -> None\n    def restore_command(self, bundle: Path) -> str   # git fetch \"<bundle, written with />\" \"refs/*:refs/*\"\n    async def write(self, doomed: List[BranchVerdict], remote: Optional[str]) -> Path   # the verified bundle; raises SEBranchBackupFailed\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.module.board.branch.exception.SEBranchBackupFailed\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch=\"feature/x\", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.MERGED, reason=BranchReason.ANCESTOR, base=\"develop\", worktree=None, ticket=None, action=BranchAction.DELETE)\nhscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind",
    "done_when": "`uv run pytest tests/module/board/branch/backup -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.board.branch.backup.backup\nclass BranchBackup:\n    FOLDER: ClassVar[str] = \"hscaffold/backups\"             # below the common Git folder\n    REFERENCES: ClassVar[str] = \"refs/hscaffold-backup/\"     # the reserved namespace of the uncommitted work\n    def __init__(self, repository: BranchRepository, logger: Optional[Logger] = None) -> None\n    def restore_command(self, bundle: Path) -> str   # git fetch \"<bundle, written with />\" \"refs/*:refs/*\"\n    async def write(self, doomed: List[BranchVerdict], remote: Optional[str]) -> Path   # the verified bundle; raises SEBranchBackupFailed\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.module.board.branch.exception.SEBranchBackupFailed\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch=\"feature/x\", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.MERGED, reason=BranchReason.ANCESTOR, base=\"develop\", worktree=None, ticket=None, action=BranchAction.DELETE)\nhscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "Rebase the live branches",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K13",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/board/branch/rebase/__init__.py",
      "src/hscaffold/module/board/branch/rebase/rebase.py"
    ],
    "brief": "Write the rebase of the live branches onto the base, one after the other.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (step 9), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) and [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).\n\n- Only a verdict whose action is REBASE is touched. Any other is ignored, so a long-lived branch is never rebased.\n- A remote-only branch prints REMOTE_ONLY, a worktree with uncommitted work prints DIRTY, and a branch that already holds the base prints CURRENT. None of the three is a failure.\n- A branch with a worktree is rebased there. Another is rebased in a temporary worktree, so that the HEAD, the index and the files of the main checkout never change: place it beside the checkout with `WorktreeFolder(root, \"rebase\").worktree_path(...)` of `hscaffold.engine.orchestrator.worktree.worktree`, which is never a temporary folder of the system, and remove it in a `finally` with `repository.remove_worktree`. Remove the parent folder when it is empty.\n- Run `git -c rebase.updateRefs=false -c rebase.autoStash=false rebase <base_reference>`: a setting of the person must not move another branch.\n- When it fails, run `git rebase --abort`, log at WARNING, print CONFLICT and go on with the next branch.\n- Nothing is pushed. Say so in the `Notes:`.\n\nPrint with `console.line`: DONE for a rebased branch, INFORMATION for a current one, SKIPPED for a skipped one, FAILED for a conflict. Rules: AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.rebase.rebase\nclass BranchRebase:\n    REBASED: ClassVar[str] = \"Rebased {branch} onto {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} is already on top of {base}.\"\n    REMOTE_ONLY: ClassVar[str] = \"Left {branch} as it is: it has no local copy.\"\n    DIRTY: ClassVar[str] = \"Left {branch} as it is: its worktree holds uncommitted work.\"\n    CONFLICT: ClassVar[str] = \"Left {branch} as it is: it does not rebase onto {base} without a conflict.\"\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def rebase(self, verdicts: List[BranchVerdict], base: str, base_reference: str) -> bool   # True when no rebase failed; a skipped branch is no failure\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch=\"feature/x\", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.LIVE, reason=BranchReason.OWN_COMMITS, base=\"develop\", worktree=None, ticket=None, action=BranchAction.REBASE)\nhscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind",
    "done_when": "`uv run pytest tests/module/board/branch/rebase -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.board.branch.rebase.rebase\nclass BranchRebase:\n    REBASED: ClassVar[str] = \"Rebased {branch} onto {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} is already on top of {base}.\"\n    REMOTE_ONLY: ClassVar[str] = \"Left {branch} as it is: it has no local copy.\"\n    DIRTY: ClassVar[str] = \"Left {branch} as it is: its worktree holds uncommitted work.\"\n    CONFLICT: ClassVar[str] = \"Left {branch} as it is: it does not rebase onto {base} without a conflict.\"\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def rebase(self, verdicts: List[BranchVerdict], base: str, base_reference: str) -> bool   # True when no rebase failed; a skipped branch is no failure\n\nUses:\nhscaffold.module.board.branch.repository.repository.BranchRepository(root: Path)\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch=\"feature/x\", location=BranchLocation.LOCAL, verdict=BranchVerdictKind.LIVE, reason=BranchReason.OWN_COMMITS, base=\"develop\", worktree=None, ticket=None, action=BranchAction.REBASE)\nhscaffold.model.module.board.branch.enums: BranchAction, BranchLocation(BOTH, LOCAL, REMOTE), BranchReason, BranchVerdictKind",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Survey the local and the host's branches",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/board/branch/survey/__init__.py",
      "src/hscaffold/module/board/branch/survey/survey.py"
    ],
    "brief": "Write the survey: list every branch, choose the base, judge each one and return a `BranchReport`.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 2 and 3, A3, A4, A5, A7, 2a), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).\n\n1. `repository.check()`, then the remote. With no remote, the host is never asked: `PlainGitAdapter.list_branches` gives the local branches when there is none.\n2. With a remote, fetch first. If the fetch fails, do not ask the host, for the same reason, and add NOT_READ.\n3. Ask `adapter().list_branches()` through `asyncio.to_thread`, since an adapter is synchronous and may run its own event loop. A `SEGitHostError`, a `SECredentialError` or a `Degradation` is logged at WARNING and adds NOT_READ.\n4. Add NO_PULL_REQUEST when the host was read and `GitHostCapability.PULL_REQUESTS` is not in the adapter's CAPABILITIES, SHALLOW for a shallow clone, and SKIPPED for a name `BranchVerdict.accepts` refuses.\n5. The base is the first that exists of: the development branch on the remote, the local one, the main branch on the remote, the local one. Add NO_DEVELOPMENT when it is the main branch. None of them raises `SEBranchBaseMissing`, whose action names `git.main-branch` of `harness.yaml`.\n6. The done tickets are `BranchTicket().done(...)` of the subjects of the base.\n7. Judge each name once, sorted. Its references are `refs/heads/<name>` when it is local, then the commit the host gave (the tracking reference when the host gave none). A host commit that was not fetched is then not comparable, so it is live.\n\nNothing else is written in the repository. `AdapterLookup().git_host(config)` keeps its default caller, the least privileged one. Rules: AGENT.md; layers: `module` may use `extension`, `core` and `model`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.survey.survey\nclass BranchSurvey:\n    NO_DEVELOPMENT: ClassVar[str] = \"The repository has no branch {development}: the verdicts are given against {main}.\"\n    NOT_READ: ClassVar[str] = \"The branches of the remote {remote} were not read: only the local branches are judged.\"\n    NO_PULL_REQUEST: ClassVar[str] = \"The host has no pull request to consult: the branches are read through Git alone.\"\n    SHALLOW: ClassVar[str] = \"The clone is shallow: a branch that cannot be compared is left as live.\"\n    SKIPPED: ClassVar[str] = \"The branch {branch} was skipped: its name holds characters that are not allowed.\"\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None\n    repository: BranchRepository\n    def adapter(self) -> GitHostAdapter     # the host given, else AdapterLookup().git_host(config), built once and only when asked\n    async def survey(self) -> BranchReport  # raises SEBranchRepositoryMissing, SEBranchBaseMissing\n\nUses:\nhscaffold.model.module.board.branch.report.report.BranchReport, frozen: base: str, base_reference: str, remote: Optional[str], notes: List[str], verdicts: List[BranchVerdict], doomed() and live() -> List[BranchVerdict]\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen: branch, location, verdict, reason, base, worktree, ticket, action\nhscaffold.model.module.board.branch.enums: BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)\nhscaffold.module.board.branch.exception: SEBranchBaseMissing, SEBranchRepositoryMissing\nhscaffold.core.config.file.HarnessConfigFile().load(path) -> HarnessConfig, to build the configuration from a harness.yaml whose git.host is plain\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>), with list_branches() -> Union[List[GitBranch], Degradation]",
    "done_when": "`uv run pytest tests/module/board/branch/survey -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.board.branch.survey.survey\nclass BranchSurvey:\n    NO_DEVELOPMENT: ClassVar[str] = \"The repository has no branch {development}: the verdicts are given against {main}.\"\n    NOT_READ: ClassVar[str] = \"The branches of the remote {remote} were not read: only the local branches are judged.\"\n    NO_PULL_REQUEST: ClassVar[str] = \"The host has no pull request to consult: the branches are read through Git alone.\"\n    SHALLOW: ClassVar[str] = \"The clone is shallow: a branch that cannot be compared is left as live.\"\n    SKIPPED: ClassVar[str] = \"The branch {branch} was skipped: its name holds characters that are not allowed.\"\n    def __init__(self, root: Path, config: HarnessConfig, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None\n    repository: BranchRepository\n    def adapter(self) -> GitHostAdapter     # the host given, else AdapterLookup().git_host(config), built once and only when asked\n    async def survey(self) -> BranchReport  # raises SEBranchRepositoryMissing, SEBranchBaseMissing\n\nUses:\nhscaffold.model.module.board.branch.report.report.BranchReport, frozen: base: str, base_reference: str, remote: Optional[str], notes: List[str], verdicts: List[BranchVerdict], doomed() and live() -> List[BranchVerdict]\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict, frozen: branch, location, verdict, reason, base, worktree, ticket, action\nhscaffold.model.module.board.branch.enums: BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)\nhscaffold.module.board.branch.exception: SEBranchBaseMissing, SEBranchRepositoryMissing\nhscaffold.core.config.file.HarnessConfigFile().load(path) -> HarnessConfig, to build the configuration from a harness.yaml whose git.host is plain\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>), with list_branches() -> Union[List[GitBranch], Degradation]",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "Print the table of verdicts",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K13",
      "K14",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/board/branch/table/__init__.py",
      "src/hscaffold/module/board/branch/table/table.py",
      "src/hscaffold/module/board/branch/listing/__init__.py",
      "src/hscaffold/module/board/branch/listing/listing.py"
    ],
    "brief": "Write the table of verdicts and the flow behind `hscaffold board branches`.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 1 to 4 and Terminal screens: a table printed by the terminal kit) and [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md).\n\n- `BranchTable` prints through `TerminalConsole.table(rows, headers)`, which has two columns and falls back to `name: value` lines in plain mode. Do not change the console.\n- Branch on `BranchLocation` and `BranchAction` with `match`/`case`. Write paths with `as_posix()`, so that the output is the same on the three systems.\n- `BranchListing.branches` loads the configuration with `self.harness()`, runs `BranchSurvey(self.root, config, self.host).survey()`, prints each note with `console.line(LineKind.INFORMATION, note)`, then the table. It deletes and writes nothing.\n- Hand no logger to a class you build, nor to `super().__init__`.\n\nRules: AGENT.md, sections File shape, Logging and Docstrings.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.table.table\nclass BranchTable:\n    HEADERS: ClassVar[Tuple[str, str]] = (\"Branch\", \"Verdict\")\n    EMPTY: ClassVar[str] = \"There is no branch to judge.\"\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, verdict: BranchVerdict) -> str\n        # \"<verdict> (<reason>), <place>, <what happens>\", then \", worktree <path written with />\" and \", ticket <ID>\" when they are set\n        # place: \"local\", \"on the host\" or \"local and on the host\"\n        # what happens: \"left alone\" for NONE, \"rebased by prune --rebase-live\" for REBASE, \"deleted by prune after a backup\" for DELETE\n        # example: \"merged (ancestor), local, deleted by prune after a backup\"\n    def show(self, verdicts: List[BranchVerdict]) -> None   # through TerminalConsole.table, one row (branch, describe) per verdict\n\nModule hscaffold.module.board.branch.listing.listing\nclass BranchListing(BoardFlow):\n    def __init__(self, root: Path, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    async def branches(self) -> ExitCode   # prints the notes with LineKind.INFORMATION, then the table; ExitCode.SUCCESS\n\nUses:\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.core.exception.enums.ExitCode\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>)\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch, location, verdict, reason, base, worktree=None, ticket=None, action)\nhscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)",
    "done_when": "`uv run pytest tests/module/board/branch/table tests/module/board/branch/listing`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.board.branch.table.table\nclass BranchTable:\n    HEADERS: ClassVar[Tuple[str, str]] = (\"Branch\", \"Verdict\")\n    EMPTY: ClassVar[str] = \"There is no branch to judge.\"\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, verdict: BranchVerdict) -> str\n        # \"<verdict> (<reason>), <place>, <what happens>\", then \", worktree <path written with />\" and \", ticket <ID>\" when they are set\n        # place: \"local\", \"on the host\" or \"local and on the host\"\n        # what happens: \"left alone\" for NONE, \"rebased by prune --rebase-live\" for REBASE, \"deleted by prune after a backup\" for DELETE\n        # example: \"merged (ancestor), local, deleted by prune after a backup\"\n    def show(self, verdicts: List[BranchVerdict]) -> None   # through TerminalConsole.table, one row (branch, describe) per verdict\n\nModule hscaffold.module.board.branch.listing.listing\nclass BranchListing(BoardFlow):\n    def __init__(self, root: Path, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    async def branches(self) -> ExitCode   # prints the notes with LineKind.INFORMATION, then the table; ExitCode.SUCCESS\n\nUses:\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.core.exception.enums.ExitCode\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>)\nhscaffold.model.module.board.branch.verdict.verdict.BranchVerdict(branch, location, verdict, reason, base, worktree=None, ticket=None, action)\nhscaffold.model.module.board.branch.enums: BranchAction(DELETE, NONE, REBASE), BranchLocation(BOTH, LOCAL, REMOTE), BranchReason(ANCESTOR, INTEGRATED, NOT_COMPARABLE, OPEN, OWN_COMMITS, PROTECTED, SUPERSEDED), BranchVerdictKind(ABANDONED, KEEP, LIVE, MERGED)",
    "wave": 6
  },
  {
    "id": "K21",
    "title": "Prune the branches after the backup",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K13",
      "K14",
      "K15",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/board/branch/prune/__init__.py",
      "src/hscaffold/module/board/branch/prune/prune.py"
    ],
    "brief": "Write the flow behind `hscaffold board prune`, on the classes already in `src/hscaffold/module/board/branch/`: `BranchSurvey`, `BranchBackup`, `BranchRebase` and `BranchRepository`.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (steps 5 to 9, A1, A5, 6a, 7a, 7b), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).\n\n1. Load the configuration, run the survey, print its notes.\n2. With `force`, print FORCE_REFUSED with `LineKind.REFUSED`. It changes no verdict: it deletes nothing more, and the answer is FAILURE at the end.\n3. With `dry_run`, print DRY_RUN and what would be deleted, and what would be rebased with `rebase_live`. Write and delete nothing.\n4. With nothing to delete, print NOTHING and write no bundle.\n5. Otherwise write the bundle first, for `report.doomed()` only. `SEBranchBackupFailed` goes up untouched, so nothing is deleted.\n6. Delete one branch at a time, in this order: the host's copy with `survey.adapter().delete_branch(name)` through `asyncio.to_thread` when the location is remote or both; the worktree; the local branch; the tracking reference. When the host refuses (`SEGitHostError`, `SECredentialError` or a `Degradation`), the local branch and its worktree are kept too. A `SEGitError` or an `OSError` keeps what is left. Each failure is logged at WARNING and printed with KEPT, and the next branch goes on.\n7. Print the bundle and the restore command with `console.write`, so that they are never wrapped and can be copied.\n8. With `rebase_live`, rebase `report.live()` afterwards.\n\nSplit the steps into private helpers. Hand no logger to a class you build. Rules: AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.branch.prune.prune\nclass BranchPrune(BoardFlow):\n    NOTHING: ClassVar[str] = \"There is no branch to delete.\"\n    DRY_RUN: ClassVar[str] = \"Dry run: no bundle is written and no branch is deleted.\"\n    WOULD_DELETE: ClassVar[str] = \"Would delete {branch} ({reason}).\"\n    WOULD_REBASE: ClassVar[str] = \"Would rebase {branch} onto {base}.\"\n    DELETED: ClassVar[str] = \"Deleted {branch}.\"\n    KEPT: ClassVar[str] = \"Kept {branch}: {cause}\"\n    BUNDLE: ClassVar[str] = \"Backup bundle: {path}\"\n    RESTORE: ClassVar[str] = \"Restore the deleted branches with: {command}\"\n    FORCE_REFUSED: ClassVar[str] = \"Refused: {main} and {development} are never rebased, reset, force-pushed or deleted, even with --force.\"\n    def __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    async def prune(self) -> ExitCode\n        # SUCCESS, or FAILURE when a deletion or a rebase failed or when force was given\n        # raises SEBranchBackupFailed (nothing deleted), SEBranchBaseMissing, SEBranchRepositoryMissing, SEBoardConfigRefused, SEBoardModuleOff\n    # BUNDLE and RESTORE are written with console.write, so that they are never wrapped; the other lines with console.line\n    # order for one branch: the host's copy, the worktree, the local branch, the tracking reference; a failure keeps what is left and goes on with the next branch\n\nUses:\nhscaffold.core.exception.enums.ExitCode\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.module.board.branch.exception.SEBranchBackupFailed\nhscaffold.model.extension.adapter.git.exception.SEGitHostRefusedError\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>), with the hook _delete_branch(self, name: str) -> Optional[Degradation]\nThe bundles are in <common Git folder>/hscaffold/backups/, and the uncommitted work under refs/hscaffold-backup/",
    "done_when": "`uv run pytest tests/module/board -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.board.branch.prune.prune\nclass BranchPrune(BoardFlow):\n    NOTHING: ClassVar[str] = \"There is no branch to delete.\"\n    DRY_RUN: ClassVar[str] = \"Dry run: no bundle is written and no branch is deleted.\"\n    WOULD_DELETE: ClassVar[str] = \"Would delete {branch} ({reason}).\"\n    WOULD_REBASE: ClassVar[str] = \"Would rebase {branch} onto {base}.\"\n    DELETED: ClassVar[str] = \"Deleted {branch}.\"\n    KEPT: ClassVar[str] = \"Kept {branch}: {cause}\"\n    BUNDLE: ClassVar[str] = \"Backup bundle: {path}\"\n    RESTORE: ClassVar[str] = \"Restore the deleted branches with: {command}\"\n    FORCE_REFUSED: ClassVar[str] = \"Refused: {main} and {development} are never rebased, reset, force-pushed or deleted, even with --force.\"\n    def __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    async def prune(self) -> ExitCode\n        # SUCCESS, or FAILURE when a deletion or a rebase failed or when force was given\n        # raises SEBranchBackupFailed (nothing deleted), SEBranchBaseMissing, SEBranchRepositoryMissing, SEBoardConfigRefused, SEBoardModuleOff\n    # BUNDLE and RESTORE are written with console.write, so that they are never wrapped; the other lines with console.line\n    # order for one branch: the host's copy, the worktree, the local branch, the tracking reference; a failure keeps what is left and goes on with the next branch\n\nUses:\nhscaffold.core.exception.enums.ExitCode\nhscaffold.core.terminal.output.console.console.TerminalConsole()\nhscaffold.module.board.branch.exception.SEBranchBackupFailed\nhscaffold.model.extension.adapter.git.exception.SEGitHostRefusedError\nhscaffold.extension.adapter.git.plain.plain.PlainGitAdapter(config: GitConfig, root=<Path>), with the hook _delete_branch(self, name: str) -> Optional[Degradation]\nThe bundles are in <common Git folder>/hscaffold/backups/, and the uncommitted work under refs/hscaffold-backup/",
    "wave": 6
  },
  {
    "id": "K22",
    "title": "Add the commands board branches and board prune",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K20",
      "K21"
    ],
    "files": [
      "src/hscaffold/command/board/__init__.py",
      "src/hscaffold/command/board/board.py",
      "src/hscaffold/command/board/branches.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Add the group `board` to the command line, with its commands `branches` and `prune`.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) (Commands and configuration), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md).\n\n- A command class holds no logic: no branch, loop, `try`, `with` or comprehension. `branches` runs `asyncio.run(BranchListing(self._roots().project).branches())` and `prune` runs `asyncio.run(BranchPrune(self._roots().project, dry_run, rebase_live, force).prune())`. Both end with `self._leave(ctx, code)`.\n- The options use `Annotated[bool, typer.Option(\"--dry-run\", help=...)]`, as `src/hscaffold/command/lifecycle/uninstall.py` does.\n- `BoardCommand.register` builds the group with `no_args_is_help=True`, as `src/hscaffold/command/ticket/ticket.py` does, lets `BranchesCommand` register its two commands in it, then adds it to the application. The later board commands of P6 will be registered there too.\n- In `hscaffold.py`, import `BoardCommand`, register it after `TicketCommand`, and name the group in the docstring of `application()`. Change nothing else.\n\nRules: the section of Harness-Scaffold at the top of AGENT.md (Typer only in `command/`), and the section File shape.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.board.board\nclass BoardCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"board\"\n    HELP: ClassVar[str] = \"Give each branch its verdict, and delete the ones that are done.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    branches: BranchesCommand\n    def callback(self) -> Callable[..., None]      # the callback of the branches command\n    def register(self, app: typer.Typer) -> None   # adds the group board, whose commands BranchesCommand registers\n\nModule hscaffold.command.board.branches\nclass BranchesCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"branches\"\n    HELP: ClassVar[str] = \"Print the verdict of every branch, local and on the host.\"\n    PRUNE_NAME: ClassVar[str] = \"prune\"\n    PRUNE_HELP: ClassVar[str] = \"Delete the branches whose verdict allows it, after a backup bundle.\"\n    DRY_RUN_HELP: ClassVar[str] = \"Show what would be deleted, write no bundle and delete nothing.\"\n    REBASE_LIVE_HELP: ClassVar[str] = \"Rebase the live branches onto the base branch afterwards.\"\n    FORCE_HELP: ClassVar[str] = \"Changes no verdict: the main and the development branches are always refused.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]      # the bound method branches\n    def register(self, app: typer.Typer) -> None   # adds the commands branches and prune to the group it is given\n    def branches(self, ctx: typer.Context) -> None\n    def prune(self, ctx: typer.Context, dry_run: bool = False, rebase_live: bool = False, force: bool = False) -> None   # --dry-run, --rebase-live, --force\n\nhscaffold.command.hscaffold.HscaffoldCommand.application() registers BoardCommand()\nhscaffold.module.board.branch.exception.SEBranchBackupFailed, with EXIT_CODE ExitCode.FAILURE\nThe bundles are in <common Git folder>/hscaffold/backups/",
    "done_when": "`uv run pytest tests/command tests/module/board -n 2`, `uv run ruff check src tests`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass, and `uv run hscaffold board --help` lists `branches` and `prune`.",
    "interface": "Module hscaffold.command.board.board\nclass BoardCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"board\"\n    HELP: ClassVar[str] = \"Give each branch its verdict, and delete the ones that are done.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    branches: BranchesCommand\n    def callback(self) -> Callable[..., None]      # the callback of the branches command\n    def register(self, app: typer.Typer) -> None   # adds the group board, whose commands BranchesCommand registers\n\nModule hscaffold.command.board.branches\nclass BranchesCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"branches\"\n    HELP: ClassVar[str] = \"Print the verdict of every branch, local and on the host.\"\n    PRUNE_NAME: ClassVar[str] = \"prune\"\n    PRUNE_HELP: ClassVar[str] = \"Delete the branches whose verdict allows it, after a backup bundle.\"\n    DRY_RUN_HELP: ClassVar[str] = \"Show what would be deleted, write no bundle and delete nothing.\"\n    REBASE_LIVE_HELP: ClassVar[str] = \"Rebase the live branches onto the base branch afterwards.\"\n    FORCE_HELP: ClassVar[str] = \"Changes no verdict: the main and the development branches are always refused.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]      # the bound method branches\n    def register(self, app: typer.Typer) -> None   # adds the commands branches and prune to the group it is given\n    def branches(self, ctx: typer.Context) -> None\n    def prune(self, ctx: typer.Context, dry_run: bool = False, rebase_live: bool = False, force: bool = False) -> None   # --dry-run, --rebase-live, --force\n\nhscaffold.command.hscaffold.HscaffoldCommand.application() registers BoardCommand()\nhscaffold.module.board.branch.exception.SEBranchBackupFailed, with EXIT_CODE ExitCode.FAILURE\nThe bundles are in <common Git folder>/hscaffold/backups/",
    "wave": 7
  },
  {
    "id": "K23",
    "title": "Document the board module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K22"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/module/board/.graphify/graph.svg",
      "src/hscaffold/model/module/board/README.md",
      "src/hscaffold/model/module/board/.graphify/graph.svg",
      "src/hscaffold/README.md",
      "src/hscaffold/model/README.md",
      "src/hscaffold/module/README.md"
    ],
    "brief": "Update the README of the board module, which says today that nothing is built, and write the README of the new models folder. Use the `readme` skill (`.claude/skills/readme/`) and follow [TKT-29](docs/harness/rules/tkt-29.md). `src/hscaffold/model/module/lifecycle/README.md` is an example of a models README.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [E-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [REQ-T03-05](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md).\n\nRead the code first and state only what it does. For `module/board/`:\n- the status: the branch verdicts and the prune are built by T6.05, and the rest of P6 is still to come;\n- how a verdict is given, in the order of the checks, how the base is chosen, and what happens without a remote, without a development branch and in a shallow clone;\n- how the prune works: the bundle first, then the deletions, the restore command, `--dry-run`, `--rebase-live`, and `--force`, which widens nothing;\n- the limits: a squashed branch is live, ignored files are not saved, nothing is pushed by a rebase;\n- a Mermaid diagram of the classes as they are, the tree, and how to run the tests.\n\nFor `model/module/board/`: the two models, the four enums, and the rule between verdict and action.\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Leave the READMEs of `src/hscaffold/module/` and `src/hscaffold/model/`, which are containers.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K24",
    "title": "Document the board commands",
    "agent": "doc-writer",
    "depends_on": [
      "K22"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/graph.svg"
    ],
    "brief": "Update the README of the command line for the group `board`, built by T6.05, and redraw its graph. Follow [TKT-29](docs/harness/rules/tkt-29.md) and the `readme` skill (`.claude/skills/readme/`). T5.07 changed this README before this ticket: keep what it wrote.\n\nSpecifications: [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [BR-F6-04](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) and [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).\n\nRead `src/hscaffold/command/board/` and the flows it calls first, then update:\n- the status callout: `board` is no longer to come, though only `branches` and `prune` are built, and both names are Proposed;\n- the table of what the folder delivers, the Mermaid diagram, the list and the number of the registered commands, and the numbered step of the new group with its options and exit codes: `0`; `1` for a failed backup, a deletion or a rebase that failed, or `--force`; `2` for a `harness.yaml` that cannot be used or a board module switched off;\n- the table of classes (`BoardCommand`, `BranchesCommand`), the tree, the usage examples (`board branches`, `board prune --dry-run`, `board prune --rebase-live`) and the related documentation.\n\nRedraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`, and update the names of its most connected nodes from what that command prints.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
