<p align="center">
  <h1 align="center">📊 <code>benchmark/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The head-to-head</b> takes Harness-Scaffold and two other AI-driven workflows, BMAD and OpenSpec, through the same
  steps on the same two sample projects, and <b>measures</b> what each one produced: tokens, time, the person's minutes,
  the defects found after the merge and the ambiguities found. It <b>scores</b> each criterion of a catalogue on those
  measures and lists every criterion the subject does not strictly win as a <b>gap</b>, with its next step.
</p>

> [!NOTE]
> **Status:** the harness part of the head-to-head runs in CI with stand-in agents. The full run, with the real tools and
> paid calls, is left to the maintainer before 1.0. The result is written to `docs/head-to-head/` by that full run only,
> with its method. The criteria are read from the `head-to-head` section of
> [`app.yaml`](../../../src/hscaffold/conf/app.yaml) (REQ-T11-06, D46). No engine module reads that section (D47).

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

The head-to-head compares four contenders on two samples: one new project and one existing project. The contenders are
the subject Harness-Scaffold, the two others, BMAD and OpenSpec, and a plain session of the same AI tool: one agent, the
strong tier and no workflow pack ([`contender/plain-session.yaml`](contender/plain-session.yaml),
[REQ-T11-07](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md)).
Each contender is taken through the same steps, in order: `install`, `set-up`,
`specify`, `plan`, `build`, `review` and `merge`. The steps are commands, or calls to an AI coding tool. The calls are
wrapped, so that their tokens and cost are read from a usage log rather than estimated.

The folder holds the tests of that method and the code that runs it. Each sub-folder is one concern, and each concern
has its own tests beside it:

| Folder | Concern |
| --- | --- |
| `catalog/` | The criteria, read from the `head-to-head` section of `app.yaml` |
| `contender/` | The plan of each contender, read from its YAML file |
| `agent/` | The stand-in agent, the wrapper that logs each call, and the usage log |
| `step/` | One planned command of a contender, run in its sample project |
| `probe/` | The commands that prove a check on a sample project |
| `sample/` | The two sample projects, stored as text and copied into a repository of their own |
| `measure/` | The measures: `ambiguity/`, `defect/` and `minute.py` for the person's minutes |
| `spread/` | How a measure that depends on a model spreads over repeated runs |
| `score/` | The re-scored matrix, its rows and its gaps |
| `session/` | The comparison with a plain session, criterion by criterion: `PlainSessionComparison` and `CriterionVerdict` |
| `page/` | The result written as a Markdown page |
| `claim/` | The check that no page, nor the root `CHANGELOG.md`, states a superiority claim over a contender without a result showing it: it matches the four phrases of `ClaimCheck.WORDING` beside the id or name of any contender of [`docs/benchmark/benchmark.yaml`](../../../docs/benchmark/benchmark.yaml), scored or not (the thirty-two tools of its `contenders` other than the subject) |
| `install/` | The engine built into a wheel and installed into an environment of its own |
| `run/` | The orchestration of all of the above |

## 💼 Business logic

- **The same steps for every contender.** Each contender runs the steps of the catalogue, in order, on both samples, so
  that no contender is given a shorter path ([REQ-T11-06](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)).
- **The plain session is measured on the same criteria.** A plain session of the same AI tool, with no workflow pack and no
  engine, is taken through the same steps and measured on the same criteria. For each criterion, the page says whether the
  subject is strictly ahead of it, and a tie is not ahead ([REQ-T11-07](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) criterion 4).
- **The engine under test is the built package.** The run installs the engine from a wheel into an environment of its own,
  and records its version in the result ([D46](../../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)).
- **Measures that depend on a model are reported with their spread.** Tokens, cost and time vary between runs, so the
  run is repeated, and the spread of each model measure is written beside its median. The deterministic measures must
  match between two runs on the same versions.
- **A tie is a gap.** Each criterion is re-scored on what was measured. A criterion the subject does not strictly win,
  including a tie for the best, is listed with its next step, and the result never hides it.
- **Community and maturity are tracked, never scored.** They sit beside the result as items of the catalogue, so they
  cannot change a score ([D46](../../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)).
- **A claim needs a result.** A page of the repository that says a contender is beaten on a criterion must name a
  criterion the result shows the subject winning. The check reads every page outside the specifications and the tickets, and
  the root `CHANGELOG.md`, the changelog of a release (`ClaimCheck.ROOT_PAGES`). The check covers BMAD, OpenSpec and every
  contender that the published benchmark names in [`docs/benchmark/benchmark.yaml`](../../../docs/benchmark/benchmark.yaml):
  Spec Kit, GSD Core, Kiro, Superpowers, Ruflo, Task Master, Claude Code, Codex CLI, GitHub Copilot, Tessl, Everything
  Claude Code (ECC), SuperClaude, PRPs (Wirasm/prp), Spec Kitty, Agent OS, Conductor, AI Dev Tasks, Grok Build, Gemini
  CLI, Antigravity CLI, Devin, Factory, Jules, spec-workflow-mcp, mattpocock/skills, OpenCode, Pi, oh-my-openagent,
  oh-my-claudecode and Backpass
  ([REQ-T11-06](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) criterion 4, [REQ-T11-10](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) criterion 14).
- **Nothing in the engine changes.** The head-to-head reads its own section of `app.yaml`, and the engine's behaviour
  stays as it is ([D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    catalog[(app.yaml head-to-head)] --> run[HeadToHead]
    plans[(contender YAML)] --> run
    samples[(sample projects)] --> run
    run --> steps[StepRunner and ProbeRunner]
    steps --> usage[UsageLog of the wrapper]
    steps --> measures[measures: minutes, defects, ambiguities]
    run --> spread[MeasureSpread over the runs]
    measures --> score[HeadToHeadScore]
    spread --> page[ResultPage]
    score --> session[PlainSessionComparison: against plain session]
    score --> page
    session --> page
    page --> claim[ClaimCheck over the pages and CHANGELOG.md]
```

The run takes each sample copy, runs the steps of each contender in it, and reads what they cost from the usage log of the
wrapper. A stand-in agent answers in its place in CI, so that the harness is checked without a paid call. The
measures of each contender and sample go to the score, which ranks the contenders on each criterion, and to the
spread, which summarises the runs that repeat a model measure. The page writes the matrix, the gaps and the spreads, and
the claim check reads the documentation and the root changelog for any sentence the result does not support.

**Against a plain session.** The page's "Against a plain session" section follows the gaps when there are verdicts. The
`session/` folder compares the subject with the plain session criterion by criterion: `PlainSessionComparison` reads the
score matrix and gives one `CriterionVerdict` per criterion, with the subject's value, the plain session's value, and
whether the subject is strictly ahead. A criterion where either value is not measured has no verdict, and a tie is
reported as not ahead. The section states the result as it is, so a criterion the plain session wins or ties is shown
as such.

The two samples are stored as `.txt` files. They are copied, not imported, so that the repository's own tests and linters
do not run the tests of a sample project. The copy is a Git repository of one commit.

## 🕸️ Code graph

> No code graph: drawn when the phase ends (TKT-29).

## 📁 Structure

```text
benchmark/
├── README.md                # This page
├── test_full.py             # The full run, paid, set by the maintainer
├── agent/                   # The stand-in agent, the wrapper and the usage log
├── catalog/                 # The criteria and their checks
├── claim/                   # The claims of the pages that no result shows
├── contender/               # The plan of each contender, its YAML files and the command
├── install/                 # The engine built into a wheel and installed
├── measure/                 # The ambiguity and defect measures, and the person's minutes
├── page/                    # The Markdown page of the result
├── probe/                   # The commands that prove each check
├── run/                     # The orchestration of the head-to-head
├── sample/                  # The two sample projects, as text: new/ and existing/
├── score/                   # The matrix, the rows and the gaps
├── session/                 # The comparison with a plain session, criterion by criterion
├── spread/                  # The spread of the measures that depend on a model
└── step/                    # One step of a contender, and its result
```

## ✅ Acceptance criteria

The ticket T9.15 states ten acceptance criteria, and the ticket T9.51 adds the two plain-session criteria, 11 and 12.
Each one is checked by the tests below.

| # | Criterion | Tests |
| --- | --- | --- |
| 1 | Each contender is taken through the same steps, with its version recorded | `contender/test_contender.py`: `test_every_contender_has_the_same_steps_for_both_samples`, `test_the_version_run_is_an_input_of_another_method`; `run/test_run.py`: `test_the_version_recorded_is_the_installed_engine_s` |
| 2 | Tokens, time, the person's minutes, defects and ambiguities are measured for each contender | `run/test_run.py`: `test_every_measure_and_check_of_the_catalogue_is_measured_for_each_sample`; `measure/test_minute.py`; `measure/defect/test_defect.py`; `measure/ambiguity/test_ambiguity.py` |
| 3 | Each criterion is re-scored, and each one not strictly won is a gap with its next step | `run/test_run.py`: `test_every_criterion_the_engine_does_not_strictly_win_is_a_gap_with_its_next_step`; `score/test_score.py`: `test_a_tie_for_best_has_no_winner_and_is_a_gap` |
| 4 | Two runs on the same versions give the same scores, and model measures are reported with their spread | `run/test_run.py`: `test_two_runs_on_the_same_versions_give_the_same_deterministic_measures`, `test_each_model_measure_of_each_sample_has_its_spread_over_the_two_runs`; `score/test_score.py`: `test_scoring_the_same_measures_twice_gives_equal_matrices` |
| 5 | Community and maturity are tracked beside the result and not scored | `catalog/test_catalog.py`: `test_community_and_maturity_are_tracked_and_never_scored`; `run/test_run.py`: `test_community_and_maturity_are_tracked_and_never_scored` |
| 6 | Tokens and cost of the paid runs are reported | `run/test_run.py`: `test_the_tokens_and_cost_are_what_the_usage_log_holds`; `score/test_score.py`: `test_the_usage_sums_the_tokens_and_the_cost_of_every_step_of_every_sample` |
| 7 | The result stands in `docs/head-to-head/` with its method, and no page claims a win the result does not show | `claim/test_claim.py`: `test_no_page_of_the_repository_claims_to_beat_a_contender`; `page/test_page.py` |
| 8 | CI runs the harness part with stand-in agents, and the full run is the maintainer's | `run/test_run.py`: `test_the_stand_in_result_page_makes_no_claim`; `test_full.py` (skipped unless the full run is set) |
| 9 | The script installs the engine from the built package and uses the additions of P3 to P7 | `install/test_install.py`; `contender/test_contender.py`: `test_the_engine_is_installed_from_its_package_not_the_source_tree`, `test_the_subject_uses_the_additions_of_the_later_phases` |
| 10 | The existing tests pass as they are, and the engine is unchanged | Not a test of this folder: the existing suites of `tests/` run unchanged. |
| 11 | REQ-T11-07 criterion 4: the plain session is a contender, measured on the same criteria, and the result says per criterion whether the subject is ahead of it | `contender/test_plain.py`; `session/test_comparison.py`; `session/test_stand_in.py`; `page/test_page.py` |
| 12 | REQ-T11-06 criterion 8: one plain session of the same AI tool is one of the contenders | `contender/test_plain.py`; `page/test_page.py` |

## 🚀 Usage

Run the harness part of the head-to-head, the one CI runs, one folder at a time:

```bash
uv run pytest tests/e2e/benchmark/catalog -n 2
uv run pytest tests/e2e/benchmark/claim -n 2
uv run pytest tests/e2e/benchmark/run -n 2
```

The full run is paid, so it is skipped unless the maintainer sets `HSCAFFOLD_BENCHMARK_FULL=1`. It repeats the run
`HSCAFFOLD_BENCHMARK_RUNS` times, which defaults to two, and it needs the real tools installed:

```bash
HSCAFFOLD_BENCHMARK_FULL=1 HSCAFFOLD_BENCHMARK_RUNS=2 uv run pytest tests/e2e/benchmark/test_full.py
```

## 📖 Related documentation

- [REQ-T11-06, the head-to-head against BMAD and OpenSpec](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).
- [REQ-T11-07, a replay suite and a plain-session baseline](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), which defines the plain session.
- [D46, the scope of v2 and the head-to-head](../../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- [D47, v2 keeps today's behaviour and asks when in doubt](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- [REQ-T11-10, the published benchmark](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md), whose data file names the contenders that the claim check covers.
- [REQ-T11-02, the documentation site published at each release](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md).
- [The head-to-head catalogue in `app.yaml`](../../../src/hscaffold/conf/README.md).
- [The end-to-end tests](../README.md), of which this folder is one part.

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
