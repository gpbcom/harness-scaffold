---
name: harness-efficiency
description: Analyse how efficiently the ticket harness delivered a finished phase (milestone) of the Harness-Scaffold roadmap and write docs/tickets/HARNESS-EFFICIENCY-P<n>.md - time, tokens by model and agent kind, rework, harness gaps, the person's load, and a ranked list of levers to improve the harness - from the facts of efficiency.py, then check it (TKT-30). Use when a phase is done (its milestone closes, every ticket merged), when issue-run's group finishes a phase, when the start rule (tickets-check) refuses a ticket for want of the report, or when the person asks for the harness efficiency of a phase.
---

# Harness efficiency of a finished phase (TKT-30)

The argument is a phase ID (`P0`, `P1`...). A phase is done when every ticket of the ticket graph in that phase is
done (`done_tickets()` of `.claude/scripts/tickets/tickets.py`, TKT-23); its board milestone then closes. The report
lives at `docs/tickets/HARNESS-EFFICIENCY-P<n>.md`, one per phase, next to the tickets' folders.

The analysis is the `efficiency-analyst` agent's work (opus, high effort, TKT-7): give it this skill and the phase.
The main session may also follow these steps itself.

1. **Record the coordinator's work first**, on the machine that holds the transcripts: `python3
   .claude/scripts/reports/progress.py coordinator --phase <P> --write` writes `docs/tickets/HARNESS-WORK-P<n>.md`,
   the active time and the tokens of the main session and of the agents it started outside the ticket workflows, by
   the branch they worked on (harness and fix branches, the tickets' branch, the rest). Without it, the coordinator's
   work is **not known** (LV-P0-15).
2. **Collect the facts.** Run `python3 .claude/scripts/reports/efficiency.py collect --phase <P>` (and `--json` when
   a figure is easier to read there). It reads only the repository: every ticket's `PROGRESS.md` (timings, events,
   follow-ups), `REVIEW.md`, `PLAN.md`, `tests-evidences/`, the ticket graph and the first-parent history of
   `origin/develop`, plus GitHub's pull requests and check runs when `gh` is logged in (else "not known", TKT-24).
   It also reads the person's code review time (the `Code review started` and `ended` events of
   the `progress-review` skill, TKT-18), the context of each step's first call (`📦` of the timings: the fixed context every
   step loads), the coordinator's work of `HARNESS-WORK-P<n>.md`, and which pull requests were left to a person
   (`needs-person`, TKT-15), and, in its Queues section, what the tickets waited for: the time of each check and the
   slot waits (`tests-evidences/check-times.json`), the hooks that gave up on a slot, the API throttle's waits and what
   the start rule held each approved ticket for. Run it on the machine that ran the tickets: the throttle's record is
   there. Keep its output: it is the only source of the report's numbers. Run
   `python3 .claude/scripts/reports/lessons.py list` too: the lessons of `docs/tickets/LESSONS.md` dated in the
   phase's window are its harness gaps, and every lesson still 🔴 open or 🟡 worked around is a lever to rank (TKT-22). Token figures written
   before 2026-11-28 counted each reply two or three times (one transcript row per content block, each with the
   whole usage): compare them with later phases only after `progress.py timings --ticket <ID> --write` measured them
   again, or say so.
3. **Write the report** from `.claude/skills/harness-efficiency/templates/HARNESS-EFFICIENCY.md`, every section in
   its order, every `{{...}}` replaced:
   - **Exhaustive and colourised:** each figure with its 🟢🟡🔴 verdict, models as 🟣 opus 🔵 sonnet 🟢 haiku 🟠 fable,
     ⏱️ 🪙 🔁 ❌ 🧱 🔜 👤 icons, at least one Mermaid chart (the tokens by model, the time by workflow phase).
   - **Nothing invented (TKT-8):** copy the numbers from the collector; a ratio you compute names its two figures;
     a cause is stated only when an event, a commit or a file says so, and is linked to it. Unknown is written
     **not known** (money: the repository holds no price list, so cost is given in tokens per model and tier).
   - **🎛️ Levers:** a ranked table, one row per lever, IDs `LV-P<n>-01`, `LV-P<n>-02`... Each lever names its
     evidence (numbers and files), its expected gain (⏱️ time, 🪙 tokens, 🔁 rework, as a range drawn from the
     evidence or "not known"), its cost (S, M, L), the rule or file to change (a TKT rule, a script, an agent, a
     workflow), and its priority 🔴 (do before the next phase), 🟡 (during it) or 🟢 (when convenient). A lever
     already closed by a harness merge after the phase says so, with its pull request, and stays in the table so the
     next report can measure it.
   - Compare with the previous phase's report when there is one: what each of its levers changed.
4. **Check it.** Run `python3 .claude/scripts/reports/efficiency.py check --phase <P>` and fix the report until it
   prints nothing (sections in order, a status callout, levers with an ID and a priority, no placeholder left).
5. The report is a harness document: publish it on a `feature/harness-*` branch with
   the `publish-branch` skill (TKT-28, TKT-34), never on `feature/tickets`.
6. **The phase's README graphs are drawn once it ends** (TKT-29), as step 7 of the `issue-run` skill says
   (`readmes.py graph --all` on a `feature/harness-graphs-P<n>` branch): when the phase ended without `/issue-run`,
   the main session draws and publishes them after the report.

The start rule (`tickets-check`) refuses every ticket of a later phase while a done
phase has no valid report, in the checkout or on `origin/develop`; `--force` starts it anyway, on the person's
decision, and the problem is logged.
