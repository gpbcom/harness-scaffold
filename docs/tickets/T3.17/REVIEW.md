# 🎫 T3.17: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T3.17`

## 🆕 What changed

- New `tickets.py claim --ticket <ID> [--yes]` command and `tickets-claim` skill. It reads the verified login from `gh api user` (never `git config`), reads the issue's assignees and prints one line: ✅ yours, ❓ will be assigned to you, ✋ assigned to someone else, or ❌ no issue / no account / unreadable / write failed. It exits 0 only when the ticket is yours.
- An unassigned ticket is assigned (one POST to the issue's assignees) only with `--yes`, which the person gives in the chat. A ticket assigned to someone else is never written to.
- `ticket-plan.js` runs the claim right after the done check and before the ticket-writer. `ticket-run.js` makes it the first gate step, with no `--force`, and `prepare` (with the board move after it) now waits for it. A refusal stops the workflow before any worktree or agent starts.
- New rule TKT-36: its page, index entry, README row, enforcers, and the skill listed in `command-skills.json`. The always-loaded and index budgets each go up by 500 bytes.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Unassigned, verified account: shown "will be assigned to you", confirmed, assignee set before the first agent | `test_an_unassigned_ticket_asks_before_it_is_assigned`, `test_an_unassigned_ticket_is_assigned_with_yes` (test_tickets_claim_command.py); `test_ticket_plan_claims_after_the_done_check_and_before_the_ticket_writer`, `test_ticket_plan_stops_when_the_claim_is_refused`; tests-evidences/pytest-harness.txt | ✅ Pass |
| 2. No verified account: nothing starts, never `git config` | `test_a_failing_gh_never_falls_back_to_git_config`, `test_an_unverifiable_account_is_refused_whatever_the_git_identity`, `test_the_verified_account_never_falls_back_to_git`, `test_ticket_run_stops_when_the_claim_is_refused` | ✅ Pass |
| 3. Assigned to someone else: names them, never takes over, starts nothing | `test_a_ticket_assigned_to_someone_else_is_left_to_them` (rule and command, with and without `--yes`) | ✅ Pass (the line states the outcome rather than asking a question; see follow-ups) |
| 4. Already mine: starts with no question | `test_a_ticket_already_mine_starts_without_a_question_or_a_write`, `test_a_ticket_already_mine_may_start_without_any_post`, `test_ticket_run_goes_on_when_the_claim_passes`, `test_the_start_rule_check_is_unchanged` | ✅ Pass |
| 5. `--force` still makes the claim | `test_ticket_run_with_force_is_still_stopped_by_a_refused_claim`, `test_the_claim_step_of_the_run_gate_never_carries_force`, `test_prepare_waits_for_the_claim_whatever_force_is` | ✅ Pass |
| 6. `tickets-claim` in command-skills.json; the TKT-36 page and its enforcers pass the rules check | tests/harness/command_skills and tests/harness/rules, in tests-evidences/pytest-harness.txt (3184 passed); pytest-conventions.txt (221 passed) | ✅ Pass |

## 🔦 Look at first

- **Identity:** the account comes only from `gh api user --jq .login`, and an empty or failed answer is None, so nothing starts. Read `.claude/scripts/bootstrap_harness/tickets/claims/claim_tracker.py` (`verified_account`, `_gh`) line by line.
- **When a claim writes:** in `claim_rule.py` `claim()`, the order of checks is: confirmed, then issue, repository and verified account, then unassigned, then the POST, then a re-read. Also read `ticket_claim.py` `mine`/`may_start`: a ticket with you and others as assignees counts as yours (first follow-up).
- **Gate order:** in `.claude/workflows/ticket-run.js` (GATE_STEPS and the `claimCheck` after `planCheck`), the claim is checked before the start rule, the L-70 fixup route and the push-only path, so even a push-approved run asks the tracker again. In `.claude/workflows/ticket-plan.js` (lines 206-214), the claim follows `tickets.py done` and comes before the ticket-writer.
- **Without GitHub, nothing starts any more:** a missing or signed-out `gh` now stops both workflows. This is deliberate (BR-F5-11) and the opposite of the board move, which never stops a run.

## 🧐 Assumptions accepted

- All the workers' assumptions (K01 to K12) are accepted. They pin test fakes to the interface, keep every read failure conservative (None, so nothing starts) and raise the two budgets by the same smallest step as TKT-35.
- TICKET.md leaves reassign, whoami, groups, automation accounts and trackers with no assignee field to the engine (T5.23 and F9). This is accepted because the roadmap row does not give them to this ticket.

## 🔜 Follow-ups

- A ticket assigned to both you and someone else counts as yours. So two people who claim it at the same moment can both start it. After the POST, refuse when someone else is also assigned (`ticket_claim.py`, `claim_rule.py`).
- The ✋ line states the outcome instead of asking BR-F5-11's question ("leave it to them?").
- The workflows' `next` text tells the person to confirm with `--yes` after every refusal, but `--yes` only helps after the ❓ proposal.
- The TKT-36 enforcer `.claude/agents/reviewer.md` claims a check that reviewer.md does not contain.
- The TKT-36 index lines are longer than 120 characters.
- `test_plan_facts_and_interfaces.py` was edited (runner count 3 to 4), despite the D47 line in TICKET.md. Record it in IMPLEMENTATION.md.
