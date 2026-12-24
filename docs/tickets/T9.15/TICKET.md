# 🎫 T9.15: The head-to-head against BMAD and OpenSpec

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.15](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24), no fixed dates (sprints are ordering groups): The scripts, the trust checks and the one pipeline, with the technical documentation, the marketplace plugin and the head-to-head
- **Epic:** [E9.3 Release](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the 1.0 release through the harness's own release flow

## 🔭 What it delivers

- A script, with its sample projects, in `tests/e2e/benchmark/` that takes the same two sample projects, one new and one existing, through BMAD, OpenSpec and Harness-Scaffold, as [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) states.
- A re-scoring, on what was measured (tokens, time, the person's minutes, defects found after the merge, ambiguities found), of every criterion that can be built, read from a criteria catalogue of the engine's `conf/`: the items [D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md) names (approval gates, one commit per ticket, file ownership, the start rule, managed and drift-checked files, specifications with IDs, the reach of AI tools) and the criteria nobody wins (contradictions, terminology drift, meaning across the whole corpus), as [D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md) decides.
- The result and its method in `docs/head-to-head/`, the exit test of 1.0, with community and maturity tracked and not scored, as [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) states.
- A run that installs the engine from the built package and uses the additions of P3 to P7, as the [roadmap row](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T11-06: The head-to-head against BMAD and OpenSpec](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): "a scripted head-to-head that takes the same two sample projects [...] re-scores the benchmark of 2026-12-03 on what is measured".
- [📜 D46: The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): "The re-scored matrix is the exit test of 1.0".
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): "It never changes today's behaviour".
- [📌 REQ-T06-18: Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): the record from which the tokens and the cost of the engine's runs are reported (REQ-T11-06 criterion 7).

## 🏗️ Technical pages it builds on

- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the technical capability that holds the head-to-head, "the exit test of 1.0".
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the place and the folder names of the code under `tests/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a test script and a result document, and no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0.

## ☑️ Acceptance criteria

1. **Given** the two sample projects and the scripts, **when** the head-to-head runs, **then** each contender is taken through the same steps, with its version recorded in the result. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
2. **Given** the run, **when** it ends, **then** it has measured tokens, time, the person's minutes, defects found after the merge and ambiguities found, for each contender. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), [D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md))
3. **Given** the criteria catalogue, **when** the result is written, **then** each criterion that can be built is re-scored on what was measured, and each one where Harness-Scaffold does not win is listed as a gap with its next step. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
4. **Given** the two samples, **when** the script runs twice on the same versions, **then** it gives the same scores, the measures that do not depend on a model are the same, and those that do are reported with their spread. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
5. **Given** community and maturity, **when** the result is written, **then** they are tracked beside it and not scored. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), [D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md))
6. **Given** the cost of the paid runs, **when** the head-to-head runs, **then** its tokens and cost are reported. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), [REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md))
7. **Given** the written result, **when** it is checked, **then** it stands in `docs/head-to-head/` with its method, and no page claims to beat a contender on a criterion the result does not show. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
8. **Given** CI, **when** the harness part of the head-to-head runs, **then** it runs with stand-in agents, and the full run with the real tools is left to the maintainer before 1.0. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
9. **Given** the built package of the engine, **when** the script runs, **then** it installs the engine from that package and uses the additions of P3 to P7. ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), [D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md))
10. **Given** the ticket is merged, **when** the existing tests run, **then** they pass as they are, nothing in the engine has changed and today's behaviour is unchanged. ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- Publishing the result with the 1.0 release, see [T9.12](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- Any change to the engine, including the closing of a gap the result lists, see [the ticket row](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The user manual and the documentation site, see [T9.08](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25) and [T9.10](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- Domains and programmes over several repositories, left after 1.0, see [D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).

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
