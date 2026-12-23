<div align="center">

# 🎛️ Harness efficiency: P8 QA persona fleet

**How well the ticket harness delivered phase P8, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P8-475569) ![Tickets](https://img.shields.io/badge/tickets-7%2F7%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-179.87M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 7 tickets of P8 are merged, at 25.70M tokens per ticket (P4 24.12M), with one pull request with failing checks
> (#463, shared with T5.09 and T9.05). But the agent time per ticket rose again, to 4h36m55s (P4 3h09m27s): the whole
> suite each Verify round runs grew from 446.26s to 1014.11s within the phase, a verify step took 18m28s on average (P4
> 10m16s), and T8.07 stopped three times on "checks.py did not end within the Bash timeout". The coordinator's work is
> known for the first time: 2175.62M tokens and 104h03m36s over the window, which also merged 50 tickets of other
> phases. Of the 72 lessons dated in the window, 69 are closed, 2 still 🔴 open and 1 🟡 worked around.
> Written on 2026-12-23 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P8` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). The last report written before this one is
> [P4's](HARNESS-EFFICIENCY-P4.md): P8 is compared with it, lever by lever.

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

P8 has 7 tickets: the fleet's contracts (T8.01), the personas drawn from the specifications (T8.02), the scenarios of
a release (T8.03), the isolated runner (T8.04), the deterministic verdicts (T8.05), the reports and bugs filed through
the project-management adapter (T8.06) and the replay of a reported bug (T8.07). The harness ran all 7. Its window
overlapped tickets of P3, P4, P5, P6, P7 and P9 run by the same harness (57 tickets merged on `origin/develop` in the
window, `git log --first-parent`); the figures below are P8's only, but for the coordinator's.

| Measure | P8 | P4 | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 7 · 7 | 17 · 17 | 🟢 the phase is done |
| First ticket started | 2026-12-17 20:23:47 | 2026-12-11 20:16:48 | 🟢 |
| Last ticket merged | 2026-12-23 16:26:22 | 2026-12-21 09:46:47 | 🟢 |
| ⏱️ Wall time (first start to last merge) | 140h02m35s | 229h29m59s | 🟡 for 7 tickets in a chain of 5 (the critical path below) |
| Most tickets in flight at once (start to merge) | 3 | 10 | 🟡 the ticket graph's chain leaves little to run together |
| Most workflow runs at once (plan or run) | 3 | 10 | 🟡 T8.02, T8.03 and T8.04 were planned together at 17:58:11 on 2026-12-19 |
| Most ticket-run workflows at once | 2 | 6 | 🟡 |
| ⏱️ Wall time with at least one run working | 28h17m37s | 33h35m41s | 🔴 20 % of the wall time (28h17m37s of 140h02m35s), P4 15 % |
| ⏱️ Sum of overall ticket times | 166h26m38s | 479h34m57s | 🟡 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 32h18m25s | 53h40m45s | 🔴 4h36m55s per ticket (32h18m25s over 7), P4 3h09m27s: Verify alone is 11h46m03s (below) |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 134h08m09s | 425h54m07s | 🟡 4.2 times the agent time (134h08m09s against 32h18m25s), P4 7.9. T8.04 holds 40h57m28s of it, T8.03 34h41m08s, T8.02 35h51m35s |
| 🔁 Workflow runs | 31 (7 ticket-plan, 24 ticket-run) | 93 (28, 65) | 🟢 one plan run per ticket |
| 🔁 Runs per ticket | 4.4 | 5.5 | 🟡 T8.07 alone made 8 runs (three environment stops, two runs at once) |
| 🪙 Tokens | 179.87M | 409.98M | 🟡 25.70M per ticket (179.87M over 7), P4 24.12M |
| Critical path by agent time | T8.01 → T8.03 → T8.05 → T8.06 → T8.07 = 23h36m00s | 16h28m24s | 🔴 83 % of the busy wall time (23h36m00s of 28h17m37s), P4 49 % |

```mermaid
pie showData title 🪙 Tokens by model, P8 (millions)
    "🔵 sonnet (workers)" : 94.56
    "🟢 haiku (documents, fixed commands)" : 45.82
    "🟣 opus (planner, reviewer)" : 39.48
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P4 | Verdict |
| --- | --- | --- | --- |
| ticket-run · Verify | 11h46m03s | 13h22m16s | 🔴 36 % of the agent time (11h46m03s of 32h18m25s), P4 25 %: one verify step takes 18m28s on average (13h50m51s over 45 verifier steps), P4 10m16s (LV-P8-01) |
| ticket-run · Waves | 10h30m21s | 18h03m07s | 🟡 33 % of the agent time; integrate 79 steps, 2h27m55s |
| ticket-run · Review | 3h50m09s | 8h04m54s | 🟡 T8.03 run 2 alone 1h37m07s; reviewer steps 24m17s in all |
| ticket-run · Finish | 2h12m45s | 2h19m58s | 🔴 T8.03 run 3 alone 1h53m05s, its integrator 1h52m27s ([L-139](LESSONS.md#l-139), LV-P8-07) |
| ticket-plan · Plan | 1h39m53s | 5h02m37s | 🟢 5 % of the agent time |
| ticket-run · Gate | 48m35s | 1h53m43s | 🟢 |
| ticket-plan · Write | 45m05s | 2h38m03s | 🟢 6m26s per ticket (45m05s over 7), P4 9m18s (2h38m03s over 17) |
| ticket-plan · Check | 25m22s | 53m16s | 🟢 |
| ticket-plan · Ticket | 19m02s | 1h19m14s | 🟢 no plan run stopped at `claim` |

The run workflows add up to 29h07m53s (Verify + Waves + Review + Finish + Gate) and the plan workflows to 3h09m22s
(Plan + Write + Check + Ticket). The nine phases sum to 32h17m15s, 1m10s under the collector's agent time; why is
**not known**.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P8 (seconds)
    "ticket-run · Verify" : 42363
    "ticket-run · Waves" : 37821
    "ticket-run · Review" : 13809
    "ticket-run · Finish" : 7965
    "ticket-plan · Plan" : 5993
    "ticket-run · Gate" : 2915
    "ticket-plan · Write" : 2705
    "ticket-plan · Check" : 1522
    "ticket-plan · Ticket" : 1142
```

**By agent kind** (the collector's agent-kind table): 🟢 verifier 13h50m51s, 🔵 implementer 9h12m55s, 🔵 test-writer
6h14m54s, 🟢 integrate 2h27m55s, 🟣 planner 2h14m25s, 🔵 integrator 1h54m08s, 🟢 runner 56m33s, 🟢 outline 41m51s,
🟢 doc-writer 36m52s, 🟣 reviewer 24m17s, 🔵 ticket-writer 14m24s, 🟢 verdict 12m10s, 🔵 explainer 11m08s, 🟢 claim
6m18s, 🟢 `plan.py` 5m06s, 🟢 events 4m12s, 🟢 scribe 3m45s, 🟢 follow 0m50s, 🟢 timings 0m41s, 🟢 adopt 0m41s,
🟢 `DOC-PLAN.md` 0m32s.

- 🔴 **The verifier is the largest kind by time, and among the cheapest by tokens** (3.83M, 21k output): it waits on
  `checks.py`. The whole suite in each ticket's `tests-evidences/pytest.txt`, run as `uv run pytest tests -q -n 2`
  without `tests/harness` and `tests/ci`, took 446.26s with 16,970 tests in [T8.01](T8.01/tests-evidences/pytest.txt)
  (2026-12-18), 620.31s with 23,861 in [T8.02](T8.02/tests-evidences/pytest.txt), 701.87s with 25,774 in
  [T8.04](T8.04/tests-evidences/pytest.txt), 1014.11s with 32,997 in [T8.06](T8.06/tests-evidences/pytest.txt) and
  965.04s with 35,126 in [T8.07](T8.07/tests-evidences/pytest.txt) (2026-12-23). The check cap followed it: 900 s to
  2700 s by #469 ([L-157](LESSONS.md#l-157)), then 3600 s by #481 ([L-163](LESSONS.md#l-163)), whose fix says "the next
  growth past 1200 s needs the suite split, not a larger cap" (LV-P8-01).
- 🔴 **The push runs re-verify.** The runs after the person's push approval spent 3h52m05s in Verify in all (T8.01 run
  3 8m08s, T8.02 run 3 24m21s, T8.03 runs 3 and 4 51m28s, T8.04 run 4 22m42s, T8.05 runs 4 and 5 1h08m17s, T8.06 run
  4 18m05s, T8.07 runs 7 and 8 39m04s; each `PROGRESS.md`'s Verify rows), 33 % of Verify (P4 2h25m33s). A verdict is
  reused only when the code's tree is unchanged since it passed ([T8.05](T8.05/tests-evidences/reused-verdict.txt)).
- 🟢 **integrate: 79 steps, 2h27m55s**, 1m52s a step (P4 170 steps, 7h27m25s, 2m35s a step): integration no longer
  redraws the graphs (#409, [L-130](LESSONS.md#l-130), LV-P4-29).
- 🟢 **The scribe fell to 8 steps, 3m45s, 1.84M** (P4 35, 1h03m30s, 14.30M); which merge made it is **not known**.

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P8 ticket is size M,
estimated at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T8.03](T8.03/PROGRESS.md) Scenarios of a release | 7h20m45s | 12.9 | 42h01m54s | 34h41m08s | 4 | 🔴 run 2's Review 1h37m07s and run 3's Finish 1h53m05s; the READMEs merged by hand at 11:46 on 2026-12-21 ([L-139](LESSONS.md#l-139)); code review wait 35h11m00s |
| [T8.04](T8.04/PROGRESS.md) Isolated runner | 5h01m14s | 8.8 | 45h58m43s | 40h57m28s | 4 | 🔴 5 blocked rounds (8 files), 6 retries, a check stop on two READMEs onto develop at 14:00 on 2026-12-21; 40h28m from plan approval (18:40 on 2026-12-19) to its first run (11:08 on 2026-12-21), why **not known** |
| [T8.07](T8.07/PROGRESS.md) Replay of a reported bug | 5h00m09s | 8.8 | 5h09m43s | 9m34s | 8 | 🔴 three environment stops on the Bash timeout (12:48, 13:31, 15:46 on 2026-12-23); runs 3 and 4 live at once ([L-167](LESSONS.md#l-167)) |
| [T8.05](T8.05/PROGRESS.md) Deterministic verdicts | 4h37m43s | 8.1 | 5h16m23s | 38m40s | 5 | 🟡 run 2 stopped at the gate in 0m18s ([L-149](LESSONS.md#l-149)), a plan change, 5 of 7 verify rounds failed, a check stop on the plan view ([L-153](LESSONS.md#l-153)) |
| [T8.06](T8.06/PROGRESS.md) Reports and bugs filed through the project-management adapter | 4h02m11s | 7.1 | 13h07m08s | 9h04m56s | 4 | 🟡 a check stop on the plan view at 00:36 on 2026-12-23, after #462 merged; 3 blocking findings; plan grew from 11 to 15 tasks before approval |
| [T8.02](T8.02/PROGRESS.md) Personas from the specifications | 3h41m11s | 6.5 | 39h32m46s | 35h51m35s | 3 | 🟡 2 blocked rounds (5 files), 4 retries; code review wait 33h50m00s |
| [T8.01](T8.01/PROGRESS.md) Fleet contracts | 2h35m12s | 4.5 | 15h20m01s | 12h44m48s | 3 | 🟢 22 tasks, no blocked round; plan wait 12h30m00s |

- **Estimates against measures:** 7 × 34m12s = 3h59m24s estimated against 32h18m25s measured, 8.1 times more (P4 5.5).
  The graph's estimates are still the copied ones (LV-P4-18 not done, LV-P8-12).
- **Critical path against wall time:** 23h36m00s of agent time against 28h17m37s with a run working and 140h02m35s of
  wall time. The longest wait on the path was the person's: T8.03's code review (35h11m00s, from 22:34 on
  2026-12-19, when its run waited for the code review, to its push approval at 09:45 on 2026-12-21).

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P4) | Cache hit (P4) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 1.63M | 13.04M | 79.89M | 94.56M | 53 % (50 %) | 86 % (89 %) | 🟡 implementer 45.65M over 86 steps, test-writer 38.26M over 99 |
| 🟢 haiku | documents, fixed commands | 860k | 15.52M | 29.44M | 45.82M | 25 % (29 %) | 65 % (68 %) | 🔴 the cheapest tier still writes the most cache (15.52M) and its hit fell again, to 65 % |
| 🟣 opus | planner, reviewer | 1.08M | 3.21M | 35.18M | 39.48M | 22 % (21 %) | 92 % (89 %) | 🟢 planner 1.76M a step (22.90M over 13, P4 1.67M), reviewer 1.27M (16.57M over 13, P4 0.94M) |

Input tokens are 0k for every model (rounded). Cost in money is **not known**: the repository holds no price list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| implementer | 🔵 sonnet | 86 | 17 | 9 | 45.65M | 25 % | 88 % | 112k |
| test-writer | 🔵 sonnet | 99 | 3 | 39 | 38.26M | 21 % | 86 % | 113k |
| planner | 🟣 opus | 13 | 0 | 6 | 22.90M | 13 % | 91 % | 257k |
| doc-writer | 🟢 haiku | 20 | 2 | 8 | 17.23M | 10 % | 91 % | 206k |
| reviewer | 🟣 opus | 13 | 0 | 0 | 16.57M | 9 % | 92 % | 266k |
| runner | 🟢 haiku | 78 | 0 | 0 | 5.41M | 3 % | 54 % | 65k |
| integrate | 🟢 haiku | 79 | 0 | 0 | 5.34M | 3 % | 47 % | 66k |
| outline | 🟢 haiku | 69 | 0 | 0 | 4.74M | 3 % | 51 % | 67k |
| ticket-writer | 🔵 sonnet | 11 | 0 | 4 | 4.38M | 2 % | 84 % | 113k |
| explainer | 🔵 sonnet | 13 | 0 | 0 | 3.94M | 2 % | 78 % | 71k |
| verifier | 🟢 haiku | 45 | 0 | 0 | 3.83M | 2 % | 29 % | 32k |
| verdict | 🟢 haiku | 42 | 0 | 0 | 3.15M | 2 % | 48 % | 66k |
| integrator | 🔵 sonnet | 10 | 0 | 0 | 2.23M | 1 % | 61 % | 34k |
| scribe | 🟢 haiku | 8 | 0 | 0 | 1.84M | 1 % | 79 % | 179k |
| events | 🟢 haiku | 21 | 0 | 0 | 1.47M | 1 % | 51 % | 67k |
| `plan.py` | 🟢 haiku | 13 | 0 | 6 | 874k | 0 % | 55 % | 66k |
| `DOC-PLAN.md` | 🟢 haiku | 4 | 0 | 0 | 480k | 0 % | 70 % | 72k |
| claim | 🟢 haiku | 7 | 0 | 0 | 470k | 0 % | 52 % | 66k |
| timings | 🟢 haiku | 7 | 0 | 0 | 468k | 0 % | 52 % | 65k |
| adopt | 🟢 haiku | 4 | 0 | 0 | 268k | 0 % | 52 % | 67k |
| follow | 🟢 haiku | 1 | 0 | 0 | 83k | 0 % | 47 % | 83k |

- 🟡 **The implementers** failed 17 of 86 steps (20 %, P4 29 %). 🔴 **The test-writers** made 39 fix steps over 7
  tickets, 5.6 a ticket (P4 83 over 17, 4.9): [L-90](LESSONS.md#l-90) (tests handed off that break the convention
  rules) is still open, and 23 of the 26 files sent back to their owners are under `tests/` (the events of T8.02, T8.03,
  T8.04, T8.05, T8.06) (LV-P8-04).
- 🟡 **Fixed commands:** the six haiku kinds that only run a command (outline, runner, integrate, events, timings, adopt)
  made 258 of the 643 steps (40 %) and spent 17.71M (4.74M + 5.41M + 5.34M + 1.47M + 468k + 268k), 10 % of 179.87M
  (P4 641 steps, 42.31M, 10 %). The outline made 69 steps for 24 ticket-runs: `outline_parts` is still 3 in
  [`.claude/harness.json`](../../.claude/harness.json) (LV-P8-09).
- 🟡 Two "kinds" are not agent kinds: `DOC-PLAN.md` (a file name) and `follow` (LV-P8-18).

**By ticket:** T8.04 29.94M, T8.07 28.30M, T8.06 28.05M, T8.05 26.38M, T8.01 22.97M, T8.02 22.17M, T8.03 22.06M.
🟢 No ticket holds more than 17 % of the phase (29.94M of 179.87M).

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,323 bytes), `AGENT.md` (46,403 bytes) and
`.claude/rules/tickets.md` (12,269 bytes): 62,995 bytes in all (P4 62,996), 74 % of it `AGENT.md`. A step's first call
costs 30k tokens at the smallest, 33k at the median of the tickets' medians and 88k at the largest, over 7 tickets
(P4: 29k, 31k, 171k over 17) (LV-P8-21).

**The coordinator** (`docs/tickets/HARNESS-WORK-P8.md`, written by step 1 of the skill, LV-P4-06 done): from
2026-12-17 20:23:47 to 2026-12-23 16:44:25, 2 main sessions and 73 helper agents, 104h03m36s active and 2175.62M
tokens.

| Work | ⏱️ Active time | 🪙 Tokens | Of which cache read | Share of P8's ticket tokens (collector) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 🧰 harness and fix branches | 1h12m48s | 29.99M | 29.02M | 17 % | 🟢 |
| 🎫 `feature/tickets` | 88h39m08s | 1886.36M | 1800.96M | 1049 % | 🔴 95 % cache read (1800.96M of 1886.36M) |
| ⚪ other branches | 14h11m40s | 259.27M | 246.70M | 144 % | 🟡 almost every row is a `worktree-wf_*` branch |

- 🔴 **These figures are the window's, not P8's.** The window merged 57 tickets on `origin/develop` (7 of P8), so the
  collector's shares, which divide by P8's 179.87M alone, overstate P8's part; P8's own share of the coordinator is
  **not known** (LV-P8-03).
- 🟡 **The "other" rows have the shape of the workflow runs' worktrees** (`worktree-wf_<hex>-<hex>-<n>`, as the run
  `wf_e41789fb-715` of [L-135](LESSONS.md#l-135)); this report's own agent works on `worktree-wf_a1be208b-998-5`,
  listed at 150k. Whether the 259.27M count workflow agents that the tickets' timings count too is **not known** (open
  point, LV-P8-03).

## 🔁 Rework

| Measure | P8 | P4 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 19 / 36 | 28 / 67 | 🟡 53 % failed (P4 42 %): T8.05 5/7, T8.07 4/6, T8.04 3/6, T8.01, T8.02 and T8.06 2 each, T8.03 1. All converged |
| ❌ Check stops · environment stops | 3 · 3 | 9 · 0 | 🔴 check stops T8.04 (READMEs onto develop), T8.05 and T8.06 (plan view); environment stops all T8.07, on "checks.py did not end within the Bash timeout" (LV-P8-02) |
| 🔁 Blocked rounds (files sent back, TKT-19) | 13 (26 files) | 24 (30) | 🟡 T8.04 5 (8), T8.05 3 (7), T8.02 2 (5) |
| ❌ Wave stops | 0 | 6 | 🟢 |
| 🔁 Retries | 21 | 29 | 🟡 T8.04 6, T8.05 5, T8.02 and T8.06 4 each |
| ❌ Failed steps | 22 of 643 | 51 of 1,443 | 🟢 implementer 17, test-writer 3, doc-writer 2 |
| 🔁 Fix steps | 72 | 157 | 🟡 test-writer 39, implementer 9, doc-writer 8, planner 6, `plan.py` 6, ticket-writer 4 |
| Review rounds full / confirm | 7 / 6 | 17 / 21 | 🟢 one full review per ticket |
| Blocking findings | 10 | 43 | 🟢 1.4 per ticket (10 over 7, P4 2.5). T8.06 3; T8.03, T8.04, T8.05 2 each; T8.07 1 |
| ❌ Review stops | 0 | 1 | 🟢 |
| 🔁 Plan changes | 1 | 10 | 🟢 T8.05 at 13:12 on 2026-12-22: K10's files entry normalised ([L-149](LESSONS.md#l-149)) |
| 🔜 Follow-ups (harness) | 34 (0) | 125 (0) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 25 | 63 | 🟡 T8.01 9, T8.02 7 |
| Evidence files | 86 | 219 | 🟢 |
| ❌ Pull requests with a failing check run | 1 of 7 (#463) | 2 of 16 | 🟡 #463 (T8.05 shared with T5.09 and T9.05): 6 commits, 4 failing and 11 cancelled check runs, open 3h54m00s; its last three commits are T9.05's ("the install test checks the staging folder...") |

**What the events say:**

- **The verifier's Bash call ended early, three times (T8.07).** Runs 2, 5 and 7 stopped with "environment problem
  ... checks.py did not end within the Bash timeout" after verifier steps of 1m58s, 19m38s and 21m07s, while
  [`verifier.md`](../../.claude/agents/verifier.md) gives that call 7200 s and the check cap is 3600 s (#481). Why the
  call ended is **not known** (open point, no lesson). Each stop cost a new run (runs 3, 5, 6, 8) (LV-P8-02).
- **Two runs of one ticket at once.** T8.07's run 3 (12:49:49 to 13:07:24) and run 4 (12:55:20 to 13:02:03) were live
  together, each with its own verifier; [L-167](LESSONS.md#l-167) names T8.07 and was closed by #489 at 14:14.
- **The plan view stopped two runs.** T8.05 at 17:10 on 2026-12-22 and T8.06 at 00:36 on 2026-12-23 stopped on "the
  readable view is out of date". [L-153](LESSONS.md#l-153) (T8.05) was closed by #462 at 17:37 on 2026-12-22, before
  T8.06's run 2 started (21:57:29); why T8.06 still stopped on it is **not known** (open point, LV-P8-13).
- **READMEs that conflict with develop.** T8.04's Verify 3 stopped at 14:00 on 2026-12-21 on two READMEs onto develop;
  its next run's gate merged one at 15:10 "both sides kept (L-126)". T8.03's finish refused two READMEs, merged by the
  main session at 11:46 ([L-139](LESSONS.md#l-139), closed by #430 at 12:18) (LV-P8-07).
- **Files no task owned.** T8.04 (2 "No task owned", a hand-off of K10 refused as a whole, 6 "Fixer added") and T8.06
  (2 "No task owned") gave files to tasks through `adopt` (LV-P8-08).

## 🧱 Harness gaps met during the phase

**Merges during the phase's window** (the collector's table): 65 merges, 62 harness and 3 fixes (#360, #399, #432),
561 files and 18,890 lines; none came after the phase, before this report. The collector lists **no ticket waiting**
for any of them. The largest: #442 (71 files, 2,576 lines, the README graphs drawn only when a milestone ends,
[L-144](LESSONS.md#l-144)), #375 (12 files, 617 lines, the onto-develop check hands the owner the conflicting hunks),
#401 (11 files, 611 lines, a ticket whose only conflicts are READMEs follows develop). #360 (Windows CI) took 13h03m00s
from first commit to merge, the longest; then #461 1h18m00s, #487 1h17m00s, #480 1h11m00s, #489 1h09m00s; the others
0m00s to 59m00s.

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list`, 2026-12-17 to 2026-12-23):

| Lesson | Problem | Status | Closed by (merge of the window) or lever |
| --- | --- | --- | --- |
| [L-96](LESSONS.md#l-96), [L-98](LESSONS.md#l-98), [L-99](LESSONS.md#l-99), [L-101](LESSONS.md#l-101) | 2026-12-17, also in P4's window: report times, fixers for unowned failures, lost reports, sub-folder agents | 🟢 Closed | before or at the window's start (P4 report) |
| [L-97](LESSONS.md#l-97) | The saved times of a ticket leave out its commit and its publication | 🔴 Open | LV-P8-10 |
| [L-100](LESSONS.md#l-100) | A test that takes a real adapter as its example of one not built yet breaks when it is built | 🔴 Open | LV-P8-16 |
| [L-102](LESSONS.md#l-102), [L-103](LESSONS.md#l-103), [L-105](LESSONS.md#l-105) to [L-131](LESSONS.md#l-131) | 29 lessons of 2026-12-18 and 2026-12-19, also in P4's window: the gate's paths, fix-ups, publication, adopt, the runner, refresh, finish, graphs, telemetry, screen pages | 🟢 Closed | #361 to #412 |
| [L-104](LESSONS.md#l-104) | A pull request merged by hand leaves the other open pull requests behind develop | 🟡 Worked around | LV-P8-11 |
| [L-130](LESSONS.md#l-130) | Every integration redrew the graph of the whole package (seen in T8.03 among others) | 🟢 Closed | #409 |
| [L-132](LESSONS.md#l-132) to [L-134](LESSONS.md#l-134) | `@include` targets as stale paths, a guard test fixed in the same round, a retry before the blocker's owner is integrated | 🟢 Closed | #418, #420, #423 |
| [L-135](LESSONS.md#l-135) | A worker's false claim on a file no task owns (a file merged by T8.01) | 🟢 Closed | #426 |
| [L-136](LESSONS.md#l-136), [L-137](LESSONS.md#l-137) | automerge did not run after the binaries workflow (#424, T8.02), a GitHub API error in the merge step | 🟢 Closed | #427 |
| [L-138](LESSONS.md#l-138) | The progress report dropped its worktrees section when a worktree vanished | 🟢 Closed | #429 |
| [L-139](LESSONS.md#l-139) | A finish whose only conflicts with develop were READMEs stopped the run (T8.03) | 🟢 Closed | #430 |
| [L-140](LESSONS.md#l-140) | A test keyring became the default keyring of later tests | 🟢 Closed | #432 |
| [L-141](LESSONS.md#l-141), [L-142](LESSONS.md#l-142) | A refresh waited behind other homes' finishes (T8.03's among them), and held `finish.lock` 100 minutes drawing graphs | 🟢 Closed | #434, #435 |
| [L-143](LESSONS.md#l-143) to [L-147](LESSONS.md#l-147) | Cancelled checks counted, graphs drawn per milestone, README graph merges, a hand-merged copy, a ticket shown with another's pull request | 🟢 Closed | #438, #442, #445, #446, #449 |
| [L-148](LESSONS.md#l-148) to [L-152](LESSONS.md#l-152) | Stop-hook refusals for other tasks' and tickets' files (a T8.05 file), plan-check paths (T8.05's K10) | 🟢 Closed | #450, #451, #452, #453, #455 |
| [L-153](LESSONS.md#l-153) | The plan view a scribe redrew failed the verifier again (T8.05) | 🟢 Closed | #462 |
| [L-154](LESSONS.md#l-154), [L-155](LESSONS.md#l-155) | macOS packaging legs cancelled before they started; a ticket commit with an icon left out of #463's title | 🟢 Closed | #461, #466 |
| [L-156](LESSONS.md#l-156) to [L-161](LESSONS.md#l-161) | Done tickets' plans checked by the hook, the check cap, pytest's shared temporary folder, file modes, fix-ups, throttle slots | 🟢 Closed | #467, #469, #470, #472, #477 |
| [L-162](LESSONS.md#l-162) | An unawaited coroutine used as a condition passed mypy | 🟢 Closed | **not known** (no merge of the collector's table names it) |
| [L-163](LESSONS.md#l-163) | The suite outgrew a third of the check cap, and every harness pull request failed | 🟢 Closed | #481 |
| [L-164](LESSONS.md#l-164) | A ticket started in a checkout that lacked its merged prerequisite | 🟢 Closed | #480 (its title cites L-162; the page holds this problem as L-164) |
| [L-165](LESSONS.md#l-165) to [L-167](LESSONS.md#l-167) | A failed test routed to the folder `tests`, a changed integrated task skipped on re-run, a second run on a live ticket (T8.07) | 🟢 Closed | #487, #488, #489 |

Of the 72 lessons of the window, 69 are closed with a test, 1 worked around and 2 open (P4: 38, of them 33 closed). The
36 dated from 2026-12-21 on (L-132 to L-167) are all closed. Still 🔴 open or 🟡 worked around from earlier windows,
and ranked below: [L-48](LESSONS.md#l-48), [L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51),
[L-54](LESSONS.md#l-54), [L-57](LESSONS.md#l-57), [L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79),
[L-80](LESSONS.md#l-80), [L-81](LESSONS.md#l-81), [L-82](LESSONS.md#l-82), [L-83](LESSONS.md#l-83),
[L-84](LESSONS.md#l-84), [L-85](LESSONS.md#l-85), [L-86](LESSONS.md#l-86), [L-87](LESSONS.md#l-87),
[L-88](LESSONS.md#l-88), [L-89](LESSONS.md#l-89), [L-90](LESSONS.md#l-90), [L-91](LESSONS.md#l-91),
[L-94](LESSONS.md#l-94) and [L-95](LESSONS.md#l-95).

Gaps met in P8 with no lesson: the verifier's Bash call that ended early in T8.07 (three environment stops); T8.06's
plan-view stop after #462; T8.04's Verify stop on README conflicts onto develop that the next gate merged by itself;
T8.04's 40h28m from approval to its first run (open points).

**What each P4 lever changed:**

| P4 lever | Done by | Measured in P8 | Verdict |
| --- | --- | --- | --- |
| LV-P4-01 Verify cost of what the ticket changed | in part: the check cap raised (#469, #481); the verdict reuse on an unchanged tree was already there | a verify step 18m28s (P4 10m16s); the suite 446.26s to 1014.11s; push runs' Verify 3h52m05s; 3 environment stops | 🔴 worse, carried as LV-P8-01 and LV-P8-02 |
| LV-P4-02 plan once prerequisites are in, siblings' interfaces | in part: #480 (L-164), the start rule judges the checkout | 6 "Plan fixed" events for 7 plans; 1 plan change; L-82, L-89 open | 🟡 carried as LV-P8-05 |
| LV-P4-03 convention checks before a test-writer's hand-off, `check_plan.py` | in part: #451, #453 (L-149, L-150) on plan paths and folder names | test-writer 5.6 fixes a ticket (P4 4.9); L-90, L-91, L-94 open | 🔴 carried as LV-P8-04 |
| LV-P4-04 the verdict and DEBUG lines | in part: #487 (L-165) | no P8 stop on DEBUG lines; L-95 open | 🟢 carried as LV-P8-15 |
| LV-P4-05 tests that use a real adapter as one not built | not done | no P8 event; L-100 open | 🟢 carried as LV-P8-16 |
| LV-P4-06 write `HARNESS-WORK-P<n>.md` | done for P8 | 2175.62M over the window, by branch only | 🟡 carried as LV-P8-03 (by phase and activity) |
| LV-P4-07 a run that ends in its Waves | not known | no P8 run ended in its Waves without an event | 🟢 no lever |
| LV-P4-08 a safe `adopt` | in part: #426 (L-135) | T8.04 and T8.06 adoptions; L-85, L-88 open | 🟡 carried as LV-P8-08 |
| LV-P4-09 record the person's code review | not done | not known for 7 of 7 | 🟡 carried as LV-P8-06 |
| LV-P4-10 environment verdict, follow develop | in part: #430, #434, #435, #445, #446 | T8.04's README stop; L-78, L-79, L-81 open | 🟡 carried as LV-P8-07 |
| LV-P4-11 fixed commands in one step, outline slices | not done | 258 of 643 steps, 17.71M; `outline_parts` 3 | 🟡 carried as LV-P8-09 |
| LV-P4-12 `plan.py` writes `PLAN.md` | not known | scribe 8 steps, 1.84M; Write 6m26s a ticket (P4 9m18s) | 🟢 no lever |
| LV-P4-13 commit and publication in the saved times | not done | L-97 open | 🟡 carried as LV-P8-10 |
| LV-P4-14 collector fixes | in part: no task ID read as a kind; #438 counts cancelled checks (L-143) | `DOC-PLAN.md` and `follow` as kinds; the coordinator's share against one phase | 🟢 carried as LV-P8-18 |
| LV-P4-15 update open pull requests after a hand merge | not done | L-104 worked around; #463 left to a person 3h54m00s | 🟡 carried as LV-P8-11 |
| LV-P4-16 `approve` names what it skips | not done | no P8 event cites L-83, L-84 | 🟢 carried as LV-P8-19 |
| LV-P4-17 the stale-path gate and `tmp_path` | in part: #418, #452 (L-132, L-151) | T8.05 run 2 stopped at the gate in 0m18s, on L-149 not L-86 | 🟢 carried as LV-P8-20 |
| LV-P4-18 calibrate estimates | not done | 8.1 times the estimate (P4 5.5) | 🟡 carried as LV-P8-12 |
| LV-P4-19 instruction files | not done | 62,995 bytes; first call 30k to 88k | 🟢 carried as LV-P8-21 |
| LV-P4-20 to LV-P4-27 (L-80, L-54, L-49, L-48, L-50, L-51, L-57, L-87) | in part: #480 (L-164), #442 (graphs per milestone) | the eight lessons still open or worked around | carried as LV-P8-22 to LV-P8-28, L-51 as LV-P8-13 |
| LV-P4-28 (#323) mergeable files in own worktrees | done | T8.04 and T8.07 ran in their own homes (`harness-scaffold-tickets/T8.04`, `T8.07`) | 🟢 no lever |
| LV-P4-29 (#409) integration leaves the graphs | done | integrate 1m52s a step (P4 2m35s) | 🟢 no lever |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 7 plans, each by a group approval: T8.01 at 09:11 on 2026-12-18, T8.02 to T8.04 at 18:39 and 18:40 on 2026-12-19, T8.05 at 12:58 and T8.06 at 21:57 on 2026-12-22, T8.07 at 11:18 on 2026-12-23 | 🟢 |
| Plan waits | 13h51m00s over 7 tickets | 🟡 T8.01 12h30m00s (plan 20:41 on 2026-12-17, approved 09:11 the next day); the others 7m00s to 21m00s |
| Code-review waits | 72h03m00s over 7 tickets | 🔴 T8.03 35h11m00s and T8.02 33h50m00s (from 22:34 and 23:39 on 2026-12-19, when their runs waited for the code review, to the push approvals at 09:45 and 09:29 on 2026-12-21); the others 22m00s to 1h04m00s. No event says why (open point) |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P8-06) |
| Person actions (collector) | 3 | 🟢 the code reviews of T8.01, T8.02 and T8.03 written as events |
| Push approvals | 11 events for 7 tickets | 🟡 two each for T8.03, T8.04, T8.05 and T8.07, the second after a stop for T8.03, T8.05 and T8.07 |
| Plan changes approved during runs | 1 | 🟢 T8.05 at 13:12 on 2026-12-22 |
| Hand fixes by the coordinator | 1 event | 🟡 T8.03's READMEs merged by hand at 11:46 on 2026-12-21 ([L-139](LESSONS.md#l-139)) |
| Environment stops to restart | 3 | 🔴 all T8.07 on 2026-12-23 (LV-P8-02) |
| Pull requests left to a person (`needs-person`) | 1 of 7 (#463) | 🟡 open 3h54m00s, 6 commits, merged at 21:29 on 2026-12-22 |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. Every lesson still 🔴 open or 🟡 worked around has its lever,
by ID. LV-P8-17 is already closed by a merge of the window and stays so the next report can measure it.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P8-01 | Split the suite before it passes 1200 s, as L-163's fix asks: run the tests of the touched packages and the convention tests in the fix rounds and the push run, the whole suite once per run, with more `pytest -n` workers when the heavy-work slots allow (LV-P4-01) | Verify 11h46m03s, 36 % of the agent time; verifier 45 steps, 13h50m51s, 18m28s a step (P4 10m16s). Suite in `tests-evidences/pytest.txt`: 446.26s (T8.01, 16,970 tests) to 1014.11s (T8.06, 32,997). Push runs' Verify 3h52m05s. Cap 900 s to 2700 s (#469) to 3600 s (#481) | ⏱️ up to 3h52m05s from the push runs and part of 11h46m03s · 🪙 small (3.83M) | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`check_commands.py`](../../.claude/scripts/bootstrap_harness/checks/check_commands.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Verify, [`verifier.md`](../../.claude/agents/verifier.md), TKT-6 | 🔴 |
| LV-P8-02 | Tell a verifier whose Bash call was cut from a real timeout: `checks.py` writes its verdict to a file the verifier reads back, the run resumes the same verdict instead of stopping, and the gap gets its lesson | T8.07 runs 2, 5, 7 stopped on "checks.py did not end within the Bash timeout" after verifier steps of 1m58s, 19m38s, 21m07s (`T8.07/PROGRESS.md`), against a 7200 s call; T8.07 made 8 runs | ⏱️ up to 3 runs' restarts (runs 3, 5, 6, 8) · 👤 3 restarts · 🔁 3 environment stops | S | [`verifier.md`](../../.claude/agents/verifier.md), [`ticket_verifier.py`](../../.claude/scripts/bootstrap_harness/checks/ticket_verifier.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-6, TKT-22 | 🔴 |
| LV-P8-03 | Measure the coordinator by phase and by activity: share its work by the ticket it served, tell the workflow agents' worktrees (`worktree-wf_*`) apart from the coordinator's own helpers, and compare a phase with the tickets of the same window (LV-P2-07, LV-P4-06) | 2175.62M and 104h03m36s over a window that merged 57 tickets, 7 of P8; `feature/tickets` 1886.36M, 95 % cache read; "other" 259.27M, almost all `worktree-wf_*` rows, this report's own branch among them | 📊 the phase's whole cost becomes known · 🪙 **not known** until measured | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-10, TKT-30 | 🔴 |
| LV-P8-04 | Run the convention rules and strict mypy on a test-writer's files before its hand-off, refuse a scanner of `tests/convention/` in a worker's files, and have `check_plan.py` judge entity-folder names with a tested "-es" plural ([L-90](LESSONS.md#l-90), [L-94](LESSONS.md#l-94), [L-91](LESSONS.md#l-91) 🔴; [L-84](LESSONS.md#l-84) 🟡; LV-P4-03) | Test-writer 39 fix steps over 7 tickets, 5.6 a ticket (P4 4.9); 23 of the 26 files sent back are under `tests/`; blocked rounds 13, T8.04 5 and T8.05 3 | 🔁 part of 39 fixes and 13 blocked rounds · ⏱️ part of T8.04's and T8.05's Waves | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`test-writer.md`](../../.claude/agents/test-writer.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-13, TKT-3, TKT-33 | 🔴 |
| LV-P8-05 | Plan a ticket once its prerequisites are merged, show the planner its siblings' interfaces, and have it write the interfaces a task depends on into the brief ([L-82](LESSONS.md#l-82), [L-89](LESSONS.md#l-89), 🔴 open; LV-P4-02) | 6 "Plan fixed" events for 7 plans (T8.02 to T8.07); planner 6 and `plan.py` 6 fix steps; T8.06's plan grew from 11 tasks in 4 waves to 15 in 7 before approval | 🔁 6 plan fixes · ⏱️ part of Plan's 1h39m53s | M | [`planner.md`](../../.claude/agents/planner.md), [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-3, TKT-20 | 🟡 |
| LV-P8-06 | Record the person's code review: the run that writes `Awaiting code review` names the `progress-review` skill, the next run writes its end (LV-P4-09) | Code review time **not known** for 7 of 7. Waits 72h03m00s, T8.03 35h11m00s on the critical path | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress-review`](../../.claude/skills/progress-review/SKILL.md), TKT-18, TKT-10 | 🟡 |
| LV-P8-07 | Let Verify's onto-develop check merge README-only conflicts as the gate and the finish do, give Verify an environment verdict, and follow develop when it moves under a run ([L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-81](LESSONS.md#l-81), 🔴 open; LV-P4-10) | T8.04's Verify 3 stop at 14:00 on 2026-12-21 on two READMEs, merged by its next gate at 15:10; T8.03's finish 1h53m05s and its READMEs merged by hand (L-139, #430) | 🔁 1 check stop · ⏱️ T8.04 run 3 1h06m47s, part of T8.03's Finish | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-6, TKT-25 | 🟡 |
| LV-P8-08 | Finish a safe `adopt`: refuse a `blocked_by` that is not one path, drop a block another task already fixed ([L-85](LESSONS.md#l-85), [L-88](LESSONS.md#l-88), 🔴 open; LV-P4-08) | T8.04: 2 "No task owned", K10's hand-off refused as a whole, 6 "Fixer added"; T8.06: 2 "No task owned"; adopt 4 steps | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, TKT-19 | 🟡 |
| LV-P8-09 | Run more fixed commands in one runner step, and size the outline's slices by the plan (LV-P4-11) | 258 of 643 steps, 17.71M, cache hit 47 % to 54 %; outline 69 steps for 24 ticket-runs, `outline_parts` 3 in `.claude/harness.json` | 🪙 up to 17.71M, **not known** how much · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`runner.md`](../../.claude/agents/runner.md), `.claude/harness.json`, TKT-7 | 🟡 |
| LV-P8-10 | Count a ticket's commit and publication in its saved times ([L-97](LESSONS.md#l-97), 🔴 open; LV-P4-13) | Finish 2h12m45s here may miss them; #463 open 3h54m00s after T8.05's push | 📊 the next report's figures | S | [`progress.py`](../../.claude/scripts/reports/progress.py) `timings`, TKT-10 | 🟡 |
| LV-P8-11 | After a pull request is merged by hand, update the other open pull requests' branches ([L-104](LESSONS.md#l-104), 🟡 worked around; LV-P4-15) | #463 labelled `needs-person`, 6 commits, 15 failing or cancelled check runs, open 3h54m00s | ⏱️ part of 3h54m00s | S | [`automerge.yml`](../../.github/workflows/automerge.yml), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25 | 🟡 |
| LV-P8-12 | Calibrate the ticket graph's estimates from the measured phases (LV-P4-18) | 3h59m24s estimated against 32h18m25s (8.1 times, P4 5.5) | ⏱️ better schedules | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟡 |
| LV-P8-13 | Launch runs by `scriptPath` after a workflow change, and find why T8.06 stopped on the plan view after #462 ([L-51](LESSONS.md#l-51), 🟡; LV-P4-25) | T8.06 run 2 (from 21:57:29 on 2026-12-22) stopped at 00:36 on the plan view, 4h20m after #462 (L-153) merged at 17:37; 62 harness merges in the window | 🔁 1 check stop · ⏱️ T8.06 run 3 42m13s | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟡 |
| LV-P8-14 | Name the reason an approved ticket waits to start: the start rule's refusal written as an event | T8.04 approved at 18:40 on 2026-12-19, first run at 11:08 on 2026-12-21, no event between; between runs 40h57m28s | ⏱️ up to 40h28m of wall time for one ticket · 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `check`, [`progress.py`](../../.claude/scripts/reports/progress.py) `event`, TKT-16, TKT-10 | 🟡 |
| LV-P8-15 | Let the verdict read a pytest failure's own file, never the captured DEBUG lines ([L-95](LESSONS.md#l-95), 🔴 open; LV-P4-04) | No P8 stop on DEBUG lines; #487 (L-165) routes a failure to its failing test file | 🔁 **not known** | S | `.claude/scripts/bootstrap_harness/checks/verdicts/`, TKT-19 | 🟢 |
| LV-P8-16 | Give the tests that use a real adapter as "one not built" to the ticket that builds it ([L-100](LESSONS.md#l-100), 🔴 open; LV-P4-05) | No P8 event names it | 🔁 **not known** | S | [`planner.md`](../../.claude/agents/planner.md), [`test-writer.md`](../../.claude/agents/test-writer.md), TKT-3 | 🟢 |
| LV-P8-17 | Closed by #489 ([L-167](LESSONS.md#l-167)) and #488 ([L-166](LESSONS.md#l-166)): no second run on a live ticket, a changed integrated task runs again | T8.07 runs 3 and 4 live together from 12:55:20 to 13:02:03 on 2026-12-23 | 🔁 to measure in the next report | S | TKT-16, TKT-11 | 🟢 |
| LV-P8-18 | Fix the collector: no file name or `follow` as an agent kind, a verifier row counted once, the coordinator's share against the same window's tickets (LV-P4-14) | `DOC-PLAN.md` and `follow` as kinds; two identical verifier rows in T8.07 runs 5 and 7; verifier 13h50m51s above Verify's 11h46m03s; coordinator shares of 1049 % and 144 % | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-30 | 🟢 |
| LV-P8-19 | `tickets.py approve` names every ticket it skips with its reason ([L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84), 🟡; LV-P4-16) | No P8 event cites them | 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-20 | 🟢 |
| LV-P8-20 | The stale-path gate leaves a `tmp_path` path unread ([L-86](LESSONS.md#l-86), 🟡; LV-P4-17) | Kin closed in the window: #418 (L-132), #452 (L-151); T8.05's gate stop was L-149's, not L-86's | 🔁 **not known** | S | [`stale_plan_paths.py`](../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py), TKT-3 | 🟢 |
| LV-P8-21 | Measure what the instruction files cost the agents that write no code (LV-P4-19) | 62,995 bytes, `AGENT.md` 46,403; first call 30k to 88k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P8-22 | Track a coordinator's edit outside the plan by itself ([L-80](LESSONS.md#l-80), 🟡; LV-P4-20) | T8.03's README hand merge at 11:46 on 2026-12-21 | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5 | 🟢 |
| LV-P8-23 | Start CI on `develop` after an automerge merge ([L-54](LESSONS.md#l-54), 🔴 open; LV-P4-21) | No P8 event cites it | 🔁 **not known** | M | [`automerge.yml`](../../.github/workflows/automerge.yml), TKT-15 | 🟢 |
| LV-P8-24 | Bring `develop` into `feature/tickets` as soon as a harness merge lands ([L-49](LESSONS.md#l-49), 🟡; LV-P4-22) | #480 (L-164) makes the start rule refuse a checkout without a merged prerequisite; 65 merges in the window | 🔁 **not known** | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-25 | 🟢 |
| LV-P8-25 | A scratch sub-folder of its own for each agent ([L-48](LESSONS.md#l-48), 🟡; LV-P4-23) | No P8 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P8-26 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50), 🟡; LV-P4-24) | 2 main sessions in the window; L-167 was seen "after a session restart" | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P8-27 | Draw graphs with develop's drawer ([L-57](LESSONS.md#l-57), 🟡; LV-P4-26) | #442 (L-144) draws the README graphs only when a milestone ends | 🔁 **not known** | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), TKT-29 | 🟢 |
| LV-P8-28 | Run the generated projects on the latest pnpm in CI ([L-87](LESSONS.md#l-87), 🟡; LV-P4-27) | No P8 event cites it | 🔁 **not known** | S | [`ci.yml`](../../.github/workflows/ci.yml), TKT-6 | 🟢 |

**LV-P8-01 comes first** because Verify is the one phase that grows with the code, not with the tickets: the suite
more than doubled within the phase (446.26s to 1014.11s), the check cap was raised twice to keep up, and every verify
round, fix round and push run pays it again. The next report should show a verify step well under 18m28s and Verify
under a quarter of the agent time.

**LV-P8-02** is small and stopped three runs of the phase's last ticket: a verifier that cannot hand back the verdict of
checks that may well have finished makes the person restart the run. The next report should show no environment stop
on the Bash timeout, or each one with its cause.

**LV-P8-03** comes before the next phase because the coordinator's 2175.62M is the largest token figure of the window
and cannot be put against any phase: until it is shared out by ticket and the workflow agents' worktrees are told
apart, no lever can be ranked against it. The next report should give the coordinator's share of its own phase.

**LV-P8-04** carries LV-P4-03 for the third report: the test-writers' fixes per ticket rose (4.9 to 5.6), and most
files sent back are tests. The next report should show fewer test-writer fix steps per ticket and fewer blocked rounds.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P8`, on 2026-12-23 with `origin/develop`
  at `c8875a215` (#497); GitHub **known**.
- **Coordinator:** `docs/tickets/HARNESS-WORK-P8.md`, written by
  `python3 .claude/scripts/reports/progress.py coordinator --phase P8 --write` (step 1).
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and the summary of `docs/tickets/LESSONS.md` (L-96 to
  L-167 dated in the window, read only).
- **Files read for causes:** `docs/tickets/T8.01/` to `docs/tickets/T8.07/` (`PROGRESS.md`: events, run headings,
  phase rows, step rows; `tests-evidences/pytest.txt` of each, `T8.05/tests-evidences/reused-verdict.txt`);
  [`HARNESS-EFFICIENCY-P4.md`](HARNESS-EFFICIENCY-P4.md); `.claude/harness.json` (`outline_parts`);
  [`verifier.md`](../../.claude/agents/verifier.md) (its Bash call); `git log --first-parent origin/develop` for the
  tickets merged in the window; `gh pr view 463` for its commits and labels.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, of the critical path to busy time, of Verify to the agent time; agent time and tokens per ticket; the verifier's
  time per step; the push runs' Verify sum (from each `PROGRESS.md`); the plan and run workflows' sums; the estimates'
  sum and ratios; the fixed-command kinds' steps and tokens; the planner's and reviewer's tokens per step; the
  test-writer fixes per ticket; integrate's time per step; the merges' files and lines; the approval acts and push
  approvals (events).
- **Limits:** times are local (UTC+1; git and GitHub dates converted). Token figures are rounded (k, M) by the collector.
  The sums of overall ticket time and of time between runs add tickets that overlap. The coordinator's figures cover
  the whole window, every phase's tickets included. Money is **not known** (no price list). Every timing of P8 was
  written after 2026-11-28, so the earlier double counting of tokens does not apply, and P4's figures compare. The saved
  times leave out each ticket's commit and publication ([L-97](LESSONS.md#l-97)).
