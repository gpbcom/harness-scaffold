# 🎫 T3.17: A verified assignee before a ticket is planned or run

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A new command, `tickets.py claim --ticket <ID> [--yes]`, tells the person who holds a ticket on the tracker, in one line, and exits 0 only when the ticket is theirs.
- The account is the one `gh api user` reports. It is never read from `git config`, and a missing or signed-out `gh` means nothing starts.
- An unassigned ticket is assigned to the person only after they confirm with `--yes`. A ticket held by someone else is never written to.
- `/ticket-plan` and `/ticket-run` run the claim before any agent or worktree starts. `--force` does not skip it.
- The rule is TKT-36, with its page, index entry, enforcers and the `tickets-claim` skill.

## 🏗️ How it works

1. **The command:** `tickets.py claim` is parsed with `--ticket` and `--yes` in [`tickets_command.py:185-187`](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L185-L187) and dispatched in [`tickets_command.py:385`](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L385) to `_claim` at [`tickets_command.py:222`](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L222). It prints one message and returns 0 only when `may_start` is true.
2. **Every `gh` call goes through one helper:** `_gh` runs `gh` in the main checkout and gives back its output, or None on a failure or a missing `gh`, logging a warning ([`claim_tracker.py:60`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L60)).
3. **The tracker facts:** the repository and the issue number come from [`.claude/github.json`](../../../.claude/github.json) ([`claim_tracker.py:91`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L91), [`claim_tracker.py:104`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L104)), the login from `gh api user --jq .login` ([`claim_tracker.py:122`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L122)), the assignees from the issue ([`claim_tracker.py:139`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L139)) and the write is one POST to its assignees ([`claim_tracker.py:157`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L157)).
4. **The claim read:** `ClaimRule.read` gathers those facts into a frozen `TicketClaim`, and writes nothing ([`claim_rule.py:43`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py#L43)).
5. **The claim properties:** `mine`, `unassigned`, `others` and `may_start` are defined in [`ticket_claim.py:35-64`](../../../.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py#L35-L64). An empty account is never verified, so never mine.
6. **The write:** `ClaimRule.claim` writes only when the person confirmed, the issue, repository and verified account exist, and nobody holds the ticket. It then reads the claim again ([`claim_rule.py:64`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py#L64)).
7. **The line the person sees:** `message` picks, in order, the no-issue, no-account and unreadable ❌ lines, then ✅ mine, ✋ someone else's, and ❓ "will be assigned to you" before confirmation ([`claim_rule.py:92`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py#L92)).
8. **The plan workflow:** after the done check and before the ticket-writer, it runs the claim and returns a stop with the lines when it fails ([`ticket-plan.js:206-214`](../../../.claude/workflows/ticket-plan.js#L206-L214)).
9. **The run workflow:** `claim` is the first gate step with no `--force` ([`ticket-run.js:895-896`](../../../.claude/workflows/ticket-run.js#L895-L896)). `prepare` waits for it in its `when` list ([`ticket-run.js:903`](../../../.claude/workflows/ticket-run.js#L903)), and its verdict is read right after the plan check ([`ticket-run.js:922-926`](../../../.claude/workflows/ticket-run.js#L922-L926)).
10. **The rule and the skill:** the page is [`tkt-36.md`](../../../docs/harness/rules/tkt-36.md), the index entry [`tickets.md:118`](../../../.claude/rules/tickets.md#L118), the README row [`README.md:85`](../../../docs/harness/rules/README.md#L85), its enforcers [`enforcement.json:1684`](../../../.claude/rules/enforcement.json#L1684), the skill [`SKILL.md`](../../../.claude/skills/tickets-claim/SKILL.md) and its entry [`command-skills.json:11`](../../../.claude/rules/command-skills.json#L11).

```mermaid
flowchart LR
  W[ticket-plan / ticket-run] --> C[tickets.py claim]
  C --> R[ClaimRule]
  R --> T[ClaimTracker]
  T --> G[gh api]
  R --> M[TicketClaim]
  C -->|exit 0| S[agents start]
  C -->|exit 1| X[stop with the line]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.claude/rules/command-skills.json`](../../../.claude/rules/command-skills.json) | Modified | [10-15](../../../.claude/rules/command-skills.json#L10) | +6 | −0 |
| [`.claude/rules/enforcement.json`](../../../.claude/rules/enforcement.json) | Modified | [1683-1714](../../../.claude/rules/enforcement.json#L1683) | +32 | −0 |
| [`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md) | Modified | [118-120](../../../.claude/rules/tickets.md#L118) | +3 | −0 |
| [`.claude/scripts/bootstrap_harness/tickets/claims/__init__.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/__init__.py) | Added | ➖ | +0 | −0 |
| [`.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py) | Added | [1-130](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py#L1) | +130 | −0 |
| [`.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py) | Added | [1-173](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py#L1) | +173 | −0 |
| [`.claude/scripts/bootstrap_harness/tickets/claims/models/__init__.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/models/__init__.py) | Added | ➖ | +0 | −0 |
| [`.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py) | Added | [1-70](../../../.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py#L1) | +70 | −0 |
| [`.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py) | Modified | [17](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L17), [45](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L45), [63](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L63), [123-126](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L123), [157](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L157), [185-187](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L185), [222-237](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L222), [385-386](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L385) | +29 | −0 |
| [`.claude/skills/tickets-claim/SKILL.md`](../../../.claude/skills/tickets-claim/SKILL.md) | Added | [1-25](../../../.claude/skills/tickets-claim/SKILL.md#L1) | +25 | −0 |
| [`.claude/workflows/ticket-plan.js`](../../../.claude/workflows/ticket-plan.js) | Modified | [206-214](../../../.claude/workflows/ticket-plan.js#L206) | +9 | −0 |
| [`.claude/workflows/ticket-run.js`](../../../.claude/workflows/ticket-run.js) | Modified | [895-896](../../../.claude/workflows/ticket-run.js#L895), [903](../../../.claude/workflows/ticket-run.js#L903), [921-927](../../../.claude/workflows/ticket-run.js#L921) | +10 | −1 |
| [`docs/harness/rules/README.md`](../../../docs/harness/rules/README.md) | Modified | [85](../../../docs/harness/rules/README.md#L85) | +1 | −0 |
| [`docs/harness/rules/tkt-36.md`](../../../docs/harness/rules/tkt-36.md) | Added | [1-29](../../../docs/harness/rules/tkt-36.md#L1) | +29 | −0 |
| [`tests/harness/rules/helpers.py`](../../../tests/harness/rules/helpers.py) | Modified | [24-27](../../../tests/harness/rules/helpers.py#L24) | +4 | −3 |
| [`tests/harness/tickets/claims/models/test_ticket_claim.py`](../../../tests/harness/tickets/claims/models/test_ticket_claim.py) | Added | [1-62](../../../tests/harness/tickets/claims/models/test_ticket_claim.py#L1) | +62 | −0 |
| [`tests/harness/tickets/claims/test_claim_rule.py`](../../../tests/harness/tickets/claims/test_claim_rule.py) | Added | [1-200](../../../tests/harness/tickets/claims/test_claim_rule.py#L1) | +200 | −0 |
| [`tests/harness/tickets/claims/test_claim_tracker.py`](../../../tests/harness/tickets/claims/test_claim_tracker.py) | Added | [1-193](../../../tests/harness/tickets/claims/test_claim_tracker.py#L1) | +193 | −0 |
| [`tests/harness/tickets/claims/test_claim_workflows.py`](../../../tests/harness/tickets/claims/test_claim_workflows.py) | Added | [1-126](../../../tests/harness/tickets/claims/test_claim_workflows.py#L1) | +126 | −0 |
| [`tests/harness/tickets/claims/test_tickets_claim_command.py`](../../../tests/harness/tickets/claims/test_tickets_claim_command.py) | Added | [1-140](../../../tests/harness/tickets/claims/test_tickets_claim_command.py#L1) | +140 | −0 |
| [`tests/harness/workflows/test_plan_facts_and_interfaces.py`](../../../tests/harness/workflows/test_plan_facts_and_interfaces.py) | Modified | [103](../../../tests/harness/workflows/test_plan_facts_and_interfaces.py#L103) | +1 | −1 |
| **21 files** | | | **+1243** | **−5** |
<!-- /changes -->

- The new package [`claims/`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py): [`claim_tracker.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py) (all `gh` access, no `GithubClient`, never raises), [`claim_rule.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py) (read, claim, message) and [`ticket_claim.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py) (the frozen claim and its properties).
- [`tickets_command.py`](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py), lines [`185-187`](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L185-L187), [`222-236`](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L222-L236) and [`385`](../../../.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py#L385): the `claim` subcommand.
- [`ticket-plan.js`](../../../.claude/workflows/ticket-plan.js) lines [`206-214`](../../../.claude/workflows/ticket-plan.js#L206-L214) and [`ticket-run.js`](../../../.claude/workflows/ticket-run.js) lines [`895-926`](../../../.claude/workflows/ticket-run.js#L895-L926): the claim gate in both workflows.
- [`SKILL.md`](../../../.claude/skills/tickets-claim/SKILL.md) and [`command-skills.json`](../../../.claude/rules/command-skills.json): the `tickets-claim` skill, which the person calls instead of typing the command (TKT-34).
- [`tkt-36.md`](../../../docs/harness/rules/tkt-36.md), [`tickets.md`](../../../.claude/rules/tickets.md), [`README.md`](../../../docs/harness/rules/README.md) and [`enforcement.json`](../../../.claude/rules/enforcement.json): the new rule TKT-36 and its enforcers (three tests, two workflows, the reviewer agent).
- [`helpers.py:20-27`](../../../tests/harness/rules/helpers.py#L20-L27): the always-loaded budget goes from 62,500 to 63,000 bytes and the index budget from 12,000 to 12,500, for the new index entry.
- [`test_plan_facts_and_interfaces.py:103`](../../../tests/harness/workflows/test_plan_facts_and_interfaces.py#L103): the one existing test edited, the runner-call count from 3 to 4.
- The new tests in [`tests/harness/tickets/claims/`](../../../tests/harness/tickets/claims/test_claim_rule.py): [`test_ticket_claim.py`](../../../tests/harness/tickets/claims/models/test_ticket_claim.py), [`test_claim_tracker.py`](../../../tests/harness/tickets/claims/test_claim_tracker.py), [`test_claim_rule.py`](../../../tests/harness/tickets/claims/test_claim_rule.py), [`test_tickets_claim_command.py`](../../../tests/harness/tickets/claims/test_tickets_claim_command.py) and [`test_claim_workflows.py`](../../../tests/harness/tickets/claims/test_claim_workflows.py). Each uses a fake `gh` and no mock.

## 🧪 How to test it

```bash
uv run pytest tests/harness/tickets/claims -n 2
uv run pytest tests/harness/rules tests/harness/command_skills -n 2
uv run pytest tests/conventions -n 2
```

The first runs the claim tests, the second checks the TKT-36 page, enforcers and skill listing, the third the conventions.

## 🧾 Evidence

- [Harness tests](tests-evidences/pytest-harness.txt): 3184 passed.
- [Convention tests](tests-evidences/pytest-conventions.txt): 221 passed.
- [Ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt).
- [Onto develop](tests-evidences/onto-develop.txt), [start rule with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md) and [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- K01: test arguments typed with typing `Optional` and `Tuple`, no `|` and no `Any`, as AGENT.md asks.
- K01: an empty-string account is not verified, so it is never "mine".
- K02: one fake `gh` driven by a JSON state accepts only the pinned argument lists, so the lists are strict.
- K02: the not-installed case uses a PATH with only an empty folder, a real missing binary.
- K03: the fake POST reads the login from `assignees[]=<login>`, as the pinned interface gives it.
- K03: with `confirmed=False` the claim gives the ❓ "will be assigned to you" line, as BR-F5-11's first example says.
- K04: the D47 test compares `tickets.py check` with and without the fake `gh` and requires exit 0.
- K04: T9.50 has no entry in [`.claude/github.json`](../../../.claude/github.json) and serves as the no-issue case.
- K04: a POST is detected through the `"POST"` argument in the call log.
- K05: the refusal lines are relayed as given in `result.problems`.
- K05: the plan "goes on" test uses a one-task plan modelled on `plan_fixes`.
- K05: `nothing_started` counts calls, since the simulator skips guarded steps, and the `when` guard is checked directly.
- K06: `claims/models/__init__.py` is empty, like the neighbouring models packages.
- K07: `repository` and `issue_of` give None and log a WARNING when `github.json` is unreadable, so the claim stops.
- K07: `issue_of` rejects a boolean as an issue number.
- K08: an account is usable only when it is not None and verified.
- K08: the message names the skill through `SKILL` (`tickets-claim`).
- K09: the two convention failures came from K04's test files and were fixed later; `pytest-conventions.txt` passes (221).
- K10: one `claim` entry in `prepare`'s `when` covers both the FORCE and non-FORCE cases.
- K11: the TKT-36 index entry is 3 lines and under 500 bytes, and the enforcer paths resolve.
- K12: the two budgets rise by 500 bytes, the smallest step, as for TKT-35.
- TICKET.md: reassign, `whoami --set`, groups, automation accounts and trackers with no assignee field are left out, as the roadmap row does not give them to this ticket.
- TICKET.md: nothing starts when the account cannot be verified, even without GitHub (BR-F5-11); TKT-24 only asks that scripts run, not that they pass.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`ticket_claim.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py), [`claim_rule.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py), [`test_ticket_claim.py`](../../../tests/harness/tickets/claims/models/test_ticket_claim.py), [`test_claim_rule.py`](../../../tests/harness/tickets/claims/test_claim_rule.py) | `mine` is true whenever the account is among the assignees, so two people who claim at once both start, and a ticket held by `[other, me]` starts with no question. After the POST, treat a claim with `others` as "assigned to someone else" (✋, exit 1), or let `may_start` require empty `others`. Add a test with `['other', 'me']`. |
| [`claim_rule.py`](../../../.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py), [`test_claim_rule.py`](../../../tests/harness/tickets/claims/test_claim_rule.py), [`test_tickets_claim_command.py`](../../../tests/harness/tickets/claims/test_tickets_claim_command.py) | The ✋ line states a refusal and asks no question. Word it as BR-F5-11's question ("Leave it to @other? (recommended)"), or record that leaving it is the only answer the bootstrap harness offers. |
| [`ticket-plan.js`](../../../.claude/workflows/ticket-plan.js), [`ticket-run.js`](../../../.claude/workflows/ticket-run.js), [`test_claim_workflows.py`](../../../tests/harness/tickets/claims/test_claim_workflows.py) | Every refusal gets the same `next` text, "confirm with `--yes`", which fits only the ❓ case. Say to confirm only on the ❓ proposal, and otherwise to act on the line. |
| [`enforcement.json`](../../../.claude/rules/enforcement.json), [`reviewer.md`](../../../.claude/agents/reviewer.md) | The TKT-36 agent enforcer claims a check that `reviewer.md` does not contain. Drop the enforcer or add the check. |
| [`tickets.md`](../../../.claude/rules/tickets.md) | The TKT-36 index entry has lines of 128 and 123 characters, where the others wrap at 120. Rewrap it within 3 lines. |
| [`test_plan_facts_and_interfaces.py`](../../../tests/harness/workflows/test_plan_facts_and_interfaces.py) | One existing test was edited (runner calls 3 to 4) although TICKET.md promised existing tests stay untouched. Recorded in [IMPLEMENTATION.md](IMPLEMENTATION.md#d9). |
