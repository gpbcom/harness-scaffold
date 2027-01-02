# 🎫 T3.20: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-11 20:45 | Plan written: 8 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:09 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-11 23:04 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-11 23:04 | Wave 1: 4 of 4 tasks done | workers | ✅ |
| 2026-12-11 23:04 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-11 23:04 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-11 23:04 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-11 23:04 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 23:04 | Verify 1 | verifier | ✅ passed |
| 2026-12-11 23:04 | Review 1 (full) | reviewer | ✅ 0 blocking, 5 follow-ups |
| 2026-12-11 23:04 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-11 23:22 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-11 23:22 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `.claude/workflows/ticket-run.js`, `tests/harness/wiring/settings/test_workflow_settings.py` | The new `settings` gate step (ticket-run.js:902) runs `cat .claude/harness.json`, so the haiku runner has to copy back about 105 lines of pretty-printed JSON. The step has no `when` guard, so if the runner drops its marks the gate is retried and then stops the run. If the runner drops body lines, the run quietly falls back to the default values. Print the settings as one compact line instead (for example `python3 -c 'import json;print(json.dumps(json.load(open(".claude/harness.json",encoding="utf-8"))))'`), and add a test that the gate command prints them on one line. Owner: K06. |
| `.claude/workflows/ticket-run.js`, `tests/harness/wiring/settings/test_workflow_settings.py` | `settingsOf` (ticket-run.js:61-64) sets only a lower bound for each value. A `max_parallel` above 8 in harness.json would break TKT-4, and nothing caps `outline_parts` or `max_fix_rounds`. Add upper bounds (max_parallel at most 8) that fall back to the default when exceeded, plus a test with max_parallel 20. Owner: K06. |
| `docs/harness/rules/tkt-7.md` | The new bullet says every step's log line exists 'so `PROGRESS.md` shows which setting each call ran on'. The `Step ...` lines go only to the workflow run's log. PROGRESS.md still gets the model from the transcripts, as before, and never shows the reasoning level. Say that the record is in the run's log (its journal). Also wrap the Check paragraph line that now runs past 120 characters. Owner: K07. |
| `.claude/workflows/ticket-run.js` | Step recording depends on the real Workflow tool letting the script reassign `agent` (K06). The node simulator passes it as a parameter, so it works there. In sloppy-mode code a failed assignment would fail silently and record nothing, with no log line either. After the first real run, check that `Step ...` lines appear. If they do not, switch to an explicit `agentStep(...)` wrapper. Owner: K06. |
| `tests/harness/wiring/steps/test_step_records.py` | The test SETTINGS put the explainer on `light`/`low`, but the real harness.json puts it on `mid`/`medium` (sonnet, as before). No assertion reads it, but matching the real tiers would stop a reader from thinking the explainer moved to haiku. Owner: K04. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.20` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-11 20:16:48 |
| 🕒 Last activity | 2026-12-11 23:23:46 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h06m57s** |
| 🤖 Time with agents working (sum of runs) | 52m26s |
| ⏸️ Time between runs (approvals, fixes) | 2h14m31s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **9.64M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 31k · 59k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 57k | 942k | 1.42M | **2.42M** |
| 🔵 sonnet | 0k | 59k | 521k | 3.46M | **4.04M** |
| 🟣 opus | 0k | 65k | 223k | 2.89M | **3.18M** |
| **All models** | 0k | 181k | 1.69M | 7.77M | **9.64M** |

### 1. ticket-plan · 2026-12-11 20:16:48 to 20:45:50 · ⏱️ 29m02s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:16:48 | 20:22:34 | 5m45s | 2 |
| Check | 20:22:34 | 20:34:50 | 12m15s | 4 |
| Plan | 20:34:50 | 20:41:56 | 7m05s | 1 |
| Write | 20:41:56 | 20:45:50 | 3m54s | 2 |

Tokens of this run: 0k · 91k · 451k · 2.83M · **3.38M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.20 | 🟢 haiku | 20:16:48 | 20:16:54 | 0m05s | 0k | 0k | 30k | 32k | **62k** |
| ✅ ticket-writer T3.20 | 🔵 sonnet | 20:16:59 | 20:22:34 | 5m34s | 0k | 7k | 74k | 579k | **661k** |
| ✅ check TICKET.md T3.20 | 🟢 haiku | 20:22:34 | 20:22:54 | 0m20s | 0k | 0k | 30k | 32k | **63k** |
| ✅ ticket-writer fix T3.20 | 🔵 sonnet | 20:22:54 | 20:32:54 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ ticket-writer fix T3.20 | 🔵 sonnet | 20:32:54 | 20:34:45 | 1m50s | 0k | 1k | 39k | 70k | **111k** |
| ✅ check TICKET.md T3.20 | 🟢 haiku | 20:34:45 | 20:34:50 | 0m04s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T3.20 | 🟣 opus | 20:34:50 | 20:41:56 | 7m05s | 0k | 51k | 127k | 1.83M | **2.01M** |
| ✅ scribe T3.20 | 🟢 haiku | 20:41:56 | 20:43:26 | 1m29s | 0k | 28k | 87k | 219k | **335k** |
| ✅ check PLAN.md T3.20 | 🟢 haiku | 20:43:27 | 20:45:50 | 2m23s | 0k | 1k | 31k | 33k | **66k** |

### 2. ticket-run · 2026-12-11 22:54:17 to 23:06:28 · ⏱️ 12m10s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 22:54:17 | 22:54:39 | 0m21s | 4 |
| Waves | 22:54:39 | 22:58:00 | 3m21s | 11 |
| Verify | 22:58:01 | 23:02:34 | 4m32s | 1 |
| Review | 23:02:35 | 23:04:49 | 2m14s | 1 |
| Finish | 23:04:49 | 23:06:28 | 1m38s | 5 |

Tokens of this run: 0k · 80k · 917k · 4.62M · **5.61M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.20 | 🟢 haiku | 22:54:17 | 22:54:33 | 0m15s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 1/3 T3.20 | 🟢 haiku | 22:54:33 | 22:54:38 | 0m04s | 0k | 0k | 31k | 33k | **64k** |
| ✅ outline 2/3 T3.20 | 🟢 haiku | 22:54:33 | 22:54:39 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 3/3 T3.20 | 🟢 haiku | 22:54:33 | 22:54:38 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K01 test-writer | 🔵 sonnet | 22:54:39 | 22:55:56 | 1m17s | 0k | 6k | 42k | 346k | **396k** |
| ✅ K02 test-writer | 🔵 sonnet | 22:54:39 | 22:55:43 | 1m03s | 0k | 4k | 39k | 288k | **332k** |
| ✅ K03 test-writer | 🔵 sonnet | 22:54:39 | 22:55:41 | 1m01s | 0k | 6k | 47k | 372k | **426k** |
| ✅ K04 test-writer | 🔵 sonnet | 22:54:40 | 22:56:06 | 1m26s | 0k | 6k | 45k | 409k | **461k** |
| ✅ integrate Waves | 🟢 haiku | 22:56:07 | 22:56:13 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K05 implementer | 🔵 sonnet | 22:56:14 | 22:57:05 | 0m51s | 0k | 3k | 38k | 329k | **371k** |
| ✅ K06 implementer | 🔵 sonnet | 22:56:14 | 22:57:28 | 1m13s | 0k | 7k | 59k | 406k | **473k** |
| ✅ K08 implementer | 🔵 sonnet | 22:56:14 | 22:56:33 | 0m18s | 0k | 1k | 34k | 228k | **264k** |
| ✅ integrate Waves | 🟢 haiku | 22:57:28 | 22:57:34 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K07 doc-writer | 🟢 haiku | 22:57:34 | 22:57:55 | 0m20s | 0k | 2k | 45k | 156k | **204k** |
| ✅ integrate Waves | 🟢 haiku | 22:57:55 | 22:58:00 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ verifier round 1 | 🟢 haiku | 22:58:01 | 23:02:34 | 4m32s | 0k | 0k | 31k | 73k | **105k** |
| ✅ reviewer round 1 | 🟣 opus | 23:02:35 | 23:04:49 | 2m14s | 0k | 14k | 96k | 1.06M | **1.17M** |
| ✅ events T3.20 | 🟢 haiku | 23:04:49 | 23:04:55 | 0m05s | 0k | 1k | 32k | 33k | **66k** |
| ✅ scribe T3.20 | 🟢 haiku | 23:04:55 | 23:05:19 | 0m24s | 0k | 5k | 52k | 228k | **285k** |
| ✅ explainer T3.20 | 🔵 sonnet | 23:04:55 | 23:06:18 | 1m23s | 0k | 12k | 68k | 385k | **467k** |
| ✅ docs check T3.20 1 | 🟢 haiku | 23:06:18 | 23:06:23 | 0m04s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T3.20 | 🟢 haiku | 23:06:23 | 23:06:28 | 0m04s | 0k | 0k | 31k | 33k | **64k** |

### 3. ticket-run · 2026-12-11 23:12:32 to 23:23:46 · ⏱️ 11m13s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 23:12:32 | 23:13:38 | 1m06s | 4 |
| Waves | | | not run | 0 |
| Verify | 23:13:39 | 23:22:31 | 8m52s | 2 |
| Review | | | not run | 0 |
| Finish | 23:22:31 | 23:23:46 | 1m14s | 3 |

Tokens of this run: 0k · 9k · 319k · 316k · **645k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.20 | 🟢 haiku | 23:12:32 | 23:12:52 | 0m19s | 0k | 3k | 34k | 34k | **72k** |
| ✅ outline 1/3 T3.20 | 🟢 haiku | 23:12:52 | 23:13:36 | 0m43s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 2/3 T3.20 | 🟢 haiku | 23:12:52 | 23:13:38 | 0m46s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T3.20 | 🟢 haiku | 23:12:52 | 23:13:33 | 0m41s | 0k | 1k | 31k | 33k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 23:13:39 | 23:22:23 | 8m43s | 0k | 0k | 63k | 42k | **106k** |
| ✅ verdict page 0 | 🟢 haiku | 23:22:23 | 23:22:31 | 0m07s | 0k | 1k | 32k | 33k | **67k** |
| ✅ events T3.20 | 🟢 haiku | 23:22:31 | 23:22:36 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T3.20 1 | 🟢 haiku | 23:22:36 | 23:22:40 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ integrator finish T3.20 | 🔵 sonnet | 23:22:41 | 23:23:46 | 1m05s | 0k | 0k | 31k | 39k | **71k** |
<!-- /timings -->
