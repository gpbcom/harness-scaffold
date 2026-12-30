# 🎫 T9.51: A replay suite and a plain-session baseline

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.51](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): Every new epic starts: the decorators, the agent kinds and the throwaway worktree; the Git host operations, the QA fleet on a build, the MCP server and the plugin bundle; seven tickets of extensibility; eight harness improvements; the release definitions and artefacts; the benchmark
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): team-owned files, merged MCP files, pluggable capture, the pack index, the vendors' practice, untrusted content as data, layered packs, the company and personal levels, the sandbox, the replay suite and overrides proposed upwards

## 🔭 What it delivers

- A replay suite of three to five frozen reference tickets on the head-to-head's sample projects, in `tests/e2e/replay/`, run before a change to a shipped workflow pack, agent pack, brief template or catalogue tier ships and compared with the last recorded baseline, as [REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) states.
- A plain session of the same AI tool as a contender of the head-to-head, in `tests/e2e/benchmark/contender/`, as [REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) and [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) state.
- The baseline of each paid run kept with the release, as a file of `docs/head-to-head/` (Proposed), as [REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T11-07: A replay suite and a plain-session baseline](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md): "a replay suite of reference tickets that is run before a change to a shipped workflow pack, agent pack, brief template or catalogue tier ships".
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "a replay suite with a plain-session baseline tests a change to a shipped pack before it ships".
- [📌 REQ-T11-06: The head-to-head against BMAD and OpenSpec](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): "one plain session of the same AI tool is one of them, measured on the same criteria".
- [📌 REQ-T06-12: The done check writes one verdict file](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md): the done check that judges each reference ticket, with its verdict in "one verdict file".
- [📌 REQ-T06-18: Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): "one role changes at a time and the report keeps the change only if it wins".
- [📌 REQ-T06-17: Review lenses run in parallel](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md): the review lenses whose addition to a shipped pack the suite judges.
- [📜 D42: CI minutes spent where they find faults](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md): cited by REQ-T11-07 criterion 7 for what CI runs with stand-in agents and what the maintainer runs.
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): D61 applies it to this work, so that a project setting none of the new keys behaves as today.

## 🏗️ Technical pages it builds on

- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the technical capability that holds the head-to-head and the replay suite.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the place and the folder names of the code under `tests/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds test suites, engine data and result documents, and no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0.

## ☑️ Acceptance criteria

1. **Given** the replay suite, **when** it is read, **then** it holds three to five reference tickets on the head-to-head's sample projects, each frozen with its `TICKET.md`, its specifications, its start commit, its approved plan and the done check that judges it. ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), [REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md))
2. **Given** a change to a shipped workflow pack, agent pack, brief template or catalogue tier proposed for a release, **when** the suite runs on the changed and the current versions, **then** the result compares, per ticket, the done check's verdict, tokens, cost, time, rework rounds and review findings, with the spread of the runs. ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
3. **Given** a change worse than the baseline beyond the spread on the done check or the review findings, **when** the result is written, **then** the change is flagged and ships only with the maintainer's decision recorded in the release notes. ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md))
4. **Given** the head-to-head, **when** it runs, **then** one plain session of the same AI tool (one agent, the strong tier, no workflow pack, the same `TICKET.md` and specifications) is a contender, measured on the same criteria, and the result says, per criterion, whether the harness beats it. ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
5. **Given** a catalogue change, **when** the suite runs, **then** one baseline run uses the strong tier for every step, and a smaller tier is kept for a role only when it stays within the spread of that baseline, one role changed at a time. ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), [REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md))
6. **Given** a review lens or a higher `max-agents` proposed for a shipped pack, **when** the suite runs with and without it, **then** it enters the pack only when it finds more than it costs, as the result shows. ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), [REQ-T06-17](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md))
7. **Given** CI, **when** it runs on a pull request that changes the suite, **then** the suite's mechanics run with stand-in agents, and the paid runs with real tools are left to the maintainer before a release, with their cost reported. ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), [D42](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md))
8. **Given** a paid run, **when** it ends, **then** its baseline is kept with the release, so that the next change is compared with it. ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md))
9. **Given** the ticket is merged, **when** the tests that passed before it run, **then** they pass unchanged. ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md))

## 🚫 Out of scope

- The head-to-head against BMAD and OpenSpec itself, built already, see [T9.15](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24). This ticket only adds the plain-session contender to it.
- The published benchmark page and its charts, see [T9.67](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The paid runs with the real tools, left to the maintainer, see [REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md).

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the requirements and decisions that state them.
- REQ-T11-07 is "proposed, waiting for the owner's confirmation of its (Proposed) items": `tests/e2e/replay/` and the baseline file in `docs/head-to-head/` are Proposed, and the ticket follows them as the roadmap row names both folders.
- `tests/e2e/replay/` already holds end-to-end tests that replay a setup from `harness.yaml`, which the requirement does not mention. The ticket keeps them unchanged and adds the replay suite beside them.
- The specifications do not say which reference tickets are frozen, nor how many between three and five. The plan proposes them, and the person approves them.
- The number of runs and how the spread is computed are not stated for the replay suite. The most conservative option is to reuse the head-to-head's way of taking the spread.
- The format of the baseline file, of the comparison result and of the maintainer's decision in the release notes is not stated.
- The roadmap row lists `src/hscaffold/conf/app.yaml` among the paths, but no specification says which section or keys it holds for the replay suite or the plain session.
- The full paid runs need real tools and credentials: no agent of the ticket installs a credential or starts a paid run, so only the stand-in mechanics are shown as done.
- No measure is stated for when a lens or a higher `max-agents` "finds more than it costs". The plan proposes one, and the person approves it.
