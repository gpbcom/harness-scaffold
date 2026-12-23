# 🎫 T4.17: Pipelines of projects with images, an API or front ends

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md)
- [📌 REQ-T03-06: The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📌 REQ-T07-03: Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📜 D42: CI minutes spent where they find faults](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T4.17 adds four safeguards to the CI pipelines that the engine renders for GitHub, GitLab and Bitbucket. They are one image tag per run with signing retried, Playwright gated on changed paths, each openapi.json exported under two hash seeds and compared, and an image scan on a fresh build without cache. A project turns them on with a new, optional `git.pipeline` section of harness.yaml. When the section is absent or sets nothing, the rendered pipeline is byte for byte the one from T4.07 (REQ-T03-08 criteria 5 and 8, D47).

**Plan in five waves**
- **Wave 1, seven test-writer tasks, one behaviour each:**
  - K01: the new models.
  - K02: the image tag and the signing retries.
  - K03: the scan on a fresh build.
  - K04: the Playwright filter on changed paths.
  - K05: the double export of the API document under two hash seeds.
  - K06: the bare project, checked against SHA-256 digests of today's renders, which K06 records before any code changes.
  - K07: each host's schema check and the manifest, drift and overrides.
- **Wave 2, K08:** the Pydantic models `PipelineConfig`, `PipelineImage` and `ApiDocument`, and the new `GitConfig.pipeline` field.
- **Wave 3, K09:** `ProjectJobRender` in `module/setup/generation/pipeline/project/`, wired into `PipelineRender.render` without changing any public signature, plus GitHub's three templates as the reference host.
- **Wave 4, K10 and K11:** the GitLab and Bitbucket templates, in parallel, filling the same placeholders.
- **Wave 5, K12:** updates the READMEs and `.graphify/` folders of `module/setup`, `conf` and `model/core/config`.

**What this plan does not touch**
- The adapters' Python (`github.py`, `gitlab.py`, `bitbucket.py`, `host.py`), which T7.01 holds: their `pipeline_files` stays as it is.
- Files that T3.37 holds, with one exception, `model/core/config/README.md` and its `.graphify/` folder. The README check requires one task of this ticket to own them, so the ticket waits for T3.37 to finish (see the assumptions).

## 🧐 Assumptions

- The roadmap row cites REQ-T03-08 but no use case or business rule, so the acceptance criteria name the requirement's own criteria.
- REQ-T03-08 is still proposed: the tag made of the commit identifier and the run number, up to three signing retries and `PYTHONHASHSEED` for Python projects are "(Proposed)" values, taken as written until the owner confirms them.
- T4.07 is taken as merged, as the roadmap's sprint order gives its pipelines as the base this ticket extends.
- The `docs/technical/adapters/` pages describe the adapters, not the pipelines, so none is linked as a design page.
- The pipeline templates go in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/project/, beside T4.07's ci.yml, job.yml and step.yml. The roadmap row names src/hscaffold/extension/adapter/git/<host>/templates/, but T5.28 moved every template to conf/templates/ (AGENT.md: YAML lives only in src/hscaffold/conf/).
- No specification names the 'new keys' of REQ-T03-08 criterion 8. They are taken as one optional git.pipeline section of harness.yaml, which a project fills in explicitly; the engine detects nothing from the project's files. When the section is absent, or sets no image, API document or front end, the pipeline is today's, byte for byte (D47).
- The engine assumes no signing, scanning, export or Playwright tool. The project gives each command (sign-command, scan-command, export-command, playwright-command), and the pipeline runs it with IMAGE set to the tagged image reference where it applies.
- The '(Proposed)' values of REQ-T03-08 are used as written until the owner confirms them: the tag is the commit identifier and the run number, signing gets up to 3 attempts, and the seed variable defaults to PYTHONHASHSEED. The two seeds are '1' and '2', any two different values satisfying the requirement.
- The export command writes the API document at its configured path. The pipeline runs it once per seed and compares the two outputs with cmp.
- A fresh package layer is forced by building the image with docker build --pull --no-cache before the scan. Docker is the image builder on the three hosts: GitLab with the docker:dind service, Bitbucket with its docker service.
- On GitLab every new job stays in the existing stage checks, so that the base stages line, and with it a bare project's file, is unchanged.
- On GitHub, Playwright is gated by a job named changes that compares the changed paths with git diff, as D42's scope job does, because a workflow's paths filter cannot apply to a single job.
- The adapters' Python (github.py, gitlab.py, bitbucket.py, host.py), which T7.01 holds, is not changed: each pipeline_files still gives the one pipeline file, and the new jobs come from PipelineRender and the templates only.
- src/hscaffold/model/core/config/README.md and its .graphify/ are held by the open ticket T3.37. TKT-29 makes this ticket own them because it changes the git config model below that folder, so the ticket waits for T3.37 to finish before it starts. T3.37's other files, harness/config/config.py among them, are not touched.
- The tests check the rendered text against each host's offline JSON schema of tests/extension/adapter/git/pipeline/schema/. They run neither Docker nor shell, so they pass on Linux, macOS and Windows (Platforms budget).
- The bare-project test pins SHA-256 digests of today's renders, which K06 records before any code of the ticket changes. Digests, not copies of the files, keep the test free of Windows line endings.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08) | 1 of 1 |
| 3 | [K09](#k09) | 1 of 1 |
| 4 | [K10](#k10), [K11](#k11) | 2 of 2 |
| 5 | [K12](#k12) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the git.pipeline models and the GitConfig.pipeline field | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the image tag per run and the retried signing | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the image scan on a fresh package layer | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests of the Playwright job gated on front ends, API documents and the stack | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests of each openapi.json exported under two hash seeds and compared | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K06](#k06) Tests that a bare project's pipeline stays byte for byte today's | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K07](#k07) Tests of the host syntax check and the managed pipeline with every safeguard | 🧪 test-writer | none | [K09](#k09) |
| 2 | [K08](#k08) The git.pipeline models and the GitConfig.pipeline field | 🐍 implementer | [K01](#k01) | [K09](#k09), [K12](#k12) |
| 3 | [K09](#k09) ProjectJobRender, wired into PipelineRender, with GitHub's templates | 🐍 implementer | [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | [K10](#k10), [K11](#k11), [K12](#k12) |
| 4 | [K10](#k10) GitLab's templates of the image, scan and Playwright jobs | 🐍 implementer | [K09](#k09) | [K12](#k12) |
| 4 | [K11](#k11) Bitbucket's templates of the image, scan and Playwright steps | 🐍 implementer | [K09](#k09) | [K12](#k12) |
| 5 | [K12](#k12) READMEs of module/setup, conf and model/core/config | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the git.pipeline models and the GitConfig.pipeline field"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the image tag per run and the retried signing"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the image scan on a fresh package layer"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the Playwright job gated on front ends, API documents and the stack"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of each openapi.json exported under two hash seeds and compared"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests that a bare project's pipeline stays byte for byte today's"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the host syntax check and the managed pipeline with every safeguard"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The git.pipeline models and the GitConfig.pipeline field"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>ProjectJobRender, wired into PipelineRender, with GitHub's templates"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>GitLab's templates of the image, scan and Playwright jobs"]:::implementer
    K11["K11 · 🐍 implementer<br/>Bitbucket's templates of the image, scan and Playwright steps"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 📝 doc-writer<br/>READMEs of module/setup, conf and model/core/config"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K09
  K04 --> K09
  K05 --> K09
  K06 --> K09
  K07 --> K09
  K08 --> K09
  K09 --> K10
  K09 --> K11
  K08 --> K12
  K09 --> K12
  K10 --> K12
  K11 --> K12
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the git.pipeline models and the GitConfig.pipeline field

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/git/pipeline/test_config.py`
- `tests/model/core/config/git/pipeline/image/test_image.py`
- `tests/model/core/config/git/pipeline/document/test_document.py`
- `tests/model/core/config/git/test_config.py`

**Done when:** `uv run pytest tests/model/core/config/git -n 2` collects every new test, and the only failures are imports or assertions about the interface not yet built. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/model/core/config/git` passes.

**Brief:**

Write the tests of the new optional `git.pipeline` section of harness.yaml before its code (TKT-4). The section gives a project the four safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) and keeps today's behaviour when absent (criterion 8, D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Create:
- `tests/model/core/config/git/pipeline/image/test_image.py`, one `TestPipelineImage` class.
- `tests/model/core/config/git/pipeline/document/test_document.py`, one `TestApiDocument` class.
- `tests/model/core/config/git/pipeline/test_config.py`, one `TestPipelineConfig` class.

Each class has the six tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Build the models with `Model.model_validate({...})` using kebab-case keys (`export-command`, `seed-variable`, `sign-command`, `api-documents`, `front-ends`, `stack-files`, `playwright-command`).

Also cover:
- Each field's own exception with `pytest.raises`, parametrised over the bad values: empty or whitespace strings, absolute paths, `..` segments, a bool, a lower-case or dashed seed variable.
- `SEPipelineConfigNoImage` for a sign or scan command without images.
- `SEPipelineConfigNoPlaywright` for front ends without a Playwright command, and the reverse.
- `is_empty()`: true for `{}` and for a section with only `stack-files`, false once an image, an API document or a front end is set.
- Unknown keys raise `SEHarnessConfigUnknownKey`.

In the existing `tests/model/core/config/git/test_config.py` (class `TestGitConfig`), add tests that:
- `pipeline` defaults to `None`;
- a mapping becomes a `PipelineConfig`;
- a non-mapping value (a string, a list) raises `SEGitConfigInvalidPipeline`;
- `model_dump(mode="json", exclude_none=True)` of a `GitConfig` without `pipeline` holds no `pipeline` key, so harness.yaml is written back unchanged.

Keep its existing tests unchanged. Follow AGENT.md, "Tests": no `__init__.py`, sentence names, no mocks. Import exceptions from their `exception` packages.

Interface (the tests and the code meet on it): Base (prerequisite, unchanged): hscaffold.model.core.config.harness_section.HarnessSection (pydantic BaseModel). It forbids extra keys, is frozen, validates defaults, and reads and writes kebab-case aliases while fields stay snake_case. It refuses unknown, missing and credential keys with SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigCredential and SEHarnessConfigInvalidSection, from hscaffold.model.core.config.harness.config.exception. The root of the new exception families is SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception. Every new exception takes (message, hint) like the existing SEGitConfig* exceptions.

1. Module hscaffold.model.core.config.git.pipeline.image.image
   class PipelineImage(HarnessSection)
   - SECTION: ClassVar[str] = "git.pipeline.images"
   - name: str, required. The image repository, such as "registry.example.com/acme/api". Stripped, not empty, no whitespace. Raises SEPipelineImageInvalidName.
   - file: str = "Dockerfile". Relative POSIX path: stripped, not empty, not absolute, no ".." segment. None becomes the default. Raises SEPipelineImageInvalidFile.
   - context: str = ".". Relative POSIX folder, same rules. None becomes the default. Raises SEPipelineImageInvalidContext.
   Exceptions in package hscaffold.model.core.config.git.pipeline.image.exception (file pipeline_image_exceptions.py): SEInvalidPipelineImageException(SEInvalidHarnessConfigException), then SEPipelineImageInvalidContext, SEPipelineImageInvalidFile and SEPipelineImageInvalidName, each subclassing SEInvalidPipelineImageException.

2. Module hscaffold.model.core.config.git.pipeline.document.document
   class ApiDocument(HarnessSection)
   - SECTION: ClassVar[str] = "git.pipeline.api-documents"
   - path: str, required. Relative POSIX path of the committed openapi.json, same path rules as PipelineImage.file. Raises SEApiDocumentInvalidPath.
   - export_command: str, required, YAML key export-command. Stripped, not empty. Raises SEApiDocumentInvalidExportCommand.
   - seed_variable: str = "PYTHONHASHSEED", YAML key seed-variable. Matches ^[A-Z_][A-Z0-9_]*$. None becomes the default. Raises SEApiDocumentInvalidSeedVariable.
   Exceptions in package hscaffold.model.core.config.git.pipeline.document.exception (file api_document_exceptions.py): SEInvalidApiDocumentException(SEInvalidHarnessConfigException), then SEApiDocumentInvalidExportCommand, SEApiDocumentInvalidPath and SEApiDocumentInvalidSeedVariable, each subclassing SEInvalidApiDocumentException.

3. Module hscaffold.model.core.config.git.pipeline.config
   class PipelineConfig(HarnessSection)
   - SECTION: ClassVar[str] = "git.pipeline"
   - images: List[PipelineImage] = []. Not a list raises SEPipelineConfigInvalidImages. Items are validated by PipelineImage, which raises its own exceptions.
   - sign_command: Optional[str] = None, YAML sign-command. Stripped, not empty. Raises SEPipelineConfigInvalidSignCommand.
   - scan_command: Optional[str] = None, YAML scan-command. Raises SEPipelineConfigInvalidScanCommand.
   - api_documents: List[ApiDocument] = [], YAML api-documents. Not a list raises SEPipelineConfigInvalidApiDocuments.
   - front_ends: List[str] = [], YAML front-ends. Relative POSIX folders. Raises SEPipelineConfigInvalidFrontEnds.
   - stack_files: List[str] = [], YAML stack-files. Relative POSIX paths. Raises SEPipelineConfigInvalidStackFiles.
   - playwright_command: Optional[str] = None, YAML playwright-command. Raises SEPipelineConfigInvalidPlaywrightCommand.
   - @model_validator(mode="after") validate_dependencies:
     - sign_command or scan_command set with no image raises SEPipelineConfigNoImage;
     - front_ends without playwright_command, or playwright_command without front_ends, raises SEPipelineConfigNoPlaywright.
   - def is_empty(self) -> bool: True when there is no image, no API document and no front end.
   Exceptions in package hscaffold.model.core.config.git.pipeline.exception (file pipeline_config_exceptions.py): SEInvalidPipelineConfigException(SEInvalidHarnessConfigException) first, then, sorted, SEPipelineConfigInvalidApiDocuments, SEPipelineConfigInvalidFrontEnds, SEPipelineConfigInvalidImages, SEPipelineConfigInvalidPlaywrightCommand, SEPipelineConfigInvalidScanCommand, SEPipelineConfigInvalidSignCommand, SEPipelineConfigInvalidStackFiles, SEPipelineConfigNoImage and SEPipelineConfigNoPlaywright, each subclassing SEInvalidPipelineConfigException.

4. hscaffold.model.core.config.git.config.GitConfig (changed, other fields unchanged)
   - pipeline: Optional[PipelineConfig] = None, YAML key git.pipeline.
   - validate_pipeline(mode="before"): None stays None. A PipelineConfig or a mapping becomes a PipelineConfig. Anything else raises SEGitConfigInvalidPipeline.
   - SEGitConfigInvalidPipeline is new, subclasses SEInvalidGitConfigException, lives in git_config_exceptions.py and is re-exported by hscaffold.model.core.config.git.exception.
   - model_dump(mode="json", exclude_none=True) of a GitConfig without pipeline has no "pipeline" key.

### <a id="k02"></a>K02: Tests of the image tag per run and the retried signing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/project/image/test_tag.py`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/project/image/test_tag.py -n 2` collects every test, and they fail only because `git.pipeline` and `ProjectJobRender` do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of REQ-T03-08 criterion 1 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md): a project whose files hold an image build gets a pipeline that tags each image it builds with one tag of its own per run, the commit identifier and the run number. Its signing step is retried up to `ProjectJobRender.SIGN_ATTEMPTS` (3) times before the run fails.

Create `tests/extension/adapter/git/pipeline/project/image/test_tag.py` with one `TestImageTag` class. Write a module-level `config_of(host, pipeline)` like `tests/extension/adapter/git/pipeline/test_syntax.py`'s. It returns `HarnessConfig.model_validate` of a project with languages `["python", "typescript"]` and `git: {host: <host>, pipeline: <pipeline>}`.

Parametrise every test over the hosts with ids exactly `github`, `gitlab` and `bitbucket`, so that `-k <host>` selects them. Render with `PipelineRender().render(config)` and load the single text with `yaml.safe_load`. Assert on markers, never on a whole file:
- With two images (`ghcr.io/acme/api` from `api/Dockerfile` in context `api`, and `ghcr.io/acme/web`), a job with id `ProjectJobRender.IMAGE_JOB` exists. On Bitbucket, find the step by its name instead.
- For each image it holds `docker build`, `--file`, the image name, `:$TAG` and `docker push`.
- The host's run-specific variables define TAG:
  - GitHub: `github.sha` and `github.run_number`;
  - GitLab: `CI_COMMIT_SHA` and `CI_PIPELINE_IID`;
  - Bitbucket: `BITBUCKET_COMMIT` and `BITBUCKET_BUILD_NUMBER`.
- With `sign-command: "cosign sign --yes $IMAGE"`, the job exports `IMAGE=` with the image's tagged reference. It runs the sign command inside a loop of `SIGN_ATTEMPTS` attempts (`seq 1 3` or `1 2 3`) that ends in `exit 1`.
- Without `sign-command` there is no sign loop.
- The pack jobs of T4.07 are still present, before the image job.

No mocks. The tests must pass on Linux, macOS and Windows (docs/specs/05-non-functional/platforms.md), so they read the text and run no Docker.

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

### <a id="k03"></a>K03: Tests of the image scan on a fresh package layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/project/image/test_scan.py`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/project/image/test_scan.py -n 2` collects every test, and they fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of REQ-T03-08 criterion 4 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md): a project that scans its images locally gets a scan step that builds the package layer afresh, so that a cached layer never hides a vulnerable package.

Create `tests/extension/adapter/git/pipeline/project/image/test_scan.py` with one `TestImageScan` class and a module-level `config_of(host, pipeline)`. It returns `HarnessConfig.model_validate` of a project with languages `["python"]` and `git: {host, pipeline}`.

Parametrise over the hosts with ids exactly `github`, `gitlab` and `bitbucket`. Render with `PipelineRender().render(config)` and assert on markers:
- With an image and `scan-command: "trivy image --exit-code 1 $IMAGE"`, a job or step named for `ProjectJobRender.SCAN_JOB` exists.
- It builds each image with `docker build`, `--pull` and `--no-cache`, tags it `<name>:scan`, sets `IMAGE=` to that reference and runs the scan command after the build.
- With images and no `scan-command`, there is no scan job.
- A `scan-command` with no image is refused at load with `SEPipelineConfigNoImage`.

No mocks and no Docker run: the tests read the text, so they pass on the three systems (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

Exception: SEPipelineConfigNoImage, from hscaffold.model.core.config.git.pipeline.exception.

### <a id="k04"></a>K04: Tests of the Playwright job gated on front ends, API documents and the stack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/project/test_playwright.py`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/project/test_playwright.py -n 2` collects every test, and they fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of REQ-T03-08 criterion 2 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md). For a project with front ends and an API document, the Playwright job does not run when a change touches none of a front end, an API document or the stack's files. This follows D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md): CI minutes are spent where they find faults.

Create `tests/extension/adapter/git/pipeline/project/test_playwright.py` with one `TestPlaywrightJob` class and a module-level `config_of(host, pipeline)`. It returns a project with languages `["python", "typescript"]` and `git.pipeline` set to:
- `front-ends: ["frontend/web"]`
- `api-documents: [{path: "api/openapi.json", export-command: "uv run python -m api.export"}]`
- `stack-files: ["compose.e2e.yaml"]`
- `playwright-command: "pnpm --filter ./frontend/web exec playwright test"`

Parametrise over the hosts with ids exactly `github`, `gitlab` and `bitbucket`. Render with `PipelineRender().render(config)`, load with `yaml.safe_load` and assert:
- **GitLab:** the job `playwright` has `rules` whose `changes` list is exactly `frontend/web/**`, `api/openapi.json` and `compose.e2e.yaml`.
- **Bitbucket:** the step named for Playwright has `condition.changesets.includePaths` with exactly those paths.
- **GitHub:**
  - a job `changes` exists whose script names the three patterns;
  - `jobs.playwright.needs` holds `changes`;
  - `jobs.playwright.if` reads that job's output.
- Every host: the Playwright command is in the job, and no path outside the three is watched.
- With no `front-ends` there is no Playwright job.
- `front-ends` without `playwright-command`, and the reverse, are refused with `SEPipelineConfigNoPlaywright`.

No mocks. The tests pass on the three systems (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

Exception: SEPipelineConfigNoPlaywright, from hscaffold.model.core.config.git.pipeline.exception.

### <a id="k05"></a>K05: Tests of each openapi.json exported under two hash seeds and compared

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/project/test_openapi.py`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/project/test_openapi.py -n 2` collects every test, and they fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of REQ-T03-08 criterion 3 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md). For an `openapi.json` committed in the project, the pipeline exports the document twice under two different hash seeds (`PYTHONHASHSEED` for Python projects, Proposed) and fails, naming the file, when the two exports differ by a byte.

Create `tests/extension/adapter/git/pipeline/project/test_openapi.py` with one `TestApiDocumentExport` class and a module-level `config_of(host, pipeline)`. It returns a project with languages `["python"]` and `git.pipeline.api-documents` set to two documents: `api/openapi.json` with `export-command: "uv run python -m api.export"`, and `billing/openapi.json` with `seed-variable: "HASH_SEED"`.

Parametrise over the hosts with ids exactly `github`, `gitlab` and `bitbucket`. Render with `PipelineRender().render(config)` and assert on markers:
- A job or step named for `ProjectJobRender.DOCUMENT_JOB` exists.
- For each document, it sets the seed variable to each of `ProjectJobRender.HASH_SEEDS` (two different values), runs the export command twice, copies to `<path>.seed-1` and compares with `cmp`.
- The failure message names the document's path and reads "differs between two hash seeds".
- The default seed variable is `PYTHONHASHSEED`.
- The job carries the packs' tool set-up as the pack jobs do. For example, the `uv` set-up of the Python pack is in the job on GitHub.
- With no `api-documents` there is no such job.

No mocks and no shell run, so the tests pass on the three systems (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

### <a id="k06"></a>K06: Tests that a bare project's pipeline stays byte for byte today's

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/project/test_bare.py`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/project/test_bare.py -n 2` collects every test. The digests come from the current code, so the tests without `pipeline` pass now, and the ones with `pipeline` fail only because `git.pipeline` is unknown yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of REQ-T03-08 criteria 5 and 8 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md). A project with no image, no API document and no front end gets the pipeline file of T4.07 (REQ-T03-06: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) byte for byte. A project that sets none of the new keys behaves as today (D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Create `tests/extension/adapter/git/pipeline/project/test_bare.py` with one `TestBareProject` class and a module-level `config_of(host, languages, pipeline)`. When `pipeline` is None, `git` holds only `host`.

**Before any code of this ticket exists**, render today's pipeline with `PipelineRender().render(config_of(host, languages, None))` on the current code. Do it for each host (`github`, `gitlab`, `bitbucket`) and each language set (`["python"]` and `["python", "typescript"]`). Pin `hashlib.sha256(text.encode("utf-8")).hexdigest()` of each render in a module-level `DIGESTS` dict keyed by `(host, language-id)`. Digests, not copies of the files, keep the test independent of line endings on Windows.

Then test, parametrised with ids that start with the host's name:
- The render without `git.pipeline` matches its digest. This test passes now.
- The render with `pipeline: {}` matches its digest.
- The render with `pipeline: {"stack-files": ["compose.e2e.yaml"]}` matches its digest, since `is_empty()` holds.
- `PipelineRender().paths(...)` is unchanged.
- Plain Git still renders nothing with a `pipeline` set: `({}, {})`.

No mocks. The tests pass on the three systems (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

### <a id="k07"></a>K07: Tests of the host syntax check and the managed pipeline with every safeguard

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/project/check/test_syntax.py`
- `tests/extension/adapter/git/pipeline/project/check/test_manifest.py`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/project/check -n 2` collects every test, and they fail only because the interface is not built yet. The plain Git test passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of REQ-T03-08 criteria 6 and 7 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md). A pipeline with every safeguard passes each host's own syntax check, and plain Git has none. The pipeline file is a managed file like the others, with a hash, a drift check and overrides (REQ-T07-03: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).

Use a full sample in both files, through a module-level `config_of(host)`. It has languages `["python", "typescript"]` and `git.pipeline` with:
- two images and both `sign-command` and `scan-command`;
- one API document;
- `front-ends: ["frontend/web"]`, `stack-files: ["compose.e2e.yaml"]` and a `playwright-command`.

Create:
- `check/test_syntax.py`, one `TestFullPipelineSyntax` class, parametrised over hosts with ids exactly `github`, `gitlab` and `bitbucket`.
  - The single rendered text gives `HostSchema(host).problems(text) == []`. Use the existing offline schemas: `from tests.extension.adapter.git.pipeline.host_schema import HostSchema`.
  - Every job id or step name of `ProjectJobRender` (images, image-scan, api-documents, playwright) is present.
  - Plain Git renders `({}, {})`.
- `check/test_manifest.py`, one `TestFullPipelineManifest` class, built like `tests/extension/adapter/git/pipeline/test_manifest.py`. Use `StepFiles("0.1.0").render_pipeline(config, tmp_path)` then `write(tmp_path, AiToolScope.PROJECT, files)`, and test that:
  - the manifest lists the pipeline with `TextFile().digest` of its bytes;
  - `DriftCheck` finds nothing when the file is unchanged, and `DriftState.DRIFTED` after a hand edit;
  - an override file at `<OverrideFolder.DEFAULT_FOLDER>/<pipeline path>` is merged and recorded as the managed file's `override`. Read how `OverrideFolder.merge_all` expects an override before writing it, in `src/hscaffold/engine/managed/override/`.

No mocks. The tests pass on the three systems (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

### <a id="k08"></a>K08: The git.pipeline models and the GitConfig.pipeline field

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/git/config.py`
- `src/hscaffold/model/core/config/git/exception/__init__.py`
- `src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`
- `src/hscaffold/model/core/config/git/pipeline/__init__.py`
- `src/hscaffold/model/core/config/git/pipeline/config.py`
- `src/hscaffold/model/core/config/git/pipeline/exception/__init__.py`
- `src/hscaffold/model/core/config/git/pipeline/exception/pipeline_config_exceptions.py`
- `src/hscaffold/model/core/config/git/pipeline/image/__init__.py`
- `src/hscaffold/model/core/config/git/pipeline/image/image.py`
- `src/hscaffold/model/core/config/git/pipeline/image/exception/__init__.py`
- `src/hscaffold/model/core/config/git/pipeline/image/exception/pipeline_image_exceptions.py`
- `src/hscaffold/model/core/config/git/pipeline/document/__init__.py`
- `src/hscaffold/model/core/config/git/pipeline/document/document.py`
- `src/hscaffold/model/core/config/git/pipeline/document/exception/__init__.py`
- `src/hscaffold/model/core/config/git/pipeline/document/exception/api_document_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config/git -n 2` passes. `uv run pytest tests/core/config -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/core/config/git` and `uv run mypy src/hscaffold/model/core/config/git` pass.

**Brief:**

Build the optional `git.pipeline` section of harness.yaml that turns on the safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) for a project with images, an API or front ends. With the section absent, nothing changes (criterion 8, D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Write the three models exactly as the interface pins them: `PipelineImage`, `ApiDocument` and `PipelineConfig`. Each subclasses `HarnessSection`, as `GitConfig` in `src/hscaffold/model/core/config/git/config.py` does. Add the `pipeline` field and `validate_pipeline` to `GitConfig`, and `SEGitConfigInvalidPipeline` to `git_config_exceptions.py` and the sorted `__all__` of `git/exception/__init__.py`.

Follow AGENT.md, "Pydantic models" and "Exceptions":
- every field has a `Field(description=...)` and a `validate_<field>` with `mode="before"`, without `@classmethod`;
- `None` becomes the default; bools are rejected; strings are stripped and empty ones rejected;
- cross-field rules go in a `@model_validator(mode="after")`;
- messages read `Invalid git.pipeline.<key>: {value!r}.` then a hint, like the `SEGitConfig*` exceptions;
- each grouped exception file starts with its base `SEInvalid<Model>Exception` and its package re-exports it with a sorted `__all__`;
- models never log; Google docstrings in British English with `Attributes:`; no `|` unions, no `Any`.

Use `Field(default_factory=list)` for the list defaults. Do not touch `src/hscaffold/model/core/config/harness/config/config.py` or any other file that T3.37 holds.

Interface (the tests and the code meet on it): Base (prerequisite, unchanged): hscaffold.model.core.config.harness_section.HarnessSection (pydantic BaseModel). It forbids extra keys, is frozen, validates defaults, and reads and writes kebab-case aliases while fields stay snake_case. It refuses unknown, missing and credential keys with SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigCredential and SEHarnessConfigInvalidSection, from hscaffold.model.core.config.harness.config.exception. The root of the new exception families is SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception. Every new exception takes (message, hint) like the existing SEGitConfig* exceptions.

1. Module hscaffold.model.core.config.git.pipeline.image.image
   class PipelineImage(HarnessSection)
   - SECTION: ClassVar[str] = "git.pipeline.images"
   - name: str, required. The image repository, such as "registry.example.com/acme/api". Stripped, not empty, no whitespace. Raises SEPipelineImageInvalidName.
   - file: str = "Dockerfile". Relative POSIX path: stripped, not empty, not absolute, no ".." segment. None becomes the default. Raises SEPipelineImageInvalidFile.
   - context: str = ".". Relative POSIX folder, same rules. None becomes the default. Raises SEPipelineImageInvalidContext.
   Exceptions in package hscaffold.model.core.config.git.pipeline.image.exception (file pipeline_image_exceptions.py): SEInvalidPipelineImageException(SEInvalidHarnessConfigException), then SEPipelineImageInvalidContext, SEPipelineImageInvalidFile and SEPipelineImageInvalidName, each subclassing SEInvalidPipelineImageException.

2. Module hscaffold.model.core.config.git.pipeline.document.document
   class ApiDocument(HarnessSection)
   - SECTION: ClassVar[str] = "git.pipeline.api-documents"
   - path: str, required. Relative POSIX path of the committed openapi.json, same path rules as PipelineImage.file. Raises SEApiDocumentInvalidPath.
   - export_command: str, required, YAML key export-command. Stripped, not empty. Raises SEApiDocumentInvalidExportCommand.
   - seed_variable: str = "PYTHONHASHSEED", YAML key seed-variable. Matches ^[A-Z_][A-Z0-9_]*$. None becomes the default. Raises SEApiDocumentInvalidSeedVariable.
   Exceptions in package hscaffold.model.core.config.git.pipeline.document.exception (file api_document_exceptions.py): SEInvalidApiDocumentException(SEInvalidHarnessConfigException), then SEApiDocumentInvalidExportCommand, SEApiDocumentInvalidPath and SEApiDocumentInvalidSeedVariable, each subclassing SEInvalidApiDocumentException.

3. Module hscaffold.model.core.config.git.pipeline.config
   class PipelineConfig(HarnessSection)
   - SECTION: ClassVar[str] = "git.pipeline"
   - images: List[PipelineImage] = []. Not a list raises SEPipelineConfigInvalidImages. Items are validated by PipelineImage, which raises its own exceptions.
   - sign_command: Optional[str] = None, YAML sign-command. Stripped, not empty. Raises SEPipelineConfigInvalidSignCommand.
   - scan_command: Optional[str] = None, YAML scan-command. Raises SEPipelineConfigInvalidScanCommand.
   - api_documents: List[ApiDocument] = [], YAML api-documents. Not a list raises SEPipelineConfigInvalidApiDocuments.
   - front_ends: List[str] = [], YAML front-ends. Relative POSIX folders. Raises SEPipelineConfigInvalidFrontEnds.
   - stack_files: List[str] = [], YAML stack-files. Relative POSIX paths. Raises SEPipelineConfigInvalidStackFiles.
   - playwright_command: Optional[str] = None, YAML playwright-command. Raises SEPipelineConfigInvalidPlaywrightCommand.
   - @model_validator(mode="after") validate_dependencies:
     - sign_command or scan_command set with no image raises SEPipelineConfigNoImage;
     - front_ends without playwright_command, or playwright_command without front_ends, raises SEPipelineConfigNoPlaywright.
   - def is_empty(self) -> bool: True when there is no image, no API document and no front end.
   Exceptions in package hscaffold.model.core.config.git.pipeline.exception (file pipeline_config_exceptions.py): SEInvalidPipelineConfigException(SEInvalidHarnessConfigException) first, then, sorted, SEPipelineConfigInvalidApiDocuments, SEPipelineConfigInvalidFrontEnds, SEPipelineConfigInvalidImages, SEPipelineConfigInvalidPlaywrightCommand, SEPipelineConfigInvalidScanCommand, SEPipelineConfigInvalidSignCommand, SEPipelineConfigInvalidStackFiles, SEPipelineConfigNoImage and SEPipelineConfigNoPlaywright, each subclassing SEInvalidPipelineConfigException.

4. hscaffold.model.core.config.git.config.GitConfig (changed, other fields unchanged)
   - pipeline: Optional[PipelineConfig] = None, YAML key git.pipeline.
   - validate_pipeline(mode="before"): None stays None. A PipelineConfig or a mapping becomes a PipelineConfig. Anything else raises SEGitConfigInvalidPipeline.
   - SEGitConfigInvalidPipeline is new, subclasses SEInvalidGitConfigException, lives in git_config_exceptions.py and is re-exported by hscaffold.model.core.config.git.exception.
   - model_dump(mode="json", exclude_none=True) of a GitConfig without pipeline has no "pipeline" key.

### <a id="k09"></a>K09: ProjectJobRender, wired into PipelineRender, with GitHub's templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | [K10](#k10), [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/render.py`
- `src/hscaffold/module/setup/generation/pipeline/project/__init__.py`
- `src/hscaffold/module/setup/generation/pipeline/project/project.py`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/scan.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline -n 2 -k "github or plain"` passes. `uv run pytest tests/extension/adapter/git/pipeline/test_syntax.py tests/extension/adapter/git/pipeline/test_manifest.py tests/extension/adapter/git/pipeline/project/test_bare.py -n 2` passes for every host. `uv run pytest tests/module/setup -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/setup/generation/pipeline` and `uv run mypy src/hscaffold/module/setup/generation/pipeline` pass.

**Brief:**

Render the four safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) into the CI pipeline of T4.07 (REQ-T03-06: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md):
- one image tag per run, with signing retried;
- Playwright only when its paths change (D42: docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md);
- each API document exported under two hash seeds;
- a scan on a build without cache.

Create `ProjectJobRender` in `src/hscaffold/module/setup/generation/pipeline/project/project.py` exactly as the interface pins it. It builds host-neutral step scripts with `shlex`, fills the existing `step.yml` and `job.yml` parts and the new `project/*.yml` parts through `TemplateRenderer().fill`, as `PipelineRender._job` does, and quotes values with `json.dumps` like `PipelineRender._quoted`. **No branch on a host's name**: a host differs only by its templates.

In `PipelineRender` (`render.py`), keep every public signature. In `render`, after `_jobs`:
- when `config.git.pipeline` is not None, compute the image and setups of the union of the packs' CI tools with the existing `_tools`, `_image` and `_setups`, in a new private helper;
- then append `ProjectJobRender().jobs(config.git.pipeline, parts, image, setups)`.

With `pipeline` None or `is_empty()`, the text must stay byte for byte today's (criteria 5 and 8, D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). The existing `tests/extension/adapter/git/pipeline/test_syntax.py` and `test_manifest.py` must pass unchanged.

Write GitHub's parts in `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/`. Indent them like `job.yml` (two spaces under `jobs:`).
- `image.yml`:
  - `runs-on: ubuntu-latest`, checkout;
  - job-level `permissions` (`contents: read`, `packages: write`, `id-token: write`);
  - job-level `env: TAG: ${{ github.sha }}-${{ github.run_number }}`;
  - `{{ steps }}`.
- `scan.yml`: the same without push permissions.
- `playwright.yml` holds two jobs:
  - `changes`: checkout with `fetch-depth: 0`, then one step that lists the changed paths (`git diff --name-only` against the pull request's base or the pushed `before` commit), matches them against `{{ patterns }}` and writes `run=true` or `run=false` to `$GITHUB_OUTPUT`; it exposes that as `outputs.run`;
  - `{{ id }}`: `needs: changes`, `if: needs.changes.outputs.run == 'true'`, then the steps.

Placeholders with a dot, such as `${{ github.sha }}`, are left as they are by `TemplateRenderer.fill`, whose names have no dot. The base `ci.yml` stays unchanged.

Follow AGENT.md:
- logger last, stored by the class itself;
- banners, async after sync;
- Google docstrings; no module-level code; no `|` unions;
- lazy logs; nothing logs a file's content.

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

### <a id="k10"></a>K10: GitLab's templates of the image, scan and Playwright jobs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/scan.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/playwright.yml`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline -n 2 -k gitlab` passes.

**Brief:**

Write GitLab's template parts for the safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), filled by `ProjectJobRender` (K09) with the placeholders the interface pins. Model them on the existing `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/job.yml`: top-level job, `stage: checks`.

Keep the base `ci.yml` and its `stages: [checks]` unchanged, so that a bare project's file stays byte for byte today's (criterion 5).
- `image.yml` and `scan.yml`:
  - `{{ id }}:`, `stage: checks`, `image: docker:27`, `services: [docker:27-dind]`;
  - `variables:` with `DOCKER_TLS_CERTDIR: "/certs"`;
  - `image.yml` adds `TAG: "$CI_COMMIT_SHA-$CI_PIPELINE_IID"`;
  - `script:` then `{{ steps }}`.
- `playwright.yml`:
  - `{{ id }}:`, `stage: checks`, `image: {{ image }}`;
  - `rules:` with one `- changes: {{ paths }}`;
  - `script:` then `{{ steps }}`.

If a test shows that a `{{ steps }}` line from `step.yml` does not fit, report it in `blocked_by` for K09's owner (TKT-19) rather than changing a Python file. The pipeline must pass GitLab's schema in `tests/extension/adapter/git/pipeline/schema/gitlab.json` (criterion 6).

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

### <a id="k11"></a>K11: Bitbucket's templates of the image, scan and Playwright steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/scan.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/playwright.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/document.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/document.yml`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline -n 2 -k bitbucket` passes, and so does `uv run pytest tests/extension/adapter/git/pipeline -n 2 -k "gitlab and api"`.

**Brief:**

Write Bitbucket's template parts for the safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), filled by `ProjectJobRender` (K09) with the placeholders the interface pins. Model them on the existing `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml`: list items `      - step:` under the `"**": &checks` anchor of `ci.yml`. Keep the base `ci.yml` unchanged (criterion 5). Add `project/document.yml` for Bitbucket and GitLab, which `ProjectJobRender` reads for the API-document job of every host (as GitHub's `project/document.yml` does): each is the body of its host's `pipeline/job.yml`; Bitbucket's adds `      # {{ id }}` as its first line, since a Bitbucket step has no id key, and GitLab's job key already carries the id. Leave both `job.yml` files unchanged, as the byte-for-byte tests of `test_bare.py` pin them.
- `image.yml` and `scan.yml`:
  - `- step:` with `name: {{ name }}` and `services: [docker]`;
  - `script:` whose first line in `image.yml` exports `TAG="$BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER"`, then `{{ steps }}`.
- `playwright.yml`:
  - `- step:` with `name: {{ name }}`, `image: {{ image }}`;
  - `condition:` then `changesets:` then `includePaths: {{ paths }}`;
  - `script:` then `{{ steps }}`.

The pipeline must pass Bitbucket's schema in `tests/extension/adapter/git/pipeline/schema/bitbucket.json` (criterion 6). If a `{{ steps }}` line from `step.yml` does not fit, report it in `blocked_by` for K09's owner (TKT-19) rather than changing a Python file.

Interface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender
- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def paths(self, config: HarnessConfig) -> List[str]
- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.
- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.

Prerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)
- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
- write(scope_root: Path, scope: AiToolScope, files) -> Manifest

New module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)
- FOLDER: ClassVar[str] = "project"
- IMAGE_JOB: ClassVar[str] = "images"
- SCAN_JOB: ClassVar[str] = "image-scan"
- DOCUMENT_JOB: ClassVar[str] = "api-documents"
- PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
- SIGN_ATTEMPTS: ClassVar[int] = 3
- HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]
  - Returns [] when pipeline is None or pipeline.is_empty().
  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:
    - the image job, when there are images;
    - the scan job, when there are images and a scan_command;
    - the API-document job, when there are api_documents;
    - the Playwright job, when there are front_ends.
  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.

Template parts, for each host, in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/:
- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder ".".
- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.
- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.
- project/image.yml defines TAG as the commit identifier and the run number:
  - GitHub: ${{ github.sha }}-${{ github.run_number }}
  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID
  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER
- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.

Step scripts, host-neutral, built by ProjectJobRender:
- Image job, per image:
  - docker build --file &lt;file> --tag "&lt;name>:$TAG" &lt;context>
  - docker push "&lt;name>:$TAG"
  - with a sign_command: export IMAGE="&lt;name>:$TAG", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.
- Scan job, per image: docker build --pull --no-cache --file &lt;file> --tag "&lt;name>:scan" &lt;context>, then the scan_command with IMAGE="&lt;name>:scan".
- API-document job, per document:
  - &lt;seed_variable>=1 then the export command;
  - cp &lt;path> &lt;path>.seed-1;
  - &lt;seed_variable>=2 then the export command;
  - cmp -s &lt;path>.seed-1 &lt;path>, which on difference prints "&lt;path> differs between two hash seeds." to stderr and exits 1;
  - finally removes &lt;path>.seed-1.
- Playwright job: one step running the playwright_command.
- Watched paths: &lt;front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.
- Change filter per host:
  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;
  - GitLab: the job has `rules:` with `changes:` set to the paths;
  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.

Model: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:
- images: [{name, file = "Dockerfile", context = "."}]
- sign-command, scan-command
- api-documents: [{path, export-command, seed-variable = "PYTHONHASHSEED"}]
- front-ends, stack-files, playwright-command

### <a id="k12"></a>K12: READMEs of module/setup, conf and model/core/config

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/module/setup/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` each print nothing.

**Brief:**

Update the READMEs of the three folders whose code or data this ticket changed (TKT-29), with the `readme` skill (`.claude/skills/readme/`): the root README's shape, prose on how it works, a Mermaid diagram and a fresh graph from `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Each update applies REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) and REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).
- `src/hscaffold/model/core/config/README.md`: the optional `git.pipeline` section. Cover:
  - its keys `images` (name, file, context), `sign-command`, `scan-command`, `api-documents` (path, export-command, seed-variable), `front-ends`, `stack-files` and `playwright-command`;
  - their rules and exceptions;
  - that leaving the section out keeps today's pipeline (D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- `src/hscaffold/module/setup/README.md`: how `PipelineRender` appends the jobs of `ProjectJobRender` after the pack jobs. Cover:
  - the tag of the commit and run number;
  - the three signing attempts;
  - the two hash seeds and the `cmp`;
  - the scan built with `--pull --no-cache`;
  - the Playwright filter on changed paths (D42: docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md);
  - that the hosts differ only by their templates.
- `src/hscaffold/conf/README.md`: the new `templates/adapter/git/<host>/pipeline/project/` parts (`image.yml`, `scan.yml`, `playwright.yml`) and their placeholders.

Write in plain British English, with no em dashes. Leave the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/module/README.md`) alone: `ticket_tree.py integrate` redraws them.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the git.pipeline models and the GitConfig.pipeline field",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/git/pipeline/test_config.py",
      "tests/model/core/config/git/pipeline/image/test_image.py",
      "tests/model/core/config/git/pipeline/document/test_document.py",
      "tests/model/core/config/git/test_config.py"
    ],
    "brief": "Write the tests of the new optional `git.pipeline` section of harness.yaml before its code (TKT-4). The section gives a project the four safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) and keeps today's behaviour when absent (criterion 8, D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nCreate:\n- `tests/model/core/config/git/pipeline/image/test_image.py`, one `TestPipelineImage` class.\n- `tests/model/core/config/git/pipeline/document/test_document.py`, one `TestApiDocument` class.\n- `tests/model/core/config/git/pipeline/test_config.py`, one `TestPipelineConfig` class.\n\nEach class has the six tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Build the models with `Model.model_validate({...})` using kebab-case keys (`export-command`, `seed-variable`, `sign-command`, `api-documents`, `front-ends`, `stack-files`, `playwright-command`).\n\nAlso cover:\n- Each field's own exception with `pytest.raises`, parametrised over the bad values: empty or whitespace strings, absolute paths, `..` segments, a bool, a lower-case or dashed seed variable.\n- `SEPipelineConfigNoImage` for a sign or scan command without images.\n- `SEPipelineConfigNoPlaywright` for front ends without a Playwright command, and the reverse.\n- `is_empty()`: true for `{}` and for a section with only `stack-files`, false once an image, an API document or a front end is set.\n- Unknown keys raise `SEHarnessConfigUnknownKey`.\n\nIn the existing `tests/model/core/config/git/test_config.py` (class `TestGitConfig`), add tests that:\n- `pipeline` defaults to `None`;\n- a mapping becomes a `PipelineConfig`;\n- a non-mapping value (a string, a list) raises `SEGitConfigInvalidPipeline`;\n- `model_dump(mode=\"json\", exclude_none=True)` of a `GitConfig` without `pipeline` holds no `pipeline` key, so harness.yaml is written back unchanged.\n\nKeep its existing tests unchanged. Follow AGENT.md, \"Tests\": no `__init__.py`, sentence names, no mocks. Import exceptions from their `exception` packages.\n\nInterface (the tests and the code meet on it): Base (prerequisite, unchanged): hscaffold.model.core.config.harness_section.HarnessSection (pydantic BaseModel). It forbids extra keys, is frozen, validates defaults, and reads and writes kebab-case aliases while fields stay snake_case. It refuses unknown, missing and credential keys with SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigCredential and SEHarnessConfigInvalidSection, from hscaffold.model.core.config.harness.config.exception. The root of the new exception families is SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception. Every new exception takes (message, hint) like the existing SEGitConfig* exceptions.\n\n1. Module hscaffold.model.core.config.git.pipeline.image.image\n   class PipelineImage(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline.images\"\n   - name: str, required. The image repository, such as \"registry.example.com/acme/api\". Stripped, not empty, no whitespace. Raises SEPipelineImageInvalidName.\n   - file: str = \"Dockerfile\". Relative POSIX path: stripped, not empty, not absolute, no \"..\" segment. None becomes the default. Raises SEPipelineImageInvalidFile.\n   - context: str = \".\". Relative POSIX folder, same rules. None becomes the default. Raises SEPipelineImageInvalidContext.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.image.exception (file pipeline_image_exceptions.py): SEInvalidPipelineImageException(SEInvalidHarnessConfigException), then SEPipelineImageInvalidContext, SEPipelineImageInvalidFile and SEPipelineImageInvalidName, each subclassing SEInvalidPipelineImageException.\n\n2. Module hscaffold.model.core.config.git.pipeline.document.document\n   class ApiDocument(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline.api-documents\"\n   - path: str, required. Relative POSIX path of the committed openapi.json, same path rules as PipelineImage.file. Raises SEApiDocumentInvalidPath.\n   - export_command: str, required, YAML key export-command. Stripped, not empty. Raises SEApiDocumentInvalidExportCommand.\n   - seed_variable: str = \"PYTHONHASHSEED\", YAML key seed-variable. Matches ^[A-Z_][A-Z0-9_]*$. None becomes the default. Raises SEApiDocumentInvalidSeedVariable.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.document.exception (file api_document_exceptions.py): SEInvalidApiDocumentException(SEInvalidHarnessConfigException), then SEApiDocumentInvalidExportCommand, SEApiDocumentInvalidPath and SEApiDocumentInvalidSeedVariable, each subclassing SEInvalidApiDocumentException.\n\n3. Module hscaffold.model.core.config.git.pipeline.config\n   class PipelineConfig(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline\"\n   - images: List[PipelineImage] = []. Not a list raises SEPipelineConfigInvalidImages. Items are validated by PipelineImage, which raises its own exceptions.\n   - sign_command: Optional[str] = None, YAML sign-command. Stripped, not empty. Raises SEPipelineConfigInvalidSignCommand.\n   - scan_command: Optional[str] = None, YAML scan-command. Raises SEPipelineConfigInvalidScanCommand.\n   - api_documents: List[ApiDocument] = [], YAML api-documents. Not a list raises SEPipelineConfigInvalidApiDocuments.\n   - front_ends: List[str] = [], YAML front-ends. Relative POSIX folders. Raises SEPipelineConfigInvalidFrontEnds.\n   - stack_files: List[str] = [], YAML stack-files. Relative POSIX paths. Raises SEPipelineConfigInvalidStackFiles.\n   - playwright_command: Optional[str] = None, YAML playwright-command. Raises SEPipelineConfigInvalidPlaywrightCommand.\n   - @model_validator(mode=\"after\") validate_dependencies:\n     - sign_command or scan_command set with no image raises SEPipelineConfigNoImage;\n     - front_ends without playwright_command, or playwright_command without front_ends, raises SEPipelineConfigNoPlaywright.\n   - def is_empty(self) -> bool: True when there is no image, no API document and no front end.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.exception (file pipeline_config_exceptions.py): SEInvalidPipelineConfigException(SEInvalidHarnessConfigException) first, then, sorted, SEPipelineConfigInvalidApiDocuments, SEPipelineConfigInvalidFrontEnds, SEPipelineConfigInvalidImages, SEPipelineConfigInvalidPlaywrightCommand, SEPipelineConfigInvalidScanCommand, SEPipelineConfigInvalidSignCommand, SEPipelineConfigInvalidStackFiles, SEPipelineConfigNoImage and SEPipelineConfigNoPlaywright, each subclassing SEInvalidPipelineConfigException.\n\n4. hscaffold.model.core.config.git.config.GitConfig (changed, other fields unchanged)\n   - pipeline: Optional[PipelineConfig] = None, YAML key git.pipeline.\n   - validate_pipeline(mode=\"before\"): None stays None. A PipelineConfig or a mapping becomes a PipelineConfig. Anything else raises SEGitConfigInvalidPipeline.\n   - SEGitConfigInvalidPipeline is new, subclasses SEInvalidGitConfigException, lives in git_config_exceptions.py and is re-exported by hscaffold.model.core.config.git.exception.\n   - model_dump(mode=\"json\", exclude_none=True) of a GitConfig without pipeline has no \"pipeline\" key.",
    "done_when": "`uv run pytest tests/model/core/config/git -n 2` collects every new test, and the only failures are imports or assertions about the interface not yet built. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/model/core/config/git` passes.",
    "interface": "Base (prerequisite, unchanged): hscaffold.model.core.config.harness_section.HarnessSection (pydantic BaseModel). It forbids extra keys, is frozen, validates defaults, and reads and writes kebab-case aliases while fields stay snake_case. It refuses unknown, missing and credential keys with SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigCredential and SEHarnessConfigInvalidSection, from hscaffold.model.core.config.harness.config.exception. The root of the new exception families is SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception. Every new exception takes (message, hint) like the existing SEGitConfig* exceptions.\n\n1. Module hscaffold.model.core.config.git.pipeline.image.image\n   class PipelineImage(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline.images\"\n   - name: str, required. The image repository, such as \"registry.example.com/acme/api\". Stripped, not empty, no whitespace. Raises SEPipelineImageInvalidName.\n   - file: str = \"Dockerfile\". Relative POSIX path: stripped, not empty, not absolute, no \"..\" segment. None becomes the default. Raises SEPipelineImageInvalidFile.\n   - context: str = \".\". Relative POSIX folder, same rules. None becomes the default. Raises SEPipelineImageInvalidContext.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.image.exception (file pipeline_image_exceptions.py): SEInvalidPipelineImageException(SEInvalidHarnessConfigException), then SEPipelineImageInvalidContext, SEPipelineImageInvalidFile and SEPipelineImageInvalidName, each subclassing SEInvalidPipelineImageException.\n\n2. Module hscaffold.model.core.config.git.pipeline.document.document\n   class ApiDocument(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline.api-documents\"\n   - path: str, required. Relative POSIX path of the committed openapi.json, same path rules as PipelineImage.file. Raises SEApiDocumentInvalidPath.\n   - export_command: str, required, YAML key export-command. Stripped, not empty. Raises SEApiDocumentInvalidExportCommand.\n   - seed_variable: str = \"PYTHONHASHSEED\", YAML key seed-variable. Matches ^[A-Z_][A-Z0-9_]*$. None becomes the default. Raises SEApiDocumentInvalidSeedVariable.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.document.exception (file api_document_exceptions.py): SEInvalidApiDocumentException(SEInvalidHarnessConfigException), then SEApiDocumentInvalidExportCommand, SEApiDocumentInvalidPath and SEApiDocumentInvalidSeedVariable, each subclassing SEInvalidApiDocumentException.\n\n3. Module hscaffold.model.core.config.git.pipeline.config\n   class PipelineConfig(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline\"\n   - images: List[PipelineImage] = []. Not a list raises SEPipelineConfigInvalidImages. Items are validated by PipelineImage, which raises its own exceptions.\n   - sign_command: Optional[str] = None, YAML sign-command. Stripped, not empty. Raises SEPipelineConfigInvalidSignCommand.\n   - scan_command: Optional[str] = None, YAML scan-command. Raises SEPipelineConfigInvalidScanCommand.\n   - api_documents: List[ApiDocument] = [], YAML api-documents. Not a list raises SEPipelineConfigInvalidApiDocuments.\n   - front_ends: List[str] = [], YAML front-ends. Relative POSIX folders. Raises SEPipelineConfigInvalidFrontEnds.\n   - stack_files: List[str] = [], YAML stack-files. Relative POSIX paths. Raises SEPipelineConfigInvalidStackFiles.\n   - playwright_command: Optional[str] = None, YAML playwright-command. Raises SEPipelineConfigInvalidPlaywrightCommand.\n   - @model_validator(mode=\"after\") validate_dependencies:\n     - sign_command or scan_command set with no image raises SEPipelineConfigNoImage;\n     - front_ends without playwright_command, or playwright_command without front_ends, raises SEPipelineConfigNoPlaywright.\n   - def is_empty(self) -> bool: True when there is no image, no API document and no front end.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.exception (file pipeline_config_exceptions.py): SEInvalidPipelineConfigException(SEInvalidHarnessConfigException) first, then, sorted, SEPipelineConfigInvalidApiDocuments, SEPipelineConfigInvalidFrontEnds, SEPipelineConfigInvalidImages, SEPipelineConfigInvalidPlaywrightCommand, SEPipelineConfigInvalidScanCommand, SEPipelineConfigInvalidSignCommand, SEPipelineConfigInvalidStackFiles, SEPipelineConfigNoImage and SEPipelineConfigNoPlaywright, each subclassing SEInvalidPipelineConfigException.\n\n4. hscaffold.model.core.config.git.config.GitConfig (changed, other fields unchanged)\n   - pipeline: Optional[PipelineConfig] = None, YAML key git.pipeline.\n   - validate_pipeline(mode=\"before\"): None stays None. A PipelineConfig or a mapping becomes a PipelineConfig. Anything else raises SEGitConfigInvalidPipeline.\n   - SEGitConfigInvalidPipeline is new, subclasses SEInvalidGitConfigException, lives in git_config_exceptions.py and is re-exported by hscaffold.model.core.config.git.exception.\n   - model_dump(mode=\"json\", exclude_none=True) of a GitConfig without pipeline has no \"pipeline\" key.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the image tag per run and the retried signing",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/project/image/test_tag.py"
    ],
    "brief": "Write the tests of REQ-T03-08 criterion 1 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md): a project whose files hold an image build gets a pipeline that tags each image it builds with one tag of its own per run, the commit identifier and the run number. Its signing step is retried up to `ProjectJobRender.SIGN_ATTEMPTS` (3) times before the run fails.\n\nCreate `tests/extension/adapter/git/pipeline/project/image/test_tag.py` with one `TestImageTag` class. Write a module-level `config_of(host, pipeline)` like `tests/extension/adapter/git/pipeline/test_syntax.py`'s. It returns `HarnessConfig.model_validate` of a project with languages `[\"python\", \"typescript\"]` and `git: {host: <host>, pipeline: <pipeline>}`.\n\nParametrise every test over the hosts with ids exactly `github`, `gitlab` and `bitbucket`, so that `-k <host>` selects them. Render with `PipelineRender().render(config)` and load the single text with `yaml.safe_load`. Assert on markers, never on a whole file:\n- With two images (`ghcr.io/acme/api` from `api/Dockerfile` in context `api`, and `ghcr.io/acme/web`), a job with id `ProjectJobRender.IMAGE_JOB` exists. On Bitbucket, find the step by its name instead.\n- For each image it holds `docker build`, `--file`, the image name, `:$TAG` and `docker push`.\n- The host's run-specific variables define TAG:\n  - GitHub: `github.sha` and `github.run_number`;\n  - GitLab: `CI_COMMIT_SHA` and `CI_PIPELINE_IID`;\n  - Bitbucket: `BITBUCKET_COMMIT` and `BITBUCKET_BUILD_NUMBER`.\n- With `sign-command: \"cosign sign --yes $IMAGE\"`, the job exports `IMAGE=` with the image's tagged reference. It runs the sign command inside a loop of `SIGN_ATTEMPTS` attempts (`seq 1 3` or `1 2 3`) that ends in `exit 1`.\n- Without `sign-command` there is no sign loop.\n- The pack jobs of T4.07 are still present, before the image job.\n\nNo mocks. The tests must pass on Linux, macOS and Windows (docs/specs/05-non-functional/platforms.md), so they read the text and run no Docker.\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/project/image/test_tag.py -n 2` collects every test, and they fail only because `git.pipeline` and `ProjectJobRender` do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the image scan on a fresh package layer",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/project/image/test_scan.py"
    ],
    "brief": "Write the tests of REQ-T03-08 criterion 4 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md): a project that scans its images locally gets a scan step that builds the package layer afresh, so that a cached layer never hides a vulnerable package.\n\nCreate `tests/extension/adapter/git/pipeline/project/image/test_scan.py` with one `TestImageScan` class and a module-level `config_of(host, pipeline)`. It returns `HarnessConfig.model_validate` of a project with languages `[\"python\"]` and `git: {host, pipeline}`.\n\nParametrise over the hosts with ids exactly `github`, `gitlab` and `bitbucket`. Render with `PipelineRender().render(config)` and assert on markers:\n- With an image and `scan-command: \"trivy image --exit-code 1 $IMAGE\"`, a job or step named for `ProjectJobRender.SCAN_JOB` exists.\n- It builds each image with `docker build`, `--pull` and `--no-cache`, tags it `<name>:scan`, sets `IMAGE=` to that reference and runs the scan command after the build.\n- With images and no `scan-command`, there is no scan job.\n- A `scan-command` with no image is refused at load with `SEPipelineConfigNoImage`.\n\nNo mocks and no Docker run: the tests read the text, so they pass on the three systems (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command\n\nException: SEPipelineConfigNoImage, from hscaffold.model.core.config.git.pipeline.exception.",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/project/image/test_scan.py -n 2` collects every test, and they fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command\n\nException: SEPipelineConfigNoImage, from hscaffold.model.core.config.git.pipeline.exception.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the Playwright job gated on front ends, API documents and the stack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/project/test_playwright.py"
    ],
    "brief": "Write the tests of REQ-T03-08 criterion 2 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md). For a project with front ends and an API document, the Playwright job does not run when a change touches none of a front end, an API document or the stack's files. This follows D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md): CI minutes are spent where they find faults.\n\nCreate `tests/extension/adapter/git/pipeline/project/test_playwright.py` with one `TestPlaywrightJob` class and a module-level `config_of(host, pipeline)`. It returns a project with languages `[\"python\", \"typescript\"]` and `git.pipeline` set to:\n- `front-ends: [\"frontend/web\"]`\n- `api-documents: [{path: \"api/openapi.json\", export-command: \"uv run python -m api.export\"}]`\n- `stack-files: [\"compose.e2e.yaml\"]`\n- `playwright-command: \"pnpm --filter ./frontend/web exec playwright test\"`\n\nParametrise over the hosts with ids exactly `github`, `gitlab` and `bitbucket`. Render with `PipelineRender().render(config)`, load with `yaml.safe_load` and assert:\n- **GitLab:** the job `playwright` has `rules` whose `changes` list is exactly `frontend/web/**`, `api/openapi.json` and `compose.e2e.yaml`.\n- **Bitbucket:** the step named for Playwright has `condition.changesets.includePaths` with exactly those paths.\n- **GitHub:**\n  - a job `changes` exists whose script names the three patterns;\n  - `jobs.playwright.needs` holds `changes`;\n  - `jobs.playwright.if` reads that job's output.\n- Every host: the Playwright command is in the job, and no path outside the three is watched.\n- With no `front-ends` there is no Playwright job.\n- `front-ends` without `playwright-command`, and the reverse, are refused with `SEPipelineConfigNoPlaywright`.\n\nNo mocks. The tests pass on the three systems (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command\n\nException: SEPipelineConfigNoPlaywright, from hscaffold.model.core.config.git.pipeline.exception.",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/project/test_playwright.py -n 2` collects every test, and they fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command\n\nException: SEPipelineConfigNoPlaywright, from hscaffold.model.core.config.git.pipeline.exception.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of each openapi.json exported under two hash seeds and compared",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/project/test_openapi.py"
    ],
    "brief": "Write the tests of REQ-T03-08 criterion 3 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md). For an `openapi.json` committed in the project, the pipeline exports the document twice under two different hash seeds (`PYTHONHASHSEED` for Python projects, Proposed) and fails, naming the file, when the two exports differ by a byte.\n\nCreate `tests/extension/adapter/git/pipeline/project/test_openapi.py` with one `TestApiDocumentExport` class and a module-level `config_of(host, pipeline)`. It returns a project with languages `[\"python\"]` and `git.pipeline.api-documents` set to two documents: `api/openapi.json` with `export-command: \"uv run python -m api.export\"`, and `billing/openapi.json` with `seed-variable: \"HASH_SEED\"`.\n\nParametrise over the hosts with ids exactly `github`, `gitlab` and `bitbucket`. Render with `PipelineRender().render(config)` and assert on markers:\n- A job or step named for `ProjectJobRender.DOCUMENT_JOB` exists.\n- For each document, it sets the seed variable to each of `ProjectJobRender.HASH_SEEDS` (two different values), runs the export command twice, copies to `<path>.seed-1` and compares with `cmp`.\n- The failure message names the document's path and reads \"differs between two hash seeds\".\n- The default seed variable is `PYTHONHASHSEED`.\n- The job carries the packs' tool set-up as the pack jobs do. For example, the `uv` set-up of the Python pack is in the job on GitHub.\n- With no `api-documents` there is no such job.\n\nNo mocks and no shell run, so the tests pass on the three systems (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/project/test_openapi.py -n 2` collects every test, and they fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests that a bare project's pipeline stays byte for byte today's",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/project/test_bare.py"
    ],
    "brief": "Write the tests of REQ-T03-08 criteria 5 and 8 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md). A project with no image, no API document and no front end gets the pipeline file of T4.07 (REQ-T03-06: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) byte for byte. A project that sets none of the new keys behaves as today (D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nCreate `tests/extension/adapter/git/pipeline/project/test_bare.py` with one `TestBareProject` class and a module-level `config_of(host, languages, pipeline)`. When `pipeline` is None, `git` holds only `host`.\n\n**Before any code of this ticket exists**, render today's pipeline with `PipelineRender().render(config_of(host, languages, None))` on the current code. Do it for each host (`github`, `gitlab`, `bitbucket`) and each language set (`[\"python\"]` and `[\"python\", \"typescript\"]`). Pin `hashlib.sha256(text.encode(\"utf-8\")).hexdigest()` of each render in a module-level `DIGESTS` dict keyed by `(host, language-id)`. Digests, not copies of the files, keep the test independent of line endings on Windows.\n\nThen test, parametrised with ids that start with the host's name:\n- The render without `git.pipeline` matches its digest. This test passes now.\n- The render with `pipeline: {}` matches its digest.\n- The render with `pipeline: {\"stack-files\": [\"compose.e2e.yaml\"]}` matches its digest, since `is_empty()` holds.\n- `PipelineRender().paths(...)` is unchanged.\n- Plain Git still renders nothing with a `pipeline` set: `({}, {})`.\n\nNo mocks. The tests pass on the three systems (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/project/test_bare.py -n 2` collects every test. The digests come from the current code, so the tests without `pipeline` pass now, and the ones with `pipeline` fail only because `git.pipeline` is unknown yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the host syntax check and the managed pipeline with every safeguard",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/project/check/test_syntax.py",
      "tests/extension/adapter/git/pipeline/project/check/test_manifest.py"
    ],
    "brief": "Write the tests of REQ-T03-08 criteria 6 and 7 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md). A pipeline with every safeguard passes each host's own syntax check, and plain Git has none. The pipeline file is a managed file like the others, with a hash, a drift check and overrides (REQ-T07-03: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).\n\nUse a full sample in both files, through a module-level `config_of(host)`. It has languages `[\"python\", \"typescript\"]` and `git.pipeline` with:\n- two images and both `sign-command` and `scan-command`;\n- one API document;\n- `front-ends: [\"frontend/web\"]`, `stack-files: [\"compose.e2e.yaml\"]` and a `playwright-command`.\n\nCreate:\n- `check/test_syntax.py`, one `TestFullPipelineSyntax` class, parametrised over hosts with ids exactly `github`, `gitlab` and `bitbucket`.\n  - The single rendered text gives `HostSchema(host).problems(text) == []`. Use the existing offline schemas: `from tests.extension.adapter.git.pipeline.host_schema import HostSchema`.\n  - Every job id or step name of `ProjectJobRender` (images, image-scan, api-documents, playwright) is present.\n  - Plain Git renders `({}, {})`.\n- `check/test_manifest.py`, one `TestFullPipelineManifest` class, built like `tests/extension/adapter/git/pipeline/test_manifest.py`. Use `StepFiles(\"0.1.0\").render_pipeline(config, tmp_path)` then `write(tmp_path, AiToolScope.PROJECT, files)`, and test that:\n  - the manifest lists the pipeline with `TextFile().digest` of its bytes;\n  - `DriftCheck` finds nothing when the file is unchanged, and `DriftState.DRIFTED` after a hand edit;\n  - an override file at `<OverrideFolder.DEFAULT_FOLDER>/<pipeline path>` is merged and recorded as the managed file's `override`. Read how `OverrideFolder.merge_all` expects an override before writing it, in `src/hscaffold/engine/managed/override/`.\n\nNo mocks. The tests pass on the three systems (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/project/check -n 2` collects every test, and they fail only because the interface is not built yet. The plain Git test passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "The git.pipeline models and the GitConfig.pipeline field",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/git/config.py",
      "src/hscaffold/model/core/config/git/exception/__init__.py",
      "src/hscaffold/model/core/config/git/exception/git_config_exceptions.py",
      "src/hscaffold/model/core/config/git/pipeline/__init__.py",
      "src/hscaffold/model/core/config/git/pipeline/config.py",
      "src/hscaffold/model/core/config/git/pipeline/exception/__init__.py",
      "src/hscaffold/model/core/config/git/pipeline/exception/pipeline_config_exceptions.py",
      "src/hscaffold/model/core/config/git/pipeline/image/__init__.py",
      "src/hscaffold/model/core/config/git/pipeline/image/image.py",
      "src/hscaffold/model/core/config/git/pipeline/image/exception/__init__.py",
      "src/hscaffold/model/core/config/git/pipeline/image/exception/pipeline_image_exceptions.py",
      "src/hscaffold/model/core/config/git/pipeline/document/__init__.py",
      "src/hscaffold/model/core/config/git/pipeline/document/document.py",
      "src/hscaffold/model/core/config/git/pipeline/document/exception/__init__.py",
      "src/hscaffold/model/core/config/git/pipeline/document/exception/api_document_exceptions.py"
    ],
    "brief": "Build the optional `git.pipeline` section of harness.yaml that turns on the safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) for a project with images, an API or front ends. With the section absent, nothing changes (criterion 8, D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWrite the three models exactly as the interface pins them: `PipelineImage`, `ApiDocument` and `PipelineConfig`. Each subclasses `HarnessSection`, as `GitConfig` in `src/hscaffold/model/core/config/git/config.py` does. Add the `pipeline` field and `validate_pipeline` to `GitConfig`, and `SEGitConfigInvalidPipeline` to `git_config_exceptions.py` and the sorted `__all__` of `git/exception/__init__.py`.\n\nFollow AGENT.md, \"Pydantic models\" and \"Exceptions\":\n- every field has a `Field(description=...)` and a `validate_<field>` with `mode=\"before\"`, without `@classmethod`;\n- `None` becomes the default; bools are rejected; strings are stripped and empty ones rejected;\n- cross-field rules go in a `@model_validator(mode=\"after\")`;\n- messages read `Invalid git.pipeline.<key>: {value!r}.` then a hint, like the `SEGitConfig*` exceptions;\n- each grouped exception file starts with its base `SEInvalid<Model>Exception` and its package re-exports it with a sorted `__all__`;\n- models never log; Google docstrings in British English with `Attributes:`; no `|` unions, no `Any`.\n\nUse `Field(default_factory=list)` for the list defaults. Do not touch `src/hscaffold/model/core/config/harness/config/config.py` or any other file that T3.37 holds.\n\nInterface (the tests and the code meet on it): Base (prerequisite, unchanged): hscaffold.model.core.config.harness_section.HarnessSection (pydantic BaseModel). It forbids extra keys, is frozen, validates defaults, and reads and writes kebab-case aliases while fields stay snake_case. It refuses unknown, missing and credential keys with SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigCredential and SEHarnessConfigInvalidSection, from hscaffold.model.core.config.harness.config.exception. The root of the new exception families is SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception. Every new exception takes (message, hint) like the existing SEGitConfig* exceptions.\n\n1. Module hscaffold.model.core.config.git.pipeline.image.image\n   class PipelineImage(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline.images\"\n   - name: str, required. The image repository, such as \"registry.example.com/acme/api\". Stripped, not empty, no whitespace. Raises SEPipelineImageInvalidName.\n   - file: str = \"Dockerfile\". Relative POSIX path: stripped, not empty, not absolute, no \"..\" segment. None becomes the default. Raises SEPipelineImageInvalidFile.\n   - context: str = \".\". Relative POSIX folder, same rules. None becomes the default. Raises SEPipelineImageInvalidContext.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.image.exception (file pipeline_image_exceptions.py): SEInvalidPipelineImageException(SEInvalidHarnessConfigException), then SEPipelineImageInvalidContext, SEPipelineImageInvalidFile and SEPipelineImageInvalidName, each subclassing SEInvalidPipelineImageException.\n\n2. Module hscaffold.model.core.config.git.pipeline.document.document\n   class ApiDocument(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline.api-documents\"\n   - path: str, required. Relative POSIX path of the committed openapi.json, same path rules as PipelineImage.file. Raises SEApiDocumentInvalidPath.\n   - export_command: str, required, YAML key export-command. Stripped, not empty. Raises SEApiDocumentInvalidExportCommand.\n   - seed_variable: str = \"PYTHONHASHSEED\", YAML key seed-variable. Matches ^[A-Z_][A-Z0-9_]*$. None becomes the default. Raises SEApiDocumentInvalidSeedVariable.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.document.exception (file api_document_exceptions.py): SEInvalidApiDocumentException(SEInvalidHarnessConfigException), then SEApiDocumentInvalidExportCommand, SEApiDocumentInvalidPath and SEApiDocumentInvalidSeedVariable, each subclassing SEInvalidApiDocumentException.\n\n3. Module hscaffold.model.core.config.git.pipeline.config\n   class PipelineConfig(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline\"\n   - images: List[PipelineImage] = []. Not a list raises SEPipelineConfigInvalidImages. Items are validated by PipelineImage, which raises its own exceptions.\n   - sign_command: Optional[str] = None, YAML sign-command. Stripped, not empty. Raises SEPipelineConfigInvalidSignCommand.\n   - scan_command: Optional[str] = None, YAML scan-command. Raises SEPipelineConfigInvalidScanCommand.\n   - api_documents: List[ApiDocument] = [], YAML api-documents. Not a list raises SEPipelineConfigInvalidApiDocuments.\n   - front_ends: List[str] = [], YAML front-ends. Relative POSIX folders. Raises SEPipelineConfigInvalidFrontEnds.\n   - stack_files: List[str] = [], YAML stack-files. Relative POSIX paths. Raises SEPipelineConfigInvalidStackFiles.\n   - playwright_command: Optional[str] = None, YAML playwright-command. Raises SEPipelineConfigInvalidPlaywrightCommand.\n   - @model_validator(mode=\"after\") validate_dependencies:\n     - sign_command or scan_command set with no image raises SEPipelineConfigNoImage;\n     - front_ends without playwright_command, or playwright_command without front_ends, raises SEPipelineConfigNoPlaywright.\n   - def is_empty(self) -> bool: True when there is no image, no API document and no front end.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.exception (file pipeline_config_exceptions.py): SEInvalidPipelineConfigException(SEInvalidHarnessConfigException) first, then, sorted, SEPipelineConfigInvalidApiDocuments, SEPipelineConfigInvalidFrontEnds, SEPipelineConfigInvalidImages, SEPipelineConfigInvalidPlaywrightCommand, SEPipelineConfigInvalidScanCommand, SEPipelineConfigInvalidSignCommand, SEPipelineConfigInvalidStackFiles, SEPipelineConfigNoImage and SEPipelineConfigNoPlaywright, each subclassing SEInvalidPipelineConfigException.\n\n4. hscaffold.model.core.config.git.config.GitConfig (changed, other fields unchanged)\n   - pipeline: Optional[PipelineConfig] = None, YAML key git.pipeline.\n   - validate_pipeline(mode=\"before\"): None stays None. A PipelineConfig or a mapping becomes a PipelineConfig. Anything else raises SEGitConfigInvalidPipeline.\n   - SEGitConfigInvalidPipeline is new, subclasses SEInvalidGitConfigException, lives in git_config_exceptions.py and is re-exported by hscaffold.model.core.config.git.exception.\n   - model_dump(mode=\"json\", exclude_none=True) of a GitConfig without pipeline has no \"pipeline\" key.",
    "done_when": "`uv run pytest tests/model/core/config/git -n 2` passes. `uv run pytest tests/core/config -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/core/config/git` and `uv run mypy src/hscaffold/model/core/config/git` pass.",
    "interface": "Base (prerequisite, unchanged): hscaffold.model.core.config.harness_section.HarnessSection (pydantic BaseModel). It forbids extra keys, is frozen, validates defaults, and reads and writes kebab-case aliases while fields stay snake_case. It refuses unknown, missing and credential keys with SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigCredential and SEHarnessConfigInvalidSection, from hscaffold.model.core.config.harness.config.exception. The root of the new exception families is SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception. Every new exception takes (message, hint) like the existing SEGitConfig* exceptions.\n\n1. Module hscaffold.model.core.config.git.pipeline.image.image\n   class PipelineImage(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline.images\"\n   - name: str, required. The image repository, such as \"registry.example.com/acme/api\". Stripped, not empty, no whitespace. Raises SEPipelineImageInvalidName.\n   - file: str = \"Dockerfile\". Relative POSIX path: stripped, not empty, not absolute, no \"..\" segment. None becomes the default. Raises SEPipelineImageInvalidFile.\n   - context: str = \".\". Relative POSIX folder, same rules. None becomes the default. Raises SEPipelineImageInvalidContext.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.image.exception (file pipeline_image_exceptions.py): SEInvalidPipelineImageException(SEInvalidHarnessConfigException), then SEPipelineImageInvalidContext, SEPipelineImageInvalidFile and SEPipelineImageInvalidName, each subclassing SEInvalidPipelineImageException.\n\n2. Module hscaffold.model.core.config.git.pipeline.document.document\n   class ApiDocument(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline.api-documents\"\n   - path: str, required. Relative POSIX path of the committed openapi.json, same path rules as PipelineImage.file. Raises SEApiDocumentInvalidPath.\n   - export_command: str, required, YAML key export-command. Stripped, not empty. Raises SEApiDocumentInvalidExportCommand.\n   - seed_variable: str = \"PYTHONHASHSEED\", YAML key seed-variable. Matches ^[A-Z_][A-Z0-9_]*$. None becomes the default. Raises SEApiDocumentInvalidSeedVariable.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.document.exception (file api_document_exceptions.py): SEInvalidApiDocumentException(SEInvalidHarnessConfigException), then SEApiDocumentInvalidExportCommand, SEApiDocumentInvalidPath and SEApiDocumentInvalidSeedVariable, each subclassing SEInvalidApiDocumentException.\n\n3. Module hscaffold.model.core.config.git.pipeline.config\n   class PipelineConfig(HarnessSection)\n   - SECTION: ClassVar[str] = \"git.pipeline\"\n   - images: List[PipelineImage] = []. Not a list raises SEPipelineConfigInvalidImages. Items are validated by PipelineImage, which raises its own exceptions.\n   - sign_command: Optional[str] = None, YAML sign-command. Stripped, not empty. Raises SEPipelineConfigInvalidSignCommand.\n   - scan_command: Optional[str] = None, YAML scan-command. Raises SEPipelineConfigInvalidScanCommand.\n   - api_documents: List[ApiDocument] = [], YAML api-documents. Not a list raises SEPipelineConfigInvalidApiDocuments.\n   - front_ends: List[str] = [], YAML front-ends. Relative POSIX folders. Raises SEPipelineConfigInvalidFrontEnds.\n   - stack_files: List[str] = [], YAML stack-files. Relative POSIX paths. Raises SEPipelineConfigInvalidStackFiles.\n   - playwright_command: Optional[str] = None, YAML playwright-command. Raises SEPipelineConfigInvalidPlaywrightCommand.\n   - @model_validator(mode=\"after\") validate_dependencies:\n     - sign_command or scan_command set with no image raises SEPipelineConfigNoImage;\n     - front_ends without playwright_command, or playwright_command without front_ends, raises SEPipelineConfigNoPlaywright.\n   - def is_empty(self) -> bool: True when there is no image, no API document and no front end.\n   Exceptions in package hscaffold.model.core.config.git.pipeline.exception (file pipeline_config_exceptions.py): SEInvalidPipelineConfigException(SEInvalidHarnessConfigException) first, then, sorted, SEPipelineConfigInvalidApiDocuments, SEPipelineConfigInvalidFrontEnds, SEPipelineConfigInvalidImages, SEPipelineConfigInvalidPlaywrightCommand, SEPipelineConfigInvalidScanCommand, SEPipelineConfigInvalidSignCommand, SEPipelineConfigInvalidStackFiles, SEPipelineConfigNoImage and SEPipelineConfigNoPlaywright, each subclassing SEInvalidPipelineConfigException.\n\n4. hscaffold.model.core.config.git.config.GitConfig (changed, other fields unchanged)\n   - pipeline: Optional[PipelineConfig] = None, YAML key git.pipeline.\n   - validate_pipeline(mode=\"before\"): None stays None. A PipelineConfig or a mapping becomes a PipelineConfig. Anything else raises SEGitConfigInvalidPipeline.\n   - SEGitConfigInvalidPipeline is new, subclasses SEInvalidGitConfigException, lives in git_config_exceptions.py and is re-exported by hscaffold.model.core.config.git.exception.\n   - model_dump(mode=\"json\", exclude_none=True) of a GitConfig without pipeline has no \"pipeline\" key.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "ProjectJobRender, wired into PipelineRender, with GitHub's templates",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K03",
      "K04",
      "K05",
      "K06",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/render.py",
      "src/hscaffold/module/setup/generation/pipeline/project/__init__.py",
      "src/hscaffold/module/setup/generation/pipeline/project/project.py",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/project/scan.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml"
    ],
    "brief": "Render the four safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) into the CI pipeline of T4.07 (REQ-T03-06: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md):\n- one image tag per run, with signing retried;\n- Playwright only when its paths change (D42: docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md);\n- each API document exported under two hash seeds;\n- a scan on a build without cache.\n\nCreate `ProjectJobRender` in `src/hscaffold/module/setup/generation/pipeline/project/project.py` exactly as the interface pins it. It builds host-neutral step scripts with `shlex`, fills the existing `step.yml` and `job.yml` parts and the new `project/*.yml` parts through `TemplateRenderer().fill`, as `PipelineRender._job` does, and quotes values with `json.dumps` like `PipelineRender._quoted`. **No branch on a host's name**: a host differs only by its templates.\n\nIn `PipelineRender` (`render.py`), keep every public signature. In `render`, after `_jobs`:\n- when `config.git.pipeline` is not None, compute the image and setups of the union of the packs' CI tools with the existing `_tools`, `_image` and `_setups`, in a new private helper;\n- then append `ProjectJobRender().jobs(config.git.pipeline, parts, image, setups)`.\n\nWith `pipeline` None or `is_empty()`, the text must stay byte for byte today's (criteria 5 and 8, D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). The existing `tests/extension/adapter/git/pipeline/test_syntax.py` and `test_manifest.py` must pass unchanged.\n\nWrite GitHub's parts in `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/`. Indent them like `job.yml` (two spaces under `jobs:`).\n- `image.yml`:\n  - `runs-on: ubuntu-latest`, checkout;\n  - job-level `permissions` (`contents: read`, `packages: write`, `id-token: write`);\n  - job-level `env: TAG: ${{ github.sha }}-${{ github.run_number }}`;\n  - `{{ steps }}`.\n- `scan.yml`: the same without push permissions.\n- `playwright.yml` holds two jobs:\n  - `changes`: checkout with `fetch-depth: 0`, then one step that lists the changed paths (`git diff --name-only` against the pull request's base or the pushed `before` commit), matches them against `{{ patterns }}` and writes `run=true` or `run=false` to `$GITHUB_OUTPUT`; it exposes that as `outputs.run`;\n  - `{{ id }}`: `needs: changes`, `if: needs.changes.outputs.run == 'true'`, then the steps.\n\nPlaceholders with a dot, such as `${{ github.sha }}`, are left as they are by `TemplateRenderer.fill`, whose names have no dot. The base `ci.yml` stays unchanged.\n\nFollow AGENT.md:\n- logger last, stored by the class itself;\n- banners, async after sync;\n- Google docstrings; no module-level code; no `|` unions;\n- lazy logs; nothing logs a file's content.\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline -n 2 -k \"github or plain\"` passes. `uv run pytest tests/extension/adapter/git/pipeline/test_syntax.py tests/extension/adapter/git/pipeline/test_manifest.py tests/extension/adapter/git/pipeline/project/test_bare.py -n 2` passes for every host. `uv run pytest tests/module/setup -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/setup/generation/pipeline` and `uv run mypy src/hscaffold/module/setup/generation/pipeline` pass.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "GitLab's templates of the image, scan and Playwright jobs",
    "agent": "implementer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/scan.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/playwright.yml"
    ],
    "brief": "Write GitLab's template parts for the safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), filled by `ProjectJobRender` (K09) with the placeholders the interface pins. Model them on the existing `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/job.yml`: top-level job, `stage: checks`.\n\nKeep the base `ci.yml` and its `stages: [checks]` unchanged, so that a bare project's file stays byte for byte today's (criterion 5).\n- `image.yml` and `scan.yml`:\n  - `{{ id }}:`, `stage: checks`, `image: docker:27`, `services: [docker:27-dind]`;\n  - `variables:` with `DOCKER_TLS_CERTDIR: \"/certs\"`;\n  - `image.yml` adds `TAG: \"$CI_COMMIT_SHA-$CI_PIPELINE_IID\"`;\n  - `script:` then `{{ steps }}`.\n- `playwright.yml`:\n  - `{{ id }}:`, `stage: checks`, `image: {{ image }}`;\n  - `rules:` with one `- changes: {{ paths }}`;\n  - `script:` then `{{ steps }}`.\n\nIf a test shows that a `{{ steps }}` line from `step.yml` does not fit, report it in `blocked_by` for K09's owner (TKT-19) rather than changing a Python file. The pipeline must pass GitLab's schema in `tests/extension/adapter/git/pipeline/schema/gitlab.json` (criterion 6).\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline -n 2 -k gitlab` passes.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "Bitbucket's templates of the image, scan and Playwright steps",
    "agent": "implementer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/scan.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/playwright.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/document.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/document.yml"
    ],
    "brief": "Write Bitbucket's template parts for the safeguards of REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), filled by `ProjectJobRender` (K09) with the placeholders the interface pins. Model them on the existing `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml`: list items `      - step:` under the `\"**\": &checks` anchor of `ci.yml`. Keep the base `ci.yml` unchanged (criterion 5). Add `project/document.yml` for Bitbucket and GitLab, which `ProjectJobRender` reads for the API-document job of every host (as GitHub's `project/document.yml` does): each is the body of its host's `pipeline/job.yml`; Bitbucket's adds `      # {{ id }}` as its first line, since a Bitbucket step has no id key, and GitLab's job key already carries the id. Leave both `job.yml` files unchanged, as the byte-for-byte tests of `test_bare.py` pin them.\n- `image.yml` and `scan.yml`:\n  - `- step:` with `name: {{ name }}` and `services: [docker]`;\n  - `script:` whose first line in `image.yml` exports `TAG=\"$BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\"`, then `{{ steps }}`.\n- `playwright.yml`:\n  - `- step:` with `name: {{ name }}`, `image: {{ image }}`;\n  - `condition:` then `changesets:` then `includePaths: {{ paths }}`;\n  - `script:` then `{{ steps }}`.\n\nThe pipeline must pass Bitbucket's schema in `tests/extension/adapter/git/pipeline/schema/bitbucket.json` (criterion 6). If a `{{ steps }}` line from `step.yml` does not fit, report it in `blocked_by` for K09's owner (TKT-19) rather than changing a Python file.\n\nInterface (the tests and the code meet on it): Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline -n 2 -k bitbucket` passes, and so does `uv run pytest tests/extension/adapter/git/pipeline -n 2 -k \"gitlab and api\"`.",
    "interface": "Prerequisite, unchanged signatures: hscaffold.module.setup.generation.pipeline.render.PipelineRender\n- def __init__(self, lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def paths(self, config: HarnessConfig) -> List[str]\n- def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n- After the pack jobs, render() appends the jobs of ProjectJobRender when config.git.pipeline is not None.\n- When config.git.pipeline is None, or PipelineConfig.is_empty() is True, every text is byte for byte today's.\n\nPrerequisite, unchanged: hscaffold.module.setup.generation.step.file.file.StepFiles(engine_version: str)\n- render_pipeline(config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n- write(scope_root: Path, scope: AiToolScope, files) -> Manifest\n\nNew module hscaffold.module.setup.generation.pipeline.project.project, class ProjectJobRender (no base class)\n- FOLDER: ClassVar[str] = \"project\"\n- IMAGE_JOB: ClassVar[str] = \"images\"\n- SCAN_JOB: ClassVar[str] = \"image-scan\"\n- DOCUMENT_JOB: ClassVar[str] = \"api-documents\"\n- PLAYWRIGHT_JOB: ClassVar[str] = \"playwright\"\n- SIGN_ATTEMPTS: ClassVar[int] = 3\n- HASH_SEEDS: ClassVar[Tuple[str, str]] = (\"1\", \"2\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]\n  - Returns [] when pipeline is None or pipeline.is_empty().\n  - Otherwise it returns the filled jobs in this order, each present only when its condition holds:\n    - the image job, when there are images;\n    - the scan job, when there are images and a scan_command;\n    - the API-document job, when there are api_documents;\n    - the Playwright job, when there are front_ends.\n  - Raises nothing of its own; the errors of TemplateRenderer.fill propagate.\n\nTemplate parts, for each host, in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/:\n- The existing step.yml (placeholders name, folder, command, script) fills every step line, with folder \".\".\n- The existing job.yml (placeholders id, name, image, steps) fills the API-document job, with the image and tool setups of the packs' CI tools.\n- New project/image.yml and project/scan.yml: placeholders id, name, steps. They hold the host's Docker set-up.\n- project/image.yml defines TAG as the commit identifier and the run number:\n  - GitHub: ${{ github.sha }}-${{ github.run_number }}\n  - GitLab: $CI_COMMIT_SHA-$CI_PIPELINE_IID\n  - Bitbucket: $BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER\n- New project/playwright.yml: placeholders id, name, image, steps, paths, patterns.\n\nStep scripts, host-neutral, built by ProjectJobRender:\n- Image job, per image:\n  - docker build --file <file> --tag \"<name>:$TAG\" <context>\n  - docker push \"<name>:$TAG\"\n  - with a sign_command: export IMAGE=\"<name>:$TAG\", then the sign command in a loop of SIGN_ATTEMPTS attempts that breaks on success and runs exit 1 after the last failure.\n- Scan job, per image: docker build --pull --no-cache --file <file> --tag \"<name>:scan\" <context>, then the scan_command with IMAGE=\"<name>:scan\".\n- API-document job, per document:\n  - <seed_variable>=1 then the export command;\n  - cp <path> <path>.seed-1;\n  - <seed_variable>=2 then the export command;\n  - cmp -s <path>.seed-1 <path>, which on difference prints \"<path> differs between two hash seeds.\" to stderr and exits 1;\n  - finally removes <path>.seed-1.\n- Playwright job: one step running the playwright_command.\n- Watched paths: <front end>/** for each front end, each API document's path, and each stack file. They are written as a JSON flow list for {{ paths }} and as shell-quoted words for {{ patterns }}.\n- Change filter per host:\n  - GitHub: a job `changes` outputs whether a changed path matches, and the playwright job has `needs: changes` and an `if:` on that output;\n  - GitLab: the job has `rules:` with `changes:` set to the paths;\n  - Bitbucket: the step has `condition: changesets: includePaths:` set to the paths.\n\nModel: hscaffold.model.core.config.git.pipeline.config.PipelineConfig, read from GitConfig.pipeline: Optional[PipelineConfig] = None. YAML keys under git.pipeline:\n- images: [{name, file = \"Dockerfile\", context = \".\"}]\n- sign-command, scan-command\n- api-documents: [{path, export-command, seed-variable = \"PYTHONHASHSEED\"}]\n- front-ends, stack-files, playwright-command",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "READMEs of module/setup, conf and model/core/config",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/module/setup/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/"
    ],
    "brief": "Update the READMEs of the three folders whose code or data this ticket changed (TKT-29), with the `readme` skill (`.claude/skills/readme/`): the root README's shape, prose on how it works, a Mermaid diagram and a fresh graph from `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Each update applies REQ-T03-08 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) and REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).\n- `src/hscaffold/model/core/config/README.md`: the optional `git.pipeline` section. Cover:\n  - its keys `images` (name, file, context), `sign-command`, `scan-command`, `api-documents` (path, export-command, seed-variable), `front-ends`, `stack-files` and `playwright-command`;\n  - their rules and exceptions;\n  - that leaving the section out keeps today's pipeline (D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- `src/hscaffold/module/setup/README.md`: how `PipelineRender` appends the jobs of `ProjectJobRender` after the pack jobs. Cover:\n  - the tag of the commit and run number;\n  - the three signing attempts;\n  - the two hash seeds and the `cmp`;\n  - the scan built with `--pull --no-cache`;\n  - the Playwright filter on changed paths (D42: docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md);\n  - that the hosts differ only by their templates.\n- `src/hscaffold/conf/README.md`: the new `templates/adapter/git/<host>/pipeline/project/` parts (`image.yml`, `scan.yml`, `playwright.yml`) and their placeholders.\n\nWrite in plain British English, with no em dashes. Leave the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/module/README.md`) alone: `ticket_tree.py integrate` redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` each print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
