# 🎫 T3.15 plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)
- [📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T06-10 Blocking findings reach the owners of their files](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.15 in the bootstrap harness, as 15 tasks in five waves. All 7 test-writer tasks are in wave 1. Implementation is 8 tasks.

(1) Verdict file. checks.py writes `docs/tickets/<ID>/tests-evidences/verdict.json`. Each check is listed with its name, command, exit code, status (passed, failed, skipped or timed-out) and the path of its full output, together with its own failures.
- The file is read in pages through `checks.py --ticket <ID> --page <offset> [--page-size <chars>]`. A page holds whole checks only and is capped at 20000 characters.
- ticket-run.js routes the failures of each Verify round from those pages, not from what the verifier agent says. If the file cannot be read, it falls back to the verifier's report, as today.
- The JSON checks.py prints and its exit codes stay the same (D47).
- The work is split by layer: models (CheckStatus, CheckEntry, SEVerdictFileError), TicketChecks, VerdictFile, TicketVerifier, ChecksCommand, and the workflow.

(2) Kept worktrees. A new TaskWorktrees class in `tickets/cleanup/` changes the cleanup used by `tickets.py prune` and `sync`, through BranchVerdicts.
- For each task of an open ticket that is not integrated, the last worker worktree is kept: its verdict is turned to "open" and a 📌 line lists it.
- The worktrees of integrated tasks, and older ones, are removed as today.
- A worker's task is read from its hand-off records. A worktree with no record counts as its own task, so it is kept.

There is no doc-writer task: no folder of `.claude/scripts/` has a README. No file is held by another ticket. New test files go in new sub-folders because `tests/harness/checks/` and `tests/harness/tickets/` are already at 5 of 5 Python files.

## 🧐 Assumptions

- The roadmap row names no use case or business rule; acceptance criteria verify REQ-T06-12 and REQ-T06-11 instead.
- verdict.json and its place in the run folder are Proposed in REQ-T06-12; taken as the conservative option.
- The page size of a verdict read is not specified; the plan fixes and records it.
- Pruning a kept worktree is Proposed in REQ-T06-11; this ticket keeps and lists it and adds no prune command.
- REQ-T06-12 and REQ-T06-11 are Proposed pages awaiting the owner's confirmation.
- The ticket touches no screen and no non-functional budget.
- check_ticket.py was not run by me; the workflow runs it. The ticket-refs sync section of PROGRESS.md was left for ticket_refs.py sync.
- The verdict file is docs/tickets/<ID>/tests-evidences/verdict.json, beside the full outputs of the checks that it points to. REQ-T06-12 marks the name verdict.json and 'the ticket's run folder' as Proposed. In the bootstrap harness, tests-evidences/ is the folder where the done check already writes each check's output.
- The page size of a verdict read is 20000 characters (PAGE_SIZE_CHARS): the sum of the JSON lengths of the checks on a page. The offset counts checks. A check bigger than a page sits alone on its page and is never cut. The specifications give no size; 20000 stays under the Bash tool's 30000-character output limit.
- The statuses are passed, failed, skipped and timed-out (kebab-case, D38). A check counts as timed out when its exit code is 124 (CheckCommands.TIMED_OUT_CODE). As today, it stays a failure, so the verdict never passes.
- The JSON verdict that checks.py prints, its exit codes and its evidence files do not change (D47). The verdict file is an extra output. The page reader is a new option of the same command, checks.py --ticket <ID> --page <offset> [--page-size <chars>], rather than a new command file.
- checks.py deletes the previous verdict.json at the start of each run. A killed or timed-out run therefore never leaves an old verdict that would be routed. When the file cannot be read, ticket-run.js falls back to the verifier's report, which is today's behaviour, and logs it.
- ticket-run.js reads the verdict file after every verifier call. Each page costs one runner step, so a normal verdict costs one more runner step per verify round. The workflow decides from a fixed command (L-31), not from an agent's reading.
- 'The cleanup' of REQ-T06-11 in the bootstrap harness is taken to be the branch verdicts of tickets.py prune and sync (BranchVerdicts in tickets/cleanup/, TKT-25 and TKT-27). The roadmap row names that folder.
- Today a worker's task is recorded only in its hand-off records (pending/, applied/, refused/). A worker worktree whose task no record names, for example an agent killed before its hand-off, is treated as a task of its own and kept, so no work is lost. 'Last' means the worktree whose erp-ticket marker, written by ticket_tree.py start, is the newest.
- A kept worktree is shown as an open verdict whose reason starts with 'the last worktree of a task not integrated'. clean() lists it with a 📌 line. It is removed by a later prune or sync once its task is integrated or its ticket is no longer open. No prune command is added for it: REQ-T06-11 marks that as Proposed, and TICKET.md says so.
- The integrator still removes the worktree of a hand-off it refuses as a whole (TicketIntegrator._block, in tickets/tree/work/). That code is outside the folders named by the roadmap row, and the retry of an unfinished agent belongs to T3.14.
- No rule page, skill or enforcement entry is changed, and there is no doc-writer task. No folder of .claude/scripts/ has a README.md, and the graphify READMEs of TKT-29 are dormant in this repository.
- Tests that cannot go into tests/harness/checks/ and tests/harness/tickets/ (both at 5 of 5 Python files) go into new sub-folders: tests/harness/checks/verdicts/, tests/harness/tickets/cleanup/ and tests/harness/workflows/verdict_pages/. Their file names are unique across tests/.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K14](#k14) | 2 of 2 |
| 3 | [K09](#k09), [K10](#k10), [K15](#k15) | 3 of 3 |
| 4 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 5 | [K13](#k13) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: each check of TicketChecks is recorded as an entry with its status | 🧪 test-writer | none | [K08](#k08), [K09](#k09) |
| 1 | [K02](#k02) Tests: the verdict file is written, read in pages and routed | 🧪 test-writer | none | [K08](#k08), [K10](#k10) |
| 1 | [K03](#k03) Tests: TicketVerifier writes the verdict file on every path | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests: checks.py --page prints one page of the verdict file | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests: ticket-run.js routes the verify failures from the verdict file's pages | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests: the last worktree of each task not integrated is kept | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests: prune and sync keep and list the last worktree of each task | 🧪 test-writer | none | [K15](#k15) |
| 2 | [K08](#k08) Models of the verdict file: CheckStatus, CheckEntry, SEVerdictFileError | 🐍 implementer | [K01](#k01), [K02](#k02) | [K09](#k09), [K10](#k10) |
| 2 | [K14](#k14) TaskWorktrees: keep the last worktree of each task not integrated | 🐍 implementer | [K06](#k06) | [K15](#k15) |
| 3 | [K09](#k09) TicketChecks records an entry with its status for each check | 🐍 implementer | [K01](#k01), [K08](#k08) | [K11](#k11) |
| 3 | [K10](#k10) VerdictFile: write, clear, read in pages and route the done check's verdict | 🐍 implementer | [K02](#k02), [K08](#k08) | [K11](#k11), [K12](#k12) |
| 3 | [K15](#k15) BranchVerdicts keeps and lists the last worktree of each task in prune and sync | 🐍 implementer | [K07](#k07), [K14](#k14) | none |
| 4 | [K11](#k11) TicketVerifier writes the verdict file on every path | 🐍 implementer | [K03](#k03), [K09](#k09), [K10](#k10) | [K13](#k13) |
| 4 | [K12](#k12) checks.py --page reads the verdict file in pages, and a run clears the old one | 🐍 implementer | [K04](#k04), [K10](#k10) | [K13](#k13) |
| 5 | [K13](#k13) ticket-run.js routes every verify failure from the verdict file's pages | 🐍 implementer | [K05](#k05), [K11](#k11), [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: each check of TicketChecks is recorded as an entry with its status"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the verdict file is written, read in pages and routed"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: TicketVerifier writes the verdict file on every path"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: checks.py --page prints one page of the verdict file"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: ticket-run.js routes the verify failures from the verdict file's pages"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the last worktree of each task not integrated is kept"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: prune and sync keep and list the last worktree of each task"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Models of the verdict file: CheckStatus, CheckEntry, SEVerdictFileError"]:::implementer
    K14["K14 · 🐍 implementer<br/>TaskWorktrees: keep the last worktree of each task not integrated"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>TicketChecks records an entry with its status for each check"]:::implementer
    K10["K10 · 🐍 implementer<br/>VerdictFile: write, clear, read in pages and route the done check's verdict"]:::implementer
    K15["K15 · 🐍 implementer<br/>BranchVerdicts keeps and lists the last worktree of each task in prune and sync"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>TicketVerifier writes the verdict file on every path"]:::implementer
    K12["K12 · 🐍 implementer<br/>checks.py --page reads the verdict file in pages, and a run clears the old one"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>ticket-run.js routes every verify failure from the verdict file's pages"]:::implementer
  end
  K01 --> K08
  K02 --> K08
  K06 --> K14
  K01 --> K09
  K08 --> K09
  K02 --> K10
  K08 --> K10
  K07 --> K15
  K14 --> K15
  K03 --> K11
  K09 --> K11
  K10 --> K11
  K04 --> K12
  K10 --> K12
  K05 --> K13
  K11 --> K13
  K12 --> K13
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: each check of TicketChecks is recorded as an entry with its status

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/harness/checks/verdicts/test_verdict_entries.py`

**Done when:** uv run --all-packages pytest --collect-only -q tests/harness/checks/verdicts/test_verdict_entries.py collects the tests, or fails only on importing bootstrap_harness.checks.models.check_entry or check_status (not written yet), which is reported.

**Brief:**

Write the tests, written before the code, for the entries the done check records for its verdict file. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), acceptance criteria 1 and 4, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Create tests/harness/checks/verdicts/test_verdict_entries.py with one class TestVerdictEntries (tests/harness/checks/ is at 5 of 5 Python files, hence the new sub-folder; no __init__.py). Use real objects: TicketChecks(ticket, root=tmp_path, changed=[...], runner=RecordingCommands(code, out), repository=tmp_path) with the stand-in runner of tests/harness/checks/recording_commands.py (import it by its full path, tests.harness.checks.recording_commands). No unittest.mock. Name tests as sentences.

Cover:
- check() of a passing command records one CheckEntry with status PASSED, exit_code 0, the command as the evidence shows it ('$ ' + the joined command), and output 'docs/tickets/&lt;ID>/tests-evidences/&lt;slug>.txt', a file that exists under the repository.
- A failing command records status FAILED, its exit code, and the failures this check added (the same dicts as in checks.failures, in order).
- A command that times out (exit code CheckCommands.TIMED_OUT_CODE, 124, output 'timed out after 900 s') records status TIMED_OUT, stays in checks.failures and never in checks.passed, and the method returns False.
- record() with no problem records PASSED with exit_code None and command '# &lt;name>'; with problems, FAILED with its failures.
- skip(name, reason) records SKIPPED with exit_code None, an empty output, its reason and no failures, and not_applicable still holds '&lt;name>: &lt;reason>'.
- passed, failures and not_applicable are exactly what they were before (today's behaviour, D47).
- CheckEntry.passed is True only for PASSED; CheckEntry.to_json() holds name, command, exit_code, status (the value string, 'timed-out' for TIMED_OUT), output, reason and failures (a list).
- CheckStatus values are 'passed', 'failed', 'skipped', 'timed-out'.

The code does not exist yet: the only expected collection error is the import of the modules the interface names.

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):
  @unique class CheckStatus(StrEnum): PASSED = "passed"; FAILED = "failed"; SKIPPED = "skipped"; TIMED_OUT = "timed-out".

Module bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):
  @dataclass(frozen=True) class CheckEntry:
    name: str
    command: str
    exit_code: Optional[int]
    status: CheckStatus
    output: str            # path of the check's full output, relative to the repository, POSIX; "" when none
    reason: str = ""       # why a skipped check does not apply, or a note
    failures: Tuple[Dict[str, Union[str, bool]], ...] = ()   # this check's failures, each {"check", "file", "detail", "environment"}
    @property passed(self) -> bool                  # True only when status is CheckStatus.PASSED
    def to_json(self) -> JsonTypes.Object           # {"name", "command", "exit_code" (int or None), "status" (the enum's value string), "output", "reason", "failures": [dict(f) for f in failures]}
  (JsonTypes from bootstrap_harness.models.json_types.)

Module bootstrap_harness.checks.ticket_checks, class TicketChecks: constructor (ticket, root=None, changed=None, runner=None, repository=None, logger=None) and every existing method keep their signatures and their effect on failures, passed, not_applicable and the evidence files. New attributes:
  entries: List[CheckEntry]                   # one per recorded check, in order
  outputs: Dict[str, Tuple[str, str]]         # check name -> (command as its evidence shows it, evidence path relative to the repository: f"docs/tickets/{ticket}/tests-evidences/{slug}.txt")
Behaviour:
  save(name: str, command: str, context: str, out: str) -> None   also sets outputs[name].
  judge(name: str, code: int, out: str, file: str, route: bool = True, blame_environment: bool = False) -> bool   appends CheckEntry(name, command=outputs[name][0] or "", exit_code=code, status=PASSED when code == 0, TIMED_OUT when code == CheckCommands.TIMED_OUT_CODE (124), else FAILED, output=outputs[name][1] or "", reason="", failures=the failures this call appended, in order). Its return and its failures are as today: a timed-out check is a failure, never in passed.
  check(name: str, command: List[str], file: str, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None, route: bool = True) -> bool   unchanged; its entry comes from judge.
  record(name: str, out: str, problems: List[Tuple[str, str]]) -> bool   appends CheckEntry(name, command=f"# {name}", exit_code=None, status=PASSED if no problem else FAILED, output=its evidence path, failures=the failures it appended).
  skip(name: str, reason: str) -> None   appends CheckEntry(name, command="", exit_code=None, status=SKIPPED, output="", reason=reason, failures=()); not_applicable gets f"{name}: {reason}" as today.
Raises: nothing new.

### <a id="k02"></a>K02: Tests: the verdict file is written, read in pages and routed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/harness/checks/verdicts/test_verdict_file.py`

**Done when:** uv run --all-packages pytest --collect-only -q tests/harness/checks/verdicts/test_verdict_file.py collects the tests, or fails only on importing bootstrap_harness.checks.verdicts.verdict_file or the models it names (not written yet), which is reported.

**Brief:**

Write the tests, written before the code, for VerdictFile: the done check's one verdict file, its pages and its routes. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), acceptance criteria 1 to 4, and REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): every failure reaches its owner. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Create tests/harness/checks/verdicts/test_verdict_file.py with one class TestVerdictFile. Use VerdictFile(tmp_path) and CheckEntry values built in the test, with no mocks. Name tests as sentences, and use parametrize for cases of the same behaviour.

Cover:
- write() makes docs/tickets/&lt;ID>/tests-evidences/verdict.json under the repository and returns its path. Each check is in it with name, command, exit_code, status, output path, reason and failures.
- passed in the file is False when the verdict says True but an entry is FAILED or TIMED_OUT (never a pass). It is True only when every entry is PASSED or SKIPPED and the verdict passed.
- A skipped check and a timed-out check appear with the status 'skipped' and 'timed-out'.
- 'reused' is copied when the verdict has it.
- Writing the same input twice gives a byte-identical file.
- clear() removes the file, and does nothing when there is none.
- read() raises SEVerdictFileError when the file is missing, is not JSON, or has no checks list.
- page() with many failing checks and a small size_chars:
  - Every page holds whole checks, and the sum of len(json.dumps(check)) of a page's checks is at most size_chars, unless the page holds a single check.
  - A check bigger than the page is alone on its page, never cut.
  - Following next_offset from 0 until it is None gives every check once, in order.
  - total counts the checks. offset == total gives an empty page with next_offset None.
  - A negative offset, an offset past total, or size_chars &lt; 1 raises SEVerdictFileError.
  - Without size_chars, PAGE_SIZE_CHARS (20000) applies.
- routes() returns every failure of every check in file order. Reading it twice gives the same routes, and they equal the failures gathered from the pages.

The only expected collection error is the import of modules the interface names that are not written yet.

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):
  @unique class CheckStatus(StrEnum): PASSED = "passed"; FAILED = "failed"; SKIPPED = "skipped"; TIMED_OUT = "timed-out".

Module bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):
  @dataclass(frozen=True) class CheckEntry:
    name: str; command: str; exit_code: Optional[int]; status: CheckStatus; output: str; reason: str = ""; failures: Tuple[Dict[str, Union[str, bool]], ...] = ()
    @property passed(self) -> bool                  # True only for CheckStatus.PASSED
    def to_json(self) -> JsonTypes.Object           # {"name", "command", "exit_code", "status" (value string), "output", "reason", "failures": list of dicts}

Package bootstrap_harness.checks.models.exceptions (re-exports in a sorted __all__):
  class SEVerdictFileError(Exception)   # in se_verdict_file_error.py: raised when the verdict file cannot be read or a page is out of range

Module bootstrap_harness.checks.verdicts.verdict_file (.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py):
  class VerdictFile:
    FILE_NAME: ClassVar[str] = "verdict.json"
    PAGE_SIZE_CHARS: ClassVar[int] = 20000
    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # repository defaults to CheckRepository.ROOT
    def path(self, ticket: str) -> Path   # repository / "docs" / "tickets" / ticket / "tests-evidences" / "verdict.json"
    def clear(self, ticket: str) -> None   # deletes the file when present, nothing otherwise
    def write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path
        # writes json.dumps(document, indent=1) + "\n" in utf-8, folders created; document = {"ticket": ticket, "passed": bool(verdict.get("passed")) and every entry's status is PASSED or SKIPPED, "checks": [e.to_json() for e in entries]} plus "reused": verdict["reused"] when the verdict has that key. Same input -> byte-identical file. Returns the path.
    def read(self, ticket: str) -> JsonTypes.Object
        # Raises SEVerdictFileError when the file is missing, is not JSON, or is not an object with a "checks" list.
    def page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object
        # {"ticket", "passed", "offset", "size_chars", "total", "next_offset" (int or None), "checks": [...]}; size_chars None -> PAGE_SIZE_CHARS. Whole checks from offset while the sum of len(json.dumps(check)) stays &lt;= size_chars, at least one check when offset &lt; total (a bigger check is alone, never cut). next_offset = offset + len(checks) when &lt; total, else None; offset == total -> checks [] and next_offset None.
        # Raises SEVerdictFileError for offset &lt; 0, offset > total, size_chars &lt; 1, or as read().
    def routes(self, ticket: str) -> List[JsonTypes.Object]
        # every failure of every check, in file order, each as written ({"check", "file", "detail", "environment"}); the same file gives the same list. Raises SEVerdictFileError as read().

### <a id="k03"></a>K03: Tests: TicketVerifier writes the verdict file on every path

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/harness/checks/verdicts/test_verdict_written.py`

**Done when:** uv run --all-packages pytest --collect-only -q tests/harness/checks/verdicts/test_verdict_written.py collects the tests, or fails only on importing modules the interface names that are not written yet, which is reported.

**Brief:**

Write the tests, written before the code, showing that the done check writes its one verdict file whichever path it takes (checks run, conflict onto develop, reused verdict), while the verdict it returns, and so prints, is the same as today. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1, 4 and 5, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Create tests/harness/checks/verdicts/test_verdict_written.py with one class TestVerdictWritten. Use TicketVerifier(RecordingCommands(code, out), repository=tmp_path), with the stand-in runner tests.harness.checks.recording_commands.RecordingCommands, and with no mocks. Write a docs/tickets/&lt;ID>/ folder in tmp_path; add a PLAN.md when the plan view check should run.

Cover:
- conflict_checks(ticket, CheckBase(head=..., develop=..., merge_base=..., reason=""), [files]):
  - It returns exactly the keys passed, failures, not_applicable and passed_checks, as today.
  - VerdictFile(tmp_path).read(ticket) holds the check 'onto develop' with status 'failed' and its failures, and the documents' checks ('ticket refs', 'plan view') with their command, exit code and output path.
  - routes() equals the returned failures.
- reused_checks(ticket, recorded, root=tmp_path), with recorded = {key, tree, at, passed_checks: [...], not_applicable: ['mypy: no Python source']}:
  - The verdict returned is unchanged, with 'reused'.
  - The file holds each reused check as 'passed' with exit_code None and a reason naming the reuse, 'mypy' as 'skipped' with reason 'no Python source', then the documents' checks run now, and 'reused'.
- With RecordingCommands(code=124, out='timed out after 900 s') the documents' checks appear as 'timed-out', and the file's passed is False.
- write_verdict(checks, verdict) returns the path of verdict.json.

The only expected collection error is the import of modules the interface names that are not written yet.

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.ticket_verifier, class TicketVerifier:
  def __init__(self, runner: Optional[CheckCommands] = None, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # unchanged; new attribute verdict_file: VerdictFile = VerdictFile(self.repository)
  def write_verdict(self, checks: TicketChecks, verdict: JsonTypes.Object, entries: Optional[List[CheckEntry]] = None) -> Path
      # returns self.verdict_file.write(checks.ticket, verdict, entries if entries is not None else checks.entries)
  def run_checks(self, ticket: str, base: str, changed: List[str], root: Path, onto: Optional[CheckBase] = None) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning
  def conflict_checks(self, ticket: str, onto: CheckBase, files: List[str]) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning
  def reused_checks(self, ticket: str, recorded: JsonTypes.Object, root: Optional[Path] = None) -> JsonTypes.Object
      # return unchanged (with "reused"); writes the file with entries: for each reused passed check name CheckEntry(name, "", None, CheckStatus.PASSED, "", reason=f"reused from the verdict of {at}"), then for each recorded not_applicable string a CheckEntry(name before the first ": ", "", None, CheckStatus.SKIPPED, "", reason after it; the whole string as name and "" as reason when there is no ": "), then checks.entries.
  def verdict_of(self, checks: TicketChecks) -> JsonTypes.Object   # unchanged: {"passed", "failures", "not_applicable", "passed_checks"}

Module bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:
  FILE_NAME = "verdict.json"; PAGE_SIZE_CHARS = 20000
  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None
  path(self, ticket: str) -> Path   # repository/docs/tickets/&lt;ID>/tests-evidences/verdict.json
  clear(self, ticket: str) -> None
  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path   # {"ticket", "passed" (verdict passed and every entry PASSED or SKIPPED), "checks": [e.to_json()], "reused" when the verdict has it}
  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError
  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object
  routes(self, ticket: str) -> List[JsonTypes.Object]

Models: bootstrap_harness.checks.models.check_status.CheckStatus (StrEnum: PASSED "passed", FAILED "failed", SKIPPED "skipped", TIMED_OUT "timed-out"); bootstrap_harness.checks.models.check_entry.CheckEntry (frozen dataclass: name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = "", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object); SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.
TicketChecks (bootstrap_harness.checks.ticket_checks) gains entries: List[CheckEntry]: a check whose exit code is 124 (CheckCommands.TIMED_OUT_CODE) is recorded as TIMED_OUT and stays a failure.

### <a id="k04"></a>K04: Tests: checks.py --page prints one page of the verdict file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/harness/checks/verdicts/test_verdict_page_command.py`

**Done when:** uv run --all-packages pytest --collect-only -q tests/harness/checks/verdicts/test_verdict_page_command.py collects the tests, or fails only on importing modules the interface names that are not written yet, which is reported.

**Brief:**

Write the tests, written before the code, for the command that reads the verdict file in pages: `python3 .claude/scripts/tickets/checks.py --ticket <ID> --page <offset> [--page-size <chars>]`. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 2 and 3: read in pages with an offset and a size, and the same file gives the same routes. Also D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): without --page, checks.py is unchanged. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Create tests/harness/checks/verdicts/test_verdict_page_command.py with one class TestVerdictPageCommand. Build ChecksCommand(), then set command.verdict_file = VerdictFile(tmp_path), so the test never reads the real repository's tickets. Write a verdict file with VerdictFile(tmp_path).write(...) from CheckEntry values. Call command.handle([...]) and read stdout and stderr with capsys. Use no mocks.

Cover:
- --page 0 prints the page as one JSON line, equal to VerdictFile(tmp_path).page(ticket, 0), and returns 0. It runs no check and writes no evidence file.
- --page-size N is passed as size_chars.
- Following next_offset with --page gives every check once.
- No verdict file, or an offset past total, returns 1 with the error on stderr and nothing on stdout.
- A non-integer --page or --page-size, or a malformed ticket ID, prints the usage on stderr and returns 2.
- PAGE_OPTION is '--page' and PAGE_SIZE_OPTION is '--page-size'.

The only expected collection error is the import of modules the interface names that are not written yet.

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.commands.checks_command, class ChecksCommand(HarnessCommand):
  New ClassVars: PAGE_OPTION: ClassVar[str] = "--page"; PAGE_SIZE_OPTION: ClassVar[str] = "--page-size".
  New attribute: verdict_file: VerdictFile   # VerdictFile() on CheckRepository.ROOT, set in __init__; tests replace it
  def handle(self, argv: List[str]) -> int
    - "--ticket &lt;ID> --page &lt;offset> [--page-size &lt;chars>]": runs no check, touches no tree; prints json.dumps(self.verdict_file.page(ticket, offset, size_chars)) as one stdout line and returns 0 (size_chars None when --page-size is absent). SEVerdictFileError -> its message on stderr, nothing on stdout, returns 1. A ticket not matching CheckRepository.TICKET_ID, or a value of --page or --page-size that is not an integer -> USAGE on stderr, returns 2.
    - Without --page: as today (same printed JSON verdict, same exit codes 0/1/2), but self.verdict_file.clear(ticket) runs once the ticket is valid and before any check, so a killed run leaves no verdict of an earlier run.

Module bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:
  FILE_NAME = "verdict.json"; PAGE_SIZE_CHARS = 20000
  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None
  path(self, ticket: str) -> Path   # repository/docs/tickets/&lt;ID>/tests-evidences/verdict.json
  clear(self, ticket: str) -> None
  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path
  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError
  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object   # {"ticket", "passed", "offset", "size_chars", "total", "next_offset", "checks"}; raises SEVerdictFileError for offset &lt; 0, offset > total, size_chars &lt; 1, or a missing/unreadable file
  routes(self, ticket: str) -> List[JsonTypes.Object]

Models: CheckStatus (bootstrap_harness.checks.models.check_status, StrEnum: "passed", "failed", "skipped", "timed-out"), CheckEntry (bootstrap_harness.checks.models.check_entry, frozen dataclass: name, command, exit_code: Optional[int], status: CheckStatus, output, reason = "", failures = ()), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.

### <a id="k05"></a>K05: Tests: ticket-run.js routes the verify failures from the verdict file's pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py`

**Done when:** uv run --all-packages pytest --collect-only -q tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py collects the tests (the workflow change is not written yet, so they may fail when run, which is reported).

**Brief:**

Write the tests, written before the code, showing that ticket-run.js routes every Verify failure from the verdict file, read in pages through checks.py --page, and no longer from the verifier agent's printed report. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 2 to 4, and REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): each failure reaches the task that owns its file. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: when the file cannot be read, the run behaves as today. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Create tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py with one class TestVerdictPagesRouting. Use the simulator of tests/harness/workflows/helpers.py: simulate, gate_commands, step, calls_of and TICKET = 'T9.99', as tests/harness/workflows/offenders/test_offender_routing.py does. A page is given as the output of the command key 'checks.py --ticket T9.99 --page &lt;offset>'; a list of steps answers each run in turn. Use two tasks owning different files (K01 test-writer, K02 implementer).

Cover:
- The verifier reports a failure on a wrong file (or reports passed), and the page says K02's file failed. The fixer prompt of the fix round names K02's file from the page, not the verifier's file.
- next_offset 1 leads to a second runner step with '--page 1'. The failures of both pages reach their owners in the same round.
- A page whose checks hold a 'timed-out' or 'failed' check is never a pass, even if the page's passed says true and the verifier says passed.
- A 'skipped' check is reported among not_applicable, never as a failure.
- When the page command prints nothing (the simulator's default), the verifier's report decides, as today, and the log 'Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)' is written.
- When the file is read, a log starting 'Verify: routed from verdict.json' is written.
- The same pages given twice give the same fixer prompts.

Interface (the tests and the code meet on it): In .claude/workflows/ticket-run.js (no Python module):
- New constant VERDICT_PAGES_MAX = 50, and new top-level functions async function verdictFromFile(phaseName) (returns the verdict read from the file, or null) and async function verify(label, phaseName) (calls the verifier agent with verifyPrompt() and the label, then verdictFromFile; returns the file's verdict when it reads, else the verifier's report).
- verify is called where the verifier ran before: label `verifier round ${round + 1}` in phase 'Verify' and `verifier after review ${round + 1}` in phase 'Review' (labels unchanged).
- verdictFromFile reads page after page. Each page is one runner step through runExactly(HOME, ...), running exactly `python3 .claude/scripts/tickets/checks.py --ticket ${ID} --page ${offset}`, label `verdict page ${offset}`, the same phase. It starts at offset 0 and follows next_offset until it is null, at most VERDICT_PAGES_MAX pages.
- A page is the JSON line {"ticket", "passed", "offset", "size_chars", "total", "next_offset" (int or null), "checks": [{"name", "command", "exit_code", "status" ("passed"|"failed"|"skipped"|"timed-out"), "output", "reason", "failures": [{"check", "file", "detail", "environment"}]}]}.
- The file reads when every page exits 0, its output parses (jsonOf) as an object with a checks array, and next_offset is null or greater than offset. Its verdict is then:
  - passed: the first page's passed === true and no check has status 'failed' or 'timed-out';
  - failures: every check's failures, in page and check order;
  - not_applicable: `${name}: ${reason}` for each 'skipped' check.
  It is logged as `Verify: routed from verdict.json, <n> failure(s) in <p> page(s) (REQ-T06-12)`.
- Otherwise null is returned, the verifier's report is used as today, and the log is exactly `Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)`.
- Fix rounds (offendersOf, ownersOf), the environment detection and the final status all use the verdict verify returns.

### <a id="k06"></a>K06: Tests: the last worktree of each task not integrated is kept

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py`

**Done when:** uv run --all-packages pytest --collect-only -q tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py collects the tests, or fails only on importing bootstrap_harness.tickets.cleanup.task_worktrees (not written yet), which is reported.

**Brief:**

Write the tests, written before the code, for TaskWorktrees. After a killed run, it keeps the last worker worktree of each task that is not integrated, and lets the others be removed. Applies REQ-T06-11 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), criterion 4: kept and listed, removed once the task is integrated. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: every other verdict is unchanged. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), TKT-25 and TKT-27.

Create tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py with one class TestCleanupTaskWorktrees. tests/harness/tickets/ is at 5 of 5 files, hence the new sub-folder; no __init__.py. Use a real git repository in tmp_path, with no mocks:
- git init with a commit;
- worker worktrees made with `git worktree add -b worktree-wf_0a1b2c-3d4-<n> <path>`;
- the marker `<git dir of the worktree>/erp-ticket` holding the ticket ID (what ticket_tree.py start writes), its mtime set with os.utime to order the worktrees;
- the ticket's state `.git/erp/<ID>/state.json`, {"ticket", "integrated": [...], "tree": ""};
- hand-off records `.git/erp/<ID>/{pending,applied,refused}/*.json` holding {"task", "worktree", "branch"}.
Build BranchVerdict values directly (bootstrap_harness.github.branches.models.branch_verdict, BranchKind.MERGED for a deletable worker branch) with their worktree.

Cover:
- ticket_of reads the marker, and returns None without it or for a value that is no ticket ID.
- task_of finds the task through a record naming the worktree or the branch, in pending, applied or refused, and returns None when no record names it.
- keep, for one open ticket:
  - The two worktrees of task K03 (not integrated): only the newer becomes BranchKind.OPEN, with a reason starting with KEPT_PREFIX and naming the ticket and K03, own_kind MERGED and the same worktree. The older stays MERGED.
  - A worktree of an integrated task stays MERGED.
  - A worktree whose task no record names is kept as 'task unknown'.
  - A worktree of a ticket that is not open, one with no marker, a remote branch, a folder verdict and a non-worker branch are unchanged.
  - A newest worktree already OPEN (in use) keeps its verdict, and the older ones stay deletable.
  - The list keeps its length and order.
- kept returns only the verdicts kept, in order.
- keep run twice gives the same result.

The only expected collection error is the import of the module the interface names, not written yet.

Interface (the tests and the code meet on it): Module bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):
  class TaskWorktrees:
    KEPT_PREFIX: ClassVar[str] = "the last worktree of a task not integrated"
    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (TicketStates.PENDING, TicketStates.APPLIED, TicketStates.REFUSED)   # ("pending", "applied", "refused")
    def __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None   # states defaults to TicketStates(self.git)
    def ticket_of(self, worktree: Path) -> Optional[str]
        # the stripped text of self.git.git_dir(worktree) / WorkerTree.TICKET_FILE ("erp-ticket"); None when missing, unreadable or not matching TicketStates.TICKET_PATTERN
    def task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]
        # the "task" of the first hand-off record (*.json, sorted, folder by folder in HAND_OFF_FOLDERS of self.states.state_dir(main, ticket)) whose "worktree" resolves to worktree.resolve() or whose "branch" equals branch; None when none names it; an unreadable record is skipped with a warning
    def keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]
        # same length and order. Candidates: remote False, folder None, name starting with TicketHomes.WORKTREE_BRANCH_PREFIX ("worktree-"), worktree not None and an existing folder, ticket_of(worktree) in open_ids, and task_of(...) not in self.states.integrated_ids(self.states.load_state(main, ticket)).
        # Group by (ticket, task), or by (ticket, worktree.resolve()) when the task is None. The last of a group has the latest mtime of its erp-ticket marker (ties: the greater str(worktree)).
        # When the last is deletable, it is replaced by BranchVerdict(name, BranchKind.OPEN, f"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated", remote=False, worktree=its worktree, own_kind=its former kind). Every other verdict is returned unchanged.
    def kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]
        # the verdicts whose reason starts with KEPT_PREFIX, in order
  Raises: nothing.
  Uses: TicketGit.git_dir(top: Path) -> Path (bootstrap_harness.tickets.tree.git.ticket_git); TicketStates (bootstrap_harness.tickets.tree.state.ticket_states: state_dir, load_state, integrated_ids, TICKET_PATTERN, PENDING, APPLIED, REFUSED); WorkerTree.TICKET_FILE (bootstrap_harness.tickets.tree.work.worker_tree); TicketHomes.WORKTREE_BRANCH_PREFIX; BranchVerdict (bootstrap_harness.github.branches.models.branch_verdict: name, kind, reason, remote=False, worktree=None, folder=None, own_kind=None; deletable property); BranchKind (bootstrap_harness.github.branches.models.branch_kind).

### <a id="k07"></a>K07: Tests: prune and sync keep and list the last worktree of each task

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/harness/tickets/cleanup/test_cleanup_branch_verdicts.py`

**Done when:** uv run --all-packages pytest --collect-only -q tests/harness/tickets/cleanup/test_cleanup_branch_verdicts.py collects the tests, or fails only on importing bootstrap_harness.tickets.cleanup.task_worktrees (not written yet), which is reported.

**Brief:**

Write the tests, written before the code, showing that the cleanup of tickets.py prune and sync goes through BranchVerdicts. It keeps the last worktree of each task not integrated, lists it, and removes the others. Applies REQ-T06-11 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), criterion 4. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: every other branch is judged and deleted as today. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), TKT-25 and TKT-27.

Create tests/harness/tickets/cleanup/test_cleanup_branch_verdicts.py with one class TestCleanupBranchVerdicts. Use a real git repository in tmp_path, as tests/harness/branches/test_branch_verdicts.py and tests/harness/tickets/sync/ build theirs; read them and reuse their helpers by full path. No unittest.mock.

Set up an open ticket: its `.git/erp/<ID>/state.json`, and whatever TicketLedger.open_tickets reads. Add finished worker worktrees from `git worktree add -b worktree-wf_0a1b2c-3d4-<n>`, each with the marker `<git dir>/erp-ticket` and ordered mtimes, and hand-off records `.git/erp/<ID>/{pending,applied,refused}/*.json` naming task and worktree. Use a BranchPrinter writing to captured streams, or capsys.

Cover:
- verdicts(main, fetch=False) gives the newest worktree of a task not integrated BranchKind.OPEN, with a reason starting with TaskWorktrees.KEPT_PREFIX. The older worktree of that task, and the worktree of an integrated task, stay deletable.
- clean(main, verdicts, dry_run=False):
  - It prints one line '📌 &lt;worktree> kept: &lt;reason>' per kept worktree.
  - The kept worktree and its branch still exist.
  - The others are removed after the backup, as today.
- A dry run lists the kept worktrees and removes nothing.
- A worker worktree of a ticket that is not open is removed as today.
- BranchVerdicts(done) and BranchVerdicts() still build: keeper is an optional argument before logger.

The only expected collection error is the import of the module the interface names, not written yet.

Interface (the tests and the code meet on it): Module bootstrap_harness.tickets.cleanup.branch_verdicts, class BranchVerdicts:
  def __init__(self, done: Optional[DoneTickets] = None, classifier: Optional[BranchClassifier] = None, printer: Optional[BranchPrinter] = None, cleaner: Optional[BranchCleaner] = None, keeper: Optional[TaskWorktrees] = None, logger: Optional[Logger] = None) -> None   # new attribute keeper = keeper if keeper else TaskWorktrees()
  def verdicts(self, main: Path, fetch: bool) -> Tuple[str, List[BranchVerdict]]
      # as today, then returns (ref, self.keeper.keep(main, verdicts, open_ids)), where open_ids = set(ledger.open_tickets(main)) is read once and also given to the classifier
  def show(self, verdicts: List[BranchVerdict], ref: str) -> None   # unchanged
  def clean(self, main: Path, verdicts: List[BranchVerdict], dry_run: bool) -> None
      # first self.printer.out(f"📌 {verdict.worktree} kept: {verdict.reason}") for each verdict of self.keeper.kept(verdicts), dry run or not; then self.cleaner.clean(main, verdicts, dry_run) as today (a kept verdict is BranchKind.OPEN, so it is never deleted)

Module bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):
  class TaskWorktrees:
    KEPT_PREFIX: ClassVar[str] = "the last worktree of a task not integrated"
    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = ("pending", "applied", "refused")
    __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None
    ticket_of(self, worktree: Path) -> Optional[str]   # &lt;git dir>/erp-ticket
    task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]   # from hand-off records
    keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]
        # the last worker worktree (latest erp-ticket mtime) of each (ticket, task) of an open ticket whose task is not integrated (a worktree with no known task is its own group) becomes BranchVerdict(name, BranchKind.OPEN, f"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated", remote=False, worktree=..., own_kind=former kind) when it was deletable; every other verdict unchanged, same order
    kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]   # reason starts with KEPT_PREFIX

### <a id="k08"></a>K08: Models of the verdict file: CheckStatus, CheckEntry, SEVerdictFileError

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K02](#k02) | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/checks/models/check_status.py`
- `.claude/scripts/bootstrap_harness/checks/models/check_entry.py`
- `.claude/scripts/bootstrap_harness/checks/models/exceptions/se_verdict_file_error.py`
- `.claude/scripts/bootstrap_harness/checks/models/exceptions/__init__.py`

**Done when:** uv run --all-packages pytest -q tests/harness/checks/verdicts/test_verdict_entries.py -k 'entry or status' -n 2 passes for the CheckEntry and CheckStatus cases; uv run ruff check and uv run ruff format --check on the four files print no error; uv run pytest tests/harness/checks -n 2 still passes for the tests that existed before.

**Brief:**

Create the data holders of the done check's verdict file, in the bootstrap harness (D34, docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1 and 4: each check's name, command, exit code, status and output path, and a skipped or timed-out check with its own status.

Follow AGENT.md 'Harness code':
- standard library only, no Pydantic;
- @dataclass(frozen=True) data holders, one class per file;
- a Google docstring on every class and method, and no module docstring;
- typing from typing (Optional, Tuple, Dict, Union), never '|'.
Follow the precedent files:
- the enum as bootstrap_harness/github/branches/models/branch_kind.py writes BranchKind (@unique StrEnum in its own file, with members under Attributes:);
- the exception as checks/models/exceptions/se_clean_tree_error.py writes SECleanTreeError, one file, with the package __init__.py re-exporting it in its sorted __all__.
Enum values are kebab-case (D38): 'timed-out'.

Files:
- .claude/scripts/bootstrap_harness/checks/models/check_status.py
- .claude/scripts/bootstrap_harness/checks/models/check_entry.py
- .claude/scripts/bootstrap_harness/checks/models/exceptions/se_verdict_file_error.py
- .claude/scripts/bootstrap_harness/checks/models/exceptions/__init__.py (add the export)

The tests of tests/harness/checks/verdicts/test_verdict_entries.py and test_verdict_file.py use these modules; the parts of those tests about TicketChecks and VerdictFile pass once their own tasks are done.

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):
  @unique class CheckStatus(StrEnum): PASSED = "passed"; FAILED = "failed"; SKIPPED = "skipped"; TIMED_OUT = "timed-out".

Module bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):
  @dataclass(frozen=True) class CheckEntry:
    name: str
    command: str
    exit_code: Optional[int]
    status: CheckStatus
    output: str            # path of the check's full output, relative to the repository, POSIX; "" when none
    reason: str = ""
    failures: Tuple[Dict[str, Union[str, bool]], ...] = ()   # this check's failures, each {"check", "file", "detail", "environment"}
    @property passed(self) -> bool                  # True only when status is CheckStatus.PASSED
    def to_json(self) -> JsonTypes.Object           # {"name", "command", "exit_code" (int or None), "status" (the enum's value string), "output", "reason", "failures": [dict(f) for f in failures]}
  (JsonTypes from bootstrap_harness.models.json_types.)

Package bootstrap_harness.checks.models.exceptions: __init__.py re-exports, in its sorted __all__, SECleanTreeError, SEConventionRulesError, SEDevelopConflictError, SESlotWaitError and the new
  class SEVerdictFileError(Exception)   # .claude/scripts/bootstrap_harness/checks/models/exceptions/se_verdict_file_error.py: raised when the verdict file of the done check cannot be read, or a page of it is out of range

### <a id="k14"></a>K14: TaskWorktrees: keep the last worktree of each task not integrated

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py`

**Done when:** uv run pytest tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py -n 2 passes; uv run ruff check and uv run ruff format --check on task_worktrees.py print no error.

**Brief:**

Create TaskWorktrees in .claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py. Among the branch verdicts of the cleanup, it keeps the last worker worktree of each task of an open ticket that is not integrated, so that a killed run's work is never lost. It lets the older ones, and those of integrated tasks, be removed as today. Applies REQ-T06-11 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), criterion 4 (measure: tasks not integrated whose last worktree is lost, 0). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: every verdict it does not keep is returned unchanged. TKT-25 and TKT-27; this is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Follow AGENT.md 'Harness code':
- standard library only;
- Google docstrings everywhere, with the class Notes: saying why (REQ-T06-11), that a worktree whose task no hand-off record names is kept on its own, and that 'last' is the latest erp-ticket marker;
- DEBUG logs for decisions, INFO for each worktree kept, WARNING for an unreadable hand-off record;
- encoding='utf-8'.
Import WorkerTree.TICKET_FILE rather than repeating 'erp-ticket'.

The tests are tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py (K06).

Interface (the tests and the code meet on it): Module bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):
  class TaskWorktrees:
    KEPT_PREFIX: ClassVar[str] = "the last worktree of a task not integrated"
    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (TicketStates.PENDING, TicketStates.APPLIED, TicketStates.REFUSED)   # ("pending", "applied", "refused")
    def __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None   # states defaults to TicketStates(self.git)
    def ticket_of(self, worktree: Path) -> Optional[str]
        # the stripped text of self.git.git_dir(worktree) / WorkerTree.TICKET_FILE ("erp-ticket"); None when missing, unreadable or not matching TicketStates.TICKET_PATTERN
    def task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]
        # the "task" of the first hand-off record (*.json, sorted, folder by folder in HAND_OFF_FOLDERS of self.states.state_dir(main, ticket)) whose "worktree" resolves to worktree.resolve() or whose "branch" equals branch; None when none names it; an unreadable record is skipped with a warning
    def keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]
        # same length and order. Candidates: remote False, folder None, name starting with TicketHomes.WORKTREE_BRANCH_PREFIX ("worktree-"), worktree not None and an existing folder, ticket_of(worktree) in open_ids, and task_of(...) not in self.states.integrated_ids(self.states.load_state(main, ticket)).
        # Group by (ticket, task), or by (ticket, worktree.resolve()) when the task is None. The last of a group has the latest mtime of its erp-ticket marker (ties: the greater str(worktree)).
        # When the last is deletable, it is replaced by BranchVerdict(name, BranchKind.OPEN, f"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated", remote=False, worktree=its worktree, own_kind=its former kind). Every other verdict is returned unchanged.
    def kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]
        # the verdicts whose reason starts with KEPT_PREFIX, in order
  Raises: nothing.
  Uses: TicketGit.git_dir(top: Path) -> Path (bootstrap_harness.tickets.tree.git.ticket_git); TicketStates (bootstrap_harness.tickets.tree.state.ticket_states: state_dir, load_state, integrated_ids, TICKET_PATTERN, PENDING, APPLIED, REFUSED); WorkerTree.TICKET_FILE (bootstrap_harness.tickets.tree.work.worker_tree); TicketHomes.WORKTREE_BRANCH_PREFIX; BranchVerdict (bootstrap_harness.github.branches.models.branch_verdict: name, kind, reason, remote=False, worktree=None, folder=None, own_kind=None; deletable property); BranchKind (bootstrap_harness.github.branches.models.branch_kind).

### <a id="k09"></a>K09: TicketChecks records an entry with its status for each check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K01](#k01), [K08](#k08) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/checks/ticket_checks.py`

**Done when:** uv run pytest tests/harness/checks -n 2 passes (test_verdict_entries.py included, and every test that existed before); uv run ruff check and uv run ruff format --check on .claude/scripts/bootstrap_harness/checks/ticket_checks.py print no error.

**Brief:**

Make TicketChecks (.claude/scripts/bootstrap_harness/checks/ticket_checks.py) record one CheckEntry per check: its name, its command, its exit code, its status and the path of its full output. A check that times out gets its own status, and is never a pass. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1 and 4, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): failures, passed, not_applicable, the evidence files and every return value stay exactly as today. This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Follow AGENT.md 'Harness code':
- standard library only;
- update the class docstring's Attributes: with the two new attributes;
- lazy log arguments;
- 'timed out' is decided only by the exit code CheckCommands.TIMED_OUT_CODE (124), as CheckCommands.run returns it.

The tests are in tests/harness/checks/verdicts/test_verdict_entries.py (K01). The existing tests of tests/harness/checks must pass unchanged.

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.ticket_checks, class TicketChecks: constructor (ticket, root=None, changed=None, runner=None, repository=None, logger=None) and every existing method keep their signatures and their effect on failures, passed, not_applicable and the evidence files. New attributes:
  entries: List[CheckEntry]                   # one per recorded check, in order
  outputs: Dict[str, Tuple[str, str]]         # check name -> (command as its evidence shows it, evidence path relative to the repository: f"docs/tickets/{ticket}/tests-evidences/{slug}.txt")
Behaviour:
  save(name: str, command: str, context: str, out: str) -> None   also sets outputs[name].
  judge(name: str, code: int, out: str, file: str, route: bool = True, blame_environment: bool = False) -> bool   appends CheckEntry(name, command=outputs[name][0] or "", exit_code=code, status=PASSED when code == 0, TIMED_OUT when code == CheckCommands.TIMED_OUT_CODE (124), else FAILED, output=outputs[name][1] or "", reason="", failures=the failures this call appended, in order). Its return and its failures are as today: a timed-out check is a failure, never in passed.
  check(name: str, command: List[str], file: str, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None, route: bool = True) -> bool   unchanged; its entry comes from judge.
  record(name: str, out: str, problems: List[Tuple[str, str]]) -> bool   appends CheckEntry(name, command=f"# {name}", exit_code=None, status=PASSED if no problem else FAILED, output=its evidence path, failures=the failures it appended).
  skip(name: str, reason: str) -> None   appends CheckEntry(name, command="", exit_code=None, status=SKIPPED, output="", reason=reason, failures=()); not_applicable gets f"{name}: {reason}" as today.
Raises: nothing new.

Models used (bootstrap_harness.checks.models.check_status.CheckStatus: PASSED "passed", FAILED "failed", SKIPPED "skipped", TIMED_OUT "timed-out"; bootstrap_harness.checks.models.check_entry.CheckEntry: frozen dataclass name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = "", failures: Tuple[Dict[str, Union[str, bool]], ...] = (), passed property, to_json() -> JsonTypes.Object).

### <a id="k10"></a>K10: VerdictFile: write, clear, read in pages and route the done check's verdict

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py`

**Done when:** uv run pytest tests/harness/checks/verdicts/test_verdict_file.py -n 2 passes; uv run ruff check and uv run ruff format --check on the file print no error.

**Brief:**

Create VerdictFile in .claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py. It is the done check's one verdict file, docs/tickets/&lt;ID>/tests-evidences/verdict.json beside the full outputs it points to. It is written whole, read in pages that never cut a check in two, and gives the same routes each time it is read. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1 to 4, and REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Follow AGENT.md 'Harness code':
- standard library and json only;
- encoding='utf-8';
- a Google docstring on every method;
- log at ERROR just before each raise of SEVerdictFileError (from bootstrap_harness.checks.models.exceptions), with the cause kept ('from error');
- the messages one sentence per line, as the exception-and-log-messages skill says;
- the page size is a ClassVar named with its unit (PAGE_SIZE_CHARS).
Write the file deterministically (json.dumps(..., indent=1) + newline, no timestamp), so that the same input gives the same bytes. Write the Notes: of the class docstring to say why the file exists: a verdict printed on screen is cut when it is long (REQ-T06-12).

The tests are tests/harness/checks/verdicts/test_verdict_file.py (K02).

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.verdicts.verdict_file (.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py):
  class VerdictFile:
    FILE_NAME: ClassVar[str] = "verdict.json"
    PAGE_SIZE_CHARS: ClassVar[int] = 20000
    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # repository defaults to CheckRepository.ROOT
    def path(self, ticket: str) -> Path   # repository / "docs" / "tickets" / ticket / "tests-evidences" / "verdict.json"
    def clear(self, ticket: str) -> None   # deletes the file when present, nothing otherwise
    def write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path
        # writes json.dumps(document, indent=1) + "\n" in utf-8, folders created; document = {"ticket": ticket, "passed": bool(verdict.get("passed")) and every entry's status is PASSED or SKIPPED, "checks": [e.to_json() for e in entries]} plus "reused": verdict["reused"] when the verdict has that key. Same input -> byte-identical file. Returns the path.
    def read(self, ticket: str) -> JsonTypes.Object
        # Raises SEVerdictFileError when the file is missing, is not JSON, or is not an object with a "checks" list.
    def page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object
        # {"ticket", "passed", "offset", "size_chars", "total", "next_offset" (int or None), "checks": [...]}; size_chars None -> PAGE_SIZE_CHARS. Whole checks from offset while the sum of len(json.dumps(check)) stays &lt;= size_chars, at least one check when offset &lt; total (a bigger check is alone, never cut). next_offset = offset + len(checks) when &lt; total, else None; offset == total -> checks [] and next_offset None.
        # Raises SEVerdictFileError for offset &lt; 0, offset > total, size_chars &lt; 1, or as read().
    def routes(self, ticket: str) -> List[JsonTypes.Object]
        # every failure of every check, in file order, each as written ({"check", "file", "detail", "environment"}); the same file gives the same list. Raises SEVerdictFileError as read().

Models used: CheckEntry (bootstrap_harness.checks.models.check_entry: frozen dataclass name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = "", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object), CheckStatus (bootstrap_harness.checks.models.check_status: PASSED "passed", FAILED "failed", SKIPPED "skipped", TIMED_OUT "timed-out"), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions, CheckRepository.ROOT (bootstrap_harness.checks.check_repository), JsonTypes (bootstrap_harness.models.json_types).

### <a id="k15"></a>K15: BranchVerdicts keeps and lists the last worktree of each task in prune and sync

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/cleanup/branch_verdicts.py`

**Done when:** uv run pytest tests/harness/tickets tests/harness/branches -n 2 passes (test_cleanup_branch_verdicts.py and every test that existed before); uv run ruff check and uv run ruff format --check on branch_verdicts.py print no error.

**Brief:**

Wire TaskWorktrees into BranchVerdicts (.claude/scripts/bootstrap_harness/tickets/cleanup/branch_verdicts.py), the branch verdicts used by `tickets.py prune` and by `sync` at session start. verdicts() keeps the last worktree of each task not integrated, and clean() lists each kept worktree before deleting the others after the backup, as today. Applies REQ-T06-11 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), criterion 4: kept and listed. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: every other branch is judged and deleted as today. TKT-25 and TKT-27; this is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Follow AGENT.md 'Harness code': update the class docstring (Attributes: keeper; Notes: the kept worktrees, REQ-T06-11). The existing callers, BranchVerdicts(self.rule.done) in tickets_command.py and BranchVerdicts() in branch_sync.py, must work unchanged.

The tests are tests/harness/tickets/cleanup/test_cleanup_branch_verdicts.py (K07); the existing tests of tests/harness/branches and tests/harness/tickets must pass unchanged.

Interface (the tests and the code meet on it): Module bootstrap_harness.tickets.cleanup.branch_verdicts, class BranchVerdicts:
  def __init__(self, done: Optional[DoneTickets] = None, classifier: Optional[BranchClassifier] = None, printer: Optional[BranchPrinter] = None, cleaner: Optional[BranchCleaner] = None, keeper: Optional[TaskWorktrees] = None, logger: Optional[Logger] = None) -> None   # new attribute keeper = keeper if keeper else TaskWorktrees()
  def verdicts(self, main: Path, fetch: bool) -> Tuple[str, List[BranchVerdict]]
      # as today, then returns (ref, self.keeper.keep(main, verdicts, open_ids)), where open_ids = set(ledger.open_tickets(main)) is read once and also given to the classifier
  def show(self, verdicts: List[BranchVerdict], ref: str) -> None   # unchanged
  def clean(self, main: Path, verdicts: List[BranchVerdict], dry_run: bool) -> None
      # first self.printer.out(f"📌 {verdict.worktree} kept: {verdict.reason}") for each verdict of self.keeper.kept(verdicts), dry run or not; then self.cleaner.clean(main, verdicts, dry_run) as today (a kept verdict is BranchKind.OPEN, so it is never deleted)

Module bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):
  class TaskWorktrees:
    KEPT_PREFIX: ClassVar[str] = "the last worktree of a task not integrated"
    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = ("pending", "applied", "refused")
    __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None
    ticket_of(self, worktree: Path) -> Optional[str]   # &lt;git dir>/erp-ticket
    task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]   # from hand-off records
    keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]
        # the last worker worktree (latest erp-ticket mtime) of each (ticket, task) of an open ticket whose task is not integrated (a worktree with no known task is its own group) becomes BranchVerdict(name, BranchKind.OPEN, f"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated", remote=False, worktree=..., own_kind=former kind) when it was deletable; every other verdict unchanged, same order
    kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]   # reason starts with KEPT_PREFIX

### <a id="k11"></a>K11: TicketVerifier writes the verdict file on every path

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K09](#k09), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/checks/ticket_verifier.py`

**Done when:** uv run pytest tests/harness/checks -n 2 passes (test_verdict_written.py and every test that existed before); uv run ruff check and uv run ruff format --check on ticket_verifier.py print no error.

**Brief:**

Make TicketVerifier (.claude/scripts/bootstrap_harness/checks/ticket_verifier.py) write the done check's verdict file whichever path the check takes: the checks run (run_checks), changes that do not merge onto develop (conflict_checks), or a reused verdict (reused_checks). The verdict it returns, which checks.py prints, keeps the same keys and values as today. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1, 4 and 5, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Follow AGENT.md 'Harness code':
- update the class docstring (Attributes:, and Notes: on the file);
- lazy logs, with INFO for the file written;
- standard library only.

The tests are tests/harness/checks/verdicts/test_verdict_written.py (K03); the existing tests of tests/harness/checks must still pass unchanged.

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.ticket_verifier, class TicketVerifier:
  def __init__(self, runner: Optional[CheckCommands] = None, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # unchanged; new attribute verdict_file: VerdictFile = VerdictFile(self.repository)
  def write_verdict(self, checks: TicketChecks, verdict: JsonTypes.Object, entries: Optional[List[CheckEntry]] = None) -> Path
      # returns self.verdict_file.write(checks.ticket, verdict, entries if entries is not None else checks.entries)
  def run_checks(self, ticket: str, base: str, changed: List[str], root: Path, onto: Optional[CheckBase] = None) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning
  def conflict_checks(self, ticket: str, onto: CheckBase, files: List[str]) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning
  def reused_checks(self, ticket: str, recorded: JsonTypes.Object, root: Optional[Path] = None) -> JsonTypes.Object
      # return unchanged (with "reused"); writes the file with entries: for each reused passed check name CheckEntry(name, "", None, CheckStatus.PASSED, "", reason=f"reused from the verdict of {at}"), then for each recorded not_applicable string a CheckEntry(name before the first ": ", "", None, CheckStatus.SKIPPED, "", reason after it; the whole string as name and "" as reason when there is no ": "), then checks.entries.
  def verdict_of(self, checks: TicketChecks) -> JsonTypes.Object   # unchanged: {"passed", "failures", "not_applicable", "passed_checks"}

Module bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:
  FILE_NAME = "verdict.json"; PAGE_SIZE_CHARS = 20000
  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None
  path(self, ticket: str) -> Path   # repository/docs/tickets/&lt;ID>/tests-evidences/verdict.json
  clear(self, ticket: str) -> None
  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path   # {"ticket", "passed" (verdict passed and every entry PASSED or SKIPPED), "checks": [e.to_json()], "reused" when the verdict has it}
  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError
  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object
  routes(self, ticket: str) -> List[JsonTypes.Object]

Models: bootstrap_harness.checks.models.check_status.CheckStatus (StrEnum: PASSED "passed", FAILED "failed", SKIPPED "skipped", TIMED_OUT "timed-out"); bootstrap_harness.checks.models.check_entry.CheckEntry (frozen dataclass: name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = "", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object); SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.
TicketChecks (bootstrap_harness.checks.ticket_checks) gains entries: List[CheckEntry]: a check whose exit code is 124 (CheckCommands.TIMED_OUT_CODE) is recorded as TIMED_OUT and stays a failure.

### <a id="k12"></a>K12: checks.py --page reads the verdict file in pages, and a run clears the old one

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/checks/commands/checks_command.py`

**Done when:** uv run pytest tests/harness/checks -n 2 passes (test_verdict_page_command.py and every test that existed before); uv run ruff check and uv run ruff format --check on checks_command.py print no error.

**Brief:**

Extend ChecksCommand (.claude/scripts/bootstrap_harness/checks/commands/checks_command.py), the done check checks.py, in two ways:
- `--ticket <ID> --page <offset> [--page-size <chars>]` prints one page of the verdict file and runs no check.
- A normal run first clears the verdict file of an earlier run, so that a killed run never leaves an old verdict to be routed.
The command file .claude/scripts/tickets/checks.py is unchanged. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 2, 3 and 5. Also D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): without --page, the printed JSON verdict and the exit codes are those of today. This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Follow AGENT.md 'Harness code':
- the command parses its arguments as it does today (_option);
- a refusal it prints itself is logged at INFO;
- stdout holds only the JSON.
Update USAGE and the class docstring's Notes: to describe:
- the verdict file docs/tickets/&lt;ID>/tests-evidences/verdict.json;
- --page and --page-size;
- the page size of 20000 characters, where a page never cuts a check.

The tests are tests/harness/checks/verdicts/test_verdict_page_command.py (K04).

Interface (the tests and the code meet on it): Module bootstrap_harness.checks.commands.checks_command, class ChecksCommand(HarnessCommand):
  New ClassVars: PAGE_OPTION: ClassVar[str] = "--page"; PAGE_SIZE_OPTION: ClassVar[str] = "--page-size".
  New attribute: verdict_file: VerdictFile   # VerdictFile() on CheckRepository.ROOT, set in __init__; tests replace it
  def handle(self, argv: List[str]) -> int
    - "--ticket &lt;ID> --page &lt;offset> [--page-size &lt;chars>]": runs no check, touches no tree; prints json.dumps(self.verdict_file.page(ticket, offset, size_chars)) as one stdout line and returns 0 (size_chars None when --page-size is absent). SEVerdictFileError -> its message on stderr, nothing on stdout, returns 1. A ticket not matching CheckRepository.TICKET_ID, or a value of --page or --page-size that is not an integer -> USAGE on stderr, returns 2.
    - Without --page: as today (same printed JSON verdict, same exit codes 0/1/2), but self.verdict_file.clear(ticket) runs once the ticket is valid and before any check, so a killed run leaves no verdict of an earlier run.

Module bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:
  FILE_NAME = "verdict.json"; PAGE_SIZE_CHARS = 20000
  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None
  path(self, ticket: str) -> Path   # repository/docs/tickets/&lt;ID>/tests-evidences/verdict.json
  clear(self, ticket: str) -> None
  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path
  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError
  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object   # {"ticket", "passed", "offset", "size_chars", "total", "next_offset", "checks"}; raises SEVerdictFileError for offset &lt; 0, offset > total, size_chars &lt; 1, or a missing/unreadable file
  routes(self, ticket: str) -> List[JsonTypes.Object]

Models: CheckStatus (bootstrap_harness.checks.models.check_status, StrEnum: "passed", "failed", "skipped", "timed-out"), CheckEntry (bootstrap_harness.checks.models.check_entry, frozen dataclass: name, command, exit_code: Optional[int], status: CheckStatus, output, reason = "", failures = ()), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.

### <a id="k13"></a>K13: ticket-run.js routes every verify failure from the verdict file's pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `.claude/workflows/ticket-run.js`

**Done when:** uv run pytest tests/harness/workflows -n 2 passes (test_verdict_pages_routing.py and every test that existed before); node --check .claude/workflows/ticket-run.js exits 0.

**Brief:**

In .claude/workflows/ticket-run.js, after each verifier call, read the verdict file in pages with `checks.py --ticket <ID> --page <offset>` and route every failure from it, not from the verifier agent's printed report. This holds in the Verify loop and in the verify after review. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 2 to 4, and REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): the failures go to their owners through the existing offendersOf and ownersOf. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: when the file cannot be read (checks.py killed, a home without --page), the verifier's report is used exactly as today. This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Rules:
- Each page is one runner step through the existing runExactly (L-31, L-35: one command line from the home). The decision comes from the exit code and the parsed JSON, never from an agent's reading.
- Keep verifyPrompt and the VERDICT schema unchanged.
- Write a short comment above the new functions, as the file does for its other rules, naming REQ-T06-12.

The tests are tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py (K05). Every existing test of tests/harness/workflows must pass unchanged: in them the page command prints nothing, so the verifier's report decides.

Interface (the tests and the code meet on it): In .claude/workflows/ticket-run.js (no Python module):
- New constant VERDICT_PAGES_MAX = 50, and new top-level functions async function verdictFromFile(phaseName) (returns the verdict read from the file, or null) and async function verify(label, phaseName) (calls the verifier agent with verifyPrompt() and the label, then verdictFromFile; returns the file's verdict when it reads, else the verifier's report).
- verify is called where the verifier ran before: label `verifier round ${round + 1}` in phase 'Verify' and `verifier after review ${round + 1}` in phase 'Review' (labels unchanged).
- verdictFromFile reads page after page. Each page is one runner step through runExactly(HOME, ...), running exactly `python3 .claude/scripts/tickets/checks.py --ticket ${ID} --page ${offset}`, label `verdict page ${offset}`, the same phase. It starts at offset 0 and follows next_offset until it is null, at most VERDICT_PAGES_MAX pages.
- A page is the JSON line {"ticket", "passed", "offset", "size_chars", "total", "next_offset" (int or null), "checks": [{"name", "command", "exit_code", "status" ("passed"|"failed"|"skipped"|"timed-out"), "output", "reason", "failures": [{"check", "file", "detail", "environment"}]}]}.
- The file reads when every page exits 0, its output parses (jsonOf) as an object with a checks array, and next_offset is null or greater than offset. Its verdict is then:
  - passed: the first page's passed === true and no check has status 'failed' or 'timed-out';
  - failures: every check's failures, in page and check order;
  - not_applicable: `${name}: ${reason}` for each 'skipped' check.
  It is logged as `Verify: routed from verdict.json, <n> failure(s) in <p> page(s) (REQ-T06-12)`.
- Otherwise null is returned, the verifier's report is used as today, and the log is exactly `Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)`.
- Fix rounds (offendersOf, ownersOf), the environment detection and the final status all use the verdict verify returns.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: each check of TicketChecks is recorded as an entry with its status",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/checks/verdicts/test_verdict_entries.py"
    ],
    "brief": "Write the tests, written before the code, for the entries the done check records for its verdict file. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), acceptance criteria 1 and 4, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nCreate tests/harness/checks/verdicts/test_verdict_entries.py with one class TestVerdictEntries (tests/harness/checks/ is at 5 of 5 Python files, hence the new sub-folder; no __init__.py). Use real objects: TicketChecks(ticket, root=tmp_path, changed=[...], runner=RecordingCommands(code, out), repository=tmp_path) with the stand-in runner of tests/harness/checks/recording_commands.py (import it by its full path, tests.harness.checks.recording_commands). No unittest.mock. Name tests as sentences.\n\nCover:\n- check() of a passing command records one CheckEntry with status PASSED, exit_code 0, the command as the evidence shows it ('$ ' + the joined command), and output 'docs/tickets/<ID>/tests-evidences/<slug>.txt', a file that exists under the repository.\n- A failing command records status FAILED, its exit code, and the failures this check added (the same dicts as in checks.failures, in order).\n- A command that times out (exit code CheckCommands.TIMED_OUT_CODE, 124, output 'timed out after 900 s') records status TIMED_OUT, stays in checks.failures and never in checks.passed, and the method returns False.\n- record() with no problem records PASSED with exit_code None and command '# <name>'; with problems, FAILED with its failures.\n- skip(name, reason) records SKIPPED with exit_code None, an empty output, its reason and no failures, and not_applicable still holds '<name>: <reason>'.\n- passed, failures and not_applicable are exactly what they were before (today's behaviour, D47).\n- CheckEntry.passed is True only for PASSED; CheckEntry.to_json() holds name, command, exit_code, status (the value string, 'timed-out' for TIMED_OUT), output, reason and failures (a list).\n- CheckStatus values are 'passed', 'failed', 'skipped', 'timed-out'.\n\nThe code does not exist yet: the only expected collection error is the import of the modules the interface names.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):\n  @unique class CheckStatus(StrEnum): PASSED = \"passed\"; FAILED = \"failed\"; SKIPPED = \"skipped\"; TIMED_OUT = \"timed-out\".\n\nModule bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):\n  @dataclass(frozen=True) class CheckEntry:\n    name: str\n    command: str\n    exit_code: Optional[int]\n    status: CheckStatus\n    output: str            # path of the check's full output, relative to the repository, POSIX; \"\" when none\n    reason: str = \"\"       # why a skipped check does not apply, or a note\n    failures: Tuple[Dict[str, Union[str, bool]], ...] = ()   # this check's failures, each {\"check\", \"file\", \"detail\", \"environment\"}\n    @property passed(self) -> bool                  # True only when status is CheckStatus.PASSED\n    def to_json(self) -> JsonTypes.Object           # {\"name\", \"command\", \"exit_code\" (int or None), \"status\" (the enum's value string), \"output\", \"reason\", \"failures\": [dict(f) for f in failures]}\n  (JsonTypes from bootstrap_harness.models.json_types.)\n\nModule bootstrap_harness.checks.ticket_checks, class TicketChecks: constructor (ticket, root=None, changed=None, runner=None, repository=None, logger=None) and every existing method keep their signatures and their effect on failures, passed, not_applicable and the evidence files. New attributes:\n  entries: List[CheckEntry]                   # one per recorded check, in order\n  outputs: Dict[str, Tuple[str, str]]         # check name -> (command as its evidence shows it, evidence path relative to the repository: f\"docs/tickets/{ticket}/tests-evidences/{slug}.txt\")\nBehaviour:\n  save(name: str, command: str, context: str, out: str) -> None   also sets outputs[name].\n  judge(name: str, code: int, out: str, file: str, route: bool = True, blame_environment: bool = False) -> bool   appends CheckEntry(name, command=outputs[name][0] or \"\", exit_code=code, status=PASSED when code == 0, TIMED_OUT when code == CheckCommands.TIMED_OUT_CODE (124), else FAILED, output=outputs[name][1] or \"\", reason=\"\", failures=the failures this call appended, in order). Its return and its failures are as today: a timed-out check is a failure, never in passed.\n  check(name: str, command: List[str], file: str, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None, route: bool = True) -> bool   unchanged; its entry comes from judge.\n  record(name: str, out: str, problems: List[Tuple[str, str]]) -> bool   appends CheckEntry(name, command=f\"# {name}\", exit_code=None, status=PASSED if no problem else FAILED, output=its evidence path, failures=the failures it appended).\n  skip(name: str, reason: str) -> None   appends CheckEntry(name, command=\"\", exit_code=None, status=SKIPPED, output=\"\", reason=reason, failures=()); not_applicable gets f\"{name}: {reason}\" as today.\nRaises: nothing new.",
    "done_when": "uv run --all-packages pytest --collect-only -q tests/harness/checks/verdicts/test_verdict_entries.py collects the tests, or fails only on importing bootstrap_harness.checks.models.check_entry or check_status (not written yet), which is reported.",
    "interface": "Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):\n  @unique class CheckStatus(StrEnum): PASSED = \"passed\"; FAILED = \"failed\"; SKIPPED = \"skipped\"; TIMED_OUT = \"timed-out\".\n\nModule bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):\n  @dataclass(frozen=True) class CheckEntry:\n    name: str\n    command: str\n    exit_code: Optional[int]\n    status: CheckStatus\n    output: str            # path of the check's full output, relative to the repository, POSIX; \"\" when none\n    reason: str = \"\"       # why a skipped check does not apply, or a note\n    failures: Tuple[Dict[str, Union[str, bool]], ...] = ()   # this check's failures, each {\"check\", \"file\", \"detail\", \"environment\"}\n    @property passed(self) -> bool                  # True only when status is CheckStatus.PASSED\n    def to_json(self) -> JsonTypes.Object           # {\"name\", \"command\", \"exit_code\" (int or None), \"status\" (the enum's value string), \"output\", \"reason\", \"failures\": [dict(f) for f in failures]}\n  (JsonTypes from bootstrap_harness.models.json_types.)\n\nModule bootstrap_harness.checks.ticket_checks, class TicketChecks: constructor (ticket, root=None, changed=None, runner=None, repository=None, logger=None) and every existing method keep their signatures and their effect on failures, passed, not_applicable and the evidence files. New attributes:\n  entries: List[CheckEntry]                   # one per recorded check, in order\n  outputs: Dict[str, Tuple[str, str]]         # check name -> (command as its evidence shows it, evidence path relative to the repository: f\"docs/tickets/{ticket}/tests-evidences/{slug}.txt\")\nBehaviour:\n  save(name: str, command: str, context: str, out: str) -> None   also sets outputs[name].\n  judge(name: str, code: int, out: str, file: str, route: bool = True, blame_environment: bool = False) -> bool   appends CheckEntry(name, command=outputs[name][0] or \"\", exit_code=code, status=PASSED when code == 0, TIMED_OUT when code == CheckCommands.TIMED_OUT_CODE (124), else FAILED, output=outputs[name][1] or \"\", reason=\"\", failures=the failures this call appended, in order). Its return and its failures are as today: a timed-out check is a failure, never in passed.\n  check(name: str, command: List[str], file: str, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None, route: bool = True) -> bool   unchanged; its entry comes from judge.\n  record(name: str, out: str, problems: List[Tuple[str, str]]) -> bool   appends CheckEntry(name, command=f\"# {name}\", exit_code=None, status=PASSED if no problem else FAILED, output=its evidence path, failures=the failures it appended).\n  skip(name: str, reason: str) -> None   appends CheckEntry(name, command=\"\", exit_code=None, status=SKIPPED, output=\"\", reason=reason, failures=()); not_applicable gets f\"{name}: {reason}\" as today.\nRaises: nothing new.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the verdict file is written, read in pages and routed",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/checks/verdicts/test_verdict_file.py"
    ],
    "brief": "Write the tests, written before the code, for VerdictFile: the done check's one verdict file, its pages and its routes. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), acceptance criteria 1 to 4, and REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): every failure reaches its owner. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nCreate tests/harness/checks/verdicts/test_verdict_file.py with one class TestVerdictFile. Use VerdictFile(tmp_path) and CheckEntry values built in the test, with no mocks. Name tests as sentences, and use parametrize for cases of the same behaviour.\n\nCover:\n- write() makes docs/tickets/<ID>/tests-evidences/verdict.json under the repository and returns its path. Each check is in it with name, command, exit_code, status, output path, reason and failures.\n- passed in the file is False when the verdict says True but an entry is FAILED or TIMED_OUT (never a pass). It is True only when every entry is PASSED or SKIPPED and the verdict passed.\n- A skipped check and a timed-out check appear with the status 'skipped' and 'timed-out'.\n- 'reused' is copied when the verdict has it.\n- Writing the same input twice gives a byte-identical file.\n- clear() removes the file, and does nothing when there is none.\n- read() raises SEVerdictFileError when the file is missing, is not JSON, or has no checks list.\n- page() with many failing checks and a small size_chars:\n  - Every page holds whole checks, and the sum of len(json.dumps(check)) of a page's checks is at most size_chars, unless the page holds a single check.\n  - A check bigger than the page is alone on its page, never cut.\n  - Following next_offset from 0 until it is None gives every check once, in order.\n  - total counts the checks. offset == total gives an empty page with next_offset None.\n  - A negative offset, an offset past total, or size_chars < 1 raises SEVerdictFileError.\n  - Without size_chars, PAGE_SIZE_CHARS (20000) applies.\n- routes() returns every failure of every check in file order. Reading it twice gives the same routes, and they equal the failures gathered from the pages.\n\nThe only expected collection error is the import of modules the interface names that are not written yet.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):\n  @unique class CheckStatus(StrEnum): PASSED = \"passed\"; FAILED = \"failed\"; SKIPPED = \"skipped\"; TIMED_OUT = \"timed-out\".\n\nModule bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):\n  @dataclass(frozen=True) class CheckEntry:\n    name: str; command: str; exit_code: Optional[int]; status: CheckStatus; output: str; reason: str = \"\"; failures: Tuple[Dict[str, Union[str, bool]], ...] = ()\n    @property passed(self) -> bool                  # True only for CheckStatus.PASSED\n    def to_json(self) -> JsonTypes.Object           # {\"name\", \"command\", \"exit_code\", \"status\" (value string), \"output\", \"reason\", \"failures\": list of dicts}\n\nPackage bootstrap_harness.checks.models.exceptions (re-exports in a sorted __all__):\n  class SEVerdictFileError(Exception)   # in se_verdict_file_error.py: raised when the verdict file cannot be read or a page is out of range\n\nModule bootstrap_harness.checks.verdicts.verdict_file (.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py):\n  class VerdictFile:\n    FILE_NAME: ClassVar[str] = \"verdict.json\"\n    PAGE_SIZE_CHARS: ClassVar[int] = 20000\n    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # repository defaults to CheckRepository.ROOT\n    def path(self, ticket: str) -> Path   # repository / \"docs\" / \"tickets\" / ticket / \"tests-evidences\" / \"verdict.json\"\n    def clear(self, ticket: str) -> None   # deletes the file when present, nothing otherwise\n    def write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path\n        # writes json.dumps(document, indent=1) + \"\\n\" in utf-8, folders created; document = {\"ticket\": ticket, \"passed\": bool(verdict.get(\"passed\")) and every entry's status is PASSED or SKIPPED, \"checks\": [e.to_json() for e in entries]} plus \"reused\": verdict[\"reused\"] when the verdict has that key. Same input -> byte-identical file. Returns the path.\n    def read(self, ticket: str) -> JsonTypes.Object\n        # Raises SEVerdictFileError when the file is missing, is not JSON, or is not an object with a \"checks\" list.\n    def page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object\n        # {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\" (int or None), \"checks\": [...]}; size_chars None -> PAGE_SIZE_CHARS. Whole checks from offset while the sum of len(json.dumps(check)) stays <= size_chars, at least one check when offset < total (a bigger check is alone, never cut). next_offset = offset + len(checks) when < total, else None; offset == total -> checks [] and next_offset None.\n        # Raises SEVerdictFileError for offset < 0, offset > total, size_chars < 1, or as read().\n    def routes(self, ticket: str) -> List[JsonTypes.Object]\n        # every failure of every check, in file order, each as written ({\"check\", \"file\", \"detail\", \"environment\"}); the same file gives the same list. Raises SEVerdictFileError as read().",
    "done_when": "uv run --all-packages pytest --collect-only -q tests/harness/checks/verdicts/test_verdict_file.py collects the tests, or fails only on importing bootstrap_harness.checks.verdicts.verdict_file or the models it names (not written yet), which is reported.",
    "interface": "Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):\n  @unique class CheckStatus(StrEnum): PASSED = \"passed\"; FAILED = \"failed\"; SKIPPED = \"skipped\"; TIMED_OUT = \"timed-out\".\n\nModule bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):\n  @dataclass(frozen=True) class CheckEntry:\n    name: str; command: str; exit_code: Optional[int]; status: CheckStatus; output: str; reason: str = \"\"; failures: Tuple[Dict[str, Union[str, bool]], ...] = ()\n    @property passed(self) -> bool                  # True only for CheckStatus.PASSED\n    def to_json(self) -> JsonTypes.Object           # {\"name\", \"command\", \"exit_code\", \"status\" (value string), \"output\", \"reason\", \"failures\": list of dicts}\n\nPackage bootstrap_harness.checks.models.exceptions (re-exports in a sorted __all__):\n  class SEVerdictFileError(Exception)   # in se_verdict_file_error.py: raised when the verdict file cannot be read or a page is out of range\n\nModule bootstrap_harness.checks.verdicts.verdict_file (.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py):\n  class VerdictFile:\n    FILE_NAME: ClassVar[str] = \"verdict.json\"\n    PAGE_SIZE_CHARS: ClassVar[int] = 20000\n    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # repository defaults to CheckRepository.ROOT\n    def path(self, ticket: str) -> Path   # repository / \"docs\" / \"tickets\" / ticket / \"tests-evidences\" / \"verdict.json\"\n    def clear(self, ticket: str) -> None   # deletes the file when present, nothing otherwise\n    def write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path\n        # writes json.dumps(document, indent=1) + \"\\n\" in utf-8, folders created; document = {\"ticket\": ticket, \"passed\": bool(verdict.get(\"passed\")) and every entry's status is PASSED or SKIPPED, \"checks\": [e.to_json() for e in entries]} plus \"reused\": verdict[\"reused\"] when the verdict has that key. Same input -> byte-identical file. Returns the path.\n    def read(self, ticket: str) -> JsonTypes.Object\n        # Raises SEVerdictFileError when the file is missing, is not JSON, or is not an object with a \"checks\" list.\n    def page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object\n        # {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\" (int or None), \"checks\": [...]}; size_chars None -> PAGE_SIZE_CHARS. Whole checks from offset while the sum of len(json.dumps(check)) stays <= size_chars, at least one check when offset < total (a bigger check is alone, never cut). next_offset = offset + len(checks) when < total, else None; offset == total -> checks [] and next_offset None.\n        # Raises SEVerdictFileError for offset < 0, offset > total, size_chars < 1, or as read().\n    def routes(self, ticket: str) -> List[JsonTypes.Object]\n        # every failure of every check, in file order, each as written ({\"check\", \"file\", \"detail\", \"environment\"}); the same file gives the same list. Raises SEVerdictFileError as read().",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: TicketVerifier writes the verdict file on every path",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/checks/verdicts/test_verdict_written.py"
    ],
    "brief": "Write the tests, written before the code, showing that the done check writes its one verdict file whichever path it takes (checks run, conflict onto develop, reused verdict), while the verdict it returns, and so prints, is the same as today. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1, 4 and 5, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nCreate tests/harness/checks/verdicts/test_verdict_written.py with one class TestVerdictWritten. Use TicketVerifier(RecordingCommands(code, out), repository=tmp_path), with the stand-in runner tests.harness.checks.recording_commands.RecordingCommands, and with no mocks. Write a docs/tickets/<ID>/ folder in tmp_path; add a PLAN.md when the plan view check should run.\n\nCover:\n- conflict_checks(ticket, CheckBase(head=..., develop=..., merge_base=..., reason=\"\"), [files]):\n  - It returns exactly the keys passed, failures, not_applicable and passed_checks, as today.\n  - VerdictFile(tmp_path).read(ticket) holds the check 'onto develop' with status 'failed' and its failures, and the documents' checks ('ticket refs', 'plan view') with their command, exit code and output path.\n  - routes() equals the returned failures.\n- reused_checks(ticket, recorded, root=tmp_path), with recorded = {key, tree, at, passed_checks: [...], not_applicable: ['mypy: no Python source']}:\n  - The verdict returned is unchanged, with 'reused'.\n  - The file holds each reused check as 'passed' with exit_code None and a reason naming the reuse, 'mypy' as 'skipped' with reason 'no Python source', then the documents' checks run now, and 'reused'.\n- With RecordingCommands(code=124, out='timed out after 900 s') the documents' checks appear as 'timed-out', and the file's passed is False.\n- write_verdict(checks, verdict) returns the path of verdict.json.\n\nThe only expected collection error is the import of modules the interface names that are not written yet.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.ticket_verifier, class TicketVerifier:\n  def __init__(self, runner: Optional[CheckCommands] = None, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # unchanged; new attribute verdict_file: VerdictFile = VerdictFile(self.repository)\n  def write_verdict(self, checks: TicketChecks, verdict: JsonTypes.Object, entries: Optional[List[CheckEntry]] = None) -> Path\n      # returns self.verdict_file.write(checks.ticket, verdict, entries if entries is not None else checks.entries)\n  def run_checks(self, ticket: str, base: str, changed: List[str], root: Path, onto: Optional[CheckBase] = None) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning\n  def conflict_checks(self, ticket: str, onto: CheckBase, files: List[str]) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning\n  def reused_checks(self, ticket: str, recorded: JsonTypes.Object, root: Optional[Path] = None) -> JsonTypes.Object\n      # return unchanged (with \"reused\"); writes the file with entries: for each reused passed check name CheckEntry(name, \"\", None, CheckStatus.PASSED, \"\", reason=f\"reused from the verdict of {at}\"), then for each recorded not_applicable string a CheckEntry(name before the first \": \", \"\", None, CheckStatus.SKIPPED, \"\", reason after it; the whole string as name and \"\" as reason when there is no \": \"), then checks.entries.\n  def verdict_of(self, checks: TicketChecks) -> JsonTypes.Object   # unchanged: {\"passed\", \"failures\", \"not_applicable\", \"passed_checks\"}\n\nModule bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:\n  FILE_NAME = \"verdict.json\"; PAGE_SIZE_CHARS = 20000\n  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n  path(self, ticket: str) -> Path   # repository/docs/tickets/<ID>/tests-evidences/verdict.json\n  clear(self, ticket: str) -> None\n  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path   # {\"ticket\", \"passed\" (verdict passed and every entry PASSED or SKIPPED), \"checks\": [e.to_json()], \"reused\" when the verdict has it}\n  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError\n  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object\n  routes(self, ticket: str) -> List[JsonTypes.Object]\n\nModels: bootstrap_harness.checks.models.check_status.CheckStatus (StrEnum: PASSED \"passed\", FAILED \"failed\", SKIPPED \"skipped\", TIMED_OUT \"timed-out\"); bootstrap_harness.checks.models.check_entry.CheckEntry (frozen dataclass: name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = \"\", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object); SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.\nTicketChecks (bootstrap_harness.checks.ticket_checks) gains entries: List[CheckEntry]: a check whose exit code is 124 (CheckCommands.TIMED_OUT_CODE) is recorded as TIMED_OUT and stays a failure.",
    "done_when": "uv run --all-packages pytest --collect-only -q tests/harness/checks/verdicts/test_verdict_written.py collects the tests, or fails only on importing modules the interface names that are not written yet, which is reported.",
    "interface": "Module bootstrap_harness.checks.ticket_verifier, class TicketVerifier:\n  def __init__(self, runner: Optional[CheckCommands] = None, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # unchanged; new attribute verdict_file: VerdictFile = VerdictFile(self.repository)\n  def write_verdict(self, checks: TicketChecks, verdict: JsonTypes.Object, entries: Optional[List[CheckEntry]] = None) -> Path\n      # returns self.verdict_file.write(checks.ticket, verdict, entries if entries is not None else checks.entries)\n  def run_checks(self, ticket: str, base: str, changed: List[str], root: Path, onto: Optional[CheckBase] = None) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning\n  def conflict_checks(self, ticket: str, onto: CheckBase, files: List[str]) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning\n  def reused_checks(self, ticket: str, recorded: JsonTypes.Object, root: Optional[Path] = None) -> JsonTypes.Object\n      # return unchanged (with \"reused\"); writes the file with entries: for each reused passed check name CheckEntry(name, \"\", None, CheckStatus.PASSED, \"\", reason=f\"reused from the verdict of {at}\"), then for each recorded not_applicable string a CheckEntry(name before the first \": \", \"\", None, CheckStatus.SKIPPED, \"\", reason after it; the whole string as name and \"\" as reason when there is no \": \"), then checks.entries.\n  def verdict_of(self, checks: TicketChecks) -> JsonTypes.Object   # unchanged: {\"passed\", \"failures\", \"not_applicable\", \"passed_checks\"}\n\nModule bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:\n  FILE_NAME = \"verdict.json\"; PAGE_SIZE_CHARS = 20000\n  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n  path(self, ticket: str) -> Path   # repository/docs/tickets/<ID>/tests-evidences/verdict.json\n  clear(self, ticket: str) -> None\n  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path   # {\"ticket\", \"passed\" (verdict passed and every entry PASSED or SKIPPED), \"checks\": [e.to_json()], \"reused\" when the verdict has it}\n  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError\n  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object\n  routes(self, ticket: str) -> List[JsonTypes.Object]\n\nModels: bootstrap_harness.checks.models.check_status.CheckStatus (StrEnum: PASSED \"passed\", FAILED \"failed\", SKIPPED \"skipped\", TIMED_OUT \"timed-out\"); bootstrap_harness.checks.models.check_entry.CheckEntry (frozen dataclass: name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = \"\", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object); SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.\nTicketChecks (bootstrap_harness.checks.ticket_checks) gains entries: List[CheckEntry]: a check whose exit code is 124 (CheckCommands.TIMED_OUT_CODE) is recorded as TIMED_OUT and stays a failure.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: checks.py --page prints one page of the verdict file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/checks/verdicts/test_verdict_page_command.py"
    ],
    "brief": "Write the tests, written before the code, for the command that reads the verdict file in pages: `python3 .claude/scripts/tickets/checks.py --ticket <ID> --page <offset> [--page-size <chars>]`. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 2 and 3: read in pages with an offset and a size, and the same file gives the same routes. Also D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): without --page, checks.py is unchanged. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nCreate tests/harness/checks/verdicts/test_verdict_page_command.py with one class TestVerdictPageCommand. Build ChecksCommand(), then set command.verdict_file = VerdictFile(tmp_path), so the test never reads the real repository's tickets. Write a verdict file with VerdictFile(tmp_path).write(...) from CheckEntry values. Call command.handle([...]) and read stdout and stderr with capsys. Use no mocks.\n\nCover:\n- --page 0 prints the page as one JSON line, equal to VerdictFile(tmp_path).page(ticket, 0), and returns 0. It runs no check and writes no evidence file.\n- --page-size N is passed as size_chars.\n- Following next_offset with --page gives every check once.\n- No verdict file, or an offset past total, returns 1 with the error on stderr and nothing on stdout.\n- A non-integer --page or --page-size, or a malformed ticket ID, prints the usage on stderr and returns 2.\n- PAGE_OPTION is '--page' and PAGE_SIZE_OPTION is '--page-size'.\n\nThe only expected collection error is the import of modules the interface names that are not written yet.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.commands.checks_command, class ChecksCommand(HarnessCommand):\n  New ClassVars: PAGE_OPTION: ClassVar[str] = \"--page\"; PAGE_SIZE_OPTION: ClassVar[str] = \"--page-size\".\n  New attribute: verdict_file: VerdictFile   # VerdictFile() on CheckRepository.ROOT, set in __init__; tests replace it\n  def handle(self, argv: List[str]) -> int\n    - \"--ticket <ID> --page <offset> [--page-size <chars>]\": runs no check, touches no tree; prints json.dumps(self.verdict_file.page(ticket, offset, size_chars)) as one stdout line and returns 0 (size_chars None when --page-size is absent). SEVerdictFileError -> its message on stderr, nothing on stdout, returns 1. A ticket not matching CheckRepository.TICKET_ID, or a value of --page or --page-size that is not an integer -> USAGE on stderr, returns 2.\n    - Without --page: as today (same printed JSON verdict, same exit codes 0/1/2), but self.verdict_file.clear(ticket) runs once the ticket is valid and before any check, so a killed run leaves no verdict of an earlier run.\n\nModule bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:\n  FILE_NAME = \"verdict.json\"; PAGE_SIZE_CHARS = 20000\n  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n  path(self, ticket: str) -> Path   # repository/docs/tickets/<ID>/tests-evidences/verdict.json\n  clear(self, ticket: str) -> None\n  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path\n  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError\n  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object   # {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\", \"checks\"}; raises SEVerdictFileError for offset < 0, offset > total, size_chars < 1, or a missing/unreadable file\n  routes(self, ticket: str) -> List[JsonTypes.Object]\n\nModels: CheckStatus (bootstrap_harness.checks.models.check_status, StrEnum: \"passed\", \"failed\", \"skipped\", \"timed-out\"), CheckEntry (bootstrap_harness.checks.models.check_entry, frozen dataclass: name, command, exit_code: Optional[int], status: CheckStatus, output, reason = \"\", failures = ()), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.",
    "done_when": "uv run --all-packages pytest --collect-only -q tests/harness/checks/verdicts/test_verdict_page_command.py collects the tests, or fails only on importing modules the interface names that are not written yet, which is reported.",
    "interface": "Module bootstrap_harness.checks.commands.checks_command, class ChecksCommand(HarnessCommand):\n  New ClassVars: PAGE_OPTION: ClassVar[str] = \"--page\"; PAGE_SIZE_OPTION: ClassVar[str] = \"--page-size\".\n  New attribute: verdict_file: VerdictFile   # VerdictFile() on CheckRepository.ROOT, set in __init__; tests replace it\n  def handle(self, argv: List[str]) -> int\n    - \"--ticket <ID> --page <offset> [--page-size <chars>]\": runs no check, touches no tree; prints json.dumps(self.verdict_file.page(ticket, offset, size_chars)) as one stdout line and returns 0 (size_chars None when --page-size is absent). SEVerdictFileError -> its message on stderr, nothing on stdout, returns 1. A ticket not matching CheckRepository.TICKET_ID, or a value of --page or --page-size that is not an integer -> USAGE on stderr, returns 2.\n    - Without --page: as today (same printed JSON verdict, same exit codes 0/1/2), but self.verdict_file.clear(ticket) runs once the ticket is valid and before any check, so a killed run leaves no verdict of an earlier run.\n\nModule bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:\n  FILE_NAME = \"verdict.json\"; PAGE_SIZE_CHARS = 20000\n  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n  path(self, ticket: str) -> Path   # repository/docs/tickets/<ID>/tests-evidences/verdict.json\n  clear(self, ticket: str) -> None\n  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path\n  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError\n  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object   # {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\", \"checks\"}; raises SEVerdictFileError for offset < 0, offset > total, size_chars < 1, or a missing/unreadable file\n  routes(self, ticket: str) -> List[JsonTypes.Object]\n\nModels: CheckStatus (bootstrap_harness.checks.models.check_status, StrEnum: \"passed\", \"failed\", \"skipped\", \"timed-out\"), CheckEntry (bootstrap_harness.checks.models.check_entry, frozen dataclass: name, command, exit_code: Optional[int], status: CheckStatus, output, reason = \"\", failures = ()), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: ticket-run.js routes the verify failures from the verdict file's pages",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py"
    ],
    "brief": "Write the tests, written before the code, showing that ticket-run.js routes every Verify failure from the verdict file, read in pages through checks.py --page, and no longer from the verifier agent's printed report. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 2 to 4, and REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): each failure reaches the task that owns its file. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: when the file cannot be read, the run behaves as today. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nCreate tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py with one class TestVerdictPagesRouting. Use the simulator of tests/harness/workflows/helpers.py: simulate, gate_commands, step, calls_of and TICKET = 'T9.99', as tests/harness/workflows/offenders/test_offender_routing.py does. A page is given as the output of the command key 'checks.py --ticket T9.99 --page <offset>'; a list of steps answers each run in turn. Use two tasks owning different files (K01 test-writer, K02 implementer).\n\nCover:\n- The verifier reports a failure on a wrong file (or reports passed), and the page says K02's file failed. The fixer prompt of the fix round names K02's file from the page, not the verifier's file.\n- next_offset 1 leads to a second runner step with '--page 1'. The failures of both pages reach their owners in the same round.\n- A page whose checks hold a 'timed-out' or 'failed' check is never a pass, even if the page's passed says true and the verifier says passed.\n- A 'skipped' check is reported among not_applicable, never as a failure.\n- When the page command prints nothing (the simulator's default), the verifier's report decides, as today, and the log 'Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)' is written.\n- When the file is read, a log starting 'Verify: routed from verdict.json' is written.\n- The same pages given twice give the same fixer prompts.\n\nInterface (the tests and the code meet on it): In .claude/workflows/ticket-run.js (no Python module):\n- New constant VERDICT_PAGES_MAX = 50, and new top-level functions async function verdictFromFile(phaseName) (returns the verdict read from the file, or null) and async function verify(label, phaseName) (calls the verifier agent with verifyPrompt() and the label, then verdictFromFile; returns the file's verdict when it reads, else the verifier's report).\n- verify is called where the verifier ran before: label `verifier round ${round + 1}` in phase 'Verify' and `verifier after review ${round + 1}` in phase 'Review' (labels unchanged).\n- verdictFromFile reads page after page. Each page is one runner step through runExactly(HOME, ...), running exactly `python3 .claude/scripts/tickets/checks.py --ticket ${ID} --page ${offset}`, label `verdict page ${offset}`, the same phase. It starts at offset 0 and follows next_offset until it is null, at most VERDICT_PAGES_MAX pages.\n- A page is the JSON line {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\" (int or null), \"checks\": [{\"name\", \"command\", \"exit_code\", \"status\" (\"passed\"|\"failed\"|\"skipped\"|\"timed-out\"), \"output\", \"reason\", \"failures\": [{\"check\", \"file\", \"detail\", \"environment\"}]}]}.\n- The file reads when every page exits 0, its output parses (jsonOf) as an object with a checks array, and next_offset is null or greater than offset. Its verdict is then:\n  - passed: the first page's passed === true and no check has status 'failed' or 'timed-out';\n  - failures: every check's failures, in page and check order;\n  - not_applicable: `${name}: ${reason}` for each 'skipped' check.\n  It is logged as `Verify: routed from verdict.json, <n> failure(s) in <p> page(s) (REQ-T06-12)`.\n- Otherwise null is returned, the verifier's report is used as today, and the log is exactly `Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)`.\n- Fix rounds (offendersOf, ownersOf), the environment detection and the final status all use the verdict verify returns.",
    "done_when": "uv run --all-packages pytest --collect-only -q tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py collects the tests (the workflow change is not written yet, so they may fail when run, which is reported).",
    "interface": "In .claude/workflows/ticket-run.js (no Python module):\n- New constant VERDICT_PAGES_MAX = 50, and new top-level functions async function verdictFromFile(phaseName) (returns the verdict read from the file, or null) and async function verify(label, phaseName) (calls the verifier agent with verifyPrompt() and the label, then verdictFromFile; returns the file's verdict when it reads, else the verifier's report).\n- verify is called where the verifier ran before: label `verifier round ${round + 1}` in phase 'Verify' and `verifier after review ${round + 1}` in phase 'Review' (labels unchanged).\n- verdictFromFile reads page after page. Each page is one runner step through runExactly(HOME, ...), running exactly `python3 .claude/scripts/tickets/checks.py --ticket ${ID} --page ${offset}`, label `verdict page ${offset}`, the same phase. It starts at offset 0 and follows next_offset until it is null, at most VERDICT_PAGES_MAX pages.\n- A page is the JSON line {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\" (int or null), \"checks\": [{\"name\", \"command\", \"exit_code\", \"status\" (\"passed\"|\"failed\"|\"skipped\"|\"timed-out\"), \"output\", \"reason\", \"failures\": [{\"check\", \"file\", \"detail\", \"environment\"}]}]}.\n- The file reads when every page exits 0, its output parses (jsonOf) as an object with a checks array, and next_offset is null or greater than offset. Its verdict is then:\n  - passed: the first page's passed === true and no check has status 'failed' or 'timed-out';\n  - failures: every check's failures, in page and check order;\n  - not_applicable: `${name}: ${reason}` for each 'skipped' check.\n  It is logged as `Verify: routed from verdict.json, <n> failure(s) in <p> page(s) (REQ-T06-12)`.\n- Otherwise null is returned, the verifier's report is used as today, and the log is exactly `Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)`.\n- Fix rounds (offendersOf, ownersOf), the environment detection and the final status all use the verdict verify returns.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the last worktree of each task not integrated is kept",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py"
    ],
    "brief": "Write the tests, written before the code, for TaskWorktrees. After a killed run, it keeps the last worker worktree of each task that is not integrated, and lets the others be removed. Applies REQ-T06-11 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), criterion 4: kept and listed, removed once the task is integrated. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: every other verdict is unchanged. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), TKT-25 and TKT-27.\n\nCreate tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py with one class TestCleanupTaskWorktrees. tests/harness/tickets/ is at 5 of 5 files, hence the new sub-folder; no __init__.py. Use a real git repository in tmp_path, with no mocks:\n- git init with a commit;\n- worker worktrees made with `git worktree add -b worktree-wf_0a1b2c-3d4-<n> <path>`;\n- the marker `<git dir of the worktree>/erp-ticket` holding the ticket ID (what ticket_tree.py start writes), its mtime set with os.utime to order the worktrees;\n- the ticket's state `.git/erp/<ID>/state.json`, {\"ticket\", \"integrated\": [...], \"tree\": \"\"};\n- hand-off records `.git/erp/<ID>/{pending,applied,refused}/*.json` holding {\"task\", \"worktree\", \"branch\"}.\nBuild BranchVerdict values directly (bootstrap_harness.github.branches.models.branch_verdict, BranchKind.MERGED for a deletable worker branch) with their worktree.\n\nCover:\n- ticket_of reads the marker, and returns None without it or for a value that is no ticket ID.\n- task_of finds the task through a record naming the worktree or the branch, in pending, applied or refused, and returns None when no record names it.\n- keep, for one open ticket:\n  - The two worktrees of task K03 (not integrated): only the newer becomes BranchKind.OPEN, with a reason starting with KEPT_PREFIX and naming the ticket and K03, own_kind MERGED and the same worktree. The older stays MERGED.\n  - A worktree of an integrated task stays MERGED.\n  - A worktree whose task no record names is kept as 'task unknown'.\n  - A worktree of a ticket that is not open, one with no marker, a remote branch, a folder verdict and a non-worker branch are unchanged.\n  - A newest worktree already OPEN (in use) keeps its verdict, and the older ones stay deletable.\n  - The list keeps its length and order.\n- kept returns only the verdicts kept, in order.\n- keep run twice gives the same result.\n\nThe only expected collection error is the import of the module the interface names, not written yet.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):\n  class TaskWorktrees:\n    KEPT_PREFIX: ClassVar[str] = \"the last worktree of a task not integrated\"\n    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (TicketStates.PENDING, TicketStates.APPLIED, TicketStates.REFUSED)   # (\"pending\", \"applied\", \"refused\")\n    def __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None   # states defaults to TicketStates(self.git)\n    def ticket_of(self, worktree: Path) -> Optional[str]\n        # the stripped text of self.git.git_dir(worktree) / WorkerTree.TICKET_FILE (\"erp-ticket\"); None when missing, unreadable or not matching TicketStates.TICKET_PATTERN\n    def task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]\n        # the \"task\" of the first hand-off record (*.json, sorted, folder by folder in HAND_OFF_FOLDERS of self.states.state_dir(main, ticket)) whose \"worktree\" resolves to worktree.resolve() or whose \"branch\" equals branch; None when none names it; an unreadable record is skipped with a warning\n    def keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]\n        # same length and order. Candidates: remote False, folder None, name starting with TicketHomes.WORKTREE_BRANCH_PREFIX (\"worktree-\"), worktree not None and an existing folder, ticket_of(worktree) in open_ids, and task_of(...) not in self.states.integrated_ids(self.states.load_state(main, ticket)).\n        # Group by (ticket, task), or by (ticket, worktree.resolve()) when the task is None. The last of a group has the latest mtime of its erp-ticket marker (ties: the greater str(worktree)).\n        # When the last is deletable, it is replaced by BranchVerdict(name, BranchKind.OPEN, f\"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated\", remote=False, worktree=its worktree, own_kind=its former kind). Every other verdict is returned unchanged.\n    def kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]\n        # the verdicts whose reason starts with KEPT_PREFIX, in order\n  Raises: nothing.\n  Uses: TicketGit.git_dir(top: Path) -> Path (bootstrap_harness.tickets.tree.git.ticket_git); TicketStates (bootstrap_harness.tickets.tree.state.ticket_states: state_dir, load_state, integrated_ids, TICKET_PATTERN, PENDING, APPLIED, REFUSED); WorkerTree.TICKET_FILE (bootstrap_harness.tickets.tree.work.worker_tree); TicketHomes.WORKTREE_BRANCH_PREFIX; BranchVerdict (bootstrap_harness.github.branches.models.branch_verdict: name, kind, reason, remote=False, worktree=None, folder=None, own_kind=None; deletable property); BranchKind (bootstrap_harness.github.branches.models.branch_kind).",
    "done_when": "uv run --all-packages pytest --collect-only -q tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py collects the tests, or fails only on importing bootstrap_harness.tickets.cleanup.task_worktrees (not written yet), which is reported.",
    "interface": "Module bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):\n  class TaskWorktrees:\n    KEPT_PREFIX: ClassVar[str] = \"the last worktree of a task not integrated\"\n    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (TicketStates.PENDING, TicketStates.APPLIED, TicketStates.REFUSED)   # (\"pending\", \"applied\", \"refused\")\n    def __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None   # states defaults to TicketStates(self.git)\n    def ticket_of(self, worktree: Path) -> Optional[str]\n        # the stripped text of self.git.git_dir(worktree) / WorkerTree.TICKET_FILE (\"erp-ticket\"); None when missing, unreadable or not matching TicketStates.TICKET_PATTERN\n    def task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]\n        # the \"task\" of the first hand-off record (*.json, sorted, folder by folder in HAND_OFF_FOLDERS of self.states.state_dir(main, ticket)) whose \"worktree\" resolves to worktree.resolve() or whose \"branch\" equals branch; None when none names it; an unreadable record is skipped with a warning\n    def keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]\n        # same length and order. Candidates: remote False, folder None, name starting with TicketHomes.WORKTREE_BRANCH_PREFIX (\"worktree-\"), worktree not None and an existing folder, ticket_of(worktree) in open_ids, and task_of(...) not in self.states.integrated_ids(self.states.load_state(main, ticket)).\n        # Group by (ticket, task), or by (ticket, worktree.resolve()) when the task is None. The last of a group has the latest mtime of its erp-ticket marker (ties: the greater str(worktree)).\n        # When the last is deletable, it is replaced by BranchVerdict(name, BranchKind.OPEN, f\"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated\", remote=False, worktree=its worktree, own_kind=its former kind). Every other verdict is returned unchanged.\n    def kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]\n        # the verdicts whose reason starts with KEPT_PREFIX, in order\n  Raises: nothing.\n  Uses: TicketGit.git_dir(top: Path) -> Path (bootstrap_harness.tickets.tree.git.ticket_git); TicketStates (bootstrap_harness.tickets.tree.state.ticket_states: state_dir, load_state, integrated_ids, TICKET_PATTERN, PENDING, APPLIED, REFUSED); WorkerTree.TICKET_FILE (bootstrap_harness.tickets.tree.work.worker_tree); TicketHomes.WORKTREE_BRANCH_PREFIX; BranchVerdict (bootstrap_harness.github.branches.models.branch_verdict: name, kind, reason, remote=False, worktree=None, folder=None, own_kind=None; deletable property); BranchKind (bootstrap_harness.github.branches.models.branch_kind).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: prune and sync keep and list the last worktree of each task",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/tickets/cleanup/test_cleanup_branch_verdicts.py"
    ],
    "brief": "Write the tests, written before the code, showing that the cleanup of tickets.py prune and sync goes through BranchVerdicts. It keeps the last worktree of each task not integrated, lists it, and removes the others. Applies REQ-T06-11 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), criterion 4. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: every other branch is judged and deleted as today. Bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), TKT-25 and TKT-27.\n\nCreate tests/harness/tickets/cleanup/test_cleanup_branch_verdicts.py with one class TestCleanupBranchVerdicts. Use a real git repository in tmp_path, as tests/harness/branches/test_branch_verdicts.py and tests/harness/tickets/sync/ build theirs; read them and reuse their helpers by full path. No unittest.mock.\n\nSet up an open ticket: its `.git/erp/<ID>/state.json`, and whatever TicketLedger.open_tickets reads. Add finished worker worktrees from `git worktree add -b worktree-wf_0a1b2c-3d4-<n>`, each with the marker `<git dir>/erp-ticket` and ordered mtimes, and hand-off records `.git/erp/<ID>/{pending,applied,refused}/*.json` naming task and worktree. Use a BranchPrinter writing to captured streams, or capsys.\n\nCover:\n- verdicts(main, fetch=False) gives the newest worktree of a task not integrated BranchKind.OPEN, with a reason starting with TaskWorktrees.KEPT_PREFIX. The older worktree of that task, and the worktree of an integrated task, stay deletable.\n- clean(main, verdicts, dry_run=False):\n  - It prints one line '📌 <worktree> kept: <reason>' per kept worktree.\n  - The kept worktree and its branch still exist.\n  - The others are removed after the backup, as today.\n- A dry run lists the kept worktrees and removes nothing.\n- A worker worktree of a ticket that is not open is removed as today.\n- BranchVerdicts(done) and BranchVerdicts() still build: keeper is an optional argument before logger.\n\nThe only expected collection error is the import of the module the interface names, not written yet.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.tickets.cleanup.branch_verdicts, class BranchVerdicts:\n  def __init__(self, done: Optional[DoneTickets] = None, classifier: Optional[BranchClassifier] = None, printer: Optional[BranchPrinter] = None, cleaner: Optional[BranchCleaner] = None, keeper: Optional[TaskWorktrees] = None, logger: Optional[Logger] = None) -> None   # new attribute keeper = keeper if keeper else TaskWorktrees()\n  def verdicts(self, main: Path, fetch: bool) -> Tuple[str, List[BranchVerdict]]\n      # as today, then returns (ref, self.keeper.keep(main, verdicts, open_ids)), where open_ids = set(ledger.open_tickets(main)) is read once and also given to the classifier\n  def show(self, verdicts: List[BranchVerdict], ref: str) -> None   # unchanged\n  def clean(self, main: Path, verdicts: List[BranchVerdict], dry_run: bool) -> None\n      # first self.printer.out(f\"📌 {verdict.worktree} kept: {verdict.reason}\") for each verdict of self.keeper.kept(verdicts), dry run or not; then self.cleaner.clean(main, verdicts, dry_run) as today (a kept verdict is BranchKind.OPEN, so it is never deleted)\n\nModule bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):\n  class TaskWorktrees:\n    KEPT_PREFIX: ClassVar[str] = \"the last worktree of a task not integrated\"\n    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (\"pending\", \"applied\", \"refused\")\n    __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None\n    ticket_of(self, worktree: Path) -> Optional[str]   # <git dir>/erp-ticket\n    task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]   # from hand-off records\n    keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]\n        # the last worker worktree (latest erp-ticket mtime) of each (ticket, task) of an open ticket whose task is not integrated (a worktree with no known task is its own group) becomes BranchVerdict(name, BranchKind.OPEN, f\"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated\", remote=False, worktree=..., own_kind=former kind) when it was deletable; every other verdict unchanged, same order\n    kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]   # reason starts with KEPT_PREFIX",
    "done_when": "uv run --all-packages pytest --collect-only -q tests/harness/tickets/cleanup/test_cleanup_branch_verdicts.py collects the tests, or fails only on importing bootstrap_harness.tickets.cleanup.task_worktrees (not written yet), which is reported.",
    "interface": "Module bootstrap_harness.tickets.cleanup.branch_verdicts, class BranchVerdicts:\n  def __init__(self, done: Optional[DoneTickets] = None, classifier: Optional[BranchClassifier] = None, printer: Optional[BranchPrinter] = None, cleaner: Optional[BranchCleaner] = None, keeper: Optional[TaskWorktrees] = None, logger: Optional[Logger] = None) -> None   # new attribute keeper = keeper if keeper else TaskWorktrees()\n  def verdicts(self, main: Path, fetch: bool) -> Tuple[str, List[BranchVerdict]]\n      # as today, then returns (ref, self.keeper.keep(main, verdicts, open_ids)), where open_ids = set(ledger.open_tickets(main)) is read once and also given to the classifier\n  def show(self, verdicts: List[BranchVerdict], ref: str) -> None   # unchanged\n  def clean(self, main: Path, verdicts: List[BranchVerdict], dry_run: bool) -> None\n      # first self.printer.out(f\"📌 {verdict.worktree} kept: {verdict.reason}\") for each verdict of self.keeper.kept(verdicts), dry run or not; then self.cleaner.clean(main, verdicts, dry_run) as today (a kept verdict is BranchKind.OPEN, so it is never deleted)\n\nModule bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):\n  class TaskWorktrees:\n    KEPT_PREFIX: ClassVar[str] = \"the last worktree of a task not integrated\"\n    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (\"pending\", \"applied\", \"refused\")\n    __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None\n    ticket_of(self, worktree: Path) -> Optional[str]   # <git dir>/erp-ticket\n    task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]   # from hand-off records\n    keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]\n        # the last worker worktree (latest erp-ticket mtime) of each (ticket, task) of an open ticket whose task is not integrated (a worktree with no known task is its own group) becomes BranchVerdict(name, BranchKind.OPEN, f\"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated\", remote=False, worktree=..., own_kind=former kind) when it was deletable; every other verdict unchanged, same order\n    kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]   # reason starts with KEPT_PREFIX",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Models of the verdict file: CheckStatus, CheckEntry, SEVerdictFileError",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K02"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/checks/models/check_status.py",
      ".claude/scripts/bootstrap_harness/checks/models/check_entry.py",
      ".claude/scripts/bootstrap_harness/checks/models/exceptions/se_verdict_file_error.py",
      ".claude/scripts/bootstrap_harness/checks/models/exceptions/__init__.py"
    ],
    "brief": "Create the data holders of the done check's verdict file, in the bootstrap harness (D34, docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1 and 4: each check's name, command, exit code, status and output path, and a skipped or timed-out check with its own status.\n\nFollow AGENT.md 'Harness code':\n- standard library only, no Pydantic;\n- @dataclass(frozen=True) data holders, one class per file;\n- a Google docstring on every class and method, and no module docstring;\n- typing from typing (Optional, Tuple, Dict, Union), never '|'.\nFollow the precedent files:\n- the enum as bootstrap_harness/github/branches/models/branch_kind.py writes BranchKind (@unique StrEnum in its own file, with members under Attributes:);\n- the exception as checks/models/exceptions/se_clean_tree_error.py writes SECleanTreeError, one file, with the package __init__.py re-exporting it in its sorted __all__.\nEnum values are kebab-case (D38): 'timed-out'.\n\nFiles:\n- .claude/scripts/bootstrap_harness/checks/models/check_status.py\n- .claude/scripts/bootstrap_harness/checks/models/check_entry.py\n- .claude/scripts/bootstrap_harness/checks/models/exceptions/se_verdict_file_error.py\n- .claude/scripts/bootstrap_harness/checks/models/exceptions/__init__.py (add the export)\n\nThe tests of tests/harness/checks/verdicts/test_verdict_entries.py and test_verdict_file.py use these modules; the parts of those tests about TicketChecks and VerdictFile pass once their own tasks are done.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):\n  @unique class CheckStatus(StrEnum): PASSED = \"passed\"; FAILED = \"failed\"; SKIPPED = \"skipped\"; TIMED_OUT = \"timed-out\".\n\nModule bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):\n  @dataclass(frozen=True) class CheckEntry:\n    name: str\n    command: str\n    exit_code: Optional[int]\n    status: CheckStatus\n    output: str            # path of the check's full output, relative to the repository, POSIX; \"\" when none\n    reason: str = \"\"\n    failures: Tuple[Dict[str, Union[str, bool]], ...] = ()   # this check's failures, each {\"check\", \"file\", \"detail\", \"environment\"}\n    @property passed(self) -> bool                  # True only when status is CheckStatus.PASSED\n    def to_json(self) -> JsonTypes.Object           # {\"name\", \"command\", \"exit_code\" (int or None), \"status\" (the enum's value string), \"output\", \"reason\", \"failures\": [dict(f) for f in failures]}\n  (JsonTypes from bootstrap_harness.models.json_types.)\n\nPackage bootstrap_harness.checks.models.exceptions: __init__.py re-exports, in its sorted __all__, SECleanTreeError, SEConventionRulesError, SEDevelopConflictError, SESlotWaitError and the new\n  class SEVerdictFileError(Exception)   # .claude/scripts/bootstrap_harness/checks/models/exceptions/se_verdict_file_error.py: raised when the verdict file of the done check cannot be read, or a page of it is out of range",
    "done_when": "uv run --all-packages pytest -q tests/harness/checks/verdicts/test_verdict_entries.py -k 'entry or status' -n 2 passes for the CheckEntry and CheckStatus cases; uv run ruff check and uv run ruff format --check on the four files print no error; uv run pytest tests/harness/checks -n 2 still passes for the tests that existed before.",
    "interface": "Module bootstrap_harness.checks.models.check_status (.claude/scripts/bootstrap_harness/checks/models/check_status.py):\n  @unique class CheckStatus(StrEnum): PASSED = \"passed\"; FAILED = \"failed\"; SKIPPED = \"skipped\"; TIMED_OUT = \"timed-out\".\n\nModule bootstrap_harness.checks.models.check_entry (.claude/scripts/bootstrap_harness/checks/models/check_entry.py):\n  @dataclass(frozen=True) class CheckEntry:\n    name: str\n    command: str\n    exit_code: Optional[int]\n    status: CheckStatus\n    output: str            # path of the check's full output, relative to the repository, POSIX; \"\" when none\n    reason: str = \"\"\n    failures: Tuple[Dict[str, Union[str, bool]], ...] = ()   # this check's failures, each {\"check\", \"file\", \"detail\", \"environment\"}\n    @property passed(self) -> bool                  # True only when status is CheckStatus.PASSED\n    def to_json(self) -> JsonTypes.Object           # {\"name\", \"command\", \"exit_code\" (int or None), \"status\" (the enum's value string), \"output\", \"reason\", \"failures\": [dict(f) for f in failures]}\n  (JsonTypes from bootstrap_harness.models.json_types.)\n\nPackage bootstrap_harness.checks.models.exceptions: __init__.py re-exports, in its sorted __all__, SECleanTreeError, SEConventionRulesError, SEDevelopConflictError, SESlotWaitError and the new\n  class SEVerdictFileError(Exception)   # .claude/scripts/bootstrap_harness/checks/models/exceptions/se_verdict_file_error.py: raised when the verdict file of the done check cannot be read, or a page of it is out of range",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "TaskWorktrees: keep the last worktree of each task not integrated",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py"
    ],
    "brief": "Create TaskWorktrees in .claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py. Among the branch verdicts of the cleanup, it keeps the last worker worktree of each task of an open ticket that is not integrated, so that a killed run's work is never lost. It lets the older ones, and those of integrated tasks, be removed as today. Applies REQ-T06-11 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), criterion 4 (measure: tasks not integrated whose last worktree is lost, 0). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: every verdict it does not keep is returned unchanged. TKT-25 and TKT-27; this is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nFollow AGENT.md 'Harness code':\n- standard library only;\n- Google docstrings everywhere, with the class Notes: saying why (REQ-T06-11), that a worktree whose task no hand-off record names is kept on its own, and that 'last' is the latest erp-ticket marker;\n- DEBUG logs for decisions, INFO for each worktree kept, WARNING for an unreadable hand-off record;\n- encoding='utf-8'.\nImport WorkerTree.TICKET_FILE rather than repeating 'erp-ticket'.\n\nThe tests are tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py (K06).\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):\n  class TaskWorktrees:\n    KEPT_PREFIX: ClassVar[str] = \"the last worktree of a task not integrated\"\n    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (TicketStates.PENDING, TicketStates.APPLIED, TicketStates.REFUSED)   # (\"pending\", \"applied\", \"refused\")\n    def __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None   # states defaults to TicketStates(self.git)\n    def ticket_of(self, worktree: Path) -> Optional[str]\n        # the stripped text of self.git.git_dir(worktree) / WorkerTree.TICKET_FILE (\"erp-ticket\"); None when missing, unreadable or not matching TicketStates.TICKET_PATTERN\n    def task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]\n        # the \"task\" of the first hand-off record (*.json, sorted, folder by folder in HAND_OFF_FOLDERS of self.states.state_dir(main, ticket)) whose \"worktree\" resolves to worktree.resolve() or whose \"branch\" equals branch; None when none names it; an unreadable record is skipped with a warning\n    def keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]\n        # same length and order. Candidates: remote False, folder None, name starting with TicketHomes.WORKTREE_BRANCH_PREFIX (\"worktree-\"), worktree not None and an existing folder, ticket_of(worktree) in open_ids, and task_of(...) not in self.states.integrated_ids(self.states.load_state(main, ticket)).\n        # Group by (ticket, task), or by (ticket, worktree.resolve()) when the task is None. The last of a group has the latest mtime of its erp-ticket marker (ties: the greater str(worktree)).\n        # When the last is deletable, it is replaced by BranchVerdict(name, BranchKind.OPEN, f\"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated\", remote=False, worktree=its worktree, own_kind=its former kind). Every other verdict is returned unchanged.\n    def kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]\n        # the verdicts whose reason starts with KEPT_PREFIX, in order\n  Raises: nothing.\n  Uses: TicketGit.git_dir(top: Path) -> Path (bootstrap_harness.tickets.tree.git.ticket_git); TicketStates (bootstrap_harness.tickets.tree.state.ticket_states: state_dir, load_state, integrated_ids, TICKET_PATTERN, PENDING, APPLIED, REFUSED); WorkerTree.TICKET_FILE (bootstrap_harness.tickets.tree.work.worker_tree); TicketHomes.WORKTREE_BRANCH_PREFIX; BranchVerdict (bootstrap_harness.github.branches.models.branch_verdict: name, kind, reason, remote=False, worktree=None, folder=None, own_kind=None; deletable property); BranchKind (bootstrap_harness.github.branches.models.branch_kind).",
    "done_when": "uv run pytest tests/harness/tickets/cleanup/test_cleanup_task_worktrees.py -n 2 passes; uv run ruff check and uv run ruff format --check on task_worktrees.py print no error.",
    "interface": "Module bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):\n  class TaskWorktrees:\n    KEPT_PREFIX: ClassVar[str] = \"the last worktree of a task not integrated\"\n    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (TicketStates.PENDING, TicketStates.APPLIED, TicketStates.REFUSED)   # (\"pending\", \"applied\", \"refused\")\n    def __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None   # states defaults to TicketStates(self.git)\n    def ticket_of(self, worktree: Path) -> Optional[str]\n        # the stripped text of self.git.git_dir(worktree) / WorkerTree.TICKET_FILE (\"erp-ticket\"); None when missing, unreadable or not matching TicketStates.TICKET_PATTERN\n    def task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]\n        # the \"task\" of the first hand-off record (*.json, sorted, folder by folder in HAND_OFF_FOLDERS of self.states.state_dir(main, ticket)) whose \"worktree\" resolves to worktree.resolve() or whose \"branch\" equals branch; None when none names it; an unreadable record is skipped with a warning\n    def keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]\n        # same length and order. Candidates: remote False, folder None, name starting with TicketHomes.WORKTREE_BRANCH_PREFIX (\"worktree-\"), worktree not None and an existing folder, ticket_of(worktree) in open_ids, and task_of(...) not in self.states.integrated_ids(self.states.load_state(main, ticket)).\n        # Group by (ticket, task), or by (ticket, worktree.resolve()) when the task is None. The last of a group has the latest mtime of its erp-ticket marker (ties: the greater str(worktree)).\n        # When the last is deletable, it is replaced by BranchVerdict(name, BranchKind.OPEN, f\"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated\", remote=False, worktree=its worktree, own_kind=its former kind). Every other verdict is returned unchanged.\n    def kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]\n        # the verdicts whose reason starts with KEPT_PREFIX, in order\n  Raises: nothing.\n  Uses: TicketGit.git_dir(top: Path) -> Path (bootstrap_harness.tickets.tree.git.ticket_git); TicketStates (bootstrap_harness.tickets.tree.state.ticket_states: state_dir, load_state, integrated_ids, TICKET_PATTERN, PENDING, APPLIED, REFUSED); WorkerTree.TICKET_FILE (bootstrap_harness.tickets.tree.work.worker_tree); TicketHomes.WORKTREE_BRANCH_PREFIX; BranchVerdict (bootstrap_harness.github.branches.models.branch_verdict: name, kind, reason, remote=False, worktree=None, folder=None, own_kind=None; deletable property); BranchKind (bootstrap_harness.github.branches.models.branch_kind).",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "TicketChecks records an entry with its status for each check",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K08"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/checks/ticket_checks.py"
    ],
    "brief": "Make TicketChecks (.claude/scripts/bootstrap_harness/checks/ticket_checks.py) record one CheckEntry per check: its name, its command, its exit code, its status and the path of its full output. A check that times out gets its own status, and is never a pass. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1 and 4, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): failures, passed, not_applicable, the evidence files and every return value stay exactly as today. This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nFollow AGENT.md 'Harness code':\n- standard library only;\n- update the class docstring's Attributes: with the two new attributes;\n- lazy log arguments;\n- 'timed out' is decided only by the exit code CheckCommands.TIMED_OUT_CODE (124), as CheckCommands.run returns it.\n\nThe tests are in tests/harness/checks/verdicts/test_verdict_entries.py (K01). The existing tests of tests/harness/checks must pass unchanged.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.ticket_checks, class TicketChecks: constructor (ticket, root=None, changed=None, runner=None, repository=None, logger=None) and every existing method keep their signatures and their effect on failures, passed, not_applicable and the evidence files. New attributes:\n  entries: List[CheckEntry]                   # one per recorded check, in order\n  outputs: Dict[str, Tuple[str, str]]         # check name -> (command as its evidence shows it, evidence path relative to the repository: f\"docs/tickets/{ticket}/tests-evidences/{slug}.txt\")\nBehaviour:\n  save(name: str, command: str, context: str, out: str) -> None   also sets outputs[name].\n  judge(name: str, code: int, out: str, file: str, route: bool = True, blame_environment: bool = False) -> bool   appends CheckEntry(name, command=outputs[name][0] or \"\", exit_code=code, status=PASSED when code == 0, TIMED_OUT when code == CheckCommands.TIMED_OUT_CODE (124), else FAILED, output=outputs[name][1] or \"\", reason=\"\", failures=the failures this call appended, in order). Its return and its failures are as today: a timed-out check is a failure, never in passed.\n  check(name: str, command: List[str], file: str, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None, route: bool = True) -> bool   unchanged; its entry comes from judge.\n  record(name: str, out: str, problems: List[Tuple[str, str]]) -> bool   appends CheckEntry(name, command=f\"# {name}\", exit_code=None, status=PASSED if no problem else FAILED, output=its evidence path, failures=the failures it appended).\n  skip(name: str, reason: str) -> None   appends CheckEntry(name, command=\"\", exit_code=None, status=SKIPPED, output=\"\", reason=reason, failures=()); not_applicable gets f\"{name}: {reason}\" as today.\nRaises: nothing new.\n\nModels used (bootstrap_harness.checks.models.check_status.CheckStatus: PASSED \"passed\", FAILED \"failed\", SKIPPED \"skipped\", TIMED_OUT \"timed-out\"; bootstrap_harness.checks.models.check_entry.CheckEntry: frozen dataclass name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = \"\", failures: Tuple[Dict[str, Union[str, bool]], ...] = (), passed property, to_json() -> JsonTypes.Object).",
    "done_when": "uv run pytest tests/harness/checks -n 2 passes (test_verdict_entries.py included, and every test that existed before); uv run ruff check and uv run ruff format --check on .claude/scripts/bootstrap_harness/checks/ticket_checks.py print no error.",
    "interface": "Module bootstrap_harness.checks.ticket_checks, class TicketChecks: constructor (ticket, root=None, changed=None, runner=None, repository=None, logger=None) and every existing method keep their signatures and their effect on failures, passed, not_applicable and the evidence files. New attributes:\n  entries: List[CheckEntry]                   # one per recorded check, in order\n  outputs: Dict[str, Tuple[str, str]]         # check name -> (command as its evidence shows it, evidence path relative to the repository: f\"docs/tickets/{ticket}/tests-evidences/{slug}.txt\")\nBehaviour:\n  save(name: str, command: str, context: str, out: str) -> None   also sets outputs[name].\n  judge(name: str, code: int, out: str, file: str, route: bool = True, blame_environment: bool = False) -> bool   appends CheckEntry(name, command=outputs[name][0] or \"\", exit_code=code, status=PASSED when code == 0, TIMED_OUT when code == CheckCommands.TIMED_OUT_CODE (124), else FAILED, output=outputs[name][1] or \"\", reason=\"\", failures=the failures this call appended, in order). Its return and its failures are as today: a timed-out check is a failure, never in passed.\n  check(name: str, command: List[str], file: str, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None, route: bool = True) -> bool   unchanged; its entry comes from judge.\n  record(name: str, out: str, problems: List[Tuple[str, str]]) -> bool   appends CheckEntry(name, command=f\"# {name}\", exit_code=None, status=PASSED if no problem else FAILED, output=its evidence path, failures=the failures it appended).\n  skip(name: str, reason: str) -> None   appends CheckEntry(name, command=\"\", exit_code=None, status=SKIPPED, output=\"\", reason=reason, failures=()); not_applicable gets f\"{name}: {reason}\" as today.\nRaises: nothing new.\n\nModels used (bootstrap_harness.checks.models.check_status.CheckStatus: PASSED \"passed\", FAILED \"failed\", SKIPPED \"skipped\", TIMED_OUT \"timed-out\"; bootstrap_harness.checks.models.check_entry.CheckEntry: frozen dataclass name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = \"\", failures: Tuple[Dict[str, Union[str, bool]], ...] = (), passed property, to_json() -> JsonTypes.Object).",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "VerdictFile: write, clear, read in pages and route the done check's verdict",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py"
    ],
    "brief": "Create VerdictFile in .claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py. It is the done check's one verdict file, docs/tickets/<ID>/tests-evidences/verdict.json beside the full outputs it points to. It is written whole, read in pages that never cut a check in two, and gives the same routes each time it is read. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1 to 4, and REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nFollow AGENT.md 'Harness code':\n- standard library and json only;\n- encoding='utf-8';\n- a Google docstring on every method;\n- log at ERROR just before each raise of SEVerdictFileError (from bootstrap_harness.checks.models.exceptions), with the cause kept ('from error');\n- the messages one sentence per line, as the exception-and-log-messages skill says;\n- the page size is a ClassVar named with its unit (PAGE_SIZE_CHARS).\nWrite the file deterministically (json.dumps(..., indent=1) + newline, no timestamp), so that the same input gives the same bytes. Write the Notes: of the class docstring to say why the file exists: a verdict printed on screen is cut when it is long (REQ-T06-12).\n\nThe tests are tests/harness/checks/verdicts/test_verdict_file.py (K02).\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.verdicts.verdict_file (.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py):\n  class VerdictFile:\n    FILE_NAME: ClassVar[str] = \"verdict.json\"\n    PAGE_SIZE_CHARS: ClassVar[int] = 20000\n    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # repository defaults to CheckRepository.ROOT\n    def path(self, ticket: str) -> Path   # repository / \"docs\" / \"tickets\" / ticket / \"tests-evidences\" / \"verdict.json\"\n    def clear(self, ticket: str) -> None   # deletes the file when present, nothing otherwise\n    def write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path\n        # writes json.dumps(document, indent=1) + \"\\n\" in utf-8, folders created; document = {\"ticket\": ticket, \"passed\": bool(verdict.get(\"passed\")) and every entry's status is PASSED or SKIPPED, \"checks\": [e.to_json() for e in entries]} plus \"reused\": verdict[\"reused\"] when the verdict has that key. Same input -> byte-identical file. Returns the path.\n    def read(self, ticket: str) -> JsonTypes.Object\n        # Raises SEVerdictFileError when the file is missing, is not JSON, or is not an object with a \"checks\" list.\n    def page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object\n        # {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\" (int or None), \"checks\": [...]}; size_chars None -> PAGE_SIZE_CHARS. Whole checks from offset while the sum of len(json.dumps(check)) stays <= size_chars, at least one check when offset < total (a bigger check is alone, never cut). next_offset = offset + len(checks) when < total, else None; offset == total -> checks [] and next_offset None.\n        # Raises SEVerdictFileError for offset < 0, offset > total, size_chars < 1, or as read().\n    def routes(self, ticket: str) -> List[JsonTypes.Object]\n        # every failure of every check, in file order, each as written ({\"check\", \"file\", \"detail\", \"environment\"}); the same file gives the same list. Raises SEVerdictFileError as read().\n\nModels used: CheckEntry (bootstrap_harness.checks.models.check_entry: frozen dataclass name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = \"\", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object), CheckStatus (bootstrap_harness.checks.models.check_status: PASSED \"passed\", FAILED \"failed\", SKIPPED \"skipped\", TIMED_OUT \"timed-out\"), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions, CheckRepository.ROOT (bootstrap_harness.checks.check_repository), JsonTypes (bootstrap_harness.models.json_types).",
    "done_when": "uv run pytest tests/harness/checks/verdicts/test_verdict_file.py -n 2 passes; uv run ruff check and uv run ruff format --check on the file print no error.",
    "interface": "Module bootstrap_harness.checks.verdicts.verdict_file (.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py):\n  class VerdictFile:\n    FILE_NAME: ClassVar[str] = \"verdict.json\"\n    PAGE_SIZE_CHARS: ClassVar[int] = 20000\n    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # repository defaults to CheckRepository.ROOT\n    def path(self, ticket: str) -> Path   # repository / \"docs\" / \"tickets\" / ticket / \"tests-evidences\" / \"verdict.json\"\n    def clear(self, ticket: str) -> None   # deletes the file when present, nothing otherwise\n    def write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path\n        # writes json.dumps(document, indent=1) + \"\\n\" in utf-8, folders created; document = {\"ticket\": ticket, \"passed\": bool(verdict.get(\"passed\")) and every entry's status is PASSED or SKIPPED, \"checks\": [e.to_json() for e in entries]} plus \"reused\": verdict[\"reused\"] when the verdict has that key. Same input -> byte-identical file. Returns the path.\n    def read(self, ticket: str) -> JsonTypes.Object\n        # Raises SEVerdictFileError when the file is missing, is not JSON, or is not an object with a \"checks\" list.\n    def page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object\n        # {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\" (int or None), \"checks\": [...]}; size_chars None -> PAGE_SIZE_CHARS. Whole checks from offset while the sum of len(json.dumps(check)) stays <= size_chars, at least one check when offset < total (a bigger check is alone, never cut). next_offset = offset + len(checks) when < total, else None; offset == total -> checks [] and next_offset None.\n        # Raises SEVerdictFileError for offset < 0, offset > total, size_chars < 1, or as read().\n    def routes(self, ticket: str) -> List[JsonTypes.Object]\n        # every failure of every check, in file order, each as written ({\"check\", \"file\", \"detail\", \"environment\"}); the same file gives the same list. Raises SEVerdictFileError as read().\n\nModels used: CheckEntry (bootstrap_harness.checks.models.check_entry: frozen dataclass name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = \"\", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object), CheckStatus (bootstrap_harness.checks.models.check_status: PASSED \"passed\", FAILED \"failed\", SKIPPED \"skipped\", TIMED_OUT \"timed-out\"), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions, CheckRepository.ROOT (bootstrap_harness.checks.check_repository), JsonTypes (bootstrap_harness.models.json_types).",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "BranchVerdicts keeps and lists the last worktree of each task in prune and sync",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/cleanup/branch_verdicts.py"
    ],
    "brief": "Wire TaskWorktrees into BranchVerdicts (.claude/scripts/bootstrap_harness/tickets/cleanup/branch_verdicts.py), the branch verdicts used by `tickets.py prune` and by `sync` at session start. verdicts() keeps the last worktree of each task not integrated, and clean() lists each kept worktree before deleting the others after the backup, as today. Applies REQ-T06-11 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), criterion 4: kept and listed. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: every other branch is judged and deleted as today. TKT-25 and TKT-27; this is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nFollow AGENT.md 'Harness code': update the class docstring (Attributes: keeper; Notes: the kept worktrees, REQ-T06-11). The existing callers, BranchVerdicts(self.rule.done) in tickets_command.py and BranchVerdicts() in branch_sync.py, must work unchanged.\n\nThe tests are tests/harness/tickets/cleanup/test_cleanup_branch_verdicts.py (K07); the existing tests of tests/harness/branches and tests/harness/tickets must pass unchanged.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.tickets.cleanup.branch_verdicts, class BranchVerdicts:\n  def __init__(self, done: Optional[DoneTickets] = None, classifier: Optional[BranchClassifier] = None, printer: Optional[BranchPrinter] = None, cleaner: Optional[BranchCleaner] = None, keeper: Optional[TaskWorktrees] = None, logger: Optional[Logger] = None) -> None   # new attribute keeper = keeper if keeper else TaskWorktrees()\n  def verdicts(self, main: Path, fetch: bool) -> Tuple[str, List[BranchVerdict]]\n      # as today, then returns (ref, self.keeper.keep(main, verdicts, open_ids)), where open_ids = set(ledger.open_tickets(main)) is read once and also given to the classifier\n  def show(self, verdicts: List[BranchVerdict], ref: str) -> None   # unchanged\n  def clean(self, main: Path, verdicts: List[BranchVerdict], dry_run: bool) -> None\n      # first self.printer.out(f\"📌 {verdict.worktree} kept: {verdict.reason}\") for each verdict of self.keeper.kept(verdicts), dry run or not; then self.cleaner.clean(main, verdicts, dry_run) as today (a kept verdict is BranchKind.OPEN, so it is never deleted)\n\nModule bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):\n  class TaskWorktrees:\n    KEPT_PREFIX: ClassVar[str] = \"the last worktree of a task not integrated\"\n    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (\"pending\", \"applied\", \"refused\")\n    __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None\n    ticket_of(self, worktree: Path) -> Optional[str]   # <git dir>/erp-ticket\n    task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]   # from hand-off records\n    keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]\n        # the last worker worktree (latest erp-ticket mtime) of each (ticket, task) of an open ticket whose task is not integrated (a worktree with no known task is its own group) becomes BranchVerdict(name, BranchKind.OPEN, f\"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated\", remote=False, worktree=..., own_kind=former kind) when it was deletable; every other verdict unchanged, same order\n    kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]   # reason starts with KEPT_PREFIX",
    "done_when": "uv run pytest tests/harness/tickets tests/harness/branches -n 2 passes (test_cleanup_branch_verdicts.py and every test that existed before); uv run ruff check and uv run ruff format --check on branch_verdicts.py print no error.",
    "interface": "Module bootstrap_harness.tickets.cleanup.branch_verdicts, class BranchVerdicts:\n  def __init__(self, done: Optional[DoneTickets] = None, classifier: Optional[BranchClassifier] = None, printer: Optional[BranchPrinter] = None, cleaner: Optional[BranchCleaner] = None, keeper: Optional[TaskWorktrees] = None, logger: Optional[Logger] = None) -> None   # new attribute keeper = keeper if keeper else TaskWorktrees()\n  def verdicts(self, main: Path, fetch: bool) -> Tuple[str, List[BranchVerdict]]\n      # as today, then returns (ref, self.keeper.keep(main, verdicts, open_ids)), where open_ids = set(ledger.open_tickets(main)) is read once and also given to the classifier\n  def show(self, verdicts: List[BranchVerdict], ref: str) -> None   # unchanged\n  def clean(self, main: Path, verdicts: List[BranchVerdict], dry_run: bool) -> None\n      # first self.printer.out(f\"📌 {verdict.worktree} kept: {verdict.reason}\") for each verdict of self.keeper.kept(verdicts), dry run or not; then self.cleaner.clean(main, verdicts, dry_run) as today (a kept verdict is BranchKind.OPEN, so it is never deleted)\n\nModule bootstrap_harness.tickets.cleanup.task_worktrees (.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py):\n  class TaskWorktrees:\n    KEPT_PREFIX: ClassVar[str] = \"the last worktree of a task not integrated\"\n    HAND_OFF_FOLDERS: ClassVar[Tuple[str, ...]] = (\"pending\", \"applied\", \"refused\")\n    __init__(self, git: Optional[TicketGit] = None, states: Optional[TicketStates] = None, logger: Optional[Logger] = None) -> None\n    ticket_of(self, worktree: Path) -> Optional[str]   # <git dir>/erp-ticket\n    task_of(self, main: Path, ticket: str, worktree: Path, branch: str) -> Optional[str]   # from hand-off records\n    keep(self, main: Path, verdicts: List[BranchVerdict], open_ids: Set[str]) -> List[BranchVerdict]\n        # the last worker worktree (latest erp-ticket mtime) of each (ticket, task) of an open ticket whose task is not integrated (a worktree with no known task is its own group) becomes BranchVerdict(name, BranchKind.OPEN, f\"{KEPT_PREFIX}: {ticket} {task or 'task unknown'}, kept until it is integrated\", remote=False, worktree=..., own_kind=former kind) when it was deletable; every other verdict unchanged, same order\n    kept(self, verdicts: List[BranchVerdict]) -> List[BranchVerdict]   # reason starts with KEPT_PREFIX",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "TicketVerifier writes the verdict file on every path",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09",
      "K10"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/checks/ticket_verifier.py"
    ],
    "brief": "Make TicketVerifier (.claude/scripts/bootstrap_harness/checks/ticket_verifier.py) write the done check's verdict file whichever path the check takes: the checks run (run_checks), changes that do not merge onto develop (conflict_checks), or a reused verdict (reused_checks). The verdict it returns, which checks.py prints, keeps the same keys and values as today. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 1, 4 and 5, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nFollow AGENT.md 'Harness code':\n- update the class docstring (Attributes:, and Notes: on the file);\n- lazy logs, with INFO for the file written;\n- standard library only.\n\nThe tests are tests/harness/checks/verdicts/test_verdict_written.py (K03); the existing tests of tests/harness/checks must still pass unchanged.\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.ticket_verifier, class TicketVerifier:\n  def __init__(self, runner: Optional[CheckCommands] = None, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # unchanged; new attribute verdict_file: VerdictFile = VerdictFile(self.repository)\n  def write_verdict(self, checks: TicketChecks, verdict: JsonTypes.Object, entries: Optional[List[CheckEntry]] = None) -> Path\n      # returns self.verdict_file.write(checks.ticket, verdict, entries if entries is not None else checks.entries)\n  def run_checks(self, ticket: str, base: str, changed: List[str], root: Path, onto: Optional[CheckBase] = None) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning\n  def conflict_checks(self, ticket: str, onto: CheckBase, files: List[str]) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning\n  def reused_checks(self, ticket: str, recorded: JsonTypes.Object, root: Optional[Path] = None) -> JsonTypes.Object\n      # return unchanged (with \"reused\"); writes the file with entries: for each reused passed check name CheckEntry(name, \"\", None, CheckStatus.PASSED, \"\", reason=f\"reused from the verdict of {at}\"), then for each recorded not_applicable string a CheckEntry(name before the first \": \", \"\", None, CheckStatus.SKIPPED, \"\", reason after it; the whole string as name and \"\" as reason when there is no \": \"), then checks.entries.\n  def verdict_of(self, checks: TicketChecks) -> JsonTypes.Object   # unchanged: {\"passed\", \"failures\", \"not_applicable\", \"passed_checks\"}\n\nModule bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:\n  FILE_NAME = \"verdict.json\"; PAGE_SIZE_CHARS = 20000\n  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n  path(self, ticket: str) -> Path   # repository/docs/tickets/<ID>/tests-evidences/verdict.json\n  clear(self, ticket: str) -> None\n  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path   # {\"ticket\", \"passed\" (verdict passed and every entry PASSED or SKIPPED), \"checks\": [e.to_json()], \"reused\" when the verdict has it}\n  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError\n  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object\n  routes(self, ticket: str) -> List[JsonTypes.Object]\n\nModels: bootstrap_harness.checks.models.check_status.CheckStatus (StrEnum: PASSED \"passed\", FAILED \"failed\", SKIPPED \"skipped\", TIMED_OUT \"timed-out\"); bootstrap_harness.checks.models.check_entry.CheckEntry (frozen dataclass: name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = \"\", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object); SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.\nTicketChecks (bootstrap_harness.checks.ticket_checks) gains entries: List[CheckEntry]: a check whose exit code is 124 (CheckCommands.TIMED_OUT_CODE) is recorded as TIMED_OUT and stays a failure.",
    "done_when": "uv run pytest tests/harness/checks -n 2 passes (test_verdict_written.py and every test that existed before); uv run ruff check and uv run ruff format --check on ticket_verifier.py print no error.",
    "interface": "Module bootstrap_harness.checks.ticket_verifier, class TicketVerifier:\n  def __init__(self, runner: Optional[CheckCommands] = None, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # unchanged; new attribute verdict_file: VerdictFile = VerdictFile(self.repository)\n  def write_verdict(self, checks: TicketChecks, verdict: JsonTypes.Object, entries: Optional[List[CheckEntry]] = None) -> Path\n      # returns self.verdict_file.write(checks.ticket, verdict, entries if entries is not None else checks.entries)\n  def run_checks(self, ticket: str, base: str, changed: List[str], root: Path, onto: Optional[CheckBase] = None) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning\n  def conflict_checks(self, ticket: str, onto: CheckBase, files: List[str]) -> JsonTypes.Object   # return unchanged; writes the verdict file before returning\n  def reused_checks(self, ticket: str, recorded: JsonTypes.Object, root: Optional[Path] = None) -> JsonTypes.Object\n      # return unchanged (with \"reused\"); writes the file with entries: for each reused passed check name CheckEntry(name, \"\", None, CheckStatus.PASSED, \"\", reason=f\"reused from the verdict of {at}\"), then for each recorded not_applicable string a CheckEntry(name before the first \": \", \"\", None, CheckStatus.SKIPPED, \"\", reason after it; the whole string as name and \"\" as reason when there is no \": \"), then checks.entries.\n  def verdict_of(self, checks: TicketChecks) -> JsonTypes.Object   # unchanged: {\"passed\", \"failures\", \"not_applicable\", \"passed_checks\"}\n\nModule bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:\n  FILE_NAME = \"verdict.json\"; PAGE_SIZE_CHARS = 20000\n  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n  path(self, ticket: str) -> Path   # repository/docs/tickets/<ID>/tests-evidences/verdict.json\n  clear(self, ticket: str) -> None\n  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path   # {\"ticket\", \"passed\" (verdict passed and every entry PASSED or SKIPPED), \"checks\": [e.to_json()], \"reused\" when the verdict has it}\n  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError\n  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object\n  routes(self, ticket: str) -> List[JsonTypes.Object]\n\nModels: bootstrap_harness.checks.models.check_status.CheckStatus (StrEnum: PASSED \"passed\", FAILED \"failed\", SKIPPED \"skipped\", TIMED_OUT \"timed-out\"); bootstrap_harness.checks.models.check_entry.CheckEntry (frozen dataclass: name: str, command: str, exit_code: Optional[int], status: CheckStatus, output: str, reason: str = \"\", failures: Tuple[Dict[str, Union[str, bool]], ...] = (); passed property; to_json() -> JsonTypes.Object); SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.\nTicketChecks (bootstrap_harness.checks.ticket_checks) gains entries: List[CheckEntry]: a check whose exit code is 124 (CheckCommands.TIMED_OUT_CODE) is recorded as TIMED_OUT and stays a failure.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "checks.py --page reads the verdict file in pages, and a run clears the old one",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/checks/commands/checks_command.py"
    ],
    "brief": "Extend ChecksCommand (.claude/scripts/bootstrap_harness/checks/commands/checks_command.py), the done check checks.py, in two ways:\n- `--ticket <ID> --page <offset> [--page-size <chars>]` prints one page of the verdict file and runs no check.\n- A normal run first clears the verdict file of an earlier run, so that a killed run never leaves an old verdict to be routed.\nThe command file .claude/scripts/tickets/checks.py is unchanged. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 2, 3 and 5. Also D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): without --page, the printed JSON verdict and the exit codes are those of today. This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nFollow AGENT.md 'Harness code':\n- the command parses its arguments as it does today (_option);\n- a refusal it prints itself is logged at INFO;\n- stdout holds only the JSON.\nUpdate USAGE and the class docstring's Notes: to describe:\n- the verdict file docs/tickets/<ID>/tests-evidences/verdict.json;\n- --page and --page-size;\n- the page size of 20000 characters, where a page never cuts a check.\n\nThe tests are tests/harness/checks/verdicts/test_verdict_page_command.py (K04).\n\nInterface (the tests and the code meet on it): Module bootstrap_harness.checks.commands.checks_command, class ChecksCommand(HarnessCommand):\n  New ClassVars: PAGE_OPTION: ClassVar[str] = \"--page\"; PAGE_SIZE_OPTION: ClassVar[str] = \"--page-size\".\n  New attribute: verdict_file: VerdictFile   # VerdictFile() on CheckRepository.ROOT, set in __init__; tests replace it\n  def handle(self, argv: List[str]) -> int\n    - \"--ticket <ID> --page <offset> [--page-size <chars>]\": runs no check, touches no tree; prints json.dumps(self.verdict_file.page(ticket, offset, size_chars)) as one stdout line and returns 0 (size_chars None when --page-size is absent). SEVerdictFileError -> its message on stderr, nothing on stdout, returns 1. A ticket not matching CheckRepository.TICKET_ID, or a value of --page or --page-size that is not an integer -> USAGE on stderr, returns 2.\n    - Without --page: as today (same printed JSON verdict, same exit codes 0/1/2), but self.verdict_file.clear(ticket) runs once the ticket is valid and before any check, so a killed run leaves no verdict of an earlier run.\n\nModule bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:\n  FILE_NAME = \"verdict.json\"; PAGE_SIZE_CHARS = 20000\n  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n  path(self, ticket: str) -> Path   # repository/docs/tickets/<ID>/tests-evidences/verdict.json\n  clear(self, ticket: str) -> None\n  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path\n  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError\n  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object   # {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\", \"checks\"}; raises SEVerdictFileError for offset < 0, offset > total, size_chars < 1, or a missing/unreadable file\n  routes(self, ticket: str) -> List[JsonTypes.Object]\n\nModels: CheckStatus (bootstrap_harness.checks.models.check_status, StrEnum: \"passed\", \"failed\", \"skipped\", \"timed-out\"), CheckEntry (bootstrap_harness.checks.models.check_entry, frozen dataclass: name, command, exit_code: Optional[int], status: CheckStatus, output, reason = \"\", failures = ()), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.",
    "done_when": "uv run pytest tests/harness/checks -n 2 passes (test_verdict_page_command.py and every test that existed before); uv run ruff check and uv run ruff format --check on checks_command.py print no error.",
    "interface": "Module bootstrap_harness.checks.commands.checks_command, class ChecksCommand(HarnessCommand):\n  New ClassVars: PAGE_OPTION: ClassVar[str] = \"--page\"; PAGE_SIZE_OPTION: ClassVar[str] = \"--page-size\".\n  New attribute: verdict_file: VerdictFile   # VerdictFile() on CheckRepository.ROOT, set in __init__; tests replace it\n  def handle(self, argv: List[str]) -> int\n    - \"--ticket <ID> --page <offset> [--page-size <chars>]\": runs no check, touches no tree; prints json.dumps(self.verdict_file.page(ticket, offset, size_chars)) as one stdout line and returns 0 (size_chars None when --page-size is absent). SEVerdictFileError -> its message on stderr, nothing on stdout, returns 1. A ticket not matching CheckRepository.TICKET_ID, or a value of --page or --page-size that is not an integer -> USAGE on stderr, returns 2.\n    - Without --page: as today (same printed JSON verdict, same exit codes 0/1/2), but self.verdict_file.clear(ticket) runs once the ticket is valid and before any check, so a killed run leaves no verdict of an earlier run.\n\nModule bootstrap_harness.checks.verdicts.verdict_file, class VerdictFile:\n  FILE_NAME = \"verdict.json\"; PAGE_SIZE_CHARS = 20000\n  __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n  path(self, ticket: str) -> Path   # repository/docs/tickets/<ID>/tests-evidences/verdict.json\n  clear(self, ticket: str) -> None\n  write(self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry]) -> Path\n  read(self, ticket: str) -> JsonTypes.Object   # raises SEVerdictFileError\n  page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object   # {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\", \"checks\"}; raises SEVerdictFileError for offset < 0, offset > total, size_chars < 1, or a missing/unreadable file\n  routes(self, ticket: str) -> List[JsonTypes.Object]\n\nModels: CheckStatus (bootstrap_harness.checks.models.check_status, StrEnum: \"passed\", \"failed\", \"skipped\", \"timed-out\"), CheckEntry (bootstrap_harness.checks.models.check_entry, frozen dataclass: name, command, exit_code: Optional[int], status: CheckStatus, output, reason = \"\", failures = ()), SEVerdictFileError(Exception) from bootstrap_harness.checks.models.exceptions.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "ticket-run.js routes every verify failure from the verdict file's pages",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K11",
      "K12"
    ],
    "files": [
      ".claude/workflows/ticket-run.js"
    ],
    "brief": "In .claude/workflows/ticket-run.js, after each verifier call, read the verdict file in pages with `checks.py --ticket <ID> --page <offset>` and route every failure from it, not from the verifier agent's printed report. This holds in the Verify loop and in the verify after review. Applies REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), criteria 2 to 4, and REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): the failures go to their owners through the existing offendersOf and ownersOf. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) also applies: when the file cannot be read (checks.py killed, a home without --page), the verifier's report is used exactly as today. This is the bootstrap harness of D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nRules:\n- Each page is one runner step through the existing runExactly (L-31, L-35: one command line from the home). The decision comes from the exit code and the parsed JSON, never from an agent's reading.\n- Keep verifyPrompt and the VERDICT schema unchanged.\n- Write a short comment above the new functions, as the file does for its other rules, naming REQ-T06-12.\n\nThe tests are tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py (K05). Every existing test of tests/harness/workflows must pass unchanged: in them the page command prints nothing, so the verifier's report decides.\n\nInterface (the tests and the code meet on it): In .claude/workflows/ticket-run.js (no Python module):\n- New constant VERDICT_PAGES_MAX = 50, and new top-level functions async function verdictFromFile(phaseName) (returns the verdict read from the file, or null) and async function verify(label, phaseName) (calls the verifier agent with verifyPrompt() and the label, then verdictFromFile; returns the file's verdict when it reads, else the verifier's report).\n- verify is called where the verifier ran before: label `verifier round ${round + 1}` in phase 'Verify' and `verifier after review ${round + 1}` in phase 'Review' (labels unchanged).\n- verdictFromFile reads page after page. Each page is one runner step through runExactly(HOME, ...), running exactly `python3 .claude/scripts/tickets/checks.py --ticket ${ID} --page ${offset}`, label `verdict page ${offset}`, the same phase. It starts at offset 0 and follows next_offset until it is null, at most VERDICT_PAGES_MAX pages.\n- A page is the JSON line {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\" (int or null), \"checks\": [{\"name\", \"command\", \"exit_code\", \"status\" (\"passed\"|\"failed\"|\"skipped\"|\"timed-out\"), \"output\", \"reason\", \"failures\": [{\"check\", \"file\", \"detail\", \"environment\"}]}]}.\n- The file reads when every page exits 0, its output parses (jsonOf) as an object with a checks array, and next_offset is null or greater than offset. Its verdict is then:\n  - passed: the first page's passed === true and no check has status 'failed' or 'timed-out';\n  - failures: every check's failures, in page and check order;\n  - not_applicable: `${name}: ${reason}` for each 'skipped' check.\n  It is logged as `Verify: routed from verdict.json, <n> failure(s) in <p> page(s) (REQ-T06-12)`.\n- Otherwise null is returned, the verifier's report is used as today, and the log is exactly `Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)`.\n- Fix rounds (offendersOf, ownersOf), the environment detection and the final status all use the verdict verify returns.",
    "done_when": "uv run pytest tests/harness/workflows -n 2 passes (test_verdict_pages_routing.py and every test that existed before); node --check .claude/workflows/ticket-run.js exits 0.",
    "interface": "In .claude/workflows/ticket-run.js (no Python module):\n- New constant VERDICT_PAGES_MAX = 50, and new top-level functions async function verdictFromFile(phaseName) (returns the verdict read from the file, or null) and async function verify(label, phaseName) (calls the verifier agent with verifyPrompt() and the label, then verdictFromFile; returns the file's verdict when it reads, else the verifier's report).\n- verify is called where the verifier ran before: label `verifier round ${round + 1}` in phase 'Verify' and `verifier after review ${round + 1}` in phase 'Review' (labels unchanged).\n- verdictFromFile reads page after page. Each page is one runner step through runExactly(HOME, ...), running exactly `python3 .claude/scripts/tickets/checks.py --ticket ${ID} --page ${offset}`, label `verdict page ${offset}`, the same phase. It starts at offset 0 and follows next_offset until it is null, at most VERDICT_PAGES_MAX pages.\n- A page is the JSON line {\"ticket\", \"passed\", \"offset\", \"size_chars\", \"total\", \"next_offset\" (int or null), \"checks\": [{\"name\", \"command\", \"exit_code\", \"status\" (\"passed\"|\"failed\"|\"skipped\"|\"timed-out\"), \"output\", \"reason\", \"failures\": [{\"check\", \"file\", \"detail\", \"environment\"}]}]}.\n- The file reads when every page exits 0, its output parses (jsonOf) as an object with a checks array, and next_offset is null or greater than offset. Its verdict is then:\n  - passed: the first page's passed === true and no check has status 'failed' or 'timed-out';\n  - failures: every check's failures, in page and check order;\n  - not_applicable: `${name}: ${reason}` for each 'skipped' check.\n  It is logged as `Verify: routed from verdict.json, <n> failure(s) in <p> page(s) (REQ-T06-12)`.\n- Otherwise null is returned, the verifier's report is used as today, and the log is exactly `Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)`.\n- Fix rounds (offendersOf, ownersOf), the environment detection and the final status all use the verdict verify returns.",
    "wave": 5
  }
]
```

</details>
