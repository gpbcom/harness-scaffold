🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-07 A replay suite and a plain-session baseline

# 📌 REQ-T11-07 A replay suite and a plain-session baseline

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The project must keep a **replay suite** of reference tickets that is run before a change to a shipped workflow pack, agent pack, brief template or catalogue tier ships, compared with the last recorded baseline, and must measure the harness against **one plain session of the same AI tool** on the same tickets, as a contender of the head-to-head of [REQ-T11-06](req-t11-06-the-head-to-head-against-bmad-and-openspec.md), so that every part of the harness is kept only when it pays for itself ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

The efficiency report measures a phase once it is done ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)), and the neutrality suite checks the shape of packs ([REQ-T05-09](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)), but nothing judges a change to a pack, a brief or a tier before it ships, and the head-to-head compares the engine with BMAD and OpenSpec, never with one plain session of the same tool. Anthropic advises to "start with evaluation" (<https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills>), notes that multi-agent runs use "about 15× more tokens than chats" (<https://www.anthropic.com/engineering/multi-agent-research-system>) and that a second reviewer is often worse than tuning the first (<https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/>). OpenAI advises a baseline "with the most capable model for every task" before trying smaller ones (<https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf>).

## ☑️ Acceptance criteria

1. Given the replay suite (Proposed: `tests/e2e/replay/`), when it is read, then it holds three to five reference tickets on the head-to-head's sample projects, each frozen: its `TICKET.md`, its specifications, its start commit and its approved plan, and the done check that judges it ([REQ-T06-12](../../../03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)).
2. Given a change to a shipped workflow pack, agent pack, brief template or catalogue tier, when it is proposed for a release, then the suite runs on the changed and the current versions, and the result compares, per ticket, the done check's verdict, tokens, cost, time, rework rounds and review findings, with the spread of the runs ([REQ-T11-06](req-t11-06-the-head-to-head-against-bmad-and-openspec.md) criterion 5).
3. Given a change worse than the baseline beyond the spread on the done check or the review findings, when the result is written, then the change is flagged and ships only with the maintainer's decision recorded in the release notes.
4. Given the head-to-head, when it runs, then one plain session of the same AI tool (one agent, the strong tier, no workflow pack, the same `TICKET.md` and specifications) is a contender, measured on the same criteria, and the result says, per criterion, whether the harness beats it.
5. Given a catalogue change, when the suite runs, then one baseline run uses the strong tier for every step, and a smaller tier is kept for a role only when it stays within the spread of that baseline, one role changed at a time ([REQ-T06-18](../../../03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) criterion 4).
6. Given a review lens or a higher `max-agents` proposed for a shipped pack, when the suite runs with and without it, then it enters the pack only when it finds more than it costs, as the result shows ([REQ-T06-17](../../../03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)).
7. Given CI, when it runs, then the suite's mechanics run with stand-in agents on every pull request that changes it; the paid runs with real tools are run by the maintainer before a release, with their cost reported ([D42](../../../06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)).
8. Given each paid run, when it ends, then its baseline is kept with the release (Proposed: a file of `docs/head-to-head/`), so that the next change is compared with it.

## 📊 Measure

Changes to a shipped pack, brief or tier released without a replay result: 0. Criteria of the head-to-head without the plain-session row: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md), [T11 Documentation](../README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

`tests/e2e/replay/` runs in CI with stand-in agents: a pack change replayed, compared and flagged when worse; a plain-session contender added to the head-to-head's stand-in run; a lens kept or refused by its result. The paid runs are the maintainer's, before a release.

## ❓ Open questions

None.

---

⬅️ [REQ-T11-06 The head-to-head against BMAD and OpenSpec](req-t11-06-the-head-to-head-against-bmad-and-openspec.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T11-08 The README links the user manual](req-t11-08-the-readme-links-the-user-manual.md)
