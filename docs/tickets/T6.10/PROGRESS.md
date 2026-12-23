# 🎫 T6.10: Progress

**Status:** 📋 Planned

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

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-23 16:30 | Plan written: 14 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 16:34 | Plan fixed: 14 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 16:38 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-23 18:59 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-23 18:59 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-23 18:59 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-23 18:59 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-23 18:59 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 18:59 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 18:59 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 18:59 | Integrate (Waves) | integrator | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 18:59 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 18:59 | Verify 1 | verifier | ✅ passed |
| 2026-12-23 18:59 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 7 follow-ups |
| 2026-12-23 18:59 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 18:59 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 0 follow-ups |
| 2026-12-23 18:59 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 19:23 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 19:23 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-23 19:23 | Stopped: environment problem (missing tool or module, Playwright timeouts on an overloaded machine, or checks.py past its Bash timeout), the person fixes the environment and re-runs. Open: checks.py : checks.py did not end within the Bash timeout: the single foreground run of `python3 .claude/scripts/tickets/checks.py --ticket T6.10` in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T6.10 was cut off (exit 137, 'Stopped by signal 15: the running checks' processes a | workflow | ❌ |
| 2026-12-23 19:23 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T6.10 on feature/T6.10; /ticket-run T6.10 continues it | workflow | ⚠️ |
| 2026-12-23 19:46 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 19:46 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T6.10` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-23 16:18:00 |
| 🕒 Last activity | 2026-12-23 19:46:30 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h28m30s** |
| 🤖 Time with agents working (sum of runs) | 3h12m18s |
| ⏸️ Time between runs (approvals, fixes) | 16m12s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **18.42M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 63k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 64k | 1.67M | 2.54M | **4.28M** |
| 🔵 sonnet | 0k | 175k | 1.40M | 7.69M | **9.27M** |
| 🟣 opus | 0k | 125k | 370k | 4.37M | **4.87M** |
| **All models** | 0k | 365k | 3.44M | 14.61M | **18.42M** |

### 1. ticket-plan · 2026-12-23 16:18:00 to 16:34:29 · ⏱️ 16m28s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 16:18:00 | 16:19:46 | 1m46s | 3 |
| Check | 16:19:46 | 16:19:54 | 0m07s | 1 |
| Plan | 16:19:54 | 16:30:23 | 10m28s | 1 |
| Write | 16:30:23 | 16:34:29 | 4m05s | 5 |

Tokens of this run: 0k · 120k · 557k · 3.65M · **4.33M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T6.10 | 🟢 haiku | 16:18:00 | 16:18:08 | 0m07s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T6.10 | 🟢 haiku | 16:18:09 | 16:18:45 | 0m36s | 0k | 0k | 31k | 34k | **66k** |
| ✅ ticket-writer T6.10 | 🔵 sonnet | 16:18:46 | 16:19:46 | 1m00s | 0k | 11k | 113k | 686k | **811k** |
| ✅ check TICKET.md T6.10 | 🟢 haiku | 16:19:46 | 16:19:54 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T6.10 | 🟣 opus | 16:19:54 | 16:30:23 | 10m28s | 0k | 72k | 159k | 2.72M | **2.95M** |
| ✅ plan.py write T6.10 | 🟢 haiku | 16:30:23 | 16:30:26 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T6.10 | 🟢 haiku | 16:30:27 | 16:30:34 | 0m07s | 0k | 1k | 33k | 35k | **69k** |
| ✅ planner fix T6.10 | 🟣 opus | 16:30:35 | 16:34:12 | 3m36s | 0k | 32k | 56k | 6k | **96k** |
| ✅ plan.py write fix T6.10 | 🟢 haiku | 16:34:12 | 16:34:15 | 0m02s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md fix T6.10 | 🟢 haiku | 16:34:15 | 16:34:29 | 0m13s | 0k | 1k | 33k | 35k | **69k** |

### 2. ticket-run · 2026-12-23 16:39:31 to 19:02:38 · ⏱️ 2h23m06s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:39:31 | 16:40:20 | 0m49s | 4 |
| Waves | 16:40:22 | 17:50:00 | 1h09m38s | 26 |
| Verify | 17:50:00 | 18:31:37 | 41m37s | 2 |
| Review | 18:31:38 | 18:59:32 | 27m54s | 6 |
| Finish | 18:59:32 | 19:02:38 | 3m05s | 5 |

Tokens of this run: 0k · 224k · 2.24M · 10.41M · **12.88M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.10 | 🟢 haiku | 16:39:31 | 16:40:14 | 0m43s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T6.10 | 🟢 haiku | 16:40:15 | 16:40:20 | 0m05s | 0k | 1k | 32k | 34k | **67k** |
| ✅ outline 2/3 T6.10 | 🟢 haiku | 16:40:15 | 16:40:20 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 3/3 T6.10 | 🟢 haiku | 16:40:15 | 16:40:20 | 0m05s | 0k | 1k | 32k | 34k | **67k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:40:22 | 16:41:28 | 1m06s | 0k | 4k | 44k | 126k | **175k** |
| ✅ K02 test-writer | 🔵 sonnet | 16:40:23 | 16:41:28 | 1m05s | 0k | 4k | 44k | 119k | **168k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:40:24 | 16:41:28 | 1m04s | 0k | 7k | 77k | 357k | **442k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:40:25 | 16:41:27 | 1m02s | 0k | 0k | 28k | 5k | **34k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:40:26 | 16:41:29 | 1m02s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K06 test-writer | 🔵 sonnet | 16:40:28 | 16:41:30 | 1m02s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:44:13 | 16:46:56 | 2m43s | 0k | 7k | 49k | 227k | **284k** |
| ✅ K02 test-writer | 🔵 sonnet | 16:44:13 | 16:46:23 | 2m10s | 0k | 2k | 46k | 176k | **224k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:44:13 | 16:52:37 | 8m23s | 0k | 28k | 117k | 1.27M | **1.42M** |
| ✅ K04 test-writer | 🔵 sonnet | 16:44:13 | 16:50:43 | 6m30s | 0k | 28k | 118k | 1.11M | **1.26M** |
| ✅ K05 test-writer | 🔵 sonnet | 16:44:13 | 16:47:39 | 3m26s | 0k | 3k | 54k | 234k | **293k** |
| ✅ K06 test-writer | 🔵 sonnet | 16:44:13 | 16:56:08 | 11m55s | 0k | 11k | 87k | 645k | **744k** |
| ✅ integrate Waves | 🟢 haiku | 16:56:09 | 16:56:20 | 0m10s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K07 implementer | 🔵 sonnet | 16:56:21 | 17:21:14 | 24m53s | 0k | 3k | 91k | 232k | **328k** |
| ✅ K09 implementer | 🔵 sonnet | 16:56:21 | 17:08:25 | 12m04s | 0k | 4k | 46k | 176k | **227k** |
| ✅ K10 implementer | 🔵 sonnet | 16:56:22 | 16:58:21 | 1m59s | 0k | 3k | 42k | 167k | **212k** |
| ✅ integrate Waves | 🟢 haiku | 17:21:15 | 17:21:28 | 0m13s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K08 implementer | 🔵 sonnet | 17:21:29 | 17:36:03 | 14m33s | 0k | 3k | 53k | 276k | **333k** |
| ✅ K11 implementer | 🔵 sonnet | 17:21:30 | 17:35:43 | 14m13s | 0k | 11k | 66k | 389k | **467k** |
| ✅ integrate Waves | 🟢 haiku | 17:36:03 | 17:36:10 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K12 implementer | 🔵 sonnet | 17:36:11 | 17:48:31 | 12m20s | 0k | 7k | 72k | 321k | **401k** |
| ✅ K14 doc-writer | 🟢 haiku | 17:36:12 | 17:36:38 | 0m26s | 0k | 5k | 60k | 273k | **339k** |
| ✅ integrate Waves | 🟢 haiku | 17:48:32 | 17:48:39 | 0m07s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K13 doc-writer | 🟢 haiku | 17:48:40 | 17:49:33 | 0m52s | 0k | 8k | 69k | 643k | **722k** |
| ✅ integrate Waves | 🟢 haiku | 17:49:34 | 17:49:40 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ integrator Waves | 🔵 sonnet | 17:49:40 | 17:50:00 | 0m19s | 0k | 2k | 45k | 176k | **224k** |
| ✅ verifier round 1 | 🟢 haiku | 17:50:00 | 18:31:20 | 41m19s | 0k | 0k | 65k | 9k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 18:31:20 | 18:31:37 | 0m17s | 0k | 3k | 33k | 35k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 18:31:38 | 18:35:03 | 3m25s | 0k | 18k | 111k | 1.50M | **1.63M** |
| ✅ K13 doc-writer (fix) | 🟢 haiku | 18:35:04 | 18:36:47 | 1m43s | 0k | 2k | 41k | 154k | **199k** |
| ✅ integrate Review | 🟢 haiku | 18:36:47 | 18:36:53 | 0m06s | 0k | 0k | 30k | 34k | **66k** |
| ✅ verifier after review 1 | 🟢 haiku | 18:36:54 | 18:58:53 | 21m59s | 0k | 0k | 65k | 4k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 18:58:54 | 18:59:05 | 0m10s | 0k | 3k | 36k | 31k | **70k** |
| ✅ reviewer round 2 | 🟣 opus | 18:59:05 | 18:59:32 | 0m27s | 0k | 2k | 42k | 151k | **196k** |
| ✅ events T6.10 | 🟢 haiku | 18:59:32 | 18:59:39 | 0m06s | 0k | 1k | 32k | 35k | **69k** |
| ✅ scribe T6.10 | 🟢 haiku | 18:59:40 | 18:59:59 | 0m19s | 0k | 4k | 44k | 158k | **207k** |
| ✅ explainer T6.10 | 🔵 sonnet | 18:59:40 | 19:02:30 | 2m50s | 0k | 29k | 170k | 981k | **1.18M** |
| ✅ docs check T6.10 1 | 🟢 haiku | 19:02:31 | 19:02:34 | 0m03s | 0k | 0k | 30k | 34k | **65k** |
| ✅ timings T6.10 | 🟢 haiku | 19:02:35 | 19:02:38 | 0m03s | 0k | 0k | 30k | 34k | **65k** |

### 3. ticket-run · 2026-12-23 19:06:19 to 19:23:07 · ⏱️ 16m47s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:06:19 | 19:06:52 | 0m32s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:06:52 | 19:22:56 | 16m03s | 3 |
| Review | | | not run | 0 |
| Finish | 19:22:57 | 19:23:07 | 0m10s | 1 |

Tokens of this run: 0k · 10k · 319k · 296k · **625k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.10 | 🟢 haiku | 19:06:19 | 19:06:46 | 0m27s | 0k | 3k | 34k | 35k | **74k** |
| ✅ outline 1/3 T6.10 | 🟢 haiku | 19:06:47 | 19:06:51 | 0m04s | 0k | 1k | 31k | 34k | **67k** |
| ✅ outline 2/3 T6.10 | 🟢 haiku | 19:06:47 | 19:06:52 | 0m05s | 0k | 0k | 31k | 34k | **67k** |
| ✅ outline 3/3 T6.10 | 🟢 haiku | 19:06:47 | 19:06:51 | 0m04s | 0k | 1k | 31k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 19:06:52 | 19:22:50 | 15m58s | 0k | 0k | 62k | 43k | **106k** |
| ✅ verifier round 1 | 🟢 haiku | 19:06:52 | 19:22:50 | 15m58s | 0k | 0k | 62k | 43k | **106k** |
| ✅ verdict page 0 | 🟢 haiku | 19:22:52 | 19:22:56 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ events T6.10 | 🟢 haiku | 19:22:57 | 19:23:07 | 0m10s | 0k | 1k | 33k | 34k | **69k** |

### 4. ticket-run · 2026-12-23 19:30:36 to 19:46:30 · ⏱️ 15m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:30:36 | 19:31:15 | 0m39s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:31:16 | 19:46:13 | 14m57s | 2 |
| Review | | | not run | 0 |
| Finish | 19:46:13 | 19:46:30 | 0m17s | 3 |

Tokens of this run: 0k · 9k · 319k · 248k · **577k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.10 | 🟢 haiku | 19:30:36 | 19:31:10 | 0m34s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T6.10 | 🟢 haiku | 19:31:11 | 19:31:15 | 0m04s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 2/3 T6.10 | 🟢 haiku | 19:31:11 | 19:31:15 | 0m04s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 3/3 T6.10 | 🟢 haiku | 19:31:11 | 19:31:15 | 0m04s | 0k | 1k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 19:31:16 | 19:46:05 | 14m49s | 0k | 0k | 63k | 4k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 19:46:07 | 19:46:13 | 0m06s | 0k | 1k | 33k | 33k | **68k** |
| ✅ events T6.10 | 🟢 haiku | 19:46:13 | 19:46:22 | 0m09s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T6.10 1 | 🟢 haiku | 19:46:24 | 19:46:28 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| 🔄 integrator finish T6.10 | 🔵 sonnet | 19:46:28 | 19:46:30 | 0m02s | 0k | 0k | 28k | 6k | **34k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/module/ticket/group/run/run.py` `src/hscaffold/command/ticket` `tests/module/ticket/group/run` | The ticket assumes P5 already wired `--force`, but no `--force` option exists and nothing calls `StartRule.force`. `StartRule.notes` (NOT_VISIBLE_NOTE) is never printed either. AC9 and AC10 hold at the rule's API only, so the person cannot reach them yet. File a ticket that adds `--force` to `ticket run` and `ticket next`, has GroupRun call `rule.force` on a held ticket, and prints `rule.notes` as a line. Each needs an end-to-end test. |
| `src/hscaffold/module/ticket/start/rule/team/team.py` `src/hscaffold/extension/adapter/pm/github/github.py` | Each start makes two GitHub calls for every open item of another person (`_node`, then the comment pages), plus three or four more to publish. GroupRun._pass then repeats this on every pass for every held ticket. Consider a cache of the read for one pass (or the 30 s cache of UC-F9-04), or reading the comments in the same GraphQL query as list_items. |
| `src/hscaffold/module/ticket/start/rule/team/change/change.py` `tests/module/ticket/start/rule/team/change/test_change.py` | A pull request whose head lives only in a fork cannot be fetched from `origin`. It gives None, and UNREAD_PULL_REASON then refuses every start of the whole team while that pull request is open. A fork head that shares its name with a branch of `origin` reads the wrong branch. Fetch the host's pull request reference instead (`refs/pull/<n>/head` on GitHub), or have the host adapter give the head's repository. |
| `src/hscaffold/module/ticket/start/rule/team/change/change.py` | GIT_TIMEOUT_S is 120 s, and the pull requests are fetched one after the other, so a slow remote can hold one judgement for minutes. Consider one fetch for every head, or a shorter limit. |
| `src/hscaffold/module/ticket/start/rule/team/team.py` `src/hscaffold/module/ticket/start/rule/rule.py` | The record of a Done or closed item is ignored, but nothing tells the person, whereas 5a says the line says so. Add a note naming the stale records that were ignored. |
| `src/hscaffold/module/ticket/group/run/run.py` | `_held_single` lets a ticket run when it is held only by its own reasons (LIMIT_REASON, STARTED_REASON). `judge` publishes only on a verdict with no reasons, so a single ticket that the machine limit held when it was judged starts without its record on the board. Publish before the run starts on that path too. |
| `src/hscaffold/module/ticket/README.md` | The Mermaid flowchart of 'The start rule across the team' shows an unreadable record refusing at once. The code collects that reason and still reads the pull requests (`read` returns every reason, the tool's before the host's). Change the edge so it shows the reasons being collected. |
