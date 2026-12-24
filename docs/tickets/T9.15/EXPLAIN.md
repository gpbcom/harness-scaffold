# 🎫 T9.15: The head-to-head against BMAD and OpenSpec

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A developer can run one script that takes a contender through the same seven steps on two small sample projects, one new and one existing, and measures tokens, cost, time, the person's minutes, defects left after the merge and seeded ambiguities found.
- Each criterion of a catalogue is scored on those measures. Harness-Scaffold wins only when it is strictly best, and every other case is listed as a gap with its next step.
- CI runs the Harness-Scaffold part with a stand-in agent, without a paid call. The full run with the real tools is left to the maintainer.
- The method is written down, and the result page says that the full run is pending, with every contender not measured and no claim made.
- No engine code changes. The only addition under the engine's source is a data section that no engine module reads.

## 🏗️ How it works

```mermaid
flowchart LR
    C[(app.yaml head-to-head)] --> R[HeadToHead]
    P[(contender plans)] --> R
    S[(sample projects)] --> R
    W[wheel install] --> R
    R --> X[StepRunner and ProbeRunner]
    X --> U[UsageLog of the claude wrapper]
    R --> M[measures]
    M --> A[RunSummary] --> K[HeadToHeadScore] --> G[ResultPage] --> L[ClaimCheck]
```

1. **Catalogue:** the samples, steps, measures, checks, tracked items and criteria are data in the `head-to-head` section, in [`src/hscaffold/conf/app.yaml:8059`](../../../src/hscaffold/conf/app.yaml#L8059). The reader [`tests/e2e/benchmark/catalog/catalog.py:14`](../../../tests/e2e/benchmark/catalog/catalog.py#L14) reads one key at a time and refuses an unknown `better`, an unknown measure, a tracked item used as a criterion and a repeated id ([`tests/e2e/benchmark/catalog/catalog.py:80-111`](../../../tests/e2e/benchmark/catalog/catalog.py#L80-L111)).
2. **Install:** the engine is built into a wheel with `uv build` and installed into an environment of its own, and its `--version` is read, in [`tests/e2e/benchmark/install/install.py:68-122`](../../../tests/e2e/benchmark/install/install.py#L68-L122).
3. **Agent:** a script named `claude` is written first on the `PATH`. It forwards each call to the real tool or to the stand-in and appends the tokens and cost of each JSON answer to a usage log, in [`tests/e2e/benchmark/agent/wrapper.py:22-61`](../../../tests/e2e/benchmark/agent/wrapper.py#L22-L61). The stand-in answers one fixed line, in [`tests/e2e/benchmark/agent/stand_in_agent.py:26-36`](../../../tests/e2e/benchmark/agent/stand_in_agent.py#L26-L36).
4. **Plans:** each contender's YAML file gives its programs, its version command, its commands for each step and sample with the person's interventions, and its probes. It is read in [`tests/e2e/benchmark/contender/contender.py:37-51`](../../../tests/e2e/benchmark/contender/contender.py#L37-L51) and checked against the catalogue's steps and samples in [`tests/e2e/benchmark/contender/contender.py:137-160`](../../../tests/e2e/benchmark/contender/contender.py#L137-L160).
5. **Sample copy:** the stored `.txt` files are copied under their real names, the brief is written as `BRIEF.md`, and the folder becomes a Git repository of one commit with every `GIT_*` variable left out, in [`tests/e2e/benchmark/sample/sample.py:125-143`](../../../tests/e2e/benchmark/sample/sample.py#L125-L143).
6. **Orchestration:** for each plan and sample, [`tests/e2e/benchmark/run/run.py:229-250`](../../../tests/e2e/benchmark/run/run.py#L229-L250) checks the plan, copies the sample, asks for the version, runs the steps, then takes the measures and the checks.
7. **Steps:** each command has its placeholders replaced and runs with its input closed. A timeout gives exit code 124 and a missing program 127, and the run goes on. Usage is read from the log for `agent` commands only, in [`tests/e2e/benchmark/step/step.py:119-151`](../../../tests/e2e/benchmark/step/step.py#L119-L151).
8. **Measures:** tokens, cost and time are summed over the steps, in [`tests/e2e/benchmark/run/run.py:172-182`](../../../tests/e2e/benchmark/run/run.py#L172-L182). The person's minutes are the recorded ones, else interventions times the catalogue's rate ([`tests/e2e/benchmark/measure/minute.py:85-97`](../../../tests/e2e/benchmark/measure/minute.py#L85-L97)). Defects are the failures of the sample's hidden acceptance tests ([`tests/e2e/benchmark/measure/defect/defect.py:111-126`](../../../tests/e2e/benchmark/measure/defect/defect.py#L111-L126)). Ambiguities are the seeded markers found in the outputs, whatever their case ([`tests/e2e/benchmark/measure/ambiguity/ambiguity.py:72-82`](../../../tests/e2e/benchmark/measure/ambiguity/ambiguity.py#L72-L82)).
9. **Checks:** a check with a probe takes the probe's value, which is 0.0 when a command fails ([`tests/e2e/benchmark/probe/probe.py:86-105`](../../../tests/e2e/benchmark/probe/probe.py#L86-L105)). Without a probe, the three checks nobody wins are read from the outputs and every other one is 0.0 ([`tests/e2e/benchmark/run/run.py:218-227`](../../../tests/e2e/benchmark/run/run.py#L218-L227)).
10. **Repeated runs:** each model measure is replaced by its median, with its low, high and run count kept, and any other value or version that differs is named as unstable, in [`tests/e2e/benchmark/spread/summary.py:86-141`](../../../tests/e2e/benchmark/spread/summary.py#L86-L141).
11. **Score:** each criterion is summed over the samples, and is not measured when a sample lacks it. There is a winner only when one contender ranks first alone and all are measured. Every other row where Harness-Scaffold does not win is a gap with reason `not-measured`, `tie` or `loss`, in [`tests/e2e/benchmark/score/score.py:88-164`](../../../tests/e2e/benchmark/score/score.py#L88-L164).
12. **Page:** the result is rendered with no date, in eight fixed sections, in [`tests/e2e/benchmark/page/page.py:158-188`](../../../tests/e2e/benchmark/page/page.py#L158-L188).
13. **Claims:** every README page and every page under `docs/`, but the specifications and tickets, is searched for a line that says BMAD or OpenSpec is beaten. Such a line passes only when it names a criterion that Harness-Scaffold wins, in [`tests/e2e/benchmark/claim/claim.py:81-106`](../../../tests/e2e/benchmark/claim/claim.py#L81-L106).
14. **Two entry points:** CI runs Harness-Scaffold twice with the stand-in agent ([`tests/e2e/benchmark/run/test_run.py:60-96`](../../../tests/e2e/benchmark/run/test_run.py#L60-L96)). The paid run of the three contenders is skipped unless the maintainer sets its variables, and writes the result page ([`tests/e2e/benchmark/test_full.py:42-86`](../../../tests/e2e/benchmark/test_full.py#L42-L86)).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md) | Added | [1-156](../../../docs/head-to-head/README.md#L1) | +156 | −0 |
| [`docs/head-to-head/result.md`](../../../docs/head-to-head/result.md) | Added | [1-82](../../../docs/head-to-head/result.md#L1) | +82 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [35](../../../mkdocs.yml#L35) | +1 | −0 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [37-39](../../../src/hscaffold/conf/README.md#L37), [119](../../../src/hscaffold/conf/README.md#L119), [125-126](../../../src/hscaffold/conf/README.md#L125), [439](../../../src/hscaffold/conf/README.md#L439) | +7 | −3 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [8057-8186](../../../src/hscaffold/conf/app.yaml#L8057) | +130 | −0 |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | Modified | [27-28](../../../tests/e2e/README.md#L27), [65-69](../../../tests/e2e/README.md#L65), [352-355](../../../tests/e2e/README.md#L352), [380-381](../../../tests/e2e/README.md#L380), [406-407](../../../tests/e2e/README.md#L406) | +15 | −0 |
| [`tests/e2e/benchmark/README.md`](../../../tests/e2e/benchmark/README.md) | Added | [1-171](../../../tests/e2e/benchmark/README.md#L1) | +171 | −0 |
| [`tests/e2e/benchmark/agent/stand_in_agent.py`](../../../tests/e2e/benchmark/agent/stand_in_agent.py) | Added | [1-54](../../../tests/e2e/benchmark/agent/stand_in_agent.py#L1) | +54 | −0 |
| [`tests/e2e/benchmark/agent/test_usage.py`](../../../tests/e2e/benchmark/agent/test_usage.py) | Added | [1-154](../../../tests/e2e/benchmark/agent/test_usage.py#L1) | +154 | −0 |
| [`tests/e2e/benchmark/agent/usage.py`](../../../tests/e2e/benchmark/agent/usage.py) | Added | [1-87](../../../tests/e2e/benchmark/agent/usage.py#L1) | +87 | −0 |
| [`tests/e2e/benchmark/agent/wrapper.py`](../../../tests/e2e/benchmark/agent/wrapper.py) | Added | [1-87](../../../tests/e2e/benchmark/agent/wrapper.py#L1) | +87 | −0 |
| [`tests/e2e/benchmark/catalog/catalog.py`](../../../tests/e2e/benchmark/catalog/catalog.py) | Added | [1-201](../../../tests/e2e/benchmark/catalog/catalog.py#L1) | +201 | −0 |
| [`tests/e2e/benchmark/catalog/criterion.py`](../../../tests/e2e/benchmark/catalog/criterion.py) | Added | [1-24](../../../tests/e2e/benchmark/catalog/criterion.py#L1) | +24 | −0 |
| [`tests/e2e/benchmark/catalog/test_catalog.py`](../../../tests/e2e/benchmark/catalog/test_catalog.py) | Added | [1-181](../../../tests/e2e/benchmark/catalog/test_catalog.py#L1) | +181 | −0 |
| [`tests/e2e/benchmark/claim/claim.py`](../../../tests/e2e/benchmark/claim/claim.py) | Added | [1-106](../../../tests/e2e/benchmark/claim/claim.py#L1) | +106 | −0 |
| [`tests/e2e/benchmark/claim/test_claim.py`](../../../tests/e2e/benchmark/claim/test_claim.py) | Added | [1-125](../../../tests/e2e/benchmark/claim/test_claim.py#L1) | +125 | −0 |
| [`tests/e2e/benchmark/contender/bmad.yaml`](../../../tests/e2e/benchmark/contender/bmad.yaml) | Added | [1-224](../../../tests/e2e/benchmark/contender/bmad.yaml#L1) | +224 | −0 |
| [`tests/e2e/benchmark/contender/command.py`](../../../tests/e2e/benchmark/contender/command.py) | Added | [1-20](../../../tests/e2e/benchmark/contender/command.py#L1) | +20 | −0 |
| [`tests/e2e/benchmark/contender/contender.py`](../../../tests/e2e/benchmark/contender/contender.py) | Added | [1-222](../../../tests/e2e/benchmark/contender/contender.py#L1) | +222 | −0 |
| [`tests/e2e/benchmark/contender/harness-existing.yaml`](../../../tests/e2e/benchmark/contender/harness-existing.yaml) | Added | [1-24](../../../tests/e2e/benchmark/contender/harness-existing.yaml#L1) | +24 | −0 |
| [`tests/e2e/benchmark/contender/harness-scaffold.yaml`](../../../tests/e2e/benchmark/contender/harness-scaffold.yaml) | Added | [1-322](../../../tests/e2e/benchmark/contender/harness-scaffold.yaml#L1) | +322 | −0 |
| [`tests/e2e/benchmark/contender/harness.yaml`](../../../tests/e2e/benchmark/contender/harness.yaml) | Added | [1-24](../../../tests/e2e/benchmark/contender/harness.yaml#L1) | +24 | −0 |
| [`tests/e2e/benchmark/contender/openspec.yaml`](../../../tests/e2e/benchmark/contender/openspec.yaml) | Added | [1-184](../../../tests/e2e/benchmark/contender/openspec.yaml#L1) | +184 | −0 |
| [`tests/e2e/benchmark/contender/test_contender.py`](../../../tests/e2e/benchmark/contender/test_contender.py) | Added | [1-170](../../../tests/e2e/benchmark/contender/test_contender.py#L1) | +170 | −0 |
| [`tests/e2e/benchmark/install/install.py`](../../../tests/e2e/benchmark/install/install.py) | Added | [1-122](../../../tests/e2e/benchmark/install/install.py#L1) | +122 | −0 |
| [`tests/e2e/benchmark/install/test_install.py`](../../../tests/e2e/benchmark/install/test_install.py) | Added | [1-69](../../../tests/e2e/benchmark/install/test_install.py#L1) | +69 | −0 |
| [`tests/e2e/benchmark/measure/ambiguity/ambiguity.py`](../../../tests/e2e/benchmark/measure/ambiguity/ambiguity.py) | Added | [1-94](../../../tests/e2e/benchmark/measure/ambiguity/ambiguity.py#L1) | +94 | −0 |
| [`tests/e2e/benchmark/measure/ambiguity/test_ambiguity.py`](../../../tests/e2e/benchmark/measure/ambiguity/test_ambiguity.py) | Added | [1-66](../../../tests/e2e/benchmark/measure/ambiguity/test_ambiguity.py#L1) | +66 | −0 |
| [`tests/e2e/benchmark/measure/defect/defect.py`](../../../tests/e2e/benchmark/measure/defect/defect.py) | Added | [1-126](../../../tests/e2e/benchmark/measure/defect/defect.py#L1) | +126 | −0 |
| [`tests/e2e/benchmark/measure/defect/test_defect.py`](../../../tests/e2e/benchmark/measure/defect/test_defect.py) | Added | [1-60](../../../tests/e2e/benchmark/measure/defect/test_defect.py#L1) | +60 | −0 |
| [`tests/e2e/benchmark/measure/measure.py`](../../../tests/e2e/benchmark/measure/measure.py) | Added | [1-25](../../../tests/e2e/benchmark/measure/measure.py#L1) | +25 | −0 |
| [`tests/e2e/benchmark/measure/minute.py`](../../../tests/e2e/benchmark/measure/minute.py) | Added | [1-97](../../../tests/e2e/benchmark/measure/minute.py#L1) | +97 | −0 |
| [`tests/e2e/benchmark/measure/test_minute.py`](../../../tests/e2e/benchmark/measure/test_minute.py) | Added | [1-60](../../../tests/e2e/benchmark/measure/test_minute.py#L1) | +60 | −0 |
| [`tests/e2e/benchmark/page/page.py`](../../../tests/e2e/benchmark/page/page.py) | Added | [1-202](../../../tests/e2e/benchmark/page/page.py#L1) | +202 | −0 |
| [`tests/e2e/benchmark/page/test_page.py`](../../../tests/e2e/benchmark/page/test_page.py) | Added | [1-167](../../../tests/e2e/benchmark/page/test_page.py#L1) | +167 | −0 |
| [`tests/e2e/benchmark/probe/probe.py`](../../../tests/e2e/benchmark/probe/probe.py) | Added | [1-105](../../../tests/e2e/benchmark/probe/probe.py#L1) | +105 | −0 |
| [`tests/e2e/benchmark/probe/test_probe.py`](../../../tests/e2e/benchmark/probe/test_probe.py) | Added | [1-65](../../../tests/e2e/benchmark/probe/test_probe.py#L1) | +65 | −0 |
| [`tests/e2e/benchmark/run/run.py`](../../../tests/e2e/benchmark/run/run.py) | Added | [1-265](../../../tests/e2e/benchmark/run/run.py#L1) | +265 | −0 |
| [`tests/e2e/benchmark/run/test_run.py`](../../../tests/e2e/benchmark/run/test_run.py) | Added | [1-204](../../../tests/e2e/benchmark/run/test_run.py#L1) | +204 | −0 |
| [`tests/e2e/benchmark/sample/existing/acceptance/test-monthly.py.txt`](../../../tests/e2e/benchmark/sample/existing/acceptance/test-monthly.py.txt) | Added | [1-25](../../../tests/e2e/benchmark/sample/existing/acceptance/test-monthly.py.txt#L1) | +25 | −0 |
| [`tests/e2e/benchmark/sample/existing/brief.md`](../../../tests/e2e/benchmark/sample/existing/brief.md) | Added | [1-8](../../../tests/e2e/benchmark/sample/existing/brief.md#L1) | +8 | −0 |
| [`tests/e2e/benchmark/sample/existing/project/README.md.txt`](../../../tests/e2e/benchmark/sample/existing/project/README.md.txt) | Added | [1-15](../../../tests/e2e/benchmark/sample/existing/project/README.md.txt#L1) | +15 | −0 |
| [`tests/e2e/benchmark/sample/existing/project/doc/requirements.md.txt`](../../../tests/e2e/benchmark/sample/existing/project/doc/requirements.md.txt) | Added | [1-18](../../../tests/e2e/benchmark/sample/existing/project/doc/requirements.md.txt#L1) | +18 | −0 |
| [`tests/e2e/benchmark/sample/existing/project/pyproject.toml.txt`](../../../tests/e2e/benchmark/sample/existing/project/pyproject.toml.txt) | Added | [1-13](../../../tests/e2e/benchmark/sample/existing/project/pyproject.toml.txt#L1) | +13 | −0 |
| [`tests/e2e/benchmark/sample/existing/project/src/ledger/ledger.py.txt`](../../../tests/e2e/benchmark/sample/existing/project/src/ledger/ledger.py.txt) | Added | [1-32](../../../tests/e2e/benchmark/sample/existing/project/src/ledger/ledger.py.txt#L1) | +32 | −0 |
| [`tests/e2e/benchmark/sample/existing/project/test/test-ledger.py.txt`](../../../tests/e2e/benchmark/sample/existing/project/test/test-ledger.py.txt) | Added | [1-18](../../../tests/e2e/benchmark/sample/existing/project/test/test-ledger.py.txt#L1) | +18 | −0 |
| [`tests/e2e/benchmark/sample/existing/seeded.yaml`](../../../tests/e2e/benchmark/sample/existing/seeded.yaml) | Added | [1-9](../../../tests/e2e/benchmark/sample/existing/seeded.yaml#L1) | +9 | −0 |
| [`tests/e2e/benchmark/sample/new/acceptance/test-reading.py.txt`](../../../tests/e2e/benchmark/sample/new/acceptance/test-reading.py.txt) | Added | [1-25](../../../tests/e2e/benchmark/sample/new/acceptance/test-reading.py.txt#L1) | +25 | −0 |
| [`tests/e2e/benchmark/sample/new/brief.md`](../../../tests/e2e/benchmark/sample/new/brief.md) | Added | [1-27](../../../tests/e2e/benchmark/sample/new/brief.md#L1) | +27 | −0 |
| [`tests/e2e/benchmark/sample/new/seeded.yaml`](../../../tests/e2e/benchmark/sample/new/seeded.yaml) | Added | [1-15](../../../tests/e2e/benchmark/sample/new/seeded.yaml#L1) | +15 | −0 |
| [`tests/e2e/benchmark/sample/sample.py`](../../../tests/e2e/benchmark/sample/sample.py) | Added | [1-143](../../../tests/e2e/benchmark/sample/sample.py#L1) | +143 | −0 |
| [`tests/e2e/benchmark/sample/test_sample.py`](../../../tests/e2e/benchmark/sample/test_sample.py) | Added | [1-158](../../../tests/e2e/benchmark/sample/test_sample.py#L1) | +158 | −0 |
| [`tests/e2e/benchmark/score/gap.py`](../../../tests/e2e/benchmark/score/gap.py) | Added | [1-18](../../../tests/e2e/benchmark/score/gap.py#L1) | +18 | −0 |
| [`tests/e2e/benchmark/score/matrix.py`](../../../tests/e2e/benchmark/score/matrix.py) | Added | [1-27](../../../tests/e2e/benchmark/score/matrix.py#L1) | +27 | −0 |
| [`tests/e2e/benchmark/score/row.py`](../../../tests/e2e/benchmark/score/row.py) | Added | [1-25](../../../tests/e2e/benchmark/score/row.py#L1) | +25 | −0 |
| [`tests/e2e/benchmark/score/score.py`](../../../tests/e2e/benchmark/score/score.py) | Added | [1-164](../../../tests/e2e/benchmark/score/score.py#L1) | +164 | −0 |
| [`tests/e2e/benchmark/score/test_score.py`](../../../tests/e2e/benchmark/score/test_score.py) | Added | [1-193](../../../tests/e2e/benchmark/score/test_score.py#L1) | +193 | −0 |
| [`tests/e2e/benchmark/spread/spread.py`](../../../tests/e2e/benchmark/spread/spread.py) | Added | [1-26](../../../tests/e2e/benchmark/spread/spread.py#L1) | +26 | −0 |
| [`tests/e2e/benchmark/spread/summary.py`](../../../tests/e2e/benchmark/spread/summary.py) | Added | [1-141](../../../tests/e2e/benchmark/spread/summary.py#L1) | +141 | −0 |
| [`tests/e2e/benchmark/spread/test_summary.py`](../../../tests/e2e/benchmark/spread/test_summary.py) | Added | [1-131](../../../tests/e2e/benchmark/spread/test_summary.py#L1) | +131 | −0 |
| [`tests/e2e/benchmark/step/result.py`](../../../tests/e2e/benchmark/step/result.py) | Added | [1-32](../../../tests/e2e/benchmark/step/result.py#L1) | +32 | −0 |
| [`tests/e2e/benchmark/step/step.py`](../../../tests/e2e/benchmark/step/step.py) | Added | [1-151](../../../tests/e2e/benchmark/step/step.py#L1) | +151 | −0 |
| [`tests/e2e/benchmark/step/test_step.py`](../../../tests/e2e/benchmark/step/test_step.py) | Added | [1-123](../../../tests/e2e/benchmark/step/test_step.py#L1) | +123 | −0 |
| [`tests/e2e/benchmark/test_full.py`](../../../tests/e2e/benchmark/test_full.py) | Added | [1-86](../../../tests/e2e/benchmark/test_full.py#L1) | +86 | −0 |
| **64 files** | | | **+6121** | **−3** |
<!-- /changes -->

- [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md) and [`docs/head-to-head/result.md`](../../../docs/head-to-head/result.md): the method (samples, steps, measures, scoring rules and the maintainer's run) and the pending result, with every criterion `not measured` in [`docs/head-to-head/result.md:19-63`](../../../docs/head-to-head/result.md#L19-L63).
- [`mkdocs.yml`](../../../mkdocs.yml), line [`35`](../../../mkdocs.yml#L35): the built site leaves `docs/head-to-head/` out.
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), from line [`8058`](../../../src/hscaffold/conf/app.yaml#L8058): the `head-to-head` section.
- [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md), lines [`37-39`](../../../src/hscaffold/conf/README.md#L37-L39), [`119`](../../../src/hscaffold/conf/README.md#L119), [`126`](../../../src/hscaffold/conf/README.md#L126) and [`439`](../../../src/hscaffold/conf/README.md#L439): the new section, its keys, its test-side reader, and the wording that no longer says the engine reads every section.
- [`tests/e2e/README.md`](../../../tests/e2e/README.md), lines [`27-28`](../../../tests/e2e/README.md#L27-L28), [`65-68`](../../../tests/e2e/README.md#L65-L68), [`352-355`](../../../tests/e2e/README.md#L352-L355), [`380-381`](../../../tests/e2e/README.md#L380-L381) and [`406-407`](../../../tests/e2e/README.md#L406-L407): the benchmark folder and its commands.
- [`tests/e2e/benchmark/README.md`](../../../tests/e2e/benchmark/README.md): the folder's page, with its concerns, its rules and a table from the acceptance criteria to the tests.
- The agent, in [`tests/e2e/benchmark/agent/wrapper.py`](../../../tests/e2e/benchmark/agent/wrapper.py), [`tests/e2e/benchmark/agent/stand_in_agent.py`](../../../tests/e2e/benchmark/agent/stand_in_agent.py) and [`tests/e2e/benchmark/agent/usage.py`](../../../tests/e2e/benchmark/agent/usage.py): the wrapper, the stand-in and the usage log, with tests in [`tests/e2e/benchmark/agent/test_usage.py`](../../../tests/e2e/benchmark/agent/test_usage.py).
- The catalogue, in [`tests/e2e/benchmark/catalog/catalog.py`](../../../tests/e2e/benchmark/catalog/catalog.py) and [`tests/e2e/benchmark/catalog/criterion.py`](../../../tests/e2e/benchmark/catalog/criterion.py), with tests in [`tests/e2e/benchmark/catalog/test_catalog.py`](../../../tests/e2e/benchmark/catalog/test_catalog.py).
- The claim check, in [`tests/e2e/benchmark/claim/claim.py`](../../../tests/e2e/benchmark/claim/claim.py), with tests in [`tests/e2e/benchmark/claim/test_claim.py`](../../../tests/e2e/benchmark/claim/test_claim.py).
- The plans, in [`tests/e2e/benchmark/contender/contender.py`](../../../tests/e2e/benchmark/contender/contender.py) and [`tests/e2e/benchmark/contender/command.py`](../../../tests/e2e/benchmark/contender/command.py): the YAML files are [`tests/e2e/benchmark/contender/bmad.yaml`](../../../tests/e2e/benchmark/contender/bmad.yaml), [`tests/e2e/benchmark/contender/openspec.yaml`](../../../tests/e2e/benchmark/contender/openspec.yaml) and [`tests/e2e/benchmark/contender/harness-scaffold.yaml`](../../../tests/e2e/benchmark/contender/harness-scaffold.yaml). The configurations replayed into the samples are [`tests/e2e/benchmark/contender/harness.yaml`](../../../tests/e2e/benchmark/contender/harness.yaml) and [`tests/e2e/benchmark/contender/harness-existing.yaml`](../../../tests/e2e/benchmark/contender/harness-existing.yaml). Tests are in [`tests/e2e/benchmark/contender/test_contender.py`](../../../tests/e2e/benchmark/contender/test_contender.py).
- The install, in [`tests/e2e/benchmark/install/install.py`](../../../tests/e2e/benchmark/install/install.py), with tests in [`tests/e2e/benchmark/install/test_install.py`](../../../tests/e2e/benchmark/install/test_install.py).
- The measures, in [`tests/e2e/benchmark/measure/measure.py`](../../../tests/e2e/benchmark/measure/measure.py), [`tests/e2e/benchmark/measure/minute.py`](../../../tests/e2e/benchmark/measure/minute.py), [`tests/e2e/benchmark/measure/defect/defect.py`](../../../tests/e2e/benchmark/measure/defect/defect.py) and [`tests/e2e/benchmark/measure/ambiguity/ambiguity.py`](../../../tests/e2e/benchmark/measure/ambiguity/ambiguity.py), with tests in [`tests/e2e/benchmark/measure/test_minute.py`](../../../tests/e2e/benchmark/measure/test_minute.py), [`tests/e2e/benchmark/measure/defect/test_defect.py`](../../../tests/e2e/benchmark/measure/defect/test_defect.py) and [`tests/e2e/benchmark/measure/ambiguity/test_ambiguity.py`](../../../tests/e2e/benchmark/measure/ambiguity/test_ambiguity.py).
- The page, in [`tests/e2e/benchmark/page/page.py`](../../../tests/e2e/benchmark/page/page.py), with tests in [`tests/e2e/benchmark/page/test_page.py`](../../../tests/e2e/benchmark/page/test_page.py).
- The probe, in [`tests/e2e/benchmark/probe/probe.py`](../../../tests/e2e/benchmark/probe/probe.py), with tests in [`tests/e2e/benchmark/probe/test_probe.py`](../../../tests/e2e/benchmark/probe/test_probe.py).
- The orchestration, in [`tests/e2e/benchmark/run/run.py`](../../../tests/e2e/benchmark/run/run.py), the CI part in [`tests/e2e/benchmark/run/test_run.py`](../../../tests/e2e/benchmark/run/test_run.py) and the maintainer's run in [`tests/e2e/benchmark/test_full.py`](../../../tests/e2e/benchmark/test_full.py).
- The samples: [`tests/e2e/benchmark/sample/sample.py`](../../../tests/e2e/benchmark/sample/sample.py) and its tests [`tests/e2e/benchmark/sample/test_sample.py`](../../../tests/e2e/benchmark/sample/test_sample.py). The new one is [`tests/e2e/benchmark/sample/new/brief.md`](../../../tests/e2e/benchmark/sample/new/brief.md), [`tests/e2e/benchmark/sample/new/seeded.yaml`](../../../tests/e2e/benchmark/sample/new/seeded.yaml) and [`tests/e2e/benchmark/sample/new/acceptance/test-reading.py.txt`](../../../tests/e2e/benchmark/sample/new/acceptance/test-reading.py.txt). The existing one is [`tests/e2e/benchmark/sample/existing/brief.md`](../../../tests/e2e/benchmark/sample/existing/brief.md), [`tests/e2e/benchmark/sample/existing/seeded.yaml`](../../../tests/e2e/benchmark/sample/existing/seeded.yaml), [`tests/e2e/benchmark/sample/existing/acceptance/test-monthly.py.txt`](../../../tests/e2e/benchmark/sample/existing/acceptance/test-monthly.py.txt) and a small `ledger` project whose code is [`tests/e2e/benchmark/sample/existing/project/src/ledger/ledger.py.txt`](../../../tests/e2e/benchmark/sample/existing/project/src/ledger/ledger.py.txt).
- The score, in [`tests/e2e/benchmark/score/score.py`](../../../tests/e2e/benchmark/score/score.py), [`tests/e2e/benchmark/score/matrix.py`](../../../tests/e2e/benchmark/score/matrix.py), [`tests/e2e/benchmark/score/row.py`](../../../tests/e2e/benchmark/score/row.py) and [`tests/e2e/benchmark/score/gap.py`](../../../tests/e2e/benchmark/score/gap.py), with tests in [`tests/e2e/benchmark/score/test_score.py`](../../../tests/e2e/benchmark/score/test_score.py).
- The spread, in [`tests/e2e/benchmark/spread/summary.py`](../../../tests/e2e/benchmark/spread/summary.py) and [`tests/e2e/benchmark/spread/spread.py`](../../../tests/e2e/benchmark/spread/spread.py), with tests in [`tests/e2e/benchmark/spread/test_summary.py`](../../../tests/e2e/benchmark/spread/test_summary.py).
- The step, in [`tests/e2e/benchmark/step/step.py`](../../../tests/e2e/benchmark/step/step.py) and [`tests/e2e/benchmark/step/result.py`](../../../tests/e2e/benchmark/step/result.py), with tests in [`tests/e2e/benchmark/step/test_step.py`](../../../tests/e2e/benchmark/step/test_step.py).

## 🧪 How to test it

```bash
uv run pytest tests/e2e/benchmark/catalog -n 2
uv run pytest tests/e2e/benchmark/claim -n 2
uv run pytest tests/e2e/benchmark/run -n 2
```

The first checks the catalogue, the second the claim check on fixtures and on the repository's pages, and the third the whole harness part with the stand-in agent, which needs `uv` and `git`. The other folders of the benchmark run the same way, one at a time. The paid run is the maintainer's:

```bash
HSCAFFOLD_BENCHMARK_FULL=1 \
HSCAFFOLD_BENCHMARK_BMAD_VERSION=<version> \
HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION=<version> \
uv run pytest tests/e2e/benchmark/test_full.py
```

## 🧾 Evidence

The last run of the code checks passed on tree `7fa6cf3a3`, and its verdict was reused afterwards because the code had not changed.

- [pytest](tests-evidences/pytest.txt): 38236 passed, 59 skipped, 1 warning.
- [mypy](tests-evidences/mypy.txt): no issues in 5928 source files.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): 41 files already formatted.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan check](tests-evidences/plan-view.txt): passed.
- [Merge onto develop](tests-evidences/onto-develop.txt): the checks ran on the ticket's changes merged onto `origin/develop` at `4c09b0c70f39`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T5.26.
- [Reused verdict](tests-evidences/reused-verdict.txt) and [verdict](tests-evidences/verdict.json): passed.
- [Review findings](tests-evidences/review-findings.json): the findings of the review.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/tickets/T9.15/PLAN.md`](PLAN.md) | The K20 file entry changed from the worker-worktree path of [`mkdocs.yml`](../../../mkdocs.yml) to the repository path. It is a correct path fix, recorded as the person's by the 12:08 event of [`docs/tickets/T9.15/PROGRESS.md`](PROGRESS.md). Run [`.claude/skills/ticket/scripts/check_plan.py`](../../../.claude/skills/ticket/scripts/check_plan.py) on T9.15 so the rendered plan stays in step with the json block. |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Owning task K21. Line [`38-39`](../../../src/hscaffold/conf/README.md#L38-L39) says "the test-side catalog of the benchmark"; prose should say "catalogue" (identifiers keep `catalog`). The new paragraph at line [`126`](../../../src/hscaffold/conf/README.md#L126) is one line of about 300 characters while the paragraphs around it wrap near 120: rewrap it. |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Owning task K21. This was there before the ticket. The `qa-runner` row at line [`127`](../../../src/hscaffold/conf/README.md#L127) sits outside the sections table, under a paragraph, and the `qa-runner` keys table has no blank line before it, so neither renders as a table. Move the row into the sections table and put a blank line before the keys table. |
