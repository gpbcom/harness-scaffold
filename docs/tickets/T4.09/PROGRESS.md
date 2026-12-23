# 🎫 T4.09: GitHub Projects adapter, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T04-02](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md)
- [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#tests)
- [📌 REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [⚙️ T4 Project-management adapters](../../specs/03-technical/t04-project-management-adapters/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-14 11:43 | Plan written: 10 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-14 12:19 | Dropped tests/contract/pm/conftest.py (CREDENTIAL filter) from K01 and the plan prose: the groundwork #311 AdapterSuite leaves out an adapter whose own folder tests/contract/pm/github/project/ holds a conftest.py. | coordinator | 🟢 check_plan.py and check_plan_paths.py pass |
| 2026-12-14 12:55 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-15 15:01 | Plan change: K09 also owns mkdocs.yml, to add the new adapter page to the site menu | 👤 person | 🟢 |
| 2026-12-16 12:02 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-16 12:02 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 12:02 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 12:02 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 12:02 | Verify 1 | verifier | ❌ 5 failures |
| 2026-12-16 12:02 | Integrate (Verify) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-16 12:02 | Verify 2 | verifier | ✅ passed |
| 2026-12-16 12:02 | Review 1 (full) | reviewer | ⚠️ 3 blocking, 9 follow-ups |
| 2026-12-16 12:02 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 12:02 | Review 2 (confirm fixes) | reviewer | ⚠️ 1 blocking, 4 follow-ups |
| 2026-12-16 12:02 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-16 12:02 | Review 3 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-16 12:02 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-16 12:20 | Code reviewed, push approved | 👤 person | 🟢 |
| 2026-12-16 12:40 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-16 12:40 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/adapter/pm/github/project/api/client.py tests/contract/pm/github/project/api/test_client.py | Owner K07. With no Retry-After header, _rate_wait returns 0.0, so the four requests go out back to back and the call then fails. GitHub's primary limit, the GraphQL RATE_LIMITED answer included, gives X-RateLimit-Reset and not Retry-After. Read X-RateLimit-Reset, and wait at least one second when GitHub says nothing, as GitHubClient._wait_s of the Git host adapter already does. The 0 second wait is pinned by the approved plan, hence a follow-up. |
| src/hscaffold/adapter/pm/github/project/api/client.py | Owner K07. TIMEOUT_S is 30 s where the Proposed figure for a move is 10 s. The merged GitHub and GitLab host adapters also use 30 s, so settle one value for every adapter, or have the owner confirm the figure. |
| src/hscaffold/adapter/pm/github/project/api/client.py tests/contract/pm/github/project/api/test_client.py | Owner K07. _attempt catches HTTPError and OSError only. http.client.HTTPException (IncompleteRead, BadStatusLine) is neither, so a cut answer escapes as a raw exception. Catch it as the two Git host clients do. |
| src/hscaffold/adapter/pm/github/project/project.py tests/contract/pm/github/project/test_link.py tests/contract/pm/github/project/test_board.py | Owner K08. update_item replaces the whole body, so the 'Blocked by' lines, the task-list lines and a fingerprint marker are lost until link() runs again, and read_item then gives an empty blocked_by. Carry over the lines the adapter wrote itself, or state in the docstring and the README that the caller must link again, so that T6.01 does so on a refresh. |
| src/hscaffold/adapter/pm/github/project/project.py | Owner K08. Each create_item reads every page of the project's items, every page of the repository's issues, the labels and the milestones, so the cost of creating a board grows with the square of its size. Keep an index of roadmap ids on the adapter for the length of a run. Best done with T6.01, which lists the items first. |
| src/hscaffold/adapter/pm/github/project/project.py tests/contract/pm/github/project/test_board.py | Owner K08. create_item adopts any repository issue whose first word is the roadmap id. An unrelated issue titled 'P1 crash on start-up' would become phase P1, read back as a ticket because it has no kind marker. Prefer an issue that holds the kind marker, and report when one without it is adopted. |
| src/hscaffold/adapter/pm/project_tool.py src/hscaffold/adapter/pm/github/project/project.py | Not this ticket's files alone: the project-management interface of T4.08 has no caller and no reserved operation, unlike GitHostAdapter.check_caller, so remove_label of this adapter removes the approval label for anyone. Add the guard to ProjectToolAdapter before an agent can reach it (T6.07 tests the refusal). |
| src/hscaffold/module/lifecycle/doctor/doctor.py | hscaffold doctor does not call check_access or check_columns of a project-management adapter yet. The approved plan leaves this to P6, but the rows of T6.02 and T6.08 do not state it. Name the ticket that wires it in the roadmap, so that it is not lost. |
| docs/technical/README.md | Owner K09. The status callout, the structure tree and the list of pages still name only the GitHub and GitLab adapters. Add adapters/github-projects.md. |
| src/hscaffold/adapter/pm/github/project/project.py tests/contract/pm/github/project/test_board.py | Owner K08. _label_ids (project.py:465-469) reads the first page of Repository twice: once through _repository for the ids, then again through _paged for the labels. Every create_item and file_issue therefore sends one request more than before the fix, even with no labels, which adds up when a whole roadmap is created. Take the repository ids from the first page that _paged reads, or use the cached repository_id. |
| src/hscaffold/adapter/pm/github/project/project.py src/hscaffold/adapter/pm/github/project/README.md | Owner K08 and K10. The class Notes ('A move sends at most three requests') and the summary of move_item ('in at most three requests') still state the limit without the cases the README now gives: four requests when the issue is not on the project yet, more when the project is missing. Since this fix, Projects is also read page by page, so a first move sends one more request per further 20 projects that match the title. Say so in the docstrings, in README step 7 and in the first bullet of Limits. |
| src/hscaffold/adapter/pm/github/project/project.py tests/contract/pm/github/project/test_board.py | Owner K08. remove_label still compares label names with their case, while _label_ids and update_item now ignore it: removing 'phase:p1' from an issue that holds 'Phase:P1' does nothing and says nothing. _label_ids also returns the same id twice when two names differ only in case. Compare in lower case in both places. |
| src/hscaffold/adapter/pm/README.md | Owner K10, at integration. T4.10 (commit c9441fd8, on feature/tickets, not yet on origin/develop) rewrites the same status callout and the neighbouring row of the adapters table. Whichever ticket merges second must keep both: GitHub Projects and Jira built, only GitLab still to come. |
| src/hscaffold/adapter/pm/github/project/README.md | Owner K10. Line 68, Business logic: the corrected sentence makes a line of 131 characters, while the paragraph around it wraps at 120. Rewrap the paragraph. Wording and behaviour are unaffected. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T4.09` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-14 11:14:27 |
| 🕒 Last activity | 2026-12-16 12:55:17 |
| ⏱️ **Overall ticket time** (first start to last activity) | **49h40m49s** |
| 🤖 Time with agents working (sum of runs) | 3h08m19s |
| ⏸️ Time between runs (approvals, fixes) | 46h32m30s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **21.85M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 31k · 41k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 98k | 1.83M | 4.33M | **6.26M** |
| 🔵 sonnet | 0k | 204k | 1.28M | 8.94M | **10.42M** |
| 🟣 opus | 0k | 181k | 619k | 4.36M | **5.16M** |
| **All models** | 0k | 484k | 3.73M | 17.63M | **21.85M** |

### 1. ticket-plan · 2026-12-14 11:14:27 to 11:15:24 · ⏱️ 0m57s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:14:27 | 11:15:24 | 0m57s | 2 |
| Check | | | not run | 0 |
| Plan | | | not run | 0 |
| Write | | | not run | 0 |

Tokens of this run: 0k · 0k · 30k · 33k · **64k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.09 | 🟢 haiku | 11:14:27 | 11:14:32 | 0m05s | 0k | 0k | 30k | 33k | **64k** |
| 🔄 claim T4.09 | 🟢 haiku | 11:14:33 | 11:15:24 | 0m51s | 0k | 0k | 0k | 0k | **0k** |

### 2. ticket-plan · 2026-12-14 11:18:20 to 11:43:27 · ⏱️ 25m06s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:18:20 | 11:22:10 | 3m49s | 3 |
| Check | 11:22:10 | 11:22:26 | 0m16s | 1 |
| Plan | 11:22:27 | 11:43:11 | 20m44s | 1 |
| Write | 11:43:11 | 11:43:27 | 0m15s | 2 |

Tokens of this run: 0k · 156k · 401k · 2.81M · **3.37M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.09 | 🟢 haiku | 11:18:20 | 11:18:25 | 0m05s | 0k | 0k | 30k | 33k | **64k** |
| ✅ claim T4.09 | 🟢 haiku | 11:18:26 | 11:19:29 | 1m02s | 0k | 0k | 30k | 33k | **64k** |
| ✅ ticket-writer T4.09 | 🔵 sonnet | 11:19:35 | 11:22:10 | 2m34s | 0k | 8k | 68k | 380k | **457k** |
| ✅ check TICKET.md T4.09 | 🟢 haiku | 11:22:10 | 11:22:26 | 0m16s | 0k | 0k | 31k | 33k | **65k** |
| ✅ planner T4.09 | 🟣 opus | 11:22:27 | 11:43:11 | 20m44s | 0k | 144k | 177k | 2.27M | **2.59M** |
| ✅ plan.py write T4.09 | 🟢 haiku | 11:43:11 | 11:43:15 | 0m03s | 0k | 0k | 30k | 32k | **64k** |
| ✅ check PLAN.md T4.09 | 🟢 haiku | 11:43:15 | 11:43:27 | 0m11s | 0k | 1k | 32k | 33k | **67k** |

### 3. ticket-run · 2026-12-15 15:46:09 to 16:21:21 · ⏱️ 35m12s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:46:09 | 15:49:23 | 3m13s | 4 |
| Waves | 15:49:24 | 16:21:21 | 31m57s | 18 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 133k · 858k · 5.12M · **6.11M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.09 | 🟢 haiku | 15:46:09 | 15:46:57 | 0m47s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T4.09 | 🟢 haiku | 15:46:57 | 15:48:59 | 2m02s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T4.09 | 🟢 haiku | 15:46:57 | 15:48:19 | 1m21s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 3/3 T4.09 | 🟢 haiku | 15:46:57 | 15:49:23 | 2m25s | 0k | 1k | 32k | 33k | **67k** |
| ✅ K01 test-writer | 🔵 sonnet | 15:49:24 | 15:55:41 | 6m17s | 0k | 28k | 86k | 1.07M | **1.18M** |
| ✅ K02 test-writer | 🔵 sonnet | 15:49:24 | 15:51:07 | 1m42s | 0k | 8k | 52k | 297k | **357k** |
| ✅ K03 test-writer | 🔵 sonnet | 15:49:24 | 15:51:54 | 2m29s | 0k | 6k | 50k | 294k | **352k** |
| ✅ K04 test-writer | 🔵 sonnet | 15:49:25 | 15:54:26 | 5m00s | 0k | 6k | 51k | 244k | **302k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:49:25 | 15:51:58 | 2m32s | 0k | 5k | 47k | 184k | **237k** |
| ✅ K06 test-writer | 🔵 sonnet | 15:49:25 | 15:50:59 | 1m33s | 0k | 6k | 52k | 293k | **353k** |
| ✅ integrate Waves | 🟢 haiku | 15:55:42 | 15:55:50 | 0m08s | 0k | 0k | 31k | 33k | **65k** |
| ❌ K07 implementer | 🔵 sonnet | 15:55:51 | 16:01:37 | 5m46s | 0k | 27k | 89k | 1.38M | **1.50M** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 16:03:20 | 16:03:35 | 0m15s | 0k | 1k | 34k | 117k | **153k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 16:03:20 | 16:04:02 | 0m41s | 0k | 1k | 34k | 154k | **190k** |
| ✅ integrate Waves | 🟢 haiku | 16:04:03 | 16:04:13 | 0m09s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K07 implementer | 🔵 sonnet | 16:04:14 | 16:05:01 | 0m47s | 0k | 2k | 42k | 386k | **431k** |
| ✅ integrate Waves | 🟢 haiku | 16:06:41 | 16:11:39 | 4m58s | 0k | 0k | 32k | 33k | **66k** |
| 🔄 K08 implementer | 🔵 sonnet | 16:11:40 | 16:20:17 | 8m36s | 0k | 31k | 90k | 460k | **581k** |
| 🔄 K08 implementer (retry) | 🔵 sonnet | 16:20:17 | 16:20:18 | 0m00s | 0k | 0k | 0k | 0k | **0k** |
| 🔄 events T4.09 | 🟢 haiku | 16:20:19 | 16:20:20 | 0m01s | 0k | 0k | 0k | 0k | **0k** |
| 🔄 events T4.09 | 🟢 haiku | 16:20:25 | 16:21:14 | 0m48s | 0k | 0k | 0k | 0k | **0k** |
| 🔄 scribe events T4.09 | 🟢 haiku | 16:21:14 | 16:21:21 | 0m07s | 0k | 0k | 0k | 0k | **0k** |

### 4. ticket-run · 2026-12-16 10:21:57 to 12:04:14 · ⏱️ 1h42m16s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:21:57 | 10:22:31 | 0m33s | 4 |
| Waves | 10:22:32 | 10:42:32 | 20m00s | 6 |
| Verify | 10:42:32 | 11:22:26 | 39m53s | 10 |
| Review | 11:22:26 | 12:02:37 | 40m11s | 12 |
| Finish | 12:02:37 | 12:04:14 | 1m36s | 5 |

Tokens of this run: 0k · 182k · 2.06M · 9.28M · **11.52M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.09 | 🟢 haiku | 10:21:57 | 10:22:23 | 0m25s | 0k | 3k | 36k | 33k | **73k** |
| ✅ outline 1/3 T4.09 | 🟢 haiku | 10:22:23 | 10:22:29 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T4.09 | 🟢 haiku | 10:22:23 | 10:22:30 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 3/3 T4.09 | 🟢 haiku | 10:22:23 | 10:22:31 | 0m07s | 0k | 1k | 32k | 33k | **67k** |
| ✅ K08 implementer | 🔵 sonnet | 10:22:32 | 10:29:35 | 7m02s | 0k | 38k | 131k | 1.60M | **1.77M** |
| ✅ integrate Waves | 🟢 haiku | 10:32:20 | 10:39:02 | 6m42s | 0k | 1k | 33k | 68k | **104k** |
| ✅ K09 doc-writer | 🟢 haiku | 10:39:03 | 10:39:40 | 0m37s | 0k | 5k | 55k | 315k | **376k** |
| ✅ integrate Waves | 🟢 haiku | 10:39:41 | 10:39:47 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K10 doc-writer | 🟢 haiku | 10:39:47 | 10:42:25 | 2m37s | 0k | 21k | 89k | 1.60M | **1.71M** |
| ✅ integrate Waves | 🟢 haiku | 10:42:26 | 10:42:32 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 10:42:32 | 10:52:20 | 9m48s | 0k | 3k | 73k | 0k | **76k** |
| ✅ verdict page 0 | 🟢 haiku | 10:52:21 | 10:52:45 | 0m23s | 0k | 6k | 37k | 33k | **77k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 10:52:45 | 10:53:43 | 0m58s | 0k | 1k | 38k | 198k | **239k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 10:52:46 | 10:55:37 | 2m51s | 0k | 1k | 43k | 171k | **216k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 10:52:46 | 10:54:07 | 1m21s | 0k | 2k | 51k | 350k | **403k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 10:52:47 | 10:53:45 | 0m58s | 0k | 2k | 44k | 216k | **263k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 10:52:47 | 10:53:44 | 0m57s | 0k | 1k | 43k | 214k | **260k** |
| ✅ integrate Verify | 🟢 haiku | 10:55:38 | 10:55:44 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 10:55:45 | 11:22:15 | 26m30s | 0k | 0k | 39k | 33k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 11:22:16 | 11:22:26 | 0m09s | 0k | 2k | 33k | 33k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 11:22:26 | 11:26:04 | 3m37s | 0k | 23k | 261k | 1.62M | **1.90M** |
| ✅ FIX-K08+K07+K01+K03+K02 implementer (fix) | 🔵 sonnet | 11:26:05 | 11:33:52 | 7m47s | 0k | 9k | 68k | 497k | **575k** |
| ✅ K10 doc-writer (fix) | 🟢 haiku | 11:26:05 | 11:27:21 | 1m16s | 0k | 9k | 76k | 761k | **847k** |
| ✅ integrate Review | 🟢 haiku | 11:33:52 | 11:39:53 | 6m01s | 0k | 0k | 60k | 5k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 11:39:54 | 11:49:52 | 9m58s | 0k | 0k | 65k | 4k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 11:49:53 | 11:50:03 | 0m10s | 0k | 2k | 32k | 33k | **68k** |
| ✅ reviewer round 2 | 🟣 opus | 11:50:03 | 11:51:19 | 1m16s | 0k | 8k | 112k | 260k | **381k** |
| ✅ K10 doc-writer (fix) | 🟢 haiku | 11:51:20 | 11:52:00 | 0m39s | 0k | 2k | 37k | 120k | **160k** |
| ✅ integrate Review | 🟢 haiku | 11:52:00 | 11:52:06 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier after review 2 | 🟢 haiku | 11:52:06 | 12:01:26 | 9m19s | 0k | 0k | 63k | 42k | **105k** |
| ✅ verdict page 0 | 🟢 haiku | 12:01:27 | 12:01:38 | 0m11s | 0k | 2k | 32k | 33k | **68k** |
| ✅ reviewer round 3 | 🟣 opus | 12:01:39 | 12:02:37 | 0m58s | 0k | 4k | 68k | 220k | **293k** |
| ✅ events T4.09 | 🟢 haiku | 12:02:37 | 12:02:45 | 0m07s | 0k | 1k | 33k | 33k | **68k** |
| ✅ scribe T4.09 | 🟢 haiku | 12:02:45 | 12:03:15 | 0m29s | 0k | 6k | 46k | 134k | **188k** |
| ✅ explainer T4.09 | 🔵 sonnet | 12:02:45 | 12:04:01 | 1m15s | 0k | 10k | 61k | 348k | **420k** |
| ✅ docs check T4.09 1 | 🟢 haiku | 12:04:01 | 12:04:07 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T4.09 | 🟢 haiku | 12:04:07 | 12:04:14 | 0m06s | 0k | 0k | 31k | 33k | **65k** |

### 5. ticket-run · 2026-12-16 12:30:29 to 12:55:17 · ⏱️ 24m47s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:30:29 | 12:31:19 | 0m49s | 4 |
| Waves | | | not run | 0 |
| Verify | 12:31:19 | 12:40:38 | 9m18s | 2 |
| Review | | | not run | 0 |
| Finish | 12:40:38 | 12:55:17 | 14m38s | 5 |

Tokens of this run: 0k · 11k · 385k · 386k · **783k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.09 | 🟢 haiku | 12:30:29 | 12:30:53 | 0m24s | 0k | 3k | 34k | 34k | **72k** |
| ✅ outline 1/3 T4.09 | 🟢 haiku | 12:30:54 | 12:31:03 | 0m09s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 2/3 T4.09 | 🟢 haiku | 12:30:54 | 12:31:19 | 0m25s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 3/3 T4.09 | 🟢 haiku | 12:30:54 | 12:31:15 | 0m21s | 0k | 1k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 12:31:19 | 12:40:06 | 8m46s | 0k | 0k | 58k | 9k | **68k** |
| ✅ verdict page 0 | 🟢 haiku | 12:40:07 | 12:40:38 | 0m31s | 0k | 2k | 32k | 33k | **68k** |
| ✅ events T4.09 | 🟢 haiku | 12:40:38 | 12:40:45 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T4.09 1 | 🟢 haiku | 12:40:45 | 12:40:53 | 0m08s | 0k | 0k | 31k | 33k | **64k** |
| ✅ explainer T4.09 (fix links) | 🔵 sonnet | 12:40:54 | 12:41:00 | 0m06s | 0k | 0k | 31k | 38k | **70k** |
| ✅ docs check T4.09 2 | 🟢 haiku | 12:41:01 | 12:41:06 | 0m05s | 0k | 0k | 3k | 60k | **64k** |
| ✅ integrator finish T4.09 | 🔵 sonnet | 12:41:06 | 12:55:17 | 14m10s | 0k | 0k | 67k | 42k | **110k** |
<!-- /timings -->
