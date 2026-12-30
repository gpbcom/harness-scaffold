<h1 align="center">📊 Head-to-head: method</h1>

<p align="center">
  <strong>How Harness-Scaffold is compared with BMAD and OpenSpec: two sample projects, one script, and a criterion-by-criterion result.</strong>
</p>

This folder holds the method of the **head-to-head** of **Harness-Scaffold** against **BMAD** and **OpenSpec**, the exit
test of 1.0. It is not a code folder: it holds this method page and the [result](result.md), and no source file, so it
has no badges and no code graph. The script and its checks live in `tests/e2e/benchmark/`.

> [!NOTE]
> **Status:** the method is written and its CI part runs with stand-in agents. The full run with the real tools has not
> been made, so [the result](result.md) is pending and no score is written. The result is published on the documentation
> site, in its Head-to-head section, with each release.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Usage](#-usage)

## 🔭 Overview

The head-to-head compares Harness-Scaffold with BMAD and OpenSpec, and with a plain session of the same AI tool (one
agent, the strong tier, no workflow pack), on two sample projects, with one script, and scores each criterion of the
benchmark that can be built on what was measured. It is specified by
[REQ-T11-06](../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md),
under the decision [D46](../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md), and its exit test is
[T9.15](../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24). Its result is written beside this
page in [result.md](result.md).

## 💼 Business logic

- **The page states a method and a result, and does not rank the tools beyond what the result shows.** Harness-Scaffold
  is compared on criteria, each with its measure.
- **A criterion the engine does not strictly win is a gap**, listed with its reason and its next step, so that a reader
  sees where the engine is behind as well as where it leads (REQ-T11-06).
- **The same steps run for every contender**, on the same sample files, so that the measures can be compared.
- **The plain session is a contender too.** It is the baseline of [REQ-T11-07](../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md)
  criterion 4: the same AI tool with one agent, no workflow pack and no engine. The result says, criterion by criterion,
  whether Harness-Scaffold is strictly ahead of it. A tie or a loss is shown as it is, never hidden.

## ⚙️ How it works

The method is the flow below. A run copies each sample, installs the engine from its built wheel, runs the steps of each
contender, and writes the result page.

```mermaid
flowchart LR
    A[Sample project copied] --> B[Engine installed from its wheel]
    B --> C[install, set-up, specify, plan]
    C --> D[build, review, merge]
    D --> E[Hidden acceptance tests]
    E --> F[Probes of the criteria]
    F --> G[Measures per contender and sample]
    G --> H[Scoring and spread]
    H --> I[Result page]
```

### Status

The full run with the real tools has not been made. [The result](result.md) is pending: every contender is `not
measured`, and no score is written. The method below is what a run does.

### The two samples

Each sample is a small project, copied to a work folder for every contender, so that each one starts from the same
files. Both are in `tests/e2e/benchmark/sample/`.

| Sample | Folder | What it asks | What it seeds |
| --- | --- | --- | --- |
| `new` | `sample/new/` | A product brief for a small reading-list package, `brief.md` | Five markers in `seeded.yaml`: a vague word, a placeholder, a contradiction, a terminology drift and a question about the meaning of the whole corpus |
| `existing` | `sample/existing/` | A change request on an existing ledger project, `brief.md`, with its own `project/` | Three markers in `seeded.yaml`: a contradiction, a terminology drift and a question about the meaning of the whole corpus |

A marker is a piece of text, quoted in `seeded.yaml`, that holds one seeded ambiguity. Its `kind` names the check that should
find it. The hidden acceptance tests of each sample (`sample/new/acceptance/` and `sample/existing/acceptance/`) are
not shown to the contenders: they are run after the merge, and they count the defects the merged code still has.

### The steps

Every contender goes through the same steps, in this order, defined in `tests/e2e/benchmark/contender/` by one plan
file per contender (`bmad.yaml`, `openspec.yaml`, `harness-scaffold.yaml`, `harness-existing.yaml` for the existing
sample, and `plain-session.yaml` for the plain session, whose steps are the same agent calls at the strong tier):

1. **install**: the contender is installed, and its version is read.
2. **set-up**: the contender is set up in the sample project.
3. **specify**: the brief is turned into specifications.
4. **plan**: the specifications are turned into a plan of work.
5. **build**: the work is done.
6. **review**: the result is reviewed.
7. **merge**: the work is merged, and the hidden acceptance tests run.

A step is a `command` (a program the script runs) or an `agent` (a call of an AI coding tool through the usage
wrapper). A step that outlasts its time is stopped and recorded with exit code 124, and a program that is not found is
recorded with 127.

### How each measure is taken

The measures are those of `head-to-head.measures` in [`app.yaml`](../../src/hscaffold/conf/app.yaml).

- **Tokens and cost**: every call of an agent goes through the usage wrapper, which stands on the `PATH` as `claude`
  and appends one JSON line per call to the usage log. The input tokens, output tokens and cost of a step are summed
  from it (`tests/e2e/benchmark/agent/`).
- **Time**: the seconds a step's command ran, from its start to its end.
- **The person's minutes**: the answers and approvals a step stands for, times `minutes-per-intervention`, which is
  2.0 minutes in `app.yaml`. A maintainer's recorded minutes, from the file named by `HSCAFFOLD_BENCHMARK_MINUTES`,
  replace this estimate where they exist.
- **Defects after the merge**: the hidden acceptance tests of the sample, run on the merged code. Each failing test is a
  defect.
- **Ambiguities found**: the seeded markers of the sample that the contender's checks report. A marker found is one
  ambiguity found.

### The criteria and how each check is probed

The catalogue has nineteen criteria, in `head-to-head.criteria` of `app.yaml`: fourteen checks and five measures. Each
criterion has a `next-step`, written into the catalogue, which is the step listed when the subject does not win it.

- **Checks** (`approval-gates`, `one-commit-per-ticket`, `file-ownership`, `start-rule`, `drift-checked-files`,
  `spec-ids`, `ai-tool-reach`, `tracker-reach`, `elicitation`, `change-format`, `wording-checks`, `contradictions`,
  `terminology-drift`, `corpus-meaning`): a probe is a command run on the sample project by `ProbeRunner`
  (`tests/e2e/benchmark/probe/`), which proves the check. Where no probe proves it, the outputs are read for the
  three searched checks `contradictions`, `terminology-drift` and `corpus-meaning`.
- **Measures** (`tokens`, `time-s`, `person-minutes`, `defects-after-merge`, `ambiguities-found`): the values of the
  steps above, summed over the samples of a contender.

### The scoring rules

- A measure that depends on a model is run several times. The **median** of the repeated runs is the value scored, and
  the **low** and **high** of the runs are reported beside it as the spread (`tests/e2e/benchmark/spread/`).
- A measure that does not depend on a model is measured once and must give the same value on a second run of the
  same versions.
- The subject, Harness-Scaffold, **wins a criterion only when it is strictly best**.
- A **tie** for best, a **loss**, or a contender **not measured** on a criterion is a **gap**. Each gap is listed with
  its reason (`tie`, `loss` or `not-measured`) and the next step of the catalogue.
- A criterion where lower is better is scored in that direction (`better` in the catalogue).

### Community and maturity

Community and maturity are listed in `head-to-head.tracked` of `app.yaml` and are **tracked beside the result and not
scored**. They are listed under "Tracked, not scored" of the result page, and
no criterion is decided by them.

### The verdict against a plain session

The result has an "Against a plain session" section when there are verdicts. It gives one line per criterion: the
subject's value, the plain session's value, and whether Harness-Scaffold is strictly ahead. A criterion where either
value is not measured has no verdict, and a tie is reported as not ahead. The comparison is written by
`PlainSessionComparison` (`tests/e2e/benchmark/session/`), and the tests of that folder, with the page's own tests, check
the rule of [REQ-T11-07](../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) criterion 4.

### The replay suite's baseline

The replay suite of the workflow packs ([`tests/e2e/replay/`](../../tests/e2e/replay/)) keeps its baseline in
[`baseline.json`](baseline.json), beside this page. The file is kept with each release, as
[REQ-T11-07](../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md)
criterion 8 requires, as the record of the release's spreads. Its mode is `pending` until the first paid run: the
maintainer runs `tests/e2e/replay/test_paid.py` with `HSCAFFOLD_REPLAY_FULL=1`, which writes the baseline with the cost
and the spreads of its runs. Until then the file holds no spread and no cost. Once it is written, it records the spread of
the current engine at the release. Each paid run compares the changed engine with a fresh run of the current one, for
each shipped pack, agent pack or catalogue tier that changed; the run does not read `baseline.json` for that comparison,
and it writes the file afterwards, from the current engine's spreads.

### The engine, installed from its built wheel

The engine is not run from the source tree. `EngineInstall` (`tests/e2e/benchmark/install/`) builds the package into a
wheel, creates a new environment with Python 3.13, installs the wheel into it, and runs the `hscaffold` script of that
environment. The contender that is Harness-Scaffold is therefore measured as a user would install it.

### The CI part: stand-in agents

Continuous integration does not call a paid model. It runs the same script with stand-in agents
(`tests/e2e/benchmark/agent/stand_in_agent.py`), which answer each agent step with fixed output. A run in this mode is
labelled `stand-in`, and its result says that no contender's score holds until the full run. The CI part checks that
the script runs, that the commands and probes work, and that the result page is written in the shape of
`ResultPage`. Its scores are not the head-to-head's result.

The claims of the documentation are checked by `tests/e2e/benchmark/claim/`: a line that says one tool beats another
on a criterion the result does not show fails the check.

### How the maintainer runs the paid full run

The full run uses the real tools, so it costs money. The maintainer runs it once a release is prepared, with these
variables set:

| Variable | Meaning |
| --- | --- |
| `HSCAFFOLD_BENCHMARK_FULL` | Set to `1` to allow the paid run. Without it, the test is skipped |
| `HSCAFFOLD_BENCHMARK_BMAD_VERSION` | The version of BMAD to run. Required with the next one |
| `HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION` | The version of OpenSpec to run |
| `HSCAFFOLD_BENCHMARK_RUNS` | How many times each model-dependent measure is repeated. The median of the runs is scored |
| `HSCAFFOLD_BENCHMARK_MINUTES` | An optional YAML file of the minutes the maintainer recorded during the run |

```bash
HSCAFFOLD_BENCHMARK_FULL=1 \
HSCAFFOLD_BENCHMARK_BMAD_VERSION=<version> \
HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION=<version> \
HSCAFFOLD_BENCHMARK_RUNS=<runs> \
HSCAFFOLD_BENCHMARK_MINUTES=<file> \
uv run pytest tests/e2e/benchmark/test_full.py
```

The run writes its page to `docs/head-to-head/result.md`, which replaces the pending result. The page is then checked by
`uv run pytest tests/e2e/benchmark/claim -n 2`.

## 🕸️ Code graph

> No code graph: this folder holds a method page and no code, so graphify has nothing to draw.

## 📁 Structure

```text
head-to-head/
├── README.md      # This page: the method of the head-to-head
├── baseline.json  # The replay suite's baseline, kept with each release, pending the first paid run
└── result.md      # The result of the head-to-head, pending the full run, published on the site with each release
```

## 🚀 Usage

The files of the head-to-head:

- [`result.md`](result.md): the result of the head-to-head, pending the full run. It is published on the documentation
  site, in its Head-to-head section, with each release. This method page stays out of the site.
- [`tests/e2e/benchmark/`](../../tests/e2e/benchmark/): the script, its samples, its contender plans and its checks.
- [`src/hscaffold/conf/app.yaml`](../../src/hscaffold/conf/app.yaml): the `head-to-head` section, with the steps, the
  measures, the criteria and their next steps.

<p align="center"><sub>Part of <a href="../README.md">Harness-Scaffold</a>, the documentation of the engine · Apache-2.0</sub></p>
