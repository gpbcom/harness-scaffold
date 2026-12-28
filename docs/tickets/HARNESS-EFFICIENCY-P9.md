<div align="center">

# 🎛️ Harness efficiency: P9 Distribution, documentation and 1.0

**How well the ticket harness delivered phase P9, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P9-475569) ![Tickets](https://img.shields.io/badge/tickets-15%2F15%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-253.54M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 15 tickets of P9 are merged, at 16.90M tokens and 2h13m57s of agent time per ticket (P8 25.70M and 4h36m55s),
> with no environment stop (P8 3) and 1.9 test-writer fixes per ticket (P8 5.6). But Verify grew to 45 % of the agent
> time (P8 36 %), the whole suite reached 1057.11s, the runs after the push approval re-ran it for 4h08m14s, a stop
> closed by #462 ([L-153](LESSONS.md#l-153)) was met again in T9.05, 6 of the 15 pull requests waited for a person to
> merge them because they change `.github/workflows/`, and the coordinator spent 3359.86M tokens and 156h43m06s over the
> window (P8 2175.62M), 13 times P9's ticket tokens, though its share of P9 alone is **not known**. Of the 101 lessons dated in the window, 98 are closed, 2 still 🔴 open and 1 🟡 worked around.
> Written on 2026-12-28 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P9` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). P9 is compared with the previous phase,
> [P8's report](HARNESS-EFFICIENCY-P8.md), lever by lever.

## 📑 Table of contents

- [📊 Phase at a glance](#-phase-at-a-glance)
- [⏱️ Where the time went](#️-where-the-time-went)
- [🪙 Where the tokens went](#-where-the-tokens-went)
- [🔁 Rework](#-rework)
- [🧱 Harness gaps met during the phase](#-harness-gaps-met-during-the-phase)
- [👤 The person's load](#-the-persons-load)
- [🎛️ Levers to improve the harness](#️-levers-to-improve-the-harness)
- [📎 Data sources](#-data-sources)

Legend: 🟢 good · 🟡 to watch · 🔴 to fix | models 🟣 opus 🔵 sonnet 🟢 haiku 🟠 fable | ⏱️ time · 🪙 tokens ·
🔁 rework · ❌ failure · 🧱 harness gap · 🔜 follow-up · 👤 the person.

## 📊 Phase at a glance

P9 has 15 tickets: the binaries (T9.01), the PyPI package (T9.02), the Homebrew tap (T9.03), winget and Scoop (T9.04),
the install scripts (T9.05), checksums and signing (T9.06), one release pipeline (T9.07), the user manual (T9.08), the
technical documentation and guides (T9.09), the documentation site (T9.10), the README with the owner's logo (T9.11),
release 1.0 (T9.12), the AI coding tools' marketplaces (T9.13), opt-in telemetry (T9.14) and the head-to-head against
BMAD and OpenSpec (T9.15). The harness ran all 15. Its window starts at the same second as P8's (T9.14's plan run,
2026-12-17 20:23:47) and holds the tickets of P3 to P8 run by the same harness: 94 ticket IDs open the subject of a
commit of `origin/develop` dated in the window (`git log`), 15 of them P9's. The figures below are P9's only.

| Measure | P9 | P8 | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 15 · 15 | 7 · 7 | 🟢 the phase is done |
| First ticket started | 2026-12-17 20:23:47 | 2026-12-17 20:23:47 | 🟢 |
| Last ticket merged | 2026-12-28 18:57:24 | 2026-12-23 16:26:22 | 🟢 T9.12, release 1.0 (#554) |
| ⏱️ Wall time (first start to last merge) | 262h33m37s | 140h02m35s | 🟡 the phase ran beside six others, and its chain of 5 tickets waited between them (below) |
| Most tickets in flight at once (start to merge) | 3 | 3 | 🟡 |
| Most workflow runs at once (plan or run) | 3 | 3 | 🟡 T9.01, T9.02 and T9.09 planned together at 17:58:11 on 2026-12-19; T9.03, T9.04 and T9.06 at 12:18:13 on 2026-12-22; T9.08, T9.10 and T9.11 from 11:07 on 2026-12-28 |
| Most ticket-run workflows at once | 3 | 2 | 🟢 T9.03, T9.04 and T9.06 from 12:59:20 on 2026-12-22 |
| ⏱️ Wall time with at least one run working | 25h24m32s | 28h17m37s | 🔴 10 % of the wall time (25h24m32s of 262h33m37s), P8 20 % |
| ⏱️ Sum of overall ticket times | 114h09m27s | 166h26m38s | 🟡 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 33h29m22s | 32h18m25s | 🟢 2h13m57s per ticket (33h29m22s over 15), P8 4h36m55s; but Verify is 15h13m56s of it (below) |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 80h40m03s | 134h08m09s | 🟡 2.4 times the agent time (80h40m03s against 33h29m22s), P8 4.2. T9.02 holds 37h03m08s of it, T9.14 20h29m29s, T9.15 10h25m07s |
| 🔁 Workflow runs | 58 (16 ticket-plan, 42 ticket-run) | 31 (7, 24) | 🟡 T9.15 was planned twice |
| 🔁 Runs per ticket | 3.9 | 4.4 | 🟡 T9.15 alone made 7 runs, T9.05 5 |
| 🪙 Tokens | 253.54M | 179.87M | 🟢 16.90M per ticket (253.54M over 15), P8 25.70M |
| Critical path by agent time | T9.01 → T9.04 → T9.07 → T9.10 → T9.12 = 9h05m07s | 23h36m00s | 🟢 36 % of the busy wall time (9h05m07s of 25h24m32s), P8 83 % |

```mermaid
pie showData title 🪙 Tokens by model, P9 (millions)
    "🟢 haiku (documents, fixed commands)" : 99.30
    "🔵 sonnet (workers)" : 93.12
    "🟣 opus (planner, reviewer)" : 61.11
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P8 | Verdict |
| --- | --- | --- | --- |
| ticket-run · Verify | 15h13m56s | 11h46m03s | 🔴 45 % of the agent time (15h13m56s of 33h29m22s), P8 36 %: 65 verifier steps of 15m27s on average (16h44m04s over 65), P8 18m28s (LV-P9-01) |
| ticket-run · Waves | 7h21m47s | 10h30m21s | 🟢 22 % of the agent time; T9.15 run 4 alone 1h29m41s, T9.14 run 2 1h14m09s |
| ticket-run · Review | 4h17m09s | 3h50m09s | 🟡 13 %; T9.11 run 2 42m44s (three review rounds), T9.02 run 2 30m40s |
| ticket-plan · Plan | 2h42m48s | 1h39m53s | 🟢 8 %; T9.15's two plan runs 40m53s (24m42s and 16m11s) |
| ticket-run · Gate | 1h35m19s | 48m35s | 🟡 T9.01 run 4 alone 25m31s, its gate step 25m13s ([L-130](LESSONS.md#l-130), closed by #409 at 20:36 the same day) |
| ticket-run · Finish | 50m49s | 2h12m45s | 🟢 T9.08 run 3 11m03s the longest |
| ticket-plan · Ticket | 38m18s | 19m02s | 🟢 2m33s per ticket (38m18s over 15) |
| ticket-plan · Write | 36m21s | 45m05s | 🟢 T9.01 13m52s, the others 0m16s to 7m15s |
| ticket-plan · Check | 10m02s | 25m22s | 🟢 |

The run workflows add up to 29h19m00s (Verify + Waves + Review + Gate + Finish) and the plan workflows to 4h07m29s
(Plan + Ticket + Write + Check). The nine phases sum to 33h26m29s, 2m53s under the collector's agent time; why is
**not known**.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P9 (seconds)
    "ticket-run · Verify" : 54836
    "ticket-run · Waves" : 26507
    "ticket-run · Review" : 15429
    "ticket-plan · Plan" : 9768
    "ticket-run · Gate" : 5719
    "ticket-run · Finish" : 3049
    "ticket-plan · Ticket" : 2298
    "ticket-plan · Write" : 2181
    "ticket-plan · Check" : 602
```

**By agent kind** (the collector's agent-kind table): 🟢 verifier 16h44m04s, 🔵 test-writer 8h43m00s, 🔵 implementer
4h00m27s, 🟣 planner 2h51m41s, 🟢 doc-writer 1h59m45s, 🟢 runner 1h46m59s, 🟢 integrate 1h28m34s, 🟣 reviewer 54m02s,
🟢 outline 49m58s, 🔵 explainer 24m04s, 🟢 scribe 19m54s, 🔵 ticket-writer 17m56s, 🟢 `plan.py` 14m51s, 🟢 verdict
12m56s, 🟢 claim 11m56s, 🟢 events 7m08s, 🔵 integrator 2m30s, 🟢 adopt 2m25s, 🟢 blocker 1m19s, 🟢 timings 1m15s,
🟢 `DOC-PLAN.md` 0m38s, 🟢 READMEs 0m26s.

- 🔴 **The verifier is the largest kind by time, and among the cheapest by tokens** (5.25M, 9k output): it waits on
  `checks.py`. The whole suite of each ticket's `tests-evidences/pytest.txt` took 479.20s with 19,358 tests in
  [T9.14](T9.14/tests-evidences/pytest.txt) (2026-12-18), 580.31s to 679.02s in T9.01, T9.02 and T9.09 (2026-12-19),
  726.56s to 766.49s in T9.03 to T9.06 (2026-12-22), 873.01s in [T9.07](T9.07/tests-evidences/pytest.txt), 1012.69s in
  [T9.15](T9.15/tests-evidences/pytest.txt) and 1032.07s to 1057.11s with 43,813 to 44,411 tests in T9.08, T9.10, T9.11
  and [T9.12](T9.12/tests-evidences/pytest.txt) (2026-12-28). P8's report noted the suite at 1014.11s and #481's
  remark that a growth past 1200 s needs the suite split ([L-163](LESSONS.md#l-163)); no merge of the window's table
  names a split (LV-P9-01).
- 🔴 **The push runs re-verify.** The runs after the person's push approval spent 4h08m14s in Verify (T9.05 runs 4 and
  5 58m41s, T9.07 run 4 38m15s, T9.06 run 3 26m51s, T9.02 run 3 23m00s, T9.10 run 3 22m50s, T9.04 run 4 21m57s, T9.11
  run 3 18m35s, T9.03 run 3 14m06s, T9.09 run 4 13m30s, T9.14 run 4 8m35s; each `PROGRESS.md`'s Verify rows), 27 % of
  Verify (P8 3h52m05s). Five push runs reused the verdict in 0m14s to 0m40s (T9.01, T9.08, T9.12, T9.13, T9.15, each
  with its `tests-evidences/reused-verdict.txt`); the ten others ran the suite again.
- 🟡 **Outlines in runs with no wave.** 53 of the 102 outline steps ran in runs whose Waves did not run (three per run
  in 16 runs, one in 5; each `PROGRESS.md`), at least 3.50M (53 × 66k, the kind's smallest step) (LV-P9-10).
- 🟢 **integrate: 106 steps, 1h28m34s**, 0m50s a step (P8 79 steps, 1m52s a step).

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P9 ticket is size M,
estimated at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T9.15](T9.15/PROGRESS.md) The head-to-head against BMAD and OpenSpec | 4h24m17s | 7.7 | 14h49m24s | 10h25m07s | 7 | 🔴 run 2 cut by hand after 10m05s of Waves and planned again (19 tasks in 7 waves to 21 in 9, no event says why); run 4 2h45m40s ending in a review stop; two push runs ([L-172](LESSONS.md#l-172)) |
| [T9.05](T9.05/PROGRESS.md) Install scripts | 3h29m29s | 6.1 | 3h54m55s | 25m26s | 5 | 🔴 6 of 8 verify rounds failed; runs 2 and 4 stopped on the plan view ([L-153](LESSONS.md#l-153)), run 4 after #462 (LV-P9-03) |
| [T9.14](T9.14/PROGRESS.md) Telemetry, opt-in and off by default | 2h57m13s | 5.2 | 23h26m42s | 20h29m29s | 4 | 🟡 run 2 stopped in wave 6 after 1h14m09s, K17 not done ([L-118](LESSONS.md#l-118), closed by #387); 3 blocked rounds (5 files); plan wait 12h24m00s |
| [T9.07](T9.07/PROGRESS.md) One release pipeline for every channel | 2h54m49s | 5.1 | 3h24m47s | 29m58s | 4 | 🔴 run 2 stopped after 51m39s of Verify on `HARNESS-EFFICIENCY-P8.md is missing`, a document no task owns (LV-P9-09) |
| [T9.08](T9.08/PROGRESS.md) User manual | 2h29m35s | 4.4 | 2h38m04s | 8m29s | 4 | 🟡 a check stop on the one-class-per-entity rule in `tests/layout/documentation/manual/transcript/`, then a plan change of 8 tasks; 36.77M tokens, 21.88M of them doc-writers' |
| [T9.02](T9.02/PROGRESS.md) PyPI package | 2h29m03s | 4.4 | 39h32m11s | 37h03m08s | 3 | 🟡 code review wait 35h16m00s |
| [T9.09](T9.09/PROGRESS.md) Technical documentation and guides | 2h10m26s | 3.8 | 2h52m57s | 42m31s | 4 | 🟡 a check stop on `ruff check tests/contract/guide/test_adapter.py` after its review |
| [T9.11](T9.11/PROGRESS.md) README with the owner's logo | 2h07m43s | 3.7 | 2h55m08s | 47m25s | 3 | 🟡 4 blocking findings over three review rounds |
| [T9.01](T9.01/PROGRESS.md) Binaries for every platform | 2h00m46s | 3.5 | 2h31m26s | 30m39s | 4 | 🟡 a check stop on a failure that names no file; push run's gate 25m13s ([L-130](LESSONS.md#l-130)) |
| [T9.10](T9.10/PROGRESS.md) Documentation site published at each release | 1h44m29s | 3.1 | 2h59m14s | 1h14m44s | 3 | 🟡 10 files of `docs/technical/` no task owned, given to K06 ([L-196](LESSONS.md#l-196) held its start) |
| [T9.04](T9.04/PROGRESS.md) winget and Scoop | 1h43m34s | 3.0 | 2h42m01s | 58m27s | 4 | 🟡 run 2 stopped in wave 1, a folder the folder-names rule refuses ([L-150](LESSONS.md#l-150)); a plan change |
| [T9.06](T9.06/PROGRESS.md) Checksums and signing | 1h38m53s | 2.9 | 2h27m10s | 48m17s | 3 | 🟢 |
| [T9.13](T9.13/PROGRESS.md) A plugin in the AI coding tools' marketplaces | 1h19m14s | 2.3 | 6h44m44s | 5h25m30s | 4 | 🟡 run 2 stopped by hand ([L-191](LESSONS.md#l-191), [L-184](LESSONS.md#l-184)); a plan change to Pydantic models |
| [T9.03](T9.03/PROGRESS.md) Homebrew tap | 1h18m22s | 2.3 | 2h14m23s | 56m01s | 3 | 🟢 no verify round failed |
| [T9.12](T9.12/PROGRESS.md) Release 1.0 | 41m29s | 1.2 | 56m21s | 14m52s | 3 | 🟢 no verify round failed, no blocking finding |

- **Estimates against measures:** 15 × 34m12s = 8h33m00s estimated against 33h29m22s measured, 3.9 times more (P8
  8.1). The graph's estimates are still the copied ones (LV-P8-12 not done, LV-P9-12).
- **Critical path against wall time:** 9h05m07s of agent time against 25h24m32s with a run working and 262h33m37s of
  wall time. The path's tickets waited for each other: T9.07 merged at 22:26 on 2026-12-23 (#500) and T9.10's plan run
  began at 11:07:52 on 2026-12-28; no event says why (open point, LV-P9-13).

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P8) | Cache hit (P8) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🟢 haiku | documents, fixed commands | 1.67M | 26.55M | 71.05M | 99.30M | 39 % (25 %) | 73 % (65 %) | 🟡 the cheapest tier is now the largest: doc-writer 55.04M; it writes the most cache of any model (26.55M) |
| 🔵 sonnet | workers | 1.76M | 14.54M | 76.81M | 93.12M | 37 % (53 %) | 84 % (86 %) | 🟢 test-writer 41.14M over 120 steps, implementer 32.43M over 79 |
| 🟣 opus | planner, reviewer | 1.57M | 5.00M | 54.50M | 61.11M | 24 % (22 %) | 92 % (92 %) | 🟢 planner 1.66M a step (29.96M over 18, P8 1.76M), reviewer 1.11M (31.13M over 28, P8 1.27M) |

Input tokens are 0k for every model (rounded). Cost in money is **not known**: the repository holds no price list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| doc-writer | 🟢 haiku | 69 | 5 | 16 | 55.04M | 22 % | 91 % | 116k |
| test-writer | 🔵 sonnet | 120 | 8 | 29 | 41.14M | 16 % | 84 % | 114k |
| implementer | 🔵 sonnet | 79 | 10 | 10 | 32.43M | 13 % | 86 % | 115k |
| reviewer | 🟣 opus | 28 | 0 | 0 | 31.13M | 12 % | 92 % | 120k |
| planner | 🟣 opus | 18 | 0 | 2 | 29.96M | 12 % | 91 % | 291k |
| explainer | 🔵 sonnet | 17 | 0 | 0 | 9.43M | 4 % | 82 % | 72k |
| runner | 🟢 haiku | 127 | 0 | 0 | 8.94M | 4 % | 51 % | 65k |
| ticket-writer | 🔵 sonnet | 18 | 0 | 2 | 8.02M | 3 % | 84 % | 127k |
| integrate | 🟢 haiku | 106 | 0 | 0 | 7.10M | 3 % | 49 % | 65k |
| outline | 🟢 haiku | 102 | 0 | 0 | 6.96M | 3 % | 52 % | 66k |
| verifier | 🟢 haiku | 65 | 0 | 0 | 5.25M | 2 % | 24 % | 69k |
| verdict | 🟢 haiku | 65 | 0 | 0 | 4.62M | 2 % | 51 % | 67k |
| scribe | 🟢 haiku | 18 | 0 | 0 | 3.62M | 1 % | 74 % | 129k |
| events | 🟢 haiku | 40 | 0 | 0 | 2.77M | 1 % | 51 % | 66k |
| integrator | 🔵 sonnet | 19 | 0 | 0 | 1.98M | 1 % | 63 % | 34k |
| `plan.py` | 🟢 haiku | 19 | 0 | 2 | 1.22M | 0 % | 56 % | 66k |
| claim | 🟢 haiku | 16 | 0 | 0 | 1.08M | 0 % | 52 % | 65k |
| timings | 🟢 haiku | 16 | 0 | 0 | 1.06M | 0 % | 52 % | 65k |
| `DOC-PLAN.md` | 🟢 haiku | 5 | 0 | 0 | 605k | 0 % | 68 % | 110k |
| adopt | 🟢 haiku | 6 | 0 | 0 | 408k | 0 % | 52 % | 67k |
| READMEs | 🟢 haiku | 3 | 0 | 3 | 207k | 0 % | 51 % | 69k |
| blocker | 🟢 haiku | 2 | 0 | 0 | 133k | 0 % | 52 % | 66k |

- 🟡 **The doc-writers** made 69 steps for 55.04M, 798k a step (P8 20 steps, 17.23M). Their rows in each
  `PROGRESS.md` put 21.88M of it in [T9.08](T9.08/PROGRESS.md) (19 steps, the user manual) and 9.71M in
  [T9.09](T9.09/PROGRESS.md) (10 steps, the technical documentation): a documentation phase, but each step still
  starts at 116k at the smallest (LV-P9-11).
- 🟢 **The test-writers** made 29 fix steps over 15 tickets, 1.9 a ticket (P8 39 over 7, 5.6), and the implementers
  failed 10 of 79 steps (13 %, P8 20 %). #537 (tests use only the pinned interface, [L-184](LESSONS.md#l-184)) and
  #538 (adopt refuses source files for test-writers) merged on 2026-12-25; [L-90](LESSONS.md#l-90),
  [L-91](LESSONS.md#l-91) and [L-94](LESSONS.md#l-94) are still open (LV-P9-05).
- 🟡 **Fixed commands:** the six haiku kinds that only run a command (outline, runner, integrate, events, timings, adopt)
  made 397 of the 958 steps (41 %) and spent 27.24M (6.96M + 8.94M + 7.10M + 2.77M + 1.06M + 408k), 11 % of 253.54M
  (P8 258 of 643 steps, 17.71M, 10 %) (LV-P9-10).
- 🟡 Three "kinds" are not agent kinds: `DOC-PLAN.md` (a file name), READMEs and blocker (LV-P9-19).

**By ticket:** T9.15 43.84M, T9.08 36.77M, T9.14 24.45M, T9.09 20.33M, T9.11 14.84M, T9.05 14.51M, T9.02 14.23M, T9.07
14.22M, T9.10 13.75M, T9.13 12.88M, T9.04 10.24M, T9.01 9.53M, T9.06 8.51M, T9.12 8.25M, T9.03 7.19M. 🟢 No ticket holds
more than 18 % of the phase (43.84M of 253.54M, 17 %).

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,323 bytes), `AGENT.md` (46,400 bytes) and
`.claude/rules/tickets.md` (12,269 bytes): 62,992 bytes in all (P8 62,995), 74 % of it `AGENT.md`. A step's first call
costs 30k tokens at the smallest, 32k at the median of the tickets' medians and 75k at the largest, over 15 tickets
(P8: 30k, 33k, 88k over 7). #509 keeps `AGENT.md` within the always-loaded budget (LV-P9-21).

**The coordinator** (`docs/tickets/HARNESS-WORK-P9.md`, written by step 1 of the skill): from 2026-12-17 20:23:47 to
2026-12-28 19:10:05, 2 main sessions and 121 helper agents, 156h43m06s active and 3359.86M tokens (P8: 2 sessions, 73
agents, 104h03m36s, 2175.62M).

| Work | ⏱️ Active time | 🪙 Tokens | Of which cache read | Share of P9's ticket tokens (collector) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 🧰 harness and fix branches | 1h12m48s | 29.99M | 29.02M | 12 % | 🟡 the same two figures as P8's row; why is **not known** |
| 🎫 `feature/tickets` | 139h30m44s | 3033.93M | 2912.90M | 1197 % | 🔴 96 % cache read (2912.90M of 3033.93M); 90 % of the coordinator's tokens (3033.93M of 3359.86M) |
| ⚪ other branches | 15h59m34s | 295.95M | 281.66M | 117 % | 🟡 almost every row is a `worktree-wf_*` branch, as in P8 |

- 🔴 **These figures are the window's, not P9's.** The window holds P8's whole window (both start at 2026-12-17
  20:23:47) and 94 ticket IDs of P3 to P9 (`git log`), 15 of them P9's, so the collector's shares, which divide by
  P9's 253.54M alone, overstate P9's part: the coordinator is 13 times P9's ticket tokens (3359.86M against 253.54M,
  P8 12 times). P9's own share of the coordinator is **not known** (LV-P9-02).
- 🟡 **What came after P8's window:** 1184.24M (3359.86M minus 2175.62M) and 52h39m30s (156h43m06s minus 104h03m36s),
  if both files read the same transcripts the same way; whether they did is **not known**.

## 🔁 Rework

| Measure | P9 | P8 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 19 / 53 | 19 / 36 | 🟢 36 % failed (P8 53 %): T9.05 6/8; T9.01, T9.02, T9.07, T9.15 2 each; T9.08, T9.09, T9.10, T9.13, T9.14 1 each. All converged |
| ❌ Check stops · environment stops | 5 · 0 | 3 · 3 | 🟡 T9.05 2 (plan view), T9.01 (a failure naming no file), T9.08 (one-class-per-entity), T9.09 (ruff); 🟢 no environment stop |
| 🔁 Blocked rounds (files sent back, TKT-19) | 9 (11 files) | 13 (26) | 🟢 T9.14 3 (5), T9.15 3 (3); T9.01, T9.02, T9.11 1 each. 8 of the 11 files are under `tests/` |
| ❌ Wave stops | 2 | 0 | 🟡 T9.14 wave 6 ([L-118](LESSONS.md#l-118)), T9.04 wave 1 ([L-150](LESSONS.md#l-150)) |
| 🔁 Retries | 14 | 21 | 🟢 T9.04, T9.05, T9.14, T9.15 2 each |
| ❌ Failed steps | 23 of 958 | 22 of 643 | 🟢 implementer 10, test-writer 8, doc-writer 5 |
| 🔁 Fix steps | 64 | 72 | 🟢 test-writer 29, doc-writer 16, implementer 10, READMEs 3, planner 2, ticket-writer 2, `plan.py` 2 |
| Review rounds full / confirm | 15 / 13 | 7 / 6 | 🟢 one full review per ticket; T9.15 4 confirm rounds |
| Blocking findings | 18 | 10 | 🟢 1.2 per ticket (18 over 15, P8 1.4). T9.11 and T9.15 4 each, T9.08 3, T9.04 2 |
| ❌ Review stops | 1 | 0 | 🟡 T9.15: `src/hscaffold/conf/README.md`, owned by K21, "not fixed after round 3"; the person's event says its fix waits for T7.10 to release the file |
| 🔁 Plan changes | 3 | 1 | 🟡 T9.04 13:26 on 2026-12-22, T9.13 23:52 on 2026-12-24, T9.08 12:55 on 2026-12-28 |
| 🔜 Follow-ups (harness) | 91 (0) | 34 (0) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 41 | 25 | 🟡 T9.07 11, T9.13 9 |
| Evidence files | 187 | 86 | 🟢 |
| ❌ Pull requests with a failing check run | 4 of 15 (#410, #413, #456, #463) | 1 of 7 | 🟡 #463 (T9.05 shared with T8.05 and T5.09) 6 commits, 4 failing and 11 cancelled check runs; #456 (T9.03) Homebrew on macOS and Ubuntu; #410 (T9.01) the binaries on macOS and Windows; #413 (T9.09) Python 3.11 |

**What the events say:**

- **The plan view stopped T9.05 twice, the second time after its fix.** Runs 2 (17:22 on 2026-12-22) and 4 (18:58)
  stopped on "the readable view is out of date", each after three failed verify rounds. [L-153](LESSONS.md#l-153) names
  T9.05 and was closed by #462 at 17:37, before run 4 began (18:13:19). P8's report met the same in T8.06 after #462
  (LV-P8-13). Why the closed fix did not hold is **not known** (open point, LV-P9-03).
- **A harness document stopped a ticket.** T9.07's run 2 stopped at 16:39 on 2026-12-23 after 51m39s of Verify: the
  harness test `test_efficiency_reports.py` failed with "docs/tickets/HARNESS-EFFICIENCY-P8.md is missing" (P8's last
  ticket merged at 16:26), and the run asked for a plan change. #498 merged that report at 16:58; run 3 passed. No
  lesson names it (open point, LV-P9-09).
- **Files no task owned.** T9.10's K06 was given 10 files of `docs/technical/` at 12:03 on 2026-12-28 and retried
  once for each at 13:01; T9.04's K01 `tests/packaging/winget/helpers.py`; T9.14's K16
  `tests/core/credential/leak/test_token_leaks.py`; T9.15's K20 `mkdocs.yml`, first under its worker worktree path
  ([L-170](LESSONS.md#l-170), closed by #511), corrected by the person at 12:08 on 2026-12-24 (LV-P9-06, LV-P9-07).
- **Runs cut by hand.** T9.13's run 2 ([L-191](LESSONS.md#l-191) names its run `wf_d56107f8-580`); [L-184](LESSONS.md#l-184), a
  test-writer's import of an interface the plan did not state, names T9.13 too, and a plan change followed at 23:52.
  T9.15's run 2 after 10m05s of Waves, then a second plan run. T9.15's reason is **not known** (open point).
- **T9.15's finish ran twice.** Push runs 6 (13:19) and 7 (13:23) on 2026-12-24: [L-172](LESSONS.md#l-172) names
  T9.15's `finish`, which handed git a worker worktree path; closed by #515 at 14:02.

## 🧱 Harness gaps met during the phase

**Merges during the phase's window** (the collector's table): 97 merges, 91 harness, 5 fixes (#360, #399, #432, #526,
#546) and 1 carried by a ticket merge (#553, the macOS packaging legs on the Intel runner); 901 files and 29,296 lines
(#553 left out). None came after the phase, before this report. The collector lists **no ticket waiting** for any of
them. The largest: #442 (71 files, 2,576 lines, [L-144](LESSONS.md#l-144)), #537 (21 files, 812 lines), and the
efficiency reports #503 (752), #530 (694), #528 (690). #360 (Windows CI) took 13h03m00s from first commit to merge,
the longest; then five harness merges of 2026-12-25, #540 3h38m00s, #539 3h18m00s, #538 2h58m00s, #537 2h37m00s and
#536 2h15m00s: their open-to-merge times put their opening between 14:33 and 14:38, and they merged one by one from
16:48 to 18:15, about 20 minutes apart. Why they merged one at a time is **not known** (open point, LV-P9-24).

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list`, 2026-12-17 to 2026-12-28):

| Lesson | Problem | Status | Closed by (merge of the window) or lever |
| --- | --- | --- | --- |
| [L-96](LESSONS.md#l-96) to [L-167](LESSONS.md#l-167), but L-97, L-100 and L-104 | 69 lessons of 2026-12-17 to 2026-12-23, also in P8's window; P9's among them: [L-118](LESSONS.md#l-118) (T9.14), [L-125](LESSONS.md#l-125) (telemetry, #399), [L-130](LESSONS.md#l-130) (T9.01's gate), [L-150](LESSONS.md#l-150) (T9.04), [L-153](LESSONS.md#l-153) (T9.05), [L-155](LESSONS.md#l-155) (#463) | 🟢 Closed | #361 to #489, as [P8's report](HARNESS-EFFICIENCY-P8.md) lists |
| [L-97](LESSONS.md#l-97) | The saved times of a ticket leave out its commit and its publication | 🔴 Open | LV-P9-14 |
| [L-100](LESSONS.md#l-100) | A test that takes a real adapter as its example of one not built yet breaks when it is built | 🔴 Open | LV-P9-18 |
| [L-104](LESSONS.md#l-104) | A pull request merged by hand leaves the other open pull requests behind develop | 🟡 Worked around | LV-P9-15 |
| [L-168](LESSONS.md#l-168), [L-169](LESSONS.md#l-169) | The plan check refused a plan past 99 tasks; the Python test job's 20-minute limit (#500, T9.07) | 🟢 Closed | #504, #508 |
| [L-170](LESSONS.md#l-170) to [L-172](LESSONS.md#l-172) | A blocked file adopted under its worker worktree path (T9.15), package markers for new folders, `finish` given a worker worktree path (T9.15) | 🟢 Closed | #511, #513, #515 |
| [L-173](LESSONS.md#l-173) to [L-178](LESSONS.md#l-178) | The plan outline cut by size, a document fixer's command only, deadlocked fixers merged, a verdict page's command line, a garbled outline part, `adopt` never gives the plan | 🟢 Closed | #516, #517, #518, #520, #522, #525 |
| [L-179](LESSONS.md#l-179), [L-180](LESSONS.md#l-180) | refresh replaced the person's file; a review fix's README checked late | 🟢 Closed | #535, by its subject |
| [L-181](LESSONS.md#l-181) | The group-run test failed once in a dozen runs, on two races | 🟢 Closed | #536, by its subject |
| [L-182](LESSONS.md#l-182) to [L-184](LESSONS.md#l-184) | A re-planned task counted as integrated, a wording fix ran tasks again, a test-writer invented an interface (T9.13) | 🟢 Closed | #537, by its subject |
| [L-185](LESSONS.md#l-185) to [L-187](LESSONS.md#l-187) | A blocker claim ran the whole suite, `adopt` gave a file develop had fixed, `adopt` gave a test-writer a source file | 🟢 Closed | #538, by its subject (its title cites L-179 to L-181) |
| [L-188](LESSONS.md#l-188) to [L-190](LESSONS.md#l-190) | `checks.py` did not lint `packaging/` (after T9.13), `graph --all` past its caller's limit, gantt headings | 🟢 Closed | #539 |
| [L-191](LESSONS.md#l-191), [L-192](LESSONS.md#l-192) | A run stopped by hand still read as running (T9.13), workers wrote into the coordinator's scratchpad | 🟢 Closed | #540 |
| [L-193](LESSONS.md#l-193) to [L-196](LESSONS.md#l-196) | Git's messages under any locale, a resumed run read as stopped, a blocker claim checked with its change, a root file widened the lock (T9.10, T9.11) | 🟢 Closed | #541, #542, #543, #547 |

Of the 101 lessons of the window, 98 are closed with a test, 1 worked around and 2 open (P8: 72, of them 69 closed).
The 29 dated after P8's report (L-168 to L-196) are all closed. Still 🔴 open or 🟡 worked around from earlier
windows, and ranked below: [L-48](LESSONS.md#l-48), [L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50),
[L-51](LESSONS.md#l-51), [L-54](LESSONS.md#l-54), [L-57](LESSONS.md#l-57), [L-78](LESSONS.md#l-78),
[L-79](LESSONS.md#l-79), [L-80](LESSONS.md#l-80), [L-81](LESSONS.md#l-81), [L-82](LESSONS.md#l-82),
[L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84), [L-85](LESSONS.md#l-85), [L-86](LESSONS.md#l-86),
[L-87](LESSONS.md#l-87), [L-88](LESSONS.md#l-88), [L-89](LESSONS.md#l-89), [L-90](LESSONS.md#l-90),
[L-91](LESSONS.md#l-91), [L-94](LESSONS.md#l-94) and [L-95](LESSONS.md#l-95).

Gaps met in P9 with no lesson: T9.05's plan-view stop after #462; T9.07's stop on a missing harness report; T9.15's run
cut by hand and planned again; the five harness merges of 2026-12-25 merged one at a time (open points).

**What each P8 lever changed:**

| P8 lever | Done by | Measured in P9 | Verdict |
| --- | --- | --- | --- |
| LV-P8-01 split the suite | not known (no merge of the window's table names it) | Verify 45 % of the agent time (P8 36 %); a verify step 15m27s (P8 18m28s); suite up to 1057.11s; push runs' Verify 4h08m14s | 🔴 carried as LV-P9-01 |
| LV-P8-02 a verifier's cut Bash call | not known | 0 environment stops (P8 3) | 🟢 no lever |
| LV-P8-03 the coordinator by phase | not done: `HARNESS-WORK-P9.md` is still by branch over the window | 3359.86M and 156h43m06s over a window of 94 ticket IDs; `feature/tickets` 3033.93M, 96 % cache read | 🔴 carried as LV-P9-02 |
| LV-P8-04 conventions before a test-writer's hand-off | in part: #537 (L-184), #538 (L-187) | test-writer 1.9 fixes a ticket (P8 5.6); T9.08's and T9.09's check stops on tests; L-90, L-91, L-94 open | 🟡 carried as LV-P9-05 |
| LV-P8-05 plan once prerequisites are in | in part: #537 (only a material plan change runs a task again) | 2 "Plan fixed" events, 3 plan changes, T9.15 planned twice; L-82, L-89 open | 🟡 carried as LV-P9-06 |
| LV-P8-06 record the person's code review | not done | not known for 15 of 15 | 🟡 carried as LV-P9-08 |
| LV-P8-07 README conflicts in Verify, environment verdict, follow develop | not known | no README stop in P9; L-78, L-79, L-81 open | 🟢 carried as LV-P9-23 |
| LV-P8-08 a safe `adopt` | in part: #511 (L-170), #538 (L-186, L-187), #543 (L-195) | T9.10 10 adoptions; L-85, L-88 open | 🟡 carried as LV-P9-07 |
| LV-P8-09 fixed commands in one step | in part: #516 cuts the outline by size (L-173) | 397 of 958 steps, 27.24M; 53 outline steps in runs with no wave | 🟡 carried as LV-P9-10 |
| LV-P8-10 commit and publication in the saved times | not done | L-97 open | 🟡 carried as LV-P9-14 |
| LV-P8-11 update open pull requests after a hand merge | not done | L-104 worked around; 6 pull requests merged by a person | 🟡 carried as LV-P9-15 |
| LV-P8-12 calibrate estimates | not done | 3.9 times the estimate (P8 8.1) | 🟡 carried as LV-P9-12 |
| LV-P8-13 the plan-view stop after #462, L-51 | not done | T9.05 run 4 stopped on it after #462 | 🔴 carried as LV-P9-03 |
| LV-P8-14 name why an approved ticket waits | not done | T9.14 7h42m and T9.13 4h37m from approval to first run, no event | 🟡 carried as LV-P9-13 |
| LV-P8-15 the verdict and DEBUG lines | not done | no P9 event cites L-95 | 🟢 carried as LV-P9-17 |
| LV-P8-16 a real adapter as one not built | not done | no P9 event cites L-100 | 🟢 carried as LV-P9-18 |
| LV-P8-17 (#488, #489) no second run on a live ticket | done | no two runs of one P9 ticket overlap (the run headings of each `PROGRESS.md`) | 🟢 no lever |
| LV-P8-18 collector fixes | in part: `follow` no longer a kind | `DOC-PLAN.md`, READMEs and blocker as kinds; verifier 16h44m04s above Verify's 15h13m56s | 🟢 carried as LV-P9-19 |
| LV-P8-19 `approve` names what it skips | not done | no P9 event cites L-83, L-84 | 🟢 carried as LV-P9-20 |
| LV-P8-20 the stale-path gate and `tmp_path` | not done | no P9 gate stop | 🟢 carried as LV-P9-22 |
| LV-P8-21 instruction files | in part: #509 (AGENT.md within the always-loaded budget) | 62,992 bytes; first call 30k to 75k | 🟢 carried as LV-P9-21 |
| LV-P8-22 to LV-P8-28 (L-80, L-54, L-49, L-48, L-50, L-57, L-87) | in part: #540 (L-192, workers never write in a session's folder), #549 (graphs redrawn at the end of P5) | the seven lessons still open or worked around | carried as LV-P9-25 to LV-P9-31 |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 12 plans by a group approval: T9.14 at 09:11 on 2026-12-18; T9.01, T9.02 and T9.09 at 18:40 on 2026-12-19; T9.03, T9.04 and T9.06 at 12:58 and T9.05 at 15:52 on 2026-12-22; T9.13 at 18:21 on 2026-12-24; T9.11 at 11:20, T9.08 at 11:22 and T9.12 at 17:49 on 2026-12-28. No approval event for T9.07, T9.10 and T9.15 | 🟡 |
| Plan waits | 15h31m00s over 12 tickets | 🟡 T9.14 12h24m00s (plan 20:47 on 2026-12-17, approved 09:11 the next day); the others 2m00s to 29m00s |
| Code-review waits | 43h55m00s over 15 tickets | 🔴 T9.02 35h16m00s (from 22:13 on 2026-12-19, when its run waited for the code review, to the push approval at 09:29 on 2026-12-21); the others 7m00s to 1h05m00s. No event says why (open point) |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P9-08) |
| Person actions (collector) | 5 | 🟢 the code reviews of T9.01, T9.02, T9.09 and T9.14, and T9.15's hand fix |
| Push approvals | 17 events for 15 tickets | 🟡 two each for T9.05 (after its plan-view stop) and T9.15 (after its finish, [L-172](LESSONS.md#l-172)) |
| Plan changes approved during runs | 3 | 🟡 T9.04, T9.13, T9.08 |
| Hand fixes by the coordinator or the person | 1 event | 🟡 T9.15 at 12:08 on 2026-12-24: K20's file entry corrected from the worker worktree path to `mkdocs.yml` |
| Runs cut by hand | 2 | 🟡 T9.13 run 2, T9.15 run 2 |
| Environment stops to restart | 0 | 🟢 (P8 3) |
| Pull requests left to a person (`needs-person`) | 6 of 15 (#410, #422, #457, #459, #463, #552) | 🔴 automerge's comment on each: "This pull request changes `.github/workflows/`, which GitHub lets only a person merge". Open to merge 11h46m00s in all (19m00s + 14m00s + 1h43m00s + 2h10m00s + 3h54m00s + 3h26m00s), 58 % of the 20h14m00s of the 15 (LV-P9-04) |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. Every lesson still 🔴 open or 🟡 worked around has its lever,
by ID. LV-P9-32 is already closed by merges of the window and stays so the next report can measure it. Each lever says
what to change; the person decides.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P9-01 | Split the suite before it passes 1200 s: run the touched packages' tests and the convention tests in the fix rounds and the push run, the whole suite once per run, and reuse the verdict whenever the push run's tree is the one that passed (LV-P8-01) | Verify 15h13m56s, 45 % of the agent time (P8 36 %); verifier 65 steps, 16h44m04s. Suite 479.20s (T9.14, 19,358 tests) to 1057.11s (T9.11), 44,411 tests in T9.12 (`tests-evidences/pytest.txt`). Push runs' Verify 4h08m14s; 5 of 15 reused the verdict in 0m14s to 0m40s | ⏱️ up to 4h08m14s from the push runs and part of 15h13m56s · 🪙 small (5.25M) | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`check_commands.py`](../../.claude/scripts/bootstrap_harness/checks/check_commands.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Verify, [`verifier.md`](../../.claude/agents/verifier.md), TKT-6 | 🔴 |
| LV-P9-02 | Measure the coordinator by phase and by activity: share its work by the ticket it served, tell the workflow agents' worktrees (`worktree-wf_*`) apart from its own helpers, and find what its `feature/tickets` session re-reads from cache (LV-P8-03) | `HARNESS-WORK-P9.md`: 3359.86M and 156h43m06s over the window (P8 2175.62M, 104h03m36s), 13 times P9's 253.54M; `feature/tickets` 3033.93M, 2912.90M of it cache read; "other" 295.95M, almost all `worktree-wf_*` rows; 121 helper agents (P8 73) | 📊 P9's whole cost becomes known · 🪙 part of 2912.90M of cache reads, **not known** how much | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), the `harness-efficiency` skill, TKT-10, TKT-30 | 🔴 |
| LV-P9-03 | Find why the plan-view stop of [L-153](LESSONS.md#l-153) came back after #462, give it its lesson and test, and let Verify redraw an out-of-date plan view (`checks.py --render-plan`) instead of stopping; check whether the run used the workflow copy loaded at session start ([L-51](LESSONS.md#l-51), 🟡) | T9.05 run 4 (18:13:19 to 18:58:48 on 2026-12-22) began 36 minutes after #462 merged at 17:37, failed three verify rounds and stopped on the plan view; run 2 had stopped on it at 17:22. T8.06 the same in P8 | ⏱️ T9.05 run 4 45m29s and its restart · 👤 1 restart · 🔁 2 check stops | S | [`plan_view.py`](../../.claude/scripts/bootstrap_harness/checks/trees/plan_view.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11, TKT-22 | 🔴 |
| LV-P9-04 | Make the pull requests that change `.github/workflows/` cost the person less: the progress report and the board name each one the moment its checks pass, and the person decides whether automerge gets a token GitHub lets merge them | 6 of 15 labelled `needs-person` (#410, #422, #457, #459, #463, #552), each with automerge's comment on `.github/workflows/`; open to merge 11h46m00s of 20h14m00s | ⏱️ part of 11h46m00s of wall time · 👤 6 hand merges | S | [`automerge.yml`](../../.github/workflows/automerge.yml), [`progress.py`](../../.claude/scripts/reports/progress.py), TKT-15, TKT-17 | 🟡 |
| LV-P9-05 | Run the convention rules, ruff and strict mypy on a test-writer's files before its hand-off, refuse a scanner of `tests/convention/` in a worker's files, and have `check_plan.py` judge entity-folder names with a tested "-es" plural ([L-90](LESSONS.md#l-90), [L-91](LESSONS.md#l-91), [L-94](LESSONS.md#l-94) 🔴; [L-84](LESSONS.md#l-84) 🟡; LV-P8-04) | Test-writer 29 fix steps over 15 tickets (P8 5.6 a ticket, now 1.9); 8 of the 11 files sent back are under `tests/`; T9.08's check stop on one-class-per-entity in `tests/layout/documentation/manual/transcript/`, T9.09's on `ruff check tests/contract/guide/test_adapter.py` | 🔁 2 check stops and part of 29 fixes · ⏱️ T9.08 run 3 46m41s, T9.09 run 3 38m13s | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`test-writer.md`](../../.claude/agents/test-writer.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-13, TKT-3, TKT-33 | 🟡 |
| LV-P9-06 | Plan a ticket with every file its tasks need: show the planner its siblings' interfaces and the files a document task rewrites, and plan once the prerequisites are merged ([L-82](LESSONS.md#l-82), [L-89](LESSONS.md#l-89), 🔴; LV-P8-05) | T9.10's K06 was given 10 files of `docs/technical/` no task owned; T9.15 planned twice (19 tasks to 21); 3 plan changes (T9.04, T9.13, T9.08); 2 "Plan fixed" (T9.05, T9.09) | 🔁 3 plan changes, 1 second plan run · ⏱️ part of Plan's 2h42m48s | M | [`planner.md`](../../.claude/agents/planner.md), [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-3, TKT-20 | 🟡 |
| LV-P9-07 | Finish a safe `adopt`: refuse a `blocked_by` that is not one path, drop a block another task already fixed ([L-85](LESSONS.md#l-85), [L-88](LESSONS.md#l-88), 🔴; LV-P8-08) | 13 "No task owned" files given by `adopt` (T9.10 10, T9.04, T9.14, T9.15 1 each); adopt 6 steps; T9.15's `mkdocs.yml` fixed by hand ([L-170](LESSONS.md#l-170)) | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, TKT-19 | 🟡 |
| LV-P9-08 | Record the person's code review: the run that writes `Awaiting code review` names the `progress-review` skill, the next run writes its end (LV-P8-06) | Code review time **not known** for 15 of 15; waits 43h55m00s, T9.02 35h16m00s | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress-review`](../../.claude/skills/progress-review/SKILL.md), TKT-18, TKT-10 | 🟡 |
| LV-P9-09 | Record the lesson of T9.07's stop, and send a failing harness test on a document no ticket owns (a phase's missing report) to the coordinator as a harness wait, not a plan change | T9.07 run 2 stopped at 16:39 on 2026-12-23 after 51m39s of Verify on `HARNESS-EFFICIENCY-P8.md is missing`; #498 merged it at 16:58 | ⏱️ T9.07 run 2's 51m39s of Verify · 🔁 1 stop | S | [`test_efficiency_reports.py`](../../tests/harness/efficiency/test_efficiency_reports.py), `.claude/scripts/bootstrap_harness/checks/verdicts/`, TKT-19, TKT-22, TKT-30 | 🟡 |
| LV-P9-10 | Run more fixed commands in one runner step, and skip the outline in a run whose Waves will not run (LV-P8-09) | 397 of 958 steps, 27.24M, cache hit 49 % to 52 %; 53 of 102 outline steps in 21 runs with no wave, at least 3.50M | 🪙 at least 3.50M, up to 27.24M · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`runner.md`](../../.claude/agents/runner.md), TKT-7 | 🟡 |
| LV-P9-11 | Measure and trim what a doc-writer loads: the pages and specification items its task writes, not the whole tree | doc-writer 69 steps, 55.04M (22 %), 798k a step, smallest 116k; T9.08 19 steps 21.88M, T9.09 10 steps 9.71M; haiku writes 26.55M of cache, the most of any model | 🪙 part of 55.04M, **not known** how much | M | [`doc-writer.md`](../../.claude/agents/doc-writer.md), [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-7 | 🟡 |
| LV-P9-12 | Calibrate the ticket graph's estimates from the measured phases (LV-P8-12) | 8h33m00s estimated against 33h29m22s (3.9 times, P8 8.1) | ⏱️ better schedules | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟡 |
| LV-P9-13 | Name the reason an approved ticket or a ready successor waits to start: the start rule's refusal written as an event (LV-P8-14) | T9.14 approved 09:11, first run 16:53:45 on 2026-12-18; T9.13 approved 18:21, first run 22:58:05 on 2026-12-24; T9.07 merged 22:26 on 2026-12-23, T9.10 planned 11:07:52 on 2026-12-28, both on the critical path; no event between | ⏱️ wall time on the critical path · 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `check`, [`progress.py`](../../.claude/scripts/reports/progress.py) `event`, TKT-16, TKT-10 | 🟡 |
| LV-P9-14 | Count a ticket's commit and publication in its saved times ([L-97](LESSONS.md#l-97), 🔴; LV-P8-10) | Finish 50m49s may miss them; 20h14m00s from open to merge over the 15 pull requests | 📊 the next report's figures | S | [`progress.py`](../../.claude/scripts/reports/progress.py) `timings`, TKT-10 | 🟡 |
| LV-P9-15 | After a pull request is merged by hand, update the other open pull requests' branches ([L-104](LESSONS.md#l-104), 🟡; LV-P8-11) | 6 pull requests merged by a person (LV-P9-04); #463 6 commits, 15 failing or cancelled check runs | ⏱️ part of 11h46m00s | S | [`automerge.yml`](../../.github/workflows/automerge.yml), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25 | 🟡 |
| LV-P9-16 | Let a review fix wait for a file another open ticket holds instead of stopping the run, naming that ticket | T9.15's review stop at 11:46 on 2026-12-24 on `src/hscaffold/conf/README.md` (K21), whose fix "waits for T7.10 to release the file" (person event 12:08) | 🔁 1 review stop · ⏱️ part of T9.15's 10h25m07s between runs | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Review, [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-12, TKT-16 | 🟢 |
| LV-P9-17 | Let the verdict read a pytest failure's own file, never the captured DEBUG lines ([L-95](LESSONS.md#l-95), 🔴; LV-P8-15) | No P9 event cites it; T9.01's check stop on a failure that "names no file" | 🔁 **not known** | S | `.claude/scripts/bootstrap_harness/checks/verdicts/`, TKT-19 | 🟢 |
| LV-P9-18 | Give the tests that use a real adapter as "one not built" to the ticket that builds it ([L-100](LESSONS.md#l-100), 🔴; LV-P8-16) | No P9 event names it | 🔁 **not known** | S | [`planner.md`](../../.claude/agents/planner.md), [`test-writer.md`](../../.claude/agents/test-writer.md), TKT-3 | 🟢 |
| LV-P9-19 | Fix the collector: no file name, READMEs or blocker as an agent kind, a verifier row counted once (LV-P8-18) | `DOC-PLAN.md`, READMEs and blocker as kinds; verifier 16h44m04s above Verify's 15h13m56s; phases 2m53s under the agent time | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-30 | 🟢 |
| LV-P9-20 | `tickets.py approve` names every ticket it skips with its reason ([L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84), 🟡; LV-P8-19) | No approval event for T9.07, T9.10 and T9.15 | 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-20 | 🟢 |
| LV-P9-21 | Measure what the instruction files cost the agents that write no code (LV-P8-21) | 62,992 bytes, `AGENT.md` 46,400; first call 30k to 75k; the six fixed-command kinds 397 steps | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P9-22 | The stale-path gate leaves a `tmp_path` path unread ([L-86](LESSONS.md#l-86), 🟡; LV-P8-20) | No P9 gate stop | 🔁 **not known** | S | [`stale_plan_paths.py`](../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py), TKT-3 | 🟢 |
| LV-P9-23 | Give Verify an environment verdict and follow develop when it moves under a run ([L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-81](LESSONS.md#l-81), 🔴; LV-P8-07) | 0 environment stops and no README stop in P9; 97 merges in the window | 🔁 **not known** | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-6, TKT-25 | 🟢 |
| LV-P9-24 | Batch the harness fixes of one session into fewer pull requests, or find why they merge one at a time | #536 to #540 opened between 14:33 and 14:38 on 2026-12-25 and merged from 16:48 to 18:15, first commit to merge 2h15m00s to 3h38m00s | ⏱️ up to 3h of harness fixes reaching develop · 🔁 **not known** | S | [`automerge.yml`](../../.github/workflows/automerge.yml), the `publish-branch` skill, TKT-28 | 🟢 |
| LV-P9-25 | Track a coordinator's edit outside the plan by itself ([L-80](LESSONS.md#l-80), 🟡; LV-P8-22) | T9.15's K20 file entry corrected by hand at 12:08 on 2026-12-24 | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5 | 🟢 |
| LV-P9-26 | Start CI on `develop` after an automerge merge ([L-54](LESSONS.md#l-54), 🔴; LV-P8-23) | No P9 event cites it | 🔁 **not known** | M | [`automerge.yml`](../../.github/workflows/automerge.yml), TKT-15 | 🟢 |
| LV-P9-27 | Bring `develop` into `feature/tickets` as soon as a harness merge lands ([L-49](LESSONS.md#l-49), 🟡; LV-P8-24) | 91 harness merges in the window | 🔁 **not known** | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-25 | 🟢 |
| LV-P9-28 | A scratch sub-folder of its own for each agent ([L-48](LESSONS.md#l-48), 🟡; LV-P8-25) | #540 keeps workers out of a session's folder ([L-192](LESSONS.md#l-192)); no P9 event cites L-48 | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P9-29 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50), 🟡; LV-P8-26) | No P9 event cites it | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P9-30 | Draw graphs with develop's drawer ([L-57](LESSONS.md#l-57), 🟡; LV-P8-27) | #549 redrew the README graphs at the end of P5; P9's are drawn after this report (TKT-29) | 🔁 **not known** | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), TKT-29 | 🟢 |
| LV-P9-31 | Run the generated projects on the latest pnpm in CI ([L-87](LESSONS.md#l-87), 🟡; LV-P8-28) | No P9 event cites it | 🔁 **not known** | S | [`ci.yml`](../../.github/workflows/ci.yml), TKT-6 | 🟢 |
| LV-P9-32 | Closed by #409 ([L-130](LESSONS.md#l-130)), #515 ([L-172](LESSONS.md#l-172)), #540 ([L-191](LESSONS.md#l-191)) and #547 ([L-196](LESSONS.md#l-196)): a gate that no longer redraws graphs, a finish that commits repository paths, a hand stop that reads as stopped, a root file that locks only itself | T9.01's push-run gate 25m13s; T9.15's second push run; T9.13's run cut by hand; T9.10 waiting for T9.08 | 🔁 to measure in the next report | S | TKT-29, TKT-5, TKT-9, TKT-16 | 🟢 |

**LV-P9-01 comes first** because Verify is the one phase that grows with the code, not with the tickets: it rose from
36 % to 45 % of the agent time, the suite more than doubled within the window
(479.20s to 1057.11s), and two thirds of the push runs paid it again on a tree that had already passed. The next report
should show Verify under a third of the agent time and every push run with an unchanged tree reusing its verdict.

**LV-P9-02** comes before the next phase because the coordinator is the largest token figure of the window, 3359.86M
against 253.54M for P9's tickets, and it cannot be put against any phase: 96 % of its `feature/tickets` tokens are cache
reads, and until its work is shared out by ticket no lever can be weighed against it. The next report should give the
coordinator's share of its own phase.

**LV-P9-03** is small but a closed lesson met again twice (T8.06, T9.05) means its test does not hold the case the runs
meet (TKT-22). The next report should show no plan-view stop, or each one with its lesson.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P9` (and `--json`), on 2026-12-28 with
  `origin/develop` at `5de93e5d4` (#554); GitHub **known**.
- **Coordinator:** `docs/tickets/HARNESS-WORK-P9.md`, written by
  `python3 .claude/scripts/reports/progress.py coordinator --phase P9 --write` (step 1), read through `collect`.
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and the summary of `docs/tickets/LESSONS.md` (L-96 to
  L-196 dated in the window, read only).
- **Files read for causes:** `docs/tickets/T9.01/` to `docs/tickets/T9.15/` (`PROGRESS.md`: events, run headings,
  phase rows, step rows; `tests-evidences/pytest.txt` and `reused-verdict.txt`);
  [`HARNESS-EFFICIENCY-P8.md`](HARNESS-EFFICIENCY-P8.md); the lessons L-130, L-150, L-153, L-170, L-172, L-184, L-191 and
  L-196; `git log origin/develop` for the ticket IDs of the window; `gh pr view` of #410, #422, #457, #459, #463, #552
  and #554 for their labels, the account that merged them and automerge's comments.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, of the critical path to busy time, of the coordinator to the tickets' tokens and its differences with P8's, of each workflow phase to the agent time; agent time and tokens per ticket;
  the verifier's time per step; the push runs' Verify sum (from each `PROGRESS.md`); the plan and run workflows' sums;
  the estimates' sum and ratios; the fixed-command kinds' steps and tokens; the outline steps in runs with no wave; the
  doc-writers' tokens per ticket (their rows in each `PROGRESS.md`); the planner's, reviewer's and doc-writer's tokens
  per step; the test-writer fixes per ticket; integrate's time per step; the merges' files and lines; the hand-merged
  pull requests' open time; the approval and push events.
- **Limits:** times are local (UTC+1; git and GitHub dates converted). Token figures are rounded (k, M) by the collector.
  The sums of overall ticket time and of time between runs add tickets that overlap. The coordinator's figures cover
  the whole window, every phase's tickets included. Money is **not known** (no price
  list). Every timing of P9 was written after 2026-11-28, so the earlier double counting of tokens does not apply, and
  P8's figures compare. The saved times leave out each ticket's commit and publication ([L-97](LESSONS.md#l-97)).
