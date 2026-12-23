# 🎫 T3.17: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The account is the verified `gh` login, never `git config`, and nothing starts without it (BR-F5-11, [TICKET.md](TICKET.md)).
- `--force` must not skip the claim ([TICKET.md](TICKET.md), acceptance criterion 5).
- Harness code follows AGENT.md: no `|` unions, no builtin generics, no `Any` or `object`, nothing at module level, standard library only (TKT-33).
- Tests use real fakes, never `unittest.mock` (AGENT.md, "Tests").
- The always-loaded rules and the index have byte budgets, in [`helpers.py:20-27`](../../../tests/harness/rules/helpers.py#L20-L27) (TKT-22).
- The start rule's behaviour stays as it was (D47, [TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the claim runs in `ticket-run.js` | First gate step, no `--force`, `prepare` waits for it | Run it last, before `prepare` only | The claim does not depend on the plan check |
| [📜 D2](#d2) | How `gh` is called | One private `_gh` helper in a new `ClaimTracker` | `GithubClient`, or `subprocess.run` per method | A little code duplicated from the board client |
| [📜 D3](#d3) | Reading `github.json` | Own `_state`, `{}` on a bad file | `DoneTickets.github_state` | Another small reader |
| [📜 D4](#d4) | Claim properties | Plain `if` with early returns in `message` | `match`/`case` | Longer function |
| [📜 D5](#d5) | `claim()` and the repository | Read it again for the write | Put it in `TicketClaim` | One extra cheap read |
| [📜 D6](#d6) | Fake `gh` in tests | One Python script driven by a JSON state | A shell script per test | More set-up |
| [📜 D7](#d7) | Test layout | Parametrized tests, own helpers in each file | One test per case, shared helper | Denser, less specific failure names |
| [📜 D8](#d8) | Budgets for the TKT-36 entry | +500 bytes each | Larger step, or leave unchanged | Tight budget kept |
| [📜 D9](#d9) | An existing test edited | Runner count 3 to 4 | Leave it failing, or skip the claim there | Breaks the "existing tests untouched" line |
| [📜 D10](#d10) | Unassigned vs held by others | `mine` when the account is among the assignees | Require empty `others` | Race window (open follow-up) |

## <a id="d1"></a>📜 D1: Where the claim runs in the run gate

**Chosen:** the first `GATE_STEPS` entry · **Where:** [`ticket-run.js:895-903`](../../../.claude/workflows/ticket-run.js#L895-L903) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ First step, `prepare` lists `claim` in its `when` | Independent of the plan check; its verdict is read right after it ([`ticket-run.js:922`](../../../.claude/workflows/ticket-run.js#L922)); one entry covers FORCE and not FORCE | One more runner call (see D9) |
| Last, before `prepare` only | Runs after cheaper checks | Would sit behind the start rule and the paths check, which `--force` skips |

**Trade-off:** one more runner call per run, for a claim that never carries `--force`.

**Revisit when:** the engine (T5.23 and F9) replaces the bootstrap gate.

## <a id="d2"></a>📜 D2: How `gh` is called

**Chosen:** `_gh` returns stdout or None · **Where:** [`claim_tracker.py:60`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L60) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One `_gh` helper | Failure handling and its WARNING in one place; a missing `gh` becomes None | Own small subprocess code |
| `GithubClient` | Existing code | It raises `SystemExit`, which the brief forbids here |
| `subprocess.run` in each public method | No helper | Three copies of the failure handling |

**Trade-off:** some duplication of the board client's job, for a tracker that never raises.

**Revisit when:** `GithubClient` offers a non-raising call.

## <a id="d3"></a>📜 D3: Reading [`.claude/github.json`](../../../.claude/github.json)

**Chosen:** a private `_state` giving `{}` on a missing or bad file · **Where:** [`claim_tracker.py:40`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L40) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Own `_state` | No other dependency; `repository` and `issue_of` never raise | A second reader of the file |
| `DoneTickets.github_state` | Existing | Adds a dependency and a JSON error path |

**Trade-off:** a bad file reads as no issue, so the claim stops (conservative, TKT-8).

**Revisit when:** a shared, non-raising reader exists.

## <a id="d4"></a>📜 D4: Branching in `message`

**Chosen:** plain `if` with early returns · **Where:** [`claim_rule.py:92`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py#L92) · **Source:** K08. K06 also chose an early return for None then a tuple comprehension in [`ticket_claim.py:53`](../../../.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py#L53) over a conditional expression, for clarity.

| Option | For | Against |
| --- | --- | --- |
| ✅ `if` and early returns | Seven ordered cases on booleans read top to bottom | Longer than a table |
| `match`/`case` | AGENT.md prefers it on enums | The cases are booleans, so it gains nothing |

**Trade-off:** none of weight.

**Revisit when:** the claim gains an enum state.

## <a id="d5"></a>📜 D5: The repository in `claim()`

**Chosen:** call `repository()` again for the write · **Where:** [`claim_rule.py:64`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py#L64) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Read again | Follows the interface pinned in the plan | One extra cheap read of a local file |
| A repository field on `TicketClaim` | One read | Changes the pinned interface |

**Trade-off:** one extra read.

**Revisit when:** `TicketClaim` gets other consumers.

## <a id="d6"></a>📜 D6: The fake `gh`

**Chosen:** a Python script driven by a JSON state, logging each call · **Where:** [`test_claim_tracker.py:16-70`](../../../tests/harness/tickets/claims/test_claim_tracker.py#L16-L70), [`test_claim_rule.py:15`](../../../tests/harness/tickets/claims/test_claim_rule.py#L15), [`test_tickets_claim_command.py:12`](../../../tests/harness/tickets/claims/test_tickets_claim_command.py#L12) · **Source:** K02, K03, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Python fake | Exact argument-list matching, state changes on POST, call log with cwd | More set-up; needs the interpreter in the shebang |
| Shell script, as `test_board.py` | Simple | Fragile for JSON state and exact argument lists |
| `unittest.mock` | Quick | Forbidden by AGENT.md |
| Separate scripts per command | Smaller | Cannot set outputs per command in one test |

K02 keeps the script as a class attribute, since nothing sits at module level. K04 gives its file its own `tickets` runner that leads PATH with the fake, rather than add a PATH argument to `helpers.run`, which was outside its brief ([`test_tickets_claim_command.py:57`](../../../tests/harness/tickets/claims/test_tickets_claim_command.py#L57)).

**Trade-off:** a few lines repeated across files.

**Revisit when:** a shared fake-`gh` helper is wanted.

## <a id="d7"></a>📜 D7: Test shape

**Chosen:** parametrized tests ([`test_ticket_claim.py:16`](../../../tests/harness/tickets/claims/models/test_ticket_claim.py#L16), frozen test over four fields at [line 51](../../../tests/harness/tickets/claims/models/test_ticket_claim.py#L51)), own `plan_commands` helpers in [`test_claim_workflows.py:36`](../../../tests/harness/tickets/claims/test_claim_workflows.py#L36), a `prepare` method rather than `setup` ([`test_claim_rule.py:50`](../../../tests/harness/tickets/claims/test_claim_rule.py#L50)), and typing forms in signatures · **Source:** K01, K03, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrize the truth table | Fewer, denser tests | Less specific failure names |
| One test per case | Specific names | Many near copies |
| Import helpers from `plan_fixes` | No duplication | Imports another test module |
| `setup` | Common name | Pytest treats it as a nose-style hook |

The workflow tests read single lines of the workflow instead of parsing JS ([`test_claim_workflows.py:110`](../../../tests/harness/tickets/claims/test_claim_workflows.py#L110)). `nothing_started` ([`test_claim_workflows.py:54`](../../../tests/harness/tickets/claims/test_claim_workflows.py#L54)) proves the stop through the calls made, since the simulator hides the exit code.

**Trade-off:** the text checks tie the tests to the one-line step layout of `GATE_STEPS`, and cannot show `prepare` was skipped inside one gate call.

**Revisit when:** the workflows are parsed by a real JS runner.

## <a id="d8"></a>📜 D8: Budgets for the TKT-36 entry

**Chosen:** 62,500 to 63,000 and 12,000 to 12,500 · **Where:** [`helpers.py:20-27`](../../../tests/harness/rules/helpers.py#L20-L27) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ +500 bytes | Smallest step for today's size, as for TKT-35 | Every rule pays it again |
| A larger step | Room for later rules | Loosens a tight budget (TKT-22) |
| Unchanged | No edit | The rules tests fail |

**Trade-off:** every new rule asks for the same step.

**Revisit when:** the next rule is added.

## <a id="d9"></a>📜 D9: Editing an existing test

**Chosen:** the runner-call count of `test_the_written_plan_is_checked_in_one_runner_step` from 3 to 4 · **Where:** [`test_plan_facts_and_interfaces.py:103`](../../../tests/harness/workflows/test_plan_facts_and_interfaces.py#L103) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Raise to 4 | The claim step adds one runner call, so the count follows | TICKET.md said existing tests stay untouched |
| Leave it failing | Honours the line | The suite fails |
| Skip the claim in that test | Count stays | Hides the new step |

**Trade-off:** the one deliberate change to an existing test, which the review asks to record.

**Revisit when:** the plan workflow's steps change again.

## <a id="d10"></a>📜 D10: Who counts as the holder

**Chosen:** the ticket is mine when the account is among the assignees · **Where:** [`ticket_claim.py:35`](../../../.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py#L35) · **Source:** read from the diff, and the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Account among the assignees | Simple; a ticket already shared with the person starts without a question | Two people claiming at once both start; `[other, me]` starts |
| Require empty `others` | Closes the race | Not built; the reason it was not chosen is not recorded (open point) |

**Trade-off:** a race window accepted for now, listed as the first follow-up.

**Revisit when:** the follow-up is taken, or two people share tickets.

## 🧐 Assumptions behind the choices

- K07: an unreadable `github.json` gives None and a WARNING, so the claim stops: supports [D3](#d3).
- K08: an account is usable only when not None and verified: supports [D10](#d10).
- K05: `nothing_started` counts calls, and a `when` test makes up for it: supports [D7](#d7).
- K12: the same smallest step as TKT-35: supports [D8](#d8).
- K10: one `claim` entry in `prepare`'s `when` covers FORCE and not FORCE: supports [D1](#d1).
