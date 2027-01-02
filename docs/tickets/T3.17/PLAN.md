# 🎫 T3.17: A verified assignee before a ticket is planned or run

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📜 D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F9-03 Claim a ticket](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T03-07 The person behind each account](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.17 gives the bootstrap harness the claim rule of BR-F5-11 and D44, which becomes TKT-36: a ticket is planned or run only when it is assigned on the tracker to the person's verified account. Nothing about the claim rule changes in this version. The only fix is that K12, the byte-budget task, is now a test-writer in wave 1 with no dependencies, as check_plan.py asks.

Wave 1 has six test-writer tasks:
- K01: the frozen data holder `TicketClaim`.
- K02: `ClaimTracker`, which reads `gh api user` and never git config, reads the issue's assignees and writes the assignee.
- K03: `ClaimRule`, which reads, claims once the person confirms, and words the one line of each case.
- K04: the `tickets.py claim --ticket <ID> [--yes]` sub-command.
- K05: the claim gate in ticket-plan.js and ticket-run.js, which `--force` never skips.
- K12: makes room in the byte budgets of tests/harness/rules/helpers.py for the TKT-36 index entry, before that entry is written.

The implementers follow:
- K06: the data holder.
- K07: the tracker.
- K08: the rule.
- K09: the sub-command and the tickets-claim skill (TKT-34).
- K10: the workflow gate.

K11 is a doc-writer task that writes the rule: its page, its index entry (kept within the 500 bytes K12 reserved), its enforcers and its row in the rules README. The start rule (`tickets.py check`, BR-F5-08) is unchanged (D47).

## 🧐 Assumptions

- The roadmap row names the skill tickets-claim and the rule TKT-36 but not the exact check commands or how the account is verified in the bootstrap harness; the plan fixes them, most conservatively (nothing starts when the account cannot be verified).
- Reassignment (ticket reassign) and hscaffold whoami --set are Proposed by BR-F5-11 for the engine; this ticket builds neither.
- Several tickets at once (UC-F5-09), automation accounts and trackers with no assignee field are in BR-F5-11 for the engine; the roadmap row does not give them to this ticket, so they stay out unless the bootstrap harness already needs them.
- BR-F5-11 and D44 await the owner's confirmation of their Proposed items.
- check_ticket.py was not run by me; the workflow runs it.
- The bootstrap harness reads the ticket's tracker issue from `.claude/github.json` (`repo`, and `issues[<ID>].number`). It reads the person's verified account with `gh api user` and never falls back to `git config` (REQ-T03-07). A ticket with no issue there may not start.
- Both the claim gate and the skill use the same command, `tickets.py claim --ticket <ID> [--yes]`, a new sub-command of the existing `tickets.py`. The person's confirmation that D47 and BR-F5-11 ask for is the `--yes` passed through the tickets-claim skill (TKT-34). No PreToolUse confirmation hook is added, so `confirmed` is false in command-skills.json.
- Only a ticket with nobody assigned is ever assigned. A ticket assigned to someone else is never taken over, even with `--yes`. Reassigning it is left to the assignee or the team lead, outside the harness.
- The claim is a separate gate step. `--force` of the start rule never skips it, and `tickets.py check` and the start rule are unchanged (BR-F5-08, D47).
- The rule is recorded as TKT-36 of the bootstrap harness, with its page, its index entry, its enforcers and its row in the rules README (TKT-22).
- The byte-budget task (K12) runs in wave 1, as check_plan.py requires of a test-writer, before the index entry exists. It reserves 500 bytes, as was done for TKT-35. K11 keeps the TKT-36 entry within those 500 bytes and leaves helpers.py alone.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K12](#k12) | 6 of 6 |
| 2 | [K06](#k06), [K07](#k07), [K10](#k10) | 3 of 3 |
| 3 | [K08](#k08) | 1 of 1 |
| 4 | [K09](#k09) | 1 of 1 |
| 5 | [K11](#k11) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the TicketClaim data holder | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of ClaimTracker, the gh gateway of the claim | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests of ClaimRule: read, claim and the message of each case | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests of the tickets.py claim sub-command | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests of the claim gate in ticket-plan.js and ticket-run.js | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K12](#k12) Room in the byte budget of the always-loaded rules for TKT-36 | 🧪 test-writer | none | none |
| 2 | [K06](#k06) TicketClaim data holder | 🐍 implementer | [K01](#k01) | [K08](#k08) |
| 2 | [K07](#k07) ClaimTracker: the verified account and the assignees through gh | 🐍 implementer | [K02](#k02) | [K08](#k08) |
| 2 | [K10](#k10) The claim gate in ticket-plan.js and ticket-run.js | 🐍 implementer | [K05](#k05) | [K11](#k11) |
| 3 | [K08](#k08) ClaimRule: read, claim on confirmation, and the message | 🐍 implementer | [K03](#k03), [K06](#k06), [K07](#k07) | [K09](#k09) |
| 4 | [K09](#k09) tickets.py claim sub-command and the tickets-claim skill | 🐍 implementer | [K04](#k04), [K08](#k08) | [K11](#k11) |
| 5 | [K11](#k11) The rule TKT-36: its page, index entry, enforcers and row | 📝 doc-writer | [K09](#k09), [K10](#k10) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the TicketClaim data holder"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of ClaimTracker, the gh gateway of the claim"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of ClaimRule: read, claim and the message of each case"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the tickets.py claim sub-command"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the claim gate in ticket-plan.js and ticket-run.js"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Room in the byte budget of the always-loaded rules for TKT-36"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>TicketClaim data holder"]:::implementer
    K07["K07 · 🐍 implementer<br/>ClaimTracker: the verified account and the assignees through gh"]:::implementer
    K10["K10 · 🐍 implementer<br/>The claim gate in ticket-plan.js and ticket-run.js"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>ClaimRule: read, claim on confirmation, and the message"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 🐍 implementer<br/>tickets.py claim sub-command and the tickets-claim skill"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 📝 doc-writer<br/>The rule TKT-36: its page, index entry, enforcers and row"]:::doc_writer
  end
  K01 --> K06
  K02 --> K07
  K05 --> K10
  K03 --> K08
  K06 --> K08
  K07 --> K08
  K04 --> K09
  K08 --> K09
  K09 --> K11
  K10 --> K11
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the TicketClaim data holder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/harness/tickets/claims/models/test_ticket_claim.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/models/test_ticket_claim.py -n 2` collects the tests and they fail only because `bootstrap_harness.tickets.claims.models.ticket_claim` does not exist yet; `uv run ruff check tests/harness/tickets/claims/models/test_ticket_claim.py` passes.

**Brief:**

Write the tests of the frozen dataclass `TicketClaim`, the result of a claim (TKT-36). They fail until K06 writes it. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md). One class, `TestTicketClaim`, in `tests/harness/tickets/claims/models/test_ticket_claim.py`. Use no `__init__.py`, no `unittest.mock`, test names written as sentences, and `pytest.mark.parametrize` for the cases of one behaviour (AGENT.md, Tests). Cover each property on the interface:
- `verified` is False for None and for an empty login.
- `mine` is True only when the verified account is among the assignees, and False when the assignees are None (unread).
- `unassigned` is True only for `()`, never for None.
- `others` keeps the tracker's order and leaves out the account.
- `may_start` is False without an issue.
- The instance is frozen: assigning a field raises `dataclasses.FrozenInstanceError`.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`, imported as `from bootstrap_harness.tickets.claims.models.ticket_claim import TicketClaim` (`.claude/scripts` is on pytest's pythonpath).

`@dataclass(frozen=True) class TicketClaim:` (no base class). Its fields, in this order:
- `ticket: str`: the ticket ID.
- `issue: Optional[int]`: the ticket's issue number on the tracker, None when `.claude/github.json` names none.
- `account: Optional[str]`: the login of the person's verified account, None when it cannot be verified.
- `assignees: Optional[Tuple[str, ...]]`: the logins assigned to the issue on the tracker, in the tracker's order. `()` when nobody is assigned, None when they could not be read.

Read-only properties, with no other method, no logging and no exception:
- `verified -> bool`: `account` is a non-empty string.
- `mine -> bool`: `verified` and `assignees is not None` and `account in assignees`.
- `unassigned -> bool`: `assignees == ()`, so False when `assignees` is None.
- `others -> Tuple[str, ...]`: the assignees other than `account`, in order, and `()` when `assignees` is None.
- `may_start -> bool`: `issue is not None and mine`.

### <a id="k02"></a>K02: Tests of ClaimTracker, the gh gateway of the claim

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/harness/tickets/claims/test_claim_tracker.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/test_claim_tracker.py -n 2` collects the tests and they fail only because `bootstrap_harness.tickets.claims.claim_tracker` does not exist yet; `uv run ruff check tests/harness/tickets/claims/test_claim_tracker.py` passes.

**Brief:**

Write the tests of `ClaimTracker`, which reads the person's verified account and the ticket issue's assignees on GitHub through `gh`, and writes the assignee (TKT-36). They fail until K07 writes it. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md: no fallback to `git config`), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md). One class, `TestClaimTracker`, in `tests/harness/tickets/claims/test_claim_tracker.py`, self-contained (no shared helpers file).

Use no mocks. Use a fake `gh` executable, as `tests/harness/board/test_board.py` does: a Python script written in `tmp_path / "bin"` with `#!<sys.executable>`, put first on `PATH` with `monkeypatch.setenv`. It answers the three exact argument lists of the interface from a JSON state file of the test, logs every call it receives to a file, and exits 1 for anything else. The tests' `main` is a `tmp_path` folder holding `.claude/github.json` with `{"repo": "owner/name", "issues": {"T9.01": {"number": 4}}}`.

Cover:
- `repository` and `issue_of` read the file, and give None when the file, the key or the ticket is missing.
- `verified_account` returns the login gh prints. It returns None when gh exits 1, prints nothing, or is not on `PATH` (a `PATH` holding only an empty folder).
- **`verified_account` never reads git**: with `GIT_AUTHOR_NAME`, `GIT_COMMITTER_NAME` and a `git config user.name` set in a repository at `main`, and gh failing, it returns None.
- `assignees` returns the logins in order, `()` for none, and None on a gh failure.
- `assign` sends exactly the POST of the interface, and returns True on exit 0 and False on exit 1.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py`, imported as `from bootstrap_harness.tickets.claims.claim_tracker import ClaimTracker`.

`class ClaimTracker:` (no base class):
- `GITHUB_STATE: ClassVar[Path] = Path(".claude/github.json")`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def repository(self, main: Path) -> Optional[str]`: the string `"repo"` of `main / GITHUB_STATE`, None when the file or the key is missing.
- `def issue_of(self, main: Path, ticket: str) -> Optional[int]`: `issues[ticket]["number"]` of the same file, None when the file, the ticket or the number is missing.
- `def verified_account(self, main: Path) -> Optional[str]`: runs exactly `["gh", "api", "user", "--jq", ".login"]` with `cwd=main`. It returns the stripped stdout when gh exits 0 and prints a login. It returns None when gh exits non-zero, prints nothing, or is not installed (`FileNotFoundError` is caught). **It never runs git and never reads `user.name`, `user.email` or the `GIT_*` variables.**
- `def assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]`: runs exactly `["gh", "api", f"repos/{repo}/issues/{issue}", "--jq", ".assignees[].login"]` with `cwd=main`. It returns the non-empty stripped stdout lines, in order, when gh exits 0 (`()` when there are none), and None when gh fails or is missing.
- `def assign(self, main: Path, repo: str, issue: int, login: str) -> bool`: runs exactly `["gh", "api", "-X", "POST", f"repos/{repo}/issues/{issue}/assignees", "-f", f"assignees[]={login}"]` with `cwd=main`. It returns True when gh exits 0, and False when it fails or is missing.

No method raises: a failure is logged at WARNING and given as None or False.

### <a id="k03"></a>K03: Tests of ClaimRule: read, claim and the message of each case

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/harness/tickets/claims/test_claim_rule.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/test_claim_rule.py -n 2` collects the tests and they fail only because `bootstrap_harness.tickets.claims.claim_rule` does not exist yet; `uv run ruff check tests/harness/tickets/claims/test_claim_rule.py` passes.

**Brief:**

Write the tests of `ClaimRule`, the claim rule of the bootstrap harness (TKT-36). It reads a ticket's claim, assigns the verified account once the person confirms, and words the one line the person sees. The tests fail until K08 writes it. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md, its table of cases), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). One class, `TestClaimRule`, in `tests/harness/tickets/claims/test_claim_rule.py`, self-contained.

Use no mocks. Use a real `ClaimTracker` with a fake `gh` on `PATH` (`monkeypatch.setenv`), written in `tmp_path / "bin"` as in `tests/harness/board/test_board.py`. It answers the three exact gh argument lists of the interface from a JSON state file: the user login or a failure, and the assignees per issue. The POST appends the login to the issue's assignees in that file, so a read after it sees the new assignee. It logs every call. The tests' `main` is a `tmp_path` folder with `.claude/github.json` = `{"repo": "owner/name", "issues": {"T9.01": {"number": 4}}}`.

Cover each acceptance criterion of TICKET.md, asserting the exact message strings of the interface:
- Unassigned and unconfirmed: the proposal "will be assigned to you (@me)", no POST, `may_start` False.
- Unassigned and confirmed: one POST, then `may_start` True and the ✅ line.
- Already mine: ✅ with no POST, confirmed or not (AC4).
- Someone else, even confirmed: the ✋ line naming @other, no POST, `may_start` False (AC3).
- Account unverifiable, with git identity variables set: the ❌ line, which names no git user, and no POST (AC2).
- No issue in github.json, and assignees unreadable: their ❌ lines.
- A POST that fails: the "could not be assigned" line.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`, imported as `from bootstrap_harness.tickets.claims.claim_rule import ClaimRule`. It builds on:
- `bootstrap_harness.tickets.claims.models.ticket_claim.TicketClaim`: `@dataclass(frozen=True)` with fields `ticket: str`, `issue: Optional[int]`, `account: Optional[str]`, `assignees: Optional[Tuple[str, ...]]`. Its properties are `verified -> bool` (account non-empty), `mine -> bool` (verified and assignees is not None and account in assignees), `unassigned -> bool` (assignees == ()), `others -> Tuple[str, ...]` (the assignees but account, in order; () when None) and `may_start -> bool` (issue is not None and mine).
- `bootstrap_harness.tickets.claims.claim_tracker.ClaimTracker`: `__init__(self, logger: Optional[Logger] = None)`, `repository(self, main: Path) -> Optional[str]`, `issue_of(self, main: Path, ticket: str) -> Optional[int]`, `verified_account(self, main: Path) -> Optional[str]` (runs `gh api user --jq .login`, never git), `assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]` (runs `gh api repos/<repo>/issues/<issue> --jq .assignees[].login`) and `assign(self, main: Path, repo: str, issue: int, login: str) -> bool` (runs `gh api -X POST repos/<repo>/issues/<issue>/assignees -f assignees[]=<login>`).

`class ClaimRule:` (no base class):
- `SKILL: ClassVar[str] = "tickets-claim"`
- `def __init__(self, tracker: Optional[ClaimTracker] = None, logger: Optional[Logger] = None) -> None`: `tracker` defaults to `ClaimTracker()`.
- `def read(self, main: Path, ticket: str) -> TicketClaim`: reads issue = `tracker.issue_of`, repo = `tracker.repository`, and account = `tracker.verified_account(main)`, always. assignees = `tracker.assignees(main, repo, issue)` when both repo and issue are known, else None. It writes nothing.
- `def claim(self, main: Path, ticket: str, confirmed: bool) -> TicketClaim`: calls `read`. Only when `confirmed` and the claim has its issue and repository, is `verified` and is `unassigned`, it calls `tracker.assign(main, repo, issue, account)` and returns a fresh `read`. Otherwise it returns the claim read, unchanged. **It never assigns a ticket assigned to someone else, never without `confirmed`, never without a verified account.**
- `def message(self, claim: TicketClaim, confirmed: bool) -> str`: the first case that applies, in this order (`t` the ticket, `n` the issue, `a` the account):
  1. issue None: `f"❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one."`
  2. account None: `f"❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config."`
  3. assignees None: `f"❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts."`
  4. mine: `f"✅ {t} is assigned to you (@{a}) on the tracker: it may start."`
  5. assigned to others only: `f"✋ {t} is assigned to {', '.join('@' + o for o in claim.others)}. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it."`
  6. unassigned, not confirmed: `f"❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes."`
  7. unassigned, confirmed (the write failed): `f"❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts."`

No method raises.

### <a id="k04"></a>K04: Tests of the tickets.py claim sub-command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/harness/tickets/claims/test_tickets_claim_command.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/test_tickets_claim_command.py -n 2` collects the tests and they fail only because `tickets.py` has no `claim` sub-command yet (the `check` test passes); `uv run ruff check tests/harness/tickets/claims/test_tickets_claim_command.py` passes.

**Brief:**

Write the end-to-end tests of `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]`, the command the skill `tickets-claim` runs (TKT-36, TKT-34). They fail until K09 adds it. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). One class, `TestTicketsClaimCommand`, in `tests/harness/tickets/claims/test_tickets_claim_command.py`.

Set up the repository with `make_repo` and `environment` from `tests.harness.tickets.helpers` (import them, do not change that file). Rewrite `.claude/github.json` of `main` to add `"repo": "owner/name"` to `GITHUB_STATE`: ticket `NEXT` (T9.01) is issue 4. Run the command as a child process, as `tests.harness.tickets.helpers.run` does, but with the environment's `PATH` led by a fake `gh` written in the test's `tmp_path`. The fake answers the three exact gh argument lists of the interface from a JSON state file, makes the POST append the login to the state, and logs its calls.

Cover:
- Unassigned, no `--yes`: exit 1, the ❓ line with "will be assigned to you (@me)", no POST (AC1).
- Unassigned with `--yes`: exit 0, one POST, the ✅ line (AC1).
- Already mine: exit 0, the ✅ line, no question and no POST (AC4).
- Assigned to @other, with or without `--yes`: exit 1, the ✋ line, no POST (AC3).
- gh failing while `GIT_AUTHOR_NAME` is "Test": exit 1, the ❌ account line, and stdout contains neither "Test" nor "test@example.com" (AC2).
- A ticket without an issue: exit 1, the ❌ issue line.
- `tickets.py check --ticket NEXT` prints the same as before: the start rule is unchanged (D47).

Interface (the tests and the code meet on it): Command line `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]`, run from the main checkout. The command file is unchanged. Its class is `bootstrap_harness.tickets.commands.tickets_command.TicketsCommand(HarnessCommand)`, which gains:
- a sub-parser `claim`, with `--ticket` (required) and `--yes` (`store_true`);
- the attribute `self.claims: ClaimRule`, built in `__init__` as `ClaimRule()`;
- `def _claim(self, main: Path, ticket: str, confirmed: bool) -> int`, under the Internal Helpers banner. It calls `self.claims.claim(main, ticket, confirmed)` and prints `self.claims.message(claim, confirmed)` as its one stdout line. It returns 0 when `claim.may_start`, else 1;
- a `case "claim":` in `_run` that returns `self._claim(main, args.ticket, args.yes)`.

Every other sub-command, `check` included, is unchanged.

`ClaimRule` is `bootstrap_harness.tickets.claims.claim_rule.ClaimRule`, which uses `ClaimTracker` (`bootstrap_harness.tickets.claims.claim_tracker`). Its gh calls are exactly:
- `gh api user --jq .login`: the verified login, never git config.
- `gh api repos/<repo>/issues/<n> --jq .assignees[].login`: one login per line.
- `gh api -X POST repos/<repo>/issues/<n>/assignees -f assignees[]=<login>`.

`<repo>` and `<n>` come from `.claude/github.json`: `repo`, and `issues[<ID>].number`.

The line printed, in this order of cases (`t` ticket, `n` issue, `a` login):
1. No issue: `❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.`
2. Unverified account: `❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.`
3. Assignees unread: `❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.`
4. Mine: `✅ {t} is assigned to you (@{a}) on the tracker: it may start.`
5. Others only: `✋ {t} is assigned to @o1, @o2. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.`
6. Unassigned without `--yes`: `❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.`
7. Unassigned with `--yes`, the write failed: `❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.`

Exit code 0 only for case 4 (after a successful `--yes` write too), 1 otherwise.

### <a id="k05"></a>K05: Tests of the claim gate in ticket-plan.js and ticket-run.js

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/harness/tickets/claims/test_claim_workflows.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/test_claim_workflows.py -n 2` collects the tests and the claim cases fail only because the workflows have no claim step yet; `uv run ruff check tests/harness/tickets/claims/test_claim_workflows.py` passes.

**Brief:**

Write the tests that the two ticket workflows claim the ticket before any agent or worktree starts, and that `--force` of the start rule never skips the claim (TKT-36). They fail until K10 changes the workflows. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md, "`--force` of BR-F5-08 never skips it"), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md). One class, `TestClaimWorkflows`, in `tests/harness/tickets/claims/test_claim_workflows.py`.

Use the workflow simulator of `tests.harness.workflows.helpers`: `simulate`, `step`, `calls_of`, `gate_commands`, `PLAN` and `RUN`. Read that file and `tests/harness/workflows/plan_fixes/test_plan_fix_round.py` for the answers a plan run needs and for how a run is given `--force`, and change neither. A command missing from the commands map answers exit 0 with no output, so the existing simulations go on passing. The key of the claim is `"tickets.py claim"`.

Cover:
- ticket-plan, claim exit 1 with the line `❓ T9.99 will be assigned to you (@me). ...`: `result["stopped"]` is the pinned text, that line is in `result["problems"]`, and no `ticket-writer` and no `planner` call was made.
- ticket-plan: the runner call labelled `claim T9.99` comes after the `done check T9.99` call and before the ticket-writer; with the claim at exit 0 the plan goes on as before.
- ticket-run, claim exit 1 in the gate: stopped with the same text, and no `ticket_tree.py prepare` ran.
- ticket-run with `--force` and claim exit 1: still stopped, nothing prepared (AC5).
- ticket-run with the claim at exit 0: runs as before.
- Text checks: the claim step of ticket-run.js's `GATE_STEPS` carries no `FORCE`, and the `when` of `prepare` names `'claim'` whatever `FORCE` is.

Interface (the tests and the code meet on it): `.claude/workflows/ticket-plan.js`:
- After the `tickets.py done` check and before the first `agent(` call (the ticket-writer), one runner step: `const claimed = await runExactly('', `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}`, { exit: 0, quiet: false }, { label: `claim ${ID}` })`.
- When `!claimed || !claimed.passed`, the workflow returns `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <the claim's output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-plan ${ID} again.` }`.

`.claude/workflows/ticket-run.js`:
- `GATE_STEPS` gains `{ name: 'claim', command: `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}` }`, with no `--force` and no `FORCE` in it.
- The `when` of the `prepare` step lists `'claim'` in both the FORCE and the non-FORCE case.
- After the plan check: `const claimCheck = verdictOf(gate.claim, { exit: 0, quiet: false })`. When it has not passed, the workflow returns, whatever `FORCE` is, `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <its output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-run ${ID} again.` }`.
- Every other step, label and verdict is unchanged: `const startRule = verdictOf(gate.start, { exit: 0, quiet: false })` stays.

The command `tickets.py claim --ticket <ID>` exits 0 only when the ticket is assigned on the tracker to the person's verified account, and prints one line.

### <a id="k12"></a>K12: Room in the byte budget of the always-loaded rules for TKT-36

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | none |

**Files** (only this task may change them in its wave):

- `tests/harness/rules/helpers.py`

**Done when:** `uv run pytest tests/harness/rules tests/harness/wiring -n 2` passes, and both `ALWAYS_LOADED_BUDGET` and `INDEX_BUDGET` exceed today's sizes by at least 500 bytes.

**Brief:**

Make room in the byte budgets of the files every session loads for the index entry of TKT-36, which K11 writes later in `.claude/rules/tickets.md` and keeps within 500 bytes. `tests/harness/rules/helpers.py` holds these budgets (TKT-22): `ALWAYS_LOADED_BUDGET` covers `CLAUDE.md`, `AGENT.md` and every `.claude/rules/*.md`, and `INDEX_BUDGET` covers the index alone. Specifications: D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md).

This task runs in wave 1, before the entry exists, so measure today's sizes with `always_loaded()` of that file (or `wc -c`):
- When the sum of `always_loaded()` plus 500 exceeds `ALWAYS_LOADED_BUDGET`, raise it by the smallest 500-byte step that holds it. TKT-35's entry was given 500 bytes this way.
- Do the same for `INDEX_BUDGET`, against the size of `.claude/rules/tickets.md` alone plus 500.
- Extend the comment above the budgets the way TKT-35's addition was written: "and 500 more for the index entry of TKT-36, the verified assignee that D44 asks of the bootstrap harness". Add this text only when a budget was raised.

When both budgets already leave 500 bytes of room, change nothing and say so. Change no other line and no other file. If a test of `tests/harness/rules` fails today for any other reason than size, report it and do not work around it (TKT-19).

### <a id="k06"></a>K06: TicketClaim data holder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/claims/models/__init__.py`
- `.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/models/test_ticket_claim.py -n 2` passes; `uv run ruff check .claude/scripts/bootstrap_harness/tickets/claims/models` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Create the data holder of a claim (TKT-36) so that K01's tests pass. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md: bootstrap harness only).

Follow AGENT.md, "Harness code":
- standard library only, `@dataclass(frozen=True)`, no module docstring;
- `from __future__ import annotations` and the import group comments;
- a Google docstring on the class (every field under `Attributes:`) and on each property;
- `Optional`/`Tuple` from `typing`, never `|`, never `Any`/`object`;
- British English.

Use `.claude/scripts/bootstrap_harness/tickets/group/models/group_row.py` as the model. Write `models/__init__.py` as the other `models/__init__.py` files of `bootstrap_harness` are. Do not create `claims/__init__.py`: K07 owns it.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`, imported as `from bootstrap_harness.tickets.claims.models.ticket_claim import TicketClaim` (`.claude/scripts` is on pytest's pythonpath).

`@dataclass(frozen=True) class TicketClaim:` (no base class). Its fields, in this order:
- `ticket: str`: the ticket ID.
- `issue: Optional[int]`: the ticket's issue number on the tracker, None when `.claude/github.json` names none.
- `account: Optional[str]`: the login of the person's verified account, None when it cannot be verified.
- `assignees: Optional[Tuple[str, ...]]`: the logins assigned to the issue on the tracker, in the tracker's order. `()` when nobody is assigned, None when they could not be read.

Read-only properties, with no other method, no logging and no exception:
- `verified -> bool`: `account` is a non-empty string.
- `mine -> bool`: `verified` and `assignees is not None` and `account in assignees`.
- `unassigned -> bool`: `assignees == ()`, so False when `assignees` is None.
- `others -> Tuple[str, ...]`: the assignees other than `account`, in order, and `()` when `assignees` is None.
- `may_start -> bool`: `issue is not None and mine`.

### <a id="k07"></a>K07: ClaimTracker: the verified account and the assignees through gh

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/claims/__init__.py`
- `.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/test_claim_tracker.py -n 2` passes; `uv run ruff check .claude/scripts/bootstrap_harness/tickets/claims` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Create `ClaimTracker` so that K02's tests pass. It reads the person's verified account (`gh api user`), reads the ticket issue's assignees, and writes the assignee on GitHub, the tracker of this repository. Specifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md: the verified account, **never `git config`**), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Run gh with `subprocess.run(..., capture_output=True, text=True, check=False, cwd=main)`, as `bootstrap_harness/tickets/group/done_tickets.py` does, catching `FileNotFoundError`. Do not use `GithubClient`, which raises `SystemExit`. Follow AGENT.md, "Harness code":
- standard library and `json` only;
- the logger argument last, stored as `self.logger = logger if logger else getLogger(__name__)`;
- every method logs (DEBUG for steps, INFO for the account or assignment found, WARNING for a gh failure), with lazy arguments and no secret;
- Google docstrings with `Args:`/`Returns:`, `encoding="utf-8"`, the Publicly Exposed Methods banner (28 `#`).

Write `claims/__init__.py` as the other package `__init__.py` files of `bootstrap_harness/tickets/` are.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py`, imported as `from bootstrap_harness.tickets.claims.claim_tracker import ClaimTracker`.

`class ClaimTracker:` (no base class):
- `GITHUB_STATE: ClassVar[Path] = Path(".claude/github.json")`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def repository(self, main: Path) -> Optional[str]`: the string `"repo"` of `main / GITHUB_STATE`, None when the file or the key is missing.
- `def issue_of(self, main: Path, ticket: str) -> Optional[int]`: `issues[ticket]["number"]` of the same file, None when the file, the ticket or the number is missing.
- `def verified_account(self, main: Path) -> Optional[str]`: runs exactly `["gh", "api", "user", "--jq", ".login"]` with `cwd=main`. It returns the stripped stdout when gh exits 0 and prints a login. It returns None when gh exits non-zero, prints nothing, or is not installed (`FileNotFoundError` is caught). **It never runs git and never reads `user.name`, `user.email` or the `GIT_*` variables.**
- `def assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]`: runs exactly `["gh", "api", f"repos/{repo}/issues/{issue}", "--jq", ".assignees[].login"]` with `cwd=main`. It returns the non-empty stripped stdout lines, in order, when gh exits 0 (`()` when there are none), and None when gh fails or is missing.
- `def assign(self, main: Path, repo: str, issue: int, login: str) -> bool`: runs exactly `["gh", "api", "-X", "POST", f"repos/{repo}/issues/{issue}/assignees", "-f", f"assignees[]={login}"]` with `cwd=main`. It returns True when gh exits 0, and False when it fails or is missing.

No method raises: a failure is logged at WARNING and given as None or False.

### <a id="k10"></a>K10: The claim gate in ticket-plan.js and ticket-run.js

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `.claude/workflows/ticket-plan.js`
- `.claude/workflows/ticket-run.js`
- `tests/harness/workflows/test_plan_facts_and_interfaces.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/test_claim_workflows.py tests/harness/workflows tests/harness/wiring/test_ticket_workflows.py -n 2` passes.

**Brief:**

Make both ticket workflows claim the ticket before any agent or worktree starts, so that K05's tests pass while every existing workflow test still passes unchanged. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md: "`--force` of BR-F5-08 never skips it"), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

In `ticket-plan.js`, add the runner step right after the `tickets.py done` check and its return, and before the ticket-writer agent. In `ticket-run.js`:
- Add the `claim` step to `GATE_STEPS` on one line that does not end with `]`: `tests/harness/wiring/test_ticket_workflows.py` cuts `GATE_STEPS` at the first `]\n`.
- Add `'claim'` to the `when` of `prepare` in both branches.
- Read the claim's verdict right after the plan check, and stop whatever `FORCE` is.

Add a short comment naming TKT-36 and BR-F5-11 above each change, in the style of the comments around them. Keep every existing label, step name and message: the simulations of `tests/harness/workflows/` and `tests/harness/wiring/test_ticket_workflows.py` must pass as they are.

Interface (the tests and the code meet on it): `.claude/workflows/ticket-plan.js`:
- After the `tickets.py done` check and before the first `agent(` call (the ticket-writer), one runner step: `const claimed = await runExactly('', `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}`, { exit: 0, quiet: false }, { label: `claim ${ID}` })`.
- When `!claimed || !claimed.passed`, the workflow returns `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <the claim's output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-plan ${ID} again.` }`.

`.claude/workflows/ticket-run.js`:
- `GATE_STEPS` gains `{ name: 'claim', command: `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}` }`, with no `--force` and no `FORCE` in it.
- The `when` of the `prepare` step lists `'claim'` in both the FORCE and the non-FORCE case.
- After the plan check: `const claimCheck = verdictOf(gate.claim, { exit: 0, quiet: false })`. When it has not passed, the workflow returns, whatever `FORCE` is, `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <its output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-run ${ID} again.` }`.
- Every other step, label and verdict is unchanged: `const startRule = verdictOf(gate.start, { exit: 0, quiet: false })` stays.

The command `tickets.py claim --ticket <ID>` exits 0 only when the ticket is assigned on the tracker to the person's verified account, and prints one line.

### <a id="k08"></a>K08: ClaimRule: read, claim on confirmation, and the message

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K06](#k06), [K07](#k07) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`

**Done when:** `uv run pytest tests/harness/tickets/claims/test_claim_rule.py tests/harness/tickets/claims/test_claim_tracker.py tests/harness/tickets/claims/models -n 2` passes; `uv run ruff check .claude/scripts/bootstrap_harness/tickets/claims` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Create `ClaimRule`, the claim rule of the bootstrap harness (TKT-36), so that K03's tests pass. It reads a ticket's claim, assigns the person's verified account only once they confirm, and words the one line they see. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md, its table of cases), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: ask first, and stop only when nobody can be asked or confirmed).

The messages are data the tests compare: write them exactly as pinned, as f-strings, without semicolons. Follow AGENT.md, "Harness code":
- the logger last;
- every method logs: INFO when an assignee is written, WARNING when a claim is refused or a write fails, DEBUG for the steps;
- `match`/`case` or plain `if` on the claim's properties;
- Google docstrings, the banners, British English, no module docstring.

Use `bootstrap_harness/tickets/start/start_rule.py` as the model of style. Change no file of `tickets/start/`.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`, imported as `from bootstrap_harness.tickets.claims.claim_rule import ClaimRule`. It builds on:
- `bootstrap_harness.tickets.claims.models.ticket_claim.TicketClaim`: `@dataclass(frozen=True)` with fields `ticket: str`, `issue: Optional[int]`, `account: Optional[str]`, `assignees: Optional[Tuple[str, ...]]`. Its properties are `verified -> bool` (account non-empty), `mine -> bool` (verified and assignees is not None and account in assignees), `unassigned -> bool` (assignees == ()), `others -> Tuple[str, ...]` (the assignees but account, in order; () when None) and `may_start -> bool` (issue is not None and mine).
- `bootstrap_harness.tickets.claims.claim_tracker.ClaimTracker`: `__init__(self, logger: Optional[Logger] = None)`, `repository(self, main: Path) -> Optional[str]`, `issue_of(self, main: Path, ticket: str) -> Optional[int]`, `verified_account(self, main: Path) -> Optional[str]` (runs `gh api user --jq .login`, never git), `assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]` (runs `gh api repos/<repo>/issues/<issue> --jq .assignees[].login`) and `assign(self, main: Path, repo: str, issue: int, login: str) -> bool` (runs `gh api -X POST repos/<repo>/issues/<issue>/assignees -f assignees[]=<login>`).

`class ClaimRule:` (no base class):
- `SKILL: ClassVar[str] = "tickets-claim"`
- `def __init__(self, tracker: Optional[ClaimTracker] = None, logger: Optional[Logger] = None) -> None`: `tracker` defaults to `ClaimTracker()`.
- `def read(self, main: Path, ticket: str) -> TicketClaim`: reads issue = `tracker.issue_of`, repo = `tracker.repository`, and account = `tracker.verified_account(main)`, always. assignees = `tracker.assignees(main, repo, issue)` when both repo and issue are known, else None. It writes nothing.
- `def claim(self, main: Path, ticket: str, confirmed: bool) -> TicketClaim`: calls `read`. Only when `confirmed` and the claim has its issue and repository, is `verified` and is `unassigned`, it calls `tracker.assign(main, repo, issue, account)` and returns a fresh `read`. Otherwise it returns the claim read, unchanged. **It never assigns a ticket assigned to someone else, never without `confirmed`, never without a verified account.**
- `def message(self, claim: TicketClaim, confirmed: bool) -> str`: the first case that applies, in this order (`t` the ticket, `n` the issue, `a` the account):
  1. issue None: `f"❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one."`
  2. account None: `f"❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config."`
  3. assignees None: `f"❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts."`
  4. mine: `f"✅ {t} is assigned to you (@{a}) on the tracker: it may start."`
  5. assigned to others only: `f"✋ {t} is assigned to {', '.join('@' + o for o in claim.others)}. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it."`
  6. unassigned, not confirmed: `f"❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes."`
  7. unassigned, confirmed (the write failed): `f"❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts."`

No method raises.

### <a id="k09"></a>K09: tickets.py claim sub-command and the tickets-claim skill

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K08](#k08) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`
- `.claude/skills/tickets-claim/SKILL.md`
- `.claude/rules/command-skills.json`

**Done when:** `uv run pytest tests/harness/tickets/claims tests/harness/command_skills tests/harness/tickets -n 2` passes (the claim workflow tests excepted until K10); `uv run ruff check .claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

~~~~text
Add the sub-command `claim` to `tickets.py` and its skill `tickets-claim` (TKT-36, TKT-34, D40), so that K04's tests and `tests/harness/command_skills` pass. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Read `docs/harness/rules/tkt-34.md` first.

1. `tickets_command.py`:
   - Add the parser, the attribute, `_claim` and the `case`.
   - Add the usage line `python3 .claude/scripts/tickets/tickets.py claim --ticket T0.10 [--yes]` and a bullet saying what `claim` does to the `Notes:` of the class docstring, and the new attribute to `Attributes:`.
   - Change nothing else, `_check` above all: the start rule and `--force` behave as before.
2. `.claude/skills/tickets-claim/SKILL.md`, on the model of `.claude/skills/tickets-approve/SKILL.md`:
   - Front matter: `name: tickets-claim` and a description of when to use it (the workflow stopped on "No verified assignee", or the person asks to claim a ticket).
   - The command must appear exactly as
     ```bash
        python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]
        ```
     indented by three spaces, as the test reads it.
   - Relay its output "in full", and say what failed "when its exit code is not 0".
   - Say that `--yes` is passed only when the person has confirmed, in the chat, the assignment the command proposed. The confirmation is theirs, and the command never takes over a ticket assigned to someone else.
   - Add no other behaviour.
3. `.claude/rules/command-skills.json`: add `{"skill": "tickets-claim", "command": "python3 .claude/scripts/tickets/tickets.py claim", "arguments": "--ticket <ID> [--yes]", "confirmed": false}`. `confirmed` is false because no PreToolUse hook asks for it: the person confirms with `--yes`.

Interface (the tests and the code meet on it): Command line `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]`, run from the main checkout. The command file is unchanged. Its class is `bootstrap_harness.tickets.commands.tickets_command.TicketsCommand(HarnessCommand)`, which gains:
- a sub-parser `claim`, with `--ticket` (required) and `--yes` (`store_true`);
- the attribute `self.claims: ClaimRule`, built in `__init__` as `ClaimRule()`;
- `def _claim(self, main: Path, ticket: str, confirmed: bool) -> int`, under the Internal Helpers banner. It calls `self.claims.claim(main, ticket, confirmed)` and prints `self.claims.message(claim, confirmed)` as its one stdout line. It returns 0 when `claim.may_start`, else 1;
- a `case "claim":` in `_run` that returns `self._claim(main, args.ticket, args.yes)`.

Every other sub-command, `check` included, is unchanged.

`ClaimRule` is `bootstrap_harness.tickets.claims.claim_rule.ClaimRule`, which uses `ClaimTracker` (`bootstrap_harness.tickets.claims.claim_tracker`). Its gh calls are exactly:
- `gh api user --jq .login`: the verified login, never git config.
- `gh api repos/<repo>/issues/<n> --jq .assignees[].login`: one login per line.
- `gh api -X POST repos/<repo>/issues/<n>/assignees -f assignees[]=<login>`.

`<repo>` and `<n>` come from `.claude/github.json`: `repo`, and `issues[<ID>].number`.

The line printed, in this order of cases (`t` ticket, `n` issue, `a` login):
1. No issue: `❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.`
2. Unverified account: `❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.`
3. Assignees unread: `❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.`
4. Mine: `✅ {t} is assigned to you (@{a}) on the tracker: it may start.`
5. Others only: `✋ {t} is assigned to @o1, @o2. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.`
6. Unassigned without `--yes`: `❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.`
7. Unassigned with `--yes`, the write failed: `❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.`

Exit code 0 only for case 4 (after a successful `--yes` write too), 1 otherwise.
~~~~

### <a id="k11"></a>K11: The rule TKT-36: its page, index entry, enforcers and row

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `docs/harness/rules/tkt-36.md`
- `.claude/rules/tickets.md`
- `.claude/rules/enforcement.json`
- `docs/harness/rules/README.md`

**Done when:** `uv run pytest tests/harness/wiring/test_enforcement.py tests/harness/command_skills tests/harness/rules -n 2` passes, and `grep -n 'tkt-36' .claude/rules/tickets.md docs/harness/rules/tkt-36.md docs/harness/rules/README.md` finds the index entry, the heading and the row.

**Brief:**

Write the rule TKT-36, "A verified assignee before a ticket is planned or run", as TKT-22 and TKT-34 ask. Read `docs/harness/rules/tkt-22.md`, `docs/harness/rules/tkt-34.md` and `docs/harness/rules/tkt-35.md` first for the shape. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

1. `docs/harness/rules/tkt-36.md`:
   - First line `# <a id="tkt-36"></a>TKT-36: A verified assignee before a ticket is planned or run`, then the intro line of the other pages.
   - **Rule:** what K08 to K10 built:
     - the `tickets-claim` skill;
     - the verified account from `gh api user`, never `git config`;
     - "will be assigned to you (@login)" confirmed with `--yes`;
     - a ticket assigned to someone else is named and left to them;
     - the claim gate of `ticket-plan.js` before the first agent, and of `ticket-run.js` even with `--force`;
     - `tickets.py check` unchanged.
   - **Why:** the owner's request of D44, and the exception to D47.
   - **Check:** the tests of `tests/harness/tickets/claims/` and `tests/harness/command_skills/test_command_skills.py`.
   - Name the skill where the person acts (TKT-34).
2. `.claude/rules/tickets.md`: append one entry, `- <a id="tkt-36"></a>[**TKT-36**](../../docs/harness/rules/tkt-36.md) **A verified assignee before a ticket is planned or run.** <statement>`. Wrap the statement on at most three more lines indented by two spaces, and keep it as short as TKT-35's: every session loads this file. **The whole entry, its newlines included, stays within 500 bytes**: that is the room K12 makes in the byte budgets of `tests/harness/rules/helpers.py`, which this task must not change. Name no command, only the skill.
3. `.claude/rules/enforcement.json`: add `"TKT-36"`, with enforcers whose paths exist. Kinds must be in `test`, `script`, `hook`, `workflow`, `agent`, `ci`, and at least one must not be `agent`:
   - test: `tests/harness/tickets/claims/test_claim_rule.py`, `tests/harness/tickets/claims/test_tickets_claim_command.py` and `tests/harness/tickets/claims/test_claim_workflows.py`;
   - workflow: `.claude/workflows/ticket-plan.js` and `.claude/workflows/ticket-run.js`;
   - agent: `.claude/agents/reviewer.md`.
   Give each a precise `what`.
4. `docs/harness/rules/README.md`: add the `| [TKT-36](tkt-36.md) | ... |` row after TKT-35's.

British English, no em dash. If a budget test of `tests/harness/rules` fails although the entry is within 500 bytes, report it in `blocked_by` against `tests/harness/rules/helpers.py` (K12) and do not work around it (TKT-19).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the TicketClaim data holder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/tickets/claims/models/test_ticket_claim.py"
    ],
    "brief": "Write the tests of the frozen dataclass `TicketClaim`, the result of a claim (TKT-36). They fail until K06 writes it. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md). One class, `TestTicketClaim`, in `tests/harness/tickets/claims/models/test_ticket_claim.py`. Use no `__init__.py`, no `unittest.mock`, test names written as sentences, and `pytest.mark.parametrize` for the cases of one behaviour (AGENT.md, Tests). Cover each property on the interface:\n- `verified` is False for None and for an empty login.\n- `mine` is True only when the verified account is among the assignees, and False when the assignees are None (unread).\n- `unassigned` is True only for `()`, never for None.\n- `others` keeps the tracker's order and leaves out the account.\n- `may_start` is False without an issue.\n- The instance is frozen: assigning a field raises `dataclasses.FrozenInstanceError`.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`, imported as `from bootstrap_harness.tickets.claims.models.ticket_claim import TicketClaim` (`.claude/scripts` is on pytest's pythonpath).\n\n`@dataclass(frozen=True) class TicketClaim:` (no base class). Its fields, in this order:\n- `ticket: str`: the ticket ID.\n- `issue: Optional[int]`: the ticket's issue number on the tracker, None when `.claude/github.json` names none.\n- `account: Optional[str]`: the login of the person's verified account, None when it cannot be verified.\n- `assignees: Optional[Tuple[str, ...]]`: the logins assigned to the issue on the tracker, in the tracker's order. `()` when nobody is assigned, None when they could not be read.\n\nRead-only properties, with no other method, no logging and no exception:\n- `verified -> bool`: `account` is a non-empty string.\n- `mine -> bool`: `verified` and `assignees is not None` and `account in assignees`.\n- `unassigned -> bool`: `assignees == ()`, so False when `assignees` is None.\n- `others -> Tuple[str, ...]`: the assignees other than `account`, in order, and `()` when `assignees` is None.\n- `may_start -> bool`: `issue is not None and mine`.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/models/test_ticket_claim.py -n 2` collects the tests and they fail only because `bootstrap_harness.tickets.claims.models.ticket_claim` does not exist yet; `uv run ruff check tests/harness/tickets/claims/models/test_ticket_claim.py` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`, imported as `from bootstrap_harness.tickets.claims.models.ticket_claim import TicketClaim` (`.claude/scripts` is on pytest's pythonpath).\n\n`@dataclass(frozen=True) class TicketClaim:` (no base class). Its fields, in this order:\n- `ticket: str`: the ticket ID.\n- `issue: Optional[int]`: the ticket's issue number on the tracker, None when `.claude/github.json` names none.\n- `account: Optional[str]`: the login of the person's verified account, None when it cannot be verified.\n- `assignees: Optional[Tuple[str, ...]]`: the logins assigned to the issue on the tracker, in the tracker's order. `()` when nobody is assigned, None when they could not be read.\n\nRead-only properties, with no other method, no logging and no exception:\n- `verified -> bool`: `account` is a non-empty string.\n- `mine -> bool`: `verified` and `assignees is not None` and `account in assignees`.\n- `unassigned -> bool`: `assignees == ()`, so False when `assignees` is None.\n- `others -> Tuple[str, ...]`: the assignees other than `account`, in order, and `()` when `assignees` is None.\n- `may_start -> bool`: `issue is not None and mine`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of ClaimTracker, the gh gateway of the claim",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/tickets/claims/test_claim_tracker.py"
    ],
    "brief": "Write the tests of `ClaimTracker`, which reads the person's verified account and the ticket issue's assignees on GitHub through `gh`, and writes the assignee (TKT-36). They fail until K07 writes it. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md: no fallback to `git config`), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md). One class, `TestClaimTracker`, in `tests/harness/tickets/claims/test_claim_tracker.py`, self-contained (no shared helpers file).\n\nUse no mocks. Use a fake `gh` executable, as `tests/harness/board/test_board.py` does: a Python script written in `tmp_path / \"bin\"` with `#!<sys.executable>`, put first on `PATH` with `monkeypatch.setenv`. It answers the three exact argument lists of the interface from a JSON state file of the test, logs every call it receives to a file, and exits 1 for anything else. The tests' `main` is a `tmp_path` folder holding `.claude/github.json` with `{\"repo\": \"owner/name\", \"issues\": {\"T9.01\": {\"number\": 4}}}`.\n\nCover:\n- `repository` and `issue_of` read the file, and give None when the file, the key or the ticket is missing.\n- `verified_account` returns the login gh prints. It returns None when gh exits 1, prints nothing, or is not on `PATH` (a `PATH` holding only an empty folder).\n- **`verified_account` never reads git**: with `GIT_AUTHOR_NAME`, `GIT_COMMITTER_NAME` and a `git config user.name` set in a repository at `main`, and gh failing, it returns None.\n- `assignees` returns the logins in order, `()` for none, and None on a gh failure.\n- `assign` sends exactly the POST of the interface, and returns True on exit 0 and False on exit 1.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py`, imported as `from bootstrap_harness.tickets.claims.claim_tracker import ClaimTracker`.\n\n`class ClaimTracker:` (no base class):\n- `GITHUB_STATE: ClassVar[Path] = Path(\".claude/github.json\")`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def repository(self, main: Path) -> Optional[str]`: the string `\"repo\"` of `main / GITHUB_STATE`, None when the file or the key is missing.\n- `def issue_of(self, main: Path, ticket: str) -> Optional[int]`: `issues[ticket][\"number\"]` of the same file, None when the file, the ticket or the number is missing.\n- `def verified_account(self, main: Path) -> Optional[str]`: runs exactly `[\"gh\", \"api\", \"user\", \"--jq\", \".login\"]` with `cwd=main`. It returns the stripped stdout when gh exits 0 and prints a login. It returns None when gh exits non-zero, prints nothing, or is not installed (`FileNotFoundError` is caught). **It never runs git and never reads `user.name`, `user.email` or the `GIT_*` variables.**\n- `def assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]`: runs exactly `[\"gh\", \"api\", f\"repos/{repo}/issues/{issue}\", \"--jq\", \".assignees[].login\"]` with `cwd=main`. It returns the non-empty stripped stdout lines, in order, when gh exits 0 (`()` when there are none), and None when gh fails or is missing.\n- `def assign(self, main: Path, repo: str, issue: int, login: str) -> bool`: runs exactly `[\"gh\", \"api\", \"-X\", \"POST\", f\"repos/{repo}/issues/{issue}/assignees\", \"-f\", f\"assignees[]={login}\"]` with `cwd=main`. It returns True when gh exits 0, and False when it fails or is missing.\n\nNo method raises: a failure is logged at WARNING and given as None or False.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/test_claim_tracker.py -n 2` collects the tests and they fail only because `bootstrap_harness.tickets.claims.claim_tracker` does not exist yet; `uv run ruff check tests/harness/tickets/claims/test_claim_tracker.py` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py`, imported as `from bootstrap_harness.tickets.claims.claim_tracker import ClaimTracker`.\n\n`class ClaimTracker:` (no base class):\n- `GITHUB_STATE: ClassVar[Path] = Path(\".claude/github.json\")`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def repository(self, main: Path) -> Optional[str]`: the string `\"repo\"` of `main / GITHUB_STATE`, None when the file or the key is missing.\n- `def issue_of(self, main: Path, ticket: str) -> Optional[int]`: `issues[ticket][\"number\"]` of the same file, None when the file, the ticket or the number is missing.\n- `def verified_account(self, main: Path) -> Optional[str]`: runs exactly `[\"gh\", \"api\", \"user\", \"--jq\", \".login\"]` with `cwd=main`. It returns the stripped stdout when gh exits 0 and prints a login. It returns None when gh exits non-zero, prints nothing, or is not installed (`FileNotFoundError` is caught). **It never runs git and never reads `user.name`, `user.email` or the `GIT_*` variables.**\n- `def assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]`: runs exactly `[\"gh\", \"api\", f\"repos/{repo}/issues/{issue}\", \"--jq\", \".assignees[].login\"]` with `cwd=main`. It returns the non-empty stripped stdout lines, in order, when gh exits 0 (`()` when there are none), and None when gh fails or is missing.\n- `def assign(self, main: Path, repo: str, issue: int, login: str) -> bool`: runs exactly `[\"gh\", \"api\", \"-X\", \"POST\", f\"repos/{repo}/issues/{issue}/assignees\", \"-f\", f\"assignees[]={login}\"]` with `cwd=main`. It returns True when gh exits 0, and False when it fails or is missing.\n\nNo method raises: a failure is logged at WARNING and given as None or False.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of ClaimRule: read, claim and the message of each case",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/tickets/claims/test_claim_rule.py"
    ],
    "brief": "Write the tests of `ClaimRule`, the claim rule of the bootstrap harness (TKT-36). It reads a ticket's claim, assigns the verified account once the person confirms, and words the one line the person sees. The tests fail until K08 writes it. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md, its table of cases), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). One class, `TestClaimRule`, in `tests/harness/tickets/claims/test_claim_rule.py`, self-contained.\n\nUse no mocks. Use a real `ClaimTracker` with a fake `gh` on `PATH` (`monkeypatch.setenv`), written in `tmp_path / \"bin\"` as in `tests/harness/board/test_board.py`. It answers the three exact gh argument lists of the interface from a JSON state file: the user login or a failure, and the assignees per issue. The POST appends the login to the issue's assignees in that file, so a read after it sees the new assignee. It logs every call. The tests' `main` is a `tmp_path` folder with `.claude/github.json` = `{\"repo\": \"owner/name\", \"issues\": {\"T9.01\": {\"number\": 4}}}`.\n\nCover each acceptance criterion of TICKET.md, asserting the exact message strings of the interface:\n- Unassigned and unconfirmed: the proposal \"will be assigned to you (@me)\", no POST, `may_start` False.\n- Unassigned and confirmed: one POST, then `may_start` True and the ✅ line.\n- Already mine: ✅ with no POST, confirmed or not (AC4).\n- Someone else, even confirmed: the ✋ line naming @other, no POST, `may_start` False (AC3).\n- Account unverifiable, with git identity variables set: the ❌ line, which names no git user, and no POST (AC2).\n- No issue in github.json, and assignees unreadable: their ❌ lines.\n- A POST that fails: the \"could not be assigned\" line.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`, imported as `from bootstrap_harness.tickets.claims.claim_rule import ClaimRule`. It builds on:\n- `bootstrap_harness.tickets.claims.models.ticket_claim.TicketClaim`: `@dataclass(frozen=True)` with fields `ticket: str`, `issue: Optional[int]`, `account: Optional[str]`, `assignees: Optional[Tuple[str, ...]]`. Its properties are `verified -> bool` (account non-empty), `mine -> bool` (verified and assignees is not None and account in assignees), `unassigned -> bool` (assignees == ()), `others -> Tuple[str, ...]` (the assignees but account, in order; () when None) and `may_start -> bool` (issue is not None and mine).\n- `bootstrap_harness.tickets.claims.claim_tracker.ClaimTracker`: `__init__(self, logger: Optional[Logger] = None)`, `repository(self, main: Path) -> Optional[str]`, `issue_of(self, main: Path, ticket: str) -> Optional[int]`, `verified_account(self, main: Path) -> Optional[str]` (runs `gh api user --jq .login`, never git), `assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]` (runs `gh api repos/<repo>/issues/<issue> --jq .assignees[].login`) and `assign(self, main: Path, repo: str, issue: int, login: str) -> bool` (runs `gh api -X POST repos/<repo>/issues/<issue>/assignees -f assignees[]=<login>`).\n\n`class ClaimRule:` (no base class):\n- `SKILL: ClassVar[str] = \"tickets-claim\"`\n- `def __init__(self, tracker: Optional[ClaimTracker] = None, logger: Optional[Logger] = None) -> None`: `tracker` defaults to `ClaimTracker()`.\n- `def read(self, main: Path, ticket: str) -> TicketClaim`: reads issue = `tracker.issue_of`, repo = `tracker.repository`, and account = `tracker.verified_account(main)`, always. assignees = `tracker.assignees(main, repo, issue)` when both repo and issue are known, else None. It writes nothing.\n- `def claim(self, main: Path, ticket: str, confirmed: bool) -> TicketClaim`: calls `read`. Only when `confirmed` and the claim has its issue and repository, is `verified` and is `unassigned`, it calls `tracker.assign(main, repo, issue, account)` and returns a fresh `read`. Otherwise it returns the claim read, unchanged. **It never assigns a ticket assigned to someone else, never without `confirmed`, never without a verified account.**\n- `def message(self, claim: TicketClaim, confirmed: bool) -> str`: the first case that applies, in this order (`t` the ticket, `n` the issue, `a` the account):\n  1. issue None: `f\"❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.\"`\n  2. account None: `f\"❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.\"`\n  3. assignees None: `f\"❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.\"`\n  4. mine: `f\"✅ {t} is assigned to you (@{a}) on the tracker: it may start.\"`\n  5. assigned to others only: `f\"✋ {t} is assigned to {', '.join('@' + o for o in claim.others)}. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.\"`\n  6. unassigned, not confirmed: `f\"❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.\"`\n  7. unassigned, confirmed (the write failed): `f\"❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.\"`\n\nNo method raises.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/test_claim_rule.py -n 2` collects the tests and they fail only because `bootstrap_harness.tickets.claims.claim_rule` does not exist yet; `uv run ruff check tests/harness/tickets/claims/test_claim_rule.py` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`, imported as `from bootstrap_harness.tickets.claims.claim_rule import ClaimRule`. It builds on:\n- `bootstrap_harness.tickets.claims.models.ticket_claim.TicketClaim`: `@dataclass(frozen=True)` with fields `ticket: str`, `issue: Optional[int]`, `account: Optional[str]`, `assignees: Optional[Tuple[str, ...]]`. Its properties are `verified -> bool` (account non-empty), `mine -> bool` (verified and assignees is not None and account in assignees), `unassigned -> bool` (assignees == ()), `others -> Tuple[str, ...]` (the assignees but account, in order; () when None) and `may_start -> bool` (issue is not None and mine).\n- `bootstrap_harness.tickets.claims.claim_tracker.ClaimTracker`: `__init__(self, logger: Optional[Logger] = None)`, `repository(self, main: Path) -> Optional[str]`, `issue_of(self, main: Path, ticket: str) -> Optional[int]`, `verified_account(self, main: Path) -> Optional[str]` (runs `gh api user --jq .login`, never git), `assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]` (runs `gh api repos/<repo>/issues/<issue> --jq .assignees[].login`) and `assign(self, main: Path, repo: str, issue: int, login: str) -> bool` (runs `gh api -X POST repos/<repo>/issues/<issue>/assignees -f assignees[]=<login>`).\n\n`class ClaimRule:` (no base class):\n- `SKILL: ClassVar[str] = \"tickets-claim\"`\n- `def __init__(self, tracker: Optional[ClaimTracker] = None, logger: Optional[Logger] = None) -> None`: `tracker` defaults to `ClaimTracker()`.\n- `def read(self, main: Path, ticket: str) -> TicketClaim`: reads issue = `tracker.issue_of`, repo = `tracker.repository`, and account = `tracker.verified_account(main)`, always. assignees = `tracker.assignees(main, repo, issue)` when both repo and issue are known, else None. It writes nothing.\n- `def claim(self, main: Path, ticket: str, confirmed: bool) -> TicketClaim`: calls `read`. Only when `confirmed` and the claim has its issue and repository, is `verified` and is `unassigned`, it calls `tracker.assign(main, repo, issue, account)` and returns a fresh `read`. Otherwise it returns the claim read, unchanged. **It never assigns a ticket assigned to someone else, never without `confirmed`, never without a verified account.**\n- `def message(self, claim: TicketClaim, confirmed: bool) -> str`: the first case that applies, in this order (`t` the ticket, `n` the issue, `a` the account):\n  1. issue None: `f\"❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.\"`\n  2. account None: `f\"❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.\"`\n  3. assignees None: `f\"❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.\"`\n  4. mine: `f\"✅ {t} is assigned to you (@{a}) on the tracker: it may start.\"`\n  5. assigned to others only: `f\"✋ {t} is assigned to {', '.join('@' + o for o in claim.others)}. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.\"`\n  6. unassigned, not confirmed: `f\"❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.\"`\n  7. unassigned, confirmed (the write failed): `f\"❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.\"`\n\nNo method raises.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the tickets.py claim sub-command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/tickets/claims/test_tickets_claim_command.py"
    ],
    "brief": "Write the end-to-end tests of `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]`, the command the skill `tickets-claim` runs (TKT-36, TKT-34). They fail until K09 adds it. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). One class, `TestTicketsClaimCommand`, in `tests/harness/tickets/claims/test_tickets_claim_command.py`.\n\nSet up the repository with `make_repo` and `environment` from `tests.harness.tickets.helpers` (import them, do not change that file). Rewrite `.claude/github.json` of `main` to add `\"repo\": \"owner/name\"` to `GITHUB_STATE`: ticket `NEXT` (T9.01) is issue 4. Run the command as a child process, as `tests.harness.tickets.helpers.run` does, but with the environment's `PATH` led by a fake `gh` written in the test's `tmp_path`. The fake answers the three exact gh argument lists of the interface from a JSON state file, makes the POST append the login to the state, and logs its calls.\n\nCover:\n- Unassigned, no `--yes`: exit 1, the ❓ line with \"will be assigned to you (@me)\", no POST (AC1).\n- Unassigned with `--yes`: exit 0, one POST, the ✅ line (AC1).\n- Already mine: exit 0, the ✅ line, no question and no POST (AC4).\n- Assigned to @other, with or without `--yes`: exit 1, the ✋ line, no POST (AC3).\n- gh failing while `GIT_AUTHOR_NAME` is \"Test\": exit 1, the ❌ account line, and stdout contains neither \"Test\" nor \"test@example.com\" (AC2).\n- A ticket without an issue: exit 1, the ❌ issue line.\n- `tickets.py check --ticket NEXT` prints the same as before: the start rule is unchanged (D47).\n\nInterface (the tests and the code meet on it): Command line `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]`, run from the main checkout. The command file is unchanged. Its class is `bootstrap_harness.tickets.commands.tickets_command.TicketsCommand(HarnessCommand)`, which gains:\n- a sub-parser `claim`, with `--ticket` (required) and `--yes` (`store_true`);\n- the attribute `self.claims: ClaimRule`, built in `__init__` as `ClaimRule()`;\n- `def _claim(self, main: Path, ticket: str, confirmed: bool) -> int`, under the Internal Helpers banner. It calls `self.claims.claim(main, ticket, confirmed)` and prints `self.claims.message(claim, confirmed)` as its one stdout line. It returns 0 when `claim.may_start`, else 1;\n- a `case \"claim\":` in `_run` that returns `self._claim(main, args.ticket, args.yes)`.\n\nEvery other sub-command, `check` included, is unchanged.\n\n`ClaimRule` is `bootstrap_harness.tickets.claims.claim_rule.ClaimRule`, which uses `ClaimTracker` (`bootstrap_harness.tickets.claims.claim_tracker`). Its gh calls are exactly:\n- `gh api user --jq .login`: the verified login, never git config.\n- `gh api repos/<repo>/issues/<n> --jq .assignees[].login`: one login per line.\n- `gh api -X POST repos/<repo>/issues/<n>/assignees -f assignees[]=<login>`.\n\n`<repo>` and `<n>` come from `.claude/github.json`: `repo`, and `issues[<ID>].number`.\n\nThe line printed, in this order of cases (`t` ticket, `n` issue, `a` login):\n1. No issue: `❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.`\n2. Unverified account: `❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.`\n3. Assignees unread: `❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.`\n4. Mine: `✅ {t} is assigned to you (@{a}) on the tracker: it may start.`\n5. Others only: `✋ {t} is assigned to @o1, @o2. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.`\n6. Unassigned without `--yes`: `❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.`\n7. Unassigned with `--yes`, the write failed: `❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.`\n\nExit code 0 only for case 4 (after a successful `--yes` write too), 1 otherwise.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/test_tickets_claim_command.py -n 2` collects the tests and they fail only because `tickets.py` has no `claim` sub-command yet (the `check` test passes); `uv run ruff check tests/harness/tickets/claims/test_tickets_claim_command.py` passes.",
    "interface": "Command line `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]`, run from the main checkout. The command file is unchanged. Its class is `bootstrap_harness.tickets.commands.tickets_command.TicketsCommand(HarnessCommand)`, which gains:\n- a sub-parser `claim`, with `--ticket` (required) and `--yes` (`store_true`);\n- the attribute `self.claims: ClaimRule`, built in `__init__` as `ClaimRule()`;\n- `def _claim(self, main: Path, ticket: str, confirmed: bool) -> int`, under the Internal Helpers banner. It calls `self.claims.claim(main, ticket, confirmed)` and prints `self.claims.message(claim, confirmed)` as its one stdout line. It returns 0 when `claim.may_start`, else 1;\n- a `case \"claim\":` in `_run` that returns `self._claim(main, args.ticket, args.yes)`.\n\nEvery other sub-command, `check` included, is unchanged.\n\n`ClaimRule` is `bootstrap_harness.tickets.claims.claim_rule.ClaimRule`, which uses `ClaimTracker` (`bootstrap_harness.tickets.claims.claim_tracker`). Its gh calls are exactly:\n- `gh api user --jq .login`: the verified login, never git config.\n- `gh api repos/<repo>/issues/<n> --jq .assignees[].login`: one login per line.\n- `gh api -X POST repos/<repo>/issues/<n>/assignees -f assignees[]=<login>`.\n\n`<repo>` and `<n>` come from `.claude/github.json`: `repo`, and `issues[<ID>].number`.\n\nThe line printed, in this order of cases (`t` ticket, `n` issue, `a` login):\n1. No issue: `❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.`\n2. Unverified account: `❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.`\n3. Assignees unread: `❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.`\n4. Mine: `✅ {t} is assigned to you (@{a}) on the tracker: it may start.`\n5. Others only: `✋ {t} is assigned to @o1, @o2. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.`\n6. Unassigned without `--yes`: `❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.`\n7. Unassigned with `--yes`, the write failed: `❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.`\n\nExit code 0 only for case 4 (after a successful `--yes` write too), 1 otherwise.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the claim gate in ticket-plan.js and ticket-run.js",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/tickets/claims/test_claim_workflows.py"
    ],
    "brief": "Write the tests that the two ticket workflows claim the ticket before any agent or worktree starts, and that `--force` of the start rule never skips the claim (TKT-36). They fail until K10 changes the workflows. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md, \"`--force` of BR-F5-08 never skips it\"), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md). One class, `TestClaimWorkflows`, in `tests/harness/tickets/claims/test_claim_workflows.py`.\n\nUse the workflow simulator of `tests.harness.workflows.helpers`: `simulate`, `step`, `calls_of`, `gate_commands`, `PLAN` and `RUN`. Read that file and `tests/harness/workflows/plan_fixes/test_plan_fix_round.py` for the answers a plan run needs and for how a run is given `--force`, and change neither. A command missing from the commands map answers exit 0 with no output, so the existing simulations go on passing. The key of the claim is `\"tickets.py claim\"`.\n\nCover:\n- ticket-plan, claim exit 1 with the line `❓ T9.99 will be assigned to you (@me). ...`: `result[\"stopped\"]` is the pinned text, that line is in `result[\"problems\"]`, and no `ticket-writer` and no `planner` call was made.\n- ticket-plan: the runner call labelled `claim T9.99` comes after the `done check T9.99` call and before the ticket-writer; with the claim at exit 0 the plan goes on as before.\n- ticket-run, claim exit 1 in the gate: stopped with the same text, and no `ticket_tree.py prepare` ran.\n- ticket-run with `--force` and claim exit 1: still stopped, nothing prepared (AC5).\n- ticket-run with the claim at exit 0: runs as before.\n- Text checks: the claim step of ticket-run.js's `GATE_STEPS` carries no `FORCE`, and the `when` of `prepare` names `'claim'` whatever `FORCE` is.\n\nInterface (the tests and the code meet on it): `.claude/workflows/ticket-plan.js`:\n- After the `tickets.py done` check and before the first `agent(` call (the ticket-writer), one runner step: `const claimed = await runExactly('', `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}`, { exit: 0, quiet: false }, { label: `claim ${ID}` })`.\n- When `!claimed || !claimed.passed`, the workflow returns `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <the claim's output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-plan ${ID} again.` }`.\n\n`.claude/workflows/ticket-run.js`:\n- `GATE_STEPS` gains `{ name: 'claim', command: `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}` }`, with no `--force` and no `FORCE` in it.\n- The `when` of the `prepare` step lists `'claim'` in both the FORCE and the non-FORCE case.\n- After the plan check: `const claimCheck = verdictOf(gate.claim, { exit: 0, quiet: false })`. When it has not passed, the workflow returns, whatever `FORCE` is, `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <its output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-run ${ID} again.` }`.\n- Every other step, label and verdict is unchanged: `const startRule = verdictOf(gate.start, { exit: 0, quiet: false })` stays.\n\nThe command `tickets.py claim --ticket <ID>` exits 0 only when the ticket is assigned on the tracker to the person's verified account, and prints one line.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/test_claim_workflows.py -n 2` collects the tests and the claim cases fail only because the workflows have no claim step yet; `uv run ruff check tests/harness/tickets/claims/test_claim_workflows.py` passes.",
    "interface": "`.claude/workflows/ticket-plan.js`:\n- After the `tickets.py done` check and before the first `agent(` call (the ticket-writer), one runner step: `const claimed = await runExactly('', `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}`, { exit: 0, quiet: false }, { label: `claim ${ID}` })`.\n- When `!claimed || !claimed.passed`, the workflow returns `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <the claim's output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-plan ${ID} again.` }`.\n\n`.claude/workflows/ticket-run.js`:\n- `GATE_STEPS` gains `{ name: 'claim', command: `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}` }`, with no `--force` and no `FORCE` in it.\n- The `when` of the `prepare` step lists `'claim'` in both the FORCE and the non-FORCE case.\n- After the plan check: `const claimCheck = verdictOf(gate.claim, { exit: 0, quiet: false })`. When it has not passed, the workflow returns, whatever `FORCE` is, `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <its output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-run ${ID} again.` }`.\n- Every other step, label and verdict is unchanged: `const startRule = verdictOf(gate.start, { exit: 0, quiet: false })` stays.\n\nThe command `tickets.py claim --ticket <ID>` exits 0 only when the ticket is assigned on the tracker to the person's verified account, and prints one line.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Room in the byte budget of the always-loaded rules for TKT-36",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/rules/helpers.py"
    ],
    "brief": "Make room in the byte budgets of the files every session loads for the index entry of TKT-36, which K11 writes later in `.claude/rules/tickets.md` and keeps within 500 bytes. `tests/harness/rules/helpers.py` holds these budgets (TKT-22): `ALWAYS_LOADED_BUDGET` covers `CLAUDE.md`, `AGENT.md` and every `.claude/rules/*.md`, and `INDEX_BUDGET` covers the index alone. Specifications: D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md).\n\nThis task runs in wave 1, before the entry exists, so measure today's sizes with `always_loaded()` of that file (or `wc -c`):\n- When the sum of `always_loaded()` plus 500 exceeds `ALWAYS_LOADED_BUDGET`, raise it by the smallest 500-byte step that holds it. TKT-35's entry was given 500 bytes this way.\n- Do the same for `INDEX_BUDGET`, against the size of `.claude/rules/tickets.md` alone plus 500.\n- Extend the comment above the budgets the way TKT-35's addition was written: \"and 500 more for the index entry of TKT-36, the verified assignee that D44 asks of the bootstrap harness\". Add this text only when a budget was raised.\n\nWhen both budgets already leave 500 bytes of room, change nothing and say so. Change no other line and no other file. If a test of `tests/harness/rules` fails today for any other reason than size, report it and do not work around it (TKT-19).",
    "done_when": "`uv run pytest tests/harness/rules tests/harness/wiring -n 2` passes, and both `ALWAYS_LOADED_BUDGET` and `INDEX_BUDGET` exceed today's sizes by at least 500 bytes.",
    "interface": "",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "TicketClaim data holder",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/claims/models/__init__.py",
      ".claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py"
    ],
    "brief": "Create the data holder of a claim (TKT-36) so that K01's tests pass. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md: bootstrap harness only).\n\nFollow AGENT.md, \"Harness code\":\n- standard library only, `@dataclass(frozen=True)`, no module docstring;\n- `from __future__ import annotations` and the import group comments;\n- a Google docstring on the class (every field under `Attributes:`) and on each property;\n- `Optional`/`Tuple` from `typing`, never `|`, never `Any`/`object`;\n- British English.\n\nUse `.claude/scripts/bootstrap_harness/tickets/group/models/group_row.py` as the model. Write `models/__init__.py` as the other `models/__init__.py` files of `bootstrap_harness` are. Do not create `claims/__init__.py`: K07 owns it.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`, imported as `from bootstrap_harness.tickets.claims.models.ticket_claim import TicketClaim` (`.claude/scripts` is on pytest's pythonpath).\n\n`@dataclass(frozen=True) class TicketClaim:` (no base class). Its fields, in this order:\n- `ticket: str`: the ticket ID.\n- `issue: Optional[int]`: the ticket's issue number on the tracker, None when `.claude/github.json` names none.\n- `account: Optional[str]`: the login of the person's verified account, None when it cannot be verified.\n- `assignees: Optional[Tuple[str, ...]]`: the logins assigned to the issue on the tracker, in the tracker's order. `()` when nobody is assigned, None when they could not be read.\n\nRead-only properties, with no other method, no logging and no exception:\n- `verified -> bool`: `account` is a non-empty string.\n- `mine -> bool`: `verified` and `assignees is not None` and `account in assignees`.\n- `unassigned -> bool`: `assignees == ()`, so False when `assignees` is None.\n- `others -> Tuple[str, ...]`: the assignees other than `account`, in order, and `()` when `assignees` is None.\n- `may_start -> bool`: `issue is not None and mine`.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/models/test_ticket_claim.py -n 2` passes; `uv run ruff check .claude/scripts/bootstrap_harness/tickets/claims/models` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Module `.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`, imported as `from bootstrap_harness.tickets.claims.models.ticket_claim import TicketClaim` (`.claude/scripts` is on pytest's pythonpath).\n\n`@dataclass(frozen=True) class TicketClaim:` (no base class). Its fields, in this order:\n- `ticket: str`: the ticket ID.\n- `issue: Optional[int]`: the ticket's issue number on the tracker, None when `.claude/github.json` names none.\n- `account: Optional[str]`: the login of the person's verified account, None when it cannot be verified.\n- `assignees: Optional[Tuple[str, ...]]`: the logins assigned to the issue on the tracker, in the tracker's order. `()` when nobody is assigned, None when they could not be read.\n\nRead-only properties, with no other method, no logging and no exception:\n- `verified -> bool`: `account` is a non-empty string.\n- `mine -> bool`: `verified` and `assignees is not None` and `account in assignees`.\n- `unassigned -> bool`: `assignees == ()`, so False when `assignees` is None.\n- `others -> Tuple[str, ...]`: the assignees other than `account`, in order, and `()` when `assignees` is None.\n- `may_start -> bool`: `issue is not None and mine`.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "ClaimTracker: the verified account and the assignees through gh",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/claims/__init__.py",
      ".claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py"
    ],
    "brief": "Create `ClaimTracker` so that K02's tests pass. It reads the person's verified account (`gh api user`), reads the ticket issue's assignees, and writes the assignee on GitHub, the tracker of this repository. Specifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md: the verified account, **never `git config`**), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nRun gh with `subprocess.run(..., capture_output=True, text=True, check=False, cwd=main)`, as `bootstrap_harness/tickets/group/done_tickets.py` does, catching `FileNotFoundError`. Do not use `GithubClient`, which raises `SystemExit`. Follow AGENT.md, \"Harness code\":\n- standard library and `json` only;\n- the logger argument last, stored as `self.logger = logger if logger else getLogger(__name__)`;\n- every method logs (DEBUG for steps, INFO for the account or assignment found, WARNING for a gh failure), with lazy arguments and no secret;\n- Google docstrings with `Args:`/`Returns:`, `encoding=\"utf-8\"`, the Publicly Exposed Methods banner (28 `#`).\n\nWrite `claims/__init__.py` as the other package `__init__.py` files of `bootstrap_harness/tickets/` are.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py`, imported as `from bootstrap_harness.tickets.claims.claim_tracker import ClaimTracker`.\n\n`class ClaimTracker:` (no base class):\n- `GITHUB_STATE: ClassVar[Path] = Path(\".claude/github.json\")`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def repository(self, main: Path) -> Optional[str]`: the string `\"repo\"` of `main / GITHUB_STATE`, None when the file or the key is missing.\n- `def issue_of(self, main: Path, ticket: str) -> Optional[int]`: `issues[ticket][\"number\"]` of the same file, None when the file, the ticket or the number is missing.\n- `def verified_account(self, main: Path) -> Optional[str]`: runs exactly `[\"gh\", \"api\", \"user\", \"--jq\", \".login\"]` with `cwd=main`. It returns the stripped stdout when gh exits 0 and prints a login. It returns None when gh exits non-zero, prints nothing, or is not installed (`FileNotFoundError` is caught). **It never runs git and never reads `user.name`, `user.email` or the `GIT_*` variables.**\n- `def assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]`: runs exactly `[\"gh\", \"api\", f\"repos/{repo}/issues/{issue}\", \"--jq\", \".assignees[].login\"]` with `cwd=main`. It returns the non-empty stripped stdout lines, in order, when gh exits 0 (`()` when there are none), and None when gh fails or is missing.\n- `def assign(self, main: Path, repo: str, issue: int, login: str) -> bool`: runs exactly `[\"gh\", \"api\", \"-X\", \"POST\", f\"repos/{repo}/issues/{issue}/assignees\", \"-f\", f\"assignees[]={login}\"]` with `cwd=main`. It returns True when gh exits 0, and False when it fails or is missing.\n\nNo method raises: a failure is logged at WARNING and given as None or False.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/test_claim_tracker.py -n 2` passes; `uv run ruff check .claude/scripts/bootstrap_harness/tickets/claims` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py`, imported as `from bootstrap_harness.tickets.claims.claim_tracker import ClaimTracker`.\n\n`class ClaimTracker:` (no base class):\n- `GITHUB_STATE: ClassVar[Path] = Path(\".claude/github.json\")`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def repository(self, main: Path) -> Optional[str]`: the string `\"repo\"` of `main / GITHUB_STATE`, None when the file or the key is missing.\n- `def issue_of(self, main: Path, ticket: str) -> Optional[int]`: `issues[ticket][\"number\"]` of the same file, None when the file, the ticket or the number is missing.\n- `def verified_account(self, main: Path) -> Optional[str]`: runs exactly `[\"gh\", \"api\", \"user\", \"--jq\", \".login\"]` with `cwd=main`. It returns the stripped stdout when gh exits 0 and prints a login. It returns None when gh exits non-zero, prints nothing, or is not installed (`FileNotFoundError` is caught). **It never runs git and never reads `user.name`, `user.email` or the `GIT_*` variables.**\n- `def assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]`: runs exactly `[\"gh\", \"api\", f\"repos/{repo}/issues/{issue}\", \"--jq\", \".assignees[].login\"]` with `cwd=main`. It returns the non-empty stripped stdout lines, in order, when gh exits 0 (`()` when there are none), and None when gh fails or is missing.\n- `def assign(self, main: Path, repo: str, issue: int, login: str) -> bool`: runs exactly `[\"gh\", \"api\", \"-X\", \"POST\", f\"repos/{repo}/issues/{issue}/assignees\", \"-f\", f\"assignees[]={login}\"]` with `cwd=main`. It returns True when gh exits 0, and False when it fails or is missing.\n\nNo method raises: a failure is logged at WARNING and given as None or False.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The claim gate in ticket-plan.js and ticket-run.js",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      ".claude/workflows/ticket-plan.js",
      ".claude/workflows/ticket-run.js",
      "tests/harness/workflows/test_plan_facts_and_interfaces.py"
    ],
    "brief": "Make both ticket workflows claim the ticket before any agent or worktree starts, so that K05's tests pass while every existing workflow test still passes unchanged. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md: \"`--force` of BR-F5-08 never skips it\"), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nIn `ticket-plan.js`, add the runner step right after the `tickets.py done` check and its return, and before the ticket-writer agent. In `ticket-run.js`:\n- Add the `claim` step to `GATE_STEPS` on one line that does not end with `]`: `tests/harness/wiring/test_ticket_workflows.py` cuts `GATE_STEPS` at the first `]\\n`.\n- Add `'claim'` to the `when` of `prepare` in both branches.\n- Read the claim's verdict right after the plan check, and stop whatever `FORCE` is.\n\nAdd a short comment naming TKT-36 and BR-F5-11 above each change, in the style of the comments around them. Keep every existing label, step name and message: the simulations of `tests/harness/workflows/` and `tests/harness/wiring/test_ticket_workflows.py` must pass as they are.\n\nInterface (the tests and the code meet on it): `.claude/workflows/ticket-plan.js`:\n- After the `tickets.py done` check and before the first `agent(` call (the ticket-writer), one runner step: `const claimed = await runExactly('', `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}`, { exit: 0, quiet: false }, { label: `claim ${ID}` })`.\n- When `!claimed || !claimed.passed`, the workflow returns `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <the claim's output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-plan ${ID} again.` }`.\n\n`.claude/workflows/ticket-run.js`:\n- `GATE_STEPS` gains `{ name: 'claim', command: `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}` }`, with no `--force` and no `FORCE` in it.\n- The `when` of the `prepare` step lists `'claim'` in both the FORCE and the non-FORCE case.\n- After the plan check: `const claimCheck = verdictOf(gate.claim, { exit: 0, quiet: false })`. When it has not passed, the workflow returns, whatever `FORCE` is, `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <its output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-run ${ID} again.` }`.\n- Every other step, label and verdict is unchanged: `const startRule = verdictOf(gate.start, { exit: 0, quiet: false })` stays.\n\nThe command `tickets.py claim --ticket <ID>` exits 0 only when the ticket is assigned on the tracker to the person's verified account, and prints one line.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/test_claim_workflows.py tests/harness/workflows tests/harness/wiring/test_ticket_workflows.py -n 2` passes.",
    "interface": "`.claude/workflows/ticket-plan.js`:\n- After the `tickets.py done` check and before the first `agent(` call (the ticket-writer), one runner step: `const claimed = await runExactly('', `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}`, { exit: 0, quiet: false }, { label: `claim ${ID}` })`.\n- When `!claimed || !claimed.passed`, the workflow returns `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <the claim's output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-plan ${ID} again.` }`.\n\n`.claude/workflows/ticket-run.js`:\n- `GATE_STEPS` gains `{ name: 'claim', command: `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}` }`, with no `--force` and no `FORCE` in it.\n- The `when` of the `prepare` step lists `'claim'` in both the FORCE and the non-FORCE case.\n- After the plan check: `const claimCheck = verdictOf(gate.claim, { exit: 0, quiet: false })`. When it has not passed, the workflow returns, whatever `FORCE` is, `{ ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)', problems: <its output lines, or ['tickets.py claim did not report']>, next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-run ${ID} again.` }`.\n- Every other step, label and verdict is unchanged: `const startRule = verdictOf(gate.start, { exit: 0, quiet: false })` stays.\n\nThe command `tickets.py claim --ticket <ID>` exits 0 only when the ticket is assigned on the tracker to the person's verified account, and prints one line.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "ClaimRule: read, claim on confirmation, and the message",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K07"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py"
    ],
    "brief": "Create `ClaimRule`, the claim rule of the bootstrap harness (TKT-36), so that K03's tests pass. It reads a ticket's claim, assigns the person's verified account only once they confirm, and words the one line they see. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md, its table of cases), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: ask first, and stop only when nobody can be asked or confirmed).\n\nThe messages are data the tests compare: write them exactly as pinned, as f-strings, without semicolons. Follow AGENT.md, \"Harness code\":\n- the logger last;\n- every method logs: INFO when an assignee is written, WARNING when a claim is refused or a write fails, DEBUG for the steps;\n- `match`/`case` or plain `if` on the claim's properties;\n- Google docstrings, the banners, British English, no module docstring.\n\nUse `bootstrap_harness/tickets/start/start_rule.py` as the model of style. Change no file of `tickets/start/`.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`, imported as `from bootstrap_harness.tickets.claims.claim_rule import ClaimRule`. It builds on:\n- `bootstrap_harness.tickets.claims.models.ticket_claim.TicketClaim`: `@dataclass(frozen=True)` with fields `ticket: str`, `issue: Optional[int]`, `account: Optional[str]`, `assignees: Optional[Tuple[str, ...]]`. Its properties are `verified -> bool` (account non-empty), `mine -> bool` (verified and assignees is not None and account in assignees), `unassigned -> bool` (assignees == ()), `others -> Tuple[str, ...]` (the assignees but account, in order; () when None) and `may_start -> bool` (issue is not None and mine).\n- `bootstrap_harness.tickets.claims.claim_tracker.ClaimTracker`: `__init__(self, logger: Optional[Logger] = None)`, `repository(self, main: Path) -> Optional[str]`, `issue_of(self, main: Path, ticket: str) -> Optional[int]`, `verified_account(self, main: Path) -> Optional[str]` (runs `gh api user --jq .login`, never git), `assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]` (runs `gh api repos/<repo>/issues/<issue> --jq .assignees[].login`) and `assign(self, main: Path, repo: str, issue: int, login: str) -> bool` (runs `gh api -X POST repos/<repo>/issues/<issue>/assignees -f assignees[]=<login>`).\n\n`class ClaimRule:` (no base class):\n- `SKILL: ClassVar[str] = \"tickets-claim\"`\n- `def __init__(self, tracker: Optional[ClaimTracker] = None, logger: Optional[Logger] = None) -> None`: `tracker` defaults to `ClaimTracker()`.\n- `def read(self, main: Path, ticket: str) -> TicketClaim`: reads issue = `tracker.issue_of`, repo = `tracker.repository`, and account = `tracker.verified_account(main)`, always. assignees = `tracker.assignees(main, repo, issue)` when both repo and issue are known, else None. It writes nothing.\n- `def claim(self, main: Path, ticket: str, confirmed: bool) -> TicketClaim`: calls `read`. Only when `confirmed` and the claim has its issue and repository, is `verified` and is `unassigned`, it calls `tracker.assign(main, repo, issue, account)` and returns a fresh `read`. Otherwise it returns the claim read, unchanged. **It never assigns a ticket assigned to someone else, never without `confirmed`, never without a verified account.**\n- `def message(self, claim: TicketClaim, confirmed: bool) -> str`: the first case that applies, in this order (`t` the ticket, `n` the issue, `a` the account):\n  1. issue None: `f\"❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.\"`\n  2. account None: `f\"❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.\"`\n  3. assignees None: `f\"❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.\"`\n  4. mine: `f\"✅ {t} is assigned to you (@{a}) on the tracker: it may start.\"`\n  5. assigned to others only: `f\"✋ {t} is assigned to {', '.join('@' + o for o in claim.others)}. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.\"`\n  6. unassigned, not confirmed: `f\"❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.\"`\n  7. unassigned, confirmed (the write failed): `f\"❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.\"`\n\nNo method raises.",
    "done_when": "`uv run pytest tests/harness/tickets/claims/test_claim_rule.py tests/harness/tickets/claims/test_claim_tracker.py tests/harness/tickets/claims/models -n 2` passes; `uv run ruff check .claude/scripts/bootstrap_harness/tickets/claims` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Module `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`, imported as `from bootstrap_harness.tickets.claims.claim_rule import ClaimRule`. It builds on:\n- `bootstrap_harness.tickets.claims.models.ticket_claim.TicketClaim`: `@dataclass(frozen=True)` with fields `ticket: str`, `issue: Optional[int]`, `account: Optional[str]`, `assignees: Optional[Tuple[str, ...]]`. Its properties are `verified -> bool` (account non-empty), `mine -> bool` (verified and assignees is not None and account in assignees), `unassigned -> bool` (assignees == ()), `others -> Tuple[str, ...]` (the assignees but account, in order; () when None) and `may_start -> bool` (issue is not None and mine).\n- `bootstrap_harness.tickets.claims.claim_tracker.ClaimTracker`: `__init__(self, logger: Optional[Logger] = None)`, `repository(self, main: Path) -> Optional[str]`, `issue_of(self, main: Path, ticket: str) -> Optional[int]`, `verified_account(self, main: Path) -> Optional[str]` (runs `gh api user --jq .login`, never git), `assignees(self, main: Path, repo: str, issue: int) -> Optional[Tuple[str, ...]]` (runs `gh api repos/<repo>/issues/<issue> --jq .assignees[].login`) and `assign(self, main: Path, repo: str, issue: int, login: str) -> bool` (runs `gh api -X POST repos/<repo>/issues/<issue>/assignees -f assignees[]=<login>`).\n\n`class ClaimRule:` (no base class):\n- `SKILL: ClassVar[str] = \"tickets-claim\"`\n- `def __init__(self, tracker: Optional[ClaimTracker] = None, logger: Optional[Logger] = None) -> None`: `tracker` defaults to `ClaimTracker()`.\n- `def read(self, main: Path, ticket: str) -> TicketClaim`: reads issue = `tracker.issue_of`, repo = `tracker.repository`, and account = `tracker.verified_account(main)`, always. assignees = `tracker.assignees(main, repo, issue)` when both repo and issue are known, else None. It writes nothing.\n- `def claim(self, main: Path, ticket: str, confirmed: bool) -> TicketClaim`: calls `read`. Only when `confirmed` and the claim has its issue and repository, is `verified` and is `unassigned`, it calls `tracker.assign(main, repo, issue, account)` and returns a fresh `read`. Otherwise it returns the claim read, unchanged. **It never assigns a ticket assigned to someone else, never without `confirmed`, never without a verified account.**\n- `def message(self, claim: TicketClaim, confirmed: bool) -> str`: the first case that applies, in this order (`t` the ticket, `n` the issue, `a` the account):\n  1. issue None: `f\"❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.\"`\n  2. account None: `f\"❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.\"`\n  3. assignees None: `f\"❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.\"`\n  4. mine: `f\"✅ {t} is assigned to you (@{a}) on the tracker: it may start.\"`\n  5. assigned to others only: `f\"✋ {t} is assigned to {', '.join('@' + o for o in claim.others)}. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.\"`\n  6. unassigned, not confirmed: `f\"❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.\"`\n  7. unassigned, confirmed (the write failed): `f\"❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.\"`\n\nNo method raises.",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "tickets.py claim sub-command and the tickets-claim skill",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py",
      ".claude/skills/tickets-claim/SKILL.md",
      ".claude/rules/command-skills.json"
    ],
    "brief": "Add the sub-command `claim` to `tickets.py` and its skill `tickets-claim` (TKT-36, TKT-34, D40), so that K04's tests and `tests/harness/command_skills` pass. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Read `docs/harness/rules/tkt-34.md` first.\n\n1. `tickets_command.py`:\n   - Add the parser, the attribute, `_claim` and the `case`.\n   - Add the usage line `python3 .claude/scripts/tickets/tickets.py claim --ticket T0.10 [--yes]` and a bullet saying what `claim` does to the `Notes:` of the class docstring, and the new attribute to `Attributes:`.\n   - Change nothing else, `_check` above all: the start rule and `--force` behave as before.\n2. `.claude/skills/tickets-claim/SKILL.md`, on the model of `.claude/skills/tickets-approve/SKILL.md`:\n   - Front matter: `name: tickets-claim` and a description of when to use it (the workflow stopped on \"No verified assignee\", or the person asks to claim a ticket).\n   - The command must appear exactly as\n     ```bash\n        python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]\n        ```\n     indented by three spaces, as the test reads it.\n   - Relay its output \"in full\", and say what failed \"when its exit code is not 0\".\n   - Say that `--yes` is passed only when the person has confirmed, in the chat, the assignment the command proposed. The confirmation is theirs, and the command never takes over a ticket assigned to someone else.\n   - Add no other behaviour.\n3. `.claude/rules/command-skills.json`: add `{\"skill\": \"tickets-claim\", \"command\": \"python3 .claude/scripts/tickets/tickets.py claim\", \"arguments\": \"--ticket <ID> [--yes]\", \"confirmed\": false}`. `confirmed` is false because no PreToolUse hook asks for it: the person confirms with `--yes`.\n\nInterface (the tests and the code meet on it): Command line `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]`, run from the main checkout. The command file is unchanged. Its class is `bootstrap_harness.tickets.commands.tickets_command.TicketsCommand(HarnessCommand)`, which gains:\n- a sub-parser `claim`, with `--ticket` (required) and `--yes` (`store_true`);\n- the attribute `self.claims: ClaimRule`, built in `__init__` as `ClaimRule()`;\n- `def _claim(self, main: Path, ticket: str, confirmed: bool) -> int`, under the Internal Helpers banner. It calls `self.claims.claim(main, ticket, confirmed)` and prints `self.claims.message(claim, confirmed)` as its one stdout line. It returns 0 when `claim.may_start`, else 1;\n- a `case \"claim\":` in `_run` that returns `self._claim(main, args.ticket, args.yes)`.\n\nEvery other sub-command, `check` included, is unchanged.\n\n`ClaimRule` is `bootstrap_harness.tickets.claims.claim_rule.ClaimRule`, which uses `ClaimTracker` (`bootstrap_harness.tickets.claims.claim_tracker`). Its gh calls are exactly:\n- `gh api user --jq .login`: the verified login, never git config.\n- `gh api repos/<repo>/issues/<n> --jq .assignees[].login`: one login per line.\n- `gh api -X POST repos/<repo>/issues/<n>/assignees -f assignees[]=<login>`.\n\n`<repo>` and `<n>` come from `.claude/github.json`: `repo`, and `issues[<ID>].number`.\n\nThe line printed, in this order of cases (`t` ticket, `n` issue, `a` login):\n1. No issue: `❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.`\n2. Unverified account: `❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.`\n3. Assignees unread: `❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.`\n4. Mine: `✅ {t} is assigned to you (@{a}) on the tracker: it may start.`\n5. Others only: `✋ {t} is assigned to @o1, @o2. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.`\n6. Unassigned without `--yes`: `❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.`\n7. Unassigned with `--yes`, the write failed: `❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.`\n\nExit code 0 only for case 4 (after a successful `--yes` write too), 1 otherwise.",
    "done_when": "`uv run pytest tests/harness/tickets/claims tests/harness/command_skills tests/harness/tickets -n 2` passes (the claim workflow tests excepted until K10); `uv run ruff check .claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Command line `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]`, run from the main checkout. The command file is unchanged. Its class is `bootstrap_harness.tickets.commands.tickets_command.TicketsCommand(HarnessCommand)`, which gains:\n- a sub-parser `claim`, with `--ticket` (required) and `--yes` (`store_true`);\n- the attribute `self.claims: ClaimRule`, built in `__init__` as `ClaimRule()`;\n- `def _claim(self, main: Path, ticket: str, confirmed: bool) -> int`, under the Internal Helpers banner. It calls `self.claims.claim(main, ticket, confirmed)` and prints `self.claims.message(claim, confirmed)` as its one stdout line. It returns 0 when `claim.may_start`, else 1;\n- a `case \"claim\":` in `_run` that returns `self._claim(main, args.ticket, args.yes)`.\n\nEvery other sub-command, `check` included, is unchanged.\n\n`ClaimRule` is `bootstrap_harness.tickets.claims.claim_rule.ClaimRule`, which uses `ClaimTracker` (`bootstrap_harness.tickets.claims.claim_tracker`). Its gh calls are exactly:\n- `gh api user --jq .login`: the verified login, never git config.\n- `gh api repos/<repo>/issues/<n> --jq .assignees[].login`: one login per line.\n- `gh api -X POST repos/<repo>/issues/<n>/assignees -f assignees[]=<login>`.\n\n`<repo>` and `<n>` come from `.claude/github.json`: `repo`, and `issues[<ID>].number`.\n\nThe line printed, in this order of cases (`t` ticket, `n` issue, `a` login):\n1. No issue: `❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one.`\n2. Unverified account: `❌ Your account cannot be verified (gh api user failed): log in with gh auth login, then claim {t} again. Nothing starts, and the assignee is never read from git config.`\n3. Assignees unread: `❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts.`\n4. Mine: `✅ {t} is assigned to you (@{a}) on the tracker: it may start.`\n5. Others only: `✋ {t} is assigned to @o1, @o2. Leave it to them (recommended): it is not taken over, and nothing starts. Only the assignee or the team lead reassigns it.`\n6. Unassigned without `--yes`: `❓ {t} will be assigned to you (@{a}). Nothing starts until you confirm: call the tickets-claim skill with --ticket {t} --yes.`\n7. Unassigned with `--yes`, the write failed: `❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts.`\n\nExit code 0 only for case 4 (after a successful `--yes` write too), 1 otherwise.",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "The rule TKT-36: its page, index entry, enforcers and row",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10"
    ],
    "files": [
      "docs/harness/rules/tkt-36.md",
      ".claude/rules/tickets.md",
      ".claude/rules/enforcement.json",
      "docs/harness/rules/README.md"
    ],
    "brief": "Write the rule TKT-36, \"A verified assignee before a ticket is planned or run\", as TKT-22 and TKT-34 ask. Read `docs/harness/rules/tkt-22.md`, `docs/harness/rules/tkt-34.md` and `docs/harness/rules/tkt-35.md` first for the shape. Specifications: BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F9-03 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), REQ-T04-07 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\n1. `docs/harness/rules/tkt-36.md`:\n   - First line `# <a id=\"tkt-36\"></a>TKT-36: A verified assignee before a ticket is planned or run`, then the intro line of the other pages.\n   - **Rule:** what K08 to K10 built:\n     - the `tickets-claim` skill;\n     - the verified account from `gh api user`, never `git config`;\n     - \"will be assigned to you (@login)\" confirmed with `--yes`;\n     - a ticket assigned to someone else is named and left to them;\n     - the claim gate of `ticket-plan.js` before the first agent, and of `ticket-run.js` even with `--force`;\n     - `tickets.py check` unchanged.\n   - **Why:** the owner's request of D44, and the exception to D47.\n   - **Check:** the tests of `tests/harness/tickets/claims/` and `tests/harness/command_skills/test_command_skills.py`.\n   - Name the skill where the person acts (TKT-34).\n2. `.claude/rules/tickets.md`: append one entry, `- <a id=\"tkt-36\"></a>[**TKT-36**](../../docs/harness/rules/tkt-36.md) **A verified assignee before a ticket is planned or run.** <statement>`. Wrap the statement on at most three more lines indented by two spaces, and keep it as short as TKT-35's: every session loads this file. **The whole entry, its newlines included, stays within 500 bytes**: that is the room K12 makes in the byte budgets of `tests/harness/rules/helpers.py`, which this task must not change. Name no command, only the skill.\n3. `.claude/rules/enforcement.json`: add `\"TKT-36\"`, with enforcers whose paths exist. Kinds must be in `test`, `script`, `hook`, `workflow`, `agent`, `ci`, and at least one must not be `agent`:\n   - test: `tests/harness/tickets/claims/test_claim_rule.py`, `tests/harness/tickets/claims/test_tickets_claim_command.py` and `tests/harness/tickets/claims/test_claim_workflows.py`;\n   - workflow: `.claude/workflows/ticket-plan.js` and `.claude/workflows/ticket-run.js`;\n   - agent: `.claude/agents/reviewer.md`.\n   Give each a precise `what`.\n4. `docs/harness/rules/README.md`: add the `| [TKT-36](tkt-36.md) | ... |` row after TKT-35's.\n\nBritish English, no em dash. If a budget test of `tests/harness/rules` fails although the entry is within 500 bytes, report it in `blocked_by` against `tests/harness/rules/helpers.py` (K12) and do not work around it (TKT-19).",
    "done_when": "`uv run pytest tests/harness/wiring/test_enforcement.py tests/harness/command_skills tests/harness/rules -n 2` passes, and `grep -n 'tkt-36' .claude/rules/tickets.md docs/harness/rules/tkt-36.md docs/harness/rules/README.md` finds the index entry, the heading and the row.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
