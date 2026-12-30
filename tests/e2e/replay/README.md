<p align="center">
  <h1 align="center">🔁 <code>replay/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The replay suite</b> runs three frozen reference tickets through the harness before a change to a shipped workflow
  pack, agent pack, brief template or catalogue tier is released. It <b>compares</b> the changed and the current versions,
  ticket by ticket, on the done check, the tokens, the cost, the time, the rework rounds and the review findings, and it
  <b>flags</b> a change that is worse than the baseline beyond the spread of its runs. It also measures the harness against
  <b>one plain session</b> of the same AI tool, which is a contender of the head-to-head.
</p>

> [!NOTE]
> **Status:** the replay mechanics run in CI with stand-in agents, on every pull request that changes this folder. The paid
> runs with the real tools are left to the maintainer before a release, and their result is kept in
> [`docs/head-to-head/`](../../../docs/head-to-head/). The two parts of the folder are described below: the end-to-end tests
> that replay a setup from `harness.yaml`, which exist already, and the replay suite of T9.51, which is being built. The
> replay suite's configuration is the `replay` section of [`app.yaml`](../../../src/hscaffold/conf/app.yaml) (REQ-T11-07).
> The choices of the suite are proposals for the maintainer until the owner confirms the "(Proposed)" items of
> [REQ-T11-07](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Acceptance criteria](#-acceptance-criteria)
- [🚀 Usage](#-usage)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder holds two parts that share one place and one set of fixtures in [`conftest.py`](conftest.py).

**The end-to-end tests that already exist.** Three files replay a setup from a `harness.yaml`, through the real command
line of the engine in a temporary repository:

| File | Checks |
| --- | --- |
| `conftest.py` | The shared fixtures: a runner for the engine, a data factory for `harness.yaml` and a reader of a file tree |
| `test_outcomes.py` | That a setup produces the outcome it declares, through the Python pack |
| `test_refusals.py` | That a setup the engine must refuse is refused, and that a token in a file is never written out |

These files are kept unchanged by the replay suite.

**The replay suite of T9.51.** It replays three frozen reference tickets, one per sub-folder, with each engine variant, the changed and the current one.
The comparison then sets the spread of each variant beside the other. Each sub-folder is one concern, and each has its own
tests beside it:

| Folder | Concern |
| --- | --- |
| `catalog/` | The replay settings, read from the `replay` section of `app.yaml`: the tickets, the changes, the additions, the measures and the baseline tier |
| `reference/` | The three frozen tickets, `reading`, `archive` and `monthly`, each with its `TICKET.md`, its specifications, its start tree, its approved `PLAN.md` and its done check. `ticket.py` and `suite.py` read them |
| `run/` | `ReplayRun` replays every ticket with one engine variant, `EngineVariant` names the variant, and `stand_in_engine.py` answers in its place in CI |
| `comparison/` | The spread of each measure over the runs, and the delta between two sets of spreads: `ReplayComparison` and `delta.py` |
| `trial/` | The trials of a catalogue change: `tier.py` for a smaller tier of one role, and `addition.py` for a review lens or a higher `max-agents` |
| `baseline/` | The baseline file `docs/head-to-head/baseline.json`: `ReplayBaseline.write` writes it from one `BaselineRecord`, the named tuple of a paid run |
| `result/` | The result written as a page, and the one line of the release notes that records the maintainer's decision: `page.py` and `decision.py` |

The test files at the top of the folder are the mechanics CI runs, `test_mechanics.py`, and the paid run that the
maintainer sets, `test_paid.py`.

## 💼 Business logic

- **A change is judged before it ships.** A change to a shipped workflow pack, agent pack, brief template or catalogue tier
  is replayed on the reference tickets, and its result is kept with the release
  ([REQ-T11-07](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) criteria 1 and 2).
- **A worse change is flagged, and the maintainer decides.** A change that is worse than the baseline beyond the spread on the
  done check or on the review findings is flagged, and it ships only with the maintainer's decision recorded in the release
  notes (criterion 3).
- **A smaller tier is kept only when it stays within the spread.** The baseline runs every step on the strong tier. A
  smaller tier is kept for one role at a time, and only when its result stays within the spread of that baseline (criterion 5,
  [REQ-T06-18](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).
- **A review lens or a higher `max-agents` must find more than it costs.** It enters a shipped pack only when the result shows
  that it finds more than it costs (criterion 6, [REQ-T06-17](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)).
- **The harness must pay for itself against a plain session.** One plain session of the same AI tool, with one agent, the
  strong tier, no workflow pack and the same `TICKET.md` and specifications, is measured on the same criteria. The result says,
  per criterion, which of the two scores higher (criterion 4, [REQ-T11-06](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) criterion 8).
- **Each paid run is kept as a baseline.** The baseline of a paid run is written to `docs/head-to-head/` with the release, so the
  next change is compared with it (criterion 8).
- **The paid runs cost money, so CI runs the mechanics only.** The paid runs are the maintainer's, before a release, and their cost
  is reported ([D42](../../../docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)).
- **Nothing in the engine changes for the replay.** The suite reads its own section of `app.yaml`, and the engine's behaviour
  stays as it is ([D61](../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    catalog[(app.yaml replay)] --> suite[ReferenceSuite]
    suite --> tickets[(reading, archive, monthly)]
    tickets --> run[ReplayRun]
    variant[EngineVariant: changed or current] --> run
    stand[StandInEngine in CI] -.-> run
    run --> usage[UsageLog of the wrapper]
    run --> comparison[ReplayComparison with the spread]
    trial[tier and addition trials] --> comparison
    comparison --> page[ReplayPage]
    page --> decision[Decision line in the release notes]
    paid[test_paid.py] --> baseline[(docs/head-to-head/baseline.json)]
```

The replay takes each reference ticket, copies its start tree into a repository of its own, and runs the engine variant on it
with the wrapper that logs each call. The variant is either the changed engine or the current one. In CI, the stand-in engine
answers in its place, so that the mechanics are checked without a paid call. The done check of each ticket writes one verdict
file. The run reads the tokens, the cost and the time of each step from the usage log of the wrapper, the rework rounds and
the review findings from the engine's review record (`ReviewRecordFile`), and the verdict from the verdict file.

The comparison takes the spreads of the two variants, and it sets the spread of each measure beside its median. A measure
that is worse beyond its spread is flagged. A trial runs the same comparison with one tier or one addition changed, so that
the result shows the change alone. `ReplayPage.render` writes one change: its deltas with their spreads, its flag and its
cost. It takes no trial result. `ReleaseDecision.line` writes the one line `Replay decision: <change>: <decision>`, with the
maintainer's decision for the change.

**Proposals for the maintainer.** The following choices are proposed, and they wait for the owner's confirmation of the
"(Proposed)" items of REQ-T11-07:

- **The three tickets** are `reading`, `archive` and `monthly`, on the two sample projects of the head-to-head.
- **The start tree** of each ticket is the tree its `start` step copies in, so that every replay starts from the same state.
- **The finding cost ceiling** is `finding-cost-max-usd`, set to 1.0 USD in the `replay` section of `app.yaml`, which the
  maintainer confirms or changes.
- **The baseline** is kept in `docs/head-to-head/baseline.json`, written by `ReplayBaseline.write` from a `BaselineRecord`.
- **The decision line** is one line of the release notes, `Replay decision: <change>: <decision>`, with the maintainer's decision.

## 🕸️ Code graph

> No code graph: drawn when the phase ends (TKT-29).

## 📁 Structure

```text
replay/
├── README.md                # This page
├── conftest.py              # The shared fixtures of the end-to-end tests
├── test_outcomes.py         # The outcomes of a setup, through the Python pack
├── test_refusals.py         # The refusals of a setup, and the tokens never written out
├── test_mechanics.py        # The replay mechanics, run in CI with stand-in agents
├── test_paid.py             # The paid replay run, set by the maintainer
├── baseline/                # The recorded baseline and the record of a run
├── catalog/                 # The replay settings of the replay section of app.yaml
├── comparison/              # The spread of the measures and the delta with the baseline
├── reference/               # The three frozen reference tickets, with their specifications and start trees
├── result/                  # The result page and the decision line of the release notes
├── run/                     # The replay of a ticket, the engine variants and the stand-in engine
└── trial/                   # The tier and addition trials
```

## ✅ Acceptance criteria

The replay suite implements [REQ-T11-07](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md).
The end-to-end tests of `outcomes` and `refusals` are unchanged by it.

| # | Criterion | Tests |
| --- | --- | --- |
| 1 | Three to five reference tickets, each frozen with its `TICKET.md`, specifications, start commit, approved plan and done check | `reference/test_ticket.py`, `reference/test_suite.py`, `catalog/test_catalog.py` |
| 2 | A changed and a current version are replayed, and the result compares the done check, tokens, cost, time, rework and findings with the spread | `run/test_run.py`, `comparison/test_comparison.py` |
| 3 | A change worse than the baseline beyond the spread is flagged, and ships only with the maintainer's decision | `comparison/test_comparison.py`, `result/test_decision.py` |
| 4 | One plain session of the same AI tool is a contender, and the result says per criterion whether the harness beats it | `run/test_run.py`, `result/test_page.py` |
| 5 | A smaller tier is kept for one role only when it stays within the spread of the strong-tier baseline | `trial/test_tier.py` |
| 6 | A review lens or a higher `max-agents` enters a pack only when it finds more than it costs | `trial/test_addition.py` |
| 7 | CI runs the mechanics with stand-in agents, and the paid runs are the maintainer's, with their cost reported | `test_mechanics.py`; `test_paid.py` (skipped unless `HSCAFFOLD_REPLAY_FULL=1`) |
| 8 | Each paid run keeps its baseline in `docs/head-to-head/`, for the next comparison | `baseline/test_baseline.py` |

## 🚀 Usage

Run the mechanics CI runs, one folder at a time:

```bash
uv run pytest tests/e2e/replay/reference -n 2
uv run pytest tests/e2e/replay/comparison -n 2
uv run pytest tests/e2e/replay/test_mechanics.py -n 2
```

The paid run is skipped unless the maintainer sets `HSCAFFOLD_REPLAY_FULL=1`. It names the change with
`HSCAFFOLD_REPLAY_CHANGE`, its kind with `HSCAFFOLD_REPLAY_KIND`, the changed engine with `HSCAFFOLD_REPLAY_CHANGED`, the
release with `HSCAFFOLD_REPLAY_RELEASE`, and the number of runs with `HSCAFFOLD_REPLAY_RUNS`, which defaults to the `runs`
of the `replay` section:

```bash
HSCAFFOLD_REPLAY_FULL=1 HSCAFFOLD_REPLAY_CHANGE=<change> HSCAFFOLD_REPLAY_KIND=<kind> \
HSCAFFOLD_REPLAY_CHANGED=<path to the changed engine> HSCAFFOLD_REPLAY_RELEASE=<release> \
uv run pytest tests/e2e/replay/test_paid.py
```

## 📖 Related documentation

- [REQ-T11-07, a replay suite and a plain-session baseline](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md).
- [REQ-T11-06, the head-to-head against BMAD and OpenSpec](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), which the plain session joins as a contender.
- [REQ-T06-12, the done check writes one verdict file](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md).
- [REQ-T06-17, review lenses run in parallel](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md).
- [REQ-T06-18, each step records its provider, model, reasoning and turns](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).
- [D42, CI minutes spent where they find faults](../../../docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md).
- [D61, extensible at every level](../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).
- [The head-to-head, `benchmark/`](../benchmark/README.md), whose plain session is a contender.
- [The end-to-end tests](../README.md), of which this folder is one part.

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
