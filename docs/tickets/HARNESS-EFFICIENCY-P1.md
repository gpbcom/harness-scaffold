<div align="center">

# 🎛️ Harness efficiency: P1 Managed files and AI coding tools

**How well the ticket harness delivered phase P1, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P1-475569) ![Tickets](https://img.shields.io/badge/tickets-12%2F12%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-244.70M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 12 tickets of P1 are merged. Every pull request merged through `automerge.yml`, and the stops on a file no
> task owns fell from 8 to 2. But 11 ticket-plan runs were thrown away (2h55m42s and 37.96M tokens, 16 % of the
> phase), the scribe alone spent 26.78M tokens, and both review stops came from graphs and container READMEs. Written
> on 2026-12-06 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P1` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). It is compared with
> [the P0 report](HARNESS-EFFICIENCY-P0.md), lever by lever.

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

P1 has 12 tickets in two sprints: S04 (T1.01 to T1.05) and S05 (T1.06 to T1.12). The harness ran all 12, so unlike
P0 every figure below covers the whole phase.

| Measure | P1 | P0 (7 tickets the harness ran) | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 12 · 12 | 11 · 11 | 🟢 the phase is done |
| First ticket started | 2026-12-04 20:18:22 | 2026-12-04 00:40:32 | 🟢 |
| Last ticket merged | 2026-12-06 16:51:00 | **not known** | 🟢 known this time: every ticket has timings |
| ⏱️ Wall time (first start to last merge) | 44h32m38s | **not known** | 🟡 no event at all between 2026-12-04 23:09 (T1.03) and 2026-12-06 10:23 (T1.03). No event says why (open point) |
| Most tickets in flight at once (start to merge) | 12 | 4 | 🟡 `/issue-plan P1` started all 12 plans at 20:18 |
| Most workflow runs at once (plan or run) | 12 | 3 | 🟡 12 ticket-plan runs started between 20:18:22 and 20:18:23 ([T1.01](T1.01/PROGRESS.md) to [T1.12](T1.12/PROGRESS.md), run 1 of each), against TKT-4's "at most 8 agents run at once" (LV-P1-13) |
| Most ticket-run workflows at once | 3 | 2 | 🟢 T1.08, T1.09 and T1.12 ran together from 14:42, after #203 and #205 (L-75) |
| ⏱️ Wall time with at least one run working | 5h45m34s | 3h44m52s | 🟡 13 % of the wall time (5h45m34s of 44h32m38s) |
| ⏱️ Sum of overall ticket times | 380h19m39s | 16h40m31s | 🟡 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 11h36m07s | 5h10m56s | 🟡 58m01s per ticket (11h36m07s over 12), against 44m25s in P0 (5h10m56s over 7) |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 368h43m27s | 11h29m35s | 🔴 31.8 times the agent time (368h43m27s against 11h36m07s). Most of it is the idle gap above, summed over the 10 tickets T1.03 to T1.12 that were open across it |
| 🔁 Workflow runs | 58 (23 ticket-plan, 35 ticket-run) | 38 (11, 27) | 🔴 23 plans for 12 tickets: 11 were replaced (below) |
| 🔁 Runs per ticket | 4.8 | 5.4 | 🟡 lower than P0, still above the 3 of a plan, a run and a push run |
| 🪙 Tokens | 244.70M | 113.14M | 🟡 20.39M per ticket (244.70M over 12), against 16.16M (113.14M over 7). S05 holds 187.66M (7 tickets), S04 57.04M (5 tickets) |
| Critical path by agent time | T1.05 → T1.07 → T1.09 → T1.11 = 5h06m45s | 2h33m50s | 🟡 89 % of the busy wall time (5h06m45s of 5h45m34s): the S05 chain held the phase once the person was there |

```mermaid
pie showData title 🪙 Tokens by model, P1 (millions)
    "🔵 sonnet (workers)" : 91.98
    "🟢 haiku (documents, fixed commands)" : 76.69
    "🟣 opus (planner, reviewer)" : 76.04
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P0 | Verdict |
| --- | --- | --- | --- |
| ticket-plan · Plan | 4h30m27s | 1h43m12s | 🔴 39 % of the agent time (4h30m27s of 11h36m07s, P0 33 %). 25 planner steps for 12 tickets. The 11 replaced plan runs are 2h55m42s of the plan workflows' time (below) |
| ticket-run · Waves | 2h10m15s | 1h23m02s | 🟢 18 ❌ steps, T1.10 6 of them |
| ticket-plan · Write | 1h44m49s | 28m35s | 🔴 the scribe copies `PLAN.md` from the planner's graph: 41 steps and 1h30m48s (LV-P1-04) |
| ticket-run · Review | 1h17m53s | 34m54s | 🟡 14 full reviews and 13 confirm rounds, 2 review stops |
| ticket-run · Verify | 55m32s | 29m22s | 🟢 the verifier waits on `checks.py`: 51 steps, 1h08m41s, 10k output tokens |
| ticket-run · Finish | 24m41s | 12m22s | 🟢 |
| ticket-run · Gate | 13m05s | 10m19s | 🟢 |
| ticket-plan · Ticket | 14m44s | 6m58s | 🟢 |
| ticket-plan · Check | 2m02s | 0m44s | 🟢 |

The plan workflows add up to 6h32m02s (Plan + Write + Ticket + Check) and the run workflows to 5h01m26s: planning
took more agent time than building.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P1 (seconds)
    "ticket-plan · Plan" : 16227
    "ticket-run · Waves" : 7815
    "ticket-plan · Write" : 6289
    "ticket-run · Review" : 4673
    "ticket-run · Verify" : 3332
    "ticket-run · Finish" : 1481
    "ticket-plan · Ticket" : 884
    "ticket-run · Gate" : 785
    "ticket-plan · Check" : 122
```

**By agent kind** (the collector's agent-kind table): 🟣 planner 4h47m07s, 🟢 scribe 1h30m48s, 🔵 implementer
1h27m49s, 🔵 test-writer 1h24m43s, 🟢 verifier 1h08m41s, 🟣 reviewer 45m28s, 🟢 doc-writer 31m09s, 🟢 integrate
19m24s, 🟢 runner 18m15s, 🔵 explainer 15m29s, 🔵 ticket-writer 13m03s, 🟢 outline 9m03s, 🟢 events 3m33s, 🟢 timings
0m45s, 🟢 adopt 0m39s, 🔵 integrator 0m16s, 🟢 event 0m06s.

**The replaced plans** (run headings of each `PROGRESS.md`, summed here):

- **Planned before their prerequisites merged.** `/issue-plan P1` planned all 12 tickets at once on 2026-12-04
  20:18, S05 with S04, as [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md) step 2 plans "every ticket of the
  group in state no plan". The seven S05 plans of that evening (T1.06 to T1.12, run 1) were never approved. All seven
  were planned again on 2026-12-06 from 11:15, after the last S04 ticket (T1.04, #196) had merged at 10:59. That
  costs 1h53m14s (14m28s + 14m20s + 14m06s + 10m15s + 19m10s + 22m31s + 18m24s) and 23.06M tokens (3.00M + 3.35M +
  2.36M + 2.61M + 4.20M + 4.11M + 3.43M). No event says why they were planned again (open point). The same staleness
  hit S04 itself: at 22:21, T1.02 and T1.03 needed a plan change for `src/hscaffold/models/managed/README.md`, which
  T1.01 had just merged (LV-P1-01).
- **Planned a third time.** T1.07, T1.09 and T1.12 were planned again at 11:46, three minutes after #198 merged at
  11:43 (the adapters register under `hscaffold.ai-tools`). No event names the cause (open point). T1.11 was planned
  again at 15:22 because its TICKET.md took over the three adapters' registration (event of 14:17). The four second
  plans replaced: 1h02m28s (14m41s + 17m57s + 15m06s + 14m44s) and 14.90M (2.96M + 5.37M + 2.87M + 3.70M).
- **In all:** 11 replaced plan runs, 2h55m42s and 37.96M tokens, 16 % of 244.70M.

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P1 ticket is size M,
estimated at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T1.11](T1.11/PROGRESS.md) Settings of each AI coding tool | 1h48m19s | 3.2 | 44h27m44s | 42h39m24s | 7 | 🔴 three plans (22m31s, 15m06s, 17m00s), 23 tasks, a wave-1 stop, a second run after K23 was added at code review |
| [T1.07](T1.07/PROGRESS.md) Codex adapter | 1h35m06s | 2.8 | 42h11m29s | 40h36m23s | 6 | 🔴 three plans, the third 31m37s. Code review moved `_version`, `_tier_models` and `forbidden_actions` into `AiToolAdapter` (14:10), a second run |
| [T1.12](T1.12/PROGRESS.md) Antigravity CLI adapter | 1h27m56s | 2.6 | 42h49m29s | 41h21m33s | 5 | 🟡 three plans, the third 35m45s |
| [T1.10](T1.10/PROGRESS.md) `upgrade`, `uninstall` and `doctor` | 1h24m11s | 2.5 | 41h26m04s | 40h01m53s | 6 | 🔴 the largest ticket in tokens (40.33M), 4 blocked rounds, a wave stop, a review stop |
| [T1.09](T1.09/PROGRESS.md) Cursor adapter | 1h07m36s | 2.0 | 42h52m16s | 41h44m40s | 6 | 🟡 three plans, a wave stop on `src/hscaffold/adapters/ai/README.md` |
| [T1.08](T1.08/PROGRESS.md) Gemini CLI adapter | 58m24s | 1.7 | 42h56m37s | 41h58m12s | 5 | 🔴 36 graphs adopted, a hand-off refused as a whole twice, a review stop |
| [T1.06](T1.06/PROGRESS.md) Claude Code adapter | 54m49s | 1.6 | 40h56m33s | 40h01m43s | 6 | 🟡 a wave stop (uv_build refused the group), red Freeze checks after the push |
| [T1.05](T1.05/PROGRESS.md) Adapter interface | 35m44s | 1.0 | 1h44m44s | 1h09m00s | 4 | 🟢 one check stop, fixed in 6m |
| [T1.02](T1.02/PROGRESS.md) Manifest of managed files | 33m20s | 1.0 | 2h29m09s | 1h55m49s | 4 | 🟢 |
| [T1.03](T1.03/PROGRESS.md) Overrides folder | 27m58s | 0.8 | 38h06m43s | 37h38m44s | 3 | 🟡 agent time fine, its code review waited 35h15m00s across the idle gap |
| [T1.04](T1.04/PROGRESS.md) Drift check | 22m52s | 0.7 | 38h36m24s | 38h13m31s | 3 | 🟡 agent time fine, run only on 2026-12-06 |
| [T1.01](T1.01/PROGRESS.md) Template rendering | 19m52s | 0.6 | 1h42m27s | 1h22m35s | 3 | 🟢 |

- **Estimates against measures:** 12 × 34m12s = 6h50m24s estimated against 11h36m07s measured, 1.7 times more. S04
  ran at 0.6 to 1.0 times the estimate and S05 at 1.6 to 3.2, its replaced plans included. The graph's `calibration`
  block is still the one copied in T0.04, from 25 tickets of the source project (LV-P0-12 not done, LV-P1-11).
- **Critical path against wall time:** 5h06m45s of agent time against 5h45m34s with a run working. Once the person
  was there, the S05 chain bound the phase, not the agents' parallelism.

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P0) | Cache hit (P0) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 1.72M | 11.59M | 78.65M | 91.98M | 38 % (48 %) | 87 % (87 %) | 🟢 |
| 🟢 haiku | documents, fixed commands | 2.52M | 19.87M | 54.26M | 76.69M | 31 % (32 %) | 73 % (68 %) | 🟡 the cheapest tier still writes the most cache (19.87M), and the scribe is 26.78M of its total |
| 🟣 opus | planner, reviewer | 2.50M | 5.74M | 67.79M | 76.04M | 31 % (20 %) | 92 % (90 %) | 🟡 the share of the dearest tier rose by 11 points. Planner 45.90M over 25 steps (1.84M a step, P0 1.11M), reviewer 30.12M over 27 (1.12M, P0 0.80M) |

Input tokens are 0k for every model (rounded). Cost in money is **not known**: the repository holds no price list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| planner | 🟣 opus | 25 | 0 | 2 | 45.90M | 19 % | 92 % | 949k |
| test-writer | 🔵 sonnet | 100 | 2 | 30 | 38.75M | 16 % | 87 % | 107k |
| implementer | 🔵 sonnet | 75 | 13 | 4 | 38.12M | 16 % | 90 % | 107k |
| reviewer | 🟣 opus | 27 | 0 | 0 | 30.12M | 12 % | 93 % | 111k |
| scribe | 🟢 haiku | 41 | 0 | 2 | 26.78M | 11 % | 80 % | 148k |
| doc-writer | 🟢 haiku | 34 | 3 | 13 | 20.58M | 8 % | 90 % | 120k |
| runner | 🟢 haiku | 135 | 0 | 0 | 8.58M | 4 % | 53 % | 61k |
| ticket-writer | 🔵 sonnet | 25 | 0 | 2 | 8.47M | 3 % | 84 % | 112k |
| outline | 🟢 haiku | 99 | 0 | 0 | 6.27M | 3 % | 52 % | 62k |
| explainer | 🔵 sonnet | 15 | 0 | 0 | 6.19M | 3 % | 83 % | 68k |
| integrate | 🟢 haiku | 97 | 0 | 0 | 6.10M | 2 % | 52 % | 61k |
| verifier | 🟢 haiku | 51 | 0 | 0 | 4.46M | 2 % | 74 % | 66k |
| events | 🟢 haiku | 33 | 0 | 0 | 2.17M | 1 % | 52 % | 62k |
| timings | 🟢 haiku | 14 | 0 | 0 | 877k | 0 % | 53 % | 62k |
| adopt | 🟢 haiku | 8 | 0 | 0 | 510k | 0 % | 53 % | 61k |
| integrator | 🔵 sonnet | 12 | 0 | 0 | 359k | 0 % | 4 % | 32k |
| event | 🟢 haiku | 2 | 0 | 0 | 122k | 0 % | 52 % | 61k |

- 🔴 **The scribe** grew from 20 steps and 7.36M in P0 to 41 steps and 26.78M (11 % of the phase, 1.76M output), the
  fifth kind by tokens. It writes `PLAN.md` from a graph the planner already produced (LV-P0-10 not done, LV-P1-04).
- 🟡 **Fixed commands:** the seven haiku kinds that only run a command (outline, runner, integrate, events, timings,
  adopt, event) made 388 of the 793 steps (49 %) and spent 24.63M tokens (6.27M + 8.58M + 6.10M + 2.17M + 877k +
  510k + 122k), 10 % of 244.70M (P0: 257 steps, 15.95M, 14 %), at a cache hit of 52 % to 53 %. The outline is 99
  steps: still three per ticket-run, since [`ticket-run.js`](../../.claude/workflows/ticket-run.js) keeps
  `OUTLINE_PARTS = 3` (line 708), while P1's largest plan had 23 tasks (LV-P0-05 and LV-P0-06 not done, LV-P1-06,
  LV-P1-07).
- 🔵 The `integrator` kind still runs on sonnet (12 steps, 359k, 4 % cache hit) for `finish`, a fixed command TKT-7
  gives to haiku. Its share is too small to rank.

**By ticket:**

| Ticket | 🪙 Tokens | Tasks · waves | Verdict |
| --- | --- | --- | --- |
| T1.10 | 40.33M | 19 · 6 | 🔴 its first run alone is 19.35M (6 ❌ implementer steps, 4 blocked rounds), plus two plans (4.20M + 4.68M) |
| T1.11 | 36.69M | 23 · 5 | 🔴 three plans (4.11M + 2.87M + 3.91M) and a second build run after K23 (4.58M) |
| T1.12 | 25.61M | 15 · 5 | 🟡 three plans: 13.78M (3.43M + 3.70M + 6.65M) of its 25.61M |
| T1.09 | 23.69M | 10 · 4 | 🟡 three plans: 14.15M (2.61M + 5.37M + 6.17M) of its 23.69M |
| T1.07 | 23.60M | 14 · 7 | 🟡 three plans: 10.30M (3.35M + 2.96M + 3.99M) |
| T1.08 | 19.34M | 10 · 4 | 🟡 two plans (2.36M + 3.64M); its first run 11.20M |
| T1.06 | 18.40M | 9 · 5 | 🟡 two plans (3.00M + 3.54M) |
| T1.02 | 13.00M | 9 · 6 | 🟢 |
| T1.05 | 12.79M | 10 · 5 | 🟢 |
| T1.03 | 11.69M | 7 · 5 | 🟢 |
| T1.04 | 10.02M | 12 · 5 | 🟢 |
| T1.01 | 9.54M | 8 · 4 | 🟢 |

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,496 bytes), `AGENT.md` (46,210 bytes, up from 44,649
in P0) and `.claude/rules/tickets.md` (11,291 bytes): 61,997 bytes in all (P0 60,436), 75 % of it `AGENT.md`. A step's
first call costs 29k tokens at the smallest, 31k at the median of the tickets' medians and 182k at the largest, over 12
tickets (P0: 28k, 30k, 113k over 7). The smallest fixed-command step is 61k or 62k, about two first calls (LV-P0-13
not done, LV-P1-12).

**The coordinator** ([`HARNESS-WORK-P1.md`](HARNESS-WORK-P1.md)): 39 main sessions and 0 helper agents, 7h17m27s
active and 80.31M tokens (P0: 28 sessions, 4h15m33s, 48.13M). The tickets' branch took 5h34m55s and 57.41M, 23 % of
the phase's ticket tokens (P0 40 %), or 4.78M per ticket (57.41M over 12, P0 6.50M over 7). Other branches took
1h42m32s and 22.90M, `develop` 20.80M of it. With the workflows' 244.70M, the phase cost 325.01M tokens (P0 161.27M).

- 🟡 **Harness branches: 0m00s and 0k.** Yet six harness, conventions, specification and roadmap pull requests merged
  during the window (#192, #197, #198, #199, #203, #205). Where that work was recorded is **not known**, as is what
  the 20.80M on `develop` went to (open point, LV-P1-09).
- 🟡 The table lists ten `worktree-wf_*` branches with tokens (576k + 345k + 268k + 222k + 172k + 122k + 107k + 101k +
  97k + 85k = 2.10M) as main sessions of the coordinator. Their names are the workflows' worktrees. Whether they are
  also counted in the tickets' timings is **not known** (LV-P1-09).

## 🔁 Rework

| Measure | P1 | P0 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 12 / 40 | 6 / 22 | 🟡 T1.05 3/5, T1.02 2/4, and one each for T1.04 and T1.07 to T1.12. All converged |
| ❌ Check stops · environment stops | 1 · 0 | 0 · 0 | 🟢 T1.05's `test_exception_catalog.py`, which no task owned, given to K03 and fixed in 6 minutes (21:12 to 21:18) |
| 🔁 Blocked rounds (files sent back, TKT-19) | 9 (12 files) | 9 (11) | 🟡 T1.10 alone 4 (6 files: test files and `tests/lifecycle/commands/helpers.py`) |
| ❌ Wave stops | 4 | 6 | 🟡 T1.06 (K08: uv_build refused the group `hscaffold.ai-tools`), T1.09 (`src/hscaffold/adapters/ai/README.md`, no task of the plan owns it), T1.10 (`pyproject.toml`, no task of the plan owns it), T1.11 (K07 not done after its file was adopted) |
| ➕ Files no task owned, adopted by `ticket_tree.py adopt` (L-71) | 41 events | none (new in P1) | 🟡 T1.05 1, T1.06 2, T1.11 2, and T1.08 36: graphs of folders T1.08 does not change (below) |
| ❌ Hand-offs refused as a whole | 2 (T1.08 K10) | 2 (T0.09 K16) | 🟡 new out-of-scope paths (graphs of other folders), which L-69's fix still refuses by design |
| 🔁 Retries | 12 | 8 | 🟡 T1.10 4, T1.06 2, T1.11 2, T1.01, T1.02, T1.05 and T1.12 1 each |
| ❌ Failed steps | 18 of 793 | 24 of 508 | 🟢 implementer 13 of 75, doc-writer 3 of 34, test-writer 2 of 100. T1.10 6, T1.06 3, T1.11 3 |
| 🔁 Fix steps | 53 | 36 | 🟡 test-writer 30, doc-writer 13, implementer 4, planner 2 (the L-72 fix round: T1.09 and T1.12 "Plan fixed"), scribe 2, ticket-writer 2 |
| Review rounds full / confirm | 14 / 13 | 7 / 6 | 🟡 T1.07 and T1.11 had two full reviews, because a code review added work and a second run |
| Blocking findings | 21 | 10 | 🟡 T1.10 6, T1.08 5, T1.03 3, T1.01 2, T1.11 2, T1.02, T1.06 and T1.07 1 each |
| ❌ Review stops | 2 | 0 | 🔴 T1.08 and T1.10, each after 3 confirm rounds, on a README and a graph (below) |
| 🔁 Plan changes | 10 | 4 | 🟡 plus the 11 replaced plans. Shared changes came in batches: the `ai_tools` group (4 plans at 13:35), the base `AiToolAdapter` (3 plans at 14:12), the parallel areas of #203 (3 plans at 14:17) |
| 🔜 Follow-ups (harness) | 85 (0) | 51 (1) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 38 | 6 | 🟡 T1.09 9, T1.05 7, T1.12 6, T1.04 5, T1.01 4. T1.11's 15 assumptions are in its `PLAN.md` and the collector counts 0 for it (LV-P1-10) |
| Evidence files | 131 | 81 | 🟢 |
| ❌ Pull requests with a failing check run | 4 of 9 (#193, #201, #204, #206) | 4 of 8 | 🟡 two only cancelled (#193 and #206, cancelled=2, no failure). Two real: #201 (the Freeze failures of #200) and #204 |

**What the events say:**

- **Graphs and container READMEs (three of the seven stops: 4 wave, 2 review, 1 check).** T1.03's review was blocked on four derived graph files
  of `src/hscaffold/` and `src/hscaffold/models/` (K07 retried once). In T1.08, K10's fix round redrew 36 graphs of
  18 folders the ticket does not change (`packs/*`, `adapters/git/*`, `adapters/pm/*`, `credentials`, `modules/*`,
  `orchestrator`). `adopt` gave them to K10 with no approval, and integrate then refused K10's hand-off as a whole,
  twice. T1.08's own follow-up says "none of them is modified ... and this plan change was not approved by the
  person". T1.08's review then stopped on `src/hscaffold/adapters/ai/README.md`, which no task owned. T1.09's wave 4
  stopped on the same README. T1.10's review stopped because `src/hscaffold/modules/lifecycle/.graphify/` was not
  tracked by the ticket's state ([`T1.10/REVIEW.md`](T1.10/REVIEW.md)). In each case the coordinator settled the
  shared README by hand: it went to T1.12, and T1.11 names the other adapters (LV-P1-03).
- **Stops on a file no task owns: 2, against 8 in P0.** T1.09 (`ai/README.md`) and T1.10 (`pyproject.toml`; the plan change
  that followed made K16 wait: "K16 runs after T1.06 registers claude-code"). The other files no task owned were adopted
  and did not stop the run (#190, L-71).
- **CI after the push.** #200 (T1.06, on `feature/tickets`) failed Freeze on macOS, Ubuntu and Windows, because
  setuptools refuses the entry-point group `hscaffold.ai-tools` ([#201](https://github.com/gpbcom/harness-scaffold/pull/201)'s
  description). The fix went through a separate branch, `feature/T1.06-entry-point-groups` (#201), not through
  `ticket_tree.py fixup` (L-70); why is **not known**. It reversed #198's group name and changed four plans at 13:35.
  #204 (T1.07) failed on `windows-latest · Python 3.11` and took a second commit, "T1.07: the version tests run their
  stand-in tool on Windows too". `lessons.py list` holds neither gap (LV-P1-05).
- **Code review adding work.** T1.07's code review moved three members into `AiToolAdapter` (14:10), which amended
  T1.08's, T1.09's and T1.12's plans (14:12). T1.11's code review added K23 (16:24) and a second build run. T1.04's
  person review regrouped its folders (10:48), the gap L-73 then closed with a convention rule (#197).

## 🧱 Harness gaps met during the phase

**Harness, CI and fix merges between P0 and P1** (`git log --first-parent origin/develop`, local time, after #182,
the last P0 ticket, and before P1's first start at 20:18). The collector does not list these, because they precede
P1's window. Files and lines come from `git diff --shortstat` of each merge:

| PR | Merged | Files · lines (+/−) | What it closed | Rule · lesson · P0 lever |
| --- | --- | --- | --- | --- |
| [#183](https://github.com/gpbcom/harness-scaffold/pull/183), [#184](https://github.com/gpbcom/harness-scaffold/pull/184) | 2026-12-04 17:55, 17:59 | 2 · +381, 1 · +5 −4 | The P0 report and its open points | TKT-30 |
| [#185](https://github.com/gpbcom/harness-scaffold/pull/185) | 2026-12-04 18:30 | 11 · +310 −5 | A workflow run dies with its session's process | TKT-9, TKT-16 · [L-66](LESSONS.md#l-66) |
| [#187](https://github.com/gpbcom/harness-scaffold/pull/187) | 2026-12-04 18:47 | 4 · +67 −5 | `checks.py` runs pytest with GitHub Actions' variables | TKT-6 · [L-67](LESSONS.md#l-67) · LV-P0-04 |
| [#188](https://github.com/gpbcom/harness-scaffold/pull/188) | 2026-12-04 19:03 | 12 · +320 −42 | Blame only a failure's own files, send another task's file to its owner | TKT-6, TKT-19 · [L-68](LESSONS.md#l-68), [L-69](LESSONS.md#l-69) · LV-P0-03 |
| [#186](https://github.com/gpbcom/harness-scaffold/pull/186) | 2026-12-04 19:07 | 28 · +16112 −16934 | One class and one file per entity | TKT-33 · LV-P0-01 |
| [#189](https://github.com/gpbcom/harness-scaffold/pull/189) | 2026-12-04 19:32 | 11 · +288 −13 | `ticket_tree.py fixup` for a finished ticket's red pull request | TKT-5, TKT-15 · [L-70](LESSONS.md#l-70) |
| [#190](https://github.com/gpbcom/harness-scaffold/pull/190) | 2026-12-04 19:58 | 15 · +656 −27 | Shared files get their owner in the plan, and a file no task owns goes to the task it blocks | TKT-4, TKT-19 · [L-71](LESSONS.md#l-71) · LV-P0-02 |
| [#191](https://github.com/gpbcom/harness-scaffold/pull/191) | 2026-12-04 20:17 | 22 · +14814 −14432 | Five rules kept by review get their scanner and broken fixture | TKT-33 · LV-P0-01 |

**Merges during the phase's window** (the collector's table for the harness merges, git for the others). The
collector lists no ticket waiting for any of them:

| PR | Kind | Merged | Files · lines | First commit to merge | What it closed | Rule · lesson |
| --- | --- | --- | --- | --- | --- | --- |
| [#192](https://github.com/gpbcom/harness-scaffold/pull/192) | harness | 2026-12-04 20:58 | 7 · 285 | 6m00s | A plan `check_plan.py` refuses goes back to the planner (T1.08's first plan had 8 problems) | TKT-3 · [L-72](LESSONS.md#l-72) |
| [#197](https://github.com/gpbcom/harness-scaffold/pull/197) | conventions (models) | 2026-12-06 11:11 | 25 · +154 −54 (git) | not known | One manifests folder with entries, and the sibling-folders rule, after T1.04's code review | TKT-33 · [L-73](LESSONS.md#l-73) |
| [#198](https://github.com/gpbcom/harness-scaffold/pull/198) | specification | 2026-12-06 11:43 | 2 · +2 −2 (git) | not known | The AI tool adapters register under `hscaffold.ai-tools`, reversed by #201 | no lesson |
| [#199](https://github.com/gpbcom/harness-scaffold/pull/199) | harness | 2026-12-06 12:37 | 3 · 75 | 3m00s | A product task's `.claude/` and `.github/` paths are what it generates (T1.06's run gate) | TKT-3 · [L-74](LESSONS.md#l-74) |
| [#203](https://github.com/gpbcom/harness-scaffold/pull/203) | roadmap | 2026-12-06 14:19 | 2 · +18 −11 (git) | not known | Gemini CLI, Cursor and Antigravity CLI adapters in parallel, their areas narrowed | no lesson |
| [#205](https://github.com/gpbcom/harness-scaffold/pull/205) | harness | 2026-12-06 14:40 | 6 · 75 | 4m00s | One adapter's tests folder is an area of its own | TKT-16 · [L-75](LESSONS.md#l-75) |

No harness merge came after the phase: #207 (T1.11) is the last first-parent merge of `origin/develop`. One
conventions change still came during the phase (#197), against six in P0.

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list`):

| Lesson | Problem | Status | Seen |
| --- | --- | --- | --- |
| [L-72](LESSONS.md#l-72) | A plan `check_plan.py` refuses is left as it is, and shown as planned | 🟢 Closed (#192) | T1.08, `/issue-plan P1` |
| [L-73](LESSONS.md#l-73) | Files of one entity spread over sibling folders passed every check | 🟢 Closed (#197) | T1.02, T1.04 |
| [L-74](LESSONS.md#l-74) | The run gate read the harness files an adapter generates as stale paths of this repository | 🟢 Closed (#199) | T1.06 |
| [L-75](LESSONS.md#l-75) | The start rule cut every tests area to its first folder, so two adapters could never run at once | 🟢 Closed (#205) | T1.08, T1.09, T1.12 |

Every lesson of the window is closed with a test. L-66 to L-71 (2026-12-04) were met in P0 and closed between the
phases (above). Still 🔴 open or 🟡 worked around from earlier windows, and ranked below:
[L-48](LESSONS.md#l-48), [L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51),
[L-54](LESSONS.md#l-54) and [L-57](LESSONS.md#l-57).

Four gaps met in P1 have no lesson: the plans written before their prerequisites merged, the 36 graphs adopted and
refused in T1.08, the setuptools entry-point name (#200) and the Windows stand-in tool (#204).

**What each P0 lever changed:**

| P0 lever | Done by | Measured in P1 | Verdict |
| --- | --- | --- | --- |
| LV-P0-01 conventions before P1 | #186, #191 | 1 conventions PR during the phase (#197, L-73), against 6. The re-plans of P1 had other causes (above) | 🟢 |
| LV-P0-02 owners for shared files | #190 (L-71) | stops on a file no task owns: 2, against 8. 41 adoptions, but T1.08's 36 were unchanged graphs adopted without approval | 🟢 closed, side effect in LV-P1-03 |
| LV-P0-03 keep a hand-off's in-scope part | #188 (L-69) | no hand fix of a refused patch. T1.08 K10 was still refused as a whole twice, on new out-of-scope paths | 🟡 |
| LV-P0-04 checks under CI's conditions | #187 (L-67) | the help-text failures of T0.05 and T0.09 did not come back. Two new CI-only failures (#200 Freeze, #204 Windows) | 🟡 carried as LV-P1-05 |
| LV-P0-05 outline slices | not done | outline 99 steps, 6.27M | carried as LV-P1-07 |
| LV-P0-06 fixed commands in one step | not done | 388 steps, 24.63M | carried as LV-P1-06 |
| LV-P0-07 develop into `feature/tickets` (L-49) | not done | 🟡 still worked around | carried as LV-P1-15 |
| LV-P0-08 coordinator by activity | not done | 80.31M by branch only, harness branches 0m00s | carried as LV-P1-09 |
| LV-P0-09 record the person's code review | not done | code review time **not known** for 12 of 12 | carried as LV-P1-08 |
| LV-P0-10 PLAN.md written by `plan.py` | not done | scribe 41 steps, 26.78M, 1h30m48s | carried as LV-P1-04, raised to 🔴 |
| LV-P0-11 collector fixes | in part | wall time known (every ticket has timings). Cancelled runs still listed as failing (#193, #206) | carried as LV-P1-10 |
| LV-P0-12 calibrate estimates | not done | 1.7 times the estimate | carried as LV-P1-11 |
| LV-P0-13 instruction files | not done | 61,997 bytes, first call up to 182k | carried as LV-P1-12 |
| LV-P0-14 to LV-P0-18 (L-54, L-57, L-48, L-50, L-51) | not done | lessons still 🔴 or 🟡, L-57 met in T1.03, T1.08, T1.10 | carried as LV-P1-14, LV-P1-03, LV-P1-16, LV-P1-17 and LV-P1-18 |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 3 acts for 12 tickets | 🟢 group approval of T1.01 to T1.05 (2026-12-04 20:46) and of T1.06 to T1.10 and T1.12 (2026-12-06 12:28), T1.11 alone (15:40) |
| Plan waits | 240h58m00s over 11 tickets | 🔴 T1.06 to T1.12 each about 39h56m, counted from the replaced plans of 2026-12-04. From their second plan to approval it was about an hour (T1.06: plan at 11:28, approval at 12:28). S04: 12m00s to 21m00s. T1.11: **not known** |
| Code-review waits | 38h26m00s over 12 tickets | 🟡 T1.03 35h15m00s across the idle gap, T1.01 1h04m00s, T1.05 44m00s. The others 3m00s to 24m00s |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P0-09 not done) |
| Code reviews delegated | 2 of 12 | 🟡 T1.06 and T1.10: "Code reviewed by Claude at the owner's request". The collector has no column for it |
| Person actions (collector) | 1 | 🟢 T1.04 at 10:53: "Code reviewed and push approved by the person (with the drift layout merged; manifests to follow on its own branch)" |
| Hand fixes by the main session | 4 events | 🟡 T1.02 22:46 (a README section restored), T1.03 10:23 (a README sentence), T1.04 10:48 (folders regrouped at the person's request), T1.09 11:34 (interfaces copied into briefs after a failed plan check). Plus T1.02's and T1.04's plans amended before approval at 20:46 |
| Plan changes and amendments by the owner | 10 plan changes (collector) | 🟡 most in batches across sibling tickets, settled by the coordinator (above) |
| Decisions taken during the phase | entry-point groups in snake case (D38 updated in #201), shared README ownership, adapters in parallel (#203) | 🟡 #198's name was reversed by #201 within the phase |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |
| Pull requests merged outside `automerge.yml` | 0 | 🟢 every ticket pull request merged by `app/github-actions`, none left to a person |
| Pushes approved | 12 of 12 | 🟢 |

The person's reviews still found what no check did. T1.04's split folders became L-73 and a convention rule (#197).
T1.07's duplicated members moved into the base class. T1.11's code review added K23.

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. No harness merge came after the phase, so no lever below is
closed yet.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P1-01 | `/issue-plan` of a phase plans only the tickets whose prerequisites are done, and plans the next sprint when its prerequisites merge (or marks those plans stale) | 7 S05 plans of 2026-12-04 never approved and all planned again on 2026-12-06 from 11:15: 1h53m14s, 23.06M. 4 more replaced plans: 1h02m28s, 14.90M. 11 replaced runs in all, 2h55m42s and 37.96M (16 % of 244.70M). Plan waits of about 39h56m for 7 tickets counted from those plans. T1.02 and T1.03 plan changes at 22:21 for a README T1.01 had merged. [`issue-plan` SKILL.md](../../.claude/skills/issue-plan/SKILL.md) step 2 | ⏱️ up to 2h55m42s of agent time · 🪙 up to 37.96M · 🔁 up to 11 plan runs | M | [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), `tickets.py resolve` and `approve`, TKT-20, TKT-3 | 🔴 |
| LV-P1-02 | Settle the questions an epic's sibling tickets share before planning them, and give the planner the open plans of its siblings: the entry-point group name, the base class's members | `ai_tools` group: #198 then #201, 4 plans changed at 13:35, #200 red on 3 Freeze jobs. Members moved into `AiToolAdapter` at T1.07's code review, 3 plans amended at 14:12. T1.07, T1.09, T1.12 planned a third time at 11:46, 3 minutes after #198 (cause not known). Plan changes 10, against 4 | 🔁 up to 7 plan amendments · ⏱️ part of T1.07's second run (13m51s) · 🪙 **not known** | M | [`planner.md`](../../.claude/agents/planner.md), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), TKT-3, TKT-8 | 🔴 |
| LV-P1-03 | Graphs are derived files of their own folder: `readmes.py graph` draws only the task's folders, `adopt` never takes a graph or README of a folder the ticket does not change, a new `.graphify/` is tracked with its README, and a container README two tickets touch gets one owner in the start rule. Covers [L-57](LESSONS.md#l-57) (🟡 worked around) | T1.08: 36 graphs of 18 unchanged folders adopted without approval, K10 refused as a whole twice, review stop after 3 confirm rounds. T1.09: wave stop on `adapters/ai/README.md`. T1.10: review stop after 3 confirm rounds on an untracked `.graphify/`. T1.03: 4 derived graphs blocked K07. 3 of the 7 stops of the phase | 🔁 up to 3 stops and 2 refused hand-offs · ⏱️ T1.08 run 4 (3m32s) and T1.10 run 5 (3m21s) · 🪙 up to 3.40M (1.65M + 1.75M) | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, [`doc-writer.md`](../../.claude/agents/doc-writer.md), `tickets.py check`, TKT-29, TKT-19, TKT-16 | 🔴 |
| LV-P1-04 | Let `plan.py` write `PLAN.md` from the planner's graph instead of the scribe copying it (LV-P0-10, raised) | scribe: 41 steps, 1h30m48s, 26.78M (11 %), 1.76M output, against 20 steps and 7.36M in P0. ticket-plan · Write 1h44m49s | ⏱️ up to 1h44m49s · 🪙 up to 26.78M, **not known** how much | M | [`scribe.md`](../../.claude/agents/scribe.md), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), `plan.py`, TKT-3 | 🔴 |
| LV-P1-05 | Add to `checks.py` what CI's Freeze job checks locally (the entry points validated by setuptools, the wheel built), and record the two CI-only gaps as lessons (TKT-22) | #200: Freeze failed on 3 OS (`hscaffold.ai-tools` refused), fixed by a separate branch, #201, not `ticket_tree.py fixup`. #204: `windows-latest · Python 3.11` failed, fix commit. No lesson in `LESSONS.md` | 🔁 2 fix commits · ⏱️ #200's 24 minutes open, #204's 11m00s | S | [`checks.py`](../../.claude/scripts/tickets/checks.py), `LESSONS.md`, TKT-6, TKT-22 | 🟡 |
| LV-P1-06 | Run more fixed commands in one runner step, as TKT-7 asks of each gate (LV-P0-06) | outline 99, runner 135, integrate 97, events 33, timings 14, adopt 8, event 2: 388 of 793 steps, 24.63M, cache hit 52 % to 53 %. Smallest step 61k against a 29k first call | 🪙 up to 24.63M, **not known** how much · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), [`runner.md`](../../.claude/agents/runner.md), TKT-7 | 🟡 |
| LV-P1-07 | Size the outline's slices by the plan: one `plan.py outline` call below a task count (LV-P0-05) | outline: 99 steps, 6.27M, 52 % cache hit. `OUTLINE_PARTS = 3` (`ticket-run.js` line 708). Largest P1 plan: 23 tasks | 🪙 about 4.18M (66 of 99 steps at the 63k average) · ⏱️ small | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), `plan.py outline`, TKT-7 | 🟡 |
| LV-P1-08 | Record the person's code review: the run that writes `Awaiting code review` prints the `progress.py review` command, and the next run writes its end. Record a review delegated to Claude as such (LV-P0-09) | Code review time **not known** for 12 of 12. Code-review waits 38h26m00s. T1.06 and T1.10 reviewed by Claude at the owner's request, in no column | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress.py`](../../.claude/scripts/reports/progress.py), TKT-18, TKT-10 | 🟡 |
| LV-P1-09 | `progress.py coordinator` finds the harness work wherever it was done, splits the coordinator's tokens by activity, and keeps the workflows' worktrees out of the main sessions (LV-P0-08) | harness branches 0m00s, though #192, #197, #198, #199, #203 and #205 merged in the window. `develop` 20.80M, cause **not known**. Ten `worktree-wf_*` branches, 2.10M, counted as main sessions ([`HARNESS-WORK-P1.md`](HARNESS-WORK-P1.md)) | 🪙 **not known** until measured | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, TKT-9, TKT-30 | 🟡 |
| LV-P1-10 | Fix the collector: tell a cancelled check from a failed one, count plan waits from the approved plan, read assumptions from `PLAN.md` too, count the stops on a file no task owns, and give a ticket's check runs to the pull request they ran on (LV-P0-11) | #193 and #206 listed as failing with cancelled=2 only. Plan waits of 39h5x counted from replaced plans. T1.11: 0 assumptions counted, 15 in `PLAN.md`. #200's Freeze failures listed under #201 | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-30 | 🟢 |
| LV-P1-11 | Calibrate the ticket graph's estimates from P0's and P1's measures, replacing the `calibration` block copied in T0.04 (LV-P0-12) | 12 × 34m12s = 6h50m24s against 11h36m07s (1.7 times). S04 0.6 to 1.0, S05 1.6 to 3.2. Calibration from 25 tickets of the source project | ⏱️ better schedules, no direct gain | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟢 |
| LV-P1-12 | Measure what the instruction files cost the agents that write no code, and see whether they can start without `AGENT.md` (LV-P0-13) | 61,997 bytes loaded by every session, `AGENT.md` 46,210 (up from 44,649). First call 29k smallest, 182k largest. Fixed-command steps 61k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P1-13 | Hold `/issue-plan` to TKT-4's 8 agents at once, or let TKT-4 say what its cap covers | 12 ticket-plan runs at once at 20:18 on 2026-12-04, against "at most 8 agents run at once" | 🔁 **not known** | S | [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), TKT-4 | 🟢 |
| LV-P1-14 | Start CI on `develop` after an automerge merge (`workflow_run` or another token) ([L-54](LESSONS.md#l-54), 🔴 open, LV-P0-14) | No P1 event cites it. Harness-Scaffold has no images or Playwright yet, so nothing missed is known | 🔁 **not known** | M | `.github/workflows/automerge.yml`, TKT-15, TKT-26 | 🟢 |
| LV-P1-15 | Bring `develop` into `feature/tickets` as soon as a harness or specification merge lands ([L-49](LESSONS.md#l-49), 🟡 worked around, LV-P0-07) | Six non-ticket merges during the window (#192, #197, #198, #199, #203, #205). The third plans of T1.07, T1.09, T1.12 started 3 minutes after #198 (no event links them) | 🔁 **not known** | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `sync`, [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25 | 🟢 |
| LV-P1-16 | Give each agent a scratch sub-folder of its own in its brief, by the workflow ([L-48](LESSONS.md#l-48), 🟡 worked around, LV-P0-16) | No P1 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P1-17 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50), 🟡 worked around, LV-P0-17) | 39 main sessions in P1 (28 in P0). No P1 event cites it | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P1-18 | After a change to `.claude/workflows/` lands, launch runs by `scriptPath` ([L-51](LESSONS.md#l-51), 🟡 worked around, LV-P0-18) | No P1 event cites it. #192 changed `ticket-plan.js` and merged at 20:58, while P1's plans had run since 20:18: whether the later runs loaded the merged copy is **not known** | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟢 |

**LV-P1-01 comes first** because it is the largest waste the history shows: 11 plan runs, 16 % of the phase's
tokens, replaced before any was approved. Planning a sprint whose prerequisites are not merged produces plans of code
that does not exist yet. The next report should count no replaced plan of a later sprint, one ticket-plan run per
ticket (P1: 23 for 12), and a Plan share of the agent time below 39 %.

**LV-P1-02** goes with it. The plans that survived still changed in batches when one sibling's code review or a
specification moved: the entry-point name was reversed within the phase and turned #200 red. The next report should
show fewer than 10 plan changes, and no plan change applied to several tickets at once.

**LV-P1-03** is the one gap behind both review stops and a wave stop. The L-71 fix let a fixer take 36 graphs it had
no business with. The next report should count no review stop on a graph or README, no adopted file the ticket does
not change, and no hand-off refused as a whole.

**LV-P1-04** is raised from 🟢 to 🔴: the scribe grew 3.6 times (7.36M to 26.78M) and is now the largest haiku cost,
for a copy of a graph the planner already wrote. The next report should show the Write phase and the scribe's tokens
well below 1h44m49s and 26.78M.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P1`, run on 2026-12-06 with
  `origin/develop` at #207; GitHub **known** (`gh` logged in).
- **Coordinator:** [`HARNESS-WORK-P1.md`](HARNESS-WORK-P1.md), written just before by
  `python3 .claude/scripts/reports/progress.py coordinator --phase P1 --write`.
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and `docs/tickets/LESSONS.md` (L-66 to L-75, read
  only).
- **Files read for causes:** `docs/tickets/T1.01/` to `docs/tickets/T1.12/` (`PROGRESS.md`: events, run headings,
  step rows, follow-ups. `REVIEW.md` of T1.08 and T1.10). Also read: [`HARNESS-EFFICIENCY-P0.md`](HARNESS-EFFICIENCY-P0.md),
  `.claude/skills/issue-plan/SKILL.md`, `.claude/workflows/ticket-run.js` (`OUTLINE_PARTS`), `docs/harness/rules/tkt-4.md`,
  the ticket graph `docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json` (sprints, areas, `calibration`), the
  pull requests #193, #200, #201, #204 and #206 (`gh pr view`, `gh pr checks`: branch, commits, merged by, failing
  checks), and `git log --first-parent origin/develop` with `git diff --shortstat` for the merges #183 to #205.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, and of the critical path to busy time. Also: agent time and tokens per ticket, the plan and run workflows'
  sums, the 11 replaced plan runs (sums of their run headings), the estimates' sum and ratios, the S04 and S05 token
  sums, the fixed-command kinds' steps and tokens, the outline's saving (66 steps at the 63k average of 6.27M over
  99), the planner's and reviewer's tokens per step, and the coordinator's tokens per ticket.
- **Limits:** times are local (git dates converted to UTC+1). Token figures are rounded (k, M) by the collector. The
  sums of overall ticket time and of time between runs add tickets that overlap. Money is **not known** (no price
  list). Every timing of P1 was written on 2026-12-04 or 2026-12-06, after 2026-11-28, so the earlier double counting
  of tokens does not apply, and P0's figures, also written after that date, compare.
