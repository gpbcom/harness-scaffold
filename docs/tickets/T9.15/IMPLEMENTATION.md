# 🎫 T9.15: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The script and its samples sit in `tests/e2e/benchmark/`, the result and its method in `docs/head-to-head/`, and the criteria come from a catalogue of the engine's `conf/` ([TICKET.md](TICKET.md), [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)).
- The same steps for every contender, each version recorded, and two runs on the same versions give the same scores, with model-dependent measures reported with their spread ([TICKET.md](TICKET.md), acceptance criteria 1 and 4).
- CI uses stand-in agents, and the paid run is the maintainer's ([TICKET.md](TICKET.md), acceptance criterion 8).
- The engine and its behaviour do not change ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Community and maturity are tracked and not scored ([D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)).
- One class per file, at most five Python files per folder, and no data hard-coded in Python ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When a criterion is won | Strictly best only | "At least as high as each other tool" | A tie counts as a gap |
| [📜 D2](#d2) | Where the criteria live | A section of `app.yaml`, read by a test-side class | A YAML file beside the benchmark | The engine's configuration carries data the engine does not read |
| [📜 D3](#d3) | How a check is scored | A probe command, else the outputs, else 0.0 | Ratings written by hand | Unprobed checks score 0 for everyone |
| [📜 D4](#d4) | How tokens and cost are read | A `claude` wrapper on the `PATH` | Each tool's own record | It assumes every contender runs on Claude Code |
| [📜 D5](#d5) | How repeated runs are scored | Median, with low, high and run count | One run | Paid runs are repeated, and no tolerance is set |
| [📜 D6](#d6) | How ambiguities are counted | Seeded markers found in the outputs | A person's judgement | A repeated brief counts as found |
| [📜 D7](#d7) | How the contenders are described | One YAML plan each | A Python class each | BMAD and OpenSpec commands are unconfirmed |
| [📜 D8](#d8) | Which engine is measured | A wheel built from the working tree | The source tree, or PyPI | A build and install per session |
| [📜 D9](#d9) | How Harness-Scaffold sets up the existing sample | Copied `harness.yaml` and `upgrade` | `adopt` | `adopt` is not exercised |
| [📜 D10](#d10) | What CI runs | Harness-Scaffold only, with a stand-in | All three contenders | BMAD and OpenSpec commands are never run in CI |
| [📜 D11](#d11) | The person's minutes | Interventions times 2.0, or recorded minutes | Recorded minutes only | The default is an estimate |
| [📜 D12](#d12) | Defects after the merge | Failures of hidden acceptance tests | A maintainer's count | Only what the tests cover is seen |
| [📜 D13](#d13) | How the samples are stored | `.txt` files copied into a repository | Real Python files under `tests/` | The files are not linted or run in place |
| [📜 D14](#d14) | The result before the full run | A pending page, left out of the site | No page until the run | A page with no score |
| [📜 D15](#d15) | How `conf/README.md` documents the section | A table row | A prose subsection only | A long row |
| [📜 D16](#d16) | The wording "every section is read by the engine" | Reworded | A footnote | Two sentences changed |
| [📜 D17](#d17) | The benchmark in the `tests/e2e` tree | Sub-folders listed | One line | A longer tree |

## <a id="d1"></a>📜 D1: When a criterion is won

**Chosen:** only a contender that is strictly best wins · **Where:** [`tests/e2e/benchmark/score/score.py:101-102`](../../../tests/e2e/benchmark/score/score.py#L101-L102) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Strictly best | It is the strictest of the three wordings, and no tie can be read as a win | A check that every contender passes is listed as a gap |
| At least as high as each other tool, the roadmap row's wording, or D46's "at least as well rated" | Both are written in the roadmap and the decision | [TICKET.md](TICKET.md) takes the strictest reading |

A contender not measured on any sample is not ranked, because a partial sum would win a criterion where lower is better ([`tests/e2e/benchmark/score/score.py:60-63`](../../../tests/e2e/benchmark/score/score.py#L60-L63)).

**Trade-off:** more gaps than a looser rule would list, for a result that cannot overstate.

**Revisit when:** the maintainer decides that a tie is enough for the 1.0 exit test.

## <a id="d2"></a>📜 D2: Where the criteria live

**Chosen:** a `head-to-head` section of `app.yaml`, read by a class under `tests/` · **Where:** [`src/hscaffold/conf/app.yaml:8059`](../../../src/hscaffold/conf/app.yaml#L8059), [`tests/e2e/benchmark/catalog/catalog.py:26-47`](../../../tests/e2e/benchmark/catalog/catalog.py#L26-L47) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Section of `app.yaml`, test-side reader | [TICKET.md](TICKET.md) asks for a catalogue of the engine's `conf/`, one section per catalogue ([AGENT.md](../../../AGENT.md)). No engine module changes | The shipped configuration holds data only the tests use, and the ticket had to wait for the holder of [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) |
| A YAML file beside the benchmark | All of the ticket's data in one folder | It is not the engine's `conf/`, which the ticket names |
| An engine model and module for the catalogue | Validated like the other catalogues | It adds engine code that nothing in the engine uses, against [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

**Trade-off:** validation is done by the test-side reader with `ValueError`, not by a Pydantic model and `SE` exceptions.

**Revisit when:** an engine command has to read the criteria.

## <a id="d3"></a>📜 D3: How a check is scored

**Chosen:** the value of a probe; without one, the seeded items named in the outputs for the three checks nobody wins, and 0.0 for the rest · **Where:** [`tests/e2e/benchmark/run/run.py:218-227`](../../../tests/e2e/benchmark/run/run.py#L218-L227) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Probes with a 0.0 default | A score rests on a command that ran on the project, as [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) asks for a re-scoring on what was measured | No plan has a probe for `approval-gates`, `file-ownership`, `start-rule`, `ai-tool-reach`, `tracker-reach` or `wording-checks`, so every contender scores 0.0 on them and none can win |
| Ratings written by hand for the checks without a probe | Every criterion would get a score | They are not measured |
| Unprobed checks reported as not measured | It tells "not probed" apart from "failed" | Not what the code does today; the gap reason would change from `tie` to `not-measured` |

The probes are in [`tests/e2e/benchmark/contender/harness-scaffold.yaml:244-309`](../../../tests/e2e/benchmark/contender/harness-scaffold.yaml#L244-L309), [`tests/e2e/benchmark/contender/bmad.yaml:205-224`](../../../tests/e2e/benchmark/contender/bmad.yaml#L205-L224) and [`tests/e2e/benchmark/contender/openspec.yaml:165-184`](../../../tests/e2e/benchmark/contender/openspec.yaml#L165-L184). They differ between contenders, so a check one contender has no probe for scores 0.0 for it whether or not it could do it.

**Trade-off:** an honest but incomplete matrix. The missing probes are gaps of the benchmark, not of the engine.

**Revisit when:** before the paid full run, since each missing probe decides a row.

## <a id="d4"></a>📜 D4: How tokens and cost are read

**Chosen:** a wrapper named `claude`, first on the `PATH`, that logs the usage of each JSON answer · **Where:** [`tests/e2e/benchmark/agent/wrapper.py:67-87`](../../../tests/e2e/benchmark/agent/wrapper.py#L67-L87) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One wrapper for all | Every contender is measured the same way, and the stand-in goes behind the same wrapper in CI | It assumes all three run on Claude Code, and only a line that is a JSON object with `usage` is counted |
| The engine's step records ([REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)) and each other tool's own report | It uses what the engine already records | Three different ways of counting could not be compared fairly |

**Trade-off:** a dependence on the shape of Claude Code's output.

**Revisit when:** a contender is run on another AI tool.

## <a id="d5"></a>📜 D5: How repeated runs are scored

**Chosen:** the median of the runs, two by default, with low, high and count · **Where:** [`tests/e2e/benchmark/spread/summary.py:119-126`](../../../tests/e2e/benchmark/spread/summary.py#L119-L126), [`tests/e2e/benchmark/test_full.py:58`](../../../tests/e2e/benchmark/test_full.py#L58) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Median with spread | Acceptance criterion 4 asks for the spread | With two runs the median is the mean of the two, and the specifications set no tolerance for turning a spread into a score |
| One run | Half the cost | No spread can be reported |

The catalogue lists all six measures as model measures ([`src/hscaffold/conf/app.yaml:8063`](../../../src/hscaffold/conf/app.yaml#L8063)), so only the checks and the versions are required to be equal between runs. The sentence of [`docs/head-to-head/README.md:96-97`](../../../docs/head-to-head/README.md#L96-L97) about measures that do not depend on a model should be read with that in mind.

**Trade-off:** the maintainer pays for each repeat.

**Revisit when:** the spread of a paid run is wide enough to change a winner.

## <a id="d6"></a>📜 D6: How ambiguities are counted

**Chosen:** a seeded marker counts when its text appears in any step output, whatever its case · **Where:** [`tests/e2e/benchmark/measure/ambiguity/ambiguity.py:72-82`](../../../tests/e2e/benchmark/measure/ambiguity/ambiguity.py#L72-L82) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Marker text in the outputs | It repeats exactly and runs in CI with no judge | The markers are quotations of the brief ([`tests/e2e/benchmark/sample/new/seeded.yaml`](../../../tests/e2e/benchmark/sample/new/seeded.yaml)), so an output that only repeats the brief counts as finding them |
| A person judges what was reported | It tells a finding from an echo | It costs the maintainer's time and does not repeat |

**Trade-off:** a repeatable proxy for "found".

**Revisit when:** before the paid full run, by reading the outputs behind the counts.

## <a id="d7"></a>📜 D7: How the contenders are described

**Chosen:** one YAML plan per contender, with placeholders · **Where:** [`tests/e2e/benchmark/contender/contender.py:37-51`](../../../tests/e2e/benchmark/contender/contender.py#L37-L51) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ YAML plans | No data in Python ([AGENT.md](../../../AGENT.md)), and the maintainer can correct a command without touching code | The commands of BMAD and OpenSpec are not stated by the specifications and are marked for confirmation ([`tests/e2e/benchmark/contender/bmad.yaml:1`](../../../tests/e2e/benchmark/contender/bmad.yaml#L1), [`tests/e2e/benchmark/contender/openspec.yaml:1`](../../../tests/e2e/benchmark/contender/openspec.yaml#L1)) |
| A Python class per contender | Type checked | Commands would be hard-coded |

**Trade-off:** the files repeat each command for both samples.

**Revisit when:** a contender needs logic that a list of commands cannot express.

## <a id="d8"></a>📜 D8: Which engine is measured

**Chosen:** the wheel that `uv build` makes from the working tree, in an environment of its own · **Where:** [`tests/e2e/benchmark/install/install.py:68-104`](../../../tests/e2e/benchmark/install/install.py#L68-L104) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Built wheel | Acceptance criterion 9 asks for the built package, and the engine is measured as a user installs it | Each CI session builds and installs |
| `uv run hscaffold` from the source tree | Fast | It is not the package |
| The release on PyPI | What users get | It would not measure the change under review |

The briefs of K07 and K13 in [`docs/tickets/T9.15/PLAN.md`](PLAN.md) say the wheel is `hscaffold-*.whl` and that `version()` equals the bare project version. The code looks for `harness_scaffold-*.whl` ([`tests/e2e/benchmark/install/install.py:80`](../../../tests/e2e/benchmark/install/install.py#L80)), and the version is the last line `--version` prints.

**Trade-off:** time in CI for a true measure of the package.

**Revisit when:** 1.0 is published and the run should compare released versions only.

## <a id="d9"></a>📜 D9: How Harness-Scaffold sets up the existing sample

**Chosen:** copy a `harness.yaml` in and apply it with `upgrade --yes` · **Where:** [`tests/e2e/benchmark/contender/harness-scaffold.yaml:51-64`](../../../tests/e2e/benchmark/contender/harness-scaffold.yaml#L51-L64) · **Source:** K10, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ `upgrade` on a copied file | It runs without questions. The file's comment says `adopt` stops on a project without a `harness.yaml` | The run does not use `adopt`, the command meant for an existing project |
| `adopt`, as the plan's brief proposed | The intended path | It stops, and closing that gap would change the engine, which is out of scope |

For the new sample, `init --config` refuses `agents-md`, so the common AGENTS.md layer (T3.31) is left out ([`tests/e2e/benchmark/contender/harness.yaml:1-2`](../../../tests/e2e/benchmark/contender/harness.yaml#L1-L2)), although `additions` still lists T3.31 ([`tests/e2e/benchmark/contender/harness-scaffold.yaml:310-322`](../../../tests/e2e/benchmark/contender/harness-scaffold.yaml#L310-L322)).

**Trade-off:** the existing-project path of the engine is only partly tested by the head-to-head.

**Revisit when:** the engine's `adopt` or `init --config` accepts these cases.

## <a id="d10"></a>📜 D10: What CI runs

**Chosen:** a pytest test that runs Harness-Scaffold twice with the stand-in, and a second test for the full run, skipped unless set · **Where:** [`tests/e2e/benchmark/run/test_run.py:60-96`](../../../tests/e2e/benchmark/run/test_run.py#L60-L96), [`tests/e2e/benchmark/test_full.py:24-37`](../../../tests/e2e/benchmark/test_full.py#L24-L37) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Engine only in CI | No paid call and no contender to install; the other two show as not measured | The BMAD and OpenSpec commands are never run before the maintainer's run |
| All three with the stand-in | It would exercise their plans | It needs their npm packages in CI, and their commands are unconfirmed |

**Trade-off:** errors in the BMAD and OpenSpec plans show first in a paid run.

**Revisit when:** the maintainer has confirmed their commands.

## <a id="d11"></a>📜 D11: The person's minutes

**Chosen:** the interventions of the steps times 2.0 minutes, replaced by recorded minutes where given · **Where:** [`tests/e2e/benchmark/measure/minute.py:85-97`](../../../tests/e2e/benchmark/measure/minute.py#L85-L97), [`src/hscaffold/conf/app.yaml:8071`](../../../src/hscaffold/conf/app.yaml#L8071) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Estimate with override | CI can compute it, and the maintainer can correct it | The interventions are declared in each plan, and the source of the 2.0 rate is not known (open point) |
| Recorded minutes only | Measured | CI and any run without a record would have no value |

**Trade-off:** by default the measure reflects how the plans were written.

**Revisit when:** the maintainer records minutes in a full run.

## <a id="d12"></a>📜 D12: Defects found after the merge

**Chosen:** the failures and errors of each sample's hidden acceptance tests · **Where:** [`tests/e2e/benchmark/measure/defect/defect.py:111-126`](../../../tests/e2e/benchmark/measure/defect/defect.py#L111-L126) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Hidden tests | The same tests for every contender; when no report is written, every test counts as failed | Only the defects the tests cover are seen |
| A maintainer's count after review | It can see defects no test covers | It does not repeat and cannot run in CI |

**Trade-off:** a narrow measure that is equal for all.

**Revisit when:** the samples grow or the tests miss a defect seen by hand.

## <a id="d13"></a>📜 D13: How the samples are stored

**Chosen:** `.txt` files with no underscore, copied under their real names into a Git repository of one commit · **Where:** [`tests/e2e/benchmark/sample/sample.py:51-83`](../../../tests/e2e/benchmark/sample/sample.py#L51-L83) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Stored as text | The convention tests and the test collection leave them alone, with no exemption added | They are not linted or run where they are stored |
| Real Python files under `tests/` | Editors and linters read them | The scanners read every file of `tests/`, so they would need exemptions |

**Trade-off:** editing a sample means editing text files.

**Revisit when:** the samples become too large to maintain this way.

## <a id="d14"></a>📜 D14: The result before the full run

**Chosen:** a pending `result.md` with every contender not measured, and `docs/head-to-head/` left out of the built site · **Where:** [`docs/head-to-head/result.md:3-7`](../../../docs/head-to-head/result.md#L3-L7), [`mkdocs.yml:35`](../../../mkdocs.yml#L35) · **Source:** plan and K20, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Pending page, not published | The place and shape of the result exist, with no claim; publishing belongs to T9.12 | The page's Stability section reads "Stable." although no run was made, and T9.12 must remove the exclusion |
| No result page until the full run | Nothing to read wrongly | The method would point at a missing page |

**Trade-off:** a page with no score until the maintainer's run.

**Revisit when:** T9.12 publishes the result with 1.0.

## <a id="d15"></a>📜 D15: How `conf/README.md` documents the section

**Chosen:** a row of the section table, with the keys and a link to the test-side reader · **Where:** [`src/hscaffold/conf/README.md:119`](../../../src/hscaffold/conf/README.md#L119) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ A table row | The table keeps one row per catalogue, the page's existing shape, and the reader is marked as not an engine module (D47) | A long row |
| A separate prose subsection only | Room to explain | The table would no longer list every section |
| Describe the section in the Overview only | Shortest | Its keys would not be documented in the table |

A short paragraph after the table also says the engine's behaviour does not change with the section ([`src/hscaffold/conf/README.md:126`](../../../src/hscaffold/conf/README.md#L126)).

**Trade-off:** a row longer than its neighbours.

**Revisit when:** a second section is read only by tests.

## <a id="d16"></a>📜 D16: The wording that the engine reads every section

**Chosen:** reword the Overview sentence and the tree comment · **Where:** [`src/hscaffold/conf/README.md:37-39`](../../../src/hscaffold/conf/README.md#L37-L39), [`src/hscaffold/conf/README.md:439`](../../../src/hscaffold/conf/README.md#L439) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword | The sentences are true as they stand; the Overview says the engine reads most sections | Two places change |
| Keep the wording and add a footnote | Smaller edit | The main sentence would stay wrong |

**Trade-off:** two changed sentences instead of a caveat elsewhere.

**Revisit when:** the engine reads every section again.

## <a id="d17"></a>📜 D17: The benchmark in the `tests/e2e` tree

**Chosen:** list `catalog/`, `claim/` and `run/` under `benchmark/` and add the claim run to Usage · **Where:** [`tests/e2e/README.md:352-355`](../../../tests/e2e/README.md#L352-L355) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folders listed | The Usage lines match the test folders | A longer tree that names three of the sub-folders; [`tests/e2e/benchmark/README.md`](../../../tests/e2e/benchmark/README.md) lists them all |
| One line for `benchmark/` | Shorter | The commands would name folders the tree does not show |

**Trade-off:** two places to update when a folder is renamed.

**Revisit when:** the folders of the benchmark change.

## 🧐 Assumptions behind the choices

None.
