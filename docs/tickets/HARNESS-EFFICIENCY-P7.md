<div align="center">

# 🎛️ Harness efficiency: P7 Project adoption

**How well the ticket harness delivered phase P7, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P7-475569) ![Tickets](https://img.shields.io/badge/tickets-11%2F11%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-458.54M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 11 tickets of P7 are merged, the person's code-review waits fell to 7h27m00s over 12 (P8 72h03m00s over 7)
> and only one pull request had a failing check run (#512, three cancelled checks). But a ticket cost 41.69M tokens on
> average (P8 25.70M): T7.05 alone took 139.99M, 31 % of the phase, after five approved plan changes grew its plan from
> 13 tasks to 117. A verify step took 20m26s on average (P8 18m28s), with the whole suite up to 999.16s, and two runs
> stopped again on "checks.py did not end within the Bash timeout". Of the 83 lessons dated in the window, 80 are
> closed, 2 still 🔴 open and 1 🟡 worked around.
> Written on 2026-12-24 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P7` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). P5 and P6 have no report; the last report written
> before this one is [P8's](HARNESS-EFFICIENCY-P8.md), whose window began within a second of P7's: P7 is compared with
> it, lever by lever.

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

P7 has 11 tickets: the scan of an existing project (T7.01), the rules read from the AI coding tool instructions (T7.02),
from the linter and formatter configuration (T7.03) and from CI, hooks and branch protection (T7.04), the conventions
inferred by an agent (T7.05), their review and confirmation (T7.06), their installation with backups (T7.07), the
screens of a running application (T7.08), its screenshots (T7.09), the screen specifications drawn from both (T7.10) and
the importers from BMAD and OpenSpec (T7.11). The harness ran all 11. Its window overlapped tickets of P3, P4, P5, P6,
P8 and P9 run by the same harness (the first-parent subjects of `origin/develop` in the window name 76 tickets, 9 of
P7, as #443 and #500 were merged under GitHub's default subject); the figures below are P7's only, but for the
coordinator's.

| Measure | P7 | P8 | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 11 · 11 | 7 · 7 | 🟢 the phase is done |
| First ticket started | 2026-12-17 20:23:46 | 2026-12-17 20:23:47 | 🟢 |
| Last ticket merged | 2026-12-24 22:01:38 | 2026-12-23 16:26:22 | 🟢 |
| ⏱️ Wall time (first start to last merge) | 169h37m52s | 140h02m35s | 🟡 for 11 tickets with a chain of 4 (the critical path below) |
| Most tickets in flight at once (start to merge) | 5 | 3 | 🟢 |
| Most workflow runs at once (plan or run) | 5 | 3 | 🟢 T7.02 to T7.06 were planned together from 20:59:45 on 2026-12-19 |
| Most ticket-run workflows at once | 4 | 2 | 🟢 |
| ⏱️ Wall time with at least one run working | 37h34m41s | 28h17m37s | 🔴 22 % of the wall time (37h34m41s of 169h37m52s), P8 20 % |
| ⏱️ Sum of overall ticket times | 366h47m55s | 166h26m38s | 🟡 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 53h05m51s | 32h18m25s | 🔴 4h49m37s per ticket (53h05m51s over 11), P8 4h36m55s |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 313h41m58s | 134h08m09s | 🔴 5.9 times the agent time (313h41m58s against 53h05m51s), P8 4.2. T7.05 holds 108h11m51s of it |
| 🔁 Workflow runs | 62 (12 ticket-plan, 50 ticket-run) | 31 (7, 24) | 🟡 T7.02 was planned twice (its first plan run stopped on [L-131](LESSONS.md#l-131)) |
| 🔁 Runs per ticket | 5.6 | 4.4 | 🔴 T7.05 alone made 12 runs, 5 of them ended at their gate |
| 🪙 Tokens | 458.54M | 179.87M | 🔴 41.69M per ticket (458.54M over 11), P8 25.70M; 31.86M without T7.05 (318.55M over 10) |
| Critical path by agent time | T7.01 → T7.08 → T7.09 → T7.10 = 19h47m11s | 23h36m00s | 🟢 53 % of the busy wall time (19h47m11s of 37h34m41s), P8 83 % |

```mermaid
pie showData title 🪙 Tokens by model, P7 (millions)
    "🔵 sonnet (workers)" : 268.43
    "🟢 haiku (documents, fixed commands)" : 104.80
    "🟣 opus (planner, reviewer)" : 85.31
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P8 | Verdict |
| --- | --- | --- | --- |
| ticket-run · Waves | 20h46m18s | 10h30m21s | 🟡 39 % of the agent time (20h46m18s of 53h05m51s): T7.05's 117 tasks in 12 waves, the Waves of runs 2 and 4 alone 4h35m05s (2h30m40s and 2h04m25s) |
| ticket-run · Verify | 16h33m52s | 11h46m03s | 🔴 31 % of the agent time, P8 36 %: one verifier step takes 20m26s on average (20h25m37s over 60 steps), P8 18m28s (LV-P7-01) |
| ticket-run · Review | 6h38m10s | 3h50m09s | 🟡 12 full and 11 confirming rounds; reviewer steps 48m50s in all |
| ticket-run · Finish | 3h07m32s | 2h12m45s | 🟡 T7.06 run 5 alone 1h27m24s and T7.03 run 3 1h04m21s, the finishes [L-141](LESSONS.md#l-141) names |
| ticket-plan · Plan | 2h41m54s | 1h39m53s | 🟢 5 % of the agent time |
| ticket-run · Gate | 1h46m34s | 48m35s | 🟡 10 of the 50 ticket-runs ended at their gate (LV-P7-08) |
| ticket-plan · Ticket | 38m28s | 19m02s | 🟢 |
| ticket-plan · Check | 31m43s | 25m22s | 🟢 |
| ticket-plan · Write | 19m03s | 45m05s | 🟢 1m44s per ticket (19m03s over 11), P8 6m26s |

The run workflows add up to 48h52m26s (Waves + Verify + Review + Finish + Gate) and the plan workflows to 4h11m08s
(Plan + Ticket + Check + Write). The nine phases sum to 53h03m34s, 2m17s under the collector's agent time; why is
**not known**.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P7 (seconds)
    "ticket-run · Waves" : 74778
    "ticket-run · Verify" : 59632
    "ticket-run · Review" : 23890
    "ticket-run · Finish" : 11252
    "ticket-plan · Plan" : 9714
    "ticket-run · Gate" : 6394
    "ticket-plan · Ticket" : 2308
    "ticket-plan · Check" : 1903
    "ticket-plan · Write" : 1143
```

**By agent kind** (the collector's agent-kind table): 🔵 implementer 24h00m22s, 🟢 verifier 20h25m37s, 🔵 test-writer
11h53m31s, 🟣 planner 2h47m25s, 🔵 integrator 2h35m14s, 🟢 integrate 2h18m13s, 🟢 runner 2h02m03s, 🟢 doc-writer
1h36m59s, 🟢 outline 1h25m55s, 🟣 reviewer 48m50s, 🔵 explainer 23m32s, 🟢 `DOC-PLAN.md` 20m54s, 🔵 ticket-writer
19m58s, 🟢 verdict 19m32s, 🟢 `plan.py` 7m35s, 🟢 events 6m52s, 🟢 blocker 6m43s, 🟢 scribe 5m36s, 🟢 adopt 4m19s,
🟢 claim 3m47s, 🟢 guard 2m04s, 🟢 follow 1m24s, 🟢 timings 1m05s.

- 🔴 **The verifier waits on the whole suite.** It is the second kind by time and spends 4.64M tokens (24k output). The
  whole suite in each ticket's `tests-evidences/pytest.txt` (`uv run pytest tests -q -n 2` without `tests/harness` and
  `tests/ci`) took 598.55s with 22,982 tests in [T7.01](T7.01/tests-evidences/pytest.txt) (2026-12-19), 669.49s with
  26,002 in [T7.02](T7.02/tests-evidences/pytest.txt), 759.35s with 28,779 in [T7.11](T7.11/tests-evidences/pytest.txt),
  841.12s with 35,676 in [T7.09](T7.09/tests-evidences/pytest.txt), 911.28s with 37,558 in
  [T7.10](T7.10/tests-evidences/pytest.txt), 999.16s with 41,545 in [T7.05](T7.05/tests-evidences/pytest.txt) and
  946.97s with 42,520 in [T7.07](T7.07/tests-evidences/pytest.txt) (2026-12-24). L-163's fix (#481) said the next growth
  past 1200 s needs the suite split; P7 ended at 999.16s (LV-P7-01).
- 🔴 **The push runs re-verify.** The 14 runs after a push approval spent 4h12m21s in Verify (T7.01 run 4 10m52s, T7.02
  run 6 11m36s, T7.03 runs 3 and 4 1h15m41s, T7.04 run 7 17m50s, T7.05 run 12 17m14s, T7.06 runs 5 and 6 29m15s,
  T7.07 run 4 0m17s, T7.08 run 6 21m30s, T7.09 run 4 17m06s, T7.10 runs 3 and 5 37m47s, T7.11 run 4 13m13s; each
  `PROGRESS.md`'s Verify rows), 25 % of Verify (P8 33 %). Only T7.07 reused its verdict, the code's tree being unchanged
  since it passed ([reused-verdict.txt](T7.07/tests-evidences/reused-verdict.txt)).
- 🟢 **integrate: 164 steps, 2h18m13s**, 51s a step (P8 79 steps, 1m52s a step).
- 🟡 **The implementer is the largest kind by time** (24h00m22s over 221 steps), and 57 of its steps failed (below).

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P7 ticket is size M,
estimated at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T7.05](T7.05/PROGRESS.md) Code conventions inferred by an agent | 8h39m28s | 15.2 | 116h51m19s | 108h11m51s | 12 | 🔴 plan grown from 13 tasks in 7 waves to 117 in 12 by five approved changes; 16 retries, 6 of 9 verify rounds failed, 5 gate-only runs, 7 lessons (LV-P7-02) |
| [T7.01](T7.01/PROGRESS.md) Scan of an existing project | 6h49m49s | 12.0 | 48h16m40s | 41h26m50s | 4 | 🟡 41 tasks in 11 waves; run 3 5h31m03s, its Verify 1h24m45s; 3 review rounds; 29h04m from plan approval (09:10 on 2026-12-18) to its first run (14:14 on 2026-12-19), no event between |
| [T7.03](T7.03/PROGRESS.md) Rules of the linter and formatter configuration | 5h33m29s | 9.8 | 43h06m10s | 37h32m40s | 4 | 🟡 plan wait 35h34m00s; run 3's Finish 1h04m21s, then a second push approval and run 4 |
| [T7.06](T7.06/PROGRESS.md) Review and confirmation of the proposed rules | 5h18m39s | 9.3 | 42h43m42s | 37h25m03s | 6 | 🟡 wave 2 stopped on the unit-names guard test (K09); run 5's Finish 1h27m24s, then a second push approval and run 6 |
| [T7.08](T7.08/PROGRESS.md) Screens of a running application found | 5h14m38s | 9.2 | 5h28m48s | 14m10s | 6 | 🔴 a check stop on a test routed to the folder `tests` ([L-165](LESSONS.md#l-165)), a plan change for it ([L-166](LESSONS.md#l-166)), an environment stop on the Bash timeout; 11 assumptions |
| [T7.02](T7.02/PROGRESS.md) Rules of the AI coding tool instructions | 4h40m27s | 8.2 | 44h11m43s | 39h31m15s | 6 | 🟡 two plan runs ([L-131](LESSONS.md#l-131)), a gate stop ([L-132](LESSONS.md#l-132)), a wave stop and a plan change moving `InstructionReader` to `core` |
| [T7.10](T7.10/PROGRESS.md) Screen specifications drawn from the code and the screenshots | 4h07m41s | 7.2 | 13h59m14s | 9h51m32s | 5 | 🟡 2 full reviews; a push run stopped for a plan change at 11:40 on 2026-12-24; no "Plan approved" event, so its plan wait is **not known** |
| [T7.04](T7.04/PROGRESS.md) What CI, hooks and branch protection enforce | 4h05m25s | 7.2 | 40h58m44s | 36h53m19s | 7 | 🔴 a wave stop ([L-133](LESSONS.md#l-133)), a check stop, a plan-change stop and the keyring failure of [L-140](LESSONS.md#l-140); 7 runs |
| [T7.09](T7.09/PROGRESS.md) Screenshots of an existing application | 3h35m03s | 6.3 | 3h59m18s | 24m14s | 4 | 🟡 an environment stop on the Bash timeout at 16:47 on 2026-12-23; 3 review rounds |
| [T7.07](T7.07/PROGRESS.md) Installation on the adopted project, with backups | 2h35m21s | 4.5 | 3h23m47s | 48m26s | 4 | 🟢 plan approved 2m after it was written; push run 1m24s on a reused verdict; [L-178](LESSONS.md#l-178) met and closed (#525) |
| [T7.11](T7.11/PROGRESS.md) Importers from BMAD and OpenSpec | 2h25m51s | 4.3 | 3h48m30s | 1h22m38s | 4 | 🟢 one gate stop ([L-151](LESSONS.md#l-151)), then one run to review |

- **Estimates against measures:** 11 × 34m12s = 6h16m12s estimated against 53h05m51s measured, 8.5 times more (P8 8.1).
  The graph's estimates are still the copied ones (LV-P8-12 not done, LV-P7-15).
- **Critical path against wall time:** 19h47m11s of agent time against 37h34m41s with a run working and 169h37m52s of
  wall time. The phase's longest stretch was T7.05's, off the critical path: approved at 08:55 on 2026-12-21, its first
  run started at 08:25 on 2026-12-24, after plan changes the person approved on 2026-12-21, 2026-12-22 and 2026-12-23.

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P8) | Cache hit (P8) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 4.38M | 35.41M | 228.62M | 268.43M | 59 % (53 %) | 87 % (86 %) | 🟡 implementer 135.18M over 221 steps, test-writer 110.12M over 222 |
| 🟢 haiku | documents, fixed commands | 2.05M | 30.41M | 72.31M | 104.80M | 23 % (25 %) | 70 % (65 %) | 🟡 still writes almost as much cache as sonnet (30.41M against 35.41M); its hit rose to 70 % |
| 🟣 opus | planner, reviewer | 1.53M | 5.03M | 78.74M | 85.31M | 19 % (22 %) | 94 % (92 %) | 🟡 planner 3.66M a step (47.53M over 13, P8 1.76M), reviewer 1.64M (37.77M over 23, P8 1.27M) |

Input tokens are 2k for sonnet, 1k for haiku and 0k for opus (rounded). Cost in money is **not known**: the repository
holds no price list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| implementer | 🔵 sonnet | 221 | 57 | 25 | 135.18M | 29 % | 88 % | 112k |
| test-writer | 🔵 sonnet | 222 | 11 | 85 | 110.12M | 24 % | 86 % | 113k |
| doc-writer | 🟢 haiku | 48 | 1 | 13 | 50.79M | 11 % | 93 % | 208k |
| planner | 🟣 opus | 13 | 0 | 1 | 47.53M | 10 % | 94 % | 746k |
| reviewer | 🟣 opus | 23 | 0 | 0 | 37.77M | 8 % | 94 % | 125k |
| outline | 🟢 haiku | 163 | 0 | 0 | 11.79M | 3 % | 50 % | 67k |
| integrate | 🟢 haiku | 164 | 0 | 0 | 10.94M | 2 % | 50 % | 65k |
| explainer | 🔵 sonnet | 15 | 0 | 0 | 9.60M | 2 % | 84 % | 73k |
| ticket-writer | 🔵 sonnet | 18 | 0 | 6 | 9.26M | 2 % | 86 % | 154k |
| runner | 🟢 haiku | 121 | 0 | 0 | 8.55M | 2 % | 52 % | 65k |
| verdict | 🟢 haiku | 77 | 0 | 0 | 5.81M | 1 % | 53 % | 66k |
| verifier | 🟢 haiku | 60 | 0 | 0 | 4.64M | 1 % | 15 % | 33k |
| integrator | 🔵 sonnet | 21 | 0 | 0 | 4.02M | 1 % | 65 % | 35k |
| events | 🟢 haiku | 39 | 0 | 0 | 2.79M | 1 % | 51 % | 66k |
| scribe | 🟢 haiku | 13 | 0 | 0 | 2.79M | 1 % | 77 % | 141k |
| adopt | 🟢 haiku | 28 | 0 | 0 | 1.89M | 0 % | 51 % | 65k |
| blocker | 🟢 haiku | 17 | 0 | 0 | 1.21M | 0 % | 52 % | 66k |
| claim | 🟢 haiku | 12 | 0 | 0 | 811k | 0 % | 52 % | 65k |
| `plan.py` | 🟢 haiku | 12 | 0 | 1 | 809k | 0 % | 51 % | 65k |
| timings | 🟢 haiku | 12 | 0 | 0 | 802k | 0 % | 52 % | 65k |
| `DOC-PLAN.md` | 🟢 haiku | 3 | 0 | 0 | 449k | 0 % | 61 % | 108k |
| follow | 🟢 haiku | 3 | 0 | 0 | 229k | 0 % | 49 % | 67k |
| guard | 🟢 haiku | 2 | 0 | 0 | 136k | 0 % | 52 % | 68k |

- 🔴 **The implementers** failed 57 of 221 steps (26 %, P8 20 %). 🔴 **The test-writers** made 85 fix steps over 11
  tickets, 7.7 a ticket (P8 5.6): [L-90](LESSONS.md#l-90) (tests handed off that break the convention rules) is still
  open (LV-P7-03).
- 🟡 **The doc-writers** spent 50.79M over 48 steps (P8 17.23M over 20); T7.05's 10 steps took 18.63M of it (the
  doc-writer rows of its `PROGRESS.md`).
- 🟡 **Fixed commands:** the six haiku kinds that only run a command (outline, runner, integrate, events, timings, adopt)
  made 527 of the 1,307 steps (40 %) and spent 36.76M (11.79M + 8.55M + 10.94M + 2.79M + 802k + 1.89M), 8 % of 458.54M
  (P8 258 of 643 steps, 17.71M, 10 %). The outline made 163 steps for 50 ticket-runs: since #516
  ([L-173](LESSONS.md#l-173)) its parts are cut by size, and T7.05's runs 10 and 11 read 11 parts each (LV-P7-11).
- 🟡 Three "kinds" are not agent kinds: `DOC-PLAN.md` (a file name), `follow` and `guard` (LV-P7-19).

**By ticket:** T7.05 139.99M, T7.07 46.01M, T7.01 39.09M, T7.08 34.08M, T7.10 33.93M, T7.02 33.23M, T7.04 32.56M,
T7.11 25.95M, T7.09 25.26M, T7.06 24.79M, T7.03 23.65M. 🔴 T7.05 holds 31 % of the phase (139.99M of 458.54M), 95.09M
of it sonnet (its `PROGRESS.md`). 🟡 T7.07's 46.01M is 32.07M sonnet in 2h35m21s of agent time.

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,323 bytes), `AGENT.md` (46,400 bytes) and
`.claude/rules/tickets.md` (12,269 bytes): 62,992 bytes in all (P8 62,995), 74 % of it `AGENT.md`; #509 keeps
`AGENT.md` within the always-loaded budget. A step's first call costs 30k tokens at the smallest, 33k at the median of
the tickets' medians and 81k at the largest, over 11 tickets (P8: 30k, 33k, 88k over 7) (LV-P7-22).

**The coordinator** (`docs/tickets/HARNESS-WORK-P7.md`, written by step 1 of the skill): from 2026-12-17 20:23:46 to
2026-12-24 22:04:35, 2 main sessions and 105 helper agents, 133h46m10s active and 2908.81M tokens.

| Work | ⏱️ Active time | 🪙 Tokens | Of which cache read | Share of P7's ticket tokens (collector) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 🧰 harness and fix branches | 1h12m48s | 29.99M | 29.02M | 7 % | 🟡 the same figures as P8's report, though 14 harness and fix merges came after P8's window (below) |
| 🎫 `feature/tickets` | 117h04m59s | 2593.39M | 2482.40M | 566 % | 🔴 96 % cache read (2482.40M of 2593.39M) |
| ⚪ other branches | 15h28m22s | 285.44M | 271.30M | 62 % | 🟡 almost every row is a `worktree-wf_*` branch |

- 🔴 **These figures are the window's, not P7's.** The window's first-parent subjects name 76 tickets (9 of P7), and it
  holds almost all of P8's window too (P8's coordinator: 2175.62M to 2026-12-23 16:44:25), so the two reports' figures
  overlap and cannot be added. P7's own share of the coordinator is **not known** (LV-P7-05).
- 🟡 **Where the work of the harness merges after P8's report was counted is not known.** #503 to #525 were merged from
  2026-12-23 19:29 on, yet the harness row did not move from P8's 29.99M (open point, LV-P7-05).

## 🔁 Rework

| Measure | P7 | P8 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 20 / 47 | 19 / 36 | 🟡 43 % failed (P8 53 %): T7.05 6/9, T7.08 4/6, T7.01, T7.09 and T7.10 2 each. All converged |
| ❌ Check stops · environment stops | 3 · 2 | 3 · 3 | 🔴 check stops T7.04, T7.05 and T7.08 ([L-165](LESSONS.md#l-165)); environment stops T7.08 and T7.09, both on "checks.py did not end within the Bash timeout" (LV-P7-04) |
| 🔁 Blocked rounds (files sent back, TKT-19) | 31 (55 files) | 13 (26) | 🔴 T7.05 5 (15), T7.02 5 (6), T7.01 4 (6), T7.06 4 (6) |
| ❌ Wave stops | 6 | 0 | 🔴 T7.05 2, T7.02, T7.04, T7.06 and T7.07 1 each; four on a guard test of `tests/convention/` |
| 🔁 Retries | 44 | 21 | 🔴 T7.05 16, T7.02 6, T7.01 and T7.08 5 each |
| ❌ Failed steps | 69 of 1,307 | 22 of 643 | 🟡 implementer 57, test-writer 11, doc-writer 1 |
| 🔁 Fix steps | 131 | 72 | 🟡 test-writer 85, implementer 25, doc-writer 13, ticket-writer 6, planner 1, `plan.py` 1 |
| Review rounds full / confirm | 12 / 11 | 7 / 6 | 🟢 one full review per ticket, T7.10 two (its push run stopped, then reviewed again) |
| Blocking findings | 14 | 10 | 🟢 1.3 per ticket (14 over 11, P8 1.4). T7.01, T7.02, T7.03, T7.09, T7.10, T7.11 2 each |
| ❌ Review stops | 0 | 0 | 🟢 |
| 🔁 Plan changes | 8 | 1 | 🔴 T7.05 3, T7.02, T7.06, T7.07, T7.08 and T7.10 1 each (LV-P7-02, LV-P7-06) |
| 🔜 Follow-ups (harness) | 72 (0) | 34 (0) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 27 | 25 | 🟡 T7.08 11, T7.06 6, T7.05 5 |
| Evidence files | 133 | 86 | 🟢 |
| ❌ Pull requests with a failing check run | 1 of 11 (#512) | 1 of 7 | 🟢 #512 (T7.10 shared with T6.03): 2 commits, 3 cancelled check runs (Freeze, TypeScript pack, Python 3.11), open 19m00s; why they were cancelled is **not known** |

**What the events say:**

- **T7.05 grew five times by the person's decisions.** Its plan was written at 21:21 on 2026-12-19 with 13 tasks in 7
  waves and approved at 08:55 on 2026-12-21. The person then approved adding the public-raw-dict rule, K14 to K49 (13:38
  on 2026-12-21), K99 (18:16 on 2026-12-22), K100 to K115 (19:08 on 2026-12-23, which met [L-168](LESSONS.md#l-168), a
  plan past 99 tasks), K116 and K117 (13:25 on 2026-12-24) and a file for K02 (14:31). It ended with 117 tasks in 12
  waves, 50 "No task owned" adoptions, 5 hand-offs refused as a whole, 16 retries and 139.99M tokens, and its size met
  six more lessons, all closed by the next day's merges: [L-171](LESSONS.md#l-171) (package markers, #513),
  [L-173](LESSONS.md#l-173) (outline parts of 22.5 KB to 29.0 KB, #516), [L-174](LESSONS.md#l-174) (a document fixer that
  ran the full checks for 10 minutes 12 s, #517), [L-175](LESSONS.md#l-175) (fixers blocked by each other, #518),
  [L-176](LESSONS.md#l-176) (a verdict page with a 68.5 KB command line of 1,054 files, #520) and
  [L-177](LESSONS.md#l-177) (garbled outline parts in its push runs, #522) (LV-P7-02).
- **Guard tests stopped four waves.** T7.02 (14:37 on 2026-12-21, `pack_adapter_import.py` on K10), T7.04 (09:52,
  `test_repository_conventions.py` on K08, [L-133](LESSONS.md#l-133)), T7.06 (09:49, `unit_name.py` on K09, then a plan
  change at 09:55 renaming `waiting` to `waiting_items`) and T7.05 (11:06 on 2026-12-24, `task_node.py` on K72). T7.10's
  plan needed the same unit-names rename (`DraftResult.waiting`, approved at 08:47 on 2026-12-24) (LV-P7-06).
- **The Bash timeout stopped two runs.** T7.08 at 13:31 on 2026-12-23 (verifier round 1, 20m38s) and T7.09 at 16:47
  (verifier round 2, 13m57s) stopped with "checks.py did not end within the Bash timeout", while
  [`verifier.md`](../../.claude/agents/verifier.md) gives that call 7,200 s. As in P8 (T8.07, three times), why the call
  ended is **not known** and no lesson records it (LV-P7-04).
- **Ten runs ended at their gate.** T7.01 run 2 ([L-127](LESSONS.md#l-127)), T7.02 run 3 ([L-132](LESSONS.md#l-132)),
  T7.11 run 2 ([L-151](LESSONS.md#l-151)), T7.05 runs 5 and 6 ([L-173](LESSONS.md#l-173)) and 10 and 11
  ([L-177](LESSONS.md#l-177)) have their cause in a lesson; T7.04 run 3 (1m20s), T7.05 run 3 (0m20s) and T7.06 run 3
  (3m34s) have no event at all (LV-P7-08).
- **A test routed to the folder `tests`.** T7.08's run 2 stopped at 12:37 on 2026-12-23 on "pytest tests: Left contains
  one more item: 'screen'": [L-165](LESSONS.md#l-165), closed by #487 at 14:15. Its plan change K18 met
  [L-166](LESSONS.md#l-166) (closed by #488), and its runs met [L-167](LESSONS.md#l-167) (closed by #489).
- **Two finishes, then a second push approval.** T7.03's run 3 spent 1h04m21s in Finish and T7.06's run 5 1h27m24s,
  both ending at about 14:02 on 2026-12-21; [L-141](LESSONS.md#l-141) names their finishes among those a refresh of
  T3.10 waited behind (closed by #434). Each ticket then had a second push approval and run (16:05 and 15:43); why is
  **not known** (open point, LV-P7-12).
- **Plan-change stops after Verify.** T7.04 (12:20 on 2026-12-21), T7.05 (14:27 on 2026-12-24, `test_catalog.py` for
  K102) and T7.10 (11:40 on 2026-12-24, in its push run) stopped on "a fixer blocked ... plan change needed".

## 🧱 Harness gaps met during the phase

**Merges during the phase's window** (the collector's table): 80 merges, 76 harness and 4 fixes (#360, #399, #432,
#526), 676 files and 23,081 lines; none came after the phase, before this report. The collector lists **no ticket
waiting** for any of them. The largest: #442 (71 files, 2,576 lines, the README graphs drawn only when a milestone ends,
[L-144](LESSONS.md#l-144)), #375 (12 files, 617 lines), #401 (11 files, 611 lines). #360 (Windows CI) took 13h03m00s
from first commit to merge, the longest; then #461 1h18m00s, #487 1h17m00s, #480 1h11m00s, #489 1h09m00s; the others
0m00s to 59m00s. Fourteen came after P8's report (#498): #503, #504, #508, #509, #511, #513, #515 to #518, #520, #522,
#525 and #526, eleven of them closing a lesson P7 or its window met.

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list`, 2026-12-17 to 2026-12-24):

| Lesson | Problem | Status | Closed by (merge of the window) or lever |
| --- | --- | --- | --- |
| [L-96](LESSONS.md#l-96) to [L-167](LESSONS.md#l-167), but L-97, L-100 and L-104 | 69 lessons of 2026-12-17 to 2026-12-23, also in P8's window and listed in [its report](HARNESS-EFFICIENCY-P8.md#-harness-gaps-met-during-the-phase); the ones P7 met are repeated below | 🟢 Closed | #361 to #489 |
| [L-97](LESSONS.md#l-97) | The saved times of a ticket leave out its commit and its publication | 🔴 Open | LV-P7-13 |
| [L-100](LESSONS.md#l-100) | A test that takes a real adapter as its example of one not built yet breaks when it is built | 🔴 Open | LV-P7-17 |
| [L-104](LESSONS.md#l-104) | A pull request merged by hand leaves the other open pull requests behind develop | 🟡 Worked around | LV-P7-14 |
| [L-115](LESSONS.md#l-115), [L-130](LESSONS.md#l-130) | `next` offered T3.09 and T7.01 where more could run; integrations redrew graphs, holding T7.01's gates | 🟢 Closed | #384, #409 |
| [L-127](LESSONS.md#l-127) | A folder quoted in a plan's code read as a stale path (T7.01's gate) | 🟢 Closed | #405 |
| [L-131](LESSONS.md#l-131), [L-132](LESSONS.md#l-132) | `check_ticket.py` refused every screen page (T7.02's plan); `@include` targets read as stale paths (T7.02's gate) | 🟢 Closed | #412, #418 |
| [L-133](LESSONS.md#l-133), [L-140](LESSONS.md#l-140) | A guard test already fixed stopped the run (T7.04); a test keyring left as the default (T7.04's verify) | 🟢 Closed | #420, #432 |
| [L-141](LESSONS.md#l-141), [L-142](LESSONS.md#l-142), [L-145](LESSONS.md#l-145) | A refresh waited behind T7.06's and T7.03's finishes; T7.04's finish waited 100 minutes under `finish.lock`; T7.04's refresh merged graphs it threw away | 🟢 Closed | #434, #435, #445 |
| [L-147](LESSONS.md#l-147) | The report showed T6.06 with T7.03's pull request | 🟢 Closed | #449 |
| [L-151](LESSONS.md#l-151) | A project's layout in a plan read as stale paths (T7.11's gate) | 🟢 Closed | #452 |
| [L-165](LESSONS.md#l-165) to [L-167](LESSONS.md#l-167) | A failure routed to the folder `tests`, a changed integrated task skipped, a second run on a live ticket (all T7.08) | 🟢 Closed | #487, #488, #489 |
| [L-168](LESSONS.md#l-168) | The plan check refused a plan past 99 tasks (T7.05) | 🟢 Closed | #504 |
| [L-169](LESSONS.md#l-169) | The Python test job's 20-minute limit cut a passing run (#500, shared by T7.09) | 🟢 Closed | #508 |
| [L-170](LESSONS.md#l-170), [L-172](LESSONS.md#l-172) | A blocked file adopted, and a path handed to git, under a worker worktree path (T9.15) | 🟢 Closed | #511, #515 |
| [L-171](LESSONS.md#l-171) | A task given files in new folders was refused their package markers (T7.05's K84) | 🟢 Closed | #513 |
| [L-173](LESSONS.md#l-173) | The plan outline cut by task count, so its parts grew with the plan (T7.05) | 🟢 Closed | #516 |
| [L-174](LESSONS.md#l-174) | A document fixer ran the full `checks.py` after its one command (T7.05) | 🟢 Closed | #517 |
| [L-175](LESSONS.md#l-175) | Fixers blocked by each other's files were retried one by one (T7.05) | 🟢 Closed | #518 |
| [L-176](LESSONS.md#l-176) | A verdict page held a command line far bigger than the page (T7.05) | 🟢 Closed | #520 |
| [L-177](LESSONS.md#l-177) | A garbled plan outline part stopped the run (T7.05's push runs) | 🟢 Closed | #522 |
| [L-178](LESSONS.md#l-178) | adopt gave a worker the approved plan (T7.07's K05) | 🟢 Closed | #525 |

Of the 83 lessons of the window, 80 are closed with a test, 1 worked around and 2 open (P8: 72, of them 69 closed). The
11 numbered after P8's report (L-168 to L-178) are all closed, 7 of them seen in T7.05. Still 🔴 open or 🟡
worked around from earlier windows, and ranked below: [L-48](LESSONS.md#l-48), [L-49](LESSONS.md#l-49),
[L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51), [L-54](LESSONS.md#l-54), [L-57](LESSONS.md#l-57),
[L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-80](LESSONS.md#l-80), [L-81](LESSONS.md#l-81),
[L-82](LESSONS.md#l-82), [L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84), [L-85](LESSONS.md#l-85),
[L-86](LESSONS.md#l-86), [L-87](LESSONS.md#l-87), [L-88](LESSONS.md#l-88), [L-89](LESSONS.md#l-89),
[L-90](LESSONS.md#l-90), [L-91](LESSONS.md#l-91), [L-94](LESSONS.md#l-94) and [L-95](LESSONS.md#l-95).

Gaps met in P7 with no lesson: the verifier's Bash call that ended early (T7.08, T7.09); three gate-only runs with no
event (T7.04, T7.05, T7.06 run 3); T7.10's missing "Plan approved" event; T7.10's "No task owned
docs/tickets/T7.10/PLAN.md: given to K09" at 08:46 on 2026-12-24, the problem [L-178](LESSONS.md#l-178) records, met
before it was seen in T7.07; two identical verifier rows in T7.08 run 4 and T7.09 run 2 (open points).

**What each P8 lever changed:**

| P8 lever | Done by | Measured in P7 | Verdict |
| --- | --- | --- | --- |
| LV-P8-01 Split the suite before 1200 s | not done; #508 gave the CI Python job 30 minutes ([L-169](LESSONS.md#l-169)) | a verifier step 20m26s (P8 18m28s); the suite 598.55s to 999.16s; push runs' Verify 4h12m21s | 🔴 worse, carried as LV-P7-01 |
| LV-P8-02 The verifier's cut Bash call | not done | 2 environment stops on it (T7.08, T7.09) | 🔴 carried as LV-P7-04 |
| LV-P8-03 The coordinator by phase and activity | not done | 2908.81M over a window naming 76 tickets; the harness row unchanged | 🔴 carried as LV-P7-05 |
| LV-P8-04 Conventions before a test-writer's hand-off | not done; L-90, L-91, L-94 open | test-writer 7.7 fixes a ticket (P8 5.6); 31 blocked rounds; 4 guard-test wave stops | 🔴 carried as LV-P7-03 |
| LV-P8-05 Plan once prerequisites are in, siblings' interfaces | not done | 8 plan changes; T7.07's plan written while T7.05 merged; L-82, L-89 open | 🟡 carried as LV-P7-06 |
| LV-P8-06 Record the person's code review | not done | **not known** for 11 of 11 | 🟡 carried as LV-P7-09 |
| LV-P8-07 Verify merges README conflicts, follow develop | in part: T7.05's run merged READMEs onto develop at 14:27 on 2026-12-24 ("both sides kept (L-126)") | no P7 stop on READMEs; L-78, L-79, L-81 open | 🟡 carried as LV-P7-12 |
| LV-P8-08 A safe `adopt` | in part: #511, #513, #525 (L-170, L-171, L-178) | 66 "No task owned" events, 12 hand-offs refused as a whole; L-85, L-88 open | 🟡 carried as LV-P7-07 |
| LV-P8-09 Fixed commands in one step, outline slices | in part: #516 cuts the outline by size, `outline_parts` gone | 527 of 1,307 steps, 36.76M; outline 163 steps | 🟡 carried as LV-P7-11 |
| LV-P8-10 Commit and publication in the saved times | not done | L-97 open | 🟡 carried as LV-P7-13 |
| LV-P8-11 Update open pull requests after a hand merge | not done | L-104 worked around; #443, #500 and #524 merged under GitHub's default subject (#524 by a person, the other two **not known**) | 🟡 carried as LV-P7-14 |
| LV-P8-12 Calibrate estimates | not done | 8.5 times the estimate (P8 8.1) | 🟡 carried as LV-P7-15 |
| LV-P8-13 Runs by `scriptPath` after a workflow change | not known | no P7 event names a stale workflow | 🟢 carried as LV-P7-28 |
| LV-P8-14 Name why an approved ticket waits | not done | T7.01 29h04m and T7.05 71h30m from approval to first run | 🟡 carried as LV-P7-10 |
| LV-P8-15 The verdict and DEBUG lines | not done | no P7 stop on DEBUG lines; L-95 open | 🟢 carried as LV-P7-16 |
| LV-P8-16 Tests that use a real adapter as one not built | not done | no P7 event; L-100 open | 🟢 carried as LV-P7-17 |
| LV-P8-17 Closed by #488 and #489 | done | no two runs of a P7 ticket overlap in the run headings | 🟢 no lever |
| LV-P8-18 Collector fixes | not done | identical verifier rows again; verifier 20h25m37s above Verify 16h33m52s; three non-agent kinds | 🟢 carried as LV-P7-19 |
| LV-P8-19 `approve` names what it skips | not done | no P7 event cites L-83 | 🟢 carried as LV-P7-20 |
| LV-P8-20 The stale-path gate and `tmp_path` | not done for L-86; kin closed: #405, #418, #452 | 3 P7 gate stops on stale paths (L-127, L-132, L-151) | 🟢 carried as LV-P7-21 |
| LV-P8-21 Instruction files | in part: #509 keeps `AGENT.md` within its budget | 62,992 bytes; first call 30k to 81k | 🟢 carried as LV-P7-22 |
| LV-P8-22 to LV-P8-28 (L-80, L-54, L-49, L-48, L-50, L-57, L-87) | not done | no P7 event cites them | 🟢 carried as LV-P7-23 to LV-P7-27, LV-P7-29 and LV-P7-30 |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 10 "Plan approved" events, each a group approval: T7.01 at 09:10 on 2026-12-18, T7.03 to T7.06 at 08:55 and T7.02 at 09:25 on 2026-12-21, T7.11 at 12:58 on 2026-12-22, T7.08 at 09:47 and T7.09 at 15:11 on 2026-12-23, T7.07 at 18:29 on 2026-12-24; T7.10 none | 🟡 T7.10's approval is not recorded (LV-P7-10) |
| Plan waits | 154h51m00s over 10 tickets | 🔴 142h05m00s of it is T7.03, T7.04, T7.05 and T7.06 (35h21m00s to 35h36m00s each: planned at about 21:20 on 2026-12-19, approved at 08:55 on 2026-12-21); T7.01 12h06m00s; the others 2m00s to 24m00s. No event says why (open point) |
| Code-review waits | 7h27m00s over 12 reviews | 🟢 12m00s (T7.02) to 1h11m00s (T7.03); P8 72h03m00s over 7 |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P7-09) |
| Person actions (collector) | 12 | 🟡 4 code reviews written as events (T7.01, T7.03, T7.04, T7.06), the plan change for #415 approved once for T7.03 to T7.06 (4 rows), 2 more plan changes of T7.05, and 2 plan entries written by hand (T7.07's briefs, T7.10's K20) |
| Push approvals | 15 events for 11 tickets | 🟡 two each for T7.02, T7.03, T7.06 and T7.10 |
| Plan changes approved during runs | 8 | 🔴 T7.05's alone took its plan from 13 tasks to 117 (LV-P7-02) |
| Environment stops to restart | 2 | 🔴 T7.08 and T7.09 on 2026-12-23 (LV-P7-04) |
| Runs to start again after a gate-only stop | 10 | 🟡 3 of them with no event (LV-P7-08) |
| Pull requests left to a person (`needs-person`) | 1 of 11 (#524) | 🟢 by design: T7.05 changes `.github/workflows/`, which GitHub lets only a person merge (automerge's comment); open 24m00s |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. Every lesson still 🔴 open or 🟡 worked around has its lever,
by ID. LV-P7-18 is already closed by merges of the window and stays so the next report can measure it.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P7-01 | Split the suite before it passes 1200 s, as L-163's fix asks: the tests of the touched packages and the convention tests in fix rounds and push runs, the whole suite once per run, more `pytest -n` workers when the heavy-work slots allow (LV-P8-01) | Verify 16h33m52s, 31 % of the agent time; verifier 60 steps, 20h25m37s, 20m26s a step (P8 18m28s). Suite in `tests-evidences/pytest.txt`: 598.55s (T7.01, 22,982 tests) to 999.16s (T7.05, 41,545). Push runs' Verify 4h12m21s over 14 runs, one verdict reused (T7.07) | ⏱️ up to 4h12m21s from the push runs and part of 16h33m52s · 🪙 small (4.64M) | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`check_commands.py`](../../.claude/scripts/bootstrap_harness/checks/check_commands.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Verify, [`verifier.md`](../../.claude/agents/verifier.md), TKT-6 | 🔴 |
| LV-P7-02 | Keep a ticket's size within what the harness was built for: past a set number of tasks or a change that reaches code outside the ticket's areas, `tickets-approve` asks whether the added work becomes a ticket of its own, and `check_plan.py` warns past that size | T7.05: 13 tasks in 7 waves (2026-12-19) to 117 in 12 after five approved changes; 139.99M, 31 % of the phase; 12 runs, 16 retries, 50 "No task owned" adoptions, 5 hand-offs refused as a whole, 6 of 9 verify rounds failed; 7 lessons from its size (L-168, L-171, L-173 to L-177) | 🪙 part of 139.99M · 🔁 part of 16 retries and 31 blocked rounds · 👤 fewer plan changes | M | [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), [`tickets-approve`](../../.claude/skills/tickets-approve/SKILL.md), [`planner.md`](../../.claude/agents/planner.md), TKT-3, TKT-4, TKT-11 | 🔴 |
| LV-P7-03 | Run the convention rules and strict mypy on a worker's files before its hand-off, the test-writer's first, refuse a scanner of `tests/convention/` in a worker's files, and give the entity-folder scanner a tested "-es" plural ([L-90](LESSONS.md#l-90), [L-94](LESSONS.md#l-94), [L-91](LESSONS.md#l-91) 🔴; LV-P8-04) | Test-writer 85 fix steps over 11 tickets, 7.7 a ticket (P8 5.6); implementer 57 of 221 steps failed; blocked rounds 31 (55 files); 4 wave stops on guard tests of `tests/convention/` (T7.02, T7.04, T7.05, T7.06) | 🔁 part of 85 fixes, 31 blocked rounds and 4 wave stops · ⏱️ part of Waves' 20h46m18s | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`test-writer.md`](../../.claude/agents/test-writer.md), [`implementer.md`](../../.claude/agents/implementer.md), TKT-13, TKT-33 | 🔴 |
| LV-P7-04 | Tell a verifier whose Bash call was cut from a real timeout: `checks.py` writes its verdict to a file the verifier reads back, the run resumes that verdict instead of stopping, and the gap gets its lesson (LV-P8-02) | T7.08 run 4 (verifier 20m38s) and T7.09 run 2 (verifier 13m57s) stopped on "checks.py did not end within the Bash timeout", against a 7,200 s call; 5 such stops in P7 and P8 together, none with a lesson | ⏱️ 2 runs' restarts · 👤 2 restarts · 🔁 2 environment stops | S | [`verifier.md`](../../.claude/agents/verifier.md), [`ticket_verifier.py`](../../.claude/scripts/bootstrap_harness/checks/ticket_verifier.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-6, TKT-22 | 🔴 |
| LV-P7-05 | Measure the coordinator by phase and by activity: share its work by the ticket it served, tell the workflow agents' worktrees (`worktree-wf_*`) from its own helpers, and find where the harness branches' work after P8 went (LV-P8-03) | 2908.81M and 133h46m10s over a window naming 76 tickets, 9 of P7; `feature/tickets` 2593.39M, 96 % cache read; "other" 285.44M; harness 29.99M, the same as P8's after 14 more harness and fix merges | 📊 the phase's whole cost becomes known · 🪙 **not known** until measured | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-10, TKT-30 | 🔴 |
| LV-P7-06 | Have `check_plan.py` judge the names a plan's interfaces give by the naming rules (unit-names, entity folders), show the planner its siblings' interfaces, and plan once the prerequisites are merged ([L-82](LESSONS.md#l-82), [L-89](LESSONS.md#l-89) 🔴; [L-84](LESSONS.md#l-84) 🟡; LV-P8-05) | T7.06's wave stop on `unit_name.py` and its plan change (`waiting` to `waiting_items`, 09:55 on 2026-12-21); T7.10's same rename (08:47 on 2026-12-24); T7.07's change to `RenderedRuleFiles` (19:18), its plan written from 18:11 while T7.05 merged at 18:16; T7.08's K18; 8 plan changes | 🔁 part of 8 plan changes and 6 wave stops | M | [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), [`planner.md`](../../.claude/agents/planner.md), [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), TKT-3, TKT-20 | 🟡 |
| LV-P7-07 | Finish a safe `adopt`: refuse a `blocked_by` that is not one path, drop a block another task already fixed, and size a task's files from the code it changes ([L-85](LESSONS.md#l-85), [L-88](LESSONS.md#l-88) 🔴; LV-P8-08) | 66 "No task owned" events (T7.05 50, T7.08 7); 12 hand-offs refused as a whole (T7.05 5); adopt 28 steps; T7.10's PLAN.md given to K09 before #525 | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, TKT-19 | 🟡 |
| LV-P7-08 | Every stop at the gate writes its event, with the step that refused | 10 of 50 ticket-runs ended at their gate (12m37s in all); T7.04 run 3, T7.05 run 3 and T7.06 run 3 with no event | 👤 10 restarts explained · 📊 the next report's causes | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Gate, [`progress.py`](../../.claude/scripts/reports/progress.py) `event`, TKT-10 | 🟡 |
| LV-P7-09 | Record the person's code review: the run that writes `Awaiting code review` names the `progress-review` skill, the next run writes its end (LV-P8-06) | Code review time **not known** for 11 of 11; waits 7h27m00s over 12 | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress-review`](../../.claude/skills/progress-review/SKILL.md), TKT-18, TKT-10 | 🟡 |
| LV-P7-10 | Write every plan approval as its event, and the start rule's refusal of an approved ticket as an event (LV-P8-14) | T7.10 has no "Plan approved" event (plan wait **not known**); T7.01 29h04m from approval to first run, no event; T7.05 71h30m; plan waits of T7.03 to T7.06 35h21m00s to 35h36m00s | ⏱️ **not known** · 📊 the waits explained | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `approve` and `check`, [`progress.py`](../../.claude/scripts/reports/progress.py) `event`, TKT-16, TKT-10 | 🟡 |
| LV-P7-11 | Run more fixed commands in one runner step, the outline's parts in one call (LV-P8-09) | 527 of 1,307 steps (40 %), 36.76M (8 %), cache hit 50 % to 52 %; outline 163 steps for 50 ticket-runs, 11 parts a run in T7.05's runs 10 and 11 | 🪙 up to 36.76M, **not known** how much · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`runner.md`](../../.claude/agents/runner.md), TKT-7 | 🟡 |
| LV-P7-12 | Give Verify an environment verdict, follow develop when it moves under a run, and find why T7.03 and T7.06 needed a second push run ([L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-81](LESSONS.md#l-81) 🔴; LV-P8-07) | T7.03 run 3 Finish 1h04m21s and T7.06 run 5 1h27m24s (L-141), each then a second push approval and run (39m21s, 16m53s); no P7 stop on README conflicts | ⏱️ up to 56m14s of second push runs · 👤 2 push approvals | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-6, TKT-25 | 🟡 |
| LV-P7-13 | Count a ticket's commit and publication in its saved times ([L-97](LESSONS.md#l-97) 🔴; LV-P8-10) | Finish 3h07m32s may miss them; open to merge 11h54m00s over 11 pull requests | 📊 the next report's figures | S | [`progress.py`](../../.claude/scripts/reports/progress.py) `timings`, TKT-10 | 🟡 |
| LV-P7-14 | After a pull request is merged by hand, update the other open pull requests' branches ([L-104](LESSONS.md#l-104) 🟡; LV-P8-11) | #443, #500 and #524 merged under GitHub's default subject (#524 by a person, the other two **not known**); #500 (T9.07, T7.09, T5.20) open 3h45m00s with 3 commits | ⏱️ part of 3h45m00s | S | [`automerge.yml`](../../.github/workflows/automerge.yml), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25 | 🟡 |
| LV-P7-15 | Calibrate the ticket graph's estimates from the measured phases (LV-P8-12) | 6h16m12s estimated against 53h05m51s (8.5 times, P8 8.1); T7.05 15.2 times | ⏱️ better schedules | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟡 |
| LV-P7-16 | Let the verdict read a pytest failure's own file, never the captured DEBUG lines ([L-95](LESSONS.md#l-95) 🔴; LV-P8-15) | No P7 stop on DEBUG lines; #487 (L-165) routes a failure to its test file | 🔁 **not known** | S | `.claude/scripts/bootstrap_harness/checks/verdicts/`, TKT-19 | 🟢 |
| LV-P7-17 | Give the tests that use a real adapter as "one not built" to the ticket that builds it ([L-100](LESSONS.md#l-100) 🔴; LV-P8-16) | No P7 event names it | 🔁 **not known** | S | [`planner.md`](../../.claude/agents/planner.md), [`test-writer.md`](../../.claude/agents/test-writer.md), TKT-3 | 🟢 |
| LV-P7-18 | Closed by #504, #511, #513, #515 to #518, #520, #522 and #525 (L-168, L-170 to L-178): plans past 99 tasks, worktree paths, package markers, outline parts by size, document fixers, merged fixers, short verdict pages, re-asked outline parts, no ticket document given to a task | T7.05's runs 5, 6, 10 and 11 ended at their gate on L-173 and L-177; L-174 cost a fixer 10m12s; T7.07's K05 was given PLAN.md | 🔁 to measure in the next report | S | TKT-3, TKT-11, TKT-19 | 🟢 |
| LV-P7-19 | Fix the collector: no file name, `follow` or `guard` as an agent kind, a verifier row counted once, the coordinator's share against the same window's tickets (LV-P8-18) | `DOC-PLAN.md`, `follow` and `guard` as kinds; identical verifier rows in T7.08 run 4 and T7.09 run 2; verifier 20h25m37s above Verify 16h33m52s; coordinator shares of 566 % and 62 % | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-30 | 🟢 |
| LV-P7-20 | `tickets.py approve` names every ticket it skips with its reason ([L-83](LESSONS.md#l-83) 🟡; LV-P8-19) | No P7 event cites it | 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-20 | 🟢 |
| LV-P7-21 | The stale-path gate leaves a `tmp_path` path unread ([L-86](LESSONS.md#l-86) 🟡; LV-P8-20) | 3 P7 gate stops on stale paths, each a kin closed in the window: L-127 (#405), L-132 (#418), L-151 (#452) | 🔁 **not known** | S | [`stale_plan_paths.py`](../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py), TKT-3 | 🟢 |
| LV-P7-22 | Measure what the instruction files cost the agents that write no code (LV-P8-21) | 62,992 bytes, `AGENT.md` 46,400; first call 30k to 81k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P7-23 | Track a coordinator's edit outside the plan by itself ([L-80](LESSONS.md#l-80) 🟡; LV-P8-22) | T7.10's K20 added by hand at 11:44 on 2026-12-24, for a helpers file that made `test_cleanup.py` fail in the full suite (collector's person actions) | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5 | 🟢 |
| LV-P7-24 | Start CI on `develop` after an automerge merge ([L-54](LESSONS.md#l-54) 🔴; LV-P8-23) | No P7 event cites it | 🔁 **not known** | M | [`automerge.yml`](../../.github/workflows/automerge.yml), TKT-15 | 🟢 |
| LV-P7-25 | Bring `develop` into `feature/tickets` as soon as a harness merge lands ([L-49](LESSONS.md#l-49) 🟡; LV-P8-24) | 80 merges in the window | 🔁 **not known** | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-25 | 🟢 |
| LV-P7-26 | A scratch sub-folder of its own for each agent ([L-48](LESSONS.md#l-48) 🟡; LV-P8-25) | No P7 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P7-27 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50) 🟡; LV-P8-26) | 2 main sessions in the window; L-167 names T7.08 "after a session restart" | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P7-28 | Launch runs by `scriptPath` after a workflow change ([L-51](LESSONS.md#l-51) 🟡; LV-P8-13) | 76 harness merges in the window, several to `ticket-run.js`; no P7 event names a stale workflow | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟢 |
| LV-P7-29 | Draw graphs with develop's drawer ([L-57](LESSONS.md#l-57) 🟡; LV-P8-27) | #442 (L-144) draws the README graphs only when a milestone ends | 🔁 **not known** | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), TKT-29 | 🟢 |
| LV-P7-30 | Run the generated projects on the latest pnpm in CI ([L-87](LESSONS.md#l-87) 🟡; LV-P8-28) | No P7 event cites it | 🔁 **not known** | S | [`ci.yml`](../../.github/workflows/ci.yml), TKT-6 | 🟢 |

**LV-P7-01 comes first** for the second report running: Verify grows with the code, not with the tickets. The suite
went from 598.55s to 999.16s within P7, a verifier step from 18m28s (P8) to 20m26s, and every verify round, fix round
and push run pays it again. The next report should show a verifier step well under 20m26s and the push runs' Verify
well under 4h12m21s.

**LV-P7-02** is new: one ticket of eleven took 31 % of the phase's tokens and met seven lessons, because its plan grew
ninefold after approval. The lessons are closed, but the size that found them is still allowed. The next report should
show no ticket above a quarter of its phase's tokens, or the reason it was kept whole.

**LV-P7-03** carries LV-P4-03 and LV-P8-04 for the fourth report: the test-writers' fixes per ticket rose again (5.6 to
7.7) and four waves stopped on convention guard tests. The next report should show fewer test-writer fix steps per
ticket and no wave stop on a guard test.

**LV-P7-04** is small and stopped two runs, after three in P8: a verifier that cannot hand back a verdict makes the
person restart the run. The next report should show no environment stop on the Bash timeout, or each one with its
lesson.

**LV-P7-05** comes before the next phase because the coordinator's 2908.81M is still the largest token figure and
still cannot be put against any phase. The next report should give the coordinator's share of its own phase.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P7`, on 2026-12-24 with `origin/develop`
  at `4d30f726a` (#527); GitHub **known**.
- **Coordinator:** [`HARNESS-WORK-P7.md`](HARNESS-WORK-P7.md), written by
  `python3 .claude/scripts/reports/progress.py coordinator --phase P7 --write` (step 1).
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and the summary of `docs/tickets/LESSONS.md` (L-96 to
  L-178 dated in the window, read only).
- **Files read for causes:** `docs/tickets/T7.01/` to `docs/tickets/T7.11/` (`PROGRESS.md`: events, run headings, phase
  rows, step rows; `tests-evidences/pytest.txt` of each, `T7.07/tests-evidences/reused-verdict.txt`);
  [`HARNESS-EFFICIENCY-P8.md`](HARNESS-EFFICIENCY-P8.md); [`verifier.md`](../../.claude/agents/verifier.md) (its Bash
  call); `git log --first-parent origin/develop` for the tickets named in the window and the merge subjects;
  `gh pr view` of #443, #500, #512 and #524 for their titles, commits, labels and automerge's comment.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, of the critical path to busy time, of Verify and Waves to the agent time; agent time and tokens per ticket, and
  without T7.05; the verifier's time per step; the push runs' Verify sum (from each `PROGRESS.md`); the plan and run
  workflows' sums; the estimates' sum and ratios; the fixed-command kinds' steps and tokens; the planner's and
  reviewer's tokens per step; the test-writer fixes per ticket; the implementer's failure rate; integrate's time per
  step; T7.05's doc-writer tokens; the merges' files and lines; the gate-only runs; the "No task owned" and "refused as
  a whole" events; the plan waits of T7.03 to T7.06; the push approvals (events).
- **Limits:** times are local (UTC+1; git and GitHub dates converted). Token figures are rounded (k, M) by the collector.
  The sums of overall ticket time and of time between runs add tickets that overlap. The coordinator's figures cover
  the whole window, every phase's tickets included, and overlap P8's. Money is **not known** (no price list). Every
  timing of P7 was written after 2026-11-28, so the earlier double counting of tokens does not apply, and P8's figures
  compare. The saved times leave out each ticket's commit and publication ([L-97](LESSONS.md#l-97)).
