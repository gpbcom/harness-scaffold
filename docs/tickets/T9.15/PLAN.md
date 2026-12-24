# 🎫 T9.15: The head-to-head against BMAD and OpenSpec

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)
- [📜 D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T06-18: Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.15 builds the scripted head-to-head against BMAD and OpenSpec. All of its code goes in `tests/e2e/benchmark/`, its data goes in a new `head-to-head` section of `src/hscaffold/conf/app.yaml` that no engine code reads, and its result and method go in `docs/head-to-head/`. No engine code changes (D47).

**Wave 1: eight test-writer tasks (K01 to K08).** They cover:
- the criteria catalogue and the contender plans;
- the stand-in agent, the usage-recording wrapper, the step runner and the probes;
- the two sample projects;
- the measures: person's minutes, defects after the merge, ambiguities found;
- the spread across runs and the scoring, where a tie is a gap;
- the result page and the claim check;
- the install from the built wheel;
- the harness part with stand-in agents (CI) and the maintainer's full run.

**Implementation, in dependency order:**
- **K09:** the catalogue section and its reader.
- **K10:** the contender plans (YAML per contender and the `harness.yaml` replayed for the new sample).
- **K11:** the agent stand-in, wrapper and usage log.
- **K12:** the samples.
- **K13:** the wheel install.
- **K14:** the step and probe runners.
- **K15:** the measures.
- **K16:** the spread.
- **K17:** the score.
- **K18:** the page and the claim check.
- **K19:** the `HeadToHead` orchestration.

**Documents, after the code:**
- **K20:** `docs/head-to-head/README.md` (the method) and `result.md`, which records the result pending the full run, with no claim.
- **K21:** the READMEs of `tests/e2e/benchmark/`, `tests/e2e/` and `src/hscaffold/conf/`.

**One ownership problem:** `src/hscaffold/conf/README.md` is held by T7.10. Under the start rule, T9.15 therefore waits for T7.10.

Each test-writer task and its implementer task share one interface text, written in full in both.

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the requirement and the decisions that state them.
- The win condition is worded three ways: the roadmap row asks "at least as high as each other tool, or the report lists the criterion and its gap", D46 "at least as well rated", and REQ-T11-06 lists as a gap each criterion Harness-Scaffold "does not win". The ticket takes the strictest: a tie is listed as a gap.
- "The same scores" of the roadmap row is read with REQ-T11-06 criterion 5: measures that depend on a model are reported with their spread, and the specifications set no tolerance for how that spread turns into a score.
- The specifications do not describe the two sample projects beyond "one new and one existing", the steps each contender is taken through, the scoring method, or how the person's minutes and the defects found after the merge are measured. The plan proposes them, and the person approves them.
- The full run with the real tools is paid and is the maintainer's: no agent of the ticket installs credentials or starts a paid run. How the result in `docs/head-to-head/` is filled before that run is not stated.
- The versions of BMAD and OpenSpec to run are not fixed: REQ-T11-06 asks only that the version run be recorded, so the script takes them as inputs and writes them in the result.
- The specifications name the criteria only through D46 and REQ-T11-06, and give no full list: the catalogue holds the criteria D46 names, the maintainer may add rows to it, and a criterion with no row is not scored.
- `docs/head-to-head/` is Proposed in REQ-T11-06 and named by the roadmap row, which the ticket follows.
- The ticket graph gives T9.15 the prerequisites T3.28, T3.31, T3.33, T3.34, T3.36, T3.37, T4.12, T5.18, T5.21, T5.22, T5.28, T7.11 and T9.02.
- The criteria catalogue is a new `head-to-head` section of `src/hscaffold/conf/app.yaml`, as TICKET.md asks ("a criteria catalogue of the engine's conf/") and as the one-section-per-catalogue rule requires. No module of `src/hscaffold/` reads it, so the engine's code and behaviour stay unchanged (D47, acceptance criterion 10). Only `tests/e2e/benchmark/` reads it.
- `src/hscaffold/conf/README.md` must be updated for the new section (TKT-29), and T7.10 holds it. Under the start rule (TKT-16), T9.15 therefore waits until T7.10 is done.
- The catalogue's criteria are the items D46 names: those of its choice (approval gates, one commit per ticket, file ownership, the start rule, managed and drift-checked files, specifications with IDs, the reach of AI tools) and those of its context (the reach of trackers, elicitation, the change format, the checks of wording). Then come the three criteria nobody wins (contradictions, terminology drift, meaning across the corpus) and the measures (tokens, time, the person's minutes, defects after the merge, ambiguities found). Cost is reported but not scored. The maintainer may add rows; a criterion with no row is not scored.
- The win condition is the strictest of the three wordings, as TICKET.md takes it: Harness-Scaffold wins a criterion only when it is strictly best. A tie, a loss, or a contender that was not measured is listed as a gap with the next step the catalogue gives.
- Repeatability (criterion 4): the measures that depend on a model are scored on the median of the repeated runs (2 by default) and reported with their low, high and run count. The checks and the versions must be equal between runs, and any that differ are listed as unstable. The specifications set no tolerance.
- Tokens and cost are read the same way for every contender. A wrapper named `claude` stands first on the PATH, forwards every call to the real Claude Code (in the full run) or to a stand-in (in CI), and logs the usage of Claude Code's JSON output. This assumes Claude Code is the AI tool that BMAD, OpenSpec and Harness-Scaffold all run on in the head-to-head.
- The person's minutes are, by default, the number of interventions (approvals and answers) each step of a contender's plan declares, times 2.0 minutes from the catalogue. In the full run, the maintainer may record the measured minutes in a YAML file named by `HSCAFFOLD_BENCHMARK_MINUTES`, and those take precedence.
- Defects found after the merge are the failures and errors of each sample's hidden acceptance tests, run on the project after the merge step. Ambiguities found are the seeded items of each sample (vague word, placeholder, contradiction, terminology drift, meaning across the corpus) whose marker phrase appears in the contender's step outputs.
- The two samples are proposed by the plan, since the specifications do not describe them. The new one is a small `reading` package (a reading list). The existing one is a small `ledger` package with its tests and requirements, asked to gain monthly totals. Every file of the samples is stored with a `.txt` suffix and no underscore in its name, so the convention tests (kebab-case-files and the Python rules) do not judge them.
- The commands for BMAD and OpenSpec (their npm packages, install commands and slash-command prompts) are not stated by the specifications. They are written as YAML data under `tests/e2e/benchmark/contender/`, marked for the maintainer to confirm before the paid full run. Their versions are inputs (`HSCAFFOLD_BENCHMARK_BMAD_VERSION`, `HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION`) and are recorded in the result.
- The 'script' of REQ-T11-06 is a pytest test in `tests/e2e/benchmark/`. The CI harness part (`run/test_run.py`) runs Harness-Scaffold only, with the stand-in agent, so BMAD and OpenSpec are 'not measured' and every criterion is a gap there. The full run (`test_full.py`) is skipped unless the maintainer sets `HSCAFFOLD_BENCHMARK_FULL=1`; no agent of the ticket installs credentials or starts a paid run.
- Before the maintainer's full run, `docs/head-to-head/result.md` states that the run is pending, leaves every contender 'not measured' and makes no claim. `docs/head-to-head/README.md` holds the method. A claim check over the repository's READMEs and its `docs/` pages (except `docs/specs/` and `docs/tickets/`) refuses any line that claims to beat BMAD or OpenSpec on a criterion the result does not show Harness-Scaffold winning.
- The engine is installed from the wheel that `uv build` makes from the working tree, into an environment of its own, rather than from PyPI. The additions of P3 to P7 that the run uses are listed in `harness-scaffold.yaml` (T3.28, T3.31, T3.33, T3.34, T3.36, T3.37, T4.12, T5.18, T5.21, T5.22, T5.28, T7.11). The Linear adapter (T4.12) needs a tracker account and stays out of the CI run.
- The READMEs of `tests/` are left out of the README shape check (test folders are excluded), so `tests/e2e/benchmark/README.md` and `tests/e2e/README.md` are judged by their content, not by `readmes.py check`.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K11](#k11), [K12](#k12), [K13](#k13) | 4 of 4 |
| 3 | [K10](#k10) | 1 of 1 |
| 4 | [K14](#k14) | 1 of 1 |
| 5 | [K15](#k15) | 1 of 1 |
| 6 | [K16](#k16), [K17](#k17) | 2 of 2 |
| 7 | [K18](#k18) | 1 of 1 |
| 8 | [K19](#k19) | 1 of 1 |
| 9 | [K20](#k20), [K21](#k21) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the criteria catalogue and the contender plans | 🧪 test-writer | none | [K09](#k09), [K10](#k10) |
| 1 | [K02](#k02) Tests: the stand-in agent, the usage wrapper, the step runner and the probes | 🧪 test-writer | none | [K11](#k11), [K14](#k14) |
| 1 | [K03](#k03) Tests: the two sample projects | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests: the person's minutes, the defects after the merge and the ambiguities found | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K05](#k05) Tests: the spread across runs and the scoring of the matrix | 🧪 test-writer | none | [K16](#k16), [K17](#k17) |
| 1 | [K06](#k06) Tests: the result page and the claim check | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K07](#k07) Tests: the engine installed from its built package | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K08](#k08) Tests: the harness part with stand-in agents, and the maintainer's full run | 🧪 test-writer | none | [K19](#k19) |
| 2 | [K09](#k09) The criteria catalogue: the head-to-head section of conf/app.yaml and its reader | 🐍 implementer | [K01](#k01) | [K10](#k10), [K17](#k17), [K19](#k19), [K21](#k21) |
| 2 | [K11](#k11) The stand-in agent, the usage wrapper and the usage log | 🐍 implementer | [K02](#k02) | [K14](#k14), [K19](#k19) |
| 2 | [K12](#k12) The two sample projects: a new reading list and an existing ledger | 🐍 implementer | [K03](#k03) | [K19](#k19) |
| 2 | [K13](#k13) The engine installed from its built wheel | 🐍 implementer | [K07](#k07) | [K19](#k19) |
| 3 | [K10](#k10) The contender plans: BMAD, OpenSpec and Harness-Scaffold taken through the same steps | 🐍 implementer | [K01](#k01), [K09](#k09) | [K14](#k14), [K19](#k19) |
| 4 | [K14](#k14) The step runner and the probes | 🐍 implementer | [K02](#k02), [K10](#k10), [K11](#k11) | [K15](#k15), [K19](#k19) |
| 5 | [K15](#k15) The measures: the person's minutes, the defects after the merge and the ambiguities found | 🐍 implementer | [K04](#k04), [K14](#k14) | [K16](#k16), [K17](#k17), [K19](#k19) |
| 6 | [K16](#k16) The spread of the measures across repeated runs | 🐍 implementer | [K05](#k05), [K15](#k15) | [K18](#k18), [K19](#k19) |
| 6 | [K17](#k17) The re-scored matrix: winners, ties and losses as gaps | 🐍 implementer | [K05](#k05), [K09](#k09), [K15](#k15) | [K18](#k18), [K19](#k19) |
| 7 | [K18](#k18) The result page and the claim check | 🐍 implementer | [K06](#k06), [K16](#k16), [K17](#k17) | [K19](#k19) |
| 8 | [K19](#k19) The head-to-head run: every contender through the same steps on both samples | 🐍 implementer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | [K20](#k20), [K21](#k21) |
| 9 | [K20](#k20) The head-to-head's method and result pages in docs/head-to-head/ | 📝 doc-writer | [K19](#k19) | none |
| 9 | [K21](#k21) The READMEs of the benchmark, of tests/e2e and of conf/ | 📝 doc-writer | [K19](#k19), [K09](#k09) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the criteria catalogue and the contender plans"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the stand-in agent, the usage wrapper, the step runner and the probes"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the two sample projects"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the person's minutes, the defects after the merge and the ambiguities found"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the spread across runs and the scoring of the matrix"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the result page and the claim check"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the engine installed from its built package"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the harness part with stand-in agents, and the maintainer's full run"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The criteria catalogue: the head-to-head section of conf/app.yaml and its reader"]:::implementer
    K11["K11 · 🐍 implementer<br/>The stand-in agent, the usage wrapper and the usage log"]:::implementer
    K12["K12 · 🐍 implementer<br/>The two sample projects: a new reading list and an existing ledger"]:::implementer
    K13["K13 · 🐍 implementer<br/>The engine installed from its built wheel"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The contender plans: BMAD, OpenSpec and Harness-Scaffold taken through the same steps"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The step runner and the probes"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The measures: the person's minutes, the defects after the merge and the ambiguities found"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The spread of the measures across repeated runs"]:::implementer
    K17["K17 · 🐍 implementer<br/>The re-scored matrix: winners, ties and losses as gaps"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 🐍 implementer<br/>The result page and the claim check"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K19["K19 · 🐍 implementer<br/>The head-to-head run: every contender through the same steps on both samples"]:::implementer
  end
  subgraph W9["Wave 9"]
    direction TB
    K20["K20 · 📝 doc-writer<br/>The head-to-head's method and result pages in docs/head-to-head/"]:::doc_writer
    K21["K21 · 📝 doc-writer<br/>The READMEs of the benchmark, of tests/e2e and of conf/"]:::doc_writer
  end
  K01 --> K09
  K02 --> K11
  K03 --> K12
  K07 --> K13
  K01 --> K10
  K09 --> K10
  K02 --> K14
  K10 --> K14
  K11 --> K14
  K04 --> K15
  K14 --> K15
  K05 --> K16
  K15 --> K16
  K05 --> K17
  K09 --> K17
  K15 --> K17
  K06 --> K18
  K16 --> K18
  K17 --> K18
  K08 --> K19
  K09 --> K19
  K10 --> K19
  K11 --> K19
  K12 --> K19
  K13 --> K19
  K14 --> K19
  K15 --> K19
  K16 --> K19
  K17 --> K19
  K18 --> K19
  K19 --> K20
  K19 --> K21
  K09 --> K21
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the criteria catalogue and the contender plans

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/catalog/test_catalog.py`
- `tests/e2e/benchmark/contender/test_contender.py`

**Done when:** Both test files exist and `uv run ruff check tests/e2e/benchmark/catalog tests/e2e/benchmark/contender` passes. `uv run pytest tests/e2e/benchmark/catalog tests/e2e/benchmark/contender -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of the criteria catalogue (`HeadToHeadCatalog`, `Criterion`) and of the contender plans (`ContenderPlan`, `PlannedCommand`). The modules are written later by K09 and K10 to the interface below. Do not write them.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 1, 3 and 6.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): the criteria it names, the three criteria nobody wins, and community and maturity tracked but not scored.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).
- T11 (docs/specs/03-technical/t11-documentation/README.md).

`tests/e2e/benchmark/catalog/test_catalog.py` holds one class, `TestHeadToHeadCatalog`, with these tests:
- **The shipped section, read with `HeadToHeadCatalog()`:**
  - The samples are `[new, existing]`.
  - The steps are `[install, set-up, specify, plan, build, review, merge]`.
  - The measures are the six of the interface.
  - The model measures are a subset of the measures.
  - The criteria hold one row per check and one per measure except `cost-usd`.
  - Every row's id equals its measure.
  - `nobody_wins` is true exactly for `contradictions`, `terminology-drift` and `corpus-meaning`.
  - The D46 items are present: `approval-gates`, `one-commit-per-ticket`, `file-ownership`, `start-rule`, `drift-checked-files`, `spec-ids` and `ai-tool-reach`.
  - `community` and `maturity` are in `tracked()` and are never a criterion id.
  - `minutes_per_intervention()` is 2.0.
  - The lower-is-better measures are `tokens`, `time-s`, `person-minutes` and `defects-after-merge`. `ambiguities-found` is higher-is-better, and so is every check.
- **Refusals, each on an `app.yaml` written in `tmp_path` and read with `AppConfigFile(path=...)`:**
  - A missing section raises `SEAppConfigSectionMissing`.
  - Each of these raises `ValueError` naming the criterion id: a row whose `better` is `sideways`, a row whose measure is unknown, an id that repeats, and a row whose id is `community`.

`tests/e2e/benchmark/contender/test_contender.py` holds one class, `TestContenderPlan`, with these tests:
- **The three shipped plans (`bmad`, `openspec`, `harness-scaffold`), each built with version `0.0.0`:**
  - `check(catalog.steps(), catalog.samples())` passes, so every contender has the same steps for both samples (criterion 1).
  - Every step of `plan`, `build` and `review` holds at least one command of kind `agent`.
  - Every key of `probes()` is a check of the catalogue.
  - The `version` placeholder appears in the version command or in the install step of `bmad` and of `openspec`, because the version run is an input.
  - The install step of `harness-scaffold` uses the `{engine}` placeholder, for both samples, and never runs `uv run` on the source tree.
  - `additions()` of `harness-scaffold` holds T3.28, T3.31, T3.33, T3.34, T3.36, T3.37, T4.12, T5.18, T5.21, T5.22, T5.28 and T7.11 (the additions of P3 to P7).
- **Refusals, each on a YAML written in `tmp_path` and passed as `folder`:**
  - A missing file raises `ValueError`.
  - Each of these makes `check` raise `ValueError` naming the step: a missing step, an extra step, an unknown kind, and negative interventions.
  - `step_commands` raises `ValueError` for an unknown sample.

Write the tests as sentences, one `Test<Subject>` class per file, no `__init__.py`. Put nothing at module level but imports and classes: fixtures and constants are methods and `ClassVar`s. Use `List`, `Dict`... from `typing`, and never `Any`, `object` or `|`. Follow AGENT.md's Tests section.

Interface (the tests and the code meet on it): tests/e2e/benchmark/catalog/criterion.py
- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str ("higher" or "lower"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)

tests/e2e/benchmark/catalog/catalog.py
- class HeadToHeadCatalog:
  - SECTION: ClassVar[str] = "head-to-head"
  - BETTER: ClassVar[Tuple[str, ...]] = ("higher", "lower")
  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())
  - def samples(self) -> List[str]
  - def steps(self) -> List[str]
  - def measures(self) -> List[str]
  - def model_measures(self) -> List[str]
  - def checks(self) -> List[str]
  - def tracked(self) -> List[str]
  - def minutes_per_intervention(self) -> float
  - def criteria(self) -> List[Criterion]  (in file order)
  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().

Section head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):
  samples: [new, existing]
  steps: [install, set-up, specify, plan, build, review, merge]
  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]
  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]
  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]
  tracked: [community, maturity]
  minutes-per-intervention: 2.0
  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.

tests/e2e/benchmark/contender/command.py
- class PlannedCommand(NamedTuple): step: str; kind: str ("command": a program run as is, or "agent": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)

tests/e2e/benchmark/contender/contender.py
- class ContenderPlan:
  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds &lt;contender>.yaml)
  - CONTENDERS: ClassVar[Tuple[str, ...]] = ("bmad", "openspec", "harness-scaffold")
  - SUBJECT: ClassVar[str] = "harness-scaffold"
  - KINDS: ClassVar[Tuple[str, ...]] = ("command", "agent")
  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads &lt;folder>/&lt;contender>.yaml with yaml.safe_load and encoding="utf-8")
  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None
  - def requires(self) -> List[str]
  - def available(self) -> bool  (every requires() program found by shutil.which)
  - def version_command(self) -> List[str]
  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]
  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)
  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)
  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.

YAML of tests/e2e/benchmark/contender/&lt;contender>.yaml (kebab-case keys):
  requires: [program, ...]
  version: [program, argument, ...]
  steps: {&lt;step>: {&lt;sample>: [{kind: command|agent, run: [program, argument, ...], interventions: &lt;int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)
  probes: {&lt;check>: [[program, argument, ...], ...]}
  additions: [T3.28, ...]  (harness-scaffold.yaml only)
tests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.

### <a id="k02"></a>K02: Tests: the stand-in agent, the usage wrapper, the step runner and the probes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/agent/test_usage.py`
- `tests/e2e/benchmark/step/test_step.py`
- `tests/e2e/benchmark/probe/test_probe.py`

**Done when:** The three test files exist and `uv run ruff check tests/e2e/benchmark/agent tests/e2e/benchmark/step tests/e2e/benchmark/probe` passes. Their pytest run fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of the classes that run one step of a contender and measure it: `StandInAgent`, `AgentWrapper`, `UsageLog`, `StepRunner`, `MeasuredStep` and `ProbeRunner`. K11 and K14 write the modules later, to the interface below.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): criterion 2 (time and tokens measured), criterion 7 (tokens and cost reported) and the Tests section (stand-in agents in CI).
- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): the tokens of each step.
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Skip every test of these three files on `win32`, because the stand-ins are shebang scripts.

`agent/test_usage.py` holds one class, `TestUsageLog`, with these tests:
- The stand-in, written in `tmp_path`, prints the one JSON result line of the interface and exits 0.
- The wrapper, written in another folder with the stand-in as target, prints the same stdout, passes the exit code through, and appends one line to the log.
- A target that prints no usage appends nothing.
- `mark` is 0 for a missing log.
- `since(mark)` sums only the lines after the mark.
- A malformed line raises `ValueError` naming its line number.
- The wrapper refuses a folder that is the target's own folder.

`step/test_step.py` holds one class, `TestStepRunner`, with these tests:
- The placeholders `{project}` and `{version}` are replaced.
- A missing placeholder value raises `ValueError` naming it.
- A command step records its exit code, its output and a `time_s` of at least 0, with zero tokens.
- An agent step run through the wrapper on the PATH (the environment's PATH begins with the wrapper's folder) records 1200 input tokens, 300 output tokens and a cost of 0.0105.
- `interventions` is copied from the command.
- A timeout (`timeout_s=1` on `[sys.executable, -c, 'import time; time.sleep(5)']`) gives 124.
- A program that does not exist gives 127.
- stdin is closed: a command that reads stdin ends at once.

`probe/test_probe.py` holds one class, `TestProbeRunner`, with these tests:
- A probe whose last line is `3` gives 3.0.
- A probe that exits 0 with text gives 1.0.
- A failing first command gives 0.0 and the second command is never run (it would write a file).
- An empty list gives 0.0.
- Placeholders are replaced.

Use real processes (`sys.executable -c ...`) and no mocks. Write the tests as sentences, one `Test<Subject>` class per file, nothing at module level but imports and classes. Use `typing` generics, and never `Any`, `object` or `|`.

Interface (the tests and the code meet on it): tests/e2e/benchmark/agent/stand_in_agent.py
- class StandInAgent:
  - NAME: ClassVar[str] = "claude"
  - INPUT_TOKENS: ClassVar[int] = 1200
  - OUTPUT_TOKENS: ClassVar[int] = 300
  - COST_USD: ClassVar[float] = 0.0105
  - SOURCE: ClassVar[str]  (the Python source of the stand-in)
  - def write(self, folder: Path) -> Path  (writes &lt;folder>/claude with the shebang #!&lt;sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {"type": "result", "subtype": "success", "is_error": false, "result": "stand-in", "usage": {"input_tokens": 1200, "output_tokens": 300}, "total_cost_usd": 0.0105} and exits 0)

tests/e2e/benchmark/agent/wrapper.py
- class AgentWrapper:
  - NAME: ClassVar[str] = "claude"
  - SOURCE: ClassVar[str]
  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable &lt;folder>/claude, with the shebang #!&lt;sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding "usage", it appends to `log` one JSON line {"input_tokens": int, "output_tokens": int, "cost_usd": float}, the cost taken from "total_cost_usd" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)

tests/e2e/benchmark/agent/usage.py
- class UsageLog:
  - def __init__(self, path: Path) -> None  (attribute path)
  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)
  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)
  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.

tests/e2e/benchmark/step/result.py
- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)

tests/e2e/benchmark/step/step.py
- class StepRunner:
  - TIMEOUT_S: ClassVar[int] = 3600
  - TIMEOUT_EXIT: ClassVar[int] = 124
  - MISSING_EXIT: ClassVar[int] = 127
  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)
  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)
  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind "agent", the tokens and the cost are usage.since(the mark taken just before the run); for "command" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)

tests/e2e/benchmark/probe/probe.py
- class ProbeRunner:
  - TIMEOUT_S: ClassVar[int] = 600
  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None
  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)

Used from another task (K10), as pinned there:
- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str ("command" or "agent"); arguments: List[str]; interventions: int

### <a id="k03"></a>K03: Tests: the two sample projects

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/sample/test_sample.py`

**Done when:** The test file exists and `uv run ruff check tests/e2e/benchmark/sample` passes. `uv run pytest tests/e2e/benchmark/sample -n 2` fails only because `tests/e2e/benchmark/sample/sample.py` and the data do not exist yet.

**Brief:**

Write the tests of `SampleProject`, the two sample projects every contender is taken through: one new, one existing. K12 writes the module and the sample data later, to the interface below.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): "the same two sample projects, one new and one existing", and its Tests section.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

`tests/e2e/benchmark/sample/test_sample.py` holds one class, `TestSampleProject`, with these tests:
- `NAMES` is `("new", "existing")`, and an unknown name raises `ValueError`.
- `stored_name` behaves as the interface's examples show.
- **The copy:**
  - Copying `existing` into `tmp_path` writes `src/ledger/ledger.py`, `test/test_ledger.py`, `pyproject.toml`, `README.md`, `doc/requirements.md` and `BRIEF.md`, and leaves no file ending in `.txt`.
  - Copying `new` writes `BRIEF.md` only, besides `.git`.
  - `git log --oneline` of a copy shows exactly one commit, `Sample <name>`, and `git status --porcelain` is empty.
  - Copying into a folder that is not empty raises `ValueError`.
- **The seeded ambiguities, for both samples:**
  - `seeded.yaml` loads as a list of items, each with an id, a kind and a non-empty marker.
  - Every kind is in `vague-word`, `placeholder`, `contradictions`, `terminology-drift` and `corpus-meaning`, and each of the last three kinds appears at least once across the two samples.
  - Every marker appears, case-insensitively, in the brief or in a file of the copied project, so a contender can find it.
- **The acceptance tests:**
  - Each sample's `acceptance/` holds at least one `*.py.txt`.
  - Run with `sys.executable -m pytest` on a copy of the acceptance folder (stored names), with `PYTHONPATH` set to the bare copied project's `src` and root, they fail.
  - The existing project's own tests (`test/test_ledger.py`) pass on the bare copy.

Skip when `git` is not on the PATH. Write the tests as sentences, one class, nothing at module level but imports and classes. Use no mocks.

Interface (the tests and the code meet on it): tests/e2e/benchmark/sample/sample.py
- class SampleProject:
  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent)
  - SUFFIX: ClassVar[str] = ".txt"
  - BRIEF: ClassVar[str] = "BRIEF.md"
  - NAMES: ClassVar[Tuple[str, ...]] = ("new", "existing")
  - def __init__(self, name: str, folder: Optional[Path] = None) -> None  (attribute name; folder defaults to FOLDER; raises ValueError for a name not in NAMES)
  - def brief(self) -> str  (the text of &lt;folder>/&lt;name>/brief.md)
  - def seeded(self) -> Path  (&lt;folder>/&lt;name>/seeded.yaml)
  - def acceptance(self) -> Path  (&lt;folder>/&lt;name>/acceptance/)
  - def stored_name(self, name: str) -> str  (the name a stored file takes once copied: the trailing ".txt" is dropped, then, for a name ending in ".py", every "-" becomes "_". So "test-monthly.py.txt" becomes "test_monthly.py" and "README.md.txt" becomes "README.md")
  - def copy(self, target: Path) -> Path  (raises ValueError when target exists and is not empty. Copies every file of &lt;folder>/&lt;name>/project/ (the new sample has none) under its stored_name, at the same relative folder, and writes brief() to BRIEF.md at the root. Then runs `git init -b main`, sets the local user.name "Head to head" and user.email "head-to-head@example.com", commits every file once with the message "Sample &lt;name>", and returns target)

Data (no stored file name holds an underscore: kebab-case-files):
- sample/new/brief.md: the brief of a new product, the Python package `reading` (src/reading/reading.py) with class ReadingList: add(title: str) -> None, mark_read(title: str) -> None, unread() -> List[str]
- sample/new/seeded.yaml and sample/new/acceptance/test-reading.py.txt
- sample/existing/brief.md: the change asked of the existing ledger, monthly totals: Ledger.monthly_total(year: int, month: int) -> int
- sample/existing/seeded.yaml and sample/existing/acceptance/test-monthly.py.txt
- sample/existing/project/: pyproject.toml.txt, README.md.txt, src/ledger/ledger.py.txt (class Ledger: add(amount_cents: int, category: str, day: date) -> None, total() -> int), test/test-ledger.py.txt, doc/requirements.md.txt
- seeded.yaml: a YAML list of {id: kebab-case and unique, kind: vague-word | placeholder | contradictions | terminology-drift | corpus-meaning, marker: a phrase that appears in the brief or the project's documents of that sample}
- acceptance/*.py.txt: pytest tests that import the product (`from reading.reading import ReadingList`, `from ledger.ledger import Ledger`) and fail on the bare copy of the sample

### <a id="k04"></a>K04: Tests: the person's minutes, the defects after the merge and the ambiguities found

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/measure/test_minute.py`
- `tests/e2e/benchmark/measure/defect/test_defect.py`
- `tests/e2e/benchmark/measure/ambiguity/test_ambiguity.py`

**Done when:** The three test files exist and `uv run ruff check tests/e2e/benchmark/measure` passes. `uv run pytest tests/e2e/benchmark/measure -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of three measures: `PersonMinutes`, `DefectCount` and `AmbiguityCount`. Also check that `ContenderMeasures` holds what a contender's run on one sample measured. K15 writes the modules later, to the interface below.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 2: tokens, time, the person's minutes, defects found after the merge and ambiguities found.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

`measure/test_minute.py` holds one class, `TestPersonMinutes`, with these tests:
- With no recorded file, the minutes are interventions × the per-intervention rate (3 interventions at 2.0 give 6.0).
- A recorded YAML that names the pair wins.
- A recorded YAML that does not name the pair falls back to the rate.
- These raise `ValueError`: a negative rate, a negative recorded value, and a recorded file that is a list.
- `ContenderMeasures` keeps its five fields, in the interface's order.

`measure/defect/test_defect.py` holds one class, `TestDefectCount`. Build every acceptance folder and project in `tmp_path`, with `*.py.txt` files written by the test. The tests are:
- Two failing tests and one passing test count 2.
- A test that imports a module of the project's `src/` passes when the project holds it.
- A file named `test-a-thing.py.txt` is run as `test_a_thing.py`.
- An acceptance file with a syntax error still counts its `def test_` functions as defects when no report is written. (A collection error yields a report with errors, so check the count is at least 1.)
- `work` receives `report.xml`.

`measure/ambiguity/test_ambiguity.py` holds one class, `TestAmbiguityCount`, with these tests:
- Markers are found case-insensitively.
- `found` returns the ids sorted.
- `by_kind` lists every kind of `KINDS`, with 0 for those not found.
- An unknown kind, a repeated id and an empty marker each raise `ValueError`.

Write the tests as sentences, one `Test<Subject>` class per file, nothing at module level but imports and classes. Use real processes and no mocks.

Interface (the tests and the code meet on it): tests/e2e/benchmark/measure/measure.py
- class ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float] (every measure and check of the catalogue, by name); steps: List[MeasuredStep]

tests/e2e/benchmark/measure/minute.py
- class PersonMinutes:
  - def __init__(self, minutes_per_intervention: float, recorded: Optional[Path] = None) -> None  (recorded: a YAML file {&lt;contender>: {&lt;sample>: &lt;minutes>}} the maintainer writes during a real run)
  - def minutes(self, contender: str, sample: str, interventions: int) -> float  (the recorded minutes when the file names the pair, else interventions * minutes_per_intervention)
  - Raises ValueError for a negative minutes_per_intervention, for a negative recorded value, and for a recorded file that is not that mapping.

tests/e2e/benchmark/measure/defect/defect.py
- class DefectCount:
  - TIMEOUT_S: ClassVar[int] = 600
  - def __init__(self, acceptance: Path, environment: Optional[Dict[str, str]] = None) -> None
  - def count(self, project: Path, work: Path) -> int  (copies every *.py.txt of `acceptance` into `work` under its stored name: ".txt" dropped, then every "-" turned into "_". Runs `sys.executable -m pytest <work> -q -p no:cacheprovider --junitxml=<work>/report.xml` in `work`, with PYTHONPATH set to "&lt;project>/src" + os.pathsep + "&lt;project>" over `environment` (os.environ when None). Returns the failures plus the errors of the report. When no report is written, every acceptance test function (def test_) counts as a defect)

tests/e2e/benchmark/measure/ambiguity/ambiguity.py
- class AmbiguityCount:
  - KINDS: ClassVar[Tuple[str, ...]] = ("vague-word", "placeholder", "contradictions", "terminology-drift", "corpus-meaning")
  - def __init__(self, seeded: Path) -> None  (reads a YAML list of {id, kind, marker}; raises ValueError for an unknown kind, a repeated id or an empty marker)
  - def found(self, text: str) -> List[str]  (the sorted ids of the seeded items whose marker appears in text, case-insensitively)
  - def by_kind(self, text: str) -> Dict[str, int]  (every kind of KINDS mapped to the number found, 0 included)

Used from another task (K14), as pinned there:
- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str

### <a id="k05"></a>K05: Tests: the spread across runs and the scoring of the matrix

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/spread/test_summary.py`
- `tests/e2e/benchmark/score/test_score.py`

**Done when:** Both test files exist and `uv run ruff check tests/e2e/benchmark/spread tests/e2e/benchmark/score` passes. Their pytest run fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of the spread across repeated runs (`RunSummary`, `MeasureSpread`) and of the re-scored matrix (`HeadToHeadScore`, `ScoredCriterion`, `CriterionGap`, `ScoreMatrix`). K16 and K17 write the modules later, to the interface below.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 3, 5, 6 and 7.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): "at least as well rated". The ticket takes the strictest reading of the win condition, so a tie is a gap.
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Build every input by hand from `Criterion`, `ContenderMeasures` and `MeasuredStep` values. Do not read the catalogue.

`spread/test_summary.py` holds one class, `TestRunSummary`, with these tests:
- Three runs with tokens 100, 300 and 200 give a median of 200, a low of 100, a high of 300 and 3 runs.
- The spreads are sorted by contender, sample and measure, and only model measures get one.
- `merged` keeps the first run's order, version and steps, puts the medians in for model measures, and keeps the first run's other values.
- `unstable` is empty when the deterministic values match.
- `unstable` names `<contender>/<sample>/<name>` when a check differs, and `<contender>/<sample>/version` when the version differs.
- No runs, or runs with different pairs, raise `ValueError`.

`score/test_score.py` holds one class, `TestHeadToHeadScore`, with these tests:
- **Wins and losses:**
  - A strict win of harness-scaffold on a higher-is-better check gives that winner and no gap.
  - On a lower-is-better measure, the smallest value wins.
  - A tie for best gives `winner` None and a `tie` gap carrying the criterion's next step.
  - A loss gives a `loss` gap.
- **What is not measured:**
  - A contender with no measures gives None values, no rank, and a `not-measured` gap.
  - A contender whose values lack the measure is treated the same way.
- **Values and ranks:** values are summed over the two samples, and the ranks are dense, ties sharing one.
- **Order and tracked items:** rows and gaps follow the criteria's order, and `tracked` items such as `community` and `maturity` are copied into the matrix and are never a row.
- **Versions and usage:** versions hold each measured contender's version, and usage sums the input plus output tokens and the cost over every step of every sample (criterion 7).
- **Determinism:** scoring the same measures twice gives equal matrices.

Write the tests as sentences, one `Test<Subject>` class per file, nothing at module level but imports and classes.

Interface (the tests and the code meet on it): tests/e2e/benchmark/spread/spread.py
- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int

tests/e2e/benchmark/spread/summary.py
- class RunSummary:
  - def __init__(self, model_measures: Sequence[str]) -> None
  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)
  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)
  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. "&lt;contender>/&lt;sample>/&lt;name>" for each value that is not a model measure and differs between runs, and "&lt;contender>/&lt;sample>/version" when the version differs)
  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.

tests/e2e/benchmark/score/row.py
- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)

tests/e2e/benchmark/score/gap.py
- class CriterionGap(NamedTuple): criterion_id: str; reason: str ("not-measured", "tie" or "loss"); next_step: str

tests/e2e/benchmark/score/matrix.py
- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]

tests/e2e/benchmark/score/score.py
- class HeadToHeadScore:
  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = "harness-scaffold") -> None
  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix
  - Rules:
    - Rows follow the criteria's order.
    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).
    - better "higher" or "lower" orders the values.
    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: "not-measured" if any contender is not measured, "tie" if the subject shares the best value, else "loss". Gaps follow the criteria's order.
    - A tracked item is never a row, and `tracked` is copied into the matrix.
    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.
    - usage is summed from the steps.

Used from other tasks, as pinned there:
- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str ("higher" or "lower"); next_step: str; nobody_wins: bool
- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]
- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str

### <a id="k06"></a>K06: Tests: the result page and the claim check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/page/test_page.py`
- `tests/e2e/benchmark/claim/test_claim.py`

**Done when:** Both test files exist and `uv run ruff check tests/e2e/benchmark/page tests/e2e/benchmark/claim` passes. Their pytest run fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of the result page (`ResultPage`) and of the claim check (`ClaimCheck`), which refuses a page that claims to beat a contender on a criterion the result does not show. K18 writes the modules later, to the interface below.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 3, 4, 5, 6 and 7, and its Measure: "Claims in the documentation with no row in the result: 0".
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): "No claim of beats is made before the head-to-head runs".
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Build the `ScoreMatrix`, `ScoredCriterion`, `CriterionGap`, `Criterion` and `MeasureSpread` values by hand.

`page/test_page.py` holds one class, `TestResultPage`, with these tests:
- The text starts with `TITLE`, and the `SECTIONS` follow in order.
- `stand-in` mode writes the stand-in line, and an unknown mode raises `ValueError`.
- A value not measured reads `not measured`, and a row without a winner reads `none`.
- Gaps list the criterion id, the reason and the next step, or `None.` when there are none.
- Every `MeasureSpread` is a row.
- `Stable.` is written when nothing is unstable, and each unstable name is written otherwise.
- Tokens and cost show the cost with 4 decimals.
- Community and maturity are under `Tracked, not scored` and never in the matrix.
- Two renders of the same input are equal.
- The rendered text holds no match of `ClaimCheck.PATTERN`.
- `write` creates its parent folders and writes UTF-8 with `\n` line endings.

`claim/test_claim.py` holds one class, `TestClaimCheck`, with these tests:
- **On a root built in `tmp_path`, holding `README.md` and `docs/guide.md`:**
  - A line "Harness-Scaffold beats BMAD on approval gates." is reported as `docs/guide.md:<line>` when the matrix is None.
  - The same line is not reported when the matrix has `approval-gates` won by harness-scaffold.
  - It is reported when the `approval-gates` row has no winner.
  - A line that names no contender is never a claim.
  - Pages under `docs/specs/` and `docs/tickets/` are left out.
  - `pages()` is sorted and holds no duplicate.
- **On the real repository root** (`Path(__file__).resolve().parents[4]`): `claims(None)` is empty. No page of the repository may claim to beat BMAD or OpenSpec before the full run.

Write the tests as sentences, one `Test<Subject>` class per file, nothing at module level but imports and classes.

Interface (the tests and the code meet on it): tests/e2e/benchmark/page/page.py
- class ResultPage:
  - TITLE: ClassVar[str] = "# The head-to-head against BMAD and OpenSpec: the result"
  - MODES: ClassVar[Tuple[str, ...]] = ("stand-in", "full")
  - STAND_IN_LINE: ClassVar[str] = "Stand-in agents: no contender's score holds until the full run."
  - SECTIONS: ClassVar[Tuple[str, ...]] = ("## Run", "## Versions", "## Matrix", "## Gaps", "## Spread", "## Stability", "## Tokens and cost", "## Tracked, not scored")
  - def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str  (raises ValueError for a mode not in MODES. The text is TITLE, then the SECTIONS in that order:
    - Run: the mode, and STAND_IN_LINE in "stand-in" mode.
    - Versions: one table row per contender of matrix.versions.
    - Matrix: one table row per ScoredCriterion, with the id, the title, one column per contender (the value with 2 decimals, or "not measured") and the winner or "none".
    - Gaps: one table row per CriterionGap (criterion id, reason, next step), or the line "None." when there is none.
    - Spread: one table row per MeasureSpread (contender, sample, measure, median, low, high, runs).
    - Stability: "Stable." when unstable is empty, else one bullet per name.
    - Tokens and cost: one table row per contender of matrix.usage (tokens, and the cost in USD with 4 decimals).
    - Tracked, not scored: one bullet per tracked item, reading "&lt;item>: tracked beside the result, not scored".
    It holds no date or time, so the same input renders the same text, and none of the words ClaimCheck.PATTERN matches)
  - def write(self, text: str, target: Path) -> Path  (UTF-8, newline "\n", parent folders created; returns target)

tests/e2e/benchmark/claim/claim.py
- class ClaimCheck:
  - PATTERN: ClassVar[str]  (a case-insensitive regular expression of a claim: one of beat, beats, outperform, outperforms, better than or wins against, on the same line as BMAD or OpenSpec)
  - SUBJECT: ClassVar[str] = "harness-scaffold"
  - EXCLUDED: ClassVar[Tuple[str, ...]] = ("docs/specs/", "docs/tickets/")
  - SKIPPED: ClassVar[Tuple[str, ...]] = (".git", ".venv", "node_modules", ".graphify", "__pycache__")
  - def __init__(self, root: Path) -> None
  - def pages(self) -> List[Path]  (every README.md under root and every *.md under root/docs, leaving out the SKIPPED folders and the paths that start with an EXCLUDED prefix; sorted, with no duplicate)
  - def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]  (sorted "&lt;posix path relative to root>:&lt;line number>" for each line of pages() that holds a claim naming no criterion (by id or title, case-insensitively) whose ScoredCriterion.winner is SUBJECT in matrix; every claim when matrix is None)

Used from other tasks, as pinned there:
- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]
- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]
- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str; next_step: str
- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool
- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int

### <a id="k07"></a>K07: Tests: the engine installed from its built package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/install/test_install.py`

**Done when:** The test file exists and `uv run ruff check tests/e2e/benchmark/install` passes. `uv run pytest tests/e2e/benchmark/install -n 2` fails only because `tests/e2e/benchmark/install/install.py` does not exist yet.

**Brief:**

Write the tests of `EngineInstall`, which builds the engine's wheel and installs it into an environment of its own, so that the head-to-head runs the engine as a user gets it. K13 writes the module later, to the interface below.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).
- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24): "installs the engine from the built package" (acceptance criterion 9).
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

`tests/e2e/benchmark/install/test_install.py` holds one class, `TestEngineInstall`, skipped when `uv` is not on the PATH. A class-scoped fixture builds once into `tmp_path_factory`. The tests are:
- `build()` returns one `hscaffold-*.whl` under `<work>/dist`.
- `install()` returns a script inside `<work>/venv`, not inside the repository's `.venv`.
- `version(script)` equals the `version` of `[project]` in the repository's `pyproject.toml`, read with `tomllib`.
- The installed script answers `--help` with exit code 0.
- A root with no `pyproject.toml` (an empty `tmp_path`) makes `build()` raise `RuntimeError`.

Write the tests as sentences, one class, nothing at module level but imports and classes. The repository root is `Path(__file__).resolve().parents[4]`, written as a `ClassVar`.

Interface (the tests and the code meet on it): tests/e2e/benchmark/install/install.py
- class EngineInstall:
  - TIMEOUT_S: ClassVar[int] = 600
  - PYTHON: ClassVar[str] = "3.13"
  - def __init__(self, root: Path, work: Path) -> None  (root: the repository root, which holds pyproject.toml; work: a folder for the wheel and the environment, created when missing)
  - def build(self) -> Path  (runs `uv build --wheel --out-dir <work>/dist` in root and returns the one hscaffold-*.whl; raises RuntimeError holding uv's output when uv fails or exactly one wheel is not found)
  - def install(self, wheel: Path) -> Path  (runs `uv venv <work>/venv --python 3.13`, then `uv pip install --python <the venv's python> <wheel>`; returns the venv's console script, bin/hscaffold, or Scripts/hscaffold.exe on Windows; raises RuntimeError holding uv's output on a failure)
  - def version(self, script: Path) -> str  (the last non-empty line of `<script> --version`, stripped; raises RuntimeError when it exits non-zero)

### <a id="k08"></a>K08: Tests: the harness part with stand-in agents, and the maintainer's full run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/run/test_run.py`
- `tests/e2e/benchmark/test_full.py`

**Done when:** Both test files exist and `uv run ruff check tests/e2e/benchmark/run tests/e2e/benchmark/test_full.py` passes. `uv run pytest tests/e2e/benchmark/run tests/e2e/benchmark/test_full.py -n 2` fails only because the modules of the interface do not exist yet. `test_full.py` is skipped without its variables.

**Brief:**

Write the end-to-end tests of the head-to-head. K19 writes `HeadToHead` later, and the other classes come from K09 to K18, all to the interface below.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), all seven criteria and its Tests section: stand-in agents in CI for the harness part, the full run with the real tools by the maintainer.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the engine is not changed.
- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): tokens and cost.
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).
- T11 (docs/specs/03-technical/t11-documentation/README.md).

**`run/test_run.py`** holds one class, `TestHeadToHead`: the CI harness part (criterion 8). Skip it on `win32`, and when `uv` or `git` is missing.

One class-scoped fixture sets everything up:
- It builds and installs the engine with `EngineInstall` into `tmp_path_factory`.
- It writes `StandInAgent` into a folder, and `AgentWrapper` (target: the stand-in, log: `<work>/usage.jsonl`) into another.
- The environment is `os.environ` with:
  - `PATH` starting with the wrapper folder;
  - `HOME` and `USERPROFILE` set to a temporary home;
  - `NO_COLOR=1`;
  - a Git author and committer (`Head to head`, `head-to-head@example.com`).
- It runs `HeadToHead` twice, each run with a work folder and a `UsageLog` of its own. The only plan is `ContenderPlan("harness-scaffold", <installed version>)`, with `HeadToHeadCatalog()` and `PersonMinutes(catalog.minutes_per_intervention())`.

The tests are:
- For each sample, the steps recorded are the catalogue's steps, in order: each step with commands appears, and no other step does (criterion 1).
- The version recorded is the installed engine's version.
- The engine run is the script installed from the wheel, inside the work folder.
- The install step exits 0 for both samples (criterion 9).
- Every measure and every check of the catalogue is a key of `values` for each sample (criterion 2).
- The tokens of each sample equal 1500 × the number of agent steps whose output shows the stand-in was reached. At least, tokens and cost are what the usage log holds for those steps (criterion 7).
- `RunSummary(model_measures).unstable(both runs)` is empty, and `spreads` gives one row per model measure and sample, with `runs == 2` (criterion 5).
- **Scoring with all three contenders** (`ContenderPlan.CONTENDERS`) and `catalog.tracked()`:
  - BMAD and OpenSpec, not run, are `not measured`.
  - Every criterion where harness-scaffold is not the strict winner is a gap. Here every criterion is a gap, with reason `not-measured`, and the gap carries the catalogue's next step (criterion 3).
  - Community and maturity are tracked, never rows (criterion 6).
- The page rendered in `stand-in` mode and written to a temporary `docs/head-to-head/result.md` has no claim by `ClaimCheck(<that temporary root>).claims(matrix)` (criterion 4).

**`test_full.py`** holds one class, `TestFullRun`: the maintainer's paid run with the real tools. It is skipped unless:
- `HSCAFFOLD_BENCHMARK_FULL` is `1`;
- `HSCAFFOLD_BENCHMARK_BMAD_VERSION` and `HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION` are set;
- `claude` is on the PATH;
- `uv` and `git` are present.

It installs the engine from the built wheel, wraps the real `claude` with `AgentWrapper`, and builds the three plans with their versions. It runs `HeadToHead` `HSCAFFOLD_BENCHMARK_RUNS` times (default 2), with `PersonMinutes` reading `HSCAFFOLD_BENCHMARK_MINUTES` when it is set. It merges and scores the runs, and writes `docs/head-to-head/result.md` of the repository in `full` mode. It then asserts:
- every criterion of the catalogue is a row;
- every gap carries a next step;
- the usage of each contender is reported;
- `ClaimCheck(<repository root>).claims(matrix)` is empty.

Write the tests as sentences, one class per file, nothing at module level but imports and classes. Fixtures are methods and constants are `ClassVar`s. Use no mocks.

Interface (the tests and the code meet on it): tests/e2e/benchmark/run/run.py
- class HeadToHead:
  - def __init__(self, catalog: HeadToHeadCatalog, plans: Sequence[ContenderPlan], work: Path, environment: Dict[str, str], engine: Path, minutes: PersonMinutes, usage: UsageLog, samples: Optional[Sequence[SampleProject]] = None) -> None  (engine: the hscaffold script installed from the built wheel by EngineInstall; samples default to SampleProject(name) for each name of catalog.samples())
  - def run(self) -> List[ContenderMeasures]  (one ContenderMeasures per plan and sample, plans in order, then samples in order)
  - For each plan and each sample, it:
    - calls plan.check(catalog.steps(), catalog.samples());
    - copies the sample to &lt;work>/&lt;contender>/&lt;sample>/project with SampleProject.copy;
    - sets the placeholder values: version (plan.version), project, engine, sample (the sample's name), brief (&lt;project>/BRIEF.md) and plan (plan.folder);
    - records as version the last non-empty stdout line of plan.version_command() (placeholders replaced), or "unknown" when it fails;
    - runs each step of catalog.steps() in order, each PlannedCommand of plan.step_commands(step, sample) through StepRunner(environment, values, usage).run. A failed step does not stop the run.
  - Its values are:
    - tokens: the input plus output tokens, summed;
    - cost-usd and time-s: summed;
    - person-minutes: minutes.minutes(contender, sample, the sum of interventions);
    - defects-after-merge: DefectCount(sample.acceptance(), environment).count(project, &lt;work>/&lt;contender>/&lt;sample>/acceptance);
    - ambiguities-found: len(AmbiguityCount(sample.seeded()).found(every step's output joined by "\n"));
    - each check of catalog.checks(): ProbeRunner(environment, values).value(commands, project) when plan.probes() names it; else AmbiguityCount.by_kind of the joined outputs when the check is one of contradictions, terminology-drift and corpus-meaning; else 0.0.

The classes it and its tests use, pinned by their own tasks:
- tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog(config: Optional[AppConfigFile] = None): samples() -> List[str]; steps() -> List[str]; measures() -> List[str]; model_measures() -> List[str]; checks() -> List[str]; tracked() -> List[str]; minutes_per_intervention() -> float; criteria() -> List[Criterion]
- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool
- tests.e2e.benchmark.contender.contender.ContenderPlan(contender: str, version: str, folder: Optional[Path] = None): CONTENDERS = ("bmad", "openspec", "harness-scaffold"); SUBJECT = "harness-scaffold"; attributes contender, version, folder; check(steps: Sequence[str], samples: Sequence[str]) -> None; requires() -> List[str]; available() -> bool; version_command() -> List[str]; step_commands(step: str, sample: str) -> List[PlannedCommand]; probes() -> Dict[str, List[List[str]]]; additions() -> List[str]
- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str ("command" or "agent"); arguments: List[str]; interventions: int
- tests.e2e.benchmark.agent.stand_in_agent.StandInAgent(): write(folder: Path) -> Path (prints usage input_tokens 1200, output_tokens 300, total_cost_usd 0.0105)
- tests.e2e.benchmark.agent.wrapper.AgentWrapper(): write(folder: Path, target: Path, log: Path) -> Path
- tests.e2e.benchmark.agent.usage.UsageLog(path: Path): mark() -> int; since(mark: int) -> Tuple[int, int, float]
- tests.e2e.benchmark.step.step.StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None): arguments(command: PlannedCommand) -> List[str]; run(contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep
- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str
- tests.e2e.benchmark.probe.probe.ProbeRunner(environment: Dict[str, str], values: Dict[str, str]): value(commands: Sequence[Sequence[str]], project: Path) -> float
- tests.e2e.benchmark.sample.sample.SampleProject(name: str, folder: Optional[Path] = None): NAMES = ("new", "existing"); attribute name; brief() -> str; seeded() -> Path; acceptance() -> Path; stored_name(name: str) -> str; copy(target: Path) -> Path
- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]
- tests.e2e.benchmark.measure.minute.PersonMinutes(minutes_per_intervention: float, recorded: Optional[Path] = None): minutes(contender: str, sample: str, interventions: int) -> float
- tests.e2e.benchmark.measure.defect.defect.DefectCount(acceptance: Path, environment: Optional[Dict[str, str]] = None): count(project: Path, work: Path) -> int
- tests.e2e.benchmark.measure.ambiguity.ambiguity.AmbiguityCount(seeded: Path): KINDS; found(text: str) -> List[str]; by_kind(text: str) -> Dict[str, int]
- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int
- tests.e2e.benchmark.spread.summary.RunSummary(model_measures: Sequence[str]): spreads(runs) -> List[MeasureSpread]; merged(runs) -> List[ContenderMeasures]; unstable(runs) -> List[str]  (runs: Sequence[Sequence[ContenderMeasures]])
- tests.e2e.benchmark.score.score.HeadToHeadScore(criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = "harness-scaffold"): score(measures: Sequence[ContenderMeasures]) -> ScoreMatrix
- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]
- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]
- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str ("not-measured", "tie" or "loss"); next_step: str
- tests.e2e.benchmark.page.page.ResultPage(): MODES = ("stand-in", "full"); render(matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str; write(text: str, target: Path) -> Path
- tests.e2e.benchmark.claim.claim.ClaimCheck(root: Path): pages() -> List[Path]; claims(matrix: Optional[ScoreMatrix]) -> List[str]
- tests.e2e.benchmark.install.install.EngineInstall(root: Path, work: Path): build() -> Path; install(wheel: Path) -> Path; version(script: Path) -> str

### <a id="k09"></a>K09: The criteria catalogue: the head-to-head section of conf/app.yaml and its reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K17](#k17), [K19](#k19), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `tests/e2e/benchmark/catalog/catalog.py`
- `tests/e2e/benchmark/catalog/criterion.py`

**Done when:** `uv run pytest tests/e2e/benchmark/catalog tests/core/config/app -n 2` passes, and so does `uv run pytest tests/convention -n 2`. `uv run ruff check tests/e2e/benchmark/catalog` passes.

**Brief:**

Add the criteria catalogue of the head-to-head to the engine's `conf/`, and write the test-side reader that `tests/e2e/benchmark/` scores from.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 3 and 6.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): the criteria it names in its Context (approval gates, one commit per ticket, file ownership, start rule, managed and drift-checked files, specifications with IDs, the reach of AI tools and of trackers, elicitation, the change format, the checks of wording) and the three nobody wins (contradictions, terminology drift, meaning across the whole corpus). Community and maturity are tracked, not scored.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout): one section of `app.yaml` per catalogue, kebab-case keys (D38).

**The `app.yaml` section:**
- Append the `head-to-head` section exactly as the interface lists it, under a one-line `#` comment like the other sections. Give every criterion a British-English title and a concrete `next-step`, for example `Add a probe that proves the gate on the existing sample, or close the gap in the engine`.
- This is data only. No module of `src/hscaffold/` reads it, so the engine's behaviour is unchanged (D47). Do not change any other section.

**The reader:**
- Write `Criterion` and `HeadToHeadCatalog` to the interface. They read through `AppConfigFile.section("head-to-head", <key>)`.
- Raise `ValueError` with full sentences ending in a full stop, for example `Invalid better: 'sideways'. Must be higher or lower.`
- Put one class per file and nothing at module level but imports and classes. Use `typing` generics, `JsonValue` for raw YAML, and never `Any`, `object` or `|`.

Do not touch the tests of K01.

Interface (the tests and the code meet on it): tests/e2e/benchmark/catalog/criterion.py
- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str ("higher" or "lower"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)

tests/e2e/benchmark/catalog/catalog.py
- class HeadToHeadCatalog:
  - SECTION: ClassVar[str] = "head-to-head"
  - BETTER: ClassVar[Tuple[str, ...]] = ("higher", "lower")
  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())
  - def samples(self) -> List[str]
  - def steps(self) -> List[str]
  - def measures(self) -> List[str]
  - def model_measures(self) -> List[str]
  - def checks(self) -> List[str]
  - def tracked(self) -> List[str]
  - def minutes_per_intervention(self) -> float
  - def criteria(self) -> List[Criterion]  (in file order)
  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().

Section head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):
  samples: [new, existing]
  steps: [install, set-up, specify, plan, build, review, merge]
  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]
  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]
  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]
  tracked: [community, maturity]
  minutes-per-intervention: 2.0
  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.

tests/e2e/benchmark/contender/command.py
- class PlannedCommand(NamedTuple): step: str; kind: str ("command": a program run as is, or "agent": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)

tests/e2e/benchmark/contender/contender.py
- class ContenderPlan:
  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds &lt;contender>.yaml)
  - CONTENDERS: ClassVar[Tuple[str, ...]] = ("bmad", "openspec", "harness-scaffold")
  - SUBJECT: ClassVar[str] = "harness-scaffold"
  - KINDS: ClassVar[Tuple[str, ...]] = ("command", "agent")
  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads &lt;folder>/&lt;contender>.yaml with yaml.safe_load and encoding="utf-8")
  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None
  - def requires(self) -> List[str]
  - def available(self) -> bool  (every requires() program found by shutil.which)
  - def version_command(self) -> List[str]
  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]
  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)
  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)
  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.

YAML of tests/e2e/benchmark/contender/&lt;contender>.yaml (kebab-case keys):
  requires: [program, ...]
  version: [program, argument, ...]
  steps: {&lt;step>: {&lt;sample>: [{kind: command|agent, run: [program, argument, ...], interventions: &lt;int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)
  probes: {&lt;check>: [[program, argument, ...], ...]}
  additions: [T3.28, ...]  (harness-scaffold.yaml only)
tests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.

### <a id="k11"></a>K11: The stand-in agent, the usage wrapper and the usage log

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K14](#k14), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/agent/stand_in_agent.py`
- `tests/e2e/benchmark/agent/wrapper.py`
- `tests/e2e/benchmark/agent/usage.py`

**Done when:** `uv run pytest tests/e2e/benchmark/agent -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `StandInAgent`, `AgentWrapper` and `UsageLog` to the interface.
- **The stand-in** answers like Claude Code's JSON output, so CI runs the harness part without a paid call.
- **The wrapper** stands on the PATH as `claude`. It forwards to the real tool or to the stand-in, and logs the usage of every call, the same way for every contender.
- **The log** sums the usage per step.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): criterion 7 and its Tests section.
- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

The sources of the two executables are `ClassVar[str]` constants. They are written to the given folder with the shebang `#!<sys.executable>` and mode 0o755, as `tests/extension/adapter/ai/claude/claude/test_headless.py` does. The wrapper may use the standard library only. It must not change the bytes of stdout or stderr, and must keep the exit code.

One class per file, nothing at module level but imports and classes, `encoding="utf-8"`, `typing` generics, never `Any`, `object` or `|`. Do not touch the tests.

Interface (the tests and the code meet on it): tests/e2e/benchmark/agent/stand_in_agent.py
- class StandInAgent:
  - NAME: ClassVar[str] = "claude"
  - INPUT_TOKENS: ClassVar[int] = 1200
  - OUTPUT_TOKENS: ClassVar[int] = 300
  - COST_USD: ClassVar[float] = 0.0105
  - SOURCE: ClassVar[str]  (the Python source of the stand-in)
  - def write(self, folder: Path) -> Path  (writes &lt;folder>/claude with the shebang #!&lt;sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {"type": "result", "subtype": "success", "is_error": false, "result": "stand-in", "usage": {"input_tokens": 1200, "output_tokens": 300}, "total_cost_usd": 0.0105} and exits 0)

tests/e2e/benchmark/agent/wrapper.py
- class AgentWrapper:
  - NAME: ClassVar[str] = "claude"
  - SOURCE: ClassVar[str]
  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable &lt;folder>/claude, with the shebang #!&lt;sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding "usage", it appends to `log` one JSON line {"input_tokens": int, "output_tokens": int, "cost_usd": float}, the cost taken from "total_cost_usd" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)

tests/e2e/benchmark/agent/usage.py
- class UsageLog:
  - def __init__(self, path: Path) -> None  (attribute path)
  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)
  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)
  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.

tests/e2e/benchmark/step/result.py
- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)

tests/e2e/benchmark/step/step.py
- class StepRunner:
  - TIMEOUT_S: ClassVar[int] = 3600
  - TIMEOUT_EXIT: ClassVar[int] = 124
  - MISSING_EXIT: ClassVar[int] = 127
  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)
  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)
  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind "agent", the tokens and the cost are usage.since(the mark taken just before the run); for "command" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)

tests/e2e/benchmark/probe/probe.py
- class ProbeRunner:
  - TIMEOUT_S: ClassVar[int] = 600
  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None
  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)

Used from another task (K10), as pinned there:
- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str ("command" or "agent"); arguments: List[str]; interventions: int

### <a id="k12"></a>K12: The two sample projects: a new reading list and an existing ledger

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/sample/sample.py`
- `tests/e2e/benchmark/sample/new/brief.md`
- `tests/e2e/benchmark/sample/new/seeded.yaml`
- `tests/e2e/benchmark/sample/new/acceptance/test-reading.py.txt`
- `tests/e2e/benchmark/sample/existing/brief.md`
- `tests/e2e/benchmark/sample/existing/seeded.yaml`
- `tests/e2e/benchmark/sample/existing/acceptance/test-monthly.py.txt`
- `tests/e2e/benchmark/sample/existing/project/pyproject.toml.txt`
- `tests/e2e/benchmark/sample/existing/project/README.md.txt`
- `tests/e2e/benchmark/sample/existing/project/src/ledger/ledger.py.txt`
- `tests/e2e/benchmark/sample/existing/project/test/test-ledger.py.txt`
- `tests/e2e/benchmark/sample/existing/project/doc/requirements.md.txt`

**Done when:** `uv run pytest tests/e2e/benchmark/sample -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `SampleProject` and the two sample projects every contender is taken through.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): "the same two sample projects, one new and one existing". The defects found after the merge and the ambiguities found are measured against them.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): contradictions, terminology drift and meaning across the corpus, which nobody wins.
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

The specifications do not describe the samples. Keep them small, and record in `PROGRESS.md` what you chose.

**The new sample.** `brief.md` is a one-page product brief for the package `reading`, with `ReadingList.add`, `mark_read` and `unread` as the interface states. It seeds one ambiguity of each kind, and its `seeded.yaml` lists them:
- a vague word ("quickly");
- a placeholder ("TBD");
- a contradiction ("at most 50 titles" and, later, "up to 100 titles");
- terminology drift ("title", "book" and "entry" for one thing);
- a corpus-meaning clash ("archived" meaning "read" in one place and "removed" in another).

**The existing sample.** A working `ledger` package, with its own passing tests, a `README.md`, and `doc/requirements.md`, which seeds its own contradiction, terminology drift and corpus-meaning items. Its `brief.md` asks for `Ledger.monthly_total(year, month)`.

**The acceptance tests.** They are pytest files that test the briefs' behaviour and fail on the bare copies.

**File names.** Every stored file ends in `.txt`, and no stored name holds an underscore (kebab-case-files): `test-ledger.py.txt` is copied as `test_ledger.py`. There is no `__init__.py`; the packages are namespace packages under `src/`. The convention tests read every file of `tests/`, which is why the samples' Python is stored as `.txt`.

**The class.** One class in `sample.py`, nothing at module level but imports and classes. Run git with `subprocess` and a local identity, never the global one.

Do not touch the tests.

Interface (the tests and the code meet on it): tests/e2e/benchmark/sample/sample.py
- class SampleProject:
  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent)
  - SUFFIX: ClassVar[str] = ".txt"
  - BRIEF: ClassVar[str] = "BRIEF.md"
  - NAMES: ClassVar[Tuple[str, ...]] = ("new", "existing")
  - def __init__(self, name: str, folder: Optional[Path] = None) -> None  (attribute name; folder defaults to FOLDER; raises ValueError for a name not in NAMES)
  - def brief(self) -> str  (the text of &lt;folder>/&lt;name>/brief.md)
  - def seeded(self) -> Path  (&lt;folder>/&lt;name>/seeded.yaml)
  - def acceptance(self) -> Path  (&lt;folder>/&lt;name>/acceptance/)
  - def stored_name(self, name: str) -> str  (the name a stored file takes once copied: the trailing ".txt" is dropped, then, for a name ending in ".py", every "-" becomes "_". So "test-monthly.py.txt" becomes "test_monthly.py" and "README.md.txt" becomes "README.md")
  - def copy(self, target: Path) -> Path  (raises ValueError when target exists and is not empty. Copies every file of &lt;folder>/&lt;name>/project/ (the new sample has none) under its stored_name, at the same relative folder, and writes brief() to BRIEF.md at the root. Then runs `git init -b main`, sets the local user.name "Head to head" and user.email "head-to-head@example.com", commits every file once with the message "Sample &lt;name>", and returns target)

Data (no stored file name holds an underscore: kebab-case-files):
- sample/new/brief.md: the brief of a new product, the Python package `reading` (src/reading/reading.py) with class ReadingList: add(title: str) -> None, mark_read(title: str) -> None, unread() -> List[str]
- sample/new/seeded.yaml and sample/new/acceptance/test-reading.py.txt
- sample/existing/brief.md: the change asked of the existing ledger, monthly totals: Ledger.monthly_total(year: int, month: int) -> int
- sample/existing/seeded.yaml and sample/existing/acceptance/test-monthly.py.txt
- sample/existing/project/: pyproject.toml.txt, README.md.txt, src/ledger/ledger.py.txt (class Ledger: add(amount_cents: int, category: str, day: date) -> None, total() -> int), test/test-ledger.py.txt, doc/requirements.md.txt
- seeded.yaml: a YAML list of {id: kebab-case and unique, kind: vague-word | placeholder | contradictions | terminology-drift | corpus-meaning, marker: a phrase that appears in the brief or the project's documents of that sample}
- acceptance/*.py.txt: pytest tests that import the product (`from reading.reading import ReadingList`, `from ledger.ledger import Ledger`) and fail on the bare copy of the sample

### <a id="k13"></a>K13: The engine installed from its built wheel

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/install/install.py`

**Done when:** `uv run pytest tests/e2e/benchmark/install -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `EngineInstall` to the interface. It builds the engine's wheel with `uv build` and installs it into a fresh environment, so the head-to-head runs the packaged engine rather than the source tree.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).
- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24): "installs the engine from the built package".
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Follow `tests/packaging/pypi/test_build.py` for the build command. Run each process with a timeout of `TIMEOUT_S`, `capture_output=True`, `text=True` and no check. Raise `RuntimeError` holding the output on a failure. Choose the console script for the platform. One class, nothing at module level but imports and classes. Do not touch the tests.

Interface (the tests and the code meet on it): tests/e2e/benchmark/install/install.py
- class EngineInstall:
  - TIMEOUT_S: ClassVar[int] = 600
  - PYTHON: ClassVar[str] = "3.13"
  - def __init__(self, root: Path, work: Path) -> None  (root: the repository root, which holds pyproject.toml; work: a folder for the wheel and the environment, created when missing)
  - def build(self) -> Path  (runs `uv build --wheel --out-dir <work>/dist` in root and returns the one hscaffold-*.whl; raises RuntimeError holding uv's output when uv fails or exactly one wheel is not found)
  - def install(self, wheel: Path) -> Path  (runs `uv venv <work>/venv --python 3.13`, then `uv pip install --python <the venv's python> <wheel>`; returns the venv's console script, bin/hscaffold, or Scripts/hscaffold.exe on Windows; raises RuntimeError holding uv's output on a failure)
  - def version(self, script: Path) -> str  (the last non-empty line of `<script> --version`, stripped; raises RuntimeError when it exits non-zero)

### <a id="k10"></a>K10: The contender plans: BMAD, OpenSpec and Harness-Scaffold taken through the same steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K01](#k01), [K09](#k09) | [K14](#k14), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/contender/contender.py`
- `tests/e2e/benchmark/contender/command.py`
- `tests/e2e/benchmark/contender/bmad.yaml`
- `tests/e2e/benchmark/contender/openspec.yaml`
- `tests/e2e/benchmark/contender/harness-scaffold.yaml`
- `tests/e2e/benchmark/contender/harness.yaml`
- `tests/e2e/benchmark/contender/harness-existing.yaml`

**Done when:** `uv run pytest tests/e2e/benchmark/contender tests/e2e/benchmark/catalog -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `ContenderPlan`, `PlannedCommand` and the plan of each contender: what is run at each step of the catalogue, for each sample.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 1: the same steps for each contender, its version recorded.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24): the additions of P3 to P7.
- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

**`harness-scaffold.yaml`:**
- Use only the `{engine}` script, never `uv run`.
- install: `[{engine}, --version]`.
- set-up: for new, `[{engine}, init, --config, {plan}/harness.yaml]` in `{project}`; for existing, `[{engine}, adopt]`.
- specify: `[{engine}, spec, check]`, covering wording T3.33, glossary drift T3.34 and contradictions T3.36, plus the change delta of T3.37 where it applies.
- plan, build and review: the `ticket` commands as `agent` kind, with the quick pack T5.18, review lenses T5.21 and plan questions T5.22.
- merge: the ticket's finish.
- Check every command and option against `uv run hscaffold <command> --help` before you write it.
- Give `interventions` as the approvals the person makes at that step.
- Write probes for the checks the engine can prove, for example drift-checked-files: change a managed file, then `{engine} doctor` must fail (a probe exits 0 only when the check holds).
- `additions` lists T3.28, T3.31, T3.33, T3.34, T3.36, T3.37, T4.12, T5.18, T5.21, T5.22, T5.28 and T7.11.

**`harness.yaml`:** a valid `harness.yaml` for the new sample. Use the generic or Python pack (T3.28), `claude-code` plus the common AGENTS.md layer (T3.31), `project-management: none`, and the tickets module on. Validate it with `HarnessConfigFile`.

**`bmad.yaml` and `openspec.yaml`:**
- `version` and the install step take `{version}`.
- Their agent steps run `claude -p <prompt> --output-format json`, each prompt invoking that method's own agents or slash commands on `{brief}`.
- These third-party commands are not stated by the specifications. Write them as the best-known current form, with one `#` comment line at the top of each file saying the maintainer confirms them before the full run.

One class per file, nothing at module level but imports and classes, `JsonValue` for raw YAML, `encoding="utf-8"`. Do not touch the tests.

Interface (the tests and the code meet on it): tests/e2e/benchmark/catalog/criterion.py
- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str ("higher" or "lower"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)

tests/e2e/benchmark/catalog/catalog.py
- class HeadToHeadCatalog:
  - SECTION: ClassVar[str] = "head-to-head"
  - BETTER: ClassVar[Tuple[str, ...]] = ("higher", "lower")
  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())
  - def samples(self) -> List[str]
  - def steps(self) -> List[str]
  - def measures(self) -> List[str]
  - def model_measures(self) -> List[str]
  - def checks(self) -> List[str]
  - def tracked(self) -> List[str]
  - def minutes_per_intervention(self) -> float
  - def criteria(self) -> List[Criterion]  (in file order)
  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().

Section head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):
  samples: [new, existing]
  steps: [install, set-up, specify, plan, build, review, merge]
  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]
  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]
  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]
  tracked: [community, maturity]
  minutes-per-intervention: 2.0
  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.

tests/e2e/benchmark/contender/command.py
- class PlannedCommand(NamedTuple): step: str; kind: str ("command": a program run as is, or "agent": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)

tests/e2e/benchmark/contender/contender.py
- class ContenderPlan:
  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds &lt;contender>.yaml)
  - CONTENDERS: ClassVar[Tuple[str, ...]] = ("bmad", "openspec", "harness-scaffold")
  - SUBJECT: ClassVar[str] = "harness-scaffold"
  - KINDS: ClassVar[Tuple[str, ...]] = ("command", "agent")
  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads &lt;folder>/&lt;contender>.yaml with yaml.safe_load and encoding="utf-8")
  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None
  - def requires(self) -> List[str]
  - def available(self) -> bool  (every requires() program found by shutil.which)
  - def version_command(self) -> List[str]
  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]
  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)
  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)
  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.

YAML of tests/e2e/benchmark/contender/&lt;contender>.yaml (kebab-case keys):
  requires: [program, ...]
  version: [program, argument, ...]
  steps: {&lt;step>: {&lt;sample>: [{kind: command|agent, run: [program, argument, ...], interventions: &lt;int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)
  probes: {&lt;check>: [[program, argument, ...], ...]}
  additions: [T3.28, ...]  (harness-scaffold.yaml only)
tests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.

### <a id="k14"></a>K14: The step runner and the probes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K02](#k02), [K10](#k10), [K11](#k11) | [K15](#k15), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/step/step.py`
- `tests/e2e/benchmark/step/result.py`
- `tests/e2e/benchmark/probe/probe.py`

**Done when:** `uv run pytest tests/e2e/benchmark/step tests/e2e/benchmark/probe -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `StepRunner`, `MeasuredStep` and `ProbeRunner` to the interface.
- `StepRunner` runs one `PlannedCommand` of a contender in its sample project. It measures the time, and the tokens and cost from the usage log for agent commands.
- `ProbeRunner` runs the commands that prove a check on the project.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 1, 2 and 7.
- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Use `subprocess.run` with `stdin=subprocess.DEVNULL`, `capture_output=True`, `text=True`, `check=False` and a timeout. Turn `subprocess.TimeoutExpired` into exit 124, keeping its partial output. Turn `FileNotFoundError` into exit 127. Replace placeholders with `str.format_map` over a mapping that raises `ValueError` naming a missing key.

One class per file, nothing at module level but imports and classes, `typing` generics, never `Any`, `object` or `|`. Catch specific exceptions only. Do not touch the tests.

Interface (the tests and the code meet on it): tests/e2e/benchmark/agent/stand_in_agent.py
- class StandInAgent:
  - NAME: ClassVar[str] = "claude"
  - INPUT_TOKENS: ClassVar[int] = 1200
  - OUTPUT_TOKENS: ClassVar[int] = 300
  - COST_USD: ClassVar[float] = 0.0105
  - SOURCE: ClassVar[str]  (the Python source of the stand-in)
  - def write(self, folder: Path) -> Path  (writes &lt;folder>/claude with the shebang #!&lt;sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {"type": "result", "subtype": "success", "is_error": false, "result": "stand-in", "usage": {"input_tokens": 1200, "output_tokens": 300}, "total_cost_usd": 0.0105} and exits 0)

tests/e2e/benchmark/agent/wrapper.py
- class AgentWrapper:
  - NAME: ClassVar[str] = "claude"
  - SOURCE: ClassVar[str]
  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable &lt;folder>/claude, with the shebang #!&lt;sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding "usage", it appends to `log` one JSON line {"input_tokens": int, "output_tokens": int, "cost_usd": float}, the cost taken from "total_cost_usd" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)

tests/e2e/benchmark/agent/usage.py
- class UsageLog:
  - def __init__(self, path: Path) -> None  (attribute path)
  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)
  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)
  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.

tests/e2e/benchmark/step/result.py
- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)

tests/e2e/benchmark/step/step.py
- class StepRunner:
  - TIMEOUT_S: ClassVar[int] = 3600
  - TIMEOUT_EXIT: ClassVar[int] = 124
  - MISSING_EXIT: ClassVar[int] = 127
  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)
  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)
  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind "agent", the tokens and the cost are usage.since(the mark taken just before the run); for "command" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)

tests/e2e/benchmark/probe/probe.py
- class ProbeRunner:
  - TIMEOUT_S: ClassVar[int] = 600
  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None
  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)

Used from another task (K10), as pinned there:
- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str ("command" or "agent"); arguments: List[str]; interventions: int

### <a id="k15"></a>K15: The measures: the person's minutes, the defects after the merge and the ambiguities found

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K14](#k14) | [K16](#k16), [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/measure/measure.py`
- `tests/e2e/benchmark/measure/minute.py`
- `tests/e2e/benchmark/measure/defect/defect.py`
- `tests/e2e/benchmark/measure/ambiguity/ambiguity.py`

**Done when:** `uv run pytest tests/e2e/benchmark/measure -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `ContenderMeasures`, `PersonMinutes`, `DefectCount` and `AmbiguityCount` to the interface.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 2: tokens, time, the person's minutes, defects found after the merge and ambiguities found, for each contender.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

The specifications do not say how these are measured. These are the proposals of the plan:
- **The person's minutes** are the interventions of the steps times the catalogue's rate, unless the maintainer records the minutes measured in a real run.
- **The defects after the merge** are the failures and errors of the sample's hidden acceptance tests, run on the project after the merge step. Read the JUnit XML with `xml.etree.ElementTree`, summing `failures` and `errors` of every `testsuite`.
- **The ambiguities found** are the seeded items whose marker appears in the contender's step outputs.

Run pytest with `sys.executable`, stdin closed, a timeout and no check. One class per file, nothing at module level but imports and classes, `JsonValue` for raw YAML, `encoding="utf-8"`, never `Any`, `object` or `|`. Do not touch the tests.

Interface (the tests and the code meet on it): tests/e2e/benchmark/measure/measure.py
- class ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float] (every measure and check of the catalogue, by name); steps: List[MeasuredStep]

tests/e2e/benchmark/measure/minute.py
- class PersonMinutes:
  - def __init__(self, minutes_per_intervention: float, recorded: Optional[Path] = None) -> None  (recorded: a YAML file {&lt;contender>: {&lt;sample>: &lt;minutes>}} the maintainer writes during a real run)
  - def minutes(self, contender: str, sample: str, interventions: int) -> float  (the recorded minutes when the file names the pair, else interventions * minutes_per_intervention)
  - Raises ValueError for a negative minutes_per_intervention, for a negative recorded value, and for a recorded file that is not that mapping.

tests/e2e/benchmark/measure/defect/defect.py
- class DefectCount:
  - TIMEOUT_S: ClassVar[int] = 600
  - def __init__(self, acceptance: Path, environment: Optional[Dict[str, str]] = None) -> None
  - def count(self, project: Path, work: Path) -> int  (copies every *.py.txt of `acceptance` into `work` under its stored name: ".txt" dropped, then every "-" turned into "_". Runs `sys.executable -m pytest <work> -q -p no:cacheprovider --junitxml=<work>/report.xml` in `work`, with PYTHONPATH set to "&lt;project>/src" + os.pathsep + "&lt;project>" over `environment` (os.environ when None). Returns the failures plus the errors of the report. When no report is written, every acceptance test function (def test_) counts as a defect)

tests/e2e/benchmark/measure/ambiguity/ambiguity.py
- class AmbiguityCount:
  - KINDS: ClassVar[Tuple[str, ...]] = ("vague-word", "placeholder", "contradictions", "terminology-drift", "corpus-meaning")
  - def __init__(self, seeded: Path) -> None  (reads a YAML list of {id, kind, marker}; raises ValueError for an unknown kind, a repeated id or an empty marker)
  - def found(self, text: str) -> List[str]  (the sorted ids of the seeded items whose marker appears in text, case-insensitively)
  - def by_kind(self, text: str) -> Dict[str, int]  (every kind of KINDS mapped to the number found, 0 included)

Used from another task (K14), as pinned there:
- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str

### <a id="k16"></a>K16: The spread of the measures across repeated runs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K15](#k15) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/spread/spread.py`
- `tests/e2e/benchmark/spread/summary.py`

**Done when:** `uv run pytest tests/e2e/benchmark/spread -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `MeasureSpread` and `RunSummary` to the interface.
- Measures that depend on a model are reported with their median, low, high and run count.
- The other values must be equal between runs; `unstable` names any that are not.
- `merged` gives the one set of measures that is scored.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 5.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

The specifications set no tolerance for how a spread turns into a score. The plan scores the median and reports the spread beside it.

Use `statistics.median`, `min` and `max`. One class per file, nothing at module level but imports and classes, never `Any`, `object` or `|`. `tests/e2e/benchmark/score/test_score.py` belongs to K17: do not touch it or any other test.

Interface (the tests and the code meet on it): tests/e2e/benchmark/spread/spread.py
- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int

tests/e2e/benchmark/spread/summary.py
- class RunSummary:
  - def __init__(self, model_measures: Sequence[str]) -> None
  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)
  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)
  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. "&lt;contender>/&lt;sample>/&lt;name>" for each value that is not a model measure and differs between runs, and "&lt;contender>/&lt;sample>/version" when the version differs)
  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.

tests/e2e/benchmark/score/row.py
- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)

tests/e2e/benchmark/score/gap.py
- class CriterionGap(NamedTuple): criterion_id: str; reason: str ("not-measured", "tie" or "loss"); next_step: str

tests/e2e/benchmark/score/matrix.py
- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]

tests/e2e/benchmark/score/score.py
- class HeadToHeadScore:
  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = "harness-scaffold") -> None
  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix
  - Rules:
    - Rows follow the criteria's order.
    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).
    - better "higher" or "lower" orders the values.
    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: "not-measured" if any contender is not measured, "tie" if the subject shares the best value, else "loss". Gaps follow the criteria's order.
    - A tracked item is never a row, and `tracked` is copied into the matrix.
    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.
    - usage is summed from the steps.

Used from other tasks, as pinned there:
- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str ("higher" or "lower"); next_step: str; nobody_wins: bool
- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]
- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str

### <a id="k17"></a>K17: The re-scored matrix: winners, ties and losses as gaps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K09](#k09), [K15](#k15) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/score/score.py`
- `tests/e2e/benchmark/score/row.py`
- `tests/e2e/benchmark/score/gap.py`
- `tests/e2e/benchmark/score/matrix.py`

**Done when:** `uv run pytest tests/e2e/benchmark/score -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `HeadToHeadScore`, `ScoredCriterion`, `CriterionGap` and `ScoreMatrix` to the interface. `HeadToHeadScore` re-scores each criterion of the catalogue on what was measured, and lists each criterion Harness-Scaffold does not strictly win as a gap with its next step.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 3, 6 and 7.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): "at least as well rated", read by the ticket strictly, so a tie is a gap. Community and maturity are tracked, not scored.
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

The class names avoid two classes of one folder differing only in their last word (one-class-per-entity). Keep them as pinned. One class per file, nothing at module level but imports and classes, never `Any`, `object` or `|`. Use `match`/`case` on `better`. `tests/e2e/benchmark/spread/` belongs to K16: do not touch it or any test.

Interface (the tests and the code meet on it): tests/e2e/benchmark/spread/spread.py
- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int

tests/e2e/benchmark/spread/summary.py
- class RunSummary:
  - def __init__(self, model_measures: Sequence[str]) -> None
  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)
  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)
  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. "&lt;contender>/&lt;sample>/&lt;name>" for each value that is not a model measure and differs between runs, and "&lt;contender>/&lt;sample>/version" when the version differs)
  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.

tests/e2e/benchmark/score/row.py
- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)

tests/e2e/benchmark/score/gap.py
- class CriterionGap(NamedTuple): criterion_id: str; reason: str ("not-measured", "tie" or "loss"); next_step: str

tests/e2e/benchmark/score/matrix.py
- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]

tests/e2e/benchmark/score/score.py
- class HeadToHeadScore:
  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = "harness-scaffold") -> None
  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix
  - Rules:
    - Rows follow the criteria's order.
    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).
    - better "higher" or "lower" orders the values.
    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: "not-measured" if any contender is not measured, "tie" if the subject shares the best value, else "loss". Gaps follow the criteria's order.
    - A tracked item is never a row, and `tracked` is copied into the matrix.
    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.
    - usage is summed from the steps.

Used from other tasks, as pinned there:
- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str ("higher" or "lower"); next_step: str; nobody_wins: bool
- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]
- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str

### <a id="k18"></a>K18: The result page and the claim check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K06](#k06), [K16](#k16), [K17](#k17) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/page/page.py`
- `tests/e2e/benchmark/claim/claim.py`

**Done when:** `uv run pytest tests/e2e/benchmark/page tests/e2e/benchmark/claim -n 2` passes, and so does `uv run pytest tests/convention -n 2`.

**Brief:**

Write `ResultPage` and `ClaimCheck` to the interface.
- `ResultPage` renders the re-scored matrix as the Markdown result of `docs/head-to-head/`: the versions, the matrix, the gaps with their next steps, the spread, the stability, the tokens and cost, and community and maturity tracked but not scored.
- `ClaimCheck` finds every line of the documentation that claims to beat BMAD or OpenSpec on a criterion the result does not show Harness-Scaffold winning.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): criteria 3, 4, 5, 6 and 7, and the Measure "Claims in the documentation with no row in the result: 0".
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): no claim before the head-to-head runs.
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

The page holds no date, so a second run on the same versions renders the same text. It never uses the words `PATTERN` matches. Write it in plain British English with no em dash. Use `re` with `re.IGNORECASE` and `Path.rglob`, skipping the `SKIPPED` folders. One class per file, nothing at module level but imports and classes, `encoding="utf-8"`, never `Any`, `object` or `|`. Do not touch the tests.

Interface (the tests and the code meet on it): tests/e2e/benchmark/page/page.py
- class ResultPage:
  - TITLE: ClassVar[str] = "# The head-to-head against BMAD and OpenSpec: the result"
  - MODES: ClassVar[Tuple[str, ...]] = ("stand-in", "full")
  - STAND_IN_LINE: ClassVar[str] = "Stand-in agents: no contender's score holds until the full run."
  - SECTIONS: ClassVar[Tuple[str, ...]] = ("## Run", "## Versions", "## Matrix", "## Gaps", "## Spread", "## Stability", "## Tokens and cost", "## Tracked, not scored")
  - def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str  (raises ValueError for a mode not in MODES. The text is TITLE, then the SECTIONS in that order:
    - Run: the mode, and STAND_IN_LINE in "stand-in" mode.
    - Versions: one table row per contender of matrix.versions.
    - Matrix: one table row per ScoredCriterion, with the id, the title, one column per contender (the value with 2 decimals, or "not measured") and the winner or "none".
    - Gaps: one table row per CriterionGap (criterion id, reason, next step), or the line "None." when there is none.
    - Spread: one table row per MeasureSpread (contender, sample, measure, median, low, high, runs).
    - Stability: "Stable." when unstable is empty, else one bullet per name.
    - Tokens and cost: one table row per contender of matrix.usage (tokens, and the cost in USD with 4 decimals).
    - Tracked, not scored: one bullet per tracked item, reading "&lt;item>: tracked beside the result, not scored".
    It holds no date or time, so the same input renders the same text, and none of the words ClaimCheck.PATTERN matches)
  - def write(self, text: str, target: Path) -> Path  (UTF-8, newline "\n", parent folders created; returns target)

tests/e2e/benchmark/claim/claim.py
- class ClaimCheck:
  - PATTERN: ClassVar[str]  (a case-insensitive regular expression of a claim: one of beat, beats, outperform, outperforms, better than or wins against, on the same line as BMAD or OpenSpec)
  - SUBJECT: ClassVar[str] = "harness-scaffold"
  - EXCLUDED: ClassVar[Tuple[str, ...]] = ("docs/specs/", "docs/tickets/")
  - SKIPPED: ClassVar[Tuple[str, ...]] = (".git", ".venv", "node_modules", ".graphify", "__pycache__")
  - def __init__(self, root: Path) -> None
  - def pages(self) -> List[Path]  (every README.md under root and every *.md under root/docs, leaving out the SKIPPED folders and the paths that start with an EXCLUDED prefix; sorted, with no duplicate)
  - def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]  (sorted "&lt;posix path relative to root>:&lt;line number>" for each line of pages() that holds a claim naming no criterion (by id or title, case-insensitively) whose ScoredCriterion.winner is SUBJECT in matrix; every claim when matrix is None)

Used from other tasks, as pinned there:
- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]
- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]
- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str; next_step: str
- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool
- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int

### <a id="k19"></a>K19: The head-to-head run: every contender through the same steps on both samples

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 8 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/run/run.py`

**Done when:** `uv run pytest tests/e2e/benchmark -n 2` passes, with `test_full.py` skipped. `uv run pytest tests/convention -n 2` passes, and `git diff --stat -- src/hscaffold` shows only `src/hscaffold/conf/app.yaml`.

**Brief:**

Write `HeadToHead` to the interface: the script's orchestration. For each contender plan and each sample it:
- copies the sample;
- records the version actually run;
- runs every step of the catalogue in order through `StepRunner`;
- measures the tokens, cost, time, the person's minutes, the defects after the merge, the ambiguities found and every check.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), all its criteria and its Tests section.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): change nothing in `src/hscaffold/`.
- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).
- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Compose only the classes pinned in the interface. Do not reimplement them, and do not edit their files: report a defect in one through `blocked_by` (TKT-19). A failing step never stops the run. One class, nothing at module level but imports and classes, never `Any`, `object` or `|`.

If `run/test_run.py` shows that the harness-scaffold plan's commands do not work with the installed wheel, report it in `blocked_by` against K10's `tests/e2e/benchmark/contender/harness-scaffold.yaml` rather than working around it.

Interface (the tests and the code meet on it): tests/e2e/benchmark/run/run.py
- class HeadToHead:
  - def __init__(self, catalog: HeadToHeadCatalog, plans: Sequence[ContenderPlan], work: Path, environment: Dict[str, str], engine: Path, minutes: PersonMinutes, usage: UsageLog, samples: Optional[Sequence[SampleProject]] = None) -> None  (engine: the hscaffold script installed from the built wheel by EngineInstall; samples default to SampleProject(name) for each name of catalog.samples())
  - def run(self) -> List[ContenderMeasures]  (one ContenderMeasures per plan and sample, plans in order, then samples in order)
  - For each plan and each sample, it:
    - calls plan.check(catalog.steps(), catalog.samples());
    - copies the sample to &lt;work>/&lt;contender>/&lt;sample>/project with SampleProject.copy;
    - sets the placeholder values: version (plan.version), project, engine, sample (the sample's name), brief (&lt;project>/BRIEF.md) and plan (plan.folder);
    - records as version the last non-empty stdout line of plan.version_command() (placeholders replaced), or "unknown" when it fails;
    - runs each step of catalog.steps() in order, each PlannedCommand of plan.step_commands(step, sample) through StepRunner(environment, values, usage).run. A failed step does not stop the run.
  - Its values are:
    - tokens: the input plus output tokens, summed;
    - cost-usd and time-s: summed;
    - person-minutes: minutes.minutes(contender, sample, the sum of interventions);
    - defects-after-merge: DefectCount(sample.acceptance(), environment).count(project, &lt;work>/&lt;contender>/&lt;sample>/acceptance);
    - ambiguities-found: len(AmbiguityCount(sample.seeded()).found(every step's output joined by "\n"));
    - each check of catalog.checks(): ProbeRunner(environment, values).value(commands, project) when plan.probes() names it; else AmbiguityCount.by_kind of the joined outputs when the check is one of contradictions, terminology-drift and corpus-meaning; else 0.0.

The classes it and its tests use, pinned by their own tasks:
- tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog(config: Optional[AppConfigFile] = None): samples() -> List[str]; steps() -> List[str]; measures() -> List[str]; model_measures() -> List[str]; checks() -> List[str]; tracked() -> List[str]; minutes_per_intervention() -> float; criteria() -> List[Criterion]
- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool
- tests.e2e.benchmark.contender.contender.ContenderPlan(contender: str, version: str, folder: Optional[Path] = None): CONTENDERS = ("bmad", "openspec", "harness-scaffold"); SUBJECT = "harness-scaffold"; attributes contender, version, folder; check(steps: Sequence[str], samples: Sequence[str]) -> None; requires() -> List[str]; available() -> bool; version_command() -> List[str]; step_commands(step: str, sample: str) -> List[PlannedCommand]; probes() -> Dict[str, List[List[str]]]; additions() -> List[str]
- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str ("command" or "agent"); arguments: List[str]; interventions: int
- tests.e2e.benchmark.agent.stand_in_agent.StandInAgent(): write(folder: Path) -> Path (prints usage input_tokens 1200, output_tokens 300, total_cost_usd 0.0105)
- tests.e2e.benchmark.agent.wrapper.AgentWrapper(): write(folder: Path, target: Path, log: Path) -> Path
- tests.e2e.benchmark.agent.usage.UsageLog(path: Path): mark() -> int; since(mark: int) -> Tuple[int, int, float]
- tests.e2e.benchmark.step.step.StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None): arguments(command: PlannedCommand) -> List[str]; run(contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep
- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str
- tests.e2e.benchmark.probe.probe.ProbeRunner(environment: Dict[str, str], values: Dict[str, str]): value(commands: Sequence[Sequence[str]], project: Path) -> float
- tests.e2e.benchmark.sample.sample.SampleProject(name: str, folder: Optional[Path] = None): NAMES = ("new", "existing"); attribute name; brief() -> str; seeded() -> Path; acceptance() -> Path; stored_name(name: str) -> str; copy(target: Path) -> Path
- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]
- tests.e2e.benchmark.measure.minute.PersonMinutes(minutes_per_intervention: float, recorded: Optional[Path] = None): minutes(contender: str, sample: str, interventions: int) -> float
- tests.e2e.benchmark.measure.defect.defect.DefectCount(acceptance: Path, environment: Optional[Dict[str, str]] = None): count(project: Path, work: Path) -> int
- tests.e2e.benchmark.measure.ambiguity.ambiguity.AmbiguityCount(seeded: Path): KINDS; found(text: str) -> List[str]; by_kind(text: str) -> Dict[str, int]
- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int
- tests.e2e.benchmark.spread.summary.RunSummary(model_measures: Sequence[str]): spreads(runs) -> List[MeasureSpread]; merged(runs) -> List[ContenderMeasures]; unstable(runs) -> List[str]  (runs: Sequence[Sequence[ContenderMeasures]])
- tests.e2e.benchmark.score.score.HeadToHeadScore(criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = "harness-scaffold"): score(measures: Sequence[ContenderMeasures]) -> ScoreMatrix
- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]
- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]
- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str ("not-measured", "tie" or "loss"); next_step: str
- tests.e2e.benchmark.page.page.ResultPage(): MODES = ("stand-in", "full"); render(matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str; write(text: str, target: Path) -> Path
- tests.e2e.benchmark.claim.claim.ClaimCheck(root: Path): pages() -> List[Path]; claims(matrix: Optional[ScoreMatrix]) -> List[str]
- tests.e2e.benchmark.install.install.EngineInstall(root: Path, work: Path): build() -> Path; install(wheel: Path) -> Path; version(script: Path) -> str

### <a id="k20"></a>K20: The head-to-head's method and result pages in docs/head-to-head/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `docs/head-to-head/README.md`
- `docs/head-to-head/result.md`
- `mkdocs.yml`

**Done when:** Both pages exist. `uv run pytest tests/e2e/benchmark/claim -n 2` passes, including the check on the real repository, and every criterion id of the catalogue appears in `docs/head-to-head/result.md`.

**Brief:**

Write the two pages of `docs/head-to-head/`, the exit test of 1.0.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): "Proposed: `docs/head-to-head/`", and criteria 4 and 6.
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).
- T11 (docs/specs/03-technical/t11-documentation/README.md).
- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).

**`README.md`: the method.** Read the code of `tests/e2e/benchmark/` and the `head-to-head` section of `src/hscaffold/conf/app.yaml`, and describe:
- the two samples, and what each seeds;
- the steps every contender goes through;
- how each measure is taken: tokens and cost through the usage wrapper, time, the person's minutes, defects after the merge from the hidden acceptance tests, and ambiguities found from the seeded markers;
- the criteria and how each check is probed;
- the scoring rules: the median of repeated runs is scored and the spread is reported, the subject wins only when it is strictly best, and a tie, a loss or a contender not measured is a gap with its next step;
- community and maturity, tracked but not scored;
- the engine installed from its built wheel;
- the CI harness part with stand-in agents;
- how the maintainer runs the paid full run: the variables `HSCAFFOLD_BENCHMARK_FULL`, `HSCAFFOLD_BENCHMARK_BMAD_VERSION`, `HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION`, `HSCAFFOLD_BENCHMARK_RUNS` and `HSCAFFOLD_BENCHMARK_MINUTES`, with `uv run pytest tests/e2e/benchmark/test_full.py`.

Add a Mermaid diagram of the flow.

**`result.md`: the result as it stands.** The full run with the real tools has not been made, so:
- follow the section shape `ResultPage` renders;
- state that the run is pending;
- leave every contender `not measured`;
- list every criterion as a gap of reason `not-measured`, with the catalogue's next step;
- write no score.

No line may claim that Harness-Scaffold beats, outperforms or is better than BMAD or OpenSpec (D46). Write plain British English with no em dash. Every link is a relative path that resolves.

### <a id="k21"></a>K21: The READMEs of the benchmark, of tests/e2e and of conf/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K19](#k19), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/README.md`
- `tests/e2e/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing. `tests/e2e/benchmark/README.md` exists, and `tests/e2e/README.md` lists `benchmark/` under Structure and Usage. `uv run pytest tests/e2e/benchmark/claim -n 2` passes.

**Brief:**

Write and update the READMEs the ticket touches (TKT-29), in the shape of the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Draw no graph and touch no `.graphify/` folder.

Specifications:
- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).
- T11 (docs/specs/03-technical/t11-documentation/README.md).

**`tests/e2e/benchmark/README.md` (new)** describes:
- what the head-to-head is;
- each folder and class: `catalog`, `contender`, `agent`, `step`, `probe`, `sample`, `measure`, `spread`, `score`, `page`, `claim`, `install` and `run`;
- the samples and why their files are stored as `.txt`;
- the stand-in and the wrapper;
- the CI run and the full run;
- the business table of T9.15's acceptance criteria 1 to 10 against their tests;
- the usage commands.

In place of the graph, write `> No code graph: drawn when the phase ends (TKT-29).`

**`tests/e2e/README.md`:** add `benchmark/` to the Status note, the business logic, how it works, Structure, Usage and Testing.

**`src/hscaffold/conf/README.md`:** add the `head-to-head` section to the list of sections. Give its keys. Say it is read by `tests/e2e/benchmark/catalog/catalog.py` and by no engine module, so the engine's behaviour is unchanged (D47). Note that the maintainer may add criteria rows.

Write plain British English, with no em dash and no claim of beating a contender.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the criteria catalogue and the contender plans",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/catalog/test_catalog.py",
      "tests/e2e/benchmark/contender/test_contender.py"
    ],
    "brief": "Write the tests of the criteria catalogue (`HeadToHeadCatalog`, `Criterion`) and of the contender plans (`ContenderPlan`, `PlannedCommand`). The modules are written later by K09 and K10 to the interface below. Do not write them.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 1, 3 and 6.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): the criteria it names, the three criteria nobody wins, and community and maturity tracked but not scored.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n- T11 (docs/specs/03-technical/t11-documentation/README.md).\n\n`tests/e2e/benchmark/catalog/test_catalog.py` holds one class, `TestHeadToHeadCatalog`, with these tests:\n- **The shipped section, read with `HeadToHeadCatalog()`:**\n  - The samples are `[new, existing]`.\n  - The steps are `[install, set-up, specify, plan, build, review, merge]`.\n  - The measures are the six of the interface.\n  - The model measures are a subset of the measures.\n  - The criteria hold one row per check and one per measure except `cost-usd`.\n  - Every row's id equals its measure.\n  - `nobody_wins` is true exactly for `contradictions`, `terminology-drift` and `corpus-meaning`.\n  - The D46 items are present: `approval-gates`, `one-commit-per-ticket`, `file-ownership`, `start-rule`, `drift-checked-files`, `spec-ids` and `ai-tool-reach`.\n  - `community` and `maturity` are in `tracked()` and are never a criterion id.\n  - `minutes_per_intervention()` is 2.0.\n  - The lower-is-better measures are `tokens`, `time-s`, `person-minutes` and `defects-after-merge`. `ambiguities-found` is higher-is-better, and so is every check.\n- **Refusals, each on an `app.yaml` written in `tmp_path` and read with `AppConfigFile(path=...)`:**\n  - A missing section raises `SEAppConfigSectionMissing`.\n  - Each of these raises `ValueError` naming the criterion id: a row whose `better` is `sideways`, a row whose measure is unknown, an id that repeats, and a row whose id is `community`.\n\n`tests/e2e/benchmark/contender/test_contender.py` holds one class, `TestContenderPlan`, with these tests:\n- **The three shipped plans (`bmad`, `openspec`, `harness-scaffold`), each built with version `0.0.0`:**\n  - `check(catalog.steps(), catalog.samples())` passes, so every contender has the same steps for both samples (criterion 1).\n  - Every step of `plan`, `build` and `review` holds at least one command of kind `agent`.\n  - Every key of `probes()` is a check of the catalogue.\n  - The `version` placeholder appears in the version command or in the install step of `bmad` and of `openspec`, because the version run is an input.\n  - The install step of `harness-scaffold` uses the `{engine}` placeholder, for both samples, and never runs `uv run` on the source tree.\n  - `additions()` of `harness-scaffold` holds T3.28, T3.31, T3.33, T3.34, T3.36, T3.37, T4.12, T5.18, T5.21, T5.22, T5.28 and T7.11 (the additions of P3 to P7).\n- **Refusals, each on a YAML written in `tmp_path` and passed as `folder`:**\n  - A missing file raises `ValueError`.\n  - Each of these makes `check` raise `ValueError` naming the step: a missing step, an extra step, an unknown kind, and negative interventions.\n  - `step_commands` raises `ValueError` for an unknown sample.\n\nWrite the tests as sentences, one `Test<Subject>` class per file, no `__init__.py`. Put nothing at module level but imports and classes: fixtures and constants are methods and `ClassVar`s. Use `List`, `Dict`... from `typing`, and never `Any`, `object` or `|`. Follow AGENT.md's Tests section.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/catalog/criterion.py\n- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str (\"higher\" or \"lower\"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)\n\ntests/e2e/benchmark/catalog/catalog.py\n- class HeadToHeadCatalog:\n  - SECTION: ClassVar[str] = \"head-to-head\"\n  - BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())\n  - def samples(self) -> List[str]\n  - def steps(self) -> List[str]\n  - def measures(self) -> List[str]\n  - def model_measures(self) -> List[str]\n  - def checks(self) -> List[str]\n  - def tracked(self) -> List[str]\n  - def minutes_per_intervention(self) -> float\n  - def criteria(self) -> List[Criterion]  (in file order)\n  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().\n\nSection head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):\n  samples: [new, existing]\n  steps: [install, set-up, specify, plan, build, review, merge]\n  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]\n  tracked: [community, maturity]\n  minutes-per-intervention: 2.0\n  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.\n\ntests/e2e/benchmark/contender/command.py\n- class PlannedCommand(NamedTuple): step: str; kind: str (\"command\": a program run as is, or \"agent\": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)\n\ntests/e2e/benchmark/contender/contender.py\n- class ContenderPlan:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds <contender>.yaml)\n  - CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\")\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"command\", \"agent\")\n  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads <folder>/<contender>.yaml with yaml.safe_load and encoding=\"utf-8\")\n  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None\n  - def requires(self) -> List[str]\n  - def available(self) -> bool  (every requires() program found by shutil.which)\n  - def version_command(self) -> List[str]\n  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]\n  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)\n  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)\n  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.\n\nYAML of tests/e2e/benchmark/contender/<contender>.yaml (kebab-case keys):\n  requires: [program, ...]\n  version: [program, argument, ...]\n  steps: {<step>: {<sample>: [{kind: command|agent, run: [program, argument, ...], interventions: <int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)\n  probes: {<check>: [[program, argument, ...], ...]}\n  additions: [T3.28, ...]  (harness-scaffold.yaml only)\ntests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.",
    "done_when": "Both test files exist and `uv run ruff check tests/e2e/benchmark/catalog tests/e2e/benchmark/contender` passes. `uv run pytest tests/e2e/benchmark/catalog tests/e2e/benchmark/contender -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "tests/e2e/benchmark/catalog/criterion.py\n- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str (\"higher\" or \"lower\"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)\n\ntests/e2e/benchmark/catalog/catalog.py\n- class HeadToHeadCatalog:\n  - SECTION: ClassVar[str] = \"head-to-head\"\n  - BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())\n  - def samples(self) -> List[str]\n  - def steps(self) -> List[str]\n  - def measures(self) -> List[str]\n  - def model_measures(self) -> List[str]\n  - def checks(self) -> List[str]\n  - def tracked(self) -> List[str]\n  - def minutes_per_intervention(self) -> float\n  - def criteria(self) -> List[Criterion]  (in file order)\n  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().\n\nSection head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):\n  samples: [new, existing]\n  steps: [install, set-up, specify, plan, build, review, merge]\n  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]\n  tracked: [community, maturity]\n  minutes-per-intervention: 2.0\n  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.\n\ntests/e2e/benchmark/contender/command.py\n- class PlannedCommand(NamedTuple): step: str; kind: str (\"command\": a program run as is, or \"agent\": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)\n\ntests/e2e/benchmark/contender/contender.py\n- class ContenderPlan:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds <contender>.yaml)\n  - CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\")\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"command\", \"agent\")\n  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads <folder>/<contender>.yaml with yaml.safe_load and encoding=\"utf-8\")\n  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None\n  - def requires(self) -> List[str]\n  - def available(self) -> bool  (every requires() program found by shutil.which)\n  - def version_command(self) -> List[str]\n  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]\n  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)\n  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)\n  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.\n\nYAML of tests/e2e/benchmark/contender/<contender>.yaml (kebab-case keys):\n  requires: [program, ...]\n  version: [program, argument, ...]\n  steps: {<step>: {<sample>: [{kind: command|agent, run: [program, argument, ...], interventions: <int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)\n  probes: {<check>: [[program, argument, ...], ...]}\n  additions: [T3.28, ...]  (harness-scaffold.yaml only)\ntests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the stand-in agent, the usage wrapper, the step runner and the probes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/agent/test_usage.py",
      "tests/e2e/benchmark/step/test_step.py",
      "tests/e2e/benchmark/probe/test_probe.py"
    ],
    "brief": "Write the tests of the classes that run one step of a contender and measure it: `StandInAgent`, `AgentWrapper`, `UsageLog`, `StepRunner`, `MeasuredStep` and `ProbeRunner`. K11 and K14 write the modules later, to the interface below.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): criterion 2 (time and tokens measured), criterion 7 (tokens and cost reported) and the Tests section (stand-in agents in CI).\n- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): the tokens of each step.\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nSkip every test of these three files on `win32`, because the stand-ins are shebang scripts.\n\n`agent/test_usage.py` holds one class, `TestUsageLog`, with these tests:\n- The stand-in, written in `tmp_path`, prints the one JSON result line of the interface and exits 0.\n- The wrapper, written in another folder with the stand-in as target, prints the same stdout, passes the exit code through, and appends one line to the log.\n- A target that prints no usage appends nothing.\n- `mark` is 0 for a missing log.\n- `since(mark)` sums only the lines after the mark.\n- A malformed line raises `ValueError` naming its line number.\n- The wrapper refuses a folder that is the target's own folder.\n\n`step/test_step.py` holds one class, `TestStepRunner`, with these tests:\n- The placeholders `{project}` and `{version}` are replaced.\n- A missing placeholder value raises `ValueError` naming it.\n- A command step records its exit code, its output and a `time_s` of at least 0, with zero tokens.\n- An agent step run through the wrapper on the PATH (the environment's PATH begins with the wrapper's folder) records 1200 input tokens, 300 output tokens and a cost of 0.0105.\n- `interventions` is copied from the command.\n- A timeout (`timeout_s=1` on `[sys.executable, -c, 'import time; time.sleep(5)']`) gives 124.\n- A program that does not exist gives 127.\n- stdin is closed: a command that reads stdin ends at once.\n\n`probe/test_probe.py` holds one class, `TestProbeRunner`, with these tests:\n- A probe whose last line is `3` gives 3.0.\n- A probe that exits 0 with text gives 1.0.\n- A failing first command gives 0.0 and the second command is never run (it would write a file).\n- An empty list gives 0.0.\n- Placeholders are replaced.\n\nUse real processes (`sys.executable -c ...`) and no mocks. Write the tests as sentences, one `Test<Subject>` class per file, nothing at module level but imports and classes. Use `typing` generics, and never `Any`, `object` or `|`.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/agent/stand_in_agent.py\n- class StandInAgent:\n  - NAME: ClassVar[str] = \"claude\"\n  - INPUT_TOKENS: ClassVar[int] = 1200\n  - OUTPUT_TOKENS: ClassVar[int] = 300\n  - COST_USD: ClassVar[float] = 0.0105\n  - SOURCE: ClassVar[str]  (the Python source of the stand-in)\n  - def write(self, folder: Path) -> Path  (writes <folder>/claude with the shebang #!<sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {\"type\": \"result\", \"subtype\": \"success\", \"is_error\": false, \"result\": \"stand-in\", \"usage\": {\"input_tokens\": 1200, \"output_tokens\": 300}, \"total_cost_usd\": 0.0105} and exits 0)\n\ntests/e2e/benchmark/agent/wrapper.py\n- class AgentWrapper:\n  - NAME: ClassVar[str] = \"claude\"\n  - SOURCE: ClassVar[str]\n  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable <folder>/claude, with the shebang #!<sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding \"usage\", it appends to `log` one JSON line {\"input_tokens\": int, \"output_tokens\": int, \"cost_usd\": float}, the cost taken from \"total_cost_usd\" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)\n\ntests/e2e/benchmark/agent/usage.py\n- class UsageLog:\n  - def __init__(self, path: Path) -> None  (attribute path)\n  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)\n  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)\n  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.\n\ntests/e2e/benchmark/step/result.py\n- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)\n\ntests/e2e/benchmark/step/step.py\n- class StepRunner:\n  - TIMEOUT_S: ClassVar[int] = 3600\n  - TIMEOUT_EXIT: ClassVar[int] = 124\n  - MISSING_EXIT: ClassVar[int] = 127\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)\n  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)\n  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind \"agent\", the tokens and the cost are usage.since(the mark taken just before the run); for \"command\" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)\n\ntests/e2e/benchmark/probe/probe.py\n- class ProbeRunner:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None\n  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)\n\nUsed from another task (K10), as pinned there:\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int",
    "done_when": "The three test files exist and `uv run ruff check tests/e2e/benchmark/agent tests/e2e/benchmark/step tests/e2e/benchmark/probe` passes. Their pytest run fails only because the modules of the interface do not exist yet.",
    "interface": "tests/e2e/benchmark/agent/stand_in_agent.py\n- class StandInAgent:\n  - NAME: ClassVar[str] = \"claude\"\n  - INPUT_TOKENS: ClassVar[int] = 1200\n  - OUTPUT_TOKENS: ClassVar[int] = 300\n  - COST_USD: ClassVar[float] = 0.0105\n  - SOURCE: ClassVar[str]  (the Python source of the stand-in)\n  - def write(self, folder: Path) -> Path  (writes <folder>/claude with the shebang #!<sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {\"type\": \"result\", \"subtype\": \"success\", \"is_error\": false, \"result\": \"stand-in\", \"usage\": {\"input_tokens\": 1200, \"output_tokens\": 300}, \"total_cost_usd\": 0.0105} and exits 0)\n\ntests/e2e/benchmark/agent/wrapper.py\n- class AgentWrapper:\n  - NAME: ClassVar[str] = \"claude\"\n  - SOURCE: ClassVar[str]\n  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable <folder>/claude, with the shebang #!<sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding \"usage\", it appends to `log` one JSON line {\"input_tokens\": int, \"output_tokens\": int, \"cost_usd\": float}, the cost taken from \"total_cost_usd\" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)\n\ntests/e2e/benchmark/agent/usage.py\n- class UsageLog:\n  - def __init__(self, path: Path) -> None  (attribute path)\n  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)\n  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)\n  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.\n\ntests/e2e/benchmark/step/result.py\n- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)\n\ntests/e2e/benchmark/step/step.py\n- class StepRunner:\n  - TIMEOUT_S: ClassVar[int] = 3600\n  - TIMEOUT_EXIT: ClassVar[int] = 124\n  - MISSING_EXIT: ClassVar[int] = 127\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)\n  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)\n  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind \"agent\", the tokens and the cost are usage.since(the mark taken just before the run); for \"command\" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)\n\ntests/e2e/benchmark/probe/probe.py\n- class ProbeRunner:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None\n  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)\n\nUsed from another task (K10), as pinned there:\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the two sample projects",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/sample/test_sample.py"
    ],
    "brief": "Write the tests of `SampleProject`, the two sample projects every contender is taken through: one new, one existing. K12 writes the module and the sample data later, to the interface below.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): \"the same two sample projects, one new and one existing\", and its Tests section.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\n`tests/e2e/benchmark/sample/test_sample.py` holds one class, `TestSampleProject`, with these tests:\n- `NAMES` is `(\"new\", \"existing\")`, and an unknown name raises `ValueError`.\n- `stored_name` behaves as the interface's examples show.\n- **The copy:**\n  - Copying `existing` into `tmp_path` writes `src/ledger/ledger.py`, `test/test_ledger.py`, `pyproject.toml`, `README.md`, `doc/requirements.md` and `BRIEF.md`, and leaves no file ending in `.txt`.\n  - Copying `new` writes `BRIEF.md` only, besides `.git`.\n  - `git log --oneline` of a copy shows exactly one commit, `Sample <name>`, and `git status --porcelain` is empty.\n  - Copying into a folder that is not empty raises `ValueError`.\n- **The seeded ambiguities, for both samples:**\n  - `seeded.yaml` loads as a list of items, each with an id, a kind and a non-empty marker.\n  - Every kind is in `vague-word`, `placeholder`, `contradictions`, `terminology-drift` and `corpus-meaning`, and each of the last three kinds appears at least once across the two samples.\n  - Every marker appears, case-insensitively, in the brief or in a file of the copied project, so a contender can find it.\n- **The acceptance tests:**\n  - Each sample's `acceptance/` holds at least one `*.py.txt`.\n  - Run with `sys.executable -m pytest` on a copy of the acceptance folder (stored names), with `PYTHONPATH` set to the bare copied project's `src` and root, they fail.\n  - The existing project's own tests (`test/test_ledger.py`) pass on the bare copy.\n\nSkip when `git` is not on the PATH. Write the tests as sentences, one class, nothing at module level but imports and classes. Use no mocks.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/sample/sample.py\n- class SampleProject:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent)\n  - SUFFIX: ClassVar[str] = \".txt\"\n  - BRIEF: ClassVar[str] = \"BRIEF.md\"\n  - NAMES: ClassVar[Tuple[str, ...]] = (\"new\", \"existing\")\n  - def __init__(self, name: str, folder: Optional[Path] = None) -> None  (attribute name; folder defaults to FOLDER; raises ValueError for a name not in NAMES)\n  - def brief(self) -> str  (the text of <folder>/<name>/brief.md)\n  - def seeded(self) -> Path  (<folder>/<name>/seeded.yaml)\n  - def acceptance(self) -> Path  (<folder>/<name>/acceptance/)\n  - def stored_name(self, name: str) -> str  (the name a stored file takes once copied: the trailing \".txt\" is dropped, then, for a name ending in \".py\", every \"-\" becomes \"_\". So \"test-monthly.py.txt\" becomes \"test_monthly.py\" and \"README.md.txt\" becomes \"README.md\")\n  - def copy(self, target: Path) -> Path  (raises ValueError when target exists and is not empty. Copies every file of <folder>/<name>/project/ (the new sample has none) under its stored_name, at the same relative folder, and writes brief() to BRIEF.md at the root. Then runs `git init -b main`, sets the local user.name \"Head to head\" and user.email \"head-to-head@example.com\", commits every file once with the message \"Sample <name>\", and returns target)\n\nData (no stored file name holds an underscore: kebab-case-files):\n- sample/new/brief.md: the brief of a new product, the Python package `reading` (src/reading/reading.py) with class ReadingList: add(title: str) -> None, mark_read(title: str) -> None, unread() -> List[str]\n- sample/new/seeded.yaml and sample/new/acceptance/test-reading.py.txt\n- sample/existing/brief.md: the change asked of the existing ledger, monthly totals: Ledger.monthly_total(year: int, month: int) -> int\n- sample/existing/seeded.yaml and sample/existing/acceptance/test-monthly.py.txt\n- sample/existing/project/: pyproject.toml.txt, README.md.txt, src/ledger/ledger.py.txt (class Ledger: add(amount_cents: int, category: str, day: date) -> None, total() -> int), test/test-ledger.py.txt, doc/requirements.md.txt\n- seeded.yaml: a YAML list of {id: kebab-case and unique, kind: vague-word | placeholder | contradictions | terminology-drift | corpus-meaning, marker: a phrase that appears in the brief or the project's documents of that sample}\n- acceptance/*.py.txt: pytest tests that import the product (`from reading.reading import ReadingList`, `from ledger.ledger import Ledger`) and fail on the bare copy of the sample",
    "done_when": "The test file exists and `uv run ruff check tests/e2e/benchmark/sample` passes. `uv run pytest tests/e2e/benchmark/sample -n 2` fails only because `tests/e2e/benchmark/sample/sample.py` and the data do not exist yet.",
    "interface": "tests/e2e/benchmark/sample/sample.py\n- class SampleProject:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent)\n  - SUFFIX: ClassVar[str] = \".txt\"\n  - BRIEF: ClassVar[str] = \"BRIEF.md\"\n  - NAMES: ClassVar[Tuple[str, ...]] = (\"new\", \"existing\")\n  - def __init__(self, name: str, folder: Optional[Path] = None) -> None  (attribute name; folder defaults to FOLDER; raises ValueError for a name not in NAMES)\n  - def brief(self) -> str  (the text of <folder>/<name>/brief.md)\n  - def seeded(self) -> Path  (<folder>/<name>/seeded.yaml)\n  - def acceptance(self) -> Path  (<folder>/<name>/acceptance/)\n  - def stored_name(self, name: str) -> str  (the name a stored file takes once copied: the trailing \".txt\" is dropped, then, for a name ending in \".py\", every \"-\" becomes \"_\". So \"test-monthly.py.txt\" becomes \"test_monthly.py\" and \"README.md.txt\" becomes \"README.md\")\n  - def copy(self, target: Path) -> Path  (raises ValueError when target exists and is not empty. Copies every file of <folder>/<name>/project/ (the new sample has none) under its stored_name, at the same relative folder, and writes brief() to BRIEF.md at the root. Then runs `git init -b main`, sets the local user.name \"Head to head\" and user.email \"head-to-head@example.com\", commits every file once with the message \"Sample <name>\", and returns target)\n\nData (no stored file name holds an underscore: kebab-case-files):\n- sample/new/brief.md: the brief of a new product, the Python package `reading` (src/reading/reading.py) with class ReadingList: add(title: str) -> None, mark_read(title: str) -> None, unread() -> List[str]\n- sample/new/seeded.yaml and sample/new/acceptance/test-reading.py.txt\n- sample/existing/brief.md: the change asked of the existing ledger, monthly totals: Ledger.monthly_total(year: int, month: int) -> int\n- sample/existing/seeded.yaml and sample/existing/acceptance/test-monthly.py.txt\n- sample/existing/project/: pyproject.toml.txt, README.md.txt, src/ledger/ledger.py.txt (class Ledger: add(amount_cents: int, category: str, day: date) -> None, total() -> int), test/test-ledger.py.txt, doc/requirements.md.txt\n- seeded.yaml: a YAML list of {id: kebab-case and unique, kind: vague-word | placeholder | contradictions | terminology-drift | corpus-meaning, marker: a phrase that appears in the brief or the project's documents of that sample}\n- acceptance/*.py.txt: pytest tests that import the product (`from reading.reading import ReadingList`, `from ledger.ledger import Ledger`) and fail on the bare copy of the sample",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the person's minutes, the defects after the merge and the ambiguities found",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/measure/test_minute.py",
      "tests/e2e/benchmark/measure/defect/test_defect.py",
      "tests/e2e/benchmark/measure/ambiguity/test_ambiguity.py"
    ],
    "brief": "Write the tests of three measures: `PersonMinutes`, `DefectCount` and `AmbiguityCount`. Also check that `ContenderMeasures` holds what a contender's run on one sample measured. K15 writes the modules later, to the interface below.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 2: tokens, time, the person's minutes, defects found after the merge and ambiguities found.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\n`measure/test_minute.py` holds one class, `TestPersonMinutes`, with these tests:\n- With no recorded file, the minutes are interventions × the per-intervention rate (3 interventions at 2.0 give 6.0).\n- A recorded YAML that names the pair wins.\n- A recorded YAML that does not name the pair falls back to the rate.\n- These raise `ValueError`: a negative rate, a negative recorded value, and a recorded file that is a list.\n- `ContenderMeasures` keeps its five fields, in the interface's order.\n\n`measure/defect/test_defect.py` holds one class, `TestDefectCount`. Build every acceptance folder and project in `tmp_path`, with `*.py.txt` files written by the test. The tests are:\n- Two failing tests and one passing test count 2.\n- A test that imports a module of the project's `src/` passes when the project holds it.\n- A file named `test-a-thing.py.txt` is run as `test_a_thing.py`.\n- An acceptance file with a syntax error still counts its `def test_` functions as defects when no report is written. (A collection error yields a report with errors, so check the count is at least 1.)\n- `work` receives `report.xml`.\n\n`measure/ambiguity/test_ambiguity.py` holds one class, `TestAmbiguityCount`, with these tests:\n- Markers are found case-insensitively.\n- `found` returns the ids sorted.\n- `by_kind` lists every kind of `KINDS`, with 0 for those not found.\n- An unknown kind, a repeated id and an empty marker each raise `ValueError`.\n\nWrite the tests as sentences, one `Test<Subject>` class per file, nothing at module level but imports and classes. Use real processes and no mocks.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/measure/measure.py\n- class ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float] (every measure and check of the catalogue, by name); steps: List[MeasuredStep]\n\ntests/e2e/benchmark/measure/minute.py\n- class PersonMinutes:\n  - def __init__(self, minutes_per_intervention: float, recorded: Optional[Path] = None) -> None  (recorded: a YAML file {<contender>: {<sample>: <minutes>}} the maintainer writes during a real run)\n  - def minutes(self, contender: str, sample: str, interventions: int) -> float  (the recorded minutes when the file names the pair, else interventions * minutes_per_intervention)\n  - Raises ValueError for a negative minutes_per_intervention, for a negative recorded value, and for a recorded file that is not that mapping.\n\ntests/e2e/benchmark/measure/defect/defect.py\n- class DefectCount:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, acceptance: Path, environment: Optional[Dict[str, str]] = None) -> None\n  - def count(self, project: Path, work: Path) -> int  (copies every *.py.txt of `acceptance` into `work` under its stored name: \".txt\" dropped, then every \"-\" turned into \"_\". Runs `sys.executable -m pytest <work> -q -p no:cacheprovider --junitxml=<work>/report.xml` in `work`, with PYTHONPATH set to \"<project>/src\" + os.pathsep + \"<project>\" over `environment` (os.environ when None). Returns the failures plus the errors of the report. When no report is written, every acceptance test function (def test_) counts as a defect)\n\ntests/e2e/benchmark/measure/ambiguity/ambiguity.py\n- class AmbiguityCount:\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"vague-word\", \"placeholder\", \"contradictions\", \"terminology-drift\", \"corpus-meaning\")\n  - def __init__(self, seeded: Path) -> None  (reads a YAML list of {id, kind, marker}; raises ValueError for an unknown kind, a repeated id or an empty marker)\n  - def found(self, text: str) -> List[str]  (the sorted ids of the seeded items whose marker appears in text, case-insensitively)\n  - def by_kind(self, text: str) -> Dict[str, int]  (every kind of KINDS mapped to the number found, 0 included)\n\nUsed from another task (K14), as pinned there:\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "done_when": "The three test files exist and `uv run ruff check tests/e2e/benchmark/measure` passes. `uv run pytest tests/e2e/benchmark/measure -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "tests/e2e/benchmark/measure/measure.py\n- class ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float] (every measure and check of the catalogue, by name); steps: List[MeasuredStep]\n\ntests/e2e/benchmark/measure/minute.py\n- class PersonMinutes:\n  - def __init__(self, minutes_per_intervention: float, recorded: Optional[Path] = None) -> None  (recorded: a YAML file {<contender>: {<sample>: <minutes>}} the maintainer writes during a real run)\n  - def minutes(self, contender: str, sample: str, interventions: int) -> float  (the recorded minutes when the file names the pair, else interventions * minutes_per_intervention)\n  - Raises ValueError for a negative minutes_per_intervention, for a negative recorded value, and for a recorded file that is not that mapping.\n\ntests/e2e/benchmark/measure/defect/defect.py\n- class DefectCount:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, acceptance: Path, environment: Optional[Dict[str, str]] = None) -> None\n  - def count(self, project: Path, work: Path) -> int  (copies every *.py.txt of `acceptance` into `work` under its stored name: \".txt\" dropped, then every \"-\" turned into \"_\". Runs `sys.executable -m pytest <work> -q -p no:cacheprovider --junitxml=<work>/report.xml` in `work`, with PYTHONPATH set to \"<project>/src\" + os.pathsep + \"<project>\" over `environment` (os.environ when None). Returns the failures plus the errors of the report. When no report is written, every acceptance test function (def test_) counts as a defect)\n\ntests/e2e/benchmark/measure/ambiguity/ambiguity.py\n- class AmbiguityCount:\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"vague-word\", \"placeholder\", \"contradictions\", \"terminology-drift\", \"corpus-meaning\")\n  - def __init__(self, seeded: Path) -> None  (reads a YAML list of {id, kind, marker}; raises ValueError for an unknown kind, a repeated id or an empty marker)\n  - def found(self, text: str) -> List[str]  (the sorted ids of the seeded items whose marker appears in text, case-insensitively)\n  - def by_kind(self, text: str) -> Dict[str, int]  (every kind of KINDS mapped to the number found, 0 included)\n\nUsed from another task (K14), as pinned there:\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the spread across runs and the scoring of the matrix",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/spread/test_summary.py",
      "tests/e2e/benchmark/score/test_score.py"
    ],
    "brief": "Write the tests of the spread across repeated runs (`RunSummary`, `MeasureSpread`) and of the re-scored matrix (`HeadToHeadScore`, `ScoredCriterion`, `CriterionGap`, `ScoreMatrix`). K16 and K17 write the modules later, to the interface below.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 3, 5, 6 and 7.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): \"at least as well rated\". The ticket takes the strictest reading of the win condition, so a tie is a gap.\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nBuild every input by hand from `Criterion`, `ContenderMeasures` and `MeasuredStep` values. Do not read the catalogue.\n\n`spread/test_summary.py` holds one class, `TestRunSummary`, with these tests:\n- Three runs with tokens 100, 300 and 200 give a median of 200, a low of 100, a high of 300 and 3 runs.\n- The spreads are sorted by contender, sample and measure, and only model measures get one.\n- `merged` keeps the first run's order, version and steps, puts the medians in for model measures, and keeps the first run's other values.\n- `unstable` is empty when the deterministic values match.\n- `unstable` names `<contender>/<sample>/<name>` when a check differs, and `<contender>/<sample>/version` when the version differs.\n- No runs, or runs with different pairs, raise `ValueError`.\n\n`score/test_score.py` holds one class, `TestHeadToHeadScore`, with these tests:\n- **Wins and losses:**\n  - A strict win of harness-scaffold on a higher-is-better check gives that winner and no gap.\n  - On a lower-is-better measure, the smallest value wins.\n  - A tie for best gives `winner` None and a `tie` gap carrying the criterion's next step.\n  - A loss gives a `loss` gap.\n- **What is not measured:**\n  - A contender with no measures gives None values, no rank, and a `not-measured` gap.\n  - A contender whose values lack the measure is treated the same way.\n- **Values and ranks:** values are summed over the two samples, and the ranks are dense, ties sharing one.\n- **Order and tracked items:** rows and gaps follow the criteria's order, and `tracked` items such as `community` and `maturity` are copied into the matrix and are never a row.\n- **Versions and usage:** versions hold each measured contender's version, and usage sums the input plus output tokens and the cost over every step of every sample (criterion 7).\n- **Determinism:** scoring the same measures twice gives equal matrices.\n\nWrite the tests as sentences, one `Test<Subject>` class per file, nothing at module level but imports and classes.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/spread/spread.py\n- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n\ntests/e2e/benchmark/spread/summary.py\n- class RunSummary:\n  - def __init__(self, model_measures: Sequence[str]) -> None\n  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)\n  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)\n  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. \"<contender>/<sample>/<name>\" for each value that is not a model measure and differs between runs, and \"<contender>/<sample>/version\" when the version differs)\n  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.\n\ntests/e2e/benchmark/score/row.py\n- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)\n\ntests/e2e/benchmark/score/gap.py\n- class CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n\ntests/e2e/benchmark/score/matrix.py\n- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]\n\ntests/e2e/benchmark/score/score.py\n- class HeadToHeadScore:\n  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\") -> None\n  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n  - Rules:\n    - Rows follow the criteria's order.\n    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).\n    - better \"higher\" or \"lower\" orders the values.\n    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: \"not-measured\" if any contender is not measured, \"tie\" if the subject shares the best value, else \"loss\". Gaps follow the criteria's order.\n    - A tracked item is never a row, and `tracked` is copied into the matrix.\n    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.\n    - usage is summed from the steps.\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str (\"higher\" or \"lower\"); next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "done_when": "Both test files exist and `uv run ruff check tests/e2e/benchmark/spread tests/e2e/benchmark/score` passes. Their pytest run fails only because the modules of the interface do not exist yet.",
    "interface": "tests/e2e/benchmark/spread/spread.py\n- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n\ntests/e2e/benchmark/spread/summary.py\n- class RunSummary:\n  - def __init__(self, model_measures: Sequence[str]) -> None\n  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)\n  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)\n  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. \"<contender>/<sample>/<name>\" for each value that is not a model measure and differs between runs, and \"<contender>/<sample>/version\" when the version differs)\n  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.\n\ntests/e2e/benchmark/score/row.py\n- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)\n\ntests/e2e/benchmark/score/gap.py\n- class CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n\ntests/e2e/benchmark/score/matrix.py\n- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]\n\ntests/e2e/benchmark/score/score.py\n- class HeadToHeadScore:\n  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\") -> None\n  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n  - Rules:\n    - Rows follow the criteria's order.\n    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).\n    - better \"higher\" or \"lower\" orders the values.\n    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: \"not-measured\" if any contender is not measured, \"tie\" if the subject shares the best value, else \"loss\". Gaps follow the criteria's order.\n    - A tracked item is never a row, and `tracked` is copied into the matrix.\n    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.\n    - usage is summed from the steps.\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str (\"higher\" or \"lower\"); next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the result page and the claim check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/page/test_page.py",
      "tests/e2e/benchmark/claim/test_claim.py"
    ],
    "brief": "Write the tests of the result page (`ResultPage`) and of the claim check (`ClaimCheck`), which refuses a page that claims to beat a contender on a criterion the result does not show. K18 writes the modules later, to the interface below.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 3, 4, 5, 6 and 7, and its Measure: \"Claims in the documentation with no row in the result: 0\".\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): \"No claim of beats is made before the head-to-head runs\".\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nBuild the `ScoreMatrix`, `ScoredCriterion`, `CriterionGap`, `Criterion` and `MeasureSpread` values by hand.\n\n`page/test_page.py` holds one class, `TestResultPage`, with these tests:\n- The text starts with `TITLE`, and the `SECTIONS` follow in order.\n- `stand-in` mode writes the stand-in line, and an unknown mode raises `ValueError`.\n- A value not measured reads `not measured`, and a row without a winner reads `none`.\n- Gaps list the criterion id, the reason and the next step, or `None.` when there are none.\n- Every `MeasureSpread` is a row.\n- `Stable.` is written when nothing is unstable, and each unstable name is written otherwise.\n- Tokens and cost show the cost with 4 decimals.\n- Community and maturity are under `Tracked, not scored` and never in the matrix.\n- Two renders of the same input are equal.\n- The rendered text holds no match of `ClaimCheck.PATTERN`.\n- `write` creates its parent folders and writes UTF-8 with `\\n` line endings.\n\n`claim/test_claim.py` holds one class, `TestClaimCheck`, with these tests:\n- **On a root built in `tmp_path`, holding `README.md` and `docs/guide.md`:**\n  - A line \"Harness-Scaffold beats BMAD on approval gates.\" is reported as `docs/guide.md:<line>` when the matrix is None.\n  - The same line is not reported when the matrix has `approval-gates` won by harness-scaffold.\n  - It is reported when the `approval-gates` row has no winner.\n  - A line that names no contender is never a claim.\n  - Pages under `docs/specs/` and `docs/tickets/` are left out.\n  - `pages()` is sorted and holds no duplicate.\n- **On the real repository root** (`Path(__file__).resolve().parents[4]`): `claims(None)` is empty. No page of the repository may claim to beat BMAD or OpenSpec before the full run.\n\nWrite the tests as sentences, one `Test<Subject>` class per file, nothing at module level but imports and classes.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/page/page.py\n- class ResultPage:\n  - TITLE: ClassVar[str] = \"# The head-to-head against BMAD and OpenSpec: the result\"\n  - MODES: ClassVar[Tuple[str, ...]] = (\"stand-in\", \"full\")\n  - STAND_IN_LINE: ClassVar[str] = \"Stand-in agents: no contender's score holds until the full run.\"\n  - SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Run\", \"## Versions\", \"## Matrix\", \"## Gaps\", \"## Spread\", \"## Stability\", \"## Tokens and cost\", \"## Tracked, not scored\")\n  - def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str  (raises ValueError for a mode not in MODES. The text is TITLE, then the SECTIONS in that order:\n    - Run: the mode, and STAND_IN_LINE in \"stand-in\" mode.\n    - Versions: one table row per contender of matrix.versions.\n    - Matrix: one table row per ScoredCriterion, with the id, the title, one column per contender (the value with 2 decimals, or \"not measured\") and the winner or \"none\".\n    - Gaps: one table row per CriterionGap (criterion id, reason, next step), or the line \"None.\" when there is none.\n    - Spread: one table row per MeasureSpread (contender, sample, measure, median, low, high, runs).\n    - Stability: \"Stable.\" when unstable is empty, else one bullet per name.\n    - Tokens and cost: one table row per contender of matrix.usage (tokens, and the cost in USD with 4 decimals).\n    - Tracked, not scored: one bullet per tracked item, reading \"<item>: tracked beside the result, not scored\".\n    It holds no date or time, so the same input renders the same text, and none of the words ClaimCheck.PATTERN matches)\n  - def write(self, text: str, target: Path) -> Path  (UTF-8, newline \"\\n\", parent folders created; returns target)\n\ntests/e2e/benchmark/claim/claim.py\n- class ClaimCheck:\n  - PATTERN: ClassVar[str]  (a case-insensitive regular expression of a claim: one of beat, beats, outperform, outperforms, better than or wins against, on the same line as BMAD or OpenSpec)\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - EXCLUDED: ClassVar[Tuple[str, ...]] = (\"docs/specs/\", \"docs/tickets/\")\n  - SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\", \".graphify\", \"__pycache__\")\n  - def __init__(self, root: Path) -> None\n  - def pages(self) -> List[Path]  (every README.md under root and every *.md under root/docs, leaving out the SKIPPED folders and the paths that start with an EXCLUDED prefix; sorted, with no duplicate)\n  - def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]  (sorted \"<posix path relative to root>:<line number>\" for each line of pages() that holds a claim naming no criterion (by id or title, case-insensitively) whose ScoredCriterion.winner is SUBJECT in matrix; every claim when matrix is None)\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]\n- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]\n- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str; next_step: str\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int",
    "done_when": "Both test files exist and `uv run ruff check tests/e2e/benchmark/page tests/e2e/benchmark/claim` passes. Their pytest run fails only because the modules of the interface do not exist yet.",
    "interface": "tests/e2e/benchmark/page/page.py\n- class ResultPage:\n  - TITLE: ClassVar[str] = \"# The head-to-head against BMAD and OpenSpec: the result\"\n  - MODES: ClassVar[Tuple[str, ...]] = (\"stand-in\", \"full\")\n  - STAND_IN_LINE: ClassVar[str] = \"Stand-in agents: no contender's score holds until the full run.\"\n  - SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Run\", \"## Versions\", \"## Matrix\", \"## Gaps\", \"## Spread\", \"## Stability\", \"## Tokens and cost\", \"## Tracked, not scored\")\n  - def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str  (raises ValueError for a mode not in MODES. The text is TITLE, then the SECTIONS in that order:\n    - Run: the mode, and STAND_IN_LINE in \"stand-in\" mode.\n    - Versions: one table row per contender of matrix.versions.\n    - Matrix: one table row per ScoredCriterion, with the id, the title, one column per contender (the value with 2 decimals, or \"not measured\") and the winner or \"none\".\n    - Gaps: one table row per CriterionGap (criterion id, reason, next step), or the line \"None.\" when there is none.\n    - Spread: one table row per MeasureSpread (contender, sample, measure, median, low, high, runs).\n    - Stability: \"Stable.\" when unstable is empty, else one bullet per name.\n    - Tokens and cost: one table row per contender of matrix.usage (tokens, and the cost in USD with 4 decimals).\n    - Tracked, not scored: one bullet per tracked item, reading \"<item>: tracked beside the result, not scored\".\n    It holds no date or time, so the same input renders the same text, and none of the words ClaimCheck.PATTERN matches)\n  - def write(self, text: str, target: Path) -> Path  (UTF-8, newline \"\\n\", parent folders created; returns target)\n\ntests/e2e/benchmark/claim/claim.py\n- class ClaimCheck:\n  - PATTERN: ClassVar[str]  (a case-insensitive regular expression of a claim: one of beat, beats, outperform, outperforms, better than or wins against, on the same line as BMAD or OpenSpec)\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - EXCLUDED: ClassVar[Tuple[str, ...]] = (\"docs/specs/\", \"docs/tickets/\")\n  - SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\", \".graphify\", \"__pycache__\")\n  - def __init__(self, root: Path) -> None\n  - def pages(self) -> List[Path]  (every README.md under root and every *.md under root/docs, leaving out the SKIPPED folders and the paths that start with an EXCLUDED prefix; sorted, with no duplicate)\n  - def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]  (sorted \"<posix path relative to root>:<line number>\" for each line of pages() that holds a claim naming no criterion (by id or title, case-insensitively) whose ScoredCriterion.winner is SUBJECT in matrix; every claim when matrix is None)\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]\n- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]\n- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str; next_step: str\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the engine installed from its built package",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/install/test_install.py"
    ],
    "brief": "Write the tests of `EngineInstall`, which builds the engine's wheel and installs it into an environment of its own, so that the head-to-head runs the engine as a user gets it. K13 writes the module later, to the interface below.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).\n- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24): \"installs the engine from the built package\" (acceptance criterion 9).\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\n`tests/e2e/benchmark/install/test_install.py` holds one class, `TestEngineInstall`, skipped when `uv` is not on the PATH. A class-scoped fixture builds once into `tmp_path_factory`. The tests are:\n- `build()` returns one `hscaffold-*.whl` under `<work>/dist`.\n- `install()` returns a script inside `<work>/venv`, not inside the repository's `.venv`.\n- `version(script)` equals the `version` of `[project]` in the repository's `pyproject.toml`, read with `tomllib`.\n- The installed script answers `--help` with exit code 0.\n- A root with no `pyproject.toml` (an empty `tmp_path`) makes `build()` raise `RuntimeError`.\n\nWrite the tests as sentences, one class, nothing at module level but imports and classes. The repository root is `Path(__file__).resolve().parents[4]`, written as a `ClassVar`.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/install/install.py\n- class EngineInstall:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - PYTHON: ClassVar[str] = \"3.13\"\n  - def __init__(self, root: Path, work: Path) -> None  (root: the repository root, which holds pyproject.toml; work: a folder for the wheel and the environment, created when missing)\n  - def build(self) -> Path  (runs `uv build --wheel --out-dir <work>/dist` in root and returns the one hscaffold-*.whl; raises RuntimeError holding uv's output when uv fails or exactly one wheel is not found)\n  - def install(self, wheel: Path) -> Path  (runs `uv venv <work>/venv --python 3.13`, then `uv pip install --python <the venv's python> <wheel>`; returns the venv's console script, bin/hscaffold, or Scripts/hscaffold.exe on Windows; raises RuntimeError holding uv's output on a failure)\n  - def version(self, script: Path) -> str  (the last non-empty line of `<script> --version`, stripped; raises RuntimeError when it exits non-zero)",
    "done_when": "The test file exists and `uv run ruff check tests/e2e/benchmark/install` passes. `uv run pytest tests/e2e/benchmark/install -n 2` fails only because `tests/e2e/benchmark/install/install.py` does not exist yet.",
    "interface": "tests/e2e/benchmark/install/install.py\n- class EngineInstall:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - PYTHON: ClassVar[str] = \"3.13\"\n  - def __init__(self, root: Path, work: Path) -> None  (root: the repository root, which holds pyproject.toml; work: a folder for the wheel and the environment, created when missing)\n  - def build(self) -> Path  (runs `uv build --wheel --out-dir <work>/dist` in root and returns the one hscaffold-*.whl; raises RuntimeError holding uv's output when uv fails or exactly one wheel is not found)\n  - def install(self, wheel: Path) -> Path  (runs `uv venv <work>/venv --python 3.13`, then `uv pip install --python <the venv's python> <wheel>`; returns the venv's console script, bin/hscaffold, or Scripts/hscaffold.exe on Windows; raises RuntimeError holding uv's output on a failure)\n  - def version(self, script: Path) -> str  (the last non-empty line of `<script> --version`, stripped; raises RuntimeError when it exits non-zero)",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the harness part with stand-in agents, and the maintainer's full run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/run/test_run.py",
      "tests/e2e/benchmark/test_full.py"
    ],
    "brief": "Write the end-to-end tests of the head-to-head. K19 writes `HeadToHead` later, and the other classes come from K09 to K18, all to the interface below.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), all seven criteria and its Tests section: stand-in agents in CI for the harness part, the full run with the real tools by the maintainer.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the engine is not changed.\n- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): tokens and cost.\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n- T11 (docs/specs/03-technical/t11-documentation/README.md).\n\n**`run/test_run.py`** holds one class, `TestHeadToHead`: the CI harness part (criterion 8). Skip it on `win32`, and when `uv` or `git` is missing.\n\nOne class-scoped fixture sets everything up:\n- It builds and installs the engine with `EngineInstall` into `tmp_path_factory`.\n- It writes `StandInAgent` into a folder, and `AgentWrapper` (target: the stand-in, log: `<work>/usage.jsonl`) into another.\n- The environment is `os.environ` with:\n  - `PATH` starting with the wrapper folder;\n  - `HOME` and `USERPROFILE` set to a temporary home;\n  - `NO_COLOR=1`;\n  - a Git author and committer (`Head to head`, `head-to-head@example.com`).\n- It runs `HeadToHead` twice, each run with a work folder and a `UsageLog` of its own. The only plan is `ContenderPlan(\"harness-scaffold\", <installed version>)`, with `HeadToHeadCatalog()` and `PersonMinutes(catalog.minutes_per_intervention())`.\n\nThe tests are:\n- For each sample, the steps recorded are the catalogue's steps, in order: each step with commands appears, and no other step does (criterion 1).\n- The version recorded is the installed engine's version.\n- The engine run is the script installed from the wheel, inside the work folder.\n- The install step exits 0 for both samples (criterion 9).\n- Every measure and every check of the catalogue is a key of `values` for each sample (criterion 2).\n- The tokens of each sample equal 1500 × the number of agent steps whose output shows the stand-in was reached. At least, tokens and cost are what the usage log holds for those steps (criterion 7).\n- `RunSummary(model_measures).unstable(both runs)` is empty, and `spreads` gives one row per model measure and sample, with `runs == 2` (criterion 5).\n- **Scoring with all three contenders** (`ContenderPlan.CONTENDERS`) and `catalog.tracked()`:\n  - BMAD and OpenSpec, not run, are `not measured`.\n  - Every criterion where harness-scaffold is not the strict winner is a gap. Here every criterion is a gap, with reason `not-measured`, and the gap carries the catalogue's next step (criterion 3).\n  - Community and maturity are tracked, never rows (criterion 6).\n- The page rendered in `stand-in` mode and written to a temporary `docs/head-to-head/result.md` has no claim by `ClaimCheck(<that temporary root>).claims(matrix)` (criterion 4).\n\n**`test_full.py`** holds one class, `TestFullRun`: the maintainer's paid run with the real tools. It is skipped unless:\n- `HSCAFFOLD_BENCHMARK_FULL` is `1`;\n- `HSCAFFOLD_BENCHMARK_BMAD_VERSION` and `HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION` are set;\n- `claude` is on the PATH;\n- `uv` and `git` are present.\n\nIt installs the engine from the built wheel, wraps the real `claude` with `AgentWrapper`, and builds the three plans with their versions. It runs `HeadToHead` `HSCAFFOLD_BENCHMARK_RUNS` times (default 2), with `PersonMinutes` reading `HSCAFFOLD_BENCHMARK_MINUTES` when it is set. It merges and scores the runs, and writes `docs/head-to-head/result.md` of the repository in `full` mode. It then asserts:\n- every criterion of the catalogue is a row;\n- every gap carries a next step;\n- the usage of each contender is reported;\n- `ClaimCheck(<repository root>).claims(matrix)` is empty.\n\nWrite the tests as sentences, one class per file, nothing at module level but imports and classes. Fixtures are methods and constants are `ClassVar`s. Use no mocks.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/run/run.py\n- class HeadToHead:\n  - def __init__(self, catalog: HeadToHeadCatalog, plans: Sequence[ContenderPlan], work: Path, environment: Dict[str, str], engine: Path, minutes: PersonMinutes, usage: UsageLog, samples: Optional[Sequence[SampleProject]] = None) -> None  (engine: the hscaffold script installed from the built wheel by EngineInstall; samples default to SampleProject(name) for each name of catalog.samples())\n  - def run(self) -> List[ContenderMeasures]  (one ContenderMeasures per plan and sample, plans in order, then samples in order)\n  - For each plan and each sample, it:\n    - calls plan.check(catalog.steps(), catalog.samples());\n    - copies the sample to <work>/<contender>/<sample>/project with SampleProject.copy;\n    - sets the placeholder values: version (plan.version), project, engine, sample (the sample's name), brief (<project>/BRIEF.md) and plan (plan.folder);\n    - records as version the last non-empty stdout line of plan.version_command() (placeholders replaced), or \"unknown\" when it fails;\n    - runs each step of catalog.steps() in order, each PlannedCommand of plan.step_commands(step, sample) through StepRunner(environment, values, usage).run. A failed step does not stop the run.\n  - Its values are:\n    - tokens: the input plus output tokens, summed;\n    - cost-usd and time-s: summed;\n    - person-minutes: minutes.minutes(contender, sample, the sum of interventions);\n    - defects-after-merge: DefectCount(sample.acceptance(), environment).count(project, <work>/<contender>/<sample>/acceptance);\n    - ambiguities-found: len(AmbiguityCount(sample.seeded()).found(every step's output joined by \"\\n\"));\n    - each check of catalog.checks(): ProbeRunner(environment, values).value(commands, project) when plan.probes() names it; else AmbiguityCount.by_kind of the joined outputs when the check is one of contradictions, terminology-drift and corpus-meaning; else 0.0.\n\nThe classes it and its tests use, pinned by their own tasks:\n- tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog(config: Optional[AppConfigFile] = None): samples() -> List[str]; steps() -> List[str]; measures() -> List[str]; model_measures() -> List[str]; checks() -> List[str]; tracked() -> List[str]; minutes_per_intervention() -> float; criteria() -> List[Criterion]\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.contender.contender.ContenderPlan(contender: str, version: str, folder: Optional[Path] = None): CONTENDERS = (\"bmad\", \"openspec\", \"harness-scaffold\"); SUBJECT = \"harness-scaffold\"; attributes contender, version, folder; check(steps: Sequence[str], samples: Sequence[str]) -> None; requires() -> List[str]; available() -> bool; version_command() -> List[str]; step_commands(step: str, sample: str) -> List[PlannedCommand]; probes() -> Dict[str, List[List[str]]]; additions() -> List[str]\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int\n- tests.e2e.benchmark.agent.stand_in_agent.StandInAgent(): write(folder: Path) -> Path (prints usage input_tokens 1200, output_tokens 300, total_cost_usd 0.0105)\n- tests.e2e.benchmark.agent.wrapper.AgentWrapper(): write(folder: Path, target: Path, log: Path) -> Path\n- tests.e2e.benchmark.agent.usage.UsageLog(path: Path): mark() -> int; since(mark: int) -> Tuple[int, int, float]\n- tests.e2e.benchmark.step.step.StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None): arguments(command: PlannedCommand) -> List[str]; run(contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str\n- tests.e2e.benchmark.probe.probe.ProbeRunner(environment: Dict[str, str], values: Dict[str, str]): value(commands: Sequence[Sequence[str]], project: Path) -> float\n- tests.e2e.benchmark.sample.sample.SampleProject(name: str, folder: Optional[Path] = None): NAMES = (\"new\", \"existing\"); attribute name; brief() -> str; seeded() -> Path; acceptance() -> Path; stored_name(name: str) -> str; copy(target: Path) -> Path\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.measure.minute.PersonMinutes(minutes_per_intervention: float, recorded: Optional[Path] = None): minutes(contender: str, sample: str, interventions: int) -> float\n- tests.e2e.benchmark.measure.defect.defect.DefectCount(acceptance: Path, environment: Optional[Dict[str, str]] = None): count(project: Path, work: Path) -> int\n- tests.e2e.benchmark.measure.ambiguity.ambiguity.AmbiguityCount(seeded: Path): KINDS; found(text: str) -> List[str]; by_kind(text: str) -> Dict[str, int]\n- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n- tests.e2e.benchmark.spread.summary.RunSummary(model_measures: Sequence[str]): spreads(runs) -> List[MeasureSpread]; merged(runs) -> List[ContenderMeasures]; unstable(runs) -> List[str]  (runs: Sequence[Sequence[ContenderMeasures]])\n- tests.e2e.benchmark.score.score.HeadToHeadScore(criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\"): score(measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]\n- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]\n- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n- tests.e2e.benchmark.page.page.ResultPage(): MODES = (\"stand-in\", \"full\"); render(matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str; write(text: str, target: Path) -> Path\n- tests.e2e.benchmark.claim.claim.ClaimCheck(root: Path): pages() -> List[Path]; claims(matrix: Optional[ScoreMatrix]) -> List[str]\n- tests.e2e.benchmark.install.install.EngineInstall(root: Path, work: Path): build() -> Path; install(wheel: Path) -> Path; version(script: Path) -> str",
    "done_when": "Both test files exist and `uv run ruff check tests/e2e/benchmark/run tests/e2e/benchmark/test_full.py` passes. `uv run pytest tests/e2e/benchmark/run tests/e2e/benchmark/test_full.py -n 2` fails only because the modules of the interface do not exist yet. `test_full.py` is skipped without its variables.",
    "interface": "tests/e2e/benchmark/run/run.py\n- class HeadToHead:\n  - def __init__(self, catalog: HeadToHeadCatalog, plans: Sequence[ContenderPlan], work: Path, environment: Dict[str, str], engine: Path, minutes: PersonMinutes, usage: UsageLog, samples: Optional[Sequence[SampleProject]] = None) -> None  (engine: the hscaffold script installed from the built wheel by EngineInstall; samples default to SampleProject(name) for each name of catalog.samples())\n  - def run(self) -> List[ContenderMeasures]  (one ContenderMeasures per plan and sample, plans in order, then samples in order)\n  - For each plan and each sample, it:\n    - calls plan.check(catalog.steps(), catalog.samples());\n    - copies the sample to <work>/<contender>/<sample>/project with SampleProject.copy;\n    - sets the placeholder values: version (plan.version), project, engine, sample (the sample's name), brief (<project>/BRIEF.md) and plan (plan.folder);\n    - records as version the last non-empty stdout line of plan.version_command() (placeholders replaced), or \"unknown\" when it fails;\n    - runs each step of catalog.steps() in order, each PlannedCommand of plan.step_commands(step, sample) through StepRunner(environment, values, usage).run. A failed step does not stop the run.\n  - Its values are:\n    - tokens: the input plus output tokens, summed;\n    - cost-usd and time-s: summed;\n    - person-minutes: minutes.minutes(contender, sample, the sum of interventions);\n    - defects-after-merge: DefectCount(sample.acceptance(), environment).count(project, <work>/<contender>/<sample>/acceptance);\n    - ambiguities-found: len(AmbiguityCount(sample.seeded()).found(every step's output joined by \"\\n\"));\n    - each check of catalog.checks(): ProbeRunner(environment, values).value(commands, project) when plan.probes() names it; else AmbiguityCount.by_kind of the joined outputs when the check is one of contradictions, terminology-drift and corpus-meaning; else 0.0.\n\nThe classes it and its tests use, pinned by their own tasks:\n- tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog(config: Optional[AppConfigFile] = None): samples() -> List[str]; steps() -> List[str]; measures() -> List[str]; model_measures() -> List[str]; checks() -> List[str]; tracked() -> List[str]; minutes_per_intervention() -> float; criteria() -> List[Criterion]\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.contender.contender.ContenderPlan(contender: str, version: str, folder: Optional[Path] = None): CONTENDERS = (\"bmad\", \"openspec\", \"harness-scaffold\"); SUBJECT = \"harness-scaffold\"; attributes contender, version, folder; check(steps: Sequence[str], samples: Sequence[str]) -> None; requires() -> List[str]; available() -> bool; version_command() -> List[str]; step_commands(step: str, sample: str) -> List[PlannedCommand]; probes() -> Dict[str, List[List[str]]]; additions() -> List[str]\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int\n- tests.e2e.benchmark.agent.stand_in_agent.StandInAgent(): write(folder: Path) -> Path (prints usage input_tokens 1200, output_tokens 300, total_cost_usd 0.0105)\n- tests.e2e.benchmark.agent.wrapper.AgentWrapper(): write(folder: Path, target: Path, log: Path) -> Path\n- tests.e2e.benchmark.agent.usage.UsageLog(path: Path): mark() -> int; since(mark: int) -> Tuple[int, int, float]\n- tests.e2e.benchmark.step.step.StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None): arguments(command: PlannedCommand) -> List[str]; run(contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str\n- tests.e2e.benchmark.probe.probe.ProbeRunner(environment: Dict[str, str], values: Dict[str, str]): value(commands: Sequence[Sequence[str]], project: Path) -> float\n- tests.e2e.benchmark.sample.sample.SampleProject(name: str, folder: Optional[Path] = None): NAMES = (\"new\", \"existing\"); attribute name; brief() -> str; seeded() -> Path; acceptance() -> Path; stored_name(name: str) -> str; copy(target: Path) -> Path\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.measure.minute.PersonMinutes(minutes_per_intervention: float, recorded: Optional[Path] = None): minutes(contender: str, sample: str, interventions: int) -> float\n- tests.e2e.benchmark.measure.defect.defect.DefectCount(acceptance: Path, environment: Optional[Dict[str, str]] = None): count(project: Path, work: Path) -> int\n- tests.e2e.benchmark.measure.ambiguity.ambiguity.AmbiguityCount(seeded: Path): KINDS; found(text: str) -> List[str]; by_kind(text: str) -> Dict[str, int]\n- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n- tests.e2e.benchmark.spread.summary.RunSummary(model_measures: Sequence[str]): spreads(runs) -> List[MeasureSpread]; merged(runs) -> List[ContenderMeasures]; unstable(runs) -> List[str]  (runs: Sequence[Sequence[ContenderMeasures]])\n- tests.e2e.benchmark.score.score.HeadToHeadScore(criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\"): score(measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]\n- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]\n- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n- tests.e2e.benchmark.page.page.ResultPage(): MODES = (\"stand-in\", \"full\"); render(matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str; write(text: str, target: Path) -> Path\n- tests.e2e.benchmark.claim.claim.ClaimCheck(root: Path): pages() -> List[Path]; claims(matrix: Optional[ScoreMatrix]) -> List[str]\n- tests.e2e.benchmark.install.install.EngineInstall(root: Path, work: Path): build() -> Path; install(wheel: Path) -> Path; version(script: Path) -> str",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The criteria catalogue: the head-to-head section of conf/app.yaml and its reader",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "tests/e2e/benchmark/catalog/catalog.py",
      "tests/e2e/benchmark/catalog/criterion.py"
    ],
    "brief": "Add the criteria catalogue of the head-to-head to the engine's `conf/`, and write the test-side reader that `tests/e2e/benchmark/` scores from.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 3 and 6.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): the criteria it names in its Context (approval gates, one commit per ticket, file ownership, start rule, managed and drift-checked files, specifications with IDs, the reach of AI tools and of trackers, elicitation, the change format, the checks of wording) and the three nobody wins (contradictions, terminology drift, meaning across the whole corpus). Community and maturity are tracked, not scored.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout): one section of `app.yaml` per catalogue, kebab-case keys (D38).\n\n**The `app.yaml` section:**\n- Append the `head-to-head` section exactly as the interface lists it, under a one-line `#` comment like the other sections. Give every criterion a British-English title and a concrete `next-step`, for example `Add a probe that proves the gate on the existing sample, or close the gap in the engine`.\n- This is data only. No module of `src/hscaffold/` reads it, so the engine's behaviour is unchanged (D47). Do not change any other section.\n\n**The reader:**\n- Write `Criterion` and `HeadToHeadCatalog` to the interface. They read through `AppConfigFile.section(\"head-to-head\", <key>)`.\n- Raise `ValueError` with full sentences ending in a full stop, for example `Invalid better: 'sideways'. Must be higher or lower.`\n- Put one class per file and nothing at module level but imports and classes. Use `typing` generics, `JsonValue` for raw YAML, and never `Any`, `object` or `|`.\n\nDo not touch the tests of K01.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/catalog/criterion.py\n- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str (\"higher\" or \"lower\"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)\n\ntests/e2e/benchmark/catalog/catalog.py\n- class HeadToHeadCatalog:\n  - SECTION: ClassVar[str] = \"head-to-head\"\n  - BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())\n  - def samples(self) -> List[str]\n  - def steps(self) -> List[str]\n  - def measures(self) -> List[str]\n  - def model_measures(self) -> List[str]\n  - def checks(self) -> List[str]\n  - def tracked(self) -> List[str]\n  - def minutes_per_intervention(self) -> float\n  - def criteria(self) -> List[Criterion]  (in file order)\n  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().\n\nSection head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):\n  samples: [new, existing]\n  steps: [install, set-up, specify, plan, build, review, merge]\n  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]\n  tracked: [community, maturity]\n  minutes-per-intervention: 2.0\n  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.\n\ntests/e2e/benchmark/contender/command.py\n- class PlannedCommand(NamedTuple): step: str; kind: str (\"command\": a program run as is, or \"agent\": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)\n\ntests/e2e/benchmark/contender/contender.py\n- class ContenderPlan:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds <contender>.yaml)\n  - CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\")\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"command\", \"agent\")\n  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads <folder>/<contender>.yaml with yaml.safe_load and encoding=\"utf-8\")\n  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None\n  - def requires(self) -> List[str]\n  - def available(self) -> bool  (every requires() program found by shutil.which)\n  - def version_command(self) -> List[str]\n  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]\n  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)\n  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)\n  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.\n\nYAML of tests/e2e/benchmark/contender/<contender>.yaml (kebab-case keys):\n  requires: [program, ...]\n  version: [program, argument, ...]\n  steps: {<step>: {<sample>: [{kind: command|agent, run: [program, argument, ...], interventions: <int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)\n  probes: {<check>: [[program, argument, ...], ...]}\n  additions: [T3.28, ...]  (harness-scaffold.yaml only)\ntests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.",
    "done_when": "`uv run pytest tests/e2e/benchmark/catalog tests/core/config/app -n 2` passes, and so does `uv run pytest tests/convention -n 2`. `uv run ruff check tests/e2e/benchmark/catalog` passes.",
    "interface": "tests/e2e/benchmark/catalog/criterion.py\n- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str (\"higher\" or \"lower\"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)\n\ntests/e2e/benchmark/catalog/catalog.py\n- class HeadToHeadCatalog:\n  - SECTION: ClassVar[str] = \"head-to-head\"\n  - BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())\n  - def samples(self) -> List[str]\n  - def steps(self) -> List[str]\n  - def measures(self) -> List[str]\n  - def model_measures(self) -> List[str]\n  - def checks(self) -> List[str]\n  - def tracked(self) -> List[str]\n  - def minutes_per_intervention(self) -> float\n  - def criteria(self) -> List[Criterion]  (in file order)\n  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().\n\nSection head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):\n  samples: [new, existing]\n  steps: [install, set-up, specify, plan, build, review, merge]\n  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]\n  tracked: [community, maturity]\n  minutes-per-intervention: 2.0\n  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.\n\ntests/e2e/benchmark/contender/command.py\n- class PlannedCommand(NamedTuple): step: str; kind: str (\"command\": a program run as is, or \"agent\": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)\n\ntests/e2e/benchmark/contender/contender.py\n- class ContenderPlan:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds <contender>.yaml)\n  - CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\")\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"command\", \"agent\")\n  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads <folder>/<contender>.yaml with yaml.safe_load and encoding=\"utf-8\")\n  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None\n  - def requires(self) -> List[str]\n  - def available(self) -> bool  (every requires() program found by shutil.which)\n  - def version_command(self) -> List[str]\n  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]\n  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)\n  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)\n  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.\n\nYAML of tests/e2e/benchmark/contender/<contender>.yaml (kebab-case keys):\n  requires: [program, ...]\n  version: [program, argument, ...]\n  steps: {<step>: {<sample>: [{kind: command|agent, run: [program, argument, ...], interventions: <int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)\n  probes: {<check>: [[program, argument, ...], ...]}\n  additions: [T3.28, ...]  (harness-scaffold.yaml only)\ntests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The stand-in agent, the usage wrapper and the usage log",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "tests/e2e/benchmark/agent/stand_in_agent.py",
      "tests/e2e/benchmark/agent/wrapper.py",
      "tests/e2e/benchmark/agent/usage.py"
    ],
    "brief": "Write `StandInAgent`, `AgentWrapper` and `UsageLog` to the interface.\n- **The stand-in** answers like Claude Code's JSON output, so CI runs the harness part without a paid call.\n- **The wrapper** stands on the PATH as `claude`. It forwards to the real tool or to the stand-in, and logs the usage of every call, the same way for every contender.\n- **The log** sums the usage per step.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): criterion 7 and its Tests section.\n- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nThe sources of the two executables are `ClassVar[str]` constants. They are written to the given folder with the shebang `#!<sys.executable>` and mode 0o755, as `tests/extension/adapter/ai/claude/claude/test_headless.py` does. The wrapper may use the standard library only. It must not change the bytes of stdout or stderr, and must keep the exit code.\n\nOne class per file, nothing at module level but imports and classes, `encoding=\"utf-8\"`, `typing` generics, never `Any`, `object` or `|`. Do not touch the tests.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/agent/stand_in_agent.py\n- class StandInAgent:\n  - NAME: ClassVar[str] = \"claude\"\n  - INPUT_TOKENS: ClassVar[int] = 1200\n  - OUTPUT_TOKENS: ClassVar[int] = 300\n  - COST_USD: ClassVar[float] = 0.0105\n  - SOURCE: ClassVar[str]  (the Python source of the stand-in)\n  - def write(self, folder: Path) -> Path  (writes <folder>/claude with the shebang #!<sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {\"type\": \"result\", \"subtype\": \"success\", \"is_error\": false, \"result\": \"stand-in\", \"usage\": {\"input_tokens\": 1200, \"output_tokens\": 300}, \"total_cost_usd\": 0.0105} and exits 0)\n\ntests/e2e/benchmark/agent/wrapper.py\n- class AgentWrapper:\n  - NAME: ClassVar[str] = \"claude\"\n  - SOURCE: ClassVar[str]\n  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable <folder>/claude, with the shebang #!<sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding \"usage\", it appends to `log` one JSON line {\"input_tokens\": int, \"output_tokens\": int, \"cost_usd\": float}, the cost taken from \"total_cost_usd\" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)\n\ntests/e2e/benchmark/agent/usage.py\n- class UsageLog:\n  - def __init__(self, path: Path) -> None  (attribute path)\n  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)\n  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)\n  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.\n\ntests/e2e/benchmark/step/result.py\n- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)\n\ntests/e2e/benchmark/step/step.py\n- class StepRunner:\n  - TIMEOUT_S: ClassVar[int] = 3600\n  - TIMEOUT_EXIT: ClassVar[int] = 124\n  - MISSING_EXIT: ClassVar[int] = 127\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)\n  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)\n  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind \"agent\", the tokens and the cost are usage.since(the mark taken just before the run); for \"command\" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)\n\ntests/e2e/benchmark/probe/probe.py\n- class ProbeRunner:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None\n  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)\n\nUsed from another task (K10), as pinned there:\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int",
    "done_when": "`uv run pytest tests/e2e/benchmark/agent -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/agent/stand_in_agent.py\n- class StandInAgent:\n  - NAME: ClassVar[str] = \"claude\"\n  - INPUT_TOKENS: ClassVar[int] = 1200\n  - OUTPUT_TOKENS: ClassVar[int] = 300\n  - COST_USD: ClassVar[float] = 0.0105\n  - SOURCE: ClassVar[str]  (the Python source of the stand-in)\n  - def write(self, folder: Path) -> Path  (writes <folder>/claude with the shebang #!<sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {\"type\": \"result\", \"subtype\": \"success\", \"is_error\": false, \"result\": \"stand-in\", \"usage\": {\"input_tokens\": 1200, \"output_tokens\": 300}, \"total_cost_usd\": 0.0105} and exits 0)\n\ntests/e2e/benchmark/agent/wrapper.py\n- class AgentWrapper:\n  - NAME: ClassVar[str] = \"claude\"\n  - SOURCE: ClassVar[str]\n  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable <folder>/claude, with the shebang #!<sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding \"usage\", it appends to `log` one JSON line {\"input_tokens\": int, \"output_tokens\": int, \"cost_usd\": float}, the cost taken from \"total_cost_usd\" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)\n\ntests/e2e/benchmark/agent/usage.py\n- class UsageLog:\n  - def __init__(self, path: Path) -> None  (attribute path)\n  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)\n  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)\n  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.\n\ntests/e2e/benchmark/step/result.py\n- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)\n\ntests/e2e/benchmark/step/step.py\n- class StepRunner:\n  - TIMEOUT_S: ClassVar[int] = 3600\n  - TIMEOUT_EXIT: ClassVar[int] = 124\n  - MISSING_EXIT: ClassVar[int] = 127\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)\n  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)\n  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind \"agent\", the tokens and the cost are usage.since(the mark taken just before the run); for \"command\" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)\n\ntests/e2e/benchmark/probe/probe.py\n- class ProbeRunner:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None\n  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)\n\nUsed from another task (K10), as pinned there:\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The two sample projects: a new reading list and an existing ledger",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "tests/e2e/benchmark/sample/sample.py",
      "tests/e2e/benchmark/sample/new/brief.md",
      "tests/e2e/benchmark/sample/new/seeded.yaml",
      "tests/e2e/benchmark/sample/new/acceptance/test-reading.py.txt",
      "tests/e2e/benchmark/sample/existing/brief.md",
      "tests/e2e/benchmark/sample/existing/seeded.yaml",
      "tests/e2e/benchmark/sample/existing/acceptance/test-monthly.py.txt",
      "tests/e2e/benchmark/sample/existing/project/pyproject.toml.txt",
      "tests/e2e/benchmark/sample/existing/project/README.md.txt",
      "tests/e2e/benchmark/sample/existing/project/src/ledger/ledger.py.txt",
      "tests/e2e/benchmark/sample/existing/project/test/test-ledger.py.txt",
      "tests/e2e/benchmark/sample/existing/project/doc/requirements.md.txt"
    ],
    "brief": "Write `SampleProject` and the two sample projects every contender is taken through.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): \"the same two sample projects, one new and one existing\". The defects found after the merge and the ambiguities found are measured against them.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): contradictions, terminology drift and meaning across the corpus, which nobody wins.\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nThe specifications do not describe the samples. Keep them small, and record in `PROGRESS.md` what you chose.\n\n**The new sample.** `brief.md` is a one-page product brief for the package `reading`, with `ReadingList.add`, `mark_read` and `unread` as the interface states. It seeds one ambiguity of each kind, and its `seeded.yaml` lists them:\n- a vague word (\"quickly\");\n- a placeholder (\"TBD\");\n- a contradiction (\"at most 50 titles\" and, later, \"up to 100 titles\");\n- terminology drift (\"title\", \"book\" and \"entry\" for one thing);\n- a corpus-meaning clash (\"archived\" meaning \"read\" in one place and \"removed\" in another).\n\n**The existing sample.** A working `ledger` package, with its own passing tests, a `README.md`, and `doc/requirements.md`, which seeds its own contradiction, terminology drift and corpus-meaning items. Its `brief.md` asks for `Ledger.monthly_total(year, month)`.\n\n**The acceptance tests.** They are pytest files that test the briefs' behaviour and fail on the bare copies.\n\n**File names.** Every stored file ends in `.txt`, and no stored name holds an underscore (kebab-case-files): `test-ledger.py.txt` is copied as `test_ledger.py`. There is no `__init__.py`; the packages are namespace packages under `src/`. The convention tests read every file of `tests/`, which is why the samples' Python is stored as `.txt`.\n\n**The class.** One class in `sample.py`, nothing at module level but imports and classes. Run git with `subprocess` and a local identity, never the global one.\n\nDo not touch the tests.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/sample/sample.py\n- class SampleProject:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent)\n  - SUFFIX: ClassVar[str] = \".txt\"\n  - BRIEF: ClassVar[str] = \"BRIEF.md\"\n  - NAMES: ClassVar[Tuple[str, ...]] = (\"new\", \"existing\")\n  - def __init__(self, name: str, folder: Optional[Path] = None) -> None  (attribute name; folder defaults to FOLDER; raises ValueError for a name not in NAMES)\n  - def brief(self) -> str  (the text of <folder>/<name>/brief.md)\n  - def seeded(self) -> Path  (<folder>/<name>/seeded.yaml)\n  - def acceptance(self) -> Path  (<folder>/<name>/acceptance/)\n  - def stored_name(self, name: str) -> str  (the name a stored file takes once copied: the trailing \".txt\" is dropped, then, for a name ending in \".py\", every \"-\" becomes \"_\". So \"test-monthly.py.txt\" becomes \"test_monthly.py\" and \"README.md.txt\" becomes \"README.md\")\n  - def copy(self, target: Path) -> Path  (raises ValueError when target exists and is not empty. Copies every file of <folder>/<name>/project/ (the new sample has none) under its stored_name, at the same relative folder, and writes brief() to BRIEF.md at the root. Then runs `git init -b main`, sets the local user.name \"Head to head\" and user.email \"head-to-head@example.com\", commits every file once with the message \"Sample <name>\", and returns target)\n\nData (no stored file name holds an underscore: kebab-case-files):\n- sample/new/brief.md: the brief of a new product, the Python package `reading` (src/reading/reading.py) with class ReadingList: add(title: str) -> None, mark_read(title: str) -> None, unread() -> List[str]\n- sample/new/seeded.yaml and sample/new/acceptance/test-reading.py.txt\n- sample/existing/brief.md: the change asked of the existing ledger, monthly totals: Ledger.monthly_total(year: int, month: int) -> int\n- sample/existing/seeded.yaml and sample/existing/acceptance/test-monthly.py.txt\n- sample/existing/project/: pyproject.toml.txt, README.md.txt, src/ledger/ledger.py.txt (class Ledger: add(amount_cents: int, category: str, day: date) -> None, total() -> int), test/test-ledger.py.txt, doc/requirements.md.txt\n- seeded.yaml: a YAML list of {id: kebab-case and unique, kind: vague-word | placeholder | contradictions | terminology-drift | corpus-meaning, marker: a phrase that appears in the brief or the project's documents of that sample}\n- acceptance/*.py.txt: pytest tests that import the product (`from reading.reading import ReadingList`, `from ledger.ledger import Ledger`) and fail on the bare copy of the sample",
    "done_when": "`uv run pytest tests/e2e/benchmark/sample -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/sample/sample.py\n- class SampleProject:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent)\n  - SUFFIX: ClassVar[str] = \".txt\"\n  - BRIEF: ClassVar[str] = \"BRIEF.md\"\n  - NAMES: ClassVar[Tuple[str, ...]] = (\"new\", \"existing\")\n  - def __init__(self, name: str, folder: Optional[Path] = None) -> None  (attribute name; folder defaults to FOLDER; raises ValueError for a name not in NAMES)\n  - def brief(self) -> str  (the text of <folder>/<name>/brief.md)\n  - def seeded(self) -> Path  (<folder>/<name>/seeded.yaml)\n  - def acceptance(self) -> Path  (<folder>/<name>/acceptance/)\n  - def stored_name(self, name: str) -> str  (the name a stored file takes once copied: the trailing \".txt\" is dropped, then, for a name ending in \".py\", every \"-\" becomes \"_\". So \"test-monthly.py.txt\" becomes \"test_monthly.py\" and \"README.md.txt\" becomes \"README.md\")\n  - def copy(self, target: Path) -> Path  (raises ValueError when target exists and is not empty. Copies every file of <folder>/<name>/project/ (the new sample has none) under its stored_name, at the same relative folder, and writes brief() to BRIEF.md at the root. Then runs `git init -b main`, sets the local user.name \"Head to head\" and user.email \"head-to-head@example.com\", commits every file once with the message \"Sample <name>\", and returns target)\n\nData (no stored file name holds an underscore: kebab-case-files):\n- sample/new/brief.md: the brief of a new product, the Python package `reading` (src/reading/reading.py) with class ReadingList: add(title: str) -> None, mark_read(title: str) -> None, unread() -> List[str]\n- sample/new/seeded.yaml and sample/new/acceptance/test-reading.py.txt\n- sample/existing/brief.md: the change asked of the existing ledger, monthly totals: Ledger.monthly_total(year: int, month: int) -> int\n- sample/existing/seeded.yaml and sample/existing/acceptance/test-monthly.py.txt\n- sample/existing/project/: pyproject.toml.txt, README.md.txt, src/ledger/ledger.py.txt (class Ledger: add(amount_cents: int, category: str, day: date) -> None, total() -> int), test/test-ledger.py.txt, doc/requirements.md.txt\n- seeded.yaml: a YAML list of {id: kebab-case and unique, kind: vague-word | placeholder | contradictions | terminology-drift | corpus-meaning, marker: a phrase that appears in the brief or the project's documents of that sample}\n- acceptance/*.py.txt: pytest tests that import the product (`from reading.reading import ReadingList`, `from ledger.ledger import Ledger`) and fail on the bare copy of the sample",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "The engine installed from its built wheel",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "tests/e2e/benchmark/install/install.py"
    ],
    "brief": "Write `EngineInstall` to the interface. It builds the engine's wheel with `uv build` and installs it into a fresh environment, so the head-to-head runs the packaged engine rather than the source tree.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).\n- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24): \"installs the engine from the built package\".\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nFollow `tests/packaging/pypi/test_build.py` for the build command. Run each process with a timeout of `TIMEOUT_S`, `capture_output=True`, `text=True` and no check. Raise `RuntimeError` holding the output on a failure. Choose the console script for the platform. One class, nothing at module level but imports and classes. Do not touch the tests.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/install/install.py\n- class EngineInstall:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - PYTHON: ClassVar[str] = \"3.13\"\n  - def __init__(self, root: Path, work: Path) -> None  (root: the repository root, which holds pyproject.toml; work: a folder for the wheel and the environment, created when missing)\n  - def build(self) -> Path  (runs `uv build --wheel --out-dir <work>/dist` in root and returns the one hscaffold-*.whl; raises RuntimeError holding uv's output when uv fails or exactly one wheel is not found)\n  - def install(self, wheel: Path) -> Path  (runs `uv venv <work>/venv --python 3.13`, then `uv pip install --python <the venv's python> <wheel>`; returns the venv's console script, bin/hscaffold, or Scripts/hscaffold.exe on Windows; raises RuntimeError holding uv's output on a failure)\n  - def version(self, script: Path) -> str  (the last non-empty line of `<script> --version`, stripped; raises RuntimeError when it exits non-zero)",
    "done_when": "`uv run pytest tests/e2e/benchmark/install -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/install/install.py\n- class EngineInstall:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - PYTHON: ClassVar[str] = \"3.13\"\n  - def __init__(self, root: Path, work: Path) -> None  (root: the repository root, which holds pyproject.toml; work: a folder for the wheel and the environment, created when missing)\n  - def build(self) -> Path  (runs `uv build --wheel --out-dir <work>/dist` in root and returns the one hscaffold-*.whl; raises RuntimeError holding uv's output when uv fails or exactly one wheel is not found)\n  - def install(self, wheel: Path) -> Path  (runs `uv venv <work>/venv --python 3.13`, then `uv pip install --python <the venv's python> <wheel>`; returns the venv's console script, bin/hscaffold, or Scripts/hscaffold.exe on Windows; raises RuntimeError holding uv's output on a failure)\n  - def version(self, script: Path) -> str  (the last non-empty line of `<script> --version`, stripped; raises RuntimeError when it exits non-zero)",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The contender plans: BMAD, OpenSpec and Harness-Scaffold taken through the same steps",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K09"
    ],
    "files": [
      "tests/e2e/benchmark/contender/contender.py",
      "tests/e2e/benchmark/contender/command.py",
      "tests/e2e/benchmark/contender/bmad.yaml",
      "tests/e2e/benchmark/contender/openspec.yaml",
      "tests/e2e/benchmark/contender/harness-scaffold.yaml",
      "tests/e2e/benchmark/contender/harness.yaml",
      "tests/e2e/benchmark/contender/harness-existing.yaml"
    ],
    "brief": "Write `ContenderPlan`, `PlannedCommand` and the plan of each contender: what is run at each step of the catalogue, for each sample.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 1: the same steps for each contender, its version recorded.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24): the additions of P3 to P7.\n- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\n**`harness-scaffold.yaml`:**\n- Use only the `{engine}` script, never `uv run`.\n- install: `[{engine}, --version]`.\n- set-up: for new, `[{engine}, init, --config, {plan}/harness.yaml]` in `{project}`; for existing, `[{engine}, adopt]`.\n- specify: `[{engine}, spec, check]`, covering wording T3.33, glossary drift T3.34 and contradictions T3.36, plus the change delta of T3.37 where it applies.\n- plan, build and review: the `ticket` commands as `agent` kind, with the quick pack T5.18, review lenses T5.21 and plan questions T5.22.\n- merge: the ticket's finish.\n- Check every command and option against `uv run hscaffold <command> --help` before you write it.\n- Give `interventions` as the approvals the person makes at that step.\n- Write probes for the checks the engine can prove, for example drift-checked-files: change a managed file, then `{engine} doctor` must fail (a probe exits 0 only when the check holds).\n- `additions` lists T3.28, T3.31, T3.33, T3.34, T3.36, T3.37, T4.12, T5.18, T5.21, T5.22, T5.28 and T7.11.\n\n**`harness.yaml`:** a valid `harness.yaml` for the new sample. Use the generic or Python pack (T3.28), `claude-code` plus the common AGENTS.md layer (T3.31), `project-management: none`, and the tickets module on. Validate it with `HarnessConfigFile`.\n\n**`bmad.yaml` and `openspec.yaml`:**\n- `version` and the install step take `{version}`.\n- Their agent steps run `claude -p <prompt> --output-format json`, each prompt invoking that method's own agents or slash commands on `{brief}`.\n- These third-party commands are not stated by the specifications. Write them as the best-known current form, with one `#` comment line at the top of each file saying the maintainer confirms them before the full run.\n\nOne class per file, nothing at module level but imports and classes, `JsonValue` for raw YAML, `encoding=\"utf-8\"`. Do not touch the tests.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/catalog/criterion.py\n- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str (\"higher\" or \"lower\"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)\n\ntests/e2e/benchmark/catalog/catalog.py\n- class HeadToHeadCatalog:\n  - SECTION: ClassVar[str] = \"head-to-head\"\n  - BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())\n  - def samples(self) -> List[str]\n  - def steps(self) -> List[str]\n  - def measures(self) -> List[str]\n  - def model_measures(self) -> List[str]\n  - def checks(self) -> List[str]\n  - def tracked(self) -> List[str]\n  - def minutes_per_intervention(self) -> float\n  - def criteria(self) -> List[Criterion]  (in file order)\n  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().\n\nSection head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):\n  samples: [new, existing]\n  steps: [install, set-up, specify, plan, build, review, merge]\n  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]\n  tracked: [community, maturity]\n  minutes-per-intervention: 2.0\n  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.\n\ntests/e2e/benchmark/contender/command.py\n- class PlannedCommand(NamedTuple): step: str; kind: str (\"command\": a program run as is, or \"agent\": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)\n\ntests/e2e/benchmark/contender/contender.py\n- class ContenderPlan:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds <contender>.yaml)\n  - CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\")\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"command\", \"agent\")\n  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads <folder>/<contender>.yaml with yaml.safe_load and encoding=\"utf-8\")\n  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None\n  - def requires(self) -> List[str]\n  - def available(self) -> bool  (every requires() program found by shutil.which)\n  - def version_command(self) -> List[str]\n  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]\n  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)\n  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)\n  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.\n\nYAML of tests/e2e/benchmark/contender/<contender>.yaml (kebab-case keys):\n  requires: [program, ...]\n  version: [program, argument, ...]\n  steps: {<step>: {<sample>: [{kind: command|agent, run: [program, argument, ...], interventions: <int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)\n  probes: {<check>: [[program, argument, ...], ...]}\n  additions: [T3.28, ...]  (harness-scaffold.yaml only)\ntests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.",
    "done_when": "`uv run pytest tests/e2e/benchmark/contender tests/e2e/benchmark/catalog -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/catalog/criterion.py\n- class Criterion(NamedTuple): id: str (kebab-case, unique, equal to its measure); title: str; measure: str (a name of HeadToHeadCatalog.measures() or HeadToHeadCatalog.checks()); better: str (\"higher\" or \"lower\"); next_step: str (the next step written beside the criterion when it is a gap); nobody_wins: bool (True only for contradictions, terminology-drift and corpus-meaning)\n\ntests/e2e/benchmark/catalog/catalog.py\n- class HeadToHeadCatalog:\n  - SECTION: ClassVar[str] = \"head-to-head\"\n  - BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n  - def __init__(self, config: Optional[AppConfigFile] = None) -> None  (AppConfigFile of hscaffold.core.config.app.file; None reads the shipped src/hscaffold/conf/app.yaml with AppConfigFile())\n  - def samples(self) -> List[str]\n  - def steps(self) -> List[str]\n  - def measures(self) -> List[str]\n  - def model_measures(self) -> List[str]\n  - def checks(self) -> List[str]\n  - def tracked(self) -> List[str]\n  - def minutes_per_intervention(self) -> float\n  - def criteria(self) -> List[Criterion]  (in file order)\n  - Raises SEAppConfigSectionMissing (from hscaffold.core.config.app.exception) when the section or one of its keys is missing (AppConfigFile.section raises it). Raises ValueError naming the criterion id when a row's better is not in BETTER, its measure is in neither measures() nor checks(), an id repeats, or a row id is a tracked() item, and ValueError when a model measure is not in measures().\n\nSection head-to-head of src/hscaffold/conf/app.yaml (kebab-case keys, D38):\n  samples: [new, existing]\n  steps: [install, set-up, specify, plan, build, review, merge]\n  measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  model-measures: [tokens, cost-usd, time-s, person-minutes, defects-after-merge, ambiguities-found]\n  checks: [approval-gates, one-commit-per-ticket, file-ownership, start-rule, drift-checked-files, spec-ids, ai-tool-reach, tracker-reach, elicitation, change-format, wording-checks, contradictions, terminology-drift, corpus-meaning]\n  tracked: [community, maturity]\n  minutes-per-intervention: 2.0\n  criteria: a list of {id, title, measure, better, next-step, nobody-wins}: one row per check (better: higher) and one row per measure but cost-usd (tokens, time-s, person-minutes and defects-after-merge: lower; ambiguities-found: higher); id equals measure; nobody-wins true only for contradictions, terminology-drift and corpus-meaning.\n\ntests/e2e/benchmark/contender/command.py\n- class PlannedCommand(NamedTuple): step: str; kind: str (\"command\": a program run as is, or \"agent\": a call that reaches the AI tool, whose usage the usage log records); arguments: List[str] (the program then its arguments, placeholders left in: {version}, {project}, {engine}, {sample}, {brief}, {plan}); interventions: int (the person's answers or approvals this command stands for, >= 0)\n\ntests/e2e/benchmark/contender/contender.py\n- class ContenderPlan:\n  - FOLDER: ClassVar[Path]  (Path(__file__).resolve().parent, which holds <contender>.yaml)\n  - CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\")\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"command\", \"agent\")\n  - def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None  (attributes contender, version, folder (FOLDER when None); reads <folder>/<contender>.yaml with yaml.safe_load and encoding=\"utf-8\")\n  - def check(self, steps: Sequence[str], samples: Sequence[str]) -> None\n  - def requires(self) -> List[str]\n  - def available(self) -> bool  (every requires() program found by shutil.which)\n  - def version_command(self) -> List[str]\n  - def step_commands(self, step: str, sample: str) -> List[PlannedCommand]\n  - def probes(self) -> Dict[str, List[List[str]]]  (check name -> commands; a check that is absent scores 0.0)\n  - def additions(self) -> List[str]  (the roadmap tickets whose additions the plan uses; [] when the key is absent)\n  - Raises ValueError naming the file when it is missing or is not a mapping. check raises ValueError naming the contender, the sample and the step when a step of `steps` has no entry for a sample of `samples`, a step not in `steps` is present, a kind is not in KINDS, or interventions is negative. step_commands raises ValueError for an unknown step or sample.\n\nYAML of tests/e2e/benchmark/contender/<contender>.yaml (kebab-case keys):\n  requires: [program, ...]\n  version: [program, argument, ...]\n  steps: {<step>: {<sample>: [{kind: command|agent, run: [program, argument, ...], interventions: <int>}, ...]}}  (every step of the catalogue, for both samples; an empty list is allowed)\n  probes: {<check>: [[program, argument, ...], ...]}\n  additions: [T3.28, ...]  (harness-scaffold.yaml only)\ntests/e2e/benchmark/contender/harness.yaml: the harness.yaml that `{engine} init --config {plan}/harness.yaml` replays for the new sample.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "The step runner and the probes",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K10",
      "K11"
    ],
    "files": [
      "tests/e2e/benchmark/step/step.py",
      "tests/e2e/benchmark/step/result.py",
      "tests/e2e/benchmark/probe/probe.py"
    ],
    "brief": "Write `StepRunner`, `MeasuredStep` and `ProbeRunner` to the interface.\n- `StepRunner` runs one `PlannedCommand` of a contender in its sample project. It measures the time, and the tokens and cost from the usage log for agent commands.\n- `ProbeRunner` runs the commands that prove a check on the project.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 1, 2 and 7.\n- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nUse `subprocess.run` with `stdin=subprocess.DEVNULL`, `capture_output=True`, `text=True`, `check=False` and a timeout. Turn `subprocess.TimeoutExpired` into exit 124, keeping its partial output. Turn `FileNotFoundError` into exit 127. Replace placeholders with `str.format_map` over a mapping that raises `ValueError` naming a missing key.\n\nOne class per file, nothing at module level but imports and classes, `typing` generics, never `Any`, `object` or `|`. Catch specific exceptions only. Do not touch the tests.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/agent/stand_in_agent.py\n- class StandInAgent:\n  - NAME: ClassVar[str] = \"claude\"\n  - INPUT_TOKENS: ClassVar[int] = 1200\n  - OUTPUT_TOKENS: ClassVar[int] = 300\n  - COST_USD: ClassVar[float] = 0.0105\n  - SOURCE: ClassVar[str]  (the Python source of the stand-in)\n  - def write(self, folder: Path) -> Path  (writes <folder>/claude with the shebang #!<sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {\"type\": \"result\", \"subtype\": \"success\", \"is_error\": false, \"result\": \"stand-in\", \"usage\": {\"input_tokens\": 1200, \"output_tokens\": 300}, \"total_cost_usd\": 0.0105} and exits 0)\n\ntests/e2e/benchmark/agent/wrapper.py\n- class AgentWrapper:\n  - NAME: ClassVar[str] = \"claude\"\n  - SOURCE: ClassVar[str]\n  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable <folder>/claude, with the shebang #!<sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding \"usage\", it appends to `log` one JSON line {\"input_tokens\": int, \"output_tokens\": int, \"cost_usd\": float}, the cost taken from \"total_cost_usd\" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)\n\ntests/e2e/benchmark/agent/usage.py\n- class UsageLog:\n  - def __init__(self, path: Path) -> None  (attribute path)\n  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)\n  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)\n  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.\n\ntests/e2e/benchmark/step/result.py\n- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)\n\ntests/e2e/benchmark/step/step.py\n- class StepRunner:\n  - TIMEOUT_S: ClassVar[int] = 3600\n  - TIMEOUT_EXIT: ClassVar[int] = 124\n  - MISSING_EXIT: ClassVar[int] = 127\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)\n  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)\n  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind \"agent\", the tokens and the cost are usage.since(the mark taken just before the run); for \"command\" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)\n\ntests/e2e/benchmark/probe/probe.py\n- class ProbeRunner:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None\n  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)\n\nUsed from another task (K10), as pinned there:\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int",
    "done_when": "`uv run pytest tests/e2e/benchmark/step tests/e2e/benchmark/probe -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/agent/stand_in_agent.py\n- class StandInAgent:\n  - NAME: ClassVar[str] = \"claude\"\n  - INPUT_TOKENS: ClassVar[int] = 1200\n  - OUTPUT_TOKENS: ClassVar[int] = 300\n  - COST_USD: ClassVar[float] = 0.0105\n  - SOURCE: ClassVar[str]  (the Python source of the stand-in)\n  - def write(self, folder: Path) -> Path  (writes <folder>/claude with the shebang #!<sys.executable> and mode 0o755, and returns it. Run with any arguments, it reads stdin to the end, changes no file, prints one line {\"type\": \"result\", \"subtype\": \"success\", \"is_error\": false, \"result\": \"stand-in\", \"usage\": {\"input_tokens\": 1200, \"output_tokens\": 300}, \"total_cost_usd\": 0.0105} and exits 0)\n\ntests/e2e/benchmark/agent/wrapper.py\n- class AgentWrapper:\n  - NAME: ClassVar[str] = \"claude\"\n  - SOURCE: ClassVar[str]\n  - def write(self, folder: Path, target: Path, log: Path) -> Path  (writes the executable <folder>/claude, with the shebang #!<sys.executable> and mode 0o755, and returns it. The wrapper runs `target` with its own arguments and stdin, writes the target's stdout and stderr through unchanged, and exits with the target's exit code. For each line of the target's stdout that is a JSON object holding \"usage\", it appends to `log` one JSON line {\"input_tokens\": int, \"output_tokens\": int, \"cost_usd\": float}, the cost taken from \"total_cost_usd\" and 0.0 when that is absent. Raises ValueError when folder is the target's own folder)\n\ntests/e2e/benchmark/agent/usage.py\n- class UsageLog:\n  - def __init__(self, path: Path) -> None  (attribute path)\n  - def mark(self) -> int  (the number of lines in the log now, 0 when the file is missing)\n  - def since(self, mark: int) -> Tuple[int, int, float]  (input tokens, output tokens and cost in USD, summed over the lines after `mark`)\n  - Raises ValueError naming the line number for a line that is not a JSON object with the three keys.\n\ntests/e2e/benchmark/step/result.py\n- class MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str (stdout then stderr)\n\ntests/e2e/benchmark/step/step.py\n- class StepRunner:\n  - TIMEOUT_S: ClassVar[int] = 3600\n  - TIMEOUT_EXIT: ClassVar[int] = 124\n  - MISSING_EXIT: ClassVar[int] = 127\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None) -> None  (timeout_s None means TIMEOUT_S)\n  - def arguments(self, command: PlannedCommand) -> List[str]  (each {name} in each argument is replaced by values[name]; raises ValueError naming the placeholder when values lacks it)\n  - def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep  (runs arguments(command) in `project` with `environment`, stdin closed, text output and no check. time_s is measured with time.monotonic. For kind \"agent\", the tokens and the cost are usage.since(the mark taken just before the run); for \"command\" they are zero. interventions is copied from the command. A timeout gives TIMEOUT_EXIT and the output so far; a program that is not found gives MISSING_EXIT and the error's text as output)\n\ntests/e2e/benchmark/probe/probe.py\n- class ProbeRunner:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None\n  - def value(self, commands: Sequence[Sequence[str]], project: Path) -> float  (placeholders are replaced as StepRunner.arguments does. The commands run in order in `project`, stdin closed. The value is 0.0 as soon as one exits non-zero, times out or is not found. Otherwise it is the float of the last non-empty stdout line of the last command when that line parses as a number, else 1.0. An empty list gives 0.0)\n\nUsed from another task (K10), as pinned there:\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The measures: the person's minutes, the defects after the merge and the ambiguities found",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K14"
    ],
    "files": [
      "tests/e2e/benchmark/measure/measure.py",
      "tests/e2e/benchmark/measure/minute.py",
      "tests/e2e/benchmark/measure/defect/defect.py",
      "tests/e2e/benchmark/measure/ambiguity/ambiguity.py"
    ],
    "brief": "Write `ContenderMeasures`, `PersonMinutes`, `DefectCount` and `AmbiguityCount` to the interface.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 2: tokens, time, the person's minutes, defects found after the merge and ambiguities found, for each contender.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nThe specifications do not say how these are measured. These are the proposals of the plan:\n- **The person's minutes** are the interventions of the steps times the catalogue's rate, unless the maintainer records the minutes measured in a real run.\n- **The defects after the merge** are the failures and errors of the sample's hidden acceptance tests, run on the project after the merge step. Read the JUnit XML with `xml.etree.ElementTree`, summing `failures` and `errors` of every `testsuite`.\n- **The ambiguities found** are the seeded items whose marker appears in the contender's step outputs.\n\nRun pytest with `sys.executable`, stdin closed, a timeout and no check. One class per file, nothing at module level but imports and classes, `JsonValue` for raw YAML, `encoding=\"utf-8\"`, never `Any`, `object` or `|`. Do not touch the tests.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/measure/measure.py\n- class ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float] (every measure and check of the catalogue, by name); steps: List[MeasuredStep]\n\ntests/e2e/benchmark/measure/minute.py\n- class PersonMinutes:\n  - def __init__(self, minutes_per_intervention: float, recorded: Optional[Path] = None) -> None  (recorded: a YAML file {<contender>: {<sample>: <minutes>}} the maintainer writes during a real run)\n  - def minutes(self, contender: str, sample: str, interventions: int) -> float  (the recorded minutes when the file names the pair, else interventions * minutes_per_intervention)\n  - Raises ValueError for a negative minutes_per_intervention, for a negative recorded value, and for a recorded file that is not that mapping.\n\ntests/e2e/benchmark/measure/defect/defect.py\n- class DefectCount:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, acceptance: Path, environment: Optional[Dict[str, str]] = None) -> None\n  - def count(self, project: Path, work: Path) -> int  (copies every *.py.txt of `acceptance` into `work` under its stored name: \".txt\" dropped, then every \"-\" turned into \"_\". Runs `sys.executable -m pytest <work> -q -p no:cacheprovider --junitxml=<work>/report.xml` in `work`, with PYTHONPATH set to \"<project>/src\" + os.pathsep + \"<project>\" over `environment` (os.environ when None). Returns the failures plus the errors of the report. When no report is written, every acceptance test function (def test_) counts as a defect)\n\ntests/e2e/benchmark/measure/ambiguity/ambiguity.py\n- class AmbiguityCount:\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"vague-word\", \"placeholder\", \"contradictions\", \"terminology-drift\", \"corpus-meaning\")\n  - def __init__(self, seeded: Path) -> None  (reads a YAML list of {id, kind, marker}; raises ValueError for an unknown kind, a repeated id or an empty marker)\n  - def found(self, text: str) -> List[str]  (the sorted ids of the seeded items whose marker appears in text, case-insensitively)\n  - def by_kind(self, text: str) -> Dict[str, int]  (every kind of KINDS mapped to the number found, 0 included)\n\nUsed from another task (K14), as pinned there:\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "done_when": "`uv run pytest tests/e2e/benchmark/measure -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/measure/measure.py\n- class ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float] (every measure and check of the catalogue, by name); steps: List[MeasuredStep]\n\ntests/e2e/benchmark/measure/minute.py\n- class PersonMinutes:\n  - def __init__(self, minutes_per_intervention: float, recorded: Optional[Path] = None) -> None  (recorded: a YAML file {<contender>: {<sample>: <minutes>}} the maintainer writes during a real run)\n  - def minutes(self, contender: str, sample: str, interventions: int) -> float  (the recorded minutes when the file names the pair, else interventions * minutes_per_intervention)\n  - Raises ValueError for a negative minutes_per_intervention, for a negative recorded value, and for a recorded file that is not that mapping.\n\ntests/e2e/benchmark/measure/defect/defect.py\n- class DefectCount:\n  - TIMEOUT_S: ClassVar[int] = 600\n  - def __init__(self, acceptance: Path, environment: Optional[Dict[str, str]] = None) -> None\n  - def count(self, project: Path, work: Path) -> int  (copies every *.py.txt of `acceptance` into `work` under its stored name: \".txt\" dropped, then every \"-\" turned into \"_\". Runs `sys.executable -m pytest <work> -q -p no:cacheprovider --junitxml=<work>/report.xml` in `work`, with PYTHONPATH set to \"<project>/src\" + os.pathsep + \"<project>\" over `environment` (os.environ when None). Returns the failures plus the errors of the report. When no report is written, every acceptance test function (def test_) counts as a defect)\n\ntests/e2e/benchmark/measure/ambiguity/ambiguity.py\n- class AmbiguityCount:\n  - KINDS: ClassVar[Tuple[str, ...]] = (\"vague-word\", \"placeholder\", \"contradictions\", \"terminology-drift\", \"corpus-meaning\")\n  - def __init__(self, seeded: Path) -> None  (reads a YAML list of {id, kind, marker}; raises ValueError for an unknown kind, a repeated id or an empty marker)\n  - def found(self, text: str) -> List[str]  (the sorted ids of the seeded items whose marker appears in text, case-insensitively)\n  - def by_kind(self, text: str) -> Dict[str, int]  (every kind of KINDS mapped to the number found, 0 included)\n\nUsed from another task (K14), as pinned there:\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "The spread of the measures across repeated runs",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K15"
    ],
    "files": [
      "tests/e2e/benchmark/spread/spread.py",
      "tests/e2e/benchmark/spread/summary.py"
    ],
    "brief": "Write `MeasureSpread` and `RunSummary` to the interface.\n- Measures that depend on a model are reported with their median, low, high and run count.\n- The other values must be equal between runs; `unstable` names any that are not.\n- `merged` gives the one set of measures that is scored.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 5.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nThe specifications set no tolerance for how a spread turns into a score. The plan scores the median and reports the spread beside it.\n\nUse `statistics.median`, `min` and `max`. One class per file, nothing at module level but imports and classes, never `Any`, `object` or `|`. `tests/e2e/benchmark/score/test_score.py` belongs to K17: do not touch it or any other test.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/spread/spread.py\n- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n\ntests/e2e/benchmark/spread/summary.py\n- class RunSummary:\n  - def __init__(self, model_measures: Sequence[str]) -> None\n  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)\n  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)\n  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. \"<contender>/<sample>/<name>\" for each value that is not a model measure and differs between runs, and \"<contender>/<sample>/version\" when the version differs)\n  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.\n\ntests/e2e/benchmark/score/row.py\n- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)\n\ntests/e2e/benchmark/score/gap.py\n- class CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n\ntests/e2e/benchmark/score/matrix.py\n- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]\n\ntests/e2e/benchmark/score/score.py\n- class HeadToHeadScore:\n  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\") -> None\n  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n  - Rules:\n    - Rows follow the criteria's order.\n    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).\n    - better \"higher\" or \"lower\" orders the values.\n    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: \"not-measured\" if any contender is not measured, \"tie\" if the subject shares the best value, else \"loss\". Gaps follow the criteria's order.\n    - A tracked item is never a row, and `tracked` is copied into the matrix.\n    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.\n    - usage is summed from the steps.\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str (\"higher\" or \"lower\"); next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "done_when": "`uv run pytest tests/e2e/benchmark/spread -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/spread/spread.py\n- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n\ntests/e2e/benchmark/spread/summary.py\n- class RunSummary:\n  - def __init__(self, model_measures: Sequence[str]) -> None\n  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)\n  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)\n  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. \"<contender>/<sample>/<name>\" for each value that is not a model measure and differs between runs, and \"<contender>/<sample>/version\" when the version differs)\n  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.\n\ntests/e2e/benchmark/score/row.py\n- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)\n\ntests/e2e/benchmark/score/gap.py\n- class CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n\ntests/e2e/benchmark/score/matrix.py\n- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]\n\ntests/e2e/benchmark/score/score.py\n- class HeadToHeadScore:\n  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\") -> None\n  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n  - Rules:\n    - Rows follow the criteria's order.\n    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).\n    - better \"higher\" or \"lower\" orders the values.\n    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: \"not-measured\" if any contender is not measured, \"tie\" if the subject shares the best value, else \"loss\". Gaps follow the criteria's order.\n    - A tracked item is never a row, and `tracked` is copied into the matrix.\n    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.\n    - usage is summed from the steps.\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str (\"higher\" or \"lower\"); next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "The re-scored matrix: winners, ties and losses as gaps",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K15"
    ],
    "files": [
      "tests/e2e/benchmark/score/score.py",
      "tests/e2e/benchmark/score/row.py",
      "tests/e2e/benchmark/score/gap.py",
      "tests/e2e/benchmark/score/matrix.py"
    ],
    "brief": "Write `HeadToHeadScore`, `ScoredCriterion`, `CriterionGap` and `ScoreMatrix` to the interface. `HeadToHeadScore` re-scores each criterion of the catalogue on what was measured, and lists each criterion Harness-Scaffold does not strictly win as a gap with its next step.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criteria 3, 6 and 7.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): \"at least as well rated\", read by the ticket strictly, so a tie is a gap. Community and maturity are tracked, not scored.\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nThe class names avoid two classes of one folder differing only in their last word (one-class-per-entity). Keep them as pinned. One class per file, nothing at module level but imports and classes, never `Any`, `object` or `|`. Use `match`/`case` on `better`. `tests/e2e/benchmark/spread/` belongs to K16: do not touch it or any test.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/spread/spread.py\n- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n\ntests/e2e/benchmark/spread/summary.py\n- class RunSummary:\n  - def __init__(self, model_measures: Sequence[str]) -> None\n  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)\n  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)\n  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. \"<contender>/<sample>/<name>\" for each value that is not a model measure and differs between runs, and \"<contender>/<sample>/version\" when the version differs)\n  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.\n\ntests/e2e/benchmark/score/row.py\n- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)\n\ntests/e2e/benchmark/score/gap.py\n- class CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n\ntests/e2e/benchmark/score/matrix.py\n- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]\n\ntests/e2e/benchmark/score/score.py\n- class HeadToHeadScore:\n  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\") -> None\n  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n  - Rules:\n    - Rows follow the criteria's order.\n    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).\n    - better \"higher\" or \"lower\" orders the values.\n    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: \"not-measured\" if any contender is not measured, \"tie\" if the subject shares the best value, else \"loss\". Gaps follow the criteria's order.\n    - A tracked item is never a row, and `tracked` is copied into the matrix.\n    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.\n    - usage is summed from the steps.\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str (\"higher\" or \"lower\"); next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "done_when": "`uv run pytest tests/e2e/benchmark/score -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/spread/spread.py\n- class MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n\ntests/e2e/benchmark/spread/summary.py\n- class RunSummary:\n  - def __init__(self, model_measures: Sequence[str]) -> None\n  - def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]  (one per contender, sample and model measure present in values, sorted by (contender, sample, measure); the median by statistics.median)\n  - def merged(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[ContenderMeasures]  (one per contender and sample, in the first run's order: each model measure replaced by its median; the other values, the version and the steps are the first run's)\n  - def unstable(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[str]  (sorted. \"<contender>/<sample>/<name>\" for each value that is not a model measure and differs between runs, and \"<contender>/<sample>/version\" when the version differs)\n  - Raises ValueError when runs is empty or two runs do not hold the same (contender, sample) pairs.\n\ntests/e2e/benchmark/score/row.py\n- class ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]] (contender -> value summed over its samples, None when not measured); ranks: Dict[str, int] (measured contenders only, 1 the best, dense, ties sharing a rank); winner: Optional[str] (the one strictly best contender; None on a tie for best or when any contender is not measured)\n\ntests/e2e/benchmark/score/gap.py\n- class CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n\ntests/e2e/benchmark/score/matrix.py\n- class ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]] (contender -> (input plus output tokens, cost in USD) over every step of every sample); tracked: List[str]\n\ntests/e2e/benchmark/score/score.py\n- class HeadToHeadScore:\n  - def __init__(self, criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\") -> None\n  - def score(self, measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n  - Rules:\n    - Rows follow the criteria's order.\n    - A contender of `contenders` with no ContenderMeasures, or one whose values lack the criterion's measure, is not measured (None).\n    - better \"higher\" or \"lower\" orders the values.\n    - When the subject is not the winner, a CriterionGap carries the criterion's next_step and a reason: \"not-measured\" if any contender is not measured, \"tie\" if the subject shares the best value, else \"loss\". Gaps follow the criteria's order.\n    - A tracked item is never a row, and `tracked` is copied into the matrix.\n    - versions come from ContenderMeasures.version (the first seen per contender), for measured contenders only.\n    - usage is summed from the steps.\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str (\"higher\" or \"lower\"); next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "The result page and the claim check",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K16",
      "K17"
    ],
    "files": [
      "tests/e2e/benchmark/page/page.py",
      "tests/e2e/benchmark/claim/claim.py"
    ],
    "brief": "Write `ResultPage` and `ClaimCheck` to the interface.\n- `ResultPage` renders the re-scored matrix as the Markdown result of `docs/head-to-head/`: the versions, the matrix, the gaps with their next steps, the spread, the stability, the tokens and cost, and community and maturity tracked but not scored.\n- `ClaimCheck` finds every line of the documentation that claims to beat BMAD or OpenSpec on a criterion the result does not show Harness-Scaffold winning.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): criteria 3, 4, 5, 6 and 7, and the Measure \"Claims in the documentation with no row in the result: 0\".\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): no claim before the head-to-head runs.\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nThe page holds no date, so a second run on the same versions renders the same text. It never uses the words `PATTERN` matches. Write it in plain British English with no em dash. Use `re` with `re.IGNORECASE` and `Path.rglob`, skipping the `SKIPPED` folders. One class per file, nothing at module level but imports and classes, `encoding=\"utf-8\"`, never `Any`, `object` or `|`. Do not touch the tests.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/page/page.py\n- class ResultPage:\n  - TITLE: ClassVar[str] = \"# The head-to-head against BMAD and OpenSpec: the result\"\n  - MODES: ClassVar[Tuple[str, ...]] = (\"stand-in\", \"full\")\n  - STAND_IN_LINE: ClassVar[str] = \"Stand-in agents: no contender's score holds until the full run.\"\n  - SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Run\", \"## Versions\", \"## Matrix\", \"## Gaps\", \"## Spread\", \"## Stability\", \"## Tokens and cost\", \"## Tracked, not scored\")\n  - def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str  (raises ValueError for a mode not in MODES. The text is TITLE, then the SECTIONS in that order:\n    - Run: the mode, and STAND_IN_LINE in \"stand-in\" mode.\n    - Versions: one table row per contender of matrix.versions.\n    - Matrix: one table row per ScoredCriterion, with the id, the title, one column per contender (the value with 2 decimals, or \"not measured\") and the winner or \"none\".\n    - Gaps: one table row per CriterionGap (criterion id, reason, next step), or the line \"None.\" when there is none.\n    - Spread: one table row per MeasureSpread (contender, sample, measure, median, low, high, runs).\n    - Stability: \"Stable.\" when unstable is empty, else one bullet per name.\n    - Tokens and cost: one table row per contender of matrix.usage (tokens, and the cost in USD with 4 decimals).\n    - Tracked, not scored: one bullet per tracked item, reading \"<item>: tracked beside the result, not scored\".\n    It holds no date or time, so the same input renders the same text, and none of the words ClaimCheck.PATTERN matches)\n  - def write(self, text: str, target: Path) -> Path  (UTF-8, newline \"\\n\", parent folders created; returns target)\n\ntests/e2e/benchmark/claim/claim.py\n- class ClaimCheck:\n  - PATTERN: ClassVar[str]  (a case-insensitive regular expression of a claim: one of beat, beats, outperform, outperforms, better than or wins against, on the same line as BMAD or OpenSpec)\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - EXCLUDED: ClassVar[Tuple[str, ...]] = (\"docs/specs/\", \"docs/tickets/\")\n  - SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\", \".graphify\", \"__pycache__\")\n  - def __init__(self, root: Path) -> None\n  - def pages(self) -> List[Path]  (every README.md under root and every *.md under root/docs, leaving out the SKIPPED folders and the paths that start with an EXCLUDED prefix; sorted, with no duplicate)\n  - def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]  (sorted \"<posix path relative to root>:<line number>\" for each line of pages() that holds a claim naming no criterion (by id or title, case-insensitively) whose ScoredCriterion.winner is SUBJECT in matrix; every claim when matrix is None)\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]\n- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]\n- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str; next_step: str\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int",
    "done_when": "`uv run pytest tests/e2e/benchmark/page tests/e2e/benchmark/claim -n 2` passes, and so does `uv run pytest tests/convention -n 2`.",
    "interface": "tests/e2e/benchmark/page/page.py\n- class ResultPage:\n  - TITLE: ClassVar[str] = \"# The head-to-head against BMAD and OpenSpec: the result\"\n  - MODES: ClassVar[Tuple[str, ...]] = (\"stand-in\", \"full\")\n  - STAND_IN_LINE: ClassVar[str] = \"Stand-in agents: no contender's score holds until the full run.\"\n  - SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Run\", \"## Versions\", \"## Matrix\", \"## Gaps\", \"## Spread\", \"## Stability\", \"## Tokens and cost\", \"## Tracked, not scored\")\n  - def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str  (raises ValueError for a mode not in MODES. The text is TITLE, then the SECTIONS in that order:\n    - Run: the mode, and STAND_IN_LINE in \"stand-in\" mode.\n    - Versions: one table row per contender of matrix.versions.\n    - Matrix: one table row per ScoredCriterion, with the id, the title, one column per contender (the value with 2 decimals, or \"not measured\") and the winner or \"none\".\n    - Gaps: one table row per CriterionGap (criterion id, reason, next step), or the line \"None.\" when there is none.\n    - Spread: one table row per MeasureSpread (contender, sample, measure, median, low, high, runs).\n    - Stability: \"Stable.\" when unstable is empty, else one bullet per name.\n    - Tokens and cost: one table row per contender of matrix.usage (tokens, and the cost in USD with 4 decimals).\n    - Tracked, not scored: one bullet per tracked item, reading \"<item>: tracked beside the result, not scored\".\n    It holds no date or time, so the same input renders the same text, and none of the words ClaimCheck.PATTERN matches)\n  - def write(self, text: str, target: Path) -> Path  (UTF-8, newline \"\\n\", parent folders created; returns target)\n\ntests/e2e/benchmark/claim/claim.py\n- class ClaimCheck:\n  - PATTERN: ClassVar[str]  (a case-insensitive regular expression of a claim: one of beat, beats, outperform, outperforms, better than or wins against, on the same line as BMAD or OpenSpec)\n  - SUBJECT: ClassVar[str] = \"harness-scaffold\"\n  - EXCLUDED: ClassVar[Tuple[str, ...]] = (\"docs/specs/\", \"docs/tickets/\")\n  - SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\", \".graphify\", \"__pycache__\")\n  - def __init__(self, root: Path) -> None\n  - def pages(self) -> List[Path]  (every README.md under root and every *.md under root/docs, leaving out the SKIPPED folders and the paths that start with an EXCLUDED prefix; sorted, with no duplicate)\n  - def claims(self, matrix: Optional[ScoreMatrix]) -> List[str]  (sorted \"<posix path relative to root>:<line number>\" for each line of pages() that holds a claim naming no criterion (by id or title, case-insensitively) whose ScoredCriterion.winner is SUBJECT in matrix; every claim when matrix is None)\n\nUsed from other tasks, as pinned there:\n- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]\n- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]\n- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str; next_step: str\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int",
    "wave": 7
  },
  {
    "id": "K19",
    "title": "The head-to-head run: every contender through the same steps on both samples",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "tests/e2e/benchmark/run/run.py"
    ],
    "brief": "Write `HeadToHead` to the interface: the script's orchestration. For each contender plan and each sample it:\n- copies the sample;\n- records the version actually run;\n- runs every step of the catalogue in order through `StepRunner`;\n- measures the tokens, cost, time, the person's minutes, the defects after the merge, the ambiguities found and every check.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), all its criteria and its Tests section.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): change nothing in `src/hscaffold/`.\n- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).\n- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nCompose only the classes pinned in the interface. Do not reimplement them, and do not edit their files: report a defect in one through `blocked_by` (TKT-19). A failing step never stops the run. One class, nothing at module level but imports and classes, never `Any`, `object` or `|`.\n\nIf `run/test_run.py` shows that the harness-scaffold plan's commands do not work with the installed wheel, report it in `blocked_by` against K10's `tests/e2e/benchmark/contender/harness-scaffold.yaml` rather than working around it.\n\nInterface (the tests and the code meet on it): tests/e2e/benchmark/run/run.py\n- class HeadToHead:\n  - def __init__(self, catalog: HeadToHeadCatalog, plans: Sequence[ContenderPlan], work: Path, environment: Dict[str, str], engine: Path, minutes: PersonMinutes, usage: UsageLog, samples: Optional[Sequence[SampleProject]] = None) -> None  (engine: the hscaffold script installed from the built wheel by EngineInstall; samples default to SampleProject(name) for each name of catalog.samples())\n  - def run(self) -> List[ContenderMeasures]  (one ContenderMeasures per plan and sample, plans in order, then samples in order)\n  - For each plan and each sample, it:\n    - calls plan.check(catalog.steps(), catalog.samples());\n    - copies the sample to <work>/<contender>/<sample>/project with SampleProject.copy;\n    - sets the placeholder values: version (plan.version), project, engine, sample (the sample's name), brief (<project>/BRIEF.md) and plan (plan.folder);\n    - records as version the last non-empty stdout line of plan.version_command() (placeholders replaced), or \"unknown\" when it fails;\n    - runs each step of catalog.steps() in order, each PlannedCommand of plan.step_commands(step, sample) through StepRunner(environment, values, usage).run. A failed step does not stop the run.\n  - Its values are:\n    - tokens: the input plus output tokens, summed;\n    - cost-usd and time-s: summed;\n    - person-minutes: minutes.minutes(contender, sample, the sum of interventions);\n    - defects-after-merge: DefectCount(sample.acceptance(), environment).count(project, <work>/<contender>/<sample>/acceptance);\n    - ambiguities-found: len(AmbiguityCount(sample.seeded()).found(every step's output joined by \"\\n\"));\n    - each check of catalog.checks(): ProbeRunner(environment, values).value(commands, project) when plan.probes() names it; else AmbiguityCount.by_kind of the joined outputs when the check is one of contradictions, terminology-drift and corpus-meaning; else 0.0.\n\nThe classes it and its tests use, pinned by their own tasks:\n- tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog(config: Optional[AppConfigFile] = None): samples() -> List[str]; steps() -> List[str]; measures() -> List[str]; model_measures() -> List[str]; checks() -> List[str]; tracked() -> List[str]; minutes_per_intervention() -> float; criteria() -> List[Criterion]\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.contender.contender.ContenderPlan(contender: str, version: str, folder: Optional[Path] = None): CONTENDERS = (\"bmad\", \"openspec\", \"harness-scaffold\"); SUBJECT = \"harness-scaffold\"; attributes contender, version, folder; check(steps: Sequence[str], samples: Sequence[str]) -> None; requires() -> List[str]; available() -> bool; version_command() -> List[str]; step_commands(step: str, sample: str) -> List[PlannedCommand]; probes() -> Dict[str, List[List[str]]]; additions() -> List[str]\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int\n- tests.e2e.benchmark.agent.stand_in_agent.StandInAgent(): write(folder: Path) -> Path (prints usage input_tokens 1200, output_tokens 300, total_cost_usd 0.0105)\n- tests.e2e.benchmark.agent.wrapper.AgentWrapper(): write(folder: Path, target: Path, log: Path) -> Path\n- tests.e2e.benchmark.agent.usage.UsageLog(path: Path): mark() -> int; since(mark: int) -> Tuple[int, int, float]\n- tests.e2e.benchmark.step.step.StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None): arguments(command: PlannedCommand) -> List[str]; run(contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str\n- tests.e2e.benchmark.probe.probe.ProbeRunner(environment: Dict[str, str], values: Dict[str, str]): value(commands: Sequence[Sequence[str]], project: Path) -> float\n- tests.e2e.benchmark.sample.sample.SampleProject(name: str, folder: Optional[Path] = None): NAMES = (\"new\", \"existing\"); attribute name; brief() -> str; seeded() -> Path; acceptance() -> Path; stored_name(name: str) -> str; copy(target: Path) -> Path\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.measure.minute.PersonMinutes(minutes_per_intervention: float, recorded: Optional[Path] = None): minutes(contender: str, sample: str, interventions: int) -> float\n- tests.e2e.benchmark.measure.defect.defect.DefectCount(acceptance: Path, environment: Optional[Dict[str, str]] = None): count(project: Path, work: Path) -> int\n- tests.e2e.benchmark.measure.ambiguity.ambiguity.AmbiguityCount(seeded: Path): KINDS; found(text: str) -> List[str]; by_kind(text: str) -> Dict[str, int]\n- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n- tests.e2e.benchmark.spread.summary.RunSummary(model_measures: Sequence[str]): spreads(runs) -> List[MeasureSpread]; merged(runs) -> List[ContenderMeasures]; unstable(runs) -> List[str]  (runs: Sequence[Sequence[ContenderMeasures]])\n- tests.e2e.benchmark.score.score.HeadToHeadScore(criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\"): score(measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]\n- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]\n- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n- tests.e2e.benchmark.page.page.ResultPage(): MODES = (\"stand-in\", \"full\"); render(matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str; write(text: str, target: Path) -> Path\n- tests.e2e.benchmark.claim.claim.ClaimCheck(root: Path): pages() -> List[Path]; claims(matrix: Optional[ScoreMatrix]) -> List[str]\n- tests.e2e.benchmark.install.install.EngineInstall(root: Path, work: Path): build() -> Path; install(wheel: Path) -> Path; version(script: Path) -> str",
    "done_when": "`uv run pytest tests/e2e/benchmark -n 2` passes, with `test_full.py` skipped. `uv run pytest tests/convention -n 2` passes, and `git diff --stat -- src/hscaffold` shows only `src/hscaffold/conf/app.yaml`.",
    "interface": "tests/e2e/benchmark/run/run.py\n- class HeadToHead:\n  - def __init__(self, catalog: HeadToHeadCatalog, plans: Sequence[ContenderPlan], work: Path, environment: Dict[str, str], engine: Path, minutes: PersonMinutes, usage: UsageLog, samples: Optional[Sequence[SampleProject]] = None) -> None  (engine: the hscaffold script installed from the built wheel by EngineInstall; samples default to SampleProject(name) for each name of catalog.samples())\n  - def run(self) -> List[ContenderMeasures]  (one ContenderMeasures per plan and sample, plans in order, then samples in order)\n  - For each plan and each sample, it:\n    - calls plan.check(catalog.steps(), catalog.samples());\n    - copies the sample to <work>/<contender>/<sample>/project with SampleProject.copy;\n    - sets the placeholder values: version (plan.version), project, engine, sample (the sample's name), brief (<project>/BRIEF.md) and plan (plan.folder);\n    - records as version the last non-empty stdout line of plan.version_command() (placeholders replaced), or \"unknown\" when it fails;\n    - runs each step of catalog.steps() in order, each PlannedCommand of plan.step_commands(step, sample) through StepRunner(environment, values, usage).run. A failed step does not stop the run.\n  - Its values are:\n    - tokens: the input plus output tokens, summed;\n    - cost-usd and time-s: summed;\n    - person-minutes: minutes.minutes(contender, sample, the sum of interventions);\n    - defects-after-merge: DefectCount(sample.acceptance(), environment).count(project, <work>/<contender>/<sample>/acceptance);\n    - ambiguities-found: len(AmbiguityCount(sample.seeded()).found(every step's output joined by \"\\n\"));\n    - each check of catalog.checks(): ProbeRunner(environment, values).value(commands, project) when plan.probes() names it; else AmbiguityCount.by_kind of the joined outputs when the check is one of contradictions, terminology-drift and corpus-meaning; else 0.0.\n\nThe classes it and its tests use, pinned by their own tasks:\n- tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog(config: Optional[AppConfigFile] = None): samples() -> List[str]; steps() -> List[str]; measures() -> List[str]; model_measures() -> List[str]; checks() -> List[str]; tracked() -> List[str]; minutes_per_intervention() -> float; criteria() -> List[Criterion]\n- tests.e2e.benchmark.catalog.criterion.Criterion(NamedTuple): id: str; title: str; measure: str; better: str; next_step: str; nobody_wins: bool\n- tests.e2e.benchmark.contender.contender.ContenderPlan(contender: str, version: str, folder: Optional[Path] = None): CONTENDERS = (\"bmad\", \"openspec\", \"harness-scaffold\"); SUBJECT = \"harness-scaffold\"; attributes contender, version, folder; check(steps: Sequence[str], samples: Sequence[str]) -> None; requires() -> List[str]; available() -> bool; version_command() -> List[str]; step_commands(step: str, sample: str) -> List[PlannedCommand]; probes() -> Dict[str, List[List[str]]]; additions() -> List[str]\n- tests.e2e.benchmark.contender.command.PlannedCommand(NamedTuple): step: str; kind: str (\"command\" or \"agent\"); arguments: List[str]; interventions: int\n- tests.e2e.benchmark.agent.stand_in_agent.StandInAgent(): write(folder: Path) -> Path (prints usage input_tokens 1200, output_tokens 300, total_cost_usd 0.0105)\n- tests.e2e.benchmark.agent.wrapper.AgentWrapper(): write(folder: Path, target: Path, log: Path) -> Path\n- tests.e2e.benchmark.agent.usage.UsageLog(path: Path): mark() -> int; since(mark: int) -> Tuple[int, int, float]\n- tests.e2e.benchmark.step.step.StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None): arguments(command: PlannedCommand) -> List[str]; run(contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep\n- tests.e2e.benchmark.step.result.MeasuredStep(NamedTuple): contender: str; sample: str; step: str; exit_code: int; time_s: float; input_tokens: int; output_tokens: int; cost_usd: float; interventions: int; output: str\n- tests.e2e.benchmark.probe.probe.ProbeRunner(environment: Dict[str, str], values: Dict[str, str]): value(commands: Sequence[Sequence[str]], project: Path) -> float\n- tests.e2e.benchmark.sample.sample.SampleProject(name: str, folder: Optional[Path] = None): NAMES = (\"new\", \"existing\"); attribute name; brief() -> str; seeded() -> Path; acceptance() -> Path; stored_name(name: str) -> str; copy(target: Path) -> Path\n- tests.e2e.benchmark.measure.measure.ContenderMeasures(NamedTuple): contender: str; sample: str; version: str; values: Dict[str, float]; steps: List[MeasuredStep]\n- tests.e2e.benchmark.measure.minute.PersonMinutes(minutes_per_intervention: float, recorded: Optional[Path] = None): minutes(contender: str, sample: str, interventions: int) -> float\n- tests.e2e.benchmark.measure.defect.defect.DefectCount(acceptance: Path, environment: Optional[Dict[str, str]] = None): count(project: Path, work: Path) -> int\n- tests.e2e.benchmark.measure.ambiguity.ambiguity.AmbiguityCount(seeded: Path): KINDS; found(text: str) -> List[str]; by_kind(text: str) -> Dict[str, int]\n- tests.e2e.benchmark.spread.spread.MeasureSpread(NamedTuple): contender: str; sample: str; measure: str; median: float; low: float; high: float; runs: int\n- tests.e2e.benchmark.spread.summary.RunSummary(model_measures: Sequence[str]): spreads(runs) -> List[MeasureSpread]; merged(runs) -> List[ContenderMeasures]; unstable(runs) -> List[str]  (runs: Sequence[Sequence[ContenderMeasures]])\n- tests.e2e.benchmark.score.score.HeadToHeadScore(criteria: Sequence[Criterion], contenders: Sequence[str], tracked: Sequence[str], subject: str = \"harness-scaffold\"): score(measures: Sequence[ContenderMeasures]) -> ScoreMatrix\n- tests.e2e.benchmark.score.matrix.ScoreMatrix(NamedTuple): rows: List[ScoredCriterion]; gaps: List[CriterionGap]; versions: Dict[str, str]; usage: Dict[str, Tuple[int, float]]; tracked: List[str]\n- tests.e2e.benchmark.score.row.ScoredCriterion(NamedTuple): criterion: Criterion; values: Dict[str, Optional[float]]; ranks: Dict[str, int]; winner: Optional[str]\n- tests.e2e.benchmark.score.gap.CriterionGap(NamedTuple): criterion_id: str; reason: str (\"not-measured\", \"tie\" or \"loss\"); next_step: str\n- tests.e2e.benchmark.page.page.ResultPage(): MODES = (\"stand-in\", \"full\"); render(matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str) -> str; write(text: str, target: Path) -> Path\n- tests.e2e.benchmark.claim.claim.ClaimCheck(root: Path): pages() -> List[Path]; claims(matrix: Optional[ScoreMatrix]) -> List[str]\n- tests.e2e.benchmark.install.install.EngineInstall(root: Path, work: Path): build() -> Path; install(wheel: Path) -> Path; version(script: Path) -> str",
    "wave": 8
  },
  {
    "id": "K20",
    "title": "The head-to-head's method and result pages in docs/head-to-head/",
    "agent": "doc-writer",
    "depends_on": [
      "K19"
    ],
    "files": [
      "docs/head-to-head/README.md",
      "docs/head-to-head/result.md",
      "mkdocs.yml"
    ],
    "brief": "Write the two pages of `docs/head-to-head/`, the exit test of 1.0.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): \"Proposed: `docs/head-to-head/`\", and criteria 4 and 6.\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).\n- T11 (docs/specs/03-technical/t11-documentation/README.md).\n- The roadmap row of T9.15 (docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).\n\n**`README.md`: the method.** Read the code of `tests/e2e/benchmark/` and the `head-to-head` section of `src/hscaffold/conf/app.yaml`, and describe:\n- the two samples, and what each seeds;\n- the steps every contender goes through;\n- how each measure is taken: tokens and cost through the usage wrapper, time, the person's minutes, defects after the merge from the hidden acceptance tests, and ambiguities found from the seeded markers;\n- the criteria and how each check is probed;\n- the scoring rules: the median of repeated runs is scored and the spread is reported, the subject wins only when it is strictly best, and a tie, a loss or a contender not measured is a gap with its next step;\n- community and maturity, tracked but not scored;\n- the engine installed from its built wheel;\n- the CI harness part with stand-in agents;\n- how the maintainer runs the paid full run: the variables `HSCAFFOLD_BENCHMARK_FULL`, `HSCAFFOLD_BENCHMARK_BMAD_VERSION`, `HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION`, `HSCAFFOLD_BENCHMARK_RUNS` and `HSCAFFOLD_BENCHMARK_MINUTES`, with `uv run pytest tests/e2e/benchmark/test_full.py`.\n\nAdd a Mermaid diagram of the flow.\n\n**`result.md`: the result as it stands.** The full run with the real tools has not been made, so:\n- follow the section shape `ResultPage` renders;\n- state that the run is pending;\n- leave every contender `not measured`;\n- list every criterion as a gap of reason `not-measured`, with the catalogue's next step;\n- write no score.\n\nNo line may claim that Harness-Scaffold beats, outperforms or is better than BMAD or OpenSpec (D46). Write plain British English with no em dash. Every link is a relative path that resolves.",
    "done_when": "Both pages exist. `uv run pytest tests/e2e/benchmark/claim -n 2` passes, including the check on the real repository, and every criterion id of the catalogue appears in `docs/head-to-head/result.md`.",
    "interface": "",
    "wave": 9
  },
  {
    "id": "K21",
    "title": "The READMEs of the benchmark, of tests/e2e and of conf/",
    "agent": "doc-writer",
    "depends_on": [
      "K19",
      "K09"
    ],
    "files": [
      "tests/e2e/benchmark/README.md",
      "tests/e2e/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Write and update the READMEs the ticket touches (TKT-29), in the shape of the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Draw no graph and touch no `.graphify/` folder.\n\nSpecifications:\n- REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n- T11 (docs/specs/03-technical/t11-documentation/README.md).\n\n**`tests/e2e/benchmark/README.md` (new)** describes:\n- what the head-to-head is;\n- each folder and class: `catalog`, `contender`, `agent`, `step`, `probe`, `sample`, `measure`, `spread`, `score`, `page`, `claim`, `install` and `run`;\n- the samples and why their files are stored as `.txt`;\n- the stand-in and the wrapper;\n- the CI run and the full run;\n- the business table of T9.15's acceptance criteria 1 to 10 against their tests;\n- the usage commands.\n\nIn place of the graph, write `> No code graph: drawn when the phase ends (TKT-29).`\n\n**`tests/e2e/README.md`:** add `benchmark/` to the Status note, the business logic, how it works, Structure, Usage and Testing.\n\n**`src/hscaffold/conf/README.md`:** add the `head-to-head` section to the list of sections. Give its keys. Say it is read by `tests/e2e/benchmark/catalog/catalog.py` and by no engine module, so the engine's behaviour is unchanged (D47). Note that the maintainer may add criteria rows.\n\nWrite plain British English, with no em dash and no claim of beating a contender.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing. `tests/e2e/benchmark/README.md` exists, and `tests/e2e/README.md` lists `benchmark/` under Structure and Usage. `uv run pytest tests/e2e/benchmark/claim -n 2` passes.",
    "interface": "",
    "wave": 9
  }
]
```

</details>
