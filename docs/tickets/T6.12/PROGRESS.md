# 🎫 T6.12: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md)
- [🖥️ S-F9-01](../../specs/02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md)
- [📌 REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📌 REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)
- [📏 BR-F9-02 Only the people named for an approval may give it](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
- [📏 BR-F9-04 The start rule holds across every person's open tickets](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)
- [📏 BR-F9-07 A claim left idle is released after a set time](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)
- [📏 BR-F9-01 One person per ticket at a time](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [🗃️ E-F9-01 Person](../../specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md)
- [🗃️ E-F9-03 Claim](../../specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md)
- [🗃️ E-F9-04 Approval](../../specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md)
- [Project-management tool interface](../../technical/interfaces/pm-tool.md#operations)
- [Git host interface](../../technical/interfaces/git-host.md#operations)
- [📌 REQ-T09-05](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/core/terminal/output/view/activity/activity.py tests/core/terminal/output/view/activity/activity/test_narrow.py | The view prints every screen line whole (console.write, or rich with soft_wrap=True), so at 40 columns the person, claim, approval and unclaimed lines are longer than the width and the terminal cuts words. AC7 (the cells go on a second line under 80 columns) is met. Wrap these lines under their own start, as console.line does, and keep commands and paths whole on their own line (REQ-T09-05 AC6). Add a 40-column test that fails on a line wider than the width. The requirement is still Proposed and is a 'should' outside F1, so this does not hold the merge. |
| src/hscaffold/module/board/activity/start/start.py src/hscaffold/module/board/view/advice/advice.py src/hscaffold/module/board/view/view.py | UnclaimedTickets copies BoardAdvice._accepted and its read-only StartRule build (decision K14). It also judges every Ready ticket a second time, with a new BoardDoneTickets and BoardRunRecord, after BoardAdvice has already judged them inside BoardView.screen(). Move the acceptance check into one shared class, and hand the done and record readers that screen() already built to UnclaimedTickets. Nothing measures the time on the --team path today, so also add a check of the budget. |
| src/hscaffold/module/board/activity/activity.py src/hscaffold/module/board/view/view.py | TeamActivityView._claim_register repeats BoardView._claims (decision K16), so the claims file is read twice on every run. Have BoardView take the injected ClaimFile and expose the register it read, or return it next to the screen. |
| src/hscaffold/module/board/activity/start/start.py | The rule judges each ticket with judge(row, [], set()), which is the same as BoardAdvice. The cross-person part depends only on the ticket having no assignee and on what the rule reads from the run record. Confirm with the owner that an unclaimed Ready ticket whose areas overlap another person's running ticket is held. If it is not, pass the open tickets in. |
| src/hscaffold/model/module/board/README.md | PLAN.md made this ticket wait for T7.05, which holds this README, to merge. K18 says it was edited on develop's text while T7.05 is still open. Whichever of the two merges second must rebase this README by hand. This is a note for the merge, not a code defect. |
| docs/tickets/T6.12/TICKET.md | 'What it delivers' still names src/hscaffold/module/board/work/in/progress/ and core/terminal/output/view/work/in/progress/. The approved plan moved them to activity/. Note the change in TICKET.md, or in the roadmap row, so the two documents agree. |
| src/hscaffold/module/board/activity/approval/approval.py | The WARNING for a plan file that cannot be read gives only the exception type (decision K13). Add the ticket id, which is a roadmap id and not a secret, so the person knows which plan was left out. |
| src/hscaffold/module/board/README.md | In the Mermaid diagram, the 'no team section' edge leads to the BoardView.entry box. The code calls BoardView.show, then prints the no-team line. Give it its own node, such as 'BoardView.show, then the no-team line'. |

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-24 15:16 | Plan written: 18 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-24 15:18 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-24 17:23 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-24 17:23 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-24 17:23 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-24 17:23 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-24 17:23 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-24 17:23 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-24 17:23 | Wave 4: 2 blocking file(s) sent to their owners: tests/module/board/activity/screen/test_screen.py, tests/module/board/activity/screen/test_screen.py | workers | 🔁 |
| 2026-12-24 17:23 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-24 17:23 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-24 17:23 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-24 17:23 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-24 17:23 | Wave 7: 1 of 1 tasks done | workers | ✅ |
| 2026-12-24 17:23 | Verify 1 | verifier | ✅ passed |
| 2026-12-24 17:23 | Review 1 (full) | reviewer | ✅ 0 blocking, 8 follow-ups |
| 2026-12-24 17:23 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-24 17:50 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-24 17:50 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T6.12` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-24 15:01:33 |
| 🕒 Last activity | 2026-12-24 17:50:23 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h48m49s** |
| 🤖 Time with agents working (sum of runs) | 1h56m43s |
| ⏸️ Time between runs (approvals, fixes) | 52m06s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **21.40M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 34k · 47k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 63k | 1.16M | 2.72M | **3.95M** |
| 🔵 sonnet | 0k | 221k | 1.70M | 9.84M | **11.76M** |
| 🟣 opus | 0k | 113k | 299k | 5.28M | **5.69M** |
| **All models** | 0k | 399k | 3.16M | 17.84M | **21.40M** |

### 1. ticket-plan · 2026-12-24 15:01:33 to 15:16:55 · ⏱️ 15m21s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:01:33 | 15:02:56 | 1m22s | 3 |
| Check | 15:02:56 | 15:03:05 | 0m08s | 1 |
| Plan | 15:03:05 | 15:16:34 | 13m28s | 1 |
| Write | 15:16:34 | 15:16:55 | 0m20s | 2 |

Tokens of this run: 0k · 114k · 453k · 4.49M · **5.06M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T6.12 | 🟢 haiku | 15:01:33 | 15:01:41 | 0m07s | 0k | 0k | 32k | 35k | **68k** |
| ✅ claim T6.12 | 🟢 haiku | 15:01:42 | 15:01:49 | 0m07s | 0k | 0k | 33k | 35k | **68k** |
| ✅ ticket-writer T6.12 | 🔵 sonnet | 15:01:49 | 15:02:56 | 1m06s | 0k | 12k | 104k | 535k | **652k** |
| ✅ check TICKET.md T6.12 | 🟢 haiku | 15:02:56 | 15:03:05 | 0m08s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T6.12 | 🟣 opus | 15:03:05 | 15:16:34 | 13m28s | 0k | 99k | 181k | 3.77M | **4.05M** |
| ✅ plan.py write T6.12 | 🟢 haiku | 15:16:34 | 15:16:39 | 0m04s | 0k | 0k | 33k | 35k | **68k** |
| ✅ check PLAN.md T6.12 | 🟢 haiku | 15:16:39 | 15:16:55 | 0m15s | 0k | 1k | 34k | 36k | **72k** |

### 2. ticket-run · 2026-12-24 16:03:42 to 17:26:09 · ⏱️ 1h22m26s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:03:42 | 16:04:39 | 0m56s | 2 |
| Waves | 16:04:40 | 17:02:47 | 58m06s | 28 |
| Verify | 17:02:47 | 17:20:34 | 17m46s | 2 |
| Review | 17:20:34 | 17:23:00 | 2m25s | 1 |
| Finish | 17:23:00 | 17:26:09 | 3m09s | 5 |

Tokens of this run: 0k · 273k · 2.45M · 13.17M · **15.89M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.12 | 🟢 haiku | 16:03:42 | 16:04:26 | 0m43s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/1 T6.12 | 🟢 haiku | 16:04:26 | 16:04:39 | 0m12s | 0k | 3k | 35k | 35k | **73k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:04:40 | 16:11:05 | 6m25s | 0k | 15k | 63k | 258k | **337k** |
| ✅ K02 test-writer | 🔵 sonnet | 16:04:41 | 16:07:23 | 2m41s | 0k | 5k | 62k | 320k | **389k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:04:41 | 16:11:04 | 6m22s | 0k | 9k | 66k | 316k | **391k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:04:42 | 16:08:00 | 3m17s | 0k | 10k | 77k | 552k | **639k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:04:42 | 16:12:31 | 7m48s | 0k | 11k | 76k | 500k | **589k** |
| ✅ K06 test-writer | 🔵 sonnet | 16:04:43 | 16:08:52 | 4m08s | 0k | 21k | 112k | 697k | **831k** |
| ✅ K07 test-writer | 🔵 sonnet | 16:04:44 | 16:14:48 | 10m04s | 0k | 21k | 155k | 1.83M | **2.01M** |
| ✅ K08 test-writer | 🔵 sonnet | 16:04:44 | 16:11:10 | 6m25s | 0k | 11k | 106k | 744k | **862k** |
| ✅ integrate Waves | 🟢 haiku | 16:14:56 | 16:15:09 | 0m12s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K09 implementer | 🔵 sonnet | 16:15:10 | 16:21:11 | 6m01s | 0k | 12k | 76k | 413k | **502k** |
| ✅ K11 implementer | 🔵 sonnet | 16:15:10 | 16:20:08 | 4m57s | 0k | 5k | 56k | 294k | **356k** |
| ✅ K14 implementer | 🔵 sonnet | 16:15:11 | 16:22:27 | 7m15s | 0k | 4k | 50k | 240k | **294k** |
| ✅ integrate Waves | 🟢 haiku | 16:22:27 | 16:22:35 | 0m08s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K10 implementer | 🔵 sonnet | 16:22:36 | 16:29:40 | 7m04s | 0k | 9k | 70k | 275k | **356k** |
| ✅ K13 implementer | 🔵 sonnet | 16:22:37 | 16:28:36 | 5m59s | 0k | 5k | 72k | 392k | **470k** |
| ✅ integrate Waves | 🟢 haiku | 16:29:41 | 16:29:49 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ❌ K12 implementer | 🔵 sonnet | 16:29:50 | 16:35:00 | 5m09s | 0k | 8k | 67k | 376k | **452k** |
| ✅ K15 implementer | 🔵 sonnet | 16:29:51 | 16:35:06 | 5m15s | 0k | 9k | 67k | 265k | **342k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 16:35:07 | 16:36:48 | 1m40s | 0k | 2k | 45k | 139k | **188k** |
| ✅ integrate Waves | 🟢 haiku | 16:36:48 | 16:37:00 | 0m11s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K12 implementer | 🔵 sonnet | 16:37:01 | 16:39:03 | 2m02s | 0k | 3k | 56k | 367k | **427k** |
| ✅ integrate Waves | 🟢 haiku | 16:41:14 | 16:41:23 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K16 implementer | 🔵 sonnet | 16:41:24 | 16:43:29 | 2m05s | 0k | 6k | 77k | 357k | **441k** |
| ✅ integrate Waves | 🟢 haiku | 16:45:37 | 16:45:44 | 0m07s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K17 implementer | 🔵 sonnet | 16:45:45 | 16:47:45 | 2m00s | 0k | 2k | 46k | 182k | **231k** |
| ✅ integrate Waves | 🟢 haiku | 16:50:13 | 16:50:23 | 0m10s | 0k | 0k | 33k | 35k | **68k** |
| ✅ K18 doc-writer | 🟢 haiku | 16:50:24 | 17:02:38 | 12m13s | 0k | 23k | 182k | 1.72M | **1.92M** |
| ✅ integrate Waves | 🟢 haiku | 17:02:38 | 17:02:47 | 0m08s | 0k | 0k | 33k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 17:02:47 | 17:20:19 | 17m31s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 17:20:19 | 17:20:34 | 0m14s | 0k | 4k | 36k | 35k | **75k** |
| ✅ reviewer round 1 | 🟣 opus | 17:20:34 | 17:23:00 | 2m25s | 0k | 14k | 118k | 1.50M | **1.64M** |
| ✅ events T6.12 | 🟢 haiku | 17:23:00 | 17:23:09 | 0m08s | 0k | 2k | 35k | 36k | **73k** |
| ✅ scribe T6.12 | 🟢 haiku | 17:23:09 | 17:23:40 | 0m31s | 0k | 7k | 47k | 137k | **192k** |
| ✅ explainer T6.12 | 🔵 sonnet | 17:23:09 | 17:25:58 | 2m49s | 0k | 30k | 153k | 775k | **959k** |
| ✅ docs check T6.12 1 | 🟢 haiku | 17:25:58 | 17:26:04 | 0m05s | 0k | 0k | 33k | 35k | **68k** |
| ✅ timings T6.12 | 🟢 haiku | 17:26:04 | 17:26:09 | 0m04s | 0k | 0k | 33k | 35k | **69k** |

### 3. ticket-run · 2026-12-24 17:31:27 to 17:50:23 · ⏱️ 18m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 17:31:27 | 17:32:14 | 0m47s | 2 |
| Waves | | | not run | 0 |
| Verify | 17:32:14 | 17:50:04 | 17m49s | 2 |
| Review | | | not run | 0 |
| Finish | 17:50:05 | 17:50:23 | 0m18s | 3 |

Tokens of this run: 0k · 11k · 258k · 189k · **459k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.12 | 🟢 haiku | 17:31:27 | 17:32:01 | 0m34s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/1 T6.12 | 🟢 haiku | 17:32:02 | 17:32:14 | 0m12s | 0k | 3k | 34k | 34k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 17:32:14 | 17:49:52 | 17m37s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 17:49:54 | 17:50:04 | 0m10s | 0k | 2k | 33k | 34k | **70k** |
| ✅ events T6.12 | 🟢 haiku | 17:50:05 | 17:50:13 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T6.12 1 | 🟢 haiku | 17:50:16 | 17:50:21 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T6.12 | 🔵 sonnet | 17:50:21 | 17:50:23 | 0m02s | 0k | 0k | 28k | 6k | **35k** |
<!-- /timings -->
