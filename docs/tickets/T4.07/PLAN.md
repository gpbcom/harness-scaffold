# 🎫 T4.07: CI pipeline per Git host

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📌 REQ-T07-04: Drift check](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)
- [📜 D15: Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T03-01: Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T4.07 makes `hscaffold init` write a working CI pipeline for GitHub, GitLab and Bitbucket, as a managed file listed in the manifest with its hash, and none for plain Git.

How it works: each Git host adapter names one pipeline file and gains the `PIPELINE` capability. Its templates live in `src/hscaffold/conf/templates/adapter/git/` (D56). A new `PipelineRender` in the module layer fills them with one job per language pack, built from the pack's `ci_steps`. The generation step, the setup summary and the upgrade then use that renderer. The Python pack, which gives no CI step today, gets its steps. The pipelines are checked against each host's published schema, kept in the tests so that they run offline.

START CONDITION: this ticket can start only after T5.28 and T4.11 are merged. T5.28 holds files this plan must change (the two template folders, `python.py`, `step/file/file.py`, `upgrade/render/render.py`, two test files, several READMEs and graphs, `pyproject.toml`, `uv.lock`). T4.11 holds `pyproject.toml`, `uv.lock`, `docs/technical/adapters/gitlab.md` and the README of `tests/contract`. No split of the tasks avoids this.

25 tasks: tests first (K02 to K10), then the code (K11 to K18), then the documents (K19 to K25). K01 adds the schema validator as a development dependency. Nothing in this plan was executed: the template contents, the action and image versions and the schema sources are to be proved by K10's tests.

## 🧐 Assumptions

- The roadmap row cites REQ-T03-06 but no use case or business rule, so the acceptance criteria name the requirement's own criteria and D15.
- Criterion 3 of REQ-T03-06 carries "only for what changed" as Proposed: it is left out of this ticket.
- Criteria 6 to 9 of REQ-T03-06 (overrides, secrets, rebase) are not named in the roadmap's "done when": they are left out, the rebase being T6.16.
- The roadmap names the P1 managed files and the P2 packs as prerequisites, and their interfaces are taken as settled by their own tickets.
- The `docs/technical/adapters/` pages describe the adapters, not the pipelines, so none is linked as a design page.
- The roadmap row cites REQ-T03-06 but no use case or business rule, so the acceptance criteria name the requirement's own criteria and D15.
- Criterion 3 of REQ-T03-06 carries "only for what changed" as Proposed: it is left out of this ticket.
- Criteria 6 to 9 of REQ-T03-06 (overrides, secrets, rebase) are not named in the roadmap's "done when": they are left out, the rebase being T6.16.
- The roadmap names the P1 managed files and the P2 packs as prerequisites, and their interfaces are taken as settled by their own tickets.
- The `docs/technical/adapters/` pages describe the adapters, not the pipelines, so none is linked as a design page.
- Start condition: T4.07 starts only once T5.28 and T4.11 are merged, as both hold files this plan needs. T5.28 holds the GitHub and GitLab template folders, `python.py`, `step/file/file.py`, `upgrade/render/render.py`, two test files, several READMEs with their graphs, `pyproject.toml` and `uv.lock`. T4.11 holds `pyproject.toml`, `uv.lock`, `docs/technical/adapters/gitlab.md` and the README of `tests/contract`. If either changes these files in a way this plan does not expect, the plan is revised and approved again.
- The templates go in `src/hscaffold/conf/templates/adapter/git/`, one folder per host, as D56 decides, and not in the `templates/` folder beside each adapter that the ticket's text names. D56 is later, and a convention test refuses the older place.
- Only the pipeline that runs the checks is built. The automerge and release workflows that REQ-T03-06 also mentions are left out, since the roadmap row of the ticket names only the checks. Running the checks only for what changed is left out by the ticket itself.
- The GitHub file is named `.github/workflows/ci.yml`. The specifications name the folder and not the file.
- The pipelines run on Linux runners, one job per language pack, on pull or merge requests and on pushes to the main and development branches. On Bitbucket the jobs are steps that run one after the other. The specifications do not set the triggers or the runners.
- The versions in the Python pack's CI steps are Python 3.11 (the lowest the generated project accepts), uv 0.12 (inferred from this repository's own build bounds) and Poetry 2. No specification sets them.
- The Python format command is not a CI step, because it rewrites files instead of checking them.
- The TypeScript pack's CI steps use pnpm even when the project chose the npm toolchain. That is the pack's existing behaviour, left unchanged, so the pipeline of an npm project runs pnpm.
- A tool that a pack asks for and that the host has no template for is logged as a warning, and its steps rely on what the runner's image holds. The generation does not fail, so a third-party pack needs no change to the engine.
- A project whose packs give no CI step gets no pipeline file, rather than an empty pipeline the host would refuse.
- For plain Git, the CI step is recorded as skipped with the reason "no pipeline for this Git host". The specifications ask for no file and do not give the wording.
- The pipeline is listed in the setup summary, in a new group of kind `ci`. The ticket does not name this, but UC-F1-06 asks that the summary list every file to be written, and S-F1-03 shows a CI line.
- An upgrade refreshes a pipeline that the manifest already lists, and never adds one to a project generated earlier (D47). The ticket does not mention upgrades, but without this change an upgrade would remove the generated file.
- Seen in the code only and not run: an upgrade appears to treat skeleton files the same way, as files no longer rendered. It is existing behaviour outside this ticket, left unchanged and reported here for the person to judge.
- "The host's own schema" is read as the schema each host publishes, or the one the community keeps for GitHub, copied into the tests so that they run offline on the three systems. The sources named in K10 were not verified. If one cannot be fetched or copied, K10 stops as blocked rather than writing a schema by hand.
- The action versions, image names and template contents in the briefs come from the planner's knowledge and were not executed. The schema tests prove their syntax, not that a real host runs them.
- Branch names are placed in the templates as the configuration gives them. A name holding a quote would break the pipeline, and the configuration does not refuse one today.
- The text of the container READMEs, such as that of `src/hscaffold/extension/adapter/git/`, belongs to no task and is left to the run, though it still says that the pipelines are missing.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 8 of 9 |
| 2 | [K01](#k01), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | 5 of 5 |
| 3 | [K15](#k15) | 1 of 1 |
| 4 | [K16](#k16), [K17](#k17), [K18](#k18), [K24](#k24) | 4 of 4 |
| 5 | [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K25](#k25) | 6 of 6 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K02](#k02) Tests: the CI steps of the Python pack | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests: the GitHub adapter names its pipeline | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests: the GitLab adapter names its pipeline | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests: the Bitbucket adapter names its pipeline | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests: rendering the pipeline of a project | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests: the CI step of the generation | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests: the summary lists the pipeline before it is written | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K09](#k09) Tests: an upgrade refreshes a generated pipeline | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K10](#k10) Tests: each pipeline passes its host's schema and is drift checked | 🧪 test-writer | none | [K01](#k01), [K15](#k15) |
| 2 | [K01](#k01) Add the JSON schema validator to the development dependencies | 🐍 implementer | [K10](#k10) | [K15](#k15) |
| 2 | [K11](#k11) The CI steps of the Python pack | 🐍 implementer | [K02](#k02) | [K15](#k15), [K24](#k24) |
| 2 | [K12](#k12) The GitHub pipeline: adapter and templates | 🐍 implementer | [K03](#k03) | [K15](#k15), [K19](#k19) |
| 2 | [K13](#k13) The GitLab pipeline: adapter and templates | 🐍 implementer | [K04](#k04) | [K15](#k15), [K20](#k20) |
| 2 | [K14](#k14) The Bitbucket pipeline: adapter and templates | 🐍 implementer | [K05](#k05) | [K15](#k15), [K21](#k21), [K25](#k25) |
| 3 | [K15](#k15) Render the pipeline from the packs' CI steps | 🐍 implementer | [K01](#k01), [K06](#k06), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | [K16](#k16), [K17](#k17), [K18](#k18), [K24](#k24) |
| 4 | [K16](#k16) Write the pipeline in the CI step of the generation | 🐍 implementer | [K07](#k07), [K15](#k15) | [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K25](#k25) |
| 4 | [K17](#k17) List the pipeline in the setup summary | 🐍 implementer | [K08](#k08), [K15](#k15) | [K22](#k22) |
| 4 | [K18](#k18) Refresh a generated pipeline on upgrade | 🐍 implementer | [K09](#k09), [K15](#k15) | [K23](#k23) |
| 4 | [K24](#k24) Document the pipeline templates and the Python CI steps | 📝 doc-writer | [K11](#k11), [K15](#k15) | none |
| 5 | [K19](#k19) Document the GitHub pipeline | 📝 doc-writer | [K12](#k12), [K16](#k16) | none |
| 5 | [K20](#k20) Document the GitLab pipeline | 📝 doc-writer | [K13](#k13), [K16](#k16) | none |
| 5 | [K21](#k21) Document the Bitbucket pipeline | 📝 doc-writer | [K14](#k14), [K16](#k16) | none |
| 5 | [K22](#k22) Document the CI step and the summary group of the setup | 📝 doc-writer | [K16](#k16), [K17](#k17) | none |
| 5 | [K23](#k23) Document how an upgrade treats the pipeline | 📝 doc-writer | [K18](#k18) | none |
| 5 | [K25](#k25) Update the READMEs of the contract and end-to-end tests | 📝 doc-writer | [K14](#k14), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K02["K02 · 🧪 test-writer<br/>Tests: the CI steps of the Python pack"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the GitHub adapter names its pipeline"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the GitLab adapter names its pipeline"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the Bitbucket adapter names its pipeline"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: rendering the pipeline of a project"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the CI step of the generation"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the summary lists the pipeline before it is written"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests: an upgrade refreshes a generated pipeline"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests: each pipeline passes its host's schema and is drift checked"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K01["K01 · 🐍 implementer<br/>Add the JSON schema validator to the development dependencies"]:::implementer
    K11["K11 · 🐍 implementer<br/>The CI steps of the Python pack"]:::implementer
    K12["K12 · 🐍 implementer<br/>The GitHub pipeline: adapter and templates"]:::implementer
    K13["K13 · 🐍 implementer<br/>The GitLab pipeline: adapter and templates"]:::implementer
    K14["K14 · 🐍 implementer<br/>The Bitbucket pipeline: adapter and templates"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Render the pipeline from the packs' CI steps"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Write the pipeline in the CI step of the generation"]:::implementer
    K17["K17 · 🐍 implementer<br/>List the pipeline in the setup summary"]:::implementer
    K18["K18 · 🐍 implementer<br/>Refresh a generated pipeline on upgrade"]:::implementer
    K24["K24 · 📝 doc-writer<br/>Document the pipeline templates and the Python CI steps"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 📝 doc-writer<br/>Document the GitHub pipeline"]:::doc_writer
    K20["K20 · 📝 doc-writer<br/>Document the GitLab pipeline"]:::doc_writer
    K21["K21 · 📝 doc-writer<br/>Document the Bitbucket pipeline"]:::doc_writer
    K22["K22 · 📝 doc-writer<br/>Document the CI step and the summary group of the setup"]:::doc_writer
    K23["K23 · 📝 doc-writer<br/>Document how an upgrade treats the pipeline"]:::doc_writer
    K25["K25 · 📝 doc-writer<br/>Update the READMEs of the contract and end-to-end tests"]:::doc_writer
  end
  K10 --> K01
  K02 --> K11
  K03 --> K12
  K04 --> K13
  K05 --> K14
  K01 --> K15
  K06 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  K07 --> K16
  K15 --> K16
  K08 --> K17
  K15 --> K17
  K09 --> K18
  K15 --> K18
  K11 --> K24
  K15 --> K24
  K12 --> K19
  K16 --> K19
  K13 --> K20
  K16 --> K20
  K14 --> K21
  K16 --> K21
  K16 --> K22
  K17 --> K22
  K18 --> K23
  K14 --> K25
  K16 --> K25
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k02"></a>K02: Tests: the CI steps of the Python pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/python/test_other_operations.py`

**Done when:** `uv run ruff check tests/extension/pack/python/test_other_operations.py` passes, the file is collected by `uv run pytest tests/extension/pack/python/test_other_operations.py --collect-only`, and only the new `ci_steps` tests fail, because the pack still returns no step.

**Brief:**

In `tests/extension/pack/python/test_other_operations.py`, replace `test_ci_steps_give_nothing` by tests of the pinned interface. Specifications: [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) (`ci_steps`) and [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (the pipeline runs the checks of each language pack).

Cover: the four step names in order for the default toolchain; the same for `poetry`; the arguments of each step equal those of the pack's command of the same name for that toolchain (read them from `PythonPack.TOOLCHAINS`, do not copy them); the tool versions of each toolchain; the folder `.`; no `format` step; a configuration that does not list Python gives the default toolchain's steps. Keep every other test of the file. Follow `AGENT.md`, "Tests".

Interface (the tests and the code meet on it): Module `hscaffold.extension.pack.python.python`, class `PythonPack(LanguagePack)`.

New constant:
`TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]] = {"default": {"python": "3.11", "uv": "0.12"}, "poetry": {"python": "3.11", "poetry": "2"}}`

Changed method (same signature):
`def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
- The toolchain is the one the `python` entry of `config.languages` selects, `default` when it selects none or when no entry is `python`.
- Returns four `CiStep` (`hscaffold.model.extension.pack.ci.step.step`), named `install`, `lint`, `typecheck`, `test`, in this order. `arguments` are those of the command of the same name in `TOOLCHAINS` for that toolchain, `tool_versions` is `TOOL_VERSIONS[toolchain]`, `working_folder` is `"."`.
- There is no `format` step.
- Raises nothing new. A toolchain the pack does not declare is handled as the pack's other methods already handle it.

### <a id="k03"></a>K03: Tests: the GitHub adapter names its pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/github/github/repository/test_access.py`
- `tests/extension/adapter/git/github/github/repository/test_tracking.py`

**Done when:** `uv run ruff check tests/extension/adapter/git/github/github/repository` passes, both files are collected by pytest, and only the changed pipeline tests fail, because the adapter still degrades.

**Brief:**

Both files assert today's degradation of the pipeline (`test_access.py` around lines 69 to 79, `test_tracking.py` around lines 138 to 150). Change these tests to the pinned interface and keep the others. Add no file: the folder already holds five Python files.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).

Cover: `PIPELINE` is in `CAPABILITIES`; `pipeline_files(config)` returns exactly the one `PipelineFile` with its path, template and kind; the call sends no request to the host (the test server or the client's record stays empty); the template file exists in the folder that `AppConfigFile().templates_of(...)` gives for the adapter's module.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.github.github`, the GitHub adapter class, subclass of `GitHostAdapter`.
- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`, so the adapter has every capability.
- New constants: `PIPELINE_PATH: ClassVar[str] = ".github/workflows/ci.yml"`, `PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"`.
- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.

Templates, in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):
- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.
- `job.yml`: `id` (raw), `name` (a YAML double-quoted scalar), `steps`.
- `step.yml`: `name`, `folder`, `command`, each already a YAML double-quoted scalar.
- `tool/node.yml`, `tool/pnpm.yml`, `tool/poetry.yml`, `tool/python.yml`, `tool/uv.yml`: `version` (raw).
- No `image/` folder: GitHub sets up each tool by an action.

### <a id="k04"></a>K04: Tests: the GitLab adapter names its pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/gitlab/gitlab/test_access.py`
- `tests/extension/adapter/git/gitlab/gitlab/test_pipeline.py`
- `tests/extension/adapter/git/gitlab/gitlab/test_issue.py`

**Done when:** `uv run ruff check tests/extension/adapter/git/gitlab/gitlab` passes, the three files are collected by pytest, and only the changed pipeline tests fail, because the adapter still degrades.

**Brief:**

These files assert today's degradation of the pipeline (`test_access.py` around lines 16 to 19, `test_pipeline.py` around lines 118 to 132, `test_issue.py` around lines 66 to 89). Change these tests to the pinned interface and keep the others. Add no file: the folder already holds five Python files.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).

Cover: `PIPELINE` is in `CAPABILITIES`; `pipeline_files(config)` returns exactly the one `PipelineFile`, with no request sent; `pipeline_files` is no longer in `DEGRADED_OPERATIONS` nor in `degradations()`, while the degradations of the issue forms and of reading the branch protection are unchanged; the template file exists in the folder `AppConfigFile().templates_of(...)` gives for the adapter's module.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.gitlab.gitlab`, the GitLab adapter class, subclass of `GitHostAdapter`.
- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`.
- `DEGRADED_OPERATIONS` no longer holds `"pipeline_files"`, and `degradations()` no longer returns its entry. The other two entries, `issue_form_files` then `read_branch_protection`, keep their order and text.
- New constants: `PIPELINE_PATH: ClassVar[str] = ".gitlab-ci.yml"`, `PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"`.
- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.

Templates, in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):
- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.
- `job.yml`: `id` (raw), `image` (a YAML double-quoted scalar), `steps`.
- `step.yml`: `script`, already a YAML double-quoted scalar.
- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).
- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.

### <a id="k05"></a>K05: Tests: the Bitbucket adapter names its pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/contract/git/host/bitbucket/test_contract.py`
- `tests/contract/git/host/bitbucket/degradation/test_degradation.py`

**Done when:** `uv run ruff check tests/contract/git/host/bitbucket` passes, both files are collected by pytest, and only the changed pipeline tests fail, because the adapter still degrades.

**Brief:**

Both files assert today's degradation of the pipeline (`test_contract.py` around lines 22 to 30, `degradation/test_degradation.py` around line 31). Change these tests to the pinned interface and keep the others.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).

Cover: `PIPELINE` is in `CAPABILITIES`; `pipeline_files(config)` returns exactly the one `PipelineFile`, with no request sent; `pipeline_files` has no reason and no replacement any more, and the other degraded operations are unchanged; the template file exists in the folder `AppConfigFile().templates_of(...)` gives for the adapter's module.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.bitbucket.bitbucket`, the Bitbucket adapter class, subclass of `GitHostAdapter`.
- `CAPABILITIES` is today's four (`ACCOUNTS`, `BRANCH_PROTECTION`, `CHECK_STATUS`, `PULL_REQUESTS`) and `GitHostCapability.PIPELINE`.
- `REASONS` and `INSTEAD` no longer hold the key `"pipeline_files"`. Their other keys are unchanged.
- New constants: `PIPELINE_PATH: ClassVar[str] = "bitbucket-pipelines.yml"`, `PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"`.
- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.

Templates, in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):
- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.
- `job.yml`: `name` and `image` (each a YAML double-quoted scalar), `steps`.
- `step.yml`: `script`, already a YAML double-quoted scalar.
- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).
- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.

### <a id="k06"></a>K06: Tests: rendering the pipeline of a project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/generation/pipeline/step_pack.py`
- `tests/module/setup/generation/pipeline/test_render.py`
- `tests/module/setup/generation/step/file/test_pipeline.py`

**Done when:** `uv run ruff check tests/module/setup/generation/pipeline tests/module/setup/generation/step/file/test_pipeline.py` passes, and the tests fail only because `hscaffold.module.setup.generation.pipeline.render` and `StepFiles.render_pipeline` do not exist yet.

**Brief:**

Write the unit tests of `PipelineRender` and of `StepFiles.render_pipeline`, on the pinned interface. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).

- `step_pack.py`: a class `StepPack(StandInPack)`, built on `tests/module/setup/init/summary/stand_in_pack.py`, which returns the `CiStep` list it is given. Use it with `StandInPackSet` of `tests/module/setup/init/summary/stand_in_pack_set.py`, which accepts any pack. Give the two stand-ins distinct ids.
- `test_render.py` (class `TestPipelineRender`): parse the rendered text with `yaml.safe_load`. Remember that PyYAML reads the key `on` as `True`. Parametrise over `github`, `gitlab`, `bitbucket`. Cover: the one path of each host and its origin; one job per pack that gives steps, none for a pack without steps; every command present, in order; arguments with spaces and quotes survive (`shlex`); a step in a sub-folder; a tool set up once for several steps, with its version; an unknown tool logs one `WARNING` and the pipeline is still rendered; the main and development branches of the configuration; `plain` and a project whose packs give no step return two empty dictionaries and no path; `paths` equals the sorted keys of `render`; two renders give the same text, with line feeds only; nothing is written to the disk.
- `step/file/test_pipeline.py` (class `TestStepPipeline`): the managed file has the host as tool, the kind `ci` and the template id; an override in the project's overrides folder is merged and named; `plain` gives an empty list; nothing is written.

Follow `AGENT.md`, "Tests": no mock, sentence names, one class per file.

Interface (the tests and the code meet on it): New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).

Module `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):
- `TOOL_FOLDER: ClassVar[str] = "tool"`, `IMAGE_FOLDER: ClassVar[str] = "image"`.
- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.
- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.
- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.
- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.

Rules of the rendering:
- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.
- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.
- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.
- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.
- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.
- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.
- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.

Module `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:
`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.

### <a id="k07"></a>K07: Tests: the CI step of the generation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/generation/step/performer/test_performer.py`
- `tests/module/setup/generation/sequence/test_steps.py`
- `tests/module/setup/generation/test_generation.py`
- `tests/e2e/generation/test_outcomes.py`

**Done when:** `uv run ruff check` passes on the four files, they are collected by pytest, and only the changed CI tests fail, because the step is still skipped.

**Brief:**

Today the CI step is always skipped with "adapter not available yet", and these tests say so: `test_performer.py` (around lines 84 to 112, a parametrised skip and `len(performer.skipped) == 2`), `sequence/test_steps.py` (around lines 90 to 92, the CI step has no file), `test_generation.py` (around line 98) and `tests/e2e/generation/test_outcomes.py` (around lines 83 to 91, the GitHub line only: the project-management tool stays skipped with its reason). Change them to the pinned interface and keep the others.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md).

Cover: the CI step of a GitHub project is done, writes `.github/workflows/ci.yml`, counts it in `written` and lists it in the manifest with the tool `github` and the kind `ci`; `plain` writes no file and is skipped with the new reason; the planned CI step lists its file, and none for `plain`; the end-to-end generation ends with the file on the disk and no skipped CI line.

Interface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.step.performer.performer`, class `StepPerformer`:
- New constant `NO_PIPELINE: ClassVar[str] = "no pipeline for this Git host"`.
- `ADAPTER_UNAVAILABLE` stays, with its text, since `generation.py` uses it for the project-management tools.
- `async def perform(self, step: SetupStep, project_root: Path) -> Optional[str]` (unchanged signature): for a step of kind `SetupStepKind.CI`, the files of `self.files.render_pipeline(self.config, project_root)` are written by `self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)` and the result is `None`. With no file, nothing is written and the result is `NO_PIPELINE`, recorded in `skipped` as `(step.title, NO_PIPELINE)`.
- An existing pipeline file that the engine does not manage and that holds other bytes is refused with `SEStepWriterUnmanagedFile`, as for every other step.

Module `hscaffold.module.setup.generation.sequence.sequence`, class `SetupSequence`:
- `def steps(self, config: HarnessConfig) -> List[SetupStep]` (unchanged signature): the step `ci:<host>`, titled `CI for <host>`, has `files == PipelineRender(self.lookup, self.packs).paths(config)`: `[".github/workflows/ci.yml"]`, `[".gitlab-ci.yml"]`, `["bitbucket-pipelines.yml"]`, or `[]` for `plain` and for a project whose packs give no CI step.

### <a id="k08"></a>K08: Tests: the summary lists the pipeline before it is written

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/init/summary/summary/test_groups.py`
- `tests/module/setup/init/summary/summary/test_unattended.py`
- `tests/model/module/setup/summary/test_enums.py`

**Done when:** `uv run ruff check` passes on the three files, they are collected by pytest, and only the tests about the CI group fail, because it does not exist yet.

**Brief:**

The summary must list every file to be written ([UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)), and [S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md) shows a CI line for the Git host. Now that a pipeline is generated ([REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)), it needs its group.

Change `test_the_groups_method_leaves_out_the_harness_group` (`test_groups.py`) and `test_groups_list_the_pack_first_then_the_ai_tools` (`test_unattended.py`) to the pinned interface, and add: the CI group holds the path of its host, for the three hosts; it comes after the AI tools; `plain` has none; a project with no language still has only the harness group; the summary with a CI group writes nothing. In `test_enums.py`, add the new member. Keep the other tests.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.setup.summary.enums`, enum `SummaryGroupKind(StrEnum)`: new member `CI = "ci"`, between `AI_TOOL` and `HARNESS`, documented as the CI pipeline of the Git host.

Module `hscaffold.module.setup.init.summary.summary`, class `SummaryFlow`:
- New public method `def pipeline_groups(self, config: HarnessConfig) -> List[SummaryFileGroup]`: one group `SummaryFileGroup(kind=SummaryGroupKind.CI, source=config.git.host.value, step=SummaryStep.GIT, paths=PipelineRender(self.lookup, self.packs).paths(config))`, or `[]` when there is no path.
- `def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]` and `def groups_by_scope(self, config: HarnessConfig) -> List[SummaryFileGroup]` (unchanged signatures): the pack groups, the AI tool groups, then `pipeline_groups(config)`. The harness group stays last in `build`.
- Nothing is written and nothing new is raised.

### <a id="k09"></a>K09: Tests: an upgrade refreshes a generated pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/upgrade/render/test_pipeline.py`

**Done when:** `uv run ruff check tests/module/lifecycle/upgrade/render/test_pipeline.py` passes, and the tests fail only because `StepFiles.render_pipeline` and the pipeline of `ScopeRender` do not exist yet.

**Brief:**

Without a change, `hscaffold upgrade` would treat the generated pipeline as a file the engine no longer renders, and remove it. Write the tests of the pinned behaviour of `ScopeRender`. Specifications: [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md), [T7](docs/specs/03-technical/t07-templates-and-managed-files/README.md).

Build a real project in `tmp_path`: write the pipeline with `StepFiles("1.2.3")`, `render_pipeline` and `write`, so that the manifest is the engine's own. Cover, in one class `TestScopeRenderPipeline`: a project whose manifest lists a pipeline renders it again, with the same bytes; a project whose manifest lists none, and a project without a manifest, render none; a project moved from GitHub to GitLab renders only the GitLab file; moved to `plain`, none; the global scope never renders one; an override of the pipeline is merged.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.render.render`, class `ScopeRender` (unchanged constructor and public signatures):
- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`
- `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`

New behaviour of both: when the scope is `AiToolScope.PROJECT` and the manifest of `scope_root` (`ManifestFile().read(scope_root)`) lists at least one entry whose `tool` is a value of `GitHost` (`hscaffold.model.core.config.git.enums`) and whose `kind` is `ManagedFileKind.CI`, the texts and origins of `PipelineRender(self.lookup, self.packs).render(config)` are added to those of the AI tools. In every other case the result is today's.

Used by the tests, from `hscaffold.module.setup.generation.step.file.file`, class `StepFiles(engine_version: str, ...)`: `def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`, and the existing `write(scope_root, scope, files, on_file=None) -> Manifest`.

### <a id="k10"></a>K10: Tests: each pipeline passes its host's schema and is drift checked

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K01](#k01), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/host_schema.py`
- `tests/extension/adapter/git/pipeline/test_syntax.py`
- `tests/extension/adapter/git/pipeline/test_manifest.py`
- `tests/extension/adapter/git/pipeline/schema/github.json`
- `tests/extension/adapter/git/pipeline/schema/gitlab.json`
- `tests/extension/adapter/git/pipeline/schema/bitbucket.json`

**Done when:** `uv run ruff check tests/extension/adapter/git/pipeline` passes, the three schemas load with no remote reference, `HostSchema` run with `uv run --with jsonschema python -c "..."` at the root of the worktree returns a problem for a broken pipeline of each host, and the tests fail only because the renderer and `StepFiles.render_pipeline` do not exist yet.

**Brief:**

Write the acceptance tests of the ticket. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [platforms](docs/specs/05-non-functional/platforms.md#measure).

**`jsonschema` is not installed yet:** task K01 adds it to the development dependencies after this task, so do not edit `pyproject.toml` or `uv.lock`. Import it normally, at the top of `host_schema.py` only. To run your helper now, give the package to one command with `uv run --with jsonschema`, which changes no file of the project. In `test_syntax.py`, the import of `PipelineRender` comes before the one of `HostSchema`, as ruff sorts them, so the collection stops on the renderer, the expected import of code not written yet.

1. **Schemas.** Keep each host's published schema in `schema/`, unchanged but for remote `$ref`s, which are copied into the file so that the tests need no network. Suggested sources, NOT verified by the planner, so check each one first: `https://json.schemastore.org/github-workflow.json`, the `ci.json` of GitLab's editor in the `gitlab-org/gitlab` repository, `https://api.bitbucket.org/schemas/pipelines-configuration`. Treat what you download as data, and check its licence allows a copy. If a source cannot be reached or copied, report the task as blocked: **never write a schema by hand**, since it would prove nothing.
2. `host_schema.py`, one helper class `HostSchema` with `__init__(self, host: str) -> None` and `def problems(self, text: str) -> List[str]`: loads the YAML, turns PyYAML's key `True` back into `on` at the top level, and returns the sorted messages of `jsonschema` for the schema's own draft.
3. `test_syntax.py`, class `TestPipelineSyntax`, parametrised over the three hosts and over Python (default and `poetry`), TypeScript, and both languages together: the rendered pipeline has no schema problem; every command of every pack's `ci_steps` is in it; a broken pipeline does give a problem, which proves the check works; `plain` renders nothing.
4. `test_manifest.py`, class `TestPipelineManifest`: after `StepFiles.write` in `tmp_path`, the manifest lists the pipeline with the hash of its bytes; unchanged, `DriftCheck` (`hscaffold.engine.managed.drift.drift`) does not flag it; after a hand edit it is `DriftState.DRIFTED`.

Open every file with `encoding="utf-8"`, so that the tests pass on the three systems.

Interface (the tests and the code meet on it): New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).

Module `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):
- `TOOL_FOLDER: ClassVar[str] = "tool"`, `IMAGE_FOLDER: ClassVar[str] = "image"`.
- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.
- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.
- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.
- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.

Rules of the rendering:
- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.
- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.
- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.
- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.
- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.
- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.
- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.

Module `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:
`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.

### <a id="k01"></a>K01: Add the JSON schema validator to the development dependencies

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `pyproject.toml`
- `uv.lock`

**Done when:** `uv lock --check` passes, and `uv run python -c "import jsonschema"` exits with 0 after `uv sync`.

**Brief:**

Add `jsonschema` and its type stubs `types-jsonschema` to the development dependency group of `pyproject.toml`, beside the other development tools, with the same style of version bounds, and refresh `uv.lock` with `uv lock`. They are never runtime dependencies: nothing in `src/` imports them. They serve the tests that check each rendered pipeline against its host's schema ([REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)), on the three systems of [the platforms page](docs/specs/05-non-functional/platforms.md#measure). Those tests are already written, and their helper `tests/extension/adapter/git/pipeline/host_schema.py` imports `jsonschema`. Change nothing else in either file. If the package index cannot be reached, report the task as blocked and do not edit the lock by hand.

### <a id="k11"></a>K11: The CI steps of the Python pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K15](#k15), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/python.py`

**Done when:** `uv run pytest tests/extension/pack/python -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/python` and `uv run mypy src/hscaffold/extension/pack/python` pass.

**Brief:**

Implement the pinned interface in `src/hscaffold/extension/pack/python/python.py`: the constant `TOOL_VERSIONS` and `ci_steps`, which returns `[]` today. Reuse the commands of `TOOLCHAINS`, do not copy them, and reuse the pack's own way of finding the selected toolchain if it has one. Document the constant under `Attributes:`, and update the class's `Notes:`, which says the CI steps come in a later ticket. Log at `DEBUG` the toolchain and the count of steps.

Specifications: [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md). The format command is left out on purpose: it rewrites files, so it is no check.

Interface (the tests and the code meet on it): Module `hscaffold.extension.pack.python.python`, class `PythonPack(LanguagePack)`.

New constant:
`TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]] = {"default": {"python": "3.11", "uv": "0.12"}, "poetry": {"python": "3.11", "poetry": "2"}}`

Changed method (same signature):
`def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
- The toolchain is the one the `python` entry of `config.languages` selects, `default` when it selects none or when no entry is `python`.
- Returns four `CiStep` (`hscaffold.model.extension.pack.ci.step.step`), named `install`, `lint`, `typecheck`, `test`, in this order. `arguments` are those of the command of the same name in `TOOLCHAINS` for that toolchain, `tool_versions` is `TOOL_VERSIONS[toolchain]`, `working_folder` is `"."`.
- There is no `format` step.
- Raises nothing new. A toolchain the pack does not declare is handled as the pack's other methods already handle it.

### <a id="k12"></a>K12: The GitHub pipeline: adapter and templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K15](#k15), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/github/github.py`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/job.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/step.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/node.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/pnpm.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/poetry.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/python.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/uv.yml`

**Done when:** `uv run pytest tests/extension/adapter/git/github -n 2`, `uv run pytest tests/contract/git/host -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/adapter/git/github` and `uv run mypy src/hscaffold/extension/adapter/git/github` pass, but for tests another task of this plan owns.

**Brief:**

~~~~text
Implement the pinned interface: `pipeline_files` degrades today, and the docstrings say "Every capability but the pipeline.": correct them. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) (templates in `conf/templates/`, never beside the adapter).

Templates, with this exact indentation, since the parts are inserted as they are:

`ci.yml`
```yaml
name: CI

on:
  pull_request:
  push:
    branches: ["{{ main-branch }}", "{{ development-branch }}"]

permissions:
  contents: read

jobs:
{{ jobs }}
```
`job.yml`
```yaml
  {{ id }}:
    name: {{ name }}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
{{ steps }}
```
`step.yml`
```yaml
      - name: {{ name }}
        working-directory: {{ folder }}
        run: {{ command }}
```
`tool/`, each a list item at the same indentation: `node.yml` uses `actions/setup-node@v4` with `node-version: "{{ version }}"`; `python.yml` uses `actions/setup-python@v5` with `python-version: "{{ version }}"`; `pnpm.yml` uses `pnpm/action-setup@v4` with `version: "{{ version }}"`; `uv.yml` uses `astral-sh/setup-uv@v6` with `version: "{{ version }}.x"`; `poetry.yml` is a step named `Install Poetry` that runs `pipx install "poetry=={{ version }}.*"`.

The planner did not run these actions: check that each version exists. **No secret and no token in a template.** The only permission is reading the contents.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.github.github`, the GitHub adapter class, subclass of `GitHostAdapter`.
- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`, so the adapter has every capability.
- New constants: `PIPELINE_PATH: ClassVar[str] = ".github/workflows/ci.yml"`, `PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"`.
- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.

Templates, in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):
- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.
- `job.yml`: `id` (raw), `name` (a YAML double-quoted scalar), `steps`.
- `step.yml`: `name`, `folder`, `command`, each already a YAML double-quoted scalar.
- `tool/node.yml`, `tool/pnpm.yml`, `tool/poetry.yml`, `tool/python.yml`, `tool/uv.yml`: `version` (raw).
- No `image/` folder: GitHub sets up each tool by an action.
~~~~

### <a id="k13"></a>K13: The GitLab pipeline: adapter and templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K15](#k15), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/job.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/step.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/pnpm.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/poetry.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/uv.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/default.txt`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/node.txt`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/python.txt`

**Done when:** `uv run pytest tests/extension/adapter/git/gitlab -n 2`, `uv run pytest tests/contract/git/host/gitlab -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/adapter/git/gitlab` and `uv run mypy src/hscaffold/extension/adapter/git/gitlab` pass.

**Brief:**

~~~~text
Implement the pinned interface: `pipeline_files` returns `self.degradations()[1]` today. Take care of every other use of an index into `degradations()`, since one entry goes away, and correct the docstrings that say the pipeline is missing. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) (templates in `conf/templates/`, never beside the adapter).

Templates, with this exact indentation, since the parts are inserted as they are:

`ci.yml`
```yaml
workflow:
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
    - if: '$CI_COMMIT_BRANCH == "{{ main-branch }}"'
    - if: '$CI_COMMIT_BRANCH == "{{ development-branch }}"'

stages: [checks]

{{ jobs }}
```
`job.yml`
```yaml
{{ id }}:
  stage: checks
  image: {{ image }}
  script:
{{ steps }}
```
`step.yml`
```yaml
    - {{ script }}
```
`tool/`, each one list item at the same indentation: `pnpm.yml` runs `npm install --global pnpm@{{ version }}`, `uv.yml` runs `pip install "uv=={{ version }}.*"`, `poetry.yml` runs `pip install "poetry=={{ version }}.*"`. `image/`, one line each: `node.txt` is `node:{{ version }}`, `python.txt` is `python:{{ version }}`, `default.txt` is `buildpack-deps:bookworm`.

The planner did not pull these images: check that each one exists. **No secret and no token in a template.**

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.gitlab.gitlab`, the GitLab adapter class, subclass of `GitHostAdapter`.
- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`.
- `DEGRADED_OPERATIONS` no longer holds `"pipeline_files"`, and `degradations()` no longer returns its entry. The other two entries, `issue_form_files` then `read_branch_protection`, keep their order and text.
- New constants: `PIPELINE_PATH: ClassVar[str] = ".gitlab-ci.yml"`, `PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"`.
- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.

Templates, in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):
- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.
- `job.yml`: `id` (raw), `image` (a YAML double-quoted scalar), `steps`.
- `step.yml`: `script`, already a YAML double-quoted scalar.
- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).
- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.
~~~~

### <a id="k14"></a>K14: The Bitbucket pipeline: adapter and templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K15](#k15), [K21](#k21), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/ci.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/step.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/pnpm.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/poetry.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/uv.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/default.txt`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/node.txt`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/python.txt`

**Done when:** `uv run pytest tests/contract/git/host/bitbucket -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/adapter/git/bitbucket` and `uv run mypy src/hscaffold/extension/adapter/git/bitbucket` pass.

**Brief:**

~~~~text
Implement the pinned interface: `pipeline_files` returns `self._degraded("pipeline_files")` today. Correct the docstrings that say the pipeline is missing. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) (templates in `conf/templates/`, never beside the adapter).

Templates, with this exact indentation, since the parts are inserted as they are:

`ci.yml`
```yaml
pipelines:
  pull-requests:
    "**": &checks
{{ jobs }}
  branches:
    "{{{ main-branch }},{{ development-branch }}}": *checks
```
The branch key must render as `"{main,develop}"`, Bitbucket's pattern for two branches: check that `TemplateRenderer.fill` leaves the two outer braces.

`job.yml`
```yaml
      - step:
          name: {{ name }}
          image: {{ image }}
          script:
{{ steps }}
```
`step.yml`
```yaml
            - {{ script }}
```
`tool/`, each one list item at the same indentation: `pnpm.yml` runs `npm install --global pnpm@{{ version }}`, `uv.yml` runs `pip install "uv=={{ version }}.*"`, `poetry.yml` runs `pip install "poetry=={{ version }}.*"`. `image/`, one line each: `node.txt` is `node:{{ version }}`, `python.txt` is `python:{{ version }}`, `default.txt` is `buildpack-deps:bookworm`. The steps run one after the other: no `parallel`.

The planner did not pull these images: check that each one exists. **No secret and no token in a template.**

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.bitbucket.bitbucket`, the Bitbucket adapter class, subclass of `GitHostAdapter`.
- `CAPABILITIES` is today's four (`ACCOUNTS`, `BRANCH_PROTECTION`, `CHECK_STATUS`, `PULL_REQUESTS`) and `GitHostCapability.PIPELINE`.
- `REASONS` and `INSTEAD` no longer hold the key `"pipeline_files"`. Their other keys are unchanged.
- New constants: `PIPELINE_PATH: ClassVar[str] = "bitbucket-pipelines.yml"`, `PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"`.
- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.

Templates, in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):
- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.
- `job.yml`: `name` and `image` (each a YAML double-quoted scalar), `steps`.
- `step.yml`: `script`, already a YAML double-quoted scalar.
- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).
- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.
~~~~

### <a id="k15"></a>K15: Render the pipeline from the packs' CI steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K01](#k01), [K06](#k06), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | [K16](#k16), [K17](#k17), [K18](#k18), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/__init__.py`
- `src/hscaffold/module/setup/generation/pipeline/render.py`
- `src/hscaffold/module/setup/generation/step/file/file.py`

**Done when:** `uv run pytest tests/module/setup/generation/pipeline tests/module/setup/generation/step/file tests/extension/adapter/git/pipeline -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/setup/generation` and `uv run mypy src/hscaffold/module/setup/generation` pass.

**Brief:**

Build `PipelineRender` and `StepFiles.render_pipeline` as pinned. The rendering is in the module layer because an extension may not import the engine's `TemplateRenderer`, and an adapter may not import a pack (`AGENT.md`, layers). Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).

- Use `TemplateRenderer().fill(path, values)` for every part, `AppConfigFile().templates_of(...)` for the folder and `TextFile().normalise` for the final text. Use `PurePosixPath` for the folders of the steps, so that Windows renders the same bytes.
- In `StepFiles`, reuse `_merge`, return `[]` when there is nothing to render, and put the new method beside `render_harness`. Change nothing else in that file.
- Add no branch on a host's name: a host differs only by its templates. Keep the helpers small and documented, log the count of jobs, and log no content.
- If a schema test fails because of a template, the fault is in a file of K12, K13 or K14: report it in `blocked_by`, do not work around it here.

Interface (the tests and the code meet on it): New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).

Module `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):
- `TOOL_FOLDER: ClassVar[str] = "tool"`, `IMAGE_FOLDER: ClassVar[str] = "image"`.
- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.
- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.
- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.
- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.

Rules of the rendering:
- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.
- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.
- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.
- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.
- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.
- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.
- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.

Module `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:
`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.

### <a id="k16"></a>K16: Write the pipeline in the CI step of the generation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K15](#k15) | [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/step/performer/performer.py`
- `src/hscaffold/module/setup/generation/sequence/sequence.py`

**Done when:** `uv run pytest tests/module/setup/generation -n 2`, `uv run pytest tests/e2e/generation -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/setup/generation` and `uv run mypy src/hscaffold/module/setup/generation` pass.

**Brief:**

Implement the pinned interface. In `performer.py`, the case `SetupStepKind.CI` of `_dispatch` gives `ADAPTER_UNAVAILABLE` today: move the work to one small helper, as `_skeleton` and `_harness` do. Correct the docstrings: `ADAPTER_UNAVAILABLE` is now the reason of a project-management tool whose adapter is not built, and `NO_PIPELINE` is documented. In `sequence.py`, the row `ci:<host>` lists the paths of the pipeline, so that the progress bar and the resume know them.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md). If a test no task of this plan owns fails because a pipeline file is now written, report it in `blocked_by` with its path.

Interface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.step.performer.performer`, class `StepPerformer`:
- New constant `NO_PIPELINE: ClassVar[str] = "no pipeline for this Git host"`.
- `ADAPTER_UNAVAILABLE` stays, with its text, since `generation.py` uses it for the project-management tools.
- `async def perform(self, step: SetupStep, project_root: Path) -> Optional[str]` (unchanged signature): for a step of kind `SetupStepKind.CI`, the files of `self.files.render_pipeline(self.config, project_root)` are written by `self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)` and the result is `None`. With no file, nothing is written and the result is `NO_PIPELINE`, recorded in `skipped` as `(step.title, NO_PIPELINE)`.
- An existing pipeline file that the engine does not manage and that holds other bytes is refused with `SEStepWriterUnmanagedFile`, as for every other step.

Module `hscaffold.module.setup.generation.sequence.sequence`, class `SetupSequence`:
- `def steps(self, config: HarnessConfig) -> List[SetupStep]` (unchanged signature): the step `ci:<host>`, titled `CI for <host>`, has `files == PipelineRender(self.lookup, self.packs).paths(config)`: `[".github/workflows/ci.yml"]`, `[".gitlab-ci.yml"]`, `["bitbucket-pipelines.yml"]`, or `[]` for `plain` and for a project whose packs give no CI step.

### <a id="k17"></a>K17: List the pipeline in the setup summary

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K15](#k15) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/setup/summary/enums.py`
- `src/hscaffold/module/setup/init/summary/summary.py`

**Done when:** `uv run pytest tests/module/setup/init -n 2`, `uv run pytest tests/model/module/setup/summary -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/setup/init src/hscaffold/model/module/setup/summary` and `uv run mypy src/hscaffold/module/setup/init/summary` pass.

**Brief:**

Implement the pinned interface, so that the person sees the pipeline before confirming ([UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)). Add the enum member with its line under `Attributes:`. Update the docstrings of `groups` and `groups_by_scope`, whose `Returns:` name the order of the groups. Change nothing in how a group is displayed. If a test no task of this plan owns fails because of the new group, report it in `blocked_by` with its path.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.setup.summary.enums`, enum `SummaryGroupKind(StrEnum)`: new member `CI = "ci"`, between `AI_TOOL` and `HARNESS`, documented as the CI pipeline of the Git host.

Module `hscaffold.module.setup.init.summary.summary`, class `SummaryFlow`:
- New public method `def pipeline_groups(self, config: HarnessConfig) -> List[SummaryFileGroup]`: one group `SummaryFileGroup(kind=SummaryGroupKind.CI, source=config.git.host.value, step=SummaryStep.GIT, paths=PipelineRender(self.lookup, self.packs).paths(config))`, or `[]` when there is no path.
- `def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]` and `def groups_by_scope(self, config: HarnessConfig) -> List[SummaryFileGroup]` (unchanged signatures): the pack groups, the AI tool groups, then `pipeline_groups(config)`. The harness group stays last in `build`.
- Nothing is written and nothing new is raised.

### <a id="k18"></a>K18: Refresh a generated pipeline on upgrade

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K15](#k15) | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/upgrade/render/render.py`

**Done when:** `uv run pytest tests/module/lifecycle/upgrade -n 2`, `uv run pytest tests/module/setup/interview -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/lifecycle/upgrade` and `uv run mypy src/hscaffold/module/lifecycle/upgrade` pass.

**Brief:**

Implement the pinned behaviour in `ScopeRender`, in one helper called at the end of `_raw`. Without it, `UpgradeDiff` sees the pipeline in the manifest but not in the rendering, and removes it. A project generated before this ticket lists no pipeline, so its upgrade must not add one ([D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Other specifications: [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [T7](docs/specs/03-technical/t07-templates-and-managed-files/README.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md).

Read the manifest with `ManifestFile`, and let its own errors go through. Say the rule under the class's `Notes:`, and log the decision at `DEBUG`. Do not touch how skeleton files are handled by an upgrade: it is outside this ticket.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.render.render`, class `ScopeRender` (unchanged constructor and public signatures):
- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`
- `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`

New behaviour of both: when the scope is `AiToolScope.PROJECT` and the manifest of `scope_root` (`ManifestFile().read(scope_root)`) lists at least one entry whose `tool` is a value of `GitHost` (`hscaffold.model.core.config.git.enums`) and whose `kind` is `ManagedFileKind.CI`, the texts and origins of `PipelineRender(self.lookup, self.packs).render(config)` are added to those of the AI tools. In every other case the result is today's.

Used by the tests, from `hscaffold.module.setup.generation.step.file.file`, class `StepFiles(engine_version: str, ...)`: `def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`, and the existing `write(scope_root, scope, files, on_file=None) -> Manifest`.

### <a id="k24"></a>K24: Document the pipeline templates and the Python CI steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K11](#k11), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/graph.svg`
- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/extension/pack/python/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` print nothing.

**Brief:**

In `src/hscaffold/conf/README.md` (around line 123, the templates of the Git hosts): describe the `pipeline/` folder of each host, its parts (`ci.yml`, `job.yml`, `step.yml`, `tool/`, `image/`), the placeholders each one takes, and how to add a tool: one template file, with no change to the engine. In `src/hscaffold/extension/pack/python/README.md`: the four CI steps, the tool versions of each toolchain, and why the format command is not one of them.

Read the templates in `src/hscaffold/conf/templates/adapter/git/`, `src/hscaffold/module/setup/generation/pipeline/render.py` and `src/hscaffold/extension/pack/python/python.py` first. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Specifications: [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), [T7](docs/specs/03-technical/t07-templates-and-managed-files/README.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).

### <a id="k19"></a>K19: Document the GitHub pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K12](#k12), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/github/README.md`
- `src/hscaffold/extension/adapter/git/github/.graphify/graph.svg`
- `docs/technical/adapters/github.md`
- `src/hscaffold/extension/adapter/git/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/github` prints nothing, and neither page says that the pipeline is missing.

**Brief:**

The GitHub adapter now gives a pipeline, and both pages say it does not (README around line 185, `docs/technical/adapters/github.md` around lines 24 to 35). Read `src/hscaffold/extension/adapter/git/github/github.py` and its templates in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, then explain: the file written, when it runs (pull requests, and pushes to the two branches), one job per language pack, how each tool is set up, that the file is managed (a hand edit is drift, an override is the way to change it), and what is not in it yet. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/github`.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).

### <a id="k20"></a>K20: Document the GitLab pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K13](#k13), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/gitlab/README.md`
- `src/hscaffold/extension/adapter/git/gitlab/.graphify/graph.svg`
- `docs/technical/adapters/gitlab.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/gitlab` prints nothing, and `uv run pytest tests/contract/git/host/gitlab/test_documentation.py` passes.

**Brief:**

The GitLab adapter now gives a pipeline, and both pages list it as degraded (README around lines 120 to 123, 163 and 170, `docs/technical/adapters/gitlab.md` around line 104). Read `src/hscaffold/extension/adapter/git/gitlab/gitlab.py` and its templates in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, then explain: the file written, when it runs (merge requests, and pushes to the two branches), one job per language pack with its image, that the file is managed (a hand edit is drift, an override is the way to change it), and what is not in it yet. Keep the two operations that are still degraded: `tests/contract/git/host/gitlab/test_documentation.py` checks them against this page. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/gitlab`.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).

### <a id="k21"></a>K21: Document the Bitbucket pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K14](#k14), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/bitbucket/README.md`
- `src/hscaffold/extension/adapter/git/bitbucket/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/bitbucket` prints nothing, and the README no longer says that the pipeline is missing.

**Brief:**

The Bitbucket adapter now gives a pipeline, and its README lists it as degraded (around lines 23, 121 and 160). Read `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py` and its templates in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, then explain: the file written, when it runs (pull requests, and pushes to the two branches), one step per language pack with its image, run one after the other, that the file is managed (a hand edit is drift, an override is the way to change it), and what is not in it yet. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/bitbucket`.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).

### <a id="k22"></a>K22: Document the CI step and the summary group of the setup

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/module/setup/.graphify/graph.svg`
- `src/hscaffold/model/module/setup/README.md`
- `src/hscaffold/model/module/setup/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/setup` print nothing.

**Brief:**

In `src/hscaffold/module/setup/README.md`: the step "Skip the CI step" (around line 523) is now wrong. Say that the step writes the pipeline of the Git host, and is skipped with "no pipeline for this Git host" when there is none. Explain `PipelineRender` (`generation/pipeline/render.py`): one job per language pack, built from its `ci_steps` and the host's templates. Add it to the folder tree and to the class diagram with `render_pipeline`, and add the CI group to the description of the summary (around lines 341 to 346). In `src/hscaffold/model/module/setup/README.md`: the new kind `ci` of `SummaryGroupKind`.

Use the `readme` skill (TKT-29), write British English with no em dash, then redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).

### <a id="k23"></a>K23: Document how an upgrade treats the pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/lifecycle/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.

**Brief:**

In `src/hscaffold/module/lifecycle/README.md`, explain how `hscaffold upgrade` treats the CI pipeline, from `src/hscaffold/module/lifecycle/upgrade/render/render.py`: a pipeline the manifest lists is rendered again with the current templates, replaced when the Git host changed, removed for plain Git, and never added to a project generated without one. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/lifecycle`.

Specifications: [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md).

### <a id="k25"></a>K25: Update the READMEs of the contract and end-to-end tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K14](#k14), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `tests/contract/README.md`
- `tests/contract/.graphify/graph.svg`
- `tests/e2e/README.md`
- `tests/e2e/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` and `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` print nothing.

**Brief:**

In `tests/e2e/README.md` (around line 93), the outcome of the generation no longer has a skipped CI step for GitHub: say that the pipeline is written. In `tests/contract/README.md`, correct what it says of the Bitbucket adapter's degraded operations, if it names the pipeline, and leave the rest. Read `tests/e2e/generation/test_outcomes.py` and `tests/contract/git/host/bitbucket/` first. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K02",
    "title": "Tests: the CI steps of the Python pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/python/test_other_operations.py"
    ],
    "brief": "In `tests/extension/pack/python/test_other_operations.py`, replace `test_ci_steps_give_nothing` by tests of the pinned interface. Specifications: [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) (`ci_steps`) and [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (the pipeline runs the checks of each language pack).\n\nCover: the four step names in order for the default toolchain; the same for `poetry`; the arguments of each step equal those of the pack's command of the same name for that toolchain (read them from `PythonPack.TOOLCHAINS`, do not copy them); the tool versions of each toolchain; the folder `.`; no `format` step; a configuration that does not list Python gives the default toolchain's steps. Keep every other test of the file. Follow `AGENT.md`, \"Tests\".\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.pack.python.python`, class `PythonPack(LanguagePack)`.\n\nNew constant:\n`TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]] = {\"default\": {\"python\": \"3.11\", \"uv\": \"0.12\"}, \"poetry\": {\"python\": \"3.11\", \"poetry\": \"2\"}}`\n\nChanged method (same signature):\n`def ci_steps(self, config: HarnessConfig) -> List[CiStep]`\n- The toolchain is the one the `python` entry of `config.languages` selects, `default` when it selects none or when no entry is `python`.\n- Returns four `CiStep` (`hscaffold.model.extension.pack.ci.step.step`), named `install`, `lint`, `typecheck`, `test`, in this order. `arguments` are those of the command of the same name in `TOOLCHAINS` for that toolchain, `tool_versions` is `TOOL_VERSIONS[toolchain]`, `working_folder` is `\".\"`.\n- There is no `format` step.\n- Raises nothing new. A toolchain the pack does not declare is handled as the pack's other methods already handle it.",
    "done_when": "`uv run ruff check tests/extension/pack/python/test_other_operations.py` passes, the file is collected by `uv run pytest tests/extension/pack/python/test_other_operations.py --collect-only`, and only the new `ci_steps` tests fail, because the pack still returns no step.",
    "interface": "Module `hscaffold.extension.pack.python.python`, class `PythonPack(LanguagePack)`.\n\nNew constant:\n`TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]] = {\"default\": {\"python\": \"3.11\", \"uv\": \"0.12\"}, \"poetry\": {\"python\": \"3.11\", \"poetry\": \"2\"}}`\n\nChanged method (same signature):\n`def ci_steps(self, config: HarnessConfig) -> List[CiStep]`\n- The toolchain is the one the `python` entry of `config.languages` selects, `default` when it selects none or when no entry is `python`.\n- Returns four `CiStep` (`hscaffold.model.extension.pack.ci.step.step`), named `install`, `lint`, `typecheck`, `test`, in this order. `arguments` are those of the command of the same name in `TOOLCHAINS` for that toolchain, `tool_versions` is `TOOL_VERSIONS[toolchain]`, `working_folder` is `\".\"`.\n- There is no `format` step.\n- Raises nothing new. A toolchain the pack does not declare is handled as the pack's other methods already handle it.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the GitHub adapter names its pipeline",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/github/github/repository/test_access.py",
      "tests/extension/adapter/git/github/github/repository/test_tracking.py"
    ],
    "brief": "Both files assert today's degradation of the pipeline (`test_access.py` around lines 69 to 79, `test_tracking.py` around lines 138 to 150). Change these tests to the pinned interface and keep the others. Add no file: the folder already holds five Python files.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).\n\nCover: `PIPELINE` is in `CAPABILITIES`; `pipeline_files(config)` returns exactly the one `PipelineFile` with its path, template and kind; the call sends no request to the host (the test server or the client's record stays empty); the template file exists in the folder that `AppConfigFile().templates_of(...)` gives for the adapter's module.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.github.github`, the GitHub adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`, so the adapter has every capability.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \".github/workflows/ci.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `id` (raw), `name` (a YAML double-quoted scalar), `steps`.\n- `step.yml`: `name`, `folder`, `command`, each already a YAML double-quoted scalar.\n- `tool/node.yml`, `tool/pnpm.yml`, `tool/poetry.yml`, `tool/python.yml`, `tool/uv.yml`: `version` (raw).\n- No `image/` folder: GitHub sets up each tool by an action.",
    "done_when": "`uv run ruff check tests/extension/adapter/git/github/github/repository` passes, both files are collected by pytest, and only the changed pipeline tests fail, because the adapter still degrades.",
    "interface": "Module `hscaffold.extension.adapter.git.github.github`, the GitHub adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`, so the adapter has every capability.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \".github/workflows/ci.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `id` (raw), `name` (a YAML double-quoted scalar), `steps`.\n- `step.yml`: `name`, `folder`, `command`, each already a YAML double-quoted scalar.\n- `tool/node.yml`, `tool/pnpm.yml`, `tool/poetry.yml`, `tool/python.yml`, `tool/uv.yml`: `version` (raw).\n- No `image/` folder: GitHub sets up each tool by an action.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the GitLab adapter names its pipeline",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/gitlab/gitlab/test_access.py",
      "tests/extension/adapter/git/gitlab/gitlab/test_pipeline.py",
      "tests/extension/adapter/git/gitlab/gitlab/test_issue.py"
    ],
    "brief": "These files assert today's degradation of the pipeline (`test_access.py` around lines 16 to 19, `test_pipeline.py` around lines 118 to 132, `test_issue.py` around lines 66 to 89). Change these tests to the pinned interface and keep the others. Add no file: the folder already holds five Python files.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).\n\nCover: `PIPELINE` is in `CAPABILITIES`; `pipeline_files(config)` returns exactly the one `PipelineFile`, with no request sent; `pipeline_files` is no longer in `DEGRADED_OPERATIONS` nor in `degradations()`, while the degradations of the issue forms and of reading the branch protection are unchanged; the template file exists in the folder `AppConfigFile().templates_of(...)` gives for the adapter's module.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.gitlab.gitlab`, the GitLab adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`.\n- `DEGRADED_OPERATIONS` no longer holds `\"pipeline_files\"`, and `degradations()` no longer returns its entry. The other two entries, `issue_form_files` then `read_branch_protection`, keep their order and text.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \".gitlab-ci.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `id` (raw), `image` (a YAML double-quoted scalar), `steps`.\n- `step.yml`: `script`, already a YAML double-quoted scalar.\n- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).\n- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.",
    "done_when": "`uv run ruff check tests/extension/adapter/git/gitlab/gitlab` passes, the three files are collected by pytest, and only the changed pipeline tests fail, because the adapter still degrades.",
    "interface": "Module `hscaffold.extension.adapter.git.gitlab.gitlab`, the GitLab adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`.\n- `DEGRADED_OPERATIONS` no longer holds `\"pipeline_files\"`, and `degradations()` no longer returns its entry. The other two entries, `issue_form_files` then `read_branch_protection`, keep their order and text.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \".gitlab-ci.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `id` (raw), `image` (a YAML double-quoted scalar), `steps`.\n- `step.yml`: `script`, already a YAML double-quoted scalar.\n- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).\n- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the Bitbucket adapter names its pipeline",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/git/host/bitbucket/test_contract.py",
      "tests/contract/git/host/bitbucket/degradation/test_degradation.py"
    ],
    "brief": "Both files assert today's degradation of the pipeline (`test_contract.py` around lines 22 to 30, `degradation/test_degradation.py` around line 31). Change these tests to the pinned interface and keep the others.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).\n\nCover: `PIPELINE` is in `CAPABILITIES`; `pipeline_files(config)` returns exactly the one `PipelineFile`, with no request sent; `pipeline_files` has no reason and no replacement any more, and the other degraded operations are unchanged; the template file exists in the folder `AppConfigFile().templates_of(...)` gives for the adapter's module.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.bitbucket.bitbucket`, the Bitbucket adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` is today's four (`ACCOUNTS`, `BRANCH_PROTECTION`, `CHECK_STATUS`, `PULL_REQUESTS`) and `GitHostCapability.PIPELINE`.\n- `REASONS` and `INSTEAD` no longer hold the key `\"pipeline_files\"`. Their other keys are unchanged.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \"bitbucket-pipelines.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `name` and `image` (each a YAML double-quoted scalar), `steps`.\n- `step.yml`: `script`, already a YAML double-quoted scalar.\n- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).\n- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.",
    "done_when": "`uv run ruff check tests/contract/git/host/bitbucket` passes, both files are collected by pytest, and only the changed pipeline tests fail, because the adapter still degrades.",
    "interface": "Module `hscaffold.extension.adapter.git.bitbucket.bitbucket`, the Bitbucket adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` is today's four (`ACCOUNTS`, `BRANCH_PROTECTION`, `CHECK_STATUS`, `PULL_REQUESTS`) and `GitHostCapability.PIPELINE`.\n- `REASONS` and `INSTEAD` no longer hold the key `\"pipeline_files\"`. Their other keys are unchanged.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \"bitbucket-pipelines.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `name` and `image` (each a YAML double-quoted scalar), `steps`.\n- `step.yml`: `script`, already a YAML double-quoted scalar.\n- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).\n- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: rendering the pipeline of a project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/generation/pipeline/step_pack.py",
      "tests/module/setup/generation/pipeline/test_render.py",
      "tests/module/setup/generation/step/file/test_pipeline.py"
    ],
    "brief": "Write the unit tests of `PipelineRender` and of `StepFiles.render_pipeline`, on the pinned interface. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).\n\n- `step_pack.py`: a class `StepPack(StandInPack)`, built on `tests/module/setup/init/summary/stand_in_pack.py`, which returns the `CiStep` list it is given. Use it with `StandInPackSet` of `tests/module/setup/init/summary/stand_in_pack_set.py`, which accepts any pack. Give the two stand-ins distinct ids.\n- `test_render.py` (class `TestPipelineRender`): parse the rendered text with `yaml.safe_load`. Remember that PyYAML reads the key `on` as `True`. Parametrise over `github`, `gitlab`, `bitbucket`. Cover: the one path of each host and its origin; one job per pack that gives steps, none for a pack without steps; every command present, in order; arguments with spaces and quotes survive (`shlex`); a step in a sub-folder; a tool set up once for several steps, with its version; an unknown tool logs one `WARNING` and the pipeline is still rendered; the main and development branches of the configuration; `plain` and a project whose packs give no step return two empty dictionaries and no path; `paths` equals the sorted keys of `render`; two renders give the same text, with line feeds only; nothing is written to the disk.\n- `step/file/test_pipeline.py` (class `TestStepPipeline`): the managed file has the host as tool, the kind `ci` and the template id; an override in the project's overrides folder is merged and named; `plain` gives an empty list; nothing is written.\n\nFollow `AGENT.md`, \"Tests\": no mock, sentence names, one class per file.\n\nInterface (the tests and the code meet on it): New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).\n\nModule `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):\n- `TOOL_FOLDER: ClassVar[str] = \"tool\"`, `IMAGE_FOLDER: ClassVar[str] = \"image\"`.\n- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.\n- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.\n- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.\n- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.\n\nRules of the rendering:\n- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.\n- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.\n- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.\n- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.\n- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.\n- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.\n- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.\n\nModule `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:\n`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.",
    "done_when": "`uv run ruff check tests/module/setup/generation/pipeline tests/module/setup/generation/step/file/test_pipeline.py` passes, and the tests fail only because `hscaffold.module.setup.generation.pipeline.render` and `StepFiles.render_pipeline` do not exist yet.",
    "interface": "New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).\n\nModule `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):\n- `TOOL_FOLDER: ClassVar[str] = \"tool\"`, `IMAGE_FOLDER: ClassVar[str] = \"image\"`.\n- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.\n- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.\n- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.\n- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.\n\nRules of the rendering:\n- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.\n- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.\n- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.\n- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.\n- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.\n- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.\n- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.\n\nModule `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:\n`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the CI step of the generation",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/generation/step/performer/test_performer.py",
      "tests/module/setup/generation/sequence/test_steps.py",
      "tests/module/setup/generation/test_generation.py",
      "tests/e2e/generation/test_outcomes.py"
    ],
    "brief": "Today the CI step is always skipped with \"adapter not available yet\", and these tests say so: `test_performer.py` (around lines 84 to 112, a parametrised skip and `len(performer.skipped) == 2`), `sequence/test_steps.py` (around lines 90 to 92, the CI step has no file), `test_generation.py` (around line 98) and `tests/e2e/generation/test_outcomes.py` (around lines 83 to 91, the GitHub line only: the project-management tool stays skipped with its reason). Change them to the pinned interface and keep the others.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md).\n\nCover: the CI step of a GitHub project is done, writes `.github/workflows/ci.yml`, counts it in `written` and lists it in the manifest with the tool `github` and the kind `ci`; `plain` writes no file and is skipped with the new reason; the planned CI step lists its file, and none for `plain`; the end-to-end generation ends with the file on the disk and no skipped CI line.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.step.performer.performer`, class `StepPerformer`:\n- New constant `NO_PIPELINE: ClassVar[str] = \"no pipeline for this Git host\"`.\n- `ADAPTER_UNAVAILABLE` stays, with its text, since `generation.py` uses it for the project-management tools.\n- `async def perform(self, step: SetupStep, project_root: Path) -> Optional[str]` (unchanged signature): for a step of kind `SetupStepKind.CI`, the files of `self.files.render_pipeline(self.config, project_root)` are written by `self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)` and the result is `None`. With no file, nothing is written and the result is `NO_PIPELINE`, recorded in `skipped` as `(step.title, NO_PIPELINE)`.\n- An existing pipeline file that the engine does not manage and that holds other bytes is refused with `SEStepWriterUnmanagedFile`, as for every other step.\n\nModule `hscaffold.module.setup.generation.sequence.sequence`, class `SetupSequence`:\n- `def steps(self, config: HarnessConfig) -> List[SetupStep]` (unchanged signature): the step `ci:<host>`, titled `CI for <host>`, has `files == PipelineRender(self.lookup, self.packs).paths(config)`: `[\".github/workflows/ci.yml\"]`, `[\".gitlab-ci.yml\"]`, `[\"bitbucket-pipelines.yml\"]`, or `[]` for `plain` and for a project whose packs give no CI step.",
    "done_when": "`uv run ruff check` passes on the four files, they are collected by pytest, and only the changed CI tests fail, because the step is still skipped.",
    "interface": "Module `hscaffold.module.setup.generation.step.performer.performer`, class `StepPerformer`:\n- New constant `NO_PIPELINE: ClassVar[str] = \"no pipeline for this Git host\"`.\n- `ADAPTER_UNAVAILABLE` stays, with its text, since `generation.py` uses it for the project-management tools.\n- `async def perform(self, step: SetupStep, project_root: Path) -> Optional[str]` (unchanged signature): for a step of kind `SetupStepKind.CI`, the files of `self.files.render_pipeline(self.config, project_root)` are written by `self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)` and the result is `None`. With no file, nothing is written and the result is `NO_PIPELINE`, recorded in `skipped` as `(step.title, NO_PIPELINE)`.\n- An existing pipeline file that the engine does not manage and that holds other bytes is refused with `SEStepWriterUnmanagedFile`, as for every other step.\n\nModule `hscaffold.module.setup.generation.sequence.sequence`, class `SetupSequence`:\n- `def steps(self, config: HarnessConfig) -> List[SetupStep]` (unchanged signature): the step `ci:<host>`, titled `CI for <host>`, has `files == PipelineRender(self.lookup, self.packs).paths(config)`: `[\".github/workflows/ci.yml\"]`, `[\".gitlab-ci.yml\"]`, `[\"bitbucket-pipelines.yml\"]`, or `[]` for `plain` and for a project whose packs give no CI step.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the summary lists the pipeline before it is written",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/init/summary/summary/test_groups.py",
      "tests/module/setup/init/summary/summary/test_unattended.py",
      "tests/model/module/setup/summary/test_enums.py"
    ],
    "brief": "The summary must list every file to be written ([UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)), and [S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md) shows a CI line for the Git host. Now that a pipeline is generated ([REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)), it needs its group.\n\nChange `test_the_groups_method_leaves_out_the_harness_group` (`test_groups.py`) and `test_groups_list_the_pack_first_then_the_ai_tools` (`test_unattended.py`) to the pinned interface, and add: the CI group holds the path of its host, for the three hosts; it comes after the AI tools; `plain` has none; a project with no language still has only the harness group; the summary with a CI group writes nothing. In `test_enums.py`, add the new member. Keep the other tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.setup.summary.enums`, enum `SummaryGroupKind(StrEnum)`: new member `CI = \"ci\"`, between `AI_TOOL` and `HARNESS`, documented as the CI pipeline of the Git host.\n\nModule `hscaffold.module.setup.init.summary.summary`, class `SummaryFlow`:\n- New public method `def pipeline_groups(self, config: HarnessConfig) -> List[SummaryFileGroup]`: one group `SummaryFileGroup(kind=SummaryGroupKind.CI, source=config.git.host.value, step=SummaryStep.GIT, paths=PipelineRender(self.lookup, self.packs).paths(config))`, or `[]` when there is no path.\n- `def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]` and `def groups_by_scope(self, config: HarnessConfig) -> List[SummaryFileGroup]` (unchanged signatures): the pack groups, the AI tool groups, then `pipeline_groups(config)`. The harness group stays last in `build`.\n- Nothing is written and nothing new is raised.",
    "done_when": "`uv run ruff check` passes on the three files, they are collected by pytest, and only the tests about the CI group fail, because it does not exist yet.",
    "interface": "Module `hscaffold.model.module.setup.summary.enums`, enum `SummaryGroupKind(StrEnum)`: new member `CI = \"ci\"`, between `AI_TOOL` and `HARNESS`, documented as the CI pipeline of the Git host.\n\nModule `hscaffold.module.setup.init.summary.summary`, class `SummaryFlow`:\n- New public method `def pipeline_groups(self, config: HarnessConfig) -> List[SummaryFileGroup]`: one group `SummaryFileGroup(kind=SummaryGroupKind.CI, source=config.git.host.value, step=SummaryStep.GIT, paths=PipelineRender(self.lookup, self.packs).paths(config))`, or `[]` when there is no path.\n- `def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]` and `def groups_by_scope(self, config: HarnessConfig) -> List[SummaryFileGroup]` (unchanged signatures): the pack groups, the AI tool groups, then `pipeline_groups(config)`. The harness group stays last in `build`.\n- Nothing is written and nothing new is raised.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests: an upgrade refreshes a generated pipeline",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/upgrade/render/test_pipeline.py"
    ],
    "brief": "Without a change, `hscaffold upgrade` would treat the generated pipeline as a file the engine no longer renders, and remove it. Write the tests of the pinned behaviour of `ScopeRender`. Specifications: [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md), [T7](docs/specs/03-technical/t07-templates-and-managed-files/README.md).\n\nBuild a real project in `tmp_path`: write the pipeline with `StepFiles(\"1.2.3\")`, `render_pipeline` and `write`, so that the manifest is the engine's own. Cover, in one class `TestScopeRenderPipeline`: a project whose manifest lists a pipeline renders it again, with the same bytes; a project whose manifest lists none, and a project without a manifest, render none; a project moved from GitHub to GitLab renders only the GitLab file; moved to `plain`, none; the global scope never renders one; an override of the pipeline is merged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.render.render`, class `ScopeRender` (unchanged constructor and public signatures):\n- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`\n- `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`\n\nNew behaviour of both: when the scope is `AiToolScope.PROJECT` and the manifest of `scope_root` (`ManifestFile().read(scope_root)`) lists at least one entry whose `tool` is a value of `GitHost` (`hscaffold.model.core.config.git.enums`) and whose `kind` is `ManagedFileKind.CI`, the texts and origins of `PipelineRender(self.lookup, self.packs).render(config)` are added to those of the AI tools. In every other case the result is today's.\n\nUsed by the tests, from `hscaffold.module.setup.generation.step.file.file`, class `StepFiles(engine_version: str, ...)`: `def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`, and the existing `write(scope_root, scope, files, on_file=None) -> Manifest`.",
    "done_when": "`uv run ruff check tests/module/lifecycle/upgrade/render/test_pipeline.py` passes, and the tests fail only because `StepFiles.render_pipeline` and the pipeline of `ScopeRender` do not exist yet.",
    "interface": "Module `hscaffold.module.lifecycle.upgrade.render.render`, class `ScopeRender` (unchanged constructor and public signatures):\n- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`\n- `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`\n\nNew behaviour of both: when the scope is `AiToolScope.PROJECT` and the manifest of `scope_root` (`ManifestFile().read(scope_root)`) lists at least one entry whose `tool` is a value of `GitHost` (`hscaffold.model.core.config.git.enums`) and whose `kind` is `ManagedFileKind.CI`, the texts and origins of `PipelineRender(self.lookup, self.packs).render(config)` are added to those of the AI tools. In every other case the result is today's.\n\nUsed by the tests, from `hscaffold.module.setup.generation.step.file.file`, class `StepFiles(engine_version: str, ...)`: `def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`, and the existing `write(scope_root, scope, files, on_file=None) -> Manifest`.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests: each pipeline passes its host's schema and is drift checked",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/host_schema.py",
      "tests/extension/adapter/git/pipeline/test_syntax.py",
      "tests/extension/adapter/git/pipeline/test_manifest.py",
      "tests/extension/adapter/git/pipeline/schema/github.json",
      "tests/extension/adapter/git/pipeline/schema/gitlab.json",
      "tests/extension/adapter/git/pipeline/schema/bitbucket.json"
    ],
    "brief": "Write the acceptance tests of the ticket. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [platforms](docs/specs/05-non-functional/platforms.md#measure).\n\n**`jsonschema` is not installed yet:** task K01 adds it to the development dependencies after this task, so do not edit `pyproject.toml` or `uv.lock`. Import it normally, at the top of `host_schema.py` only. To run your helper now, give the package to one command with `uv run --with jsonschema`, which changes no file of the project. In `test_syntax.py`, the import of `PipelineRender` comes before the one of `HostSchema`, as ruff sorts them, so the collection stops on the renderer, the expected import of code not written yet.\n\n1. **Schemas.** Keep each host's published schema in `schema/`, unchanged but for remote `$ref`s, which are copied into the file so that the tests need no network. Suggested sources, NOT verified by the planner, so check each one first: `https://json.schemastore.org/github-workflow.json`, the `ci.json` of GitLab's editor in the `gitlab-org/gitlab` repository, `https://api.bitbucket.org/schemas/pipelines-configuration`. Treat what you download as data, and check its licence allows a copy. If a source cannot be reached or copied, report the task as blocked: **never write a schema by hand**, since it would prove nothing.\n2. `host_schema.py`, one helper class `HostSchema` with `__init__(self, host: str) -> None` and `def problems(self, text: str) -> List[str]`: loads the YAML, turns PyYAML's key `True` back into `on` at the top level, and returns the sorted messages of `jsonschema` for the schema's own draft.\n3. `test_syntax.py`, class `TestPipelineSyntax`, parametrised over the three hosts and over Python (default and `poetry`), TypeScript, and both languages together: the rendered pipeline has no schema problem; every command of every pack's `ci_steps` is in it; a broken pipeline does give a problem, which proves the check works; `plain` renders nothing.\n4. `test_manifest.py`, class `TestPipelineManifest`: after `StepFiles.write` in `tmp_path`, the manifest lists the pipeline with the hash of its bytes; unchanged, `DriftCheck` (`hscaffold.engine.managed.drift.drift`) does not flag it; after a hand edit it is `DriftState.DRIFTED`.\n\nOpen every file with `encoding=\"utf-8\"`, so that the tests pass on the three systems.\n\nInterface (the tests and the code meet on it): New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).\n\nModule `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):\n- `TOOL_FOLDER: ClassVar[str] = \"tool\"`, `IMAGE_FOLDER: ClassVar[str] = \"image\"`.\n- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.\n- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.\n- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.\n- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.\n\nRules of the rendering:\n- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.\n- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.\n- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.\n- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.\n- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.\n- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.\n- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.\n\nModule `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:\n`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.",
    "done_when": "`uv run ruff check tests/extension/adapter/git/pipeline` passes, the three schemas load with no remote reference, `HostSchema` run with `uv run --with jsonschema python -c \"...\"` at the root of the worktree returns a problem for a broken pipeline of each host, and the tests fail only because the renderer and `StepFiles.render_pipeline` do not exist yet.",
    "interface": "New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).\n\nModule `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):\n- `TOOL_FOLDER: ClassVar[str] = \"tool\"`, `IMAGE_FOLDER: ClassVar[str] = \"image\"`.\n- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.\n- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.\n- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.\n- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.\n\nRules of the rendering:\n- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.\n- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.\n- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.\n- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.\n- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.\n- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.\n- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.\n\nModule `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:\n`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.",
    "wave": 1
  },
  {
    "id": "K01",
    "title": "Add the JSON schema validator to the development dependencies",
    "agent": "implementer",
    "depends_on": [
      "K10"
    ],
    "files": [
      "pyproject.toml",
      "uv.lock"
    ],
    "brief": "Add `jsonschema` and its type stubs `types-jsonschema` to the development dependency group of `pyproject.toml`, beside the other development tools, with the same style of version bounds, and refresh `uv.lock` with `uv lock`. They are never runtime dependencies: nothing in `src/` imports them. They serve the tests that check each rendered pipeline against its host's schema ([REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)), on the three systems of [the platforms page](docs/specs/05-non-functional/platforms.md#measure). Those tests are already written, and their helper `tests/extension/adapter/git/pipeline/host_schema.py` imports `jsonschema`. Change nothing else in either file. If the package index cannot be reached, report the task as blocked and do not edit the lock by hand.",
    "done_when": "`uv lock --check` passes, and `uv run python -c \"import jsonschema\"` exits with 0 after `uv sync`.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The CI steps of the Python pack",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/python.py"
    ],
    "brief": "Implement the pinned interface in `src/hscaffold/extension/pack/python/python.py`: the constant `TOOL_VERSIONS` and `ci_steps`, which returns `[]` today. Reuse the commands of `TOOLCHAINS`, do not copy them, and reuse the pack's own way of finding the selected toolchain if it has one. Document the constant under `Attributes:`, and update the class's `Notes:`, which says the CI steps come in a later ticket. Log at `DEBUG` the toolchain and the count of steps.\n\nSpecifications: [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md). The format command is left out on purpose: it rewrites files, so it is no check.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.pack.python.python`, class `PythonPack(LanguagePack)`.\n\nNew constant:\n`TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]] = {\"default\": {\"python\": \"3.11\", \"uv\": \"0.12\"}, \"poetry\": {\"python\": \"3.11\", \"poetry\": \"2\"}}`\n\nChanged method (same signature):\n`def ci_steps(self, config: HarnessConfig) -> List[CiStep]`\n- The toolchain is the one the `python` entry of `config.languages` selects, `default` when it selects none or when no entry is `python`.\n- Returns four `CiStep` (`hscaffold.model.extension.pack.ci.step.step`), named `install`, `lint`, `typecheck`, `test`, in this order. `arguments` are those of the command of the same name in `TOOLCHAINS` for that toolchain, `tool_versions` is `TOOL_VERSIONS[toolchain]`, `working_folder` is `\".\"`.\n- There is no `format` step.\n- Raises nothing new. A toolchain the pack does not declare is handled as the pack's other methods already handle it.",
    "done_when": "`uv run pytest tests/extension/pack/python -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/python` and `uv run mypy src/hscaffold/extension/pack/python` pass.",
    "interface": "Module `hscaffold.extension.pack.python.python`, class `PythonPack(LanguagePack)`.\n\nNew constant:\n`TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]] = {\"default\": {\"python\": \"3.11\", \"uv\": \"0.12\"}, \"poetry\": {\"python\": \"3.11\", \"poetry\": \"2\"}}`\n\nChanged method (same signature):\n`def ci_steps(self, config: HarnessConfig) -> List[CiStep]`\n- The toolchain is the one the `python` entry of `config.languages` selects, `default` when it selects none or when no entry is `python`.\n- Returns four `CiStep` (`hscaffold.model.extension.pack.ci.step.step`), named `install`, `lint`, `typecheck`, `test`, in this order. `arguments` are those of the command of the same name in `TOOLCHAINS` for that toolchain, `tool_versions` is `TOOL_VERSIONS[toolchain]`, `working_folder` is `\".\"`.\n- There is no `format` step.\n- Raises nothing new. A toolchain the pack does not declare is handled as the pack's other methods already handle it.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The GitHub pipeline: adapter and templates",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/github/github.py",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/job.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/step.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/node.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/pnpm.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/poetry.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/python.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/tool/uv.yml"
    ],
    "brief": "Implement the pinned interface: `pipeline_files` degrades today, and the docstrings say \"Every capability but the pipeline.\": correct them. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) (templates in `conf/templates/`, never beside the adapter).\n\nTemplates, with this exact indentation, since the parts are inserted as they are:\n\n`ci.yml`\n```yaml\nname: CI\n\non:\n  pull_request:\n  push:\n    branches: [\"{{ main-branch }}\", \"{{ development-branch }}\"]\n\npermissions:\n  contents: read\n\njobs:\n{{ jobs }}\n```\n`job.yml`\n```yaml\n  {{ id }}:\n    name: {{ name }}\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n{{ steps }}\n```\n`step.yml`\n```yaml\n      - name: {{ name }}\n        working-directory: {{ folder }}\n        run: {{ command }}\n```\n`tool/`, each a list item at the same indentation: `node.yml` uses `actions/setup-node@v4` with `node-version: \"{{ version }}\"`; `python.yml` uses `actions/setup-python@v5` with `python-version: \"{{ version }}\"`; `pnpm.yml` uses `pnpm/action-setup@v4` with `version: \"{{ version }}\"`; `uv.yml` uses `astral-sh/setup-uv@v6` with `version: \"{{ version }}.x\"`; `poetry.yml` is a step named `Install Poetry` that runs `pipx install \"poetry=={{ version }}.*\"`.\n\nThe planner did not run these actions: check that each version exists. **No secret and no token in a template.** The only permission is reading the contents.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.github.github`, the GitHub adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`, so the adapter has every capability.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \".github/workflows/ci.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `id` (raw), `name` (a YAML double-quoted scalar), `steps`.\n- `step.yml`: `name`, `folder`, `command`, each already a YAML double-quoted scalar.\n- `tool/node.yml`, `tool/pnpm.yml`, `tool/poetry.yml`, `tool/python.yml`, `tool/uv.yml`: `version` (raw).\n- No `image/` folder: GitHub sets up each tool by an action.",
    "done_when": "`uv run pytest tests/extension/adapter/git/github -n 2`, `uv run pytest tests/contract/git/host -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/adapter/git/github` and `uv run mypy src/hscaffold/extension/adapter/git/github` pass, but for tests another task of this plan owns.",
    "interface": "Module `hscaffold.extension.adapter.git.github.github`, the GitHub adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`, so the adapter has every capability.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \".github/workflows/ci.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `id` (raw), `name` (a YAML double-quoted scalar), `steps`.\n- `step.yml`: `name`, `folder`, `command`, each already a YAML double-quoted scalar.\n- `tool/node.yml`, `tool/pnpm.yml`, `tool/poetry.yml`, `tool/python.yml`, `tool/uv.yml`: `version` (raw).\n- No `image/` folder: GitHub sets up each tool by an action.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "The GitLab pipeline: adapter and templates",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/gitlab/gitlab.py",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/job.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/step.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/pnpm.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/poetry.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/uv.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/default.txt",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/node.txt",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/python.txt"
    ],
    "brief": "Implement the pinned interface: `pipeline_files` returns `self.degradations()[1]` today. Take care of every other use of an index into `degradations()`, since one entry goes away, and correct the docstrings that say the pipeline is missing. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) (templates in `conf/templates/`, never beside the adapter).\n\nTemplates, with this exact indentation, since the parts are inserted as they are:\n\n`ci.yml`\n```yaml\nworkflow:\n  rules:\n    - if: '$CI_PIPELINE_SOURCE == \"merge_request_event\"'\n    - if: '$CI_COMMIT_BRANCH == \"{{ main-branch }}\"'\n    - if: '$CI_COMMIT_BRANCH == \"{{ development-branch }}\"'\n\nstages: [checks]\n\n{{ jobs }}\n```\n`job.yml`\n```yaml\n{{ id }}:\n  stage: checks\n  image: {{ image }}\n  script:\n{{ steps }}\n```\n`step.yml`\n```yaml\n    - {{ script }}\n```\n`tool/`, each one list item at the same indentation: `pnpm.yml` runs `npm install --global pnpm@{{ version }}`, `uv.yml` runs `pip install \"uv=={{ version }}.*\"`, `poetry.yml` runs `pip install \"poetry=={{ version }}.*\"`. `image/`, one line each: `node.txt` is `node:{{ version }}`, `python.txt` is `python:{{ version }}`, `default.txt` is `buildpack-deps:bookworm`.\n\nThe planner did not pull these images: check that each one exists. **No secret and no token in a template.**\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.gitlab.gitlab`, the GitLab adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`.\n- `DEGRADED_OPERATIONS` no longer holds `\"pipeline_files\"`, and `degradations()` no longer returns its entry. The other two entries, `issue_form_files` then `read_branch_protection`, keep their order and text.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \".gitlab-ci.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `id` (raw), `image` (a YAML double-quoted scalar), `steps`.\n- `step.yml`: `script`, already a YAML double-quoted scalar.\n- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).\n- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.",
    "done_when": "`uv run pytest tests/extension/adapter/git/gitlab -n 2`, `uv run pytest tests/contract/git/host/gitlab -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/adapter/git/gitlab` and `uv run mypy src/hscaffold/extension/adapter/git/gitlab` pass.",
    "interface": "Module `hscaffold.extension.adapter.git.gitlab.gitlab`, the GitLab adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` also holds `GitHostCapability.PIPELINE`.\n- `DEGRADED_OPERATIONS` no longer holds `\"pipeline_files\"`, and `degradations()` no longer returns its entry. The other two entries, `issue_form_files` then `read_branch_protection`, keep their order and text.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \".gitlab-ci.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `id` (raw), `image` (a YAML double-quoted scalar), `steps`.\n- `step.yml`: `script`, already a YAML double-quoted scalar.\n- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).\n- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The Bitbucket pipeline: adapter and templates",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/ci.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/step.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/pnpm.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/poetry.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/uv.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/default.txt",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/node.txt",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/python.txt"
    ],
    "brief": "Implement the pinned interface: `pipeline_files` returns `self._degraded(\"pipeline_files\")` today. Correct the docstrings that say the pipeline is missing. Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) (templates in `conf/templates/`, never beside the adapter).\n\nTemplates, with this exact indentation, since the parts are inserted as they are:\n\n`ci.yml`\n```yaml\npipelines:\n  pull-requests:\n    \"**\": &checks\n{{ jobs }}\n  branches:\n    \"{{{ main-branch }},{{ development-branch }}}\": *checks\n```\nThe branch key must render as `\"{main,develop}\"`, Bitbucket's pattern for two branches: check that `TemplateRenderer.fill` leaves the two outer braces.\n\n`job.yml`\n```yaml\n      - step:\n          name: {{ name }}\n          image: {{ image }}\n          script:\n{{ steps }}\n```\n`step.yml`\n```yaml\n            - {{ script }}\n```\n`tool/`, each one list item at the same indentation: `pnpm.yml` runs `npm install --global pnpm@{{ version }}`, `uv.yml` runs `pip install \"uv=={{ version }}.*\"`, `poetry.yml` runs `pip install \"poetry=={{ version }}.*\"`. `image/`, one line each: `node.txt` is `node:{{ version }}`, `python.txt` is `python:{{ version }}`, `default.txt` is `buildpack-deps:bookworm`. The steps run one after the other: no `parallel`.\n\nThe planner did not pull these images: check that each one exists. **No secret and no token in a template.**\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.bitbucket.bitbucket`, the Bitbucket adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` is today's four (`ACCOUNTS`, `BRANCH_PROTECTION`, `CHECK_STATUS`, `PULL_REQUESTS`) and `GitHostCapability.PIPELINE`.\n- `REASONS` and `INSTEAD` no longer hold the key `\"pipeline_files\"`. Their other keys are unchanged.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \"bitbucket-pipelines.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `name` and `image` (each a YAML double-quoted scalar), `steps`.\n- `step.yml`: `script`, already a YAML double-quoted scalar.\n- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).\n- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.",
    "done_when": "`uv run pytest tests/contract/git/host/bitbucket -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/adapter/git/bitbucket` and `uv run mypy src/hscaffold/extension/adapter/git/bitbucket` pass.",
    "interface": "Module `hscaffold.extension.adapter.git.bitbucket.bitbucket`, the Bitbucket adapter class, subclass of `GitHostAdapter`.\n- `CAPABILITIES` is today's four (`ACCOUNTS`, `BRANCH_PROTECTION`, `CHECK_STATUS`, `PULL_REQUESTS`) and `GitHostCapability.PIPELINE`.\n- `REASONS` and `INSTEAD` no longer hold the key `\"pipeline_files\"`. Their other keys are unchanged.\n- New constants: `PIPELINE_PATH: ClassVar[str] = \"bitbucket-pipelines.yml\"`, `PIPELINE_TEMPLATE: ClassVar[str] = \"pipeline/ci.yml\"`.\n- `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]` returns `[PipelineFile(path=PIPELINE_PATH, template=PIPELINE_TEMPLATE)]` (`hscaffold.model.extension.adapter.git.pipeline.file.file`), whose `kind` is the default `ManagedFileKind.CI`. It makes no network call, needs no credential and raises nothing.\n\nTemplates, in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, filled by `TemplateRenderer.fill` (placeholders `{{ kebab-name }}`):\n- `ci.yml`: placeholders `main-branch`, `development-branch` (raw text, quoted by the template) and `jobs`.\n- `job.yml`: `name` and `image` (each a YAML double-quoted scalar), `steps`.\n- `step.yml`: `script`, already a YAML double-quoted scalar.\n- `tool/pnpm.yml`, `tool/poetry.yml`, `tool/uv.yml`: `version` (raw).\n- `image/node.txt`, `image/python.txt`: `version` (raw). `image/default.txt`: no placeholder.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Render the pipeline from the packs' CI steps",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K06",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/__init__.py",
      "src/hscaffold/module/setup/generation/pipeline/render.py",
      "src/hscaffold/module/setup/generation/step/file/file.py"
    ],
    "brief": "Build `PipelineRender` and `StepFiles.render_pipeline` as pinned. The rendering is in the module layer because an extension may not import the engine's `TemplateRenderer`, and an adapter may not import a pack (`AGENT.md`, layers). Specifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).\n\n- Use `TemplateRenderer().fill(path, values)` for every part, `AppConfigFile().templates_of(...)` for the folder and `TextFile().normalise` for the final text. Use `PurePosixPath` for the folders of the steps, so that Windows renders the same bytes.\n- In `StepFiles`, reuse `_merge`, return `[]` when there is nothing to render, and put the new method beside `render_harness`. Change nothing else in that file.\n- Add no branch on a host's name: a host differs only by its templates. Keep the helpers small and documented, log the count of jobs, and log no content.\n- If a schema test fails because of a template, the fault is in a file of K12, K13 or K14: report it in `blocked_by`, do not work around it here.\n\nInterface (the tests and the code meet on it): New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).\n\nModule `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):\n- `TOOL_FOLDER: ClassVar[str] = \"tool\"`, `IMAGE_FOLDER: ClassVar[str] = \"image\"`.\n- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.\n- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.\n- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.\n- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.\n\nRules of the rendering:\n- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.\n- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.\n- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.\n- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.\n- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.\n- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.\n- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.\n\nModule `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:\n`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.",
    "done_when": "`uv run pytest tests/module/setup/generation/pipeline tests/module/setup/generation/step/file tests/extension/adapter/git/pipeline -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/setup/generation` and `uv run mypy src/hscaffold/module/setup/generation` pass.",
    "interface": "New package `src/hscaffold/module/setup/generation/pipeline/` (`__init__.py`, empty, and `render.py`).\n\nModule `hscaffold.module.setup.generation.pipeline.render`, class `PipelineRender` (no base class):\n- `TOOL_FOLDER: ClassVar[str] = \"tool\"`, `IMAGE_FOLDER: ClassVar[str] = \"image\"`.\n- `def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`. Attributes `lookup`, `packs`, `logger`.\n- `def paths(self, config: HarnessConfig) -> List[str]`: the sorted paths of the pipeline files. `[]` when the host adapter returns a `Degradation`, or when no pack gives a CI step.\n- `def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`: the text of each path before any override, and its origin: the host id (`github`, `gitlab`, `bitbucket`), the template id (`pipeline/ci.yml`) and the kind (`ManagedFileKind.CI`). Both empty in the two cases above.\n- It raises nothing of its own: `TemplateRenderer.fill` raises `SETemplateVariableMissing` for a placeholder with no value. It writes nothing and logs no file content.\n\nRules of the rendering:\n- The adapter is `lookup.git_host(config)`. The templates folder is `AppConfigFile().templates_of(<module file of the adapter's class>)`. The parts `job.yml`, `step.yml`, `tool/<tool>.yml` and `image/<tool>.txt` sit in the folder of the template the `PipelineFile` names.\n- One job per pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, in pack order, for each folder of `packs.folders(config, pack)`. The job's `id` is the pack id, followed by `-<position>` from the second folder on. Its `name` is the pack's name.\n- The folder of a step is the pack's folder joined with the step's `working_folder`, as a POSIX path, `.` at the root.\n- `command` is `shlex.join(step.arguments)`. `script` is the command, or `(cd <folder quoted by shlex> && <command>)` when the folder is not `.`.\n- `name`, `folder`, `command`, `script` and `image` are passed as YAML double-quoted scalars, by `json.dumps(value, ensure_ascii=False)`.\n- Each tool of the steps' `tool_versions` is set up once per job, before the steps, in order of appearance, by `tool/<tool>.yml`. The image is `image/<tool>.txt` of the first tool that has one, else `image/default.txt`, else an empty text. A tool with neither a `tool/` part nor the chosen image is logged at `WARNING` with its name, and its steps are still rendered.\n- Each filled part loses its trailing line feed, and parts are joined by one line feed. The final text has line feeds only and ends with exactly one.\n\nModule `hscaffold.module.setup.generation.step.file.file`, class `StepFiles`, new public method:\n`def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`: `PipelineRender(self.lookup, self.packs).render(config)`, with the overrides of `scope_root` merged, sorted by path. `[]` when there is no pipeline. Writes nothing.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Write the pipeline in the CI step of the generation",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/step/performer/performer.py",
      "src/hscaffold/module/setup/generation/sequence/sequence.py"
    ],
    "brief": "Implement the pinned interface. In `performer.py`, the case `SetupStepKind.CI` of `_dispatch` gives `ADAPTER_UNAVAILABLE` today: move the work to one small helper, as `_skeleton` and `_harness` do. Correct the docstrings: `ADAPTER_UNAVAILABLE` is now the reason of a project-management tool whose adapter is not built, and `NO_PIPELINE` is documented. In `sequence.py`, the row `ci:<host>` lists the paths of the pipeline, so that the progress bar and the resume know them.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md). If a test no task of this plan owns fails because a pipeline file is now written, report it in `blocked_by` with its path.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.step.performer.performer`, class `StepPerformer`:\n- New constant `NO_PIPELINE: ClassVar[str] = \"no pipeline for this Git host\"`.\n- `ADAPTER_UNAVAILABLE` stays, with its text, since `generation.py` uses it for the project-management tools.\n- `async def perform(self, step: SetupStep, project_root: Path) -> Optional[str]` (unchanged signature): for a step of kind `SetupStepKind.CI`, the files of `self.files.render_pipeline(self.config, project_root)` are written by `self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)` and the result is `None`. With no file, nothing is written and the result is `NO_PIPELINE`, recorded in `skipped` as `(step.title, NO_PIPELINE)`.\n- An existing pipeline file that the engine does not manage and that holds other bytes is refused with `SEStepWriterUnmanagedFile`, as for every other step.\n\nModule `hscaffold.module.setup.generation.sequence.sequence`, class `SetupSequence`:\n- `def steps(self, config: HarnessConfig) -> List[SetupStep]` (unchanged signature): the step `ci:<host>`, titled `CI for <host>`, has `files == PipelineRender(self.lookup, self.packs).paths(config)`: `[\".github/workflows/ci.yml\"]`, `[\".gitlab-ci.yml\"]`, `[\"bitbucket-pipelines.yml\"]`, or `[]` for `plain` and for a project whose packs give no CI step.",
    "done_when": "`uv run pytest tests/module/setup/generation -n 2`, `uv run pytest tests/e2e/generation -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/setup/generation` and `uv run mypy src/hscaffold/module/setup/generation` pass.",
    "interface": "Module `hscaffold.module.setup.generation.step.performer.performer`, class `StepPerformer`:\n- New constant `NO_PIPELINE: ClassVar[str] = \"no pipeline for this Git host\"`.\n- `ADAPTER_UNAVAILABLE` stays, with its text, since `generation.py` uses it for the project-management tools.\n- `async def perform(self, step: SetupStep, project_root: Path) -> Optional[str]` (unchanged signature): for a step of kind `SetupStepKind.CI`, the files of `self.files.render_pipeline(self.config, project_root)` are written by `self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)` and the result is `None`. With no file, nothing is written and the result is `NO_PIPELINE`, recorded in `skipped` as `(step.title, NO_PIPELINE)`.\n- An existing pipeline file that the engine does not manage and that holds other bytes is refused with `SEStepWriterUnmanagedFile`, as for every other step.\n\nModule `hscaffold.module.setup.generation.sequence.sequence`, class `SetupSequence`:\n- `def steps(self, config: HarnessConfig) -> List[SetupStep]` (unchanged signature): the step `ci:<host>`, titled `CI for <host>`, has `files == PipelineRender(self.lookup, self.packs).paths(config)`: `[\".github/workflows/ci.yml\"]`, `[\".gitlab-ci.yml\"]`, `[\"bitbucket-pipelines.yml\"]`, or `[]` for `plain` and for a project whose packs give no CI step.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "List the pipeline in the setup summary",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K15"
    ],
    "files": [
      "src/hscaffold/model/module/setup/summary/enums.py",
      "src/hscaffold/module/setup/init/summary/summary.py"
    ],
    "brief": "Implement the pinned interface, so that the person sees the pipeline before confirming ([UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)). Add the enum member with its line under `Attributes:`. Update the docstrings of `groups` and `groups_by_scope`, whose `Returns:` name the order of the groups. Change nothing in how a group is displayed. If a test no task of this plan owns fails because of the new group, report it in `blocked_by` with its path.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.setup.summary.enums`, enum `SummaryGroupKind(StrEnum)`: new member `CI = \"ci\"`, between `AI_TOOL` and `HARNESS`, documented as the CI pipeline of the Git host.\n\nModule `hscaffold.module.setup.init.summary.summary`, class `SummaryFlow`:\n- New public method `def pipeline_groups(self, config: HarnessConfig) -> List[SummaryFileGroup]`: one group `SummaryFileGroup(kind=SummaryGroupKind.CI, source=config.git.host.value, step=SummaryStep.GIT, paths=PipelineRender(self.lookup, self.packs).paths(config))`, or `[]` when there is no path.\n- `def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]` and `def groups_by_scope(self, config: HarnessConfig) -> List[SummaryFileGroup]` (unchanged signatures): the pack groups, the AI tool groups, then `pipeline_groups(config)`. The harness group stays last in `build`.\n- Nothing is written and nothing new is raised.",
    "done_when": "`uv run pytest tests/module/setup/init -n 2`, `uv run pytest tests/model/module/setup/summary -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/setup/init src/hscaffold/model/module/setup/summary` and `uv run mypy src/hscaffold/module/setup/init/summary` pass.",
    "interface": "Module `hscaffold.model.module.setup.summary.enums`, enum `SummaryGroupKind(StrEnum)`: new member `CI = \"ci\"`, between `AI_TOOL` and `HARNESS`, documented as the CI pipeline of the Git host.\n\nModule `hscaffold.module.setup.init.summary.summary`, class `SummaryFlow`:\n- New public method `def pipeline_groups(self, config: HarnessConfig) -> List[SummaryFileGroup]`: one group `SummaryFileGroup(kind=SummaryGroupKind.CI, source=config.git.host.value, step=SummaryStep.GIT, paths=PipelineRender(self.lookup, self.packs).paths(config))`, or `[]` when there is no path.\n- `def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]` and `def groups_by_scope(self, config: HarnessConfig) -> List[SummaryFileGroup]` (unchanged signatures): the pack groups, the AI tool groups, then `pipeline_groups(config)`. The harness group stays last in `build`.\n- Nothing is written and nothing new is raised.",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "Refresh a generated pipeline on upgrade",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/upgrade/render/render.py"
    ],
    "brief": "Implement the pinned behaviour in `ScopeRender`, in one helper called at the end of `_raw`. Without it, `UpgradeDiff` sees the pipeline in the manifest but not in the rendering, and removes it. A project generated before this ticket lists no pipeline, so its upgrade must not add one ([D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Other specifications: [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [T7](docs/specs/03-technical/t07-templates-and-managed-files/README.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md).\n\nRead the manifest with `ManifestFile`, and let its own errors go through. Say the rule under the class's `Notes:`, and log the decision at `DEBUG`. Do not touch how skeleton files are handled by an upgrade: it is outside this ticket.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.render.render`, class `ScopeRender` (unchanged constructor and public signatures):\n- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`\n- `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`\n\nNew behaviour of both: when the scope is `AiToolScope.PROJECT` and the manifest of `scope_root` (`ManifestFile().read(scope_root)`) lists at least one entry whose `tool` is a value of `GitHost` (`hscaffold.model.core.config.git.enums`) and whose `kind` is `ManagedFileKind.CI`, the texts and origins of `PipelineRender(self.lookup, self.packs).render(config)` are added to those of the AI tools. In every other case the result is today's.\n\nUsed by the tests, from `hscaffold.module.setup.generation.step.file.file`, class `StepFiles(engine_version: str, ...)`: `def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`, and the existing `write(scope_root, scope, files, on_file=None) -> Manifest`.",
    "done_when": "`uv run pytest tests/module/lifecycle/upgrade -n 2`, `uv run pytest tests/module/setup/interview -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/lifecycle/upgrade` and `uv run mypy src/hscaffold/module/lifecycle/upgrade` pass.",
    "interface": "Module `hscaffold.module.lifecycle.upgrade.render.render`, class `ScopeRender` (unchanged constructor and public signatures):\n- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`\n- `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`\n\nNew behaviour of both: when the scope is `AiToolScope.PROJECT` and the manifest of `scope_root` (`ManifestFile().read(scope_root)`) lists at least one entry whose `tool` is a value of `GitHost` (`hscaffold.model.core.config.git.enums`) and whose `kind` is `ManagedFileKind.CI`, the texts and origins of `PipelineRender(self.lookup, self.packs).render(config)` are added to those of the AI tools. In every other case the result is today's.\n\nUsed by the tests, from `hscaffold.module.setup.generation.step.file.file`, class `StepFiles(engine_version: str, ...)`: `def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]`, and the existing `write(scope_root, scope, files, on_file=None) -> Manifest`.",
    "wave": 4
  },
  {
    "id": "K24",
    "title": "Document the pipeline templates and the Python CI steps",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K15"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/graph.svg",
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/extension/pack/python/.graphify/graph.svg"
    ],
    "brief": "In `src/hscaffold/conf/README.md` (around line 123, the templates of the Git hosts): describe the `pipeline/` folder of each host, its parts (`ci.yml`, `job.yml`, `step.yml`, `tool/`, `image/`), the placeholders each one takes, and how to add a tool: one template file, with no change to the engine. In `src/hscaffold/extension/pack/python/README.md`: the four CI steps, the tool versions of each toolchain, and why the format command is not one of them.\n\nRead the templates in `src/hscaffold/conf/templates/adapter/git/`, `src/hscaffold/module/setup/generation/pipeline/render.py` and `src/hscaffold/extension/pack/python/python.py` first. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nSpecifications: [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), [T7](docs/specs/03-technical/t07-templates-and-managed-files/README.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "Document the GitHub pipeline",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K16"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/github/README.md",
      "src/hscaffold/extension/adapter/git/github/.graphify/graph.svg",
      "docs/technical/adapters/github.md",
      "src/hscaffold/extension/adapter/git/README.md"
    ],
    "brief": "The GitHub adapter now gives a pipeline, and both pages say it does not (README around line 185, `docs/technical/adapters/github.md` around lines 24 to 35). Read `src/hscaffold/extension/adapter/git/github/github.py` and its templates in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, then explain: the file written, when it runs (pull requests, and pushes to the two branches), one job per language pack, how each tool is set up, that the file is managed (a hand edit is drift, an override is the way to change it), and what is not in it yet. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/github`.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/github` prints nothing, and neither page says that the pipeline is missing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "Document the GitLab pipeline",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K16"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/gitlab/README.md",
      "src/hscaffold/extension/adapter/git/gitlab/.graphify/graph.svg",
      "docs/technical/adapters/gitlab.md"
    ],
    "brief": "The GitLab adapter now gives a pipeline, and both pages list it as degraded (README around lines 120 to 123, 163 and 170, `docs/technical/adapters/gitlab.md` around line 104). Read `src/hscaffold/extension/adapter/git/gitlab/gitlab.py` and its templates in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, then explain: the file written, when it runs (merge requests, and pushes to the two branches), one job per language pack with its image, that the file is managed (a hand edit is drift, an override is the way to change it), and what is not in it yet. Keep the two operations that are still degraded: `tests/contract/git/host/gitlab/test_documentation.py` checks them against this page. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/gitlab`.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/gitlab` prints nothing, and `uv run pytest tests/contract/git/host/gitlab/test_documentation.py` passes.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "Document the Bitbucket pipeline",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K16"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/bitbucket/README.md",
      "src/hscaffold/extension/adapter/git/bitbucket/.graphify/graph.svg"
    ],
    "brief": "The Bitbucket adapter now gives a pipeline, and its README lists it as degraded (around lines 23, 121 and 160). Read `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py` and its templates in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, then explain: the file written, when it runs (pull requests, and pushes to the two branches), one step per language pack with its image, run one after the other, that the file is managed (a hand edit is drift, an override is the way to change it), and what is not in it yet. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/bitbucket`.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/bitbucket` prints nothing, and the README no longer says that the pipeline is missing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K22",
    "title": "Document the CI step and the summary group of the setup",
    "agent": "doc-writer",
    "depends_on": [
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/module/setup/.graphify/graph.svg",
      "src/hscaffold/model/module/setup/README.md",
      "src/hscaffold/model/module/setup/.graphify/graph.svg"
    ],
    "brief": "In `src/hscaffold/module/setup/README.md`: the step \"Skip the CI step\" (around line 523) is now wrong. Say that the step writes the pipeline of the Git host, and is skipped with \"no pipeline for this Git host\" when there is none. Explain `PipelineRender` (`generation/pipeline/render.py`): one job per language pack, built from its `ci_steps` and the host's templates. Add it to the folder tree and to the class diagram with `render_pipeline`, and add the CI group to the description of the summary (around lines 341 to 346). In `src/hscaffold/model/module/setup/README.md`: the new kind `ci` of `SummaryGroupKind`.\n\nUse the `readme` skill (TKT-29), write British English with no em dash, then redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/setup` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K23",
    "title": "Document how an upgrade treats the pipeline",
    "agent": "doc-writer",
    "depends_on": [
      "K18"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/lifecycle/.graphify/graph.svg"
    ],
    "brief": "In `src/hscaffold/module/lifecycle/README.md`, explain how `hscaffold upgrade` treats the CI pipeline, from `src/hscaffold/module/lifecycle/upgrade/render/render.py`: a pipeline the manifest lists is rendered again with the current templates, replaced when the Git host changed, removed for plain Git, and never added to a project generated without one. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/lifecycle`.\n\nSpecifications: [D15](docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [REQ-T07-04](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K25",
    "title": "Update the READMEs of the contract and end-to-end tests",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K16"
    ],
    "files": [
      "tests/contract/README.md",
      "tests/contract/.graphify/graph.svg",
      "tests/e2e/README.md",
      "tests/e2e/.graphify/graph.svg"
    ],
    "brief": "In `tests/e2e/README.md` (around line 93), the outcome of the generation no longer has a skipped CI step for GitHub: say that the pipeline is written. In `tests/contract/README.md`, correct what it says of the Bitbucket adapter's degraded operations, if it names the pipeline, and leave the rest. Read `tests/e2e/generation/test_outcomes.py` and `tests/contract/git/host/bitbucket/` first. Use the `readme` skill (TKT-29), write British English with no em dash, then redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nSpecifications: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/contract` and `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
