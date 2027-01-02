# 🎫 T3.17: Progress

**Status:** 📋 Planned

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

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-11 20:43 | Plan written: 12 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 20:54 | Plan fixed: 12 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 20:55 | Plan fixed: 12 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:09 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-11 23:31 | No task owned tests/harness/workflows/test_plan_facts_and_interfaces.py: given to K10 | implementer | ➕ added |
| 2026-12-11 23:46 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-11 23:46 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-11 23:46 | Wave 2: tests/harness/workflows/test_plan_facts_and_interfaces.py blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-11 23:46 | Wave 2: 1 blocking file(s) sent to their owners: tests/harness/tickets/claims/test_claim_workflows.py | workers | 🔁 |
| 2026-12-11 23:46 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-11 23:46 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-11 23:46 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-11 23:46 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 23:46 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 23:46 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 23:46 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-11 23:46 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-11 23:46 | Verify 2 | verifier | ✅ passed |
| 2026-12-11 23:46 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-11 23:46 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-12 13:33 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-12 13:33 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.17` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-11 20:16:48 |
| 🕒 Last activity | 2026-12-12 13:33:47 |
| ⏱️ **Overall ticket time** (first start to last activity) | **17h16m58s** |
| 🤖 Time with agents working (sum of runs) | 1h04m07s |
| ⏸️ Time between runs (approvals, fixes) | 16h12m51s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **12.87M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 31k · 64k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 116k | 1.26M | 2.44M | **3.82M** |
| 🔵 sonnet | 0k | 85k | 803k | 4.21M | **5.10M** |
| 🟣 opus | 0k | 109k | 293k | 3.55M | **3.95M** |
| **All models** | 0k | 312k | 2.36M | 10.20M | **12.87M** |

### 1. ticket-plan · 2026-12-11 20:16:48 to 20:55:16 · ⏱️ 38m27s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:16:48 | 20:20:31 | 3m43s | 2 |
| Check | 20:20:32 | 20:20:54 | 0m22s | 1 |
| Plan | 20:20:54 | 20:42:05 | 21m10s | 2 |
| Write | 20:42:05 | 20:55:16 | 13m10s | 6 |

Tokens of this run: 0k · 177k · 584k · 3.55M · **4.31M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.17 | 🟢 haiku | 20:16:48 | 20:18:54 | 2m05s | 0k | 0k | 30k | 32k | **62k** |
| ✅ ticket-writer T3.17 | 🔵 sonnet | 20:18:55 | 20:20:31 | 1m36s | 0k | 7k | 67k | 370k | **445k** |
| ✅ check TICKET.md T3.17 | 🟢 haiku | 20:20:32 | 20:20:54 | 0m22s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T3.17 | 🟣 opus | 20:20:54 | 20:30:54 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ planner T3.17 | 🟣 opus | 20:30:54 | 20:42:05 | 11m10s | 0k | 60k | 129k | 2.18M | **2.37M** |
| ✅ scribe T3.17 | 🟢 haiku | 20:42:05 | 20:43:49 | 1m43s | 0k | 34k | 97k | 238k | **370k** |
| ✅ check PLAN.md T3.17 | 🟢 haiku | 20:43:50 | 20:43:56 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ planner fix T3.17 | 🟣 opus | 20:43:57 | 20:48:01 | 4m04s | 0k | 33k | 63k | 69k | **165k** |
| ✅ scribe fix T3.17 | 🟢 haiku | 20:48:02 | 20:54:53 | 6m51s | 0k | 36k | 102k | 529k | **669k** |
| ✅ check PLAN.md fix T3.17 | 🟢 haiku | 20:54:54 | 20:55:04 | 0m09s | 0k | 0k | 27k | 2k | **31k** |
| ✅ check PLAN.md fix T3.17 | 🟢 haiku | 20:55:05 | 20:55:16 | 0m10s | 0k | 1k | 4k | 60k | **66k** |

### 2. ticket-run · 2026-12-11 23:28:43 to 23:48:14 · ⏱️ 19m30s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 23:28:43 | 23:29:09 | 0m25s | 4 |
| Waves | 23:29:09 | 23:37:00 | 7m50s | 20 |
| Verify | 23:37:01 | 23:44:15 | 7m13s | 7 |
| Review | 23:44:15 | 23:46:42 | 2m27s | 1 |
| Finish | 23:46:43 | 23:48:14 | 1m31s | 5 |

Tokens of this run: 0k · 124k · 1.48M · 6.30M · **7.91M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.17 | 🟢 haiku | 23:28:43 | 23:29:03 | 0m19s | 0k | 3k | 34k | 34k | **71k** |
| ✅ outline 1/3 T3.17 | 🟢 haiku | 23:29:03 | 23:29:08 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 2/3 T3.17 | 🟢 haiku | 23:29:03 | 23:29:08 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 3/3 T3.17 | 🟢 haiku | 23:29:03 | 23:29:09 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K01 test-writer | 🔵 sonnet | 23:29:09 | 23:29:36 | 0m26s | 0k | 3k | 38k | 192k | **233k** |
| ✅ K02 test-writer | 🔵 sonnet | 23:29:09 | 23:30:08 | 0m58s | 0k | 9k | 46k | 254k | **311k** |
| ✅ K03 test-writer | 🔵 sonnet | 23:29:09 | 23:30:04 | 0m54s | 0k | 9k | 46k | 303k | **358k** |
| ✅ K04 test-writer | 🔵 sonnet | 23:29:10 | 23:30:00 | 0m50s | 0k | 7k | 47k | 308k | **362k** |
| ✅ K05 test-writer | 🔵 sonnet | 23:29:10 | 23:29:57 | 0m46s | 0k | 6k | 48k | 262k | **317k** |
| ✅ K12 test-writer | 🔵 sonnet | 23:29:10 | 23:29:58 | 0m47s | 0k | 1k | 33k | 114k | **149k** |
| ✅ integrate Waves | 🟢 haiku | 23:30:08 | 23:30:14 | 0m06s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K06 implementer | 🔵 sonnet | 23:30:15 | 23:31:03 | 0m48s | 0k | 2k | 36k | 150k | **189k** |
| ✅ K07 implementer | 🔵 sonnet | 23:30:15 | 23:31:14 | 0m58s | 0k | 4k | 42k | 202k | **249k** |
| ❌ K10 implementer | 🔵 sonnet | 23:30:15 | 23:31:10 | 0m55s | 0k | 5k | 49k | 490k | **545k** |
| ✅ adopt Wave 2 | 🟢 haiku | 23:31:26 | 23:31:55 | 0m28s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 23:31:55 | 23:32:35 | 0m39s | 0k | 2k | 40k | 211k | **253k** |
| ✅ integrate Waves | 🟢 haiku | 23:32:36 | 23:32:41 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K10 implementer | 🔵 sonnet | 23:32:41 | 23:33:24 | 0m42s | 0k | 3k | 40k | 376k | **420k** |
| ✅ integrate Waves | 🟢 haiku | 23:33:29 | 23:33:34 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K08 implementer | 🔵 sonnet | 23:33:35 | 23:34:27 | 0m52s | 0k | 3k | 41k | 166k | **211k** |
| ✅ integrate Waves | 🟢 haiku | 23:34:40 | 23:34:45 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K09 implementer | 🔵 sonnet | 23:34:45 | 23:36:03 | 1m17s | 0k | 3k | 47k | 325k | **376k** |
| ✅ integrate Waves | 🟢 haiku | 23:36:16 | 23:36:21 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K11 doc-writer | 🟢 haiku | 23:36:22 | 23:36:53 | 0m31s | 0k | 5k | 51k | 263k | **319k** |
| ✅ integrate Waves | 🟢 haiku | 23:36:53 | 23:37:00 | 0m06s | 0k | 0k | 31k | 67k | **99k** |
| ✅ verifier round 1 | 🟢 haiku | 23:37:01 | 23:40:17 | 3m15s | 0k | 1k | 37k | 68k | **107k** |
| ✅ verdict page 0 | 🟢 haiku | 23:40:17 | 23:40:30 | 0m13s | 0k | 3k | 34k | 33k | **71k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 23:40:31 | 23:40:44 | 0m13s | 0k | 1k | 36k | 75k | **112k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 23:40:31 | 23:40:47 | 0m15s | 0k | 1k | 35k | 113k | **150k** |
| ✅ integrate Verify | 🟢 haiku | 23:40:47 | 23:40:53 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 2 | 🟢 haiku | 23:40:53 | 23:44:05 | 3m11s | 0k | 0k | 31k | 73k | **105k** |
| ✅ verdict page 0 | 🟢 haiku | 23:44:06 | 23:44:15 | 0m09s | 0k | 2k | 5k | 60k | **68k** |
| ✅ reviewer round 1 | 🟣 opus | 23:44:15 | 23:46:42 | 2m27s | 0k | 15k | 100k | 1.30M | **1.41M** |
| ✅ events T3.17 | 🟢 haiku | 23:46:43 | 23:46:51 | 0m08s | 0k | 1k | 33k | 34k | **69k** |
| ✅ scribe T3.17 | 🟢 haiku | 23:46:51 | 23:47:13 | 0m21s | 0k | 5k | 48k | 164k | **218k** |
| ✅ explainer T3.17 | 🔵 sonnet | 23:46:51 | 23:48:04 | 1m13s | 0k | 12k | 66k | 261k | **340k** |
| ✅ docs check T3.17 1 | 🟢 haiku | 23:48:04 | 23:48:08 | 0m03s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T3.17 | 🟢 haiku | 23:48:09 | 23:48:14 | 0m04s | 0k | 0k | 31k | 33k | **64k** |

### 3. ticket-run · 2026-12-12 13:27:38 to 13:33:47 · ⏱️ 6m08s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:27:38 | 13:29:04 | 1m26s | 4 |
| Waves | | | not run | 0 |
| Verify | 13:29:05 | 13:33:09 | 4m04s | 2 |
| Review | | | not run | 0 |
| Finish | 13:33:09 | 13:33:47 | 0m37s | 3 |

Tokens of this run: 0k · 10k · 295k · 342k · **647k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.17 | 🟢 haiku | 13:27:38 | 13:28:01 | 0m23s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T3.17 | 🟢 haiku | 13:28:01 | 13:29:04 | 1m02s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 2/3 T3.17 | 🟢 haiku | 13:28:01 | 13:29:04 | 1m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 3/3 T3.17 | 🟢 haiku | 13:28:01 | 13:28:43 | 0m42s | 0k | 1k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 13:29:05 | 13:32:57 | 3m52s | 0k | 0k | 31k | 73k | **105k** |
| ✅ verdict page 0 | 🟢 haiku | 13:32:59 | 13:33:09 | 0m09s | 0k | 2k | 32k | 33k | **68k** |
| ✅ events T3.17 | 🟢 haiku | 13:33:09 | 13:33:15 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T3.17 1 | 🟢 haiku | 13:33:16 | 13:33:20 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ integrator finish T3.17 | 🔵 sonnet | 13:33:21 | 13:33:47 | 0m25s | 0k | 0k | 37k | 33k | **71k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `.claude/scripts/bootstrap_harness/tickets/claims/models/ticket_claim.py`, `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`, `tests/harness/tickets/claims/models/test_ticket_claim.py`, `tests/harness/tickets/claims/test_claim_rule.py` | K06/K08. `mine` is true whenever the account is among the assignees, even when someone else is assigned too. So two people who claim an unassigned ticket at the same moment both send the POST, GitHub keeps both assignees, and each re-read says `may_start`. A ticket already assigned to [other, me] also starts with no question. Fix: after the POST, treat a claim that has `others` as 'assigned to someone else' (the ✋ message, exit 1), or let `may_start` require that `others` is empty. Add a test with assignees ['other', 'me']. |
| `.claude/scripts/bootstrap_harness/tickets/claims/claim_rule.py`, `tests/harness/tickets/claims/test_claim_rule.py`, `tests/harness/tickets/claims/test_tickets_claim_command.py` | K08. The ✋ line names the assignee and starts nothing, so the behaviour is correct and conservative. But it states a refusal and asks no question. Since reassignment is out of scope, word it as the question BR-F5-11 gives (for example 'Leave it to @other? (recommended)'), or record in IMPLEMENTATION.md that the only answer the bootstrap harness offers is to leave it. |
| `.claude/workflows/ticket-plan.js`, `.claude/workflows/ticket-run.js`, `tests/harness/tickets/claims/test_claim_workflows.py` | K10/K09. Every refused claim gets the same `next` text: 'When they confirm, call the tickets-claim skill with --ticket <ID> --yes'. That fits only the ❓ case. For ✋ (someone else's ticket), ❌ no account, ❌ no issue and ❌ unreadable assignees, `--yes` does nothing. Word `next` so it says to confirm only when the line is the ❓ proposal, and otherwise to act on the line. |
| `.claude/rules/enforcement.json`, `.claude/agents/reviewer.md` | K11. The TKT-36 agent enforcer says `.claude/agents/reviewer.md` checks 'the ticket's assignee is the verified account that started it', but reviewer.md says nothing about it. Drop this enforcer, since the three tests and two workflows already enforce the rule, or add that check to reviewer.md. |
| `.claude/rules/tickets.md` | K11. The TKT-36 index entry has lines of 128 and 123 characters, while every other entry wraps at 120. Rewrap it within the 3-line statement limit. |
| `tests/harness/workflows/test_plan_facts_and_interfaces.py` | K10. One existing test was edited: the runner-call count went from 3 to 4 because the plan workflow now runs one more runner step. The person sees no change in behaviour, but TICKET.md promised that existing tests stay untouched. Record this in IMPLEMENTATION.md as the one deliberate change to an existing test. |
