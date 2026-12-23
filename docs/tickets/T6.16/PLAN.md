# 🎫 T6.16: Open pull requests rebased after a merge

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📜 D42](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D56 The engine's data and templates in one conf folder](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)
- [📏 BR-F6-01 Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [GitHub adapter](../../technical/adapters/github.md#ci-pipeline)
- [GitLab adapter](../../technical/adapters/gitlab.md#ci-pipeline)
- [Maintainability](../../specs/05-non-functional/maintainability.md)
- [📌 REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md)
<!-- /ticket:specs -->

## 📑 Summary

T6.16 adds the Proposed key `git.rebase-after-merge` (false by default) to `GitConfig`. When it is true, `PipelineRender` adds one `rebase` job to the CI file of a host whose pipeline template folder holds a `rebase.yml` part. That part goes beside `release.yml` in `src/hscaffold/conf/templates/adapter/git/{github,gitlab}/pipeline/`, as D56 places templates. The job runs once for each push (merge) to the development branch, calls the host's own rebase, skips pull requests that are up to date, comments on conflicting ones and forces nothing. A host with no part (Bitbucket, whose files stay untouched) or with no pipeline (plain) is reported through a WARNING and `PipelineRender.rebase_lack()`, which returns a `Degradation`. With the key false or absent, every rendered file is byte for byte today's. Four test-writer tasks come first, in `tests/model/core/config/git/` and `tests/extension/adapter/git/rebase/`: the key; the render, syntax, manifest and lack checks; and the GitHub and GitLab scripts run against stand-ins. Then four implementer tasks run in a chain: model, renderer, then the two templates side by side. Four doc-writer tasks follow, for the READMEs and the technical pages. Two of those READMEs, `src/hscaffold/conf/README.md` and `src/hscaffold/model/core/config/README.md`, are held by T5.15. The ticket cannot avoid them, because `check_plan.py` requires an owner for each, so T6.16 waits for T5.15 (in review as #494) to merge. This plan is for T6.16 only: the relayed request "claim and plan T3.38, T6.16 and T9.07" was addressed to the coordinator, and nothing was changed for it here.

## 🧐 Assumptions

- `git.rebase-after-merge` is a Proposed key of REQ-T03-06, false by default. The roadmap row lists no model folder, so the ticket adds the key to the configuration of `git` as needed, keeping the Proposed name and default.
- The roadmap row names template folders under `src/hscaffold/extension/adapter/git/{github,gitlab}/templates/rebases/`. The repository layout and D56 put the templates of an adapter in `src/hscaffold/conf/templates/`, so they go there. The exact folder name is set by the plan.
- The specifications do not say how the pull requests are rebased, with which credential of the host, or how a rebased branch is updated. "Nothing is forced" is read as: a pull request with a conflict is left as it is and only reported. The plan uses the least-privilege way and names the token as the host's own secret.
- "The main development branch" is read as `git.development-branch`.
- GitLab has one managed file, `.gitlab-ci.yml`, and the specifications do not say whether the rebase is a job of that file or a separate file. With the key false or absent, the rendered files stay byte for byte as today.
- Which hosts "cannot do it" is not listed. Bitbucket is treated as such, its files unchanged (Proposed in the roadmap row), and plain Git has no pipeline.
- The rebase is one `rebase` job inside each host's existing CI file (`.github/workflows/ci.yml`, `.gitlab-ci.yml`), not a separate file. GitLab runs only one root pipeline file, and keeping both hosts the same lets `PipelineRender` append the job with no branch on a host's name. 'No such workflow exists' (REQ-T03-06 criterion 9) is read as: no rebase job is rendered, and every file is byte for byte today's.
- The templates go in `src/hscaffold/conf/templates/adapter/git/{github,gitlab}/pipeline/rebase.yml`, beside `release.yml`, as D56 and the repository layout say. They do not go in the roadmap row's `src/hscaffold/extension/adapter/git/<host>/templates/rebases/`, which the data-placement rule refuses and which would be a plural folder name.
- One run per merge: the job runs only on a push to `git.development-branch`, which is what a merge produces. It is one job with no matrix, and on GitHub it has a concurrency group `rebase-<branch>` that does not cancel a run in progress. The release job never waits for it. On GitLab it is in the built-in `.post` stage with `needs: []`, so `stages:` is unchanged.
- Least privilege on GitHub: the job has `permissions: contents: write, pull-requests: write` and the token `${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}`. A branch updated with `GITHUB_TOKEN` starts no new checks, so a project that needs them sets `REBASE_TOKEN`; the docs say this. On GitLab the job token cannot rebase, so the job names the CI/CD variable `REBASE_TOKEN`, as the release job names `RELEASE_TOKEN`.
- The host's own server-side rebase is used (`gh pr update-branch --rebase`, GitLab `PUT /merge_requests/:iid/rebase`). The job never runs `git push` or `--force`. 'Up to date' is GitHub's compare `behind_by == 0` and GitLab's `diverged_commits_count == 0`. A conflict is GitHub `mergeable == CONFLICTING` or GitLab `has_conflicts`, or a refused rebase. Each is reported as a comment or note on the pull request and left as it is.
- 'A host that cannot rebase reports the lack' is met by a WARNING log while rendering and by the new `PipelineRender.rebase_lack(config)`, which returns a `Degradation`. This applies to Bitbucket, whose host files and templates stay unchanged, and to plain Git, which has no pipeline. The output of `init`, `upgrade` and `doctor` is not changed, since the specifications do not say where the lack is shown.
- `git.rebase-after-merge` is a strict bool, false by default. It is left out of a dump when false, so a harness.yaml without it is written back unchanged (NFR-MAINT-10). It is not added to the setup interview in `src/hscaffold/conf/app.yaml` or to `docs/technical/configuration.md`: both are held by T5.15, and the ticket does not ask for them.
- `check_plan.py` requires an owner for the README of every non-container folder the plan changes. That includes `src/hscaffold/conf/README.md` and `src/hscaffold/model/core/config/README.md`, which T5.15 holds (committed, in review as #494). They are given to the doc-writer tasks K10 and K09, so T6.16 starts once T5.15 has merged. The key in `GitConfig` and the templates in `conf/` leave no way to plan around these two files.
- The GitLab job uses the image `python:3.13-slim` and a standard-library Python script, so that it needs no `jq` or `curl`. The tests run the rendered scripts with `bash` against a stand-in `gh` and a stand-in local GitLab HTTP server, and they are skipped where `bash` is missing.
- The relayed request 'Yes, claim and plan T3.38, T6.16 and T9.07' was addressed to the coordinator. This plan covers T6.16 only and changes nothing for the other two tickets (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04) | 4 of 4 |
| 2 | [K05](#k05) | 1 of 1 |
| 3 | [K06](#k06), [K09](#k09) | 2 of 2 |
| 4 | [K07](#k07), [K08](#k08) | 2 of 2 |
| 5 | [K10](#k10), [K11](#k11), [K12](#k12) | 3 of 3 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the git.rebase-after-merge key of GitConfig | 🧪 test-writer | none | [K05](#k05) |
| 1 | [K02](#k02) Tests of the rendered rebase job: render, syntax, no secret, manifest, drift and lack | 🧪 test-writer | none | [K06](#k06), [K07](#k07), [K08](#k08) |
| 1 | [K03](#k03) Tests running the rendered GitHub rebase script against a stand-in gh | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K04](#k04) Tests running the rendered GitLab rebase script against a stand-in GitLab API | 🧪 test-writer | none | [K08](#k08) |
| 2 | [K05](#k05) The git.rebase-after-merge key in GitConfig | 🐍 implementer | [K01](#k01) | [K06](#k06), [K09](#k09) |
| 3 | [K06](#k06) PipelineRender appends the rebase job and reports a host that cannot rebase | 🐍 implementer | [K02](#k02), [K05](#k05) | [K07](#k07), [K08](#k08), [K10](#k10) |
| 3 | [K09](#k09) README of model/core/config: the git.rebase-after-merge key | 📝 doc-writer | [K05](#k05) | none |
| 4 | [K07](#k07) GitHub rebase job template | 🐍 implementer | [K02](#k02), [K03](#k03), [K06](#k06) | [K10](#k10), [K11](#k11), [K12](#k12) |
| 4 | [K08](#k08) GitLab rebase job template | 🐍 implementer | [K02](#k02), [K04](#k04), [K06](#k06) | [K10](#k10), [K11](#k11), [K12](#k12) |
| 5 | [K10](#k10) READMEs of module/setup and conf: the rebase job and its templates | 📝 doc-writer | [K06](#k06), [K07](#k07), [K08](#k08) | none |
| 5 | [K11](#k11) Technical pages of the GitHub and GitLab adapters: the rebase after a merge | 📝 doc-writer | [K07](#k07), [K08](#k08) | none |
| 5 | [K12](#k12) READMEs of the GitHub, GitLab and Bitbucket adapters: the rebase after a merge | 📝 doc-writer | [K07](#k07), [K08](#k08) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the git.rebase-after-merge key of GitConfig"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the rendered rebase job: render, syntax, no secret, manifest, drift and lack"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests running the rendered GitHub rebase script against a stand-in gh"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests running the rendered GitLab rebase script against a stand-in GitLab API"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K05["K05 · 🐍 implementer<br/>The git.rebase-after-merge key in GitConfig"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K06["K06 · 🐍 implementer<br/>PipelineRender appends the rebase job and reports a host that cannot rebase"]:::implementer
    K09["K09 · 📝 doc-writer<br/>README of model/core/config: the git.rebase-after-merge key"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K07["K07 · 🐍 implementer<br/>GitHub rebase job template"]:::implementer
    K08["K08 · 🐍 implementer<br/>GitLab rebase job template"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K10["K10 · 📝 doc-writer<br/>READMEs of module/setup and conf: the rebase job and its templates"]:::doc_writer
    K11["K11 · 📝 doc-writer<br/>Technical pages of the GitHub and GitLab adapters: the rebase after a merge"]:::doc_writer
    K12["K12 · 📝 doc-writer<br/>READMEs of the GitHub, GitLab and Bitbucket adapters: the rebase after a merge"]:::doc_writer
  end
  K01 --> K05
  K02 --> K06
  K05 --> K06
  K05 --> K09
  K02 --> K07
  K03 --> K07
  K06 --> K07
  K02 --> K08
  K04 --> K08
  K06 --> K08
  K06 --> K10
  K07 --> K10
  K08 --> K10
  K07 --> K11
  K08 --> K11
  K07 --> K12
  K08 --> K12
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the git.rebase-after-merge key of GitConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/git/test_config.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/core/config/git/test_config.py` loads; the only collection error allowed is the import of `SEGitConfigInvalidRebaseAfterMerge`, which the pinned interface names and K05 writes. `uv run pytest tests/convention -n 2` passes on the file.

**Brief:**

Extend `TestGitConfig` in `tests/model/core/config/git/test_config.py` with the new Proposed key `git.rebase-after-merge`. It is false by default, and every new key is optional and keeps today's behaviour. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 8 and 9), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [NFR-MAINT-10 in maintainability](docs/specs/05-non-functional/maintainability.md).

Add or extend these tests, keeping the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`):
- the default is `rebase_after_merge is False`, read from `{"host": "github"}`;
- `{"host": "gitlab", "rebase-after-merge": True}` gives `True`, and `False` gives `False`;
- `None` becomes `False`;
- `"true"`, `"yes"`, `1`, `0`, `""`, `[True]` and `{}` each raise `SEGitConfigInvalidRebaseAfterMerge`. The error's `.cause` holds `git.rebase-after-merge` and the value's repr, and `.action` holds `true or false`;
- `SEGitConfigInvalidRebaseAfterMerge` is a subclass of `SEInvalidGitConfigException`;
- round trip: `GitConfig.model_validate({"host": "github"}).model_dump()` has no `rebase-after-merge` key (a harness.yaml written without it comes back unchanged), a config with the key true dumps `"rebase-after-merge": True`, and re-validating that dump gives an equal model.

Import the exception from the package `hscaffold.model.core.config.git.exception`. Use `pytest.mark.parametrize` for the bad values. Do not use `unittest.mock`. Follow AGENT.md, "Tests". Change no other test of the file.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.git.config`:
- `class GitConfig(HarnessSection)`: existing (T4.07, T6.04). Every existing field, validator and the serializer keep their names and behaviour.
  - New field `rebase_after_merge: bool = Field(default=False, description="Whether the generated pipeline rebases every open pull request onto the development branch after a merge.")`. Its YAML key is `rebase-after-merge`, through `HarnessSection`'s alias generator (`git.rebase-after-merge`).
  - New validator `@field_validator("rebase_after_merge", mode="before") def validate_rebase_after_merge(cls, value: JsonValue) -> bool`. `None` gives `False`, and a real `bool` gives itself. Anything else (strings, ints including 0 and 1, lists, mappings) raises `SEGitConfigInvalidRebaseAfterMerge(cause, action)`, with cause `f"Invalid git.rebase-after-merge: {value!r}."` and action `"Give true or false."`.
  - The serializer `serialize_without_absent_pipeline(self, handler: Callable[[GitConfig], Dict[str, JsonValue]]) -> Dict[str, JsonValue]` keeps its name and signature. It also leaves out the `rebase-after-merge` key when `rebase_after_merge` is `False`, so `model_dump()` of a config read without the key equals today's dump. When the value is `True`, the dump holds `"rebase-after-merge": True`.

Module `hscaffold.model.core.config.git.exception.git_config_exceptions`:
- `class SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException)`. Its constructor is the one of the other `SEGitConfigInvalid*` exceptions, `(cause: str, action: str)`, and it exposes `.cause` and `.action`. Docstring: `Exception raised when an invalid ``rebase-after-merge`` is provided.`

Package `hscaffold.model.core.config.git.exception` re-exports `SEGitConfigInvalidRebaseAfterMerge` in its sorted `__all__`.

### <a id="k02"></a>K02: Tests of the rendered rebase job: render, syntax, no secret, manifest, drift and lack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06), [K07](#k07), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/rebase/helpers.py`
- `tests/extension/adapter/git/rebase/test_render.py`
- `tests/extension/adapter/git/rebase/test_syntax.py`
- `tests/extension/adapter/git/rebase/test_manifest.py`
- `tests/extension/adapter/git/rebase/test_lack.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/rebase/helpers.py tests/extension/adapter/git/rebase/test_render.py tests/extension/adapter/git/rebase/test_syntax.py tests/extension/adapter/git/rebase/test_manifest.py tests/extension/adapter/git/rebase/test_lack.py` loads with no collection error, and `uv run pytest tests/convention -n 2` passes on the files.

**Brief:**

Write the tests of the rebase job rendered into each host's CI file, in `tests/extension/adapter/git/rebase/`. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 4, 5, 7, 8 and 9), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md). Technical pages: [GitHub adapter](docs/technical/adapters/github.md), [GitLab adapter](docs/technical/adapters/gitlab.md).

- `helpers.py`: a function `config_of(host: str, rebase: Optional[bool] = None, languages: Optional[List[str]] = None, development_branch: str = "develop") -> HarnessConfig`. It builds the config the way `tests/extension/adapter/git/pipeline/test_manifest.py` does (`project`, `languages` defaulting to `["python"]`, `git`, `project-management: none`, `ai-tools` claude-code at project scope). It sets `git.rebase-after-merge` only when `rebase` is not `None`.
- `test_render.py`, `TestRebaseRender`. Parametrise the host as `github` and `gitlab`, with those ids, so that `-k github` and `-k gitlab` select them.
  - With the key true, the CI file is still the only path (`.github/workflows/ci.yml` or `.gitlab-ci.yml`).
  - With the key true, the parsed YAML has exactly one `rebase` job (`jobs.rebase` on GitHub, top-level `rebase` on GitLab), with no `strategy` or matrix.
  - With the key true, the job runs only on a push to the development branch. Check it with a custom branch (`development_branch="dev/next"`): the GitHub `if` holds `push` and `refs/heads/dev/next`, and the GitLab `rules[0].if` holds `push` and `dev/next`.
  - The release job's `needs` never names `rebase`.
  - With the key false and with the key absent, for every host (`github`, `gitlab`, `bitbucket`) and for languages `["python"]`, `["typescript"]` and `["python", "typescript"]`, the rendered texts and origins are equal to each other. They hold no `rebase` job.
- `test_syntax.py`, `TestRebaseSyntax`. Parametrise the host as above. With the key true, `HostSchema(host).problems(text) == []`, with `HostSchema` of `tests.extension.adapter.git.pipeline.host_schema`. The text holds no secret: no `ghp_`, `github_pat_`, `glpat-` or `oauth2:` literal. The GitHub job's env `GH_TOKEN` is exactly `${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}`. The GitLab job script reads `REBASE_TOKEN` from the environment. No `--force` appears in the job.
- `test_manifest.py`, `TestRebaseManifest`. Parametrise the host as above. With the key true, write the files the way `tests/extension/adapter/git/pipeline/test_manifest.py` does (`StepFiles("0.1.0").render_pipeline(config, root)`, then `.write(root, AiToolScope.PROJECT, files)`). The manifest lists the CI file with `TextFile().digest` of its bytes. `DriftCheck(root, listed).check().findings == []`. After a hand edit of one line of the rebase job, the finding is `(path, DriftState.DRIFTED)`.
- `test_lack.py`, `TestRebaseLack`:
  - With the key true on `bitbucket`, `PipelineRender().rebase_lack(config)` is a `Degradation` with `operation == "rebase-after-merge"` and the development branch in `instead`. A WARNING record from the logger `hscaffold.module.setup.generation.pipeline.render` is caught with `caplog`. The rendered Bitbucket text equals the render with the key false.
  - On `plain`, the lack is a `Degradation` too and `render` gives `({}, {})`.
  - With the key false or absent, `rebase_lack` is `None` on every host.
  - With the key true, it is `None` on `github` and `gitlab` (this part passes once K07 and K08 add the templates).

Use real renders, not `unittest.mock`. Parse with `yaml.safe_load`. Follow AGENT.md, "Tests". The folder holds 5 Python files, the limit, so add no other file.

Interface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.pipeline.render`:
- `class PipelineRender`: existing. These keep their signatures: `__init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, `paths(self, config: HarnessConfig) -> List[str]`, and `render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`.
  - New `REBASE_PART: ClassVar[str] = "rebase.yml"`: the part, in the folder of the pipeline template (`src/hscaffold/conf/templates/adapter/git/<host>/pipeline/`, beside `release.yml`), that holds the rebase job.
  - New `REBASE_OPERATION: ClassVar[str] = "rebase-after-merge"`: the operation the `Degradation` names.
  - New private `_rebase(self, config: HarnessConfig, parts: Path) -> str`. It gives `""` when `config.git.rebase_after_merge` is `False`. When the key is true and `parts / REBASE_PART` is missing, it gives `""` and logs a WARNING. Otherwise it gives `TemplateRenderer().fill` of the part with `{"development-branch": config.git.development_branch, "main-branch": config.git.main_branch}`, with trailing line feeds removed.
  - `render()`: a non-empty rebase job is appended after every pack job and project job, to the value of the `jobs` placeholder only. The release job's `needs` are computed from the jobs without it, so the release never waits for the rebase. An empty rebase adds nothing, not even a line feed, so with the key false or absent every host's text is byte for byte today's.
  - New public `rebase_lack(self, config: HarnessConfig) -> Optional[Degradation]`. It gives `None` when `config.git.rebase_after_merge` is `False`, or when the configured host gives pipeline files and its pipeline template folder holds `REBASE_PART`. Otherwise it logs a WARNING and returns `Degradation(operation="rebase-after-merge", reason=<one sentence naming the host's DISPLAY_NAME that says it cannot rebase the open pull requests after a merge>, instead=<one sentence that says a person rebases the open pull requests onto <development-branch> after each merge>)`. It never raises, and it has no branch on a host's name.

Model `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation(operation: str, reason: str, instead: str, off: bool = False)`, existing.

Rendered shape with the key true:
- github: the only path is `.github/workflows/ci.yml`. In `yaml.safe_load(text)["jobs"]["rebase"]`: `if: "github.event_name == 'push' && github.ref == 'refs/heads/<D>'"`, `runs-on: ubuntu-latest`, `concurrency: {group: "rebase-<D>", cancel-in-progress: false}`, `permissions: {contents: write, pull-requests: write}`, and `env: {GH_TOKEN: "${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}", GH_REPO: "${{ github.repository }}", BASE: "<D>"}`. It has no `needs` and no `strategy`, and exactly one step with `run`.
- gitlab: the only path is `.gitlab-ci.yml`. In `yaml.safe_load(text)["rebase"]`: `stage: ".post"`, `image: "python:3.13-slim"`, `needs: []`, `rules: [{if: '$CI_PIPELINE_SOURCE == "push" && $CI_COMMIT_BRANCH == "<D>"'}]`, and `variables: {BASE: "<D>", GIT_STRATEGY: "none"}`. `script` is a list of strings that reads `REBASE_TOKEN` from the environment. `stages:` is unchanged.
- bitbucket and plain: the text is the same as with the key false (plain renders `({}, {})`), and `rebase_lack` gives the `Degradation`.

&lt;D> is `config.git.development_branch`.

### <a id="k03"></a>K03: Tests running the rendered GitHub rebase script against a stand-in gh

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/rebase/run/test_github.py`
- `tests/extension/adapter/git/rebase/run/stand_in_gh.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/rebase/run/test_github.py tests/extension/adapter/git/rebase/run/stand_in_gh.py` loads with no collection error, and `uv run pytest tests/convention -n 2` passes on the files.

**Brief:**

Prove that the rendered GitHub rebase job works, in one run for the merge: it rebases the open pull requests that are behind, skips the ones up to date and reports a conflict without forcing anything. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criterion 8), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md). Technical page: [GitHub adapter](docs/technical/adapters/github.md#ci-pipeline). The ticket's acceptance criteria 1 to 3 are in `docs/tickets/T6.16/TICKET.md`.

- `stand_in_gh.py`: one class `StandInGhCli`. Built with a folder and a list of pull requests (`number`, `sha`, `mergeable` of `MERGEABLE`, `CONFLICTING` or `UNKNOWN`, `behind_by`, `update_fails`), it writes an executable `gh` in that folder: a Python script whose shebang is `sys.executable`. The script reads its state from a JSON file and appends each argv as one JSON line to a log file. It answers the four calls of the interface and ignores `--jq`, printing what the jq expression would print. `update-branch` of a pull request with `update_fails` exits 1. Any other call exits 2. The class exposes `calls() -> List[List[str]]`, which reads the log.
- `test_github.py`: one class `TestGitHubRebaseRun`. Render with `PipelineRender().render(config)` for host `github`, `git.rebase-after-merge: true` and `development-branch` `develop`. Take the one step's `run` of `jobs.rebase` and the job's `env`, replace the `${{ ... }}` values with test values (`GH_TOKEN=stand-in`, `GH_REPO=acme/demo`, keeping `BASE`), and run it with `bash -e -c` and the stand-in folder first on `PATH`. Skip when `shutil.which("bash")` is `None`. Tests:
  - two open pull requests that are behind give two `gh pr update-branch <n> --repo acme/demo --rebase` calls in this one run, and the run exits 0;
  - one that is up to date (`behind_by` 0) gets no `update-branch` and no `comment`;
  - a `CONFLICTING` one gets one `gh pr comment <n> --repo acme/demo --body <text>`, whose text holds `conflicts with` and `develop`, and no `update-branch`;
  - an `update_fails` one gets the same comment, and the next pull request is still handled;
  - the script holds no `git` command and no `--force`.

Use no `unittest.mock`, and no async test. Follow AGENT.md, "Tests", and see how other `stand_in_*.py` files of `tests/` are written.

Interface (the tests and the code meet on it): Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: github` and `git.rebase-after-merge: true`, `texts[".github/workflows/ci.yml"]` holds the job `jobs.rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`. That template is a job indented two spaces under `jobs:`, like `pipeline/release.yml`, with the placeholder `{{ development-branch }}` (&lt;D>).

Rendered job, `yaml.safe_load(text)["jobs"]["rebase"]`:
- `if: "github.event_name == 'push' && github.ref == 'refs/heads/<D>'"`
- `runs-on: ubuntu-latest`
- `concurrency: {group: "rebase-<D>", cancel-in-progress: false}`
- `permissions: {contents: write, pull-requests: write}`
- `env: {GH_TOKEN: "${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}", GH_REPO: "${{ github.repository }}", BASE: "<D>"}`
- no `needs`, no `strategy`; `steps` is exactly one step with a `name` and a `run`, and no `uses`.

Script contract. The `run` is bash, run with `-e`. It reads only `GH_REPO`, `BASE` and `gh` on `PATH`, and holds no `git` command and no `--force`.
1. `gh pr list --repo "$GH_REPO" --base "$BASE" --state open --limit 1000 --json number,headRefOid,mergeable --jq '.[] | "\(.number) \(.headRefOid) \(.mergeable)"'` prints one line `<number> <sha> <MERGEABLE|CONFLICTING|UNKNOWN>` for each open pull request.
2. For a `CONFLICTING` one, the script calls `gh pr comment <number> --repo "$GH_REPO" --body "<text>"`, where the text holds `conflicts with` and the value of `$BASE` and asks a person to rebase it. Nothing else is called for it.
3. Otherwise, `gh api "repos/$GH_REPO/compare/$BASE...<sha>" --jq .behind_by` prints an integer.
   - `0`: the pull request is skipped and the script prints a line holding `skipped` and the number, with no further call for it.
   - Above `0`: the script calls `gh pr update-branch <number> --repo "$GH_REPO" --rebase`. If that exits non-zero, it calls the comment of step 2.
4. The script never stops at one pull request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.

### <a id="k04"></a>K04: Tests running the rendered GitLab rebase script against a stand-in GitLab API

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/rebase/run/test_gitlab.py`
- `tests/extension/adapter/git/rebase/run/stand_in_gitlab.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/rebase/run/test_gitlab.py tests/extension/adapter/git/rebase/run/stand_in_gitlab.py` loads with no collection error, and `uv run pytest tests/convention -n 2` passes on the files.

**Brief:**

Prove that the rendered GitLab rebase job works, in one run for the merge: it rebases the open merge requests that are behind, skips the ones up to date and reports a conflict without forcing anything. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criterion 8), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md). Technical page: [GitLab adapter](docs/technical/adapters/gitlab.md#ci-pipeline). The ticket's acceptance criteria 1 to 3 are in `docs/tickets/T6.16/TICKET.md`.

- `stand_in_gitlab.py`: one class `StandInGitLabServer`. It is a real local HTTP server on `127.0.0.1` with port 0, serving the endpoints of the interface from a list of merge requests (`iid`, `has_conflicts`, `diverged_commits_count`, `rebase_fails`). It records each request as (method, path with query, `PRIVATE-TOKEN` header, JSON body or `None`). `PUT .../rebase` answers 202 `{"rebase_in_progress": true}`, or 403 when `rebase_fails`. `POST .../notes` answers 201. An unknown path answers 404. Follow how the stand-in servers of `tests/extension/adapter/git/gitlab/client/conftest.py` and `tests/module/adoption/capture/browser/stand_in_site.py` are built and stopped, and keep to the lifecycle convention tests.
- `test_gitlab.py`: one class `TestGitLabRebaseRun`. Render with `PipelineRender().render(config)` for host `gitlab`, `git.rebase-after-merge: true` and `development-branch` `develop`. Take `yaml.safe_load(text)["rebase"]`, join its `script` with line feeds, and run it with `bash -e -c`. The environment is the job's `variables` plus `CI_API_V4_URL=http://127.0.0.1:<port>/api/v4`, `CI_PROJECT_ID=7` and `REBASE_TOKEN=stand-in`. Put a folder first on `PATH` that holds a `python3` link to `sys.executable`. Skip when `shutil.which("bash")` is `None`. Tests:
  - two merge requests that are behind give two `PUT /api/v4/projects/7/merge_requests/<iid>/rebase` in this one run, and the run exits 0;
  - one with `diverged_commits_count` 0 gets no rebase and no note;
  - one with `has_conflicts` gets one `POST .../merge_requests/<iid>/notes`, whose JSON `body` holds `conflicts with` and `develop`, and no rebase;
  - a `rebase_fails` one gets the same note, and the next merge request is still handled;
  - every request carries `PRIVATE-TOKEN: stand-in`;
  - the script holds no `git push` and no `--force`.

Use no `unittest.mock`, and no async test. Follow AGENT.md, "Tests".

Interface (the tests and the code meet on it): Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: gitlab` and `git.rebase-after-merge: true`, `texts[".gitlab-ci.yml"]` holds the top-level job `rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`. That template is a top-level job, not indented, with the placeholder `{{ development-branch }}` (&lt;D>). `stages:` is unchanged.

Rendered job, `yaml.safe_load(text)["rebase"]`:
- `stage: ".post"`
- `image: "python:3.13-slim"`
- `needs: []`
- `rules: [{if: '$CI_PIPELINE_SOURCE == "push" && $CI_COMMIT_BRANCH == "<D>"'}]`
- `variables: {BASE: "<D>", GIT_STRATEGY: "none"}`
- `script`: a list of strings. Joined with line feeds and run by `bash -e -c`, it runs `python3 - <<'EOF' ... EOF`, which uses the standard library only (`json`, `os`, `urllib.request`, `urllib.parse`, `urllib.error`). It reads the environment variables `CI_API_V4_URL`, `CI_PROJECT_ID`, `REBASE_TOKEN` and `BASE`. Every request carries the header `PRIVATE-TOKEN: <REBASE_TOKEN>`. The script holds no `git push` and no `--force`.

Calls, with `api = f"{CI_API_V4_URL}/projects/{CI_PROJECT_ID}"`:
1. `GET {api}/merge_requests?state=opened&target_branch=<BASE url-quoted>&per_page=100&page=<n>`, with n from 1, until a page is empty or shorter than 100. It gives a JSON list of objects with `iid`.
2. For each `iid`, `GET {api}/merge_requests/<iid>?include_diverged_commits_count=true` gives an object with `has_conflicts` (bool) and `diverged_commits_count` (int).
3. When `has_conflicts` is true, the script sends `POST {api}/merge_requests/<iid>/notes` with `Content-Type: application/json` and the body `{"body": "<text>"}`, where the text holds `conflicts with` and BASE and asks a person to rebase it. There is no rebase.
4. When `diverged_commits_count` is 0, the merge request is skipped and the script prints a line holding `skipped` and the iid, with no further call for it.
5. Otherwise, the script sends `PUT {api}/merge_requests/<iid>/rebase` with no body. An HTTP error on it sends the note of step 3.
6. The script never stops at one merge request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.

### <a id="k05"></a>K05: The git.rebase-after-merge key in GitConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K06](#k06), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/git/config.py`
- `src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`
- `src/hscaffold/model/core/config/git/exception/__init__.py`

**Done when:** `uv run pytest tests/model/core/config/git -n 2` and `uv run pytest tests/model/core/config tests/core/config -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy src` report nothing on the three files.

**Brief:**

Add the Proposed key `git.rebase-after-merge` to `GitConfig`, false by default, exactly as the interface pins it. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 8 and 9), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (every new key is optional and keeps today's behaviour), [NFR-MAINT-10 in maintainability](docs/specs/05-non-functional/maintainability.md).

- `config.py`:
  - add the field with `Field(description=...)` and its `validate_rebase_after_merge` validator (`mode="before"`, no `@classmethod`). It rejects anything that is not a real `bool`, and `None` gives `False`;
  - list the field under `Attributes:` and in the class `Notes:` (a harness.yaml without it is written back unchanged);
  - extend `serialize_without_absent_pipeline` to leave the key out of a dump when it is `False`, whichever spelling the handler gives (`rebase-after-merge` or `rebase_after_merge`), and update its docstring.
- `git_config_exceptions.py`: add `SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException)`, sorted by name after the base, with the docstring of the interface.
- `exception/__init__.py`: re-export it in the sorted `__all__`.

Models never log. Write messages as AGENT.md, "Messages", says. Every existing test of `tests/model/core/config/` must pass unchanged.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.git.config`:
- `class GitConfig(HarnessSection)`: existing (T4.07, T6.04). Every existing field, validator and the serializer keep their names and behaviour.
  - New field `rebase_after_merge: bool = Field(default=False, description="Whether the generated pipeline rebases every open pull request onto the development branch after a merge.")`. Its YAML key is `rebase-after-merge`, through `HarnessSection`'s alias generator (`git.rebase-after-merge`).
  - New validator `@field_validator("rebase_after_merge", mode="before") def validate_rebase_after_merge(cls, value: JsonValue) -> bool`. `None` gives `False`, and a real `bool` gives itself. Anything else (strings, ints including 0 and 1, lists, mappings) raises `SEGitConfigInvalidRebaseAfterMerge(cause, action)`, with cause `f"Invalid git.rebase-after-merge: {value!r}."` and action `"Give true or false."`.
  - The serializer `serialize_without_absent_pipeline(self, handler: Callable[[GitConfig], Dict[str, JsonValue]]) -> Dict[str, JsonValue]` keeps its name and signature. It also leaves out the `rebase-after-merge` key when `rebase_after_merge` is `False`, so `model_dump()` of a config read without the key equals today's dump. When the value is `True`, the dump holds `"rebase-after-merge": True`.

Module `hscaffold.model.core.config.git.exception.git_config_exceptions`:
- `class SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException)`. Its constructor is the one of the other `SEGitConfigInvalid*` exceptions, `(cause: str, action: str)`, and it exposes `.cause` and `.action`. Docstring: `Exception raised when an invalid ``rebase-after-merge`` is provided.`

Package `hscaffold.model.core.config.git.exception` re-exports `SEGitConfigInvalidRebaseAfterMerge` in its sorted `__all__`.

### <a id="k06"></a>K06: PipelineRender appends the rebase job and reports a host that cannot rebase

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K05](#k05) | [K07](#k07), [K08](#k08), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/render.py`

**Done when:** `uv run pytest tests/extension/adapter/git/rebase/test_lack.py -k "not github and not gitlab" -n 2` passes. So do `uv run pytest tests/extension/adapter/git/rebase/test_render.py -k "false or absent" -n 2`, `uv run pytest tests/extension/adapter/git/pipeline tests/module/setup/generation -n 2` (unchanged, AC5 and AC8) and `uv run pytest tests/convention -n 2`. `uv run ruff check` and `uv run mypy src` report nothing on the file.

**Brief:**

Teach `PipelineRender` (`src/hscaffold/module/setup/generation/pipeline/render.py`) the rebase job, exactly as the interface pins it. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 8 and 9: one run per merge on GitHub and GitLab, and a host that cannot do it reports the lack), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), and the [repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

- Add `REBASE_PART` and `REBASE_OPERATION`, both listed under `Attributes:`.
- Add `_rebase(config, parts)`, modelled on `_release`.
- In `render()`, compute the release from the pack and project jobs first, then append the rebase job to the `jobs` value only when it is not empty. Appending an empty string would add a line feed and change today's bytes.
- Add the public `rebase_lack(config)`. It reuses `_files(config)` to find the adapter's template folder and the files, and checks for the part next to each pipeline file's template. Build the reason from the adapter's `DISPLAY_NAME`, never from a branch on the host's name: "a host differs only by its templates".
- Log as AGENT.md says: DEBUG for decisions, WARNING for the lack, lazy arguments, and no file content.

Do not change any adapter (`src/hscaffold/extension/adapter/git/**`) or any template: K07 and K08 add the GitHub and GitLab parts. Bitbucket and plain stay as they are and are reported. With the key false or absent, the output of every host must stay byte for byte the same (NFR-MAINT-10 of [maintainability](docs/specs/05-non-functional/maintainability.md)), and every existing pipeline test must pass unchanged.

Interface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.pipeline.render`:
- `class PipelineRender`: existing. These keep their signatures: `__init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, `paths(self, config: HarnessConfig) -> List[str]`, and `render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`.
  - New `REBASE_PART: ClassVar[str] = "rebase.yml"`: the part, in the folder of the pipeline template (`src/hscaffold/conf/templates/adapter/git/<host>/pipeline/`, beside `release.yml`), that holds the rebase job.
  - New `REBASE_OPERATION: ClassVar[str] = "rebase-after-merge"`: the operation the `Degradation` names.
  - New private `_rebase(self, config: HarnessConfig, parts: Path) -> str`. It gives `""` when `config.git.rebase_after_merge` is `False`. When the key is true and `parts / REBASE_PART` is missing, it gives `""` and logs a WARNING. Otherwise it gives `TemplateRenderer().fill` of the part with `{"development-branch": config.git.development_branch, "main-branch": config.git.main_branch}`, with trailing line feeds removed.
  - `render()`: a non-empty rebase job is appended after every pack job and project job, to the value of the `jobs` placeholder only. The release job's `needs` are computed from the jobs without it, so the release never waits for the rebase. An empty rebase adds nothing, not even a line feed, so with the key false or absent every host's text is byte for byte today's.
  - New public `rebase_lack(self, config: HarnessConfig) -> Optional[Degradation]`. It gives `None` when `config.git.rebase_after_merge` is `False`, or when the configured host gives pipeline files and its pipeline template folder holds `REBASE_PART`. Otherwise it logs a WARNING and returns `Degradation(operation="rebase-after-merge", reason=<one sentence naming the host's DISPLAY_NAME that says it cannot rebase the open pull requests after a merge>, instead=<one sentence that says a person rebases the open pull requests onto <development-branch> after each merge>)`. It never raises, and it has no branch on a host's name.

Model `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation(operation: str, reason: str, instead: str, off: bool = False)`, existing.

Rendered shape with the key true:
- github: the only path is `.github/workflows/ci.yml`. In `yaml.safe_load(text)["jobs"]["rebase"]`: `if: "github.event_name == 'push' && github.ref == 'refs/heads/<D>'"`, `runs-on: ubuntu-latest`, `concurrency: {group: "rebase-<D>", cancel-in-progress: false}`, `permissions: {contents: write, pull-requests: write}`, and `env: {GH_TOKEN: "${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}", GH_REPO: "${{ github.repository }}", BASE: "<D>"}`. It has no `needs` and no `strategy`, and exactly one step with `run`.
- gitlab: the only path is `.gitlab-ci.yml`. In `yaml.safe_load(text)["rebase"]`: `stage: ".post"`, `image: "python:3.13-slim"`, `needs: []`, `rules: [{if: '$CI_PIPELINE_SOURCE == "push" && $CI_COMMIT_BRANCH == "<D>"'}]`, and `variables: {BASE: "<D>", GIT_STRATEGY: "none"}`. `script` is a list of strings that reads `REBASE_TOKEN` from the environment. `stages:` is unchanged.
- bitbucket and plain: the text is the same as with the key false (plain renders `({}, {})`), and `rebase_lack` gives the `Degradation`.

&lt;D> is `config.git.development_branch`.

### <a id="k09"></a>K09: README of model/core/config: the git.rebase-after-merge key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K05](#k05) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.

**Brief:**

Update `src/hscaffold/model/core/config/README.md` for the new `git` key `rebase-after-merge`: a `bool`, false by default, Proposed in [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md). It is validated by `validate_rebase_after_merge`, raises `SEGitConfigInvalidRebaseAfterMerge` for anything but true or false, and is left out of a dump when false, so that a harness.yaml without it round-trips unchanged ([D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Add it to the field table of `GitConfig`, the exception table and the Mermaid class diagram where `GitConfig` appears. Keep the README's shape, as the `readme` skill (`.claude/skills/readme/`) and TKT-29 say. Draw no graph, and do not touch `.graphify/`. This file is held by T5.15, so the run starts it once T5.15 has merged.

### <a id="k07"></a>K07: GitHub rebase job template

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K02](#k02), [K03](#k03), [K06](#k06) | [K10](#k10), [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`

**Done when:** `uv run pytest tests/extension/adapter/git/rebase -k github -n 2` passes (render, syntax with `HostSchema('github')`, manifest and drift, the run against the stand-in gh, and the lack being `None`). `uv run pytest tests/extension/adapter/git/pipeline -n 2` and `uv run pytest tests/convention -n 2` pass unchanged.

**Brief:**

Write the GitHub rebase job part `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`. `PipelineRender` appends it to the jobs of `.github/workflows/ci.yml` when `git.rebase-after-merge` is true. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 4, 7 and 8: one run per merge, the host's schema, and no secret, with tokens named as the host's own secrets), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) (nothing is forced), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md). Technical page: [GitHub adapter](docs/technical/adapters/github.md#ci-pipeline).

- Model the indentation and style on `pipeline/release.yml` of the same folder: a job two spaces under `jobs:`, separated from the job before it the way `job.yml` and `release.yml` are.
- The only placeholders are kebab names in `{{ }}` (`{{ development-branch }}`). GitHub expressions `${{ secrets.X }}` and `${{ github.repository }}` are left as they are by `TemplateRenderer`, and no other lower-case kebab name may appear between double braces.
- The script uses the GitHub CLI only, as the contract says. It uses no `git`, no `--force`, no `actions/checkout` and no token literal.
- Do not change `ci.yml`, `release.yml` or any other file.

Interface (the tests and the code meet on it): Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: github` and `git.rebase-after-merge: true`, `texts[".github/workflows/ci.yml"]` holds the job `jobs.rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`. That template is a job indented two spaces under `jobs:`, like `pipeline/release.yml`, with the placeholder `{{ development-branch }}` (&lt;D>).

Rendered job, `yaml.safe_load(text)["jobs"]["rebase"]`:
- `if: "github.event_name == 'push' && github.ref == 'refs/heads/<D>'"`
- `runs-on: ubuntu-latest`
- `concurrency: {group: "rebase-<D>", cancel-in-progress: false}`
- `permissions: {contents: write, pull-requests: write}`
- `env: {GH_TOKEN: "${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}", GH_REPO: "${{ github.repository }}", BASE: "<D>"}`
- no `needs`, no `strategy`; `steps` is exactly one step with a `name` and a `run`, and no `uses`.

Script contract. The `run` is bash, run with `-e`. It reads only `GH_REPO`, `BASE` and `gh` on `PATH`, and holds no `git` command and no `--force`.
1. `gh pr list --repo "$GH_REPO" --base "$BASE" --state open --limit 1000 --json number,headRefOid,mergeable --jq '.[] | "\(.number) \(.headRefOid) \(.mergeable)"'` prints one line `<number> <sha> <MERGEABLE|CONFLICTING|UNKNOWN>` for each open pull request.
2. For a `CONFLICTING` one, the script calls `gh pr comment <number> --repo "$GH_REPO" --body "<text>"`, where the text holds `conflicts with` and the value of `$BASE` and asks a person to rebase it. Nothing else is called for it.
3. Otherwise, `gh api "repos/$GH_REPO/compare/$BASE...<sha>" --jq .behind_by` prints an integer.
   - `0`: the pull request is skipped and the script prints a line holding `skipped` and the number, with no further call for it.
   - Above `0`: the script calls `gh pr update-branch <number> --repo "$GH_REPO" --rebase`. If that exits non-zero, it calls the comment of step 2.
4. The script never stops at one pull request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.

### <a id="k08"></a>K08: GitLab rebase job template

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K02](#k02), [K04](#k04), [K06](#k06) | [K10](#k10), [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`

**Done when:** `uv run pytest tests/extension/adapter/git/rebase -k gitlab -n 2` passes (render, syntax with `HostSchema('gitlab')`, manifest and drift, the run against the stand-in GitLab API, and the lack being `None`). `uv run pytest tests/extension/adapter/git/pipeline -n 2` and `uv run pytest tests/convention -n 2` pass unchanged.

**Brief:**

Write the GitLab rebase job part `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`. `PipelineRender` appends it to the jobs of `.gitlab-ci.yml` when `git.rebase-after-merge` is true. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 4, 7 and 8), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) (nothing is forced), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md). Technical page: [GitLab adapter](docs/technical/adapters/gitlab.md#ci-pipeline).

- Model the style on `pipeline/release.yml` of the same folder, but as a job of the built-in `.post` stage, so that `stages:` in `ci.yml` stays unchanged.
- The script is a `python3 - <<'EOF'` heredoc inside a `- |` block. It uses the standard library only, and lets the host do the rebase through `PUT .../rebase`. It never pushes and never forces.
- Never write `{{` or `}}` inside the Python code: `TemplateRenderer` reads `{{ name }}`. Use single braces in f-strings.
- The token is the CI/CD variable `REBASE_TOKEN`, read from the environment. The job token cannot rebase.
- Do not change `ci.yml`, `release.yml` or any other file.

Interface (the tests and the code meet on it): Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: gitlab` and `git.rebase-after-merge: true`, `texts[".gitlab-ci.yml"]` holds the top-level job `rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`. That template is a top-level job, not indented, with the placeholder `{{ development-branch }}` (&lt;D>). `stages:` is unchanged.

Rendered job, `yaml.safe_load(text)["rebase"]`:
- `stage: ".post"`
- `image: "python:3.13-slim"`
- `needs: []`
- `rules: [{if: '$CI_PIPELINE_SOURCE == "push" && $CI_COMMIT_BRANCH == "<D>"'}]`
- `variables: {BASE: "<D>", GIT_STRATEGY: "none"}`
- `script`: a list of strings. Joined with line feeds and run by `bash -e -c`, it runs `python3 - <<'EOF' ... EOF`, which uses the standard library only (`json`, `os`, `urllib.request`, `urllib.parse`, `urllib.error`). It reads the environment variables `CI_API_V4_URL`, `CI_PROJECT_ID`, `REBASE_TOKEN` and `BASE`. Every request carries the header `PRIVATE-TOKEN: <REBASE_TOKEN>`. The script holds no `git push` and no `--force`.

Calls, with `api = f"{CI_API_V4_URL}/projects/{CI_PROJECT_ID}"`:
1. `GET {api}/merge_requests?state=opened&target_branch=<BASE url-quoted>&per_page=100&page=<n>`, with n from 1, until a page is empty or shorter than 100. It gives a JSON list of objects with `iid`.
2. For each `iid`, `GET {api}/merge_requests/<iid>?include_diverged_commits_count=true` gives an object with `has_conflicts` (bool) and `diverged_commits_count` (int).
3. When `has_conflicts` is true, the script sends `POST {api}/merge_requests/<iid>/notes` with `Content-Type: application/json` and the body `{"body": "<text>"}`, where the text holds `conflicts with` and BASE and asks a person to rebase it. There is no rebase.
4. When `diverged_commits_count` is 0, the merge request is skipped and the script prints a line holding `skipped` and the iid, with no further call for it.
5. Otherwise, the script sends `PUT {api}/merge_requests/<iid>/rebase` with no body. An HTTP error on it sends the note of step 3.
6. The script never stops at one merge request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.

### <a id="k10"></a>K10: READMEs of module/setup and conf: the rebase job and its templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K06](#k06), [K07](#k07), [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Document the rebase of open pull requests after a merge ([REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).

- `src/hscaffold/module/setup/README.md`, where `PipelineRender` is described:
  - `REBASE_PART` and `REBASE_OPERATION`;
  - with `git.rebase-after-merge` true, the `rebase` job of the host's `pipeline/rebase.yml` is appended after the other jobs and the release never waits for it;
  - with the key false or absent, the output is byte for byte today's;
  - `rebase_lack(config)` returns a `Degradation` and logs a WARNING for a host with no part (Bitbucket) or no pipeline (plain);
  - update the method table and the Mermaid diagram.
- `src/hscaffold/conf/README.md`, where the Git adapters' pipeline templates are listed: add `templates/adapter/git/github/pipeline/rebase.yml` and `templates/adapter/git/gitlab/pipeline/rebase.yml`, what each job does (one run per push to the development branch, the host's own rebase, skipping a pull request that is up to date, a comment on a conflict, nothing forced) and the secret each names (`REBASE_TOKEN`, falling back to `GITHUB_TOKEN` on GitHub; `REBASE_TOKEN` on GitLab). Note that the Bitbucket templates are unchanged.

Keep each README's shape (`readme` skill, TKT-29). Draw no graph, and do not touch `.graphify/`. `src/hscaffold/conf/README.md` is held by T5.15, so the run starts this task once T5.15 has merged.

### <a id="k11"></a>K11: Technical pages of the GitHub and GitLab adapters: the rebase after a merge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K07](#k07), [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/adapters/github.md`
- `docs/technical/adapters/gitlab.md`
- `docs/technical/README.md`

**Done when:** Neither page says the rebase is missing any more, both describe the job with its token and its conflict handling, and `python3 .claude/scripts/docs/readmes.py check --folder docs/technical` prints nothing.

**Brief:**

`docs/technical/adapters/github.md` (section CI pipeline, around the line "Not in the pipeline yet: the rebase of open pull requests after a merge (`git.rebase-after-merge`, ticket T6.16)") and `docs/technical/adapters/gitlab.md` (the line "the rebase of open merge requests after a merge, `git.rebase-after-merge`") still say the rebase is missing. Update both pages to describe the rebase job that is now there, as [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) define it.

- Both pages: the key, false by default; the job in the CI file, run once per push to the development branch; the host's own rebase (`gh pr update-branch --rebase` on GitHub, `PUT /merge_requests/:iid/rebase` on GitLab); an up-to-date pull request is skipped; a conflict is commented on and never forced.
- GitHub: the token is `secrets.REBASE_TOKEN`, falling back to `secrets.GITHUB_TOKEN`. A branch updated with `GITHUB_TOKEN` starts no new checks, so a project that needs the checks to run again sets `REBASE_TOKEN`.
- GitLab: the `REBASE_TOKEN` CI/CD variable, the `.post` stage and the `python:3.13-slim` image.
- Bitbucket and plain Git report the lack through `PipelineRender.rebase_lack`.
- Update `docs/technical/README.md` only if its index describes these pages' content. Otherwise leave it as it is.

Do not touch `docs/technical/configuration.md`, which T5.15 holds, nor `docs/specs/`.

### <a id="k12"></a>K12: READMEs of the GitHub, GitLab and Bitbucket adapters: the rebase after a merge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K07](#k07), [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/github/README.md`
- `src/hscaffold/extension/adapter/git/gitlab/README.md`
- `src/hscaffold/extension/adapter/git/bitbucket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/github`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/gitlab` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/bitbucket` print nothing.

**Brief:**

The adapter READMEs still say the rebase after a merge comes with T6.16: `github/README.md` around line 274, `gitlab/README.md` around line 172 ("Not in it yet: ... the rebase of open merge requests after a merge") and `bitbucket/README.md` around lines 233-234. Update them to match [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) criterion 8.

- GitHub and GitLab: with `git.rebase-after-merge` true, the pipeline gets a `rebase` job from `conf/templates/adapter/git/<host>/pipeline/rebase.yml`, as [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) places templates, run once per merge into the development branch ([D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)). It skips a pull request that is up to date and comments on a conflict without forcing ([BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)). The secret it names is `REBASE_TOKEN` (with the `GITHUB_TOKEN` fallback on GitHub). With the key false or absent, nothing changes ([D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Bitbucket: it has no rebase job, and with the key true `PipelineRender.rebase_lack` reports the lack.

Keep each README's shape (`readme` skill, TKT-29). Draw no graph, do not touch `.graphify/`, and change no code.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the git.rebase-after-merge key of GitConfig",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/git/test_config.py"
    ],
    "brief": "Extend `TestGitConfig` in `tests/model/core/config/git/test_config.py` with the new Proposed key `git.rebase-after-merge`. It is false by default, and every new key is optional and keeps today's behaviour. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 8 and 9), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [NFR-MAINT-10 in maintainability](docs/specs/05-non-functional/maintainability.md).\n\nAdd or extend these tests, keeping the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`):\n- the default is `rebase_after_merge is False`, read from `{\"host\": \"github\"}`;\n- `{\"host\": \"gitlab\", \"rebase-after-merge\": True}` gives `True`, and `False` gives `False`;\n- `None` becomes `False`;\n- `\"true\"`, `\"yes\"`, `1`, `0`, `\"\"`, `[True]` and `{}` each raise `SEGitConfigInvalidRebaseAfterMerge`. The error's `.cause` holds `git.rebase-after-merge` and the value's repr, and `.action` holds `true or false`;\n- `SEGitConfigInvalidRebaseAfterMerge` is a subclass of `SEInvalidGitConfigException`;\n- round trip: `GitConfig.model_validate({\"host\": \"github\"}).model_dump()` has no `rebase-after-merge` key (a harness.yaml written without it comes back unchanged), a config with the key true dumps `\"rebase-after-merge\": True`, and re-validating that dump gives an equal model.\n\nImport the exception from the package `hscaffold.model.core.config.git.exception`. Use `pytest.mark.parametrize` for the bad values. Do not use `unittest.mock`. Follow AGENT.md, \"Tests\". Change no other test of the file.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.git.config`:\n- `class GitConfig(HarnessSection)`: existing (T4.07, T6.04). Every existing field, validator and the serializer keep their names and behaviour.\n  - New field `rebase_after_merge: bool = Field(default=False, description=\"Whether the generated pipeline rebases every open pull request onto the development branch after a merge.\")`. Its YAML key is `rebase-after-merge`, through `HarnessSection`'s alias generator (`git.rebase-after-merge`).\n  - New validator `@field_validator(\"rebase_after_merge\", mode=\"before\") def validate_rebase_after_merge(cls, value: JsonValue) -> bool`. `None` gives `False`, and a real `bool` gives itself. Anything else (strings, ints including 0 and 1, lists, mappings) raises `SEGitConfigInvalidRebaseAfterMerge(cause, action)`, with cause `f\"Invalid git.rebase-after-merge: {value!r}.\"` and action `\"Give true or false.\"`.\n  - The serializer `serialize_without_absent_pipeline(self, handler: Callable[[GitConfig], Dict[str, JsonValue]]) -> Dict[str, JsonValue]` keeps its name and signature. It also leaves out the `rebase-after-merge` key when `rebase_after_merge` is `False`, so `model_dump()` of a config read without the key equals today's dump. When the value is `True`, the dump holds `\"rebase-after-merge\": True`.\n\nModule `hscaffold.model.core.config.git.exception.git_config_exceptions`:\n- `class SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException)`. Its constructor is the one of the other `SEGitConfigInvalid*` exceptions, `(cause: str, action: str)`, and it exposes `.cause` and `.action`. Docstring: `Exception raised when an invalid ``rebase-after-merge`` is provided.`\n\nPackage `hscaffold.model.core.config.git.exception` re-exports `SEGitConfigInvalidRebaseAfterMerge` in its sorted `__all__`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/core/config/git/test_config.py` loads; the only collection error allowed is the import of `SEGitConfigInvalidRebaseAfterMerge`, which the pinned interface names and K05 writes. `uv run pytest tests/convention -n 2` passes on the file.",
    "interface": "Module `hscaffold.model.core.config.git.config`:\n- `class GitConfig(HarnessSection)`: existing (T4.07, T6.04). Every existing field, validator and the serializer keep their names and behaviour.\n  - New field `rebase_after_merge: bool = Field(default=False, description=\"Whether the generated pipeline rebases every open pull request onto the development branch after a merge.\")`. Its YAML key is `rebase-after-merge`, through `HarnessSection`'s alias generator (`git.rebase-after-merge`).\n  - New validator `@field_validator(\"rebase_after_merge\", mode=\"before\") def validate_rebase_after_merge(cls, value: JsonValue) -> bool`. `None` gives `False`, and a real `bool` gives itself. Anything else (strings, ints including 0 and 1, lists, mappings) raises `SEGitConfigInvalidRebaseAfterMerge(cause, action)`, with cause `f\"Invalid git.rebase-after-merge: {value!r}.\"` and action `\"Give true or false.\"`.\n  - The serializer `serialize_without_absent_pipeline(self, handler: Callable[[GitConfig], Dict[str, JsonValue]]) -> Dict[str, JsonValue]` keeps its name and signature. It also leaves out the `rebase-after-merge` key when `rebase_after_merge` is `False`, so `model_dump()` of a config read without the key equals today's dump. When the value is `True`, the dump holds `\"rebase-after-merge\": True`.\n\nModule `hscaffold.model.core.config.git.exception.git_config_exceptions`:\n- `class SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException)`. Its constructor is the one of the other `SEGitConfigInvalid*` exceptions, `(cause: str, action: str)`, and it exposes `.cause` and `.action`. Docstring: `Exception raised when an invalid ``rebase-after-merge`` is provided.`\n\nPackage `hscaffold.model.core.config.git.exception` re-exports `SEGitConfigInvalidRebaseAfterMerge` in its sorted `__all__`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the rendered rebase job: render, syntax, no secret, manifest, drift and lack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/rebase/helpers.py",
      "tests/extension/adapter/git/rebase/test_render.py",
      "tests/extension/adapter/git/rebase/test_syntax.py",
      "tests/extension/adapter/git/rebase/test_manifest.py",
      "tests/extension/adapter/git/rebase/test_lack.py"
    ],
    "brief": "Write the tests of the rebase job rendered into each host's CI file, in `tests/extension/adapter/git/rebase/`. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 4, 5, 7, 8 and 9), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md). Technical pages: [GitHub adapter](docs/technical/adapters/github.md), [GitLab adapter](docs/technical/adapters/gitlab.md).\n\n- `helpers.py`: a function `config_of(host: str, rebase: Optional[bool] = None, languages: Optional[List[str]] = None, development_branch: str = \"develop\") -> HarnessConfig`. It builds the config the way `tests/extension/adapter/git/pipeline/test_manifest.py` does (`project`, `languages` defaulting to `[\"python\"]`, `git`, `project-management: none`, `ai-tools` claude-code at project scope). It sets `git.rebase-after-merge` only when `rebase` is not `None`.\n- `test_render.py`, `TestRebaseRender`. Parametrise the host as `github` and `gitlab`, with those ids, so that `-k github` and `-k gitlab` select them.\n  - With the key true, the CI file is still the only path (`.github/workflows/ci.yml` or `.gitlab-ci.yml`).\n  - With the key true, the parsed YAML has exactly one `rebase` job (`jobs.rebase` on GitHub, top-level `rebase` on GitLab), with no `strategy` or matrix.\n  - With the key true, the job runs only on a push to the development branch. Check it with a custom branch (`development_branch=\"dev/next\"`): the GitHub `if` holds `push` and `refs/heads/dev/next`, and the GitLab `rules[0].if` holds `push` and `dev/next`.\n  - The release job's `needs` never names `rebase`.\n  - With the key false and with the key absent, for every host (`github`, `gitlab`, `bitbucket`) and for languages `[\"python\"]`, `[\"typescript\"]` and `[\"python\", \"typescript\"]`, the rendered texts and origins are equal to each other. They hold no `rebase` job.\n- `test_syntax.py`, `TestRebaseSyntax`. Parametrise the host as above. With the key true, `HostSchema(host).problems(text) == []`, with `HostSchema` of `tests.extension.adapter.git.pipeline.host_schema`. The text holds no secret: no `ghp_`, `github_pat_`, `glpat-` or `oauth2:` literal. The GitHub job's env `GH_TOKEN` is exactly `${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}`. The GitLab job script reads `REBASE_TOKEN` from the environment. No `--force` appears in the job.\n- `test_manifest.py`, `TestRebaseManifest`. Parametrise the host as above. With the key true, write the files the way `tests/extension/adapter/git/pipeline/test_manifest.py` does (`StepFiles(\"0.1.0\").render_pipeline(config, root)`, then `.write(root, AiToolScope.PROJECT, files)`). The manifest lists the CI file with `TextFile().digest` of its bytes. `DriftCheck(root, listed).check().findings == []`. After a hand edit of one line of the rebase job, the finding is `(path, DriftState.DRIFTED)`.\n- `test_lack.py`, `TestRebaseLack`:\n  - With the key true on `bitbucket`, `PipelineRender().rebase_lack(config)` is a `Degradation` with `operation == \"rebase-after-merge\"` and the development branch in `instead`. A WARNING record from the logger `hscaffold.module.setup.generation.pipeline.render` is caught with `caplog`. The rendered Bitbucket text equals the render with the key false.\n  - On `plain`, the lack is a `Degradation` too and `render` gives `({}, {})`.\n  - With the key false or absent, `rebase_lack` is `None` on every host.\n  - With the key true, it is `None` on `github` and `gitlab` (this part passes once K07 and K08 add the templates).\n\nUse real renders, not `unittest.mock`. Parse with `yaml.safe_load`. Follow AGENT.md, \"Tests\". The folder holds 5 Python files, the limit, so add no other file.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.pipeline.render`:\n- `class PipelineRender`: existing. These keep their signatures: `__init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, `paths(self, config: HarnessConfig) -> List[str]`, and `render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`.\n  - New `REBASE_PART: ClassVar[str] = \"rebase.yml\"`: the part, in the folder of the pipeline template (`src/hscaffold/conf/templates/adapter/git/<host>/pipeline/`, beside `release.yml`), that holds the rebase job.\n  - New `REBASE_OPERATION: ClassVar[str] = \"rebase-after-merge\"`: the operation the `Degradation` names.\n  - New private `_rebase(self, config: HarnessConfig, parts: Path) -> str`. It gives `\"\"` when `config.git.rebase_after_merge` is `False`. When the key is true and `parts / REBASE_PART` is missing, it gives `\"\"` and logs a WARNING. Otherwise it gives `TemplateRenderer().fill` of the part with `{\"development-branch\": config.git.development_branch, \"main-branch\": config.git.main_branch}`, with trailing line feeds removed.\n  - `render()`: a non-empty rebase job is appended after every pack job and project job, to the value of the `jobs` placeholder only. The release job's `needs` are computed from the jobs without it, so the release never waits for the rebase. An empty rebase adds nothing, not even a line feed, so with the key false or absent every host's text is byte for byte today's.\n  - New public `rebase_lack(self, config: HarnessConfig) -> Optional[Degradation]`. It gives `None` when `config.git.rebase_after_merge` is `False`, or when the configured host gives pipeline files and its pipeline template folder holds `REBASE_PART`. Otherwise it logs a WARNING and returns `Degradation(operation=\"rebase-after-merge\", reason=<one sentence naming the host's DISPLAY_NAME that says it cannot rebase the open pull requests after a merge>, instead=<one sentence that says a person rebases the open pull requests onto <development-branch> after each merge>)`. It never raises, and it has no branch on a host's name.\n\nModel `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation(operation: str, reason: str, instead: str, off: bool = False)`, existing.\n\nRendered shape with the key true:\n- github: the only path is `.github/workflows/ci.yml`. In `yaml.safe_load(text)[\"jobs\"][\"rebase\"]`: `if: \"github.event_name == 'push' && github.ref == 'refs/heads/<D>'\"`, `runs-on: ubuntu-latest`, `concurrency: {group: \"rebase-<D>\", cancel-in-progress: false}`, `permissions: {contents: write, pull-requests: write}`, and `env: {GH_TOKEN: \"${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}\", GH_REPO: \"${{ github.repository }}\", BASE: \"<D>\"}`. It has no `needs` and no `strategy`, and exactly one step with `run`.\n- gitlab: the only path is `.gitlab-ci.yml`. In `yaml.safe_load(text)[\"rebase\"]`: `stage: \".post\"`, `image: \"python:3.13-slim\"`, `needs: []`, `rules: [{if: '$CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH == \"<D>\"'}]`, and `variables: {BASE: \"<D>\", GIT_STRATEGY: \"none\"}`. `script` is a list of strings that reads `REBASE_TOKEN` from the environment. `stages:` is unchanged.\n- bitbucket and plain: the text is the same as with the key false (plain renders `({}, {})`), and `rebase_lack` gives the `Degradation`.\n\n<D> is `config.git.development_branch`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/rebase/helpers.py tests/extension/adapter/git/rebase/test_render.py tests/extension/adapter/git/rebase/test_syntax.py tests/extension/adapter/git/rebase/test_manifest.py tests/extension/adapter/git/rebase/test_lack.py` loads with no collection error, and `uv run pytest tests/convention -n 2` passes on the files.",
    "interface": "Module `hscaffold.module.setup.generation.pipeline.render`:\n- `class PipelineRender`: existing. These keep their signatures: `__init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, `paths(self, config: HarnessConfig) -> List[str]`, and `render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`.\n  - New `REBASE_PART: ClassVar[str] = \"rebase.yml\"`: the part, in the folder of the pipeline template (`src/hscaffold/conf/templates/adapter/git/<host>/pipeline/`, beside `release.yml`), that holds the rebase job.\n  - New `REBASE_OPERATION: ClassVar[str] = \"rebase-after-merge\"`: the operation the `Degradation` names.\n  - New private `_rebase(self, config: HarnessConfig, parts: Path) -> str`. It gives `\"\"` when `config.git.rebase_after_merge` is `False`. When the key is true and `parts / REBASE_PART` is missing, it gives `\"\"` and logs a WARNING. Otherwise it gives `TemplateRenderer().fill` of the part with `{\"development-branch\": config.git.development_branch, \"main-branch\": config.git.main_branch}`, with trailing line feeds removed.\n  - `render()`: a non-empty rebase job is appended after every pack job and project job, to the value of the `jobs` placeholder only. The release job's `needs` are computed from the jobs without it, so the release never waits for the rebase. An empty rebase adds nothing, not even a line feed, so with the key false or absent every host's text is byte for byte today's.\n  - New public `rebase_lack(self, config: HarnessConfig) -> Optional[Degradation]`. It gives `None` when `config.git.rebase_after_merge` is `False`, or when the configured host gives pipeline files and its pipeline template folder holds `REBASE_PART`. Otherwise it logs a WARNING and returns `Degradation(operation=\"rebase-after-merge\", reason=<one sentence naming the host's DISPLAY_NAME that says it cannot rebase the open pull requests after a merge>, instead=<one sentence that says a person rebases the open pull requests onto <development-branch> after each merge>)`. It never raises, and it has no branch on a host's name.\n\nModel `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation(operation: str, reason: str, instead: str, off: bool = False)`, existing.\n\nRendered shape with the key true:\n- github: the only path is `.github/workflows/ci.yml`. In `yaml.safe_load(text)[\"jobs\"][\"rebase\"]`: `if: \"github.event_name == 'push' && github.ref == 'refs/heads/<D>'\"`, `runs-on: ubuntu-latest`, `concurrency: {group: \"rebase-<D>\", cancel-in-progress: false}`, `permissions: {contents: write, pull-requests: write}`, and `env: {GH_TOKEN: \"${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}\", GH_REPO: \"${{ github.repository }}\", BASE: \"<D>\"}`. It has no `needs` and no `strategy`, and exactly one step with `run`.\n- gitlab: the only path is `.gitlab-ci.yml`. In `yaml.safe_load(text)[\"rebase\"]`: `stage: \".post\"`, `image: \"python:3.13-slim\"`, `needs: []`, `rules: [{if: '$CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH == \"<D>\"'}]`, and `variables: {BASE: \"<D>\", GIT_STRATEGY: \"none\"}`. `script` is a list of strings that reads `REBASE_TOKEN` from the environment. `stages:` is unchanged.\n- bitbucket and plain: the text is the same as with the key false (plain renders `({}, {})`), and `rebase_lack` gives the `Degradation`.\n\n<D> is `config.git.development_branch`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests running the rendered GitHub rebase script against a stand-in gh",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/rebase/run/test_github.py",
      "tests/extension/adapter/git/rebase/run/stand_in_gh.py"
    ],
    "brief": "Prove that the rendered GitHub rebase job works, in one run for the merge: it rebases the open pull requests that are behind, skips the ones up to date and reports a conflict without forcing anything. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criterion 8), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md). Technical page: [GitHub adapter](docs/technical/adapters/github.md#ci-pipeline). The ticket's acceptance criteria 1 to 3 are in `docs/tickets/T6.16/TICKET.md`.\n\n- `stand_in_gh.py`: one class `StandInGhCli`. Built with a folder and a list of pull requests (`number`, `sha`, `mergeable` of `MERGEABLE`, `CONFLICTING` or `UNKNOWN`, `behind_by`, `update_fails`), it writes an executable `gh` in that folder: a Python script whose shebang is `sys.executable`. The script reads its state from a JSON file and appends each argv as one JSON line to a log file. It answers the four calls of the interface and ignores `--jq`, printing what the jq expression would print. `update-branch` of a pull request with `update_fails` exits 1. Any other call exits 2. The class exposes `calls() -> List[List[str]]`, which reads the log.\n- `test_github.py`: one class `TestGitHubRebaseRun`. Render with `PipelineRender().render(config)` for host `github`, `git.rebase-after-merge: true` and `development-branch` `develop`. Take the one step's `run` of `jobs.rebase` and the job's `env`, replace the `${{ ... }}` values with test values (`GH_TOKEN=stand-in`, `GH_REPO=acme/demo`, keeping `BASE`), and run it with `bash -e -c` and the stand-in folder first on `PATH`. Skip when `shutil.which(\"bash\")` is `None`. Tests:\n  - two open pull requests that are behind give two `gh pr update-branch <n> --repo acme/demo --rebase` calls in this one run, and the run exits 0;\n  - one that is up to date (`behind_by` 0) gets no `update-branch` and no `comment`;\n  - a `CONFLICTING` one gets one `gh pr comment <n> --repo acme/demo --body <text>`, whose text holds `conflicts with` and `develop`, and no `update-branch`;\n  - an `update_fails` one gets the same comment, and the next pull request is still handled;\n  - the script holds no `git` command and no `--force`.\n\nUse no `unittest.mock`, and no async test. Follow AGENT.md, \"Tests\", and see how other `stand_in_*.py` files of `tests/` are written.\n\nInterface (the tests and the code meet on it): Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: github` and `git.rebase-after-merge: true`, `texts[\".github/workflows/ci.yml\"]` holds the job `jobs.rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`. That template is a job indented two spaces under `jobs:`, like `pipeline/release.yml`, with the placeholder `{{ development-branch }}` (<D>).\n\nRendered job, `yaml.safe_load(text)[\"jobs\"][\"rebase\"]`:\n- `if: \"github.event_name == 'push' && github.ref == 'refs/heads/<D>'\"`\n- `runs-on: ubuntu-latest`\n- `concurrency: {group: \"rebase-<D>\", cancel-in-progress: false}`\n- `permissions: {contents: write, pull-requests: write}`\n- `env: {GH_TOKEN: \"${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}\", GH_REPO: \"${{ github.repository }}\", BASE: \"<D>\"}`\n- no `needs`, no `strategy`; `steps` is exactly one step with a `name` and a `run`, and no `uses`.\n\nScript contract. The `run` is bash, run with `-e`. It reads only `GH_REPO`, `BASE` and `gh` on `PATH`, and holds no `git` command and no `--force`.\n1. `gh pr list --repo \"$GH_REPO\" --base \"$BASE\" --state open --limit 1000 --json number,headRefOid,mergeable --jq '.[] | \"\\(.number) \\(.headRefOid) \\(.mergeable)\"'` prints one line `<number> <sha> <MERGEABLE|CONFLICTING|UNKNOWN>` for each open pull request.\n2. For a `CONFLICTING` one, the script calls `gh pr comment <number> --repo \"$GH_REPO\" --body \"<text>\"`, where the text holds `conflicts with` and the value of `$BASE` and asks a person to rebase it. Nothing else is called for it.\n3. Otherwise, `gh api \"repos/$GH_REPO/compare/$BASE...<sha>\" --jq .behind_by` prints an integer.\n   - `0`: the pull request is skipped and the script prints a line holding `skipped` and the number, with no further call for it.\n   - Above `0`: the script calls `gh pr update-branch <number> --repo \"$GH_REPO\" --rebase`. If that exits non-zero, it calls the comment of step 2.\n4. The script never stops at one pull request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/rebase/run/test_github.py tests/extension/adapter/git/rebase/run/stand_in_gh.py` loads with no collection error, and `uv run pytest tests/convention -n 2` passes on the files.",
    "interface": "Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: github` and `git.rebase-after-merge: true`, `texts[\".github/workflows/ci.yml\"]` holds the job `jobs.rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`. That template is a job indented two spaces under `jobs:`, like `pipeline/release.yml`, with the placeholder `{{ development-branch }}` (<D>).\n\nRendered job, `yaml.safe_load(text)[\"jobs\"][\"rebase\"]`:\n- `if: \"github.event_name == 'push' && github.ref == 'refs/heads/<D>'\"`\n- `runs-on: ubuntu-latest`\n- `concurrency: {group: \"rebase-<D>\", cancel-in-progress: false}`\n- `permissions: {contents: write, pull-requests: write}`\n- `env: {GH_TOKEN: \"${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}\", GH_REPO: \"${{ github.repository }}\", BASE: \"<D>\"}`\n- no `needs`, no `strategy`; `steps` is exactly one step with a `name` and a `run`, and no `uses`.\n\nScript contract. The `run` is bash, run with `-e`. It reads only `GH_REPO`, `BASE` and `gh` on `PATH`, and holds no `git` command and no `--force`.\n1. `gh pr list --repo \"$GH_REPO\" --base \"$BASE\" --state open --limit 1000 --json number,headRefOid,mergeable --jq '.[] | \"\\(.number) \\(.headRefOid) \\(.mergeable)\"'` prints one line `<number> <sha> <MERGEABLE|CONFLICTING|UNKNOWN>` for each open pull request.\n2. For a `CONFLICTING` one, the script calls `gh pr comment <number> --repo \"$GH_REPO\" --body \"<text>\"`, where the text holds `conflicts with` and the value of `$BASE` and asks a person to rebase it. Nothing else is called for it.\n3. Otherwise, `gh api \"repos/$GH_REPO/compare/$BASE...<sha>\" --jq .behind_by` prints an integer.\n   - `0`: the pull request is skipped and the script prints a line holding `skipped` and the number, with no further call for it.\n   - Above `0`: the script calls `gh pr update-branch <number> --repo \"$GH_REPO\" --rebase`. If that exits non-zero, it calls the comment of step 2.\n4. The script never stops at one pull request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests running the rendered GitLab rebase script against a stand-in GitLab API",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/rebase/run/test_gitlab.py",
      "tests/extension/adapter/git/rebase/run/stand_in_gitlab.py"
    ],
    "brief": "Prove that the rendered GitLab rebase job works, in one run for the merge: it rebases the open merge requests that are behind, skips the ones up to date and reports a conflict without forcing anything. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criterion 8), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md). Technical page: [GitLab adapter](docs/technical/adapters/gitlab.md#ci-pipeline). The ticket's acceptance criteria 1 to 3 are in `docs/tickets/T6.16/TICKET.md`.\n\n- `stand_in_gitlab.py`: one class `StandInGitLabServer`. It is a real local HTTP server on `127.0.0.1` with port 0, serving the endpoints of the interface from a list of merge requests (`iid`, `has_conflicts`, `diverged_commits_count`, `rebase_fails`). It records each request as (method, path with query, `PRIVATE-TOKEN` header, JSON body or `None`). `PUT .../rebase` answers 202 `{\"rebase_in_progress\": true}`, or 403 when `rebase_fails`. `POST .../notes` answers 201. An unknown path answers 404. Follow how the stand-in servers of `tests/extension/adapter/git/gitlab/client/conftest.py` and `tests/module/adoption/capture/browser/stand_in_site.py` are built and stopped, and keep to the lifecycle convention tests.\n- `test_gitlab.py`: one class `TestGitLabRebaseRun`. Render with `PipelineRender().render(config)` for host `gitlab`, `git.rebase-after-merge: true` and `development-branch` `develop`. Take `yaml.safe_load(text)[\"rebase\"]`, join its `script` with line feeds, and run it with `bash -e -c`. The environment is the job's `variables` plus `CI_API_V4_URL=http://127.0.0.1:<port>/api/v4`, `CI_PROJECT_ID=7` and `REBASE_TOKEN=stand-in`. Put a folder first on `PATH` that holds a `python3` link to `sys.executable`. Skip when `shutil.which(\"bash\")` is `None`. Tests:\n  - two merge requests that are behind give two `PUT /api/v4/projects/7/merge_requests/<iid>/rebase` in this one run, and the run exits 0;\n  - one with `diverged_commits_count` 0 gets no rebase and no note;\n  - one with `has_conflicts` gets one `POST .../merge_requests/<iid>/notes`, whose JSON `body` holds `conflicts with` and `develop`, and no rebase;\n  - a `rebase_fails` one gets the same note, and the next merge request is still handled;\n  - every request carries `PRIVATE-TOKEN: stand-in`;\n  - the script holds no `git push` and no `--force`.\n\nUse no `unittest.mock`, and no async test. Follow AGENT.md, \"Tests\".\n\nInterface (the tests and the code meet on it): Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: gitlab` and `git.rebase-after-merge: true`, `texts[\".gitlab-ci.yml\"]` holds the top-level job `rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`. That template is a top-level job, not indented, with the placeholder `{{ development-branch }}` (<D>). `stages:` is unchanged.\n\nRendered job, `yaml.safe_load(text)[\"rebase\"]`:\n- `stage: \".post\"`\n- `image: \"python:3.13-slim\"`\n- `needs: []`\n- `rules: [{if: '$CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH == \"<D>\"'}]`\n- `variables: {BASE: \"<D>\", GIT_STRATEGY: \"none\"}`\n- `script`: a list of strings. Joined with line feeds and run by `bash -e -c`, it runs `python3 - <<'EOF' ... EOF`, which uses the standard library only (`json`, `os`, `urllib.request`, `urllib.parse`, `urllib.error`). It reads the environment variables `CI_API_V4_URL`, `CI_PROJECT_ID`, `REBASE_TOKEN` and `BASE`. Every request carries the header `PRIVATE-TOKEN: <REBASE_TOKEN>`. The script holds no `git push` and no `--force`.\n\nCalls, with `api = f\"{CI_API_V4_URL}/projects/{CI_PROJECT_ID}\"`:\n1. `GET {api}/merge_requests?state=opened&target_branch=<BASE url-quoted>&per_page=100&page=<n>`, with n from 1, until a page is empty or shorter than 100. It gives a JSON list of objects with `iid`.\n2. For each `iid`, `GET {api}/merge_requests/<iid>?include_diverged_commits_count=true` gives an object with `has_conflicts` (bool) and `diverged_commits_count` (int).\n3. When `has_conflicts` is true, the script sends `POST {api}/merge_requests/<iid>/notes` with `Content-Type: application/json` and the body `{\"body\": \"<text>\"}`, where the text holds `conflicts with` and BASE and asks a person to rebase it. There is no rebase.\n4. When `diverged_commits_count` is 0, the merge request is skipped and the script prints a line holding `skipped` and the iid, with no further call for it.\n5. Otherwise, the script sends `PUT {api}/merge_requests/<iid>/rebase` with no body. An HTTP error on it sends the note of step 3.\n6. The script never stops at one merge request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/rebase/run/test_gitlab.py tests/extension/adapter/git/rebase/run/stand_in_gitlab.py` loads with no collection error, and `uv run pytest tests/convention -n 2` passes on the files.",
    "interface": "Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: gitlab` and `git.rebase-after-merge: true`, `texts[\".gitlab-ci.yml\"]` holds the top-level job `rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`. That template is a top-level job, not indented, with the placeholder `{{ development-branch }}` (<D>). `stages:` is unchanged.\n\nRendered job, `yaml.safe_load(text)[\"rebase\"]`:\n- `stage: \".post\"`\n- `image: \"python:3.13-slim\"`\n- `needs: []`\n- `rules: [{if: '$CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH == \"<D>\"'}]`\n- `variables: {BASE: \"<D>\", GIT_STRATEGY: \"none\"}`\n- `script`: a list of strings. Joined with line feeds and run by `bash -e -c`, it runs `python3 - <<'EOF' ... EOF`, which uses the standard library only (`json`, `os`, `urllib.request`, `urllib.parse`, `urllib.error`). It reads the environment variables `CI_API_V4_URL`, `CI_PROJECT_ID`, `REBASE_TOKEN` and `BASE`. Every request carries the header `PRIVATE-TOKEN: <REBASE_TOKEN>`. The script holds no `git push` and no `--force`.\n\nCalls, with `api = f\"{CI_API_V4_URL}/projects/{CI_PROJECT_ID}\"`:\n1. `GET {api}/merge_requests?state=opened&target_branch=<BASE url-quoted>&per_page=100&page=<n>`, with n from 1, until a page is empty or shorter than 100. It gives a JSON list of objects with `iid`.\n2. For each `iid`, `GET {api}/merge_requests/<iid>?include_diverged_commits_count=true` gives an object with `has_conflicts` (bool) and `diverged_commits_count` (int).\n3. When `has_conflicts` is true, the script sends `POST {api}/merge_requests/<iid>/notes` with `Content-Type: application/json` and the body `{\"body\": \"<text>\"}`, where the text holds `conflicts with` and BASE and asks a person to rebase it. There is no rebase.\n4. When `diverged_commits_count` is 0, the merge request is skipped and the script prints a line holding `skipped` and the iid, with no further call for it.\n5. Otherwise, the script sends `PUT {api}/merge_requests/<iid>/rebase` with no body. An HTTP error on it sends the note of step 3.\n6. The script never stops at one merge request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "The git.rebase-after-merge key in GitConfig",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/git/config.py",
      "src/hscaffold/model/core/config/git/exception/git_config_exceptions.py",
      "src/hscaffold/model/core/config/git/exception/__init__.py"
    ],
    "brief": "Add the Proposed key `git.rebase-after-merge` to `GitConfig`, false by default, exactly as the interface pins it. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 8 and 9), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (every new key is optional and keeps today's behaviour), [NFR-MAINT-10 in maintainability](docs/specs/05-non-functional/maintainability.md).\n\n- `config.py`:\n  - add the field with `Field(description=...)` and its `validate_rebase_after_merge` validator (`mode=\"before\"`, no `@classmethod`). It rejects anything that is not a real `bool`, and `None` gives `False`;\n  - list the field under `Attributes:` and in the class `Notes:` (a harness.yaml without it is written back unchanged);\n  - extend `serialize_without_absent_pipeline` to leave the key out of a dump when it is `False`, whichever spelling the handler gives (`rebase-after-merge` or `rebase_after_merge`), and update its docstring.\n- `git_config_exceptions.py`: add `SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException)`, sorted by name after the base, with the docstring of the interface.\n- `exception/__init__.py`: re-export it in the sorted `__all__`.\n\nModels never log. Write messages as AGENT.md, \"Messages\", says. Every existing test of `tests/model/core/config/` must pass unchanged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.git.config`:\n- `class GitConfig(HarnessSection)`: existing (T4.07, T6.04). Every existing field, validator and the serializer keep their names and behaviour.\n  - New field `rebase_after_merge: bool = Field(default=False, description=\"Whether the generated pipeline rebases every open pull request onto the development branch after a merge.\")`. Its YAML key is `rebase-after-merge`, through `HarnessSection`'s alias generator (`git.rebase-after-merge`).\n  - New validator `@field_validator(\"rebase_after_merge\", mode=\"before\") def validate_rebase_after_merge(cls, value: JsonValue) -> bool`. `None` gives `False`, and a real `bool` gives itself. Anything else (strings, ints including 0 and 1, lists, mappings) raises `SEGitConfigInvalidRebaseAfterMerge(cause, action)`, with cause `f\"Invalid git.rebase-after-merge: {value!r}.\"` and action `\"Give true or false.\"`.\n  - The serializer `serialize_without_absent_pipeline(self, handler: Callable[[GitConfig], Dict[str, JsonValue]]) -> Dict[str, JsonValue]` keeps its name and signature. It also leaves out the `rebase-after-merge` key when `rebase_after_merge` is `False`, so `model_dump()` of a config read without the key equals today's dump. When the value is `True`, the dump holds `\"rebase-after-merge\": True`.\n\nModule `hscaffold.model.core.config.git.exception.git_config_exceptions`:\n- `class SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException)`. Its constructor is the one of the other `SEGitConfigInvalid*` exceptions, `(cause: str, action: str)`, and it exposes `.cause` and `.action`. Docstring: `Exception raised when an invalid ``rebase-after-merge`` is provided.`\n\nPackage `hscaffold.model.core.config.git.exception` re-exports `SEGitConfigInvalidRebaseAfterMerge` in its sorted `__all__`.",
    "done_when": "`uv run pytest tests/model/core/config/git -n 2` and `uv run pytest tests/model/core/config tests/core/config -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy src` report nothing on the three files.",
    "interface": "Module `hscaffold.model.core.config.git.config`:\n- `class GitConfig(HarnessSection)`: existing (T4.07, T6.04). Every existing field, validator and the serializer keep their names and behaviour.\n  - New field `rebase_after_merge: bool = Field(default=False, description=\"Whether the generated pipeline rebases every open pull request onto the development branch after a merge.\")`. Its YAML key is `rebase-after-merge`, through `HarnessSection`'s alias generator (`git.rebase-after-merge`).\n  - New validator `@field_validator(\"rebase_after_merge\", mode=\"before\") def validate_rebase_after_merge(cls, value: JsonValue) -> bool`. `None` gives `False`, and a real `bool` gives itself. Anything else (strings, ints including 0 and 1, lists, mappings) raises `SEGitConfigInvalidRebaseAfterMerge(cause, action)`, with cause `f\"Invalid git.rebase-after-merge: {value!r}.\"` and action `\"Give true or false.\"`.\n  - The serializer `serialize_without_absent_pipeline(self, handler: Callable[[GitConfig], Dict[str, JsonValue]]) -> Dict[str, JsonValue]` keeps its name and signature. It also leaves out the `rebase-after-merge` key when `rebase_after_merge` is `False`, so `model_dump()` of a config read without the key equals today's dump. When the value is `True`, the dump holds `\"rebase-after-merge\": True`.\n\nModule `hscaffold.model.core.config.git.exception.git_config_exceptions`:\n- `class SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException)`. Its constructor is the one of the other `SEGitConfigInvalid*` exceptions, `(cause: str, action: str)`, and it exposes `.cause` and `.action`. Docstring: `Exception raised when an invalid ``rebase-after-merge`` is provided.`\n\nPackage `hscaffold.model.core.config.git.exception` re-exports `SEGitConfigInvalidRebaseAfterMerge` in its sorted `__all__`.",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "PipelineRender appends the rebase job and reports a host that cannot rebase",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K05"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/render.py"
    ],
    "brief": "Teach `PipelineRender` (`src/hscaffold/module/setup/generation/pipeline/render.py`) the rebase job, exactly as the interface pins it. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 8 and 9: one run per merge on GitHub and GitLab, and a host that cannot do it reports the lack), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), and the [repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\n- Add `REBASE_PART` and `REBASE_OPERATION`, both listed under `Attributes:`.\n- Add `_rebase(config, parts)`, modelled on `_release`.\n- In `render()`, compute the release from the pack and project jobs first, then append the rebase job to the `jobs` value only when it is not empty. Appending an empty string would add a line feed and change today's bytes.\n- Add the public `rebase_lack(config)`. It reuses `_files(config)` to find the adapter's template folder and the files, and checks for the part next to each pipeline file's template. Build the reason from the adapter's `DISPLAY_NAME`, never from a branch on the host's name: \"a host differs only by its templates\".\n- Log as AGENT.md says: DEBUG for decisions, WARNING for the lack, lazy arguments, and no file content.\n\nDo not change any adapter (`src/hscaffold/extension/adapter/git/**`) or any template: K07 and K08 add the GitHub and GitLab parts. Bitbucket and plain stay as they are and are reported. With the key false or absent, the output of every host must stay byte for byte the same (NFR-MAINT-10 of [maintainability](docs/specs/05-non-functional/maintainability.md)), and every existing pipeline test must pass unchanged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.pipeline.render`:\n- `class PipelineRender`: existing. These keep their signatures: `__init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, `paths(self, config: HarnessConfig) -> List[str]`, and `render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`.\n  - New `REBASE_PART: ClassVar[str] = \"rebase.yml\"`: the part, in the folder of the pipeline template (`src/hscaffold/conf/templates/adapter/git/<host>/pipeline/`, beside `release.yml`), that holds the rebase job.\n  - New `REBASE_OPERATION: ClassVar[str] = \"rebase-after-merge\"`: the operation the `Degradation` names.\n  - New private `_rebase(self, config: HarnessConfig, parts: Path) -> str`. It gives `\"\"` when `config.git.rebase_after_merge` is `False`. When the key is true and `parts / REBASE_PART` is missing, it gives `\"\"` and logs a WARNING. Otherwise it gives `TemplateRenderer().fill` of the part with `{\"development-branch\": config.git.development_branch, \"main-branch\": config.git.main_branch}`, with trailing line feeds removed.\n  - `render()`: a non-empty rebase job is appended after every pack job and project job, to the value of the `jobs` placeholder only. The release job's `needs` are computed from the jobs without it, so the release never waits for the rebase. An empty rebase adds nothing, not even a line feed, so with the key false or absent every host's text is byte for byte today's.\n  - New public `rebase_lack(self, config: HarnessConfig) -> Optional[Degradation]`. It gives `None` when `config.git.rebase_after_merge` is `False`, or when the configured host gives pipeline files and its pipeline template folder holds `REBASE_PART`. Otherwise it logs a WARNING and returns `Degradation(operation=\"rebase-after-merge\", reason=<one sentence naming the host's DISPLAY_NAME that says it cannot rebase the open pull requests after a merge>, instead=<one sentence that says a person rebases the open pull requests onto <development-branch> after each merge>)`. It never raises, and it has no branch on a host's name.\n\nModel `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation(operation: str, reason: str, instead: str, off: bool = False)`, existing.\n\nRendered shape with the key true:\n- github: the only path is `.github/workflows/ci.yml`. In `yaml.safe_load(text)[\"jobs\"][\"rebase\"]`: `if: \"github.event_name == 'push' && github.ref == 'refs/heads/<D>'\"`, `runs-on: ubuntu-latest`, `concurrency: {group: \"rebase-<D>\", cancel-in-progress: false}`, `permissions: {contents: write, pull-requests: write}`, and `env: {GH_TOKEN: \"${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}\", GH_REPO: \"${{ github.repository }}\", BASE: \"<D>\"}`. It has no `needs` and no `strategy`, and exactly one step with `run`.\n- gitlab: the only path is `.gitlab-ci.yml`. In `yaml.safe_load(text)[\"rebase\"]`: `stage: \".post\"`, `image: \"python:3.13-slim\"`, `needs: []`, `rules: [{if: '$CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH == \"<D>\"'}]`, and `variables: {BASE: \"<D>\", GIT_STRATEGY: \"none\"}`. `script` is a list of strings that reads `REBASE_TOKEN` from the environment. `stages:` is unchanged.\n- bitbucket and plain: the text is the same as with the key false (plain renders `({}, {})`), and `rebase_lack` gives the `Degradation`.\n\n<D> is `config.git.development_branch`.",
    "done_when": "`uv run pytest tests/extension/adapter/git/rebase/test_lack.py -k \"not github and not gitlab\" -n 2` passes. So do `uv run pytest tests/extension/adapter/git/rebase/test_render.py -k \"false or absent\" -n 2`, `uv run pytest tests/extension/adapter/git/pipeline tests/module/setup/generation -n 2` (unchanged, AC5 and AC8) and `uv run pytest tests/convention -n 2`. `uv run ruff check` and `uv run mypy src` report nothing on the file.",
    "interface": "Module `hscaffold.module.setup.generation.pipeline.render`:\n- `class PipelineRender`: existing. These keep their signatures: `__init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, `paths(self, config: HarnessConfig) -> List[str]`, and `render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`.\n  - New `REBASE_PART: ClassVar[str] = \"rebase.yml\"`: the part, in the folder of the pipeline template (`src/hscaffold/conf/templates/adapter/git/<host>/pipeline/`, beside `release.yml`), that holds the rebase job.\n  - New `REBASE_OPERATION: ClassVar[str] = \"rebase-after-merge\"`: the operation the `Degradation` names.\n  - New private `_rebase(self, config: HarnessConfig, parts: Path) -> str`. It gives `\"\"` when `config.git.rebase_after_merge` is `False`. When the key is true and `parts / REBASE_PART` is missing, it gives `\"\"` and logs a WARNING. Otherwise it gives `TemplateRenderer().fill` of the part with `{\"development-branch\": config.git.development_branch, \"main-branch\": config.git.main_branch}`, with trailing line feeds removed.\n  - `render()`: a non-empty rebase job is appended after every pack job and project job, to the value of the `jobs` placeholder only. The release job's `needs` are computed from the jobs without it, so the release never waits for the rebase. An empty rebase adds nothing, not even a line feed, so with the key false or absent every host's text is byte for byte today's.\n  - New public `rebase_lack(self, config: HarnessConfig) -> Optional[Degradation]`. It gives `None` when `config.git.rebase_after_merge` is `False`, or when the configured host gives pipeline files and its pipeline template folder holds `REBASE_PART`. Otherwise it logs a WARNING and returns `Degradation(operation=\"rebase-after-merge\", reason=<one sentence naming the host's DISPLAY_NAME that says it cannot rebase the open pull requests after a merge>, instead=<one sentence that says a person rebases the open pull requests onto <development-branch> after each merge>)`. It never raises, and it has no branch on a host's name.\n\nModel `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation(operation: str, reason: str, instead: str, off: bool = False)`, existing.\n\nRendered shape with the key true:\n- github: the only path is `.github/workflows/ci.yml`. In `yaml.safe_load(text)[\"jobs\"][\"rebase\"]`: `if: \"github.event_name == 'push' && github.ref == 'refs/heads/<D>'\"`, `runs-on: ubuntu-latest`, `concurrency: {group: \"rebase-<D>\", cancel-in-progress: false}`, `permissions: {contents: write, pull-requests: write}`, and `env: {GH_TOKEN: \"${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}\", GH_REPO: \"${{ github.repository }}\", BASE: \"<D>\"}`. It has no `needs` and no `strategy`, and exactly one step with `run`.\n- gitlab: the only path is `.gitlab-ci.yml`. In `yaml.safe_load(text)[\"rebase\"]`: `stage: \".post\"`, `image: \"python:3.13-slim\"`, `needs: []`, `rules: [{if: '$CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH == \"<D>\"'}]`, and `variables: {BASE: \"<D>\", GIT_STRATEGY: \"none\"}`. `script` is a list of strings that reads `REBASE_TOKEN` from the environment. `stages:` is unchanged.\n- bitbucket and plain: the text is the same as with the key false (plain renders `({}, {})`), and `rebase_lack` gives the `Degradation`.\n\n<D> is `config.git.development_branch`.",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "README of model/core/config: the git.rebase-after-merge key",
    "agent": "doc-writer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md"
    ],
    "brief": "Update `src/hscaffold/model/core/config/README.md` for the new `git` key `rebase-after-merge`: a `bool`, false by default, Proposed in [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md). It is validated by `validate_rebase_after_merge`, raises `SEGitConfigInvalidRebaseAfterMerge` for anything but true or false, and is left out of a dump when false, so that a harness.yaml without it round-trips unchanged ([D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Add it to the field table of `GitConfig`, the exception table and the Mermaid class diagram where `GitConfig` appears. Keep the README's shape, as the `readme` skill (`.claude/skills/readme/`) and TKT-29 say. Draw no graph, and do not touch `.graphify/`. This file is held by T5.15, so the run starts it once T5.15 has merged.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K07",
    "title": "GitHub rebase job template",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K03",
      "K06"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml"
    ],
    "brief": "Write the GitHub rebase job part `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`. `PipelineRender` appends it to the jobs of `.github/workflows/ci.yml` when `git.rebase-after-merge` is true. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 4, 7 and 8: one run per merge, the host's schema, and no secret, with tokens named as the host's own secrets), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) (nothing is forced), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md). Technical page: [GitHub adapter](docs/technical/adapters/github.md#ci-pipeline).\n\n- Model the indentation and style on `pipeline/release.yml` of the same folder: a job two spaces under `jobs:`, separated from the job before it the way `job.yml` and `release.yml` are.\n- The only placeholders are kebab names in `{{ }}` (`{{ development-branch }}`). GitHub expressions `${{ secrets.X }}` and `${{ github.repository }}` are left as they are by `TemplateRenderer`, and no other lower-case kebab name may appear between double braces.\n- The script uses the GitHub CLI only, as the contract says. It uses no `git`, no `--force`, no `actions/checkout` and no token literal.\n- Do not change `ci.yml`, `release.yml` or any other file.\n\nInterface (the tests and the code meet on it): Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: github` and `git.rebase-after-merge: true`, `texts[\".github/workflows/ci.yml\"]` holds the job `jobs.rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`. That template is a job indented two spaces under `jobs:`, like `pipeline/release.yml`, with the placeholder `{{ development-branch }}` (<D>).\n\nRendered job, `yaml.safe_load(text)[\"jobs\"][\"rebase\"]`:\n- `if: \"github.event_name == 'push' && github.ref == 'refs/heads/<D>'\"`\n- `runs-on: ubuntu-latest`\n- `concurrency: {group: \"rebase-<D>\", cancel-in-progress: false}`\n- `permissions: {contents: write, pull-requests: write}`\n- `env: {GH_TOKEN: \"${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}\", GH_REPO: \"${{ github.repository }}\", BASE: \"<D>\"}`\n- no `needs`, no `strategy`; `steps` is exactly one step with a `name` and a `run`, and no `uses`.\n\nScript contract. The `run` is bash, run with `-e`. It reads only `GH_REPO`, `BASE` and `gh` on `PATH`, and holds no `git` command and no `--force`.\n1. `gh pr list --repo \"$GH_REPO\" --base \"$BASE\" --state open --limit 1000 --json number,headRefOid,mergeable --jq '.[] | \"\\(.number) \\(.headRefOid) \\(.mergeable)\"'` prints one line `<number> <sha> <MERGEABLE|CONFLICTING|UNKNOWN>` for each open pull request.\n2. For a `CONFLICTING` one, the script calls `gh pr comment <number> --repo \"$GH_REPO\" --body \"<text>\"`, where the text holds `conflicts with` and the value of `$BASE` and asks a person to rebase it. Nothing else is called for it.\n3. Otherwise, `gh api \"repos/$GH_REPO/compare/$BASE...<sha>\" --jq .behind_by` prints an integer.\n   - `0`: the pull request is skipped and the script prints a line holding `skipped` and the number, with no further call for it.\n   - Above `0`: the script calls `gh pr update-branch <number> --repo \"$GH_REPO\" --rebase`. If that exits non-zero, it calls the comment of step 2.\n4. The script never stops at one pull request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.",
    "done_when": "`uv run pytest tests/extension/adapter/git/rebase -k github -n 2` passes (render, syntax with `HostSchema('github')`, manifest and drift, the run against the stand-in gh, and the lack being `None`). `uv run pytest tests/extension/adapter/git/pipeline -n 2` and `uv run pytest tests/convention -n 2` pass unchanged.",
    "interface": "Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: github` and `git.rebase-after-merge: true`, `texts[\".github/workflows/ci.yml\"]` holds the job `jobs.rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`. That template is a job indented two spaces under `jobs:`, like `pipeline/release.yml`, with the placeholder `{{ development-branch }}` (<D>).\n\nRendered job, `yaml.safe_load(text)[\"jobs\"][\"rebase\"]`:\n- `if: \"github.event_name == 'push' && github.ref == 'refs/heads/<D>'\"`\n- `runs-on: ubuntu-latest`\n- `concurrency: {group: \"rebase-<D>\", cancel-in-progress: false}`\n- `permissions: {contents: write, pull-requests: write}`\n- `env: {GH_TOKEN: \"${{ secrets.REBASE_TOKEN || secrets.GITHUB_TOKEN }}\", GH_REPO: \"${{ github.repository }}\", BASE: \"<D>\"}`\n- no `needs`, no `strategy`; `steps` is exactly one step with a `name` and a `run`, and no `uses`.\n\nScript contract. The `run` is bash, run with `-e`. It reads only `GH_REPO`, `BASE` and `gh` on `PATH`, and holds no `git` command and no `--force`.\n1. `gh pr list --repo \"$GH_REPO\" --base \"$BASE\" --state open --limit 1000 --json number,headRefOid,mergeable --jq '.[] | \"\\(.number) \\(.headRefOid) \\(.mergeable)\"'` prints one line `<number> <sha> <MERGEABLE|CONFLICTING|UNKNOWN>` for each open pull request.\n2. For a `CONFLICTING` one, the script calls `gh pr comment <number> --repo \"$GH_REPO\" --body \"<text>\"`, where the text holds `conflicts with` and the value of `$BASE` and asks a person to rebase it. Nothing else is called for it.\n3. Otherwise, `gh api \"repos/$GH_REPO/compare/$BASE...<sha>\" --jq .behind_by` prints an integer.\n   - `0`: the pull request is skipped and the script prints a line holding `skipped` and the number, with no further call for it.\n   - Above `0`: the script calls `gh pr update-branch <number> --repo \"$GH_REPO\" --rebase`. If that exits non-zero, it calls the comment of step 2.\n4. The script never stops at one pull request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.",
    "wave": 4
  },
  {
    "id": "K08",
    "title": "GitLab rebase job template",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K04",
      "K06"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml"
    ],
    "brief": "Write the GitLab rebase job part `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`. `PipelineRender` appends it to the jobs of `.gitlab-ci.yml` when `git.rebase-after-merge` is true. Specs: [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criteria 4, 7 and 8), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) (nothing is forced), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md). Technical page: [GitLab adapter](docs/technical/adapters/gitlab.md#ci-pipeline).\n\n- Model the style on `pipeline/release.yml` of the same folder, but as a job of the built-in `.post` stage, so that `stages:` in `ci.yml` stays unchanged.\n- The script is a `python3 - <<'EOF'` heredoc inside a `- |` block. It uses the standard library only, and lets the host do the rebase through `PUT .../rebase`. It never pushes and never forces.\n- Never write `{{` or `}}` inside the Python code: `TemplateRenderer` reads `{{ name }}`. Use single braces in f-strings.\n- The token is the CI/CD variable `REBASE_TOKEN`, read from the environment. The job token cannot rebase.\n- Do not change `ci.yml`, `release.yml` or any other file.\n\nInterface (the tests and the code meet on it): Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: gitlab` and `git.rebase-after-merge: true`, `texts[\".gitlab-ci.yml\"]` holds the top-level job `rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`. That template is a top-level job, not indented, with the placeholder `{{ development-branch }}` (<D>). `stages:` is unchanged.\n\nRendered job, `yaml.safe_load(text)[\"rebase\"]`:\n- `stage: \".post\"`\n- `image: \"python:3.13-slim\"`\n- `needs: []`\n- `rules: [{if: '$CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH == \"<D>\"'}]`\n- `variables: {BASE: \"<D>\", GIT_STRATEGY: \"none\"}`\n- `script`: a list of strings. Joined with line feeds and run by `bash -e -c`, it runs `python3 - <<'EOF' ... EOF`, which uses the standard library only (`json`, `os`, `urllib.request`, `urllib.parse`, `urllib.error`). It reads the environment variables `CI_API_V4_URL`, `CI_PROJECT_ID`, `REBASE_TOKEN` and `BASE`. Every request carries the header `PRIVATE-TOKEN: <REBASE_TOKEN>`. The script holds no `git push` and no `--force`.\n\nCalls, with `api = f\"{CI_API_V4_URL}/projects/{CI_PROJECT_ID}\"`:\n1. `GET {api}/merge_requests?state=opened&target_branch=<BASE url-quoted>&per_page=100&page=<n>`, with n from 1, until a page is empty or shorter than 100. It gives a JSON list of objects with `iid`.\n2. For each `iid`, `GET {api}/merge_requests/<iid>?include_diverged_commits_count=true` gives an object with `has_conflicts` (bool) and `diverged_commits_count` (int).\n3. When `has_conflicts` is true, the script sends `POST {api}/merge_requests/<iid>/notes` with `Content-Type: application/json` and the body `{\"body\": \"<text>\"}`, where the text holds `conflicts with` and BASE and asks a person to rebase it. There is no rebase.\n4. When `diverged_commits_count` is 0, the merge request is skipped and the script prints a line holding `skipped` and the iid, with no further call for it.\n5. Otherwise, the script sends `PUT {api}/merge_requests/<iid>/rebase` with no body. An HTTP error on it sends the note of step 3.\n6. The script never stops at one merge request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.",
    "done_when": "`uv run pytest tests/extension/adapter/git/rebase -k gitlab -n 2` passes (render, syntax with `HostSchema('gitlab')`, manifest and drift, the run against the stand-in GitLab API, and the lack being `None`). `uv run pytest tests/extension/adapter/git/pipeline -n 2` and `uv run pytest tests/convention -n 2` pass unchanged.",
    "interface": "Rendering: `hscaffold.module.setup.generation.pipeline.render.PipelineRender().render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. With `git.host: gitlab` and `git.rebase-after-merge: true`, `texts[\".gitlab-ci.yml\"]` holds the top-level job `rebase`, filled from the template `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`. That template is a top-level job, not indented, with the placeholder `{{ development-branch }}` (<D>). `stages:` is unchanged.\n\nRendered job, `yaml.safe_load(text)[\"rebase\"]`:\n- `stage: \".post\"`\n- `image: \"python:3.13-slim\"`\n- `needs: []`\n- `rules: [{if: '$CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH == \"<D>\"'}]`\n- `variables: {BASE: \"<D>\", GIT_STRATEGY: \"none\"}`\n- `script`: a list of strings. Joined with line feeds and run by `bash -e -c`, it runs `python3 - <<'EOF' ... EOF`, which uses the standard library only (`json`, `os`, `urllib.request`, `urllib.parse`, `urllib.error`). It reads the environment variables `CI_API_V4_URL`, `CI_PROJECT_ID`, `REBASE_TOKEN` and `BASE`. Every request carries the header `PRIVATE-TOKEN: <REBASE_TOKEN>`. The script holds no `git push` and no `--force`.\n\nCalls, with `api = f\"{CI_API_V4_URL}/projects/{CI_PROJECT_ID}\"`:\n1. `GET {api}/merge_requests?state=opened&target_branch=<BASE url-quoted>&per_page=100&page=<n>`, with n from 1, until a page is empty or shorter than 100. It gives a JSON list of objects with `iid`.\n2. For each `iid`, `GET {api}/merge_requests/<iid>?include_diverged_commits_count=true` gives an object with `has_conflicts` (bool) and `diverged_commits_count` (int).\n3. When `has_conflicts` is true, the script sends `POST {api}/merge_requests/<iid>/notes` with `Content-Type: application/json` and the body `{\"body\": \"<text>\"}`, where the text holds `conflicts with` and BASE and asks a person to rebase it. There is no rebase.\n4. When `diverged_commits_count` is 0, the merge request is skipped and the script prints a line holding `skipped` and the iid, with no further call for it.\n5. Otherwise, the script sends `PUT {api}/merge_requests/<iid>/rebase` with no body. An HTTP error on it sends the note of step 3.\n6. The script never stops at one merge request. It exits 0 once each one is rebased, skipped or reported, and exits non-zero only when step 1 fails.",
    "wave": 4
  },
  {
    "id": "K10",
    "title": "READMEs of module/setup and conf: the rebase job and its templates",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Document the rebase of open pull requests after a merge ([REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).\n\n- `src/hscaffold/module/setup/README.md`, where `PipelineRender` is described:\n  - `REBASE_PART` and `REBASE_OPERATION`;\n  - with `git.rebase-after-merge` true, the `rebase` job of the host's `pipeline/rebase.yml` is appended after the other jobs and the release never waits for it;\n  - with the key false or absent, the output is byte for byte today's;\n  - `rebase_lack(config)` returns a `Degradation` and logs a WARNING for a host with no part (Bitbucket) or no pipeline (plain);\n  - update the method table and the Mermaid diagram.\n- `src/hscaffold/conf/README.md`, where the Git adapters' pipeline templates are listed: add `templates/adapter/git/github/pipeline/rebase.yml` and `templates/adapter/git/gitlab/pipeline/rebase.yml`, what each job does (one run per push to the development branch, the host's own rebase, skipping a pull request that is up to date, a comment on a conflict, nothing forced) and the secret each names (`REBASE_TOKEN`, falling back to `GITHUB_TOKEN` on GitHub; `REBASE_TOKEN` on GitLab). Note that the Bitbucket templates are unchanged.\n\nKeep each README's shape (`readme` skill, TKT-29). Draw no graph, and do not touch `.graphify/`. `src/hscaffold/conf/README.md` is held by T5.15, so the run starts this task once T5.15 has merged.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K11",
    "title": "Technical pages of the GitHub and GitLab adapters: the rebase after a merge",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08"
    ],
    "files": [
      "docs/technical/adapters/github.md",
      "docs/technical/adapters/gitlab.md",
      "docs/technical/README.md"
    ],
    "brief": "`docs/technical/adapters/github.md` (section CI pipeline, around the line \"Not in the pipeline yet: the rebase of open pull requests after a merge (`git.rebase-after-merge`, ticket T6.16)\") and `docs/technical/adapters/gitlab.md` (the line \"the rebase of open merge requests after a merge, `git.rebase-after-merge`\") still say the rebase is missing. Update both pages to describe the rebase job that is now there, as [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) define it.\n\n- Both pages: the key, false by default; the job in the CI file, run once per push to the development branch; the host's own rebase (`gh pr update-branch --rebase` on GitHub, `PUT /merge_requests/:iid/rebase` on GitLab); an up-to-date pull request is skipped; a conflict is commented on and never forced.\n- GitHub: the token is `secrets.REBASE_TOKEN`, falling back to `secrets.GITHUB_TOKEN`. A branch updated with `GITHUB_TOKEN` starts no new checks, so a project that needs the checks to run again sets `REBASE_TOKEN`.\n- GitLab: the `REBASE_TOKEN` CI/CD variable, the `.post` stage and the `python:3.13-slim` image.\n- Bitbucket and plain Git report the lack through `PipelineRender.rebase_lack`.\n- Update `docs/technical/README.md` only if its index describes these pages' content. Otherwise leave it as it is.\n\nDo not touch `docs/technical/configuration.md`, which T5.15 holds, nor `docs/specs/`.",
    "done_when": "Neither page says the rebase is missing any more, both describe the job with its token and its conflict handling, and `python3 .claude/scripts/docs/readmes.py check --folder docs/technical` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "READMEs of the GitHub, GitLab and Bitbucket adapters: the rebase after a merge",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/github/README.md",
      "src/hscaffold/extension/adapter/git/gitlab/README.md",
      "src/hscaffold/extension/adapter/git/bitbucket/README.md"
    ],
    "brief": "The adapter READMEs still say the rebase after a merge comes with T6.16: `github/README.md` around line 274, `gitlab/README.md` around line 172 (\"Not in it yet: ... the rebase of open merge requests after a merge\") and `bitbucket/README.md` around lines 233-234. Update them to match [REQ-T03-06](docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) criterion 8.\n\n- GitHub and GitLab: with `git.rebase-after-merge` true, the pipeline gets a `rebase` job from `conf/templates/adapter/git/<host>/pipeline/rebase.yml`, as [D56](docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) places templates, run once per merge into the development branch ([D42](docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)). It skips a pull request that is up to date and comments on a conflict without forcing ([BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)). The secret it names is `REBASE_TOKEN` (with the `GITHUB_TOKEN` fallback on GitHub). With the key false or absent, nothing changes ([D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).\n- Bitbucket: it has no rebase job, and with the key true `PipelineRender.rebase_lack` reports the lack.\n\nKeep each README's shape (`readme` skill, TKT-29). Draw no graph, do not touch `.graphify/`, and change no code.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/github`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/gitlab` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/bitbucket` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
