# 🎫 T3.21: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📜 D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-11 20:35 | Plan written: 7 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:09 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-12 14:36 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-12 14:36 | Wave 1: 3 of 3 tasks done | workers | ✅ |
| 2026-12-12 14:36 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-12 14:36 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-12 14:36 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-12 14:36 | Verify 1 | verifier | ✅ passed |
| 2026-12-12 14:36 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-12 14:36 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-12 14:43 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-12 14:43 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.21` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-11 20:16:48 |
| 🕒 Last activity | 2026-12-12 14:43:54 |
| ⏱️ **Overall ticket time** (first start to last activity) | **18h27m06s** |
| 🤖 Time with agents working (sum of runs) | 36m28s |
| ⏸️ Time between runs (approvals, fixes) | 17h50m37s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **7.60M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 30k · 60k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 64k | 946k | 1.54M | **2.56M** |
| 🔵 sonnet | 0k | 53k | 477k | 2.31M | **2.84M** |
| 🟣 opus | 0k | 56k | 211k | 1.93M | **2.20M** |
| **All models** | 0k | 174k | 1.64M | 5.78M | **7.60M** |

### 1. ticket-plan · 2026-12-11 20:16:48 to 20:35:54 · ⏱️ 19m05s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:16:48 | 20:20:28 | 3m39s | 2 |
| Check | 20:20:28 | 20:24:06 | 3m38s | 3 |
| Plan | 20:24:07 | 20:29:38 | 5m31s | 1 |
| Write | 20:29:38 | 20:35:54 | 6m15s | 2 |

Tokens of this run: 0k · 83k · 417k · 1.73M · **2.23M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.21 | 🟢 haiku | 20:16:48 | 20:16:53 | 0m04s | 0k | 0k | 30k | 32k | **62k** |
| ✅ ticket-writer T3.21 | 🔵 sonnet | 20:16:59 | 20:20:28 | 3m28s | 0k | 6k | 73k | 395k | **474k** |
| ✅ check TICKET.md T3.21 | 🟢 haiku | 20:20:28 | 20:22:59 | 2m30s | 0k | 0k | 30k | 32k | **63k** |
| ✅ ticket-writer fix T3.21 | 🔵 sonnet | 20:22:59 | 20:24:01 | 1m02s | 0k | 1k | 33k | 114k | **149k** |
| ✅ check TICKET.md T3.21 | 🟢 haiku | 20:24:02 | 20:24:06 | 0m04s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T3.21 | 🟣 opus | 20:24:07 | 20:29:38 | 5m31s | 0k | 41k | 95k | 796k | **934k** |
| ✅ scribe T3.21 | 🟢 haiku | 20:29:38 | 20:31:18 | 1m39s | 0k | 31k | 91k | 293k | **416k** |
| ✅ check PLAN.md T3.21 | 🟢 haiku | 20:31:19 | 20:35:54 | 4m35s | 0k | 1k | 31k | 33k | **66k** |

### 2. ticket-run · 2026-12-12 14:24:55 to 14:37:39 · ⏱️ 12m43s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:24:55 | 14:25:25 | 0m30s | 4 |
| Waves | 14:25:26 | 14:29:49 | 4m23s | 10 |
| Verify | 14:29:50 | 14:33:41 | 3m51s | 2 |
| Review | 14:33:41 | 14:36:04 | 2m22s | 1 |
| Finish | 14:36:04 | 14:37:39 | 1m34s | 5 |

Tokens of this run: 0k · 81k · 930k · 3.71M · **4.72M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.21 | 🟢 haiku | 14:24:55 | 14:25:20 | 0m24s | 0k | 3k | 34k | 34k | **72k** |
| ✅ outline 1/3 T3.21 | 🟢 haiku | 14:25:20 | 14:25:24 | 0m03s | 0k | 0k | 31k | 33k | **64k** |
| ✅ outline 2/3 T3.21 | 🟢 haiku | 14:25:20 | 14:25:25 | 0m04s | 0k | 0k | 31k | 33k | **64k** |
| ✅ outline 3/3 T3.21 | 🟢 haiku | 14:25:20 | 14:25:25 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K01 test-writer | 🔵 sonnet | 14:25:26 | 14:25:48 | 0m21s | 0k | 3k | 37k | 118k | **159k** |
| ✅ K02 test-writer | 🔵 sonnet | 14:25:26 | 14:26:15 | 0m49s | 0k | 5k | 41k | 248k | **295k** |
| ✅ K03 test-writer | 🔵 sonnet | 14:25:26 | 14:26:34 | 1m08s | 0k | 8k | 49k | 224k | **282k** |
| ✅ integrate Waves | 🟢 haiku | 14:26:35 | 14:26:40 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K04 implementer | 🔵 sonnet | 14:26:41 | 14:27:42 | 1m01s | 0k | 3k | 41k | 212k | **256k** |
| ✅ K05 implementer | 🔵 sonnet | 14:26:41 | 14:27:58 | 1m17s | 0k | 7k | 46k | 366k | **420k** |
| ✅ K07 doc-writer | 🟢 haiku | 14:26:41 | 14:27:06 | 0m24s | 0k | 4k | 46k | 201k | **252k** |
| ✅ integrate Waves | 🟢 haiku | 14:28:11 | 14:28:17 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K06 implementer | 🔵 sonnet | 14:28:17 | 14:29:31 | 1m14s | 0k | 5k | 48k | 234k | **288k** |
| ✅ integrate Waves | 🟢 haiku | 14:29:45 | 14:29:49 | 0m04s | 0k | 0k | 31k | 33k | **64k** |
| ✅ verifier round 1 | 🟢 haiku | 14:29:50 | 14:33:32 | 3m42s | 0k | 0k | 31k | 73k | **105k** |
| ✅ verdict page 0 | 🟢 haiku | 14:33:33 | 14:33:41 | 0m08s | 0k | 2k | 32k | 33k | **68k** |
| ✅ reviewer round 1 | 🟣 opus | 14:33:41 | 14:36:04 | 2m22s | 0k | 15k | 115k | 1.14M | **1.27M** |
| ✅ events T3.21 | 🟢 haiku | 14:36:04 | 14:36:09 | 0m04s | 0k | 1k | 32k | 33k | **67k** |
| ✅ scribe T3.21 | 🟢 haiku | 14:36:09 | 14:36:32 | 0m22s | 0k | 5k | 48k | 170k | **224k** |
| ✅ explainer T3.21 | 🔵 sonnet | 14:36:09 | 14:37:31 | 1m21s | 0k | 12k | 74k | 352k | **440k** |
| ✅ docs check T3.21 1 | 🟢 haiku | 14:37:31 | 14:37:35 | 0m03s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T3.21 | 🟢 haiku | 14:37:35 | 14:37:39 | 0m03s | 0k | 0k | 31k | 33k | **65k** |

### 3. ticket-run · 2026-12-12 14:39:15 to 14:43:54 · ⏱️ 4m38s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:39:15 | 14:39:44 | 0m28s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:39:44 | 14:43:28 | 3m43s | 2 |
| Review | | | not run | 0 |
| Finish | 14:43:28 | 14:43:54 | 0m26s | 3 |

Tokens of this run: 0k · 9k · 288k · 347k · **644k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.21 | 🟢 haiku | 14:39:15 | 14:39:38 | 0m22s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T3.21 | 🟢 haiku | 14:39:38 | 14:39:43 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 2/3 T3.21 | 🟢 haiku | 14:39:38 | 14:39:43 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 3/3 T3.21 | 🟢 haiku | 14:39:38 | 14:39:44 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 14:39:44 | 14:43:18 | 3m34s | 0k | 0k | 31k | 73k | **104k** |
| ✅ verdict page 0 | 🟢 haiku | 14:43:19 | 14:43:28 | 0m08s | 0k | 2k | 32k | 33k | **68k** |
| ✅ events T3.21 | 🟢 haiku | 14:43:28 | 14:43:32 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T3.21 1 | 🟢 haiku | 14:43:33 | 14:43:37 | 0m03s | 0k | 0k | 31k | 33k | **64k** |
| ✅ integrator finish T3.21 | 🔵 sonnet | 14:43:37 | 14:43:54 | 0m16s | 0k | 0k | 31k | 38k | **70k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `.claude/scripts/bootstrap_harness/throttle/api_throttle.py`, `.claude/scripts/bootstrap_harness/throttle/agent_slots.py`, `tests/harness/throttle/repositories/test_two_repositories.py` | When the merged `max_running` shrinks while another repository's agents still hold higher-numbered slots (for example A ran 10 agents in slot-1..slot-10, then B publishes max_running=1), `AgentSlots.claim` only tries slot-1..slot-<cap>. A free slot-1 therefore lets a new agent start even though more than the cap are running. The overshoot only lasts while the agents that are already running finish, and no running agent is stopped. Fix it by comparing `len(slots.running(folder))` with the effective cap before taking a slot, and add a test with two repositories whose caps differ while agents run. |
| `tests/harness/progress/report/helpers.py` | Apart from the throttle-waiting test, the progress-report tests set neither `HS_THROTTLE_DIR` nor `XDG_STATE_HOME`/`HOME`. `ThrottleReport.lines` now reads the real user's `~/.local/state/hscaffold/throttle/` (read-only, `make=False`) where it used to read the temporary repository's `.git`. Point `XDG_STATE_HOME` (or `HS_THROTTLE_DIR`) into `tmp_path` in `a_repository`, so the report never shows the developer's live throttle. |
| `.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py`, `tests/harness/throttle/shared_settings/test_shared_settings_file.py` | `published()` treats a `seen_at` in the future (after the clock steps back, or a hand-written file) as recent forever, because `moment - seen_at` is negative. Skip or clamp entries whose `seen_at` is later than now plus a small tolerance, and test it. |
| `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py` | The `FOLDER_ENV` attribute still says it names the throttle's folder "in place of git's". It should say "in place of the machine folder". |
| `.claude/scripts/bootstrap_harness/throttle/api_throttle.py`, `tests/harness/throttle/test_api_throttle.py` | No test covers the `_publish` OSError path (settings folder not writable: WARNING logged, the repository's own settings used, the agent still starts). Add one with a read-only `settings/` folder. |
| `docs/harness/rules/tkt-35.md`, `tests/harness/throttle/test_throttle_state_file.py` | The Check paragraph of `tkt-35.md` has one unwrapped line of more than 300 characters: wrap it like the rest of the page. In `test_throttle_state_file.py`, the parametrized `value` is annotated `str` but receives `None`: annotate it `Optional[str]`. |
