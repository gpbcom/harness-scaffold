# 🎫 T4.17: Pipelines of projects with images, an API or front ends

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project may add an optional `git.pipeline` section to `harness.yaml` that names its images, API documents, front ends and commands.
- With the section, the rendered CI pipeline of GitHub, GitLab and Bitbucket gets up to four more jobs: images tagged once per run and signed with retries, a scan on a fresh build without cache, each `openapi.json` exported under two hash seeds and compared, and Playwright run only when a watched path changes.
- Without the section, or with one that sets no image, API document or front end, the pipeline is byte for byte the one of T4.07 (REQ-T03-08 criterion 8, D47).

## 🏗️ How it works

1. **The section is read:** `GitConfig` gains a `pipeline` field, turned into a `PipelineConfig` or refused with `SEGitConfigInvalidPipeline`, in [`config.py:205-227`](../../../src/hscaffold/model/core/config/git/config.py#L205-L227). A dump leaves the key out when it is absent, so `harness.yaml` is written back unchanged, in [`config.py:246-261`](../../../src/hscaffold/model/core/config/git/config.py#L246-L261).
2. **The section is validated:** [`PipelineConfig`](../../../src/hscaffold/model/core/config/git/pipeline/config.py#L26) checks each field, then [`validate_dependencies`](../../../src/hscaffold/model/core/config/git/pipeline/config.py#L212) refuses a sign or scan command with no image and front ends without a Playwright command (or the reverse). [`is_empty`](../../../src/hscaffold/model/core/config/git/pipeline/config.py#L238) says when nothing is to be rendered. Images and API documents are the models [`PipelineImage`](../../../src/hscaffold/model/core/config/git/pipeline/image/image.py#L18) and [`ApiDocument`](../../../src/hscaffold/model/core/config/git/pipeline/document/document.py#L20).
3. **The pack jobs come first:** `PipelineRender.render` builds the jobs of the packs as before, then appends the project jobs, in [`render.py:306`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L306). It returns early when there is no pack job, which is why a project with no CI step gets no pipeline at all.
4. **The tools are reused:** `_project_jobs` returns nothing for an absent or empty section, otherwise it gathers the CI tools of every pack for the image and set-ups, and calls `ProjectJobRender`, in [`render.py:247-267`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L247-L267).
5. **The jobs are listed:** `ProjectJobRender.jobs` returns `[]` for no section, then fills in order the image job, the scan job (needs a scan command), the document job and the Playwright job, in [`project.py:290-311`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L290-L311). The list is built by `_jobs_of`, in [`project.py:234-271`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L234-L271).
6. **The scripts are built in Python:**
   - image: `docker build`, `docker push` with `$TAG`, then the sign command in a loop of three attempts that ends in `exit 1`, in [`project.py:132-153`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L132-L153) and [`project.py:112-130`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L112-L130);
   - scan: `docker build --pull --no-cache`, tagged `:scan`, then the scan command with `IMAGE` set, in [`project.py:155-175`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L155-L175);
   - API document: export under seed 1, copy, export under seed 2, `cmp -s`, a message naming the file on difference, in [`project.py:177-202`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L177-L202);
   - Playwright: the watched paths (front-end globs, API documents, stack files) in [`project.py:219-232`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L219-L232), given as a JSON list and as shell words, in [`project.py:261-269`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L261-L269).
7. **Each host's part gives the syntax:** the code never tests a host's name. Each host has `image.yml`, `scan.yml`, `document.yml` and `playwright.yml` under `pipeline/project/`. The tag is set in [`github/.../image.yml:9`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml#L9), and the GitHub change filter is a `changes` job that the Playwright job needs, in [`github/.../playwright.yml:1-31`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml#L1-L31). GitLab uses `rules: changes` ([`gitlab/.../playwright.yml:4-5`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/playwright.yml#L4-L5)) and Bitbucket `condition: changesets: includePaths` ([`bitbucket/.../playwright.yml:5-7`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/playwright.yml#L5-L7)).

```mermaid
flowchart LR
  A[harness.yaml git.pipeline] --> B[GitConfig / PipelineConfig]
  B --> C[PipelineRender.render]
  C --> D[pack jobs]
  C --> E[ProjectJobRender.jobs]
  E --> F[host parts: image, scan, document, playwright]
  D --> G[pipeline file]
  F --> G
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [196-220](../../../src/hscaffold/conf/README.md#L196) | +25 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/document.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/document.yml) | Added | [1-6](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/document.yml#L1) | +6 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml) | Added | [1-8](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml#L1) | +8 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/playwright.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/playwright.yml) | Added | [1-9](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/playwright.yml#L1) | +9 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/scan.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/scan.yml) | Added | [1-7](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/scan.yml#L1) | +7 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml) | Added | [1-7](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml#L1) | +7 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml) | Added | [1-12](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml#L1) | +12 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml) | Added | [1-31](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml#L1) | +31 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/pipeline/project/scan.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/scan.yml) | Added | [1-8](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/scan.yml#L1) | +8 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/document.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/document.yml) | Added | [1-5](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/document.yml#L1) | +5 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml) | Added | [1-10](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml#L1) | +10 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/playwright.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/playwright.yml) | Added | [1-7](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/playwright.yml#L1) | +7 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/scan.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/scan.yml) | Added | [1-9](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/scan.yml#L1) | +9 | −0 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [502-525](../../../src/hscaffold/model/core/config/README.md#L502) | +24 | −0 |
| [`src/hscaffold/model/core/config/git/config.py`](../../../src/hscaffold/model/core/config/git/config.py) | Modified | [4](../../../src/hscaffold/model/core/config/git/config.py#L4), [8](../../../src/hscaffold/model/core/config/git/config.py#L8), [17](../../../src/hscaffold/model/core/config/git/config.py#L17), [22](../../../src/hscaffold/model/core/config/git/config.py#L22), [40](../../../src/hscaffold/model/core/config/git/config.py#L40), [65-68](../../../src/hscaffold/model/core/config/git/config.py#L65), [204-228](../../../src/hscaffold/model/core/config/git/config.py#L204), [246-262](../../../src/hscaffold/model/core/config/git/config.py#L246) | +51 | −2 |
| [`src/hscaffold/model/core/config/git/exception/__init__.py`](../../../src/hscaffold/model/core/config/git/exception/__init__.py) | Modified | [8](../../../src/hscaffold/model/core/config/git/exception/__init__.py#L8), [20](../../../src/hscaffold/model/core/config/git/exception/__init__.py#L20) | +2 | −0 |
| [`src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`](../../../src/hscaffold/model/core/config/git/exception/git_config_exceptions.py) | Modified | [27-30](../../../src/hscaffold/model/core/config/git/exception/git_config_exceptions.py#L27) | +4 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/__init__.py`](../../../src/hscaffold/model/core/config/git/pipeline/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/config.py`](../../../src/hscaffold/model/core/config/git/pipeline/config.py) | Added | [1-244](../../../src/hscaffold/model/core/config/git/pipeline/config.py#L1) | +244 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/document/__init__.py`](../../../src/hscaffold/model/core/config/git/pipeline/document/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/document/document.py`](../../../src/hscaffold/model/core/config/git/pipeline/document/document.py) | Added | [1-100](../../../src/hscaffold/model/core/config/git/pipeline/document/document.py#L1) | +100 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/document/exception/__init__.py`](../../../src/hscaffold/model/core/config/git/pipeline/document/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/core/config/git/pipeline/document/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/document/exception/api_document_exceptions.py`](../../../src/hscaffold/model/core/config/git/pipeline/document/exception/api_document_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/core/config/git/pipeline/document/exception/api_document_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/exception/__init__.py`](../../../src/hscaffold/model/core/config/git/pipeline/exception/__init__.py) | Added | [1-27](../../../src/hscaffold/model/core/config/git/pipeline/exception/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/exception/pipeline_config_exceptions.py`](../../../src/hscaffold/model/core/config/git/pipeline/exception/pipeline_config_exceptions.py) | Added | [1-44](../../../src/hscaffold/model/core/config/git/pipeline/exception/pipeline_config_exceptions.py#L1) | +44 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/image/__init__.py`](../../../src/hscaffold/model/core/config/git/pipeline/image/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/image/exception/__init__.py`](../../../src/hscaffold/model/core/config/git/pipeline/image/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/core/config/git/pipeline/image/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/image/exception/pipeline_image_exceptions.py`](../../../src/hscaffold/model/core/config/git/pipeline/image/exception/pipeline_image_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/core/config/git/pipeline/image/exception/pipeline_image_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/core/config/git/pipeline/image/image.py`](../../../src/hscaffold/model/core/config/git/pipeline/image/image.py) | Added | [1-112](../../../src/hscaffold/model/core/config/git/pipeline/image/image.py#L1) | +112 | −0 |
| [`src/hscaffold/module/setup/.graphify/graph.svg`](../../../src/hscaffold/module/setup/.graphify/graph.svg) | Modified | 🔄 generated | +23356 | −22342 |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) | Modified | [619-652](../../../src/hscaffold/module/setup/README.md#L619) | +34 | −0 |
| [`src/hscaffold/module/setup/generation/pipeline/project/__init__.py`](../../../src/hscaffold/module/setup/generation/pipeline/project/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/setup/generation/pipeline/project/project.py`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py) | Added | [1-311](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L1) | +311 | −0 |
| [`src/hscaffold/module/setup/generation/pipeline/render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py) | Modified | [22](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L22), [247-268](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L247), [306](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L306) | +24 | −0 |
| [`tests/extension/adapter/git/pipeline/project/check/test_manifest.py`](../../../tests/extension/adapter/git/pipeline/project/check/test_manifest.py) | Added | [1-103](../../../tests/extension/adapter/git/pipeline/project/check/test_manifest.py#L1) | +103 | −0 |
| [`tests/extension/adapter/git/pipeline/project/check/test_syntax.py`](../../../tests/extension/adapter/git/pipeline/project/check/test_syntax.py) | Added | [1-77](../../../tests/extension/adapter/git/pipeline/project/check/test_syntax.py#L1) | +77 | −0 |
| [`tests/extension/adapter/git/pipeline/project/image/test_scan.py`](../../../tests/extension/adapter/git/pipeline/project/image/test_scan.py) | Added | [1-96](../../../tests/extension/adapter/git/pipeline/project/image/test_scan.py#L1) | +96 | −0 |
| [`tests/extension/adapter/git/pipeline/project/image/test_tag.py`](../../../tests/extension/adapter/git/pipeline/project/image/test_tag.py) | Added | [1-127](../../../tests/extension/adapter/git/pipeline/project/image/test_tag.py#L1) | +127 | −0 |
| [`tests/extension/adapter/git/pipeline/project/test_bare.py`](../../../tests/extension/adapter/git/pipeline/project/test_bare.py) | Added | [1-86](../../../tests/extension/adapter/git/pipeline/project/test_bare.py#L1) | +86 | −0 |
| [`tests/extension/adapter/git/pipeline/project/test_openapi.py`](../../../tests/extension/adapter/git/pipeline/project/test_openapi.py) | Added | [1-108](../../../tests/extension/adapter/git/pipeline/project/test_openapi.py#L1) | +108 | −0 |
| [`tests/extension/adapter/git/pipeline/project/test_playwright.py`](../../../tests/extension/adapter/git/pipeline/project/test_playwright.py) | Added | [1-159](../../../tests/extension/adapter/git/pipeline/project/test_playwright.py#L1) | +159 | −0 |
| [`tests/model/core/config/git/pipeline/document/test_document.py`](../../../tests/model/core/config/git/pipeline/document/test_document.py) | Added | [1-80](../../../tests/model/core/config/git/pipeline/document/test_document.py#L1) | +80 | −0 |
| [`tests/model/core/config/git/pipeline/image/test_image.py`](../../../tests/model/core/config/git/pipeline/image/test_image.py) | Added | [1-87](../../../tests/model/core/config/git/pipeline/image/test_image.py#L1) | +87 | −0 |
| [`tests/model/core/config/git/pipeline/test_config.py`](../../../tests/model/core/config/git/pipeline/test_config.py) | Added | [1-172](../../../tests/model/core/config/git/pipeline/test_config.py#L1) | +172 | −0 |
| [`tests/model/core/config/git/test_config.py`](../../../tests/model/core/config/git/test_config.py) | Modified | [19](../../../tests/model/core/config/git/test_config.py#L19), [25](../../../tests/model/core/config/git/test_config.py#L25), [231-250](../../../tests/model/core/config/git/test_config.py#L231) | +22 | −0 |
| **45 files** | | | **+25664** | **−22344** |
<!-- /changes -->

- [`src/hscaffold/model/core/config/git/config.py`](../../../src/hscaffold/model/core/config/git/config.py), lines [`65-67`](../../../src/hscaffold/model/core/config/git/config.py#L65-L67), [`205-227`](../../../src/hscaffold/model/core/config/git/config.py#L205-L227) and [`246-261`](../../../src/hscaffold/model/core/config/git/config.py#L246-L261): the optional `pipeline` field, its validator and a serializer that drops it when absent. The exception `SEGitConfigInvalidPipeline` is added to [`git_config_exceptions.py`](../../../src/hscaffold/model/core/config/git/exception/git_config_exceptions.py) and re-exported by [`__init__.py`](../../../src/hscaffold/model/core/config/git/exception/__init__.py).
- [`src/hscaffold/model/core/config/git/pipeline/`](../../../src/hscaffold/model/core/config/git/pipeline/config.py): the models `PipelineConfig`, `PipelineImage` and `ApiDocument`, each with its exception family in an `exception/` package.
- [`src/hscaffold/module/setup/generation/pipeline/project/project.py`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py): the new `ProjectJobRender`.
- [`src/hscaffold/module/setup/generation/pipeline/render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py), lines [`247-267`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L247-L267) and [`306`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L306): the wiring, with no public signature changed.
- The twelve templates, four per host, under [`github`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml), [`gitlab`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml) and [`bitbucket`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml) `pipeline/project/`. They sit in `conf/templates/` because YAML lives only in `conf/` (AGENT.md). The two `document.yml` files of GitLab ([`document.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/document.yml)) and Bitbucket ([`document.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/document.yml)) were added after the first review round, as the render fails when a host lacks a part.
- Tests: [`tests/model/core/config/git/pipeline/`](../../../tests/model/core/config/git/pipeline/test_config.py) and [`test_config.py`](../../../tests/model/core/config/git/test_config.py) for the models; [`tests/extension/adapter/git/pipeline/project/`](../../../tests/extension/adapter/git/pipeline/project/test_bare.py) for the byte-for-byte bare project ([`test_bare.py`](../../../tests/extension/adapter/git/pipeline/project/test_bare.py)), the tag ([`test_tag.py`](../../../tests/extension/adapter/git/pipeline/project/image/test_tag.py)), the scan ([`test_scan.py`](../../../tests/extension/adapter/git/pipeline/project/image/test_scan.py)), the export ([`test_openapi.py`](../../../tests/extension/adapter/git/pipeline/project/test_openapi.py)), Playwright ([`test_playwright.py`](../../../tests/extension/adapter/git/pipeline/project/test_playwright.py)), and the host schema check and manifest ([`test_syntax.py`](../../../tests/extension/adapter/git/pipeline/project/check/test_syntax.py), [`test_manifest.py`](../../../tests/extension/adapter/git/pipeline/project/check/test_manifest.py)).
- READMEs and graphs: [`conf/README.md`](../../../src/hscaffold/conf/README.md) lines [`195-218`](../../../src/hscaffold/conf/README.md#L195-L218), [`module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) from [`619`](../../../src/hscaffold/module/setup/README.md#L619) and [`model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) from [`477`](../../../src/hscaffold/model/core/config/README.md#L477), with their `.graphify/graph.svg` redrawn (TKT-29).

## 🧪 How to test it

```bash
uv run pytest tests/model/core/config/git -n 2
uv run pytest tests/extension/adapter/git/pipeline/project -n 2
uv run pytest tests/convention -n 2
```

The tests read the rendered text and check it against each host's offline schema. They run neither Docker nor a shell.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 23633 passed, 30 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean after round 2.
- [verdict.json](tests-evidences/verdict.json): `passed: true`; [onto-develop](tests-evidences/onto-develop.txt), [ticket-refs](tests-evidences/ticket-refs.txt), [plan-view](tests-evidences/plan-view.txt).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`project.py`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py), [`github image.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml), [`gitlab image.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml), [`bitbucket image.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml) | The images job runs `docker push` with no registry login, on every pull_request event. On hosted runners the push fails before signing, and fork pull requests get no write token. REQ-T03-08 says nothing of this: record it as an open question for the owner (a `login-command` key, or pushing only from the main and development branches), without inventing the answer. |
| [`github playwright.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml) | When `git diff "$BASE" HEAD` fails (empty BASE, zero `before` SHA, force-push), `run` stays false and Playwright is skipped silently. Default to `run=true` when the diff cannot be computed. The job id `changes` could also collide with a pack's job id. |
| [`test_playwright.py`](../../../tests/extension/adapter/git/pipeline/project/test_playwright.py) | Criterion 2 is tested only by the shape of the filter. Add a test that runs the GitHub filter with bash in a temporary git repository and checks `run=false` outside the watched paths and `run=true` under `frontend/web/`. |
| [`render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py) | The project jobs are appended only after `if not jobs: return {}, {}`, so a project whose packs give no CI step gets no pipeline even with images or API documents. State this in the module/setup README, or render the project jobs alone. |
| [`config.py`](../../../src/hscaffold/model/core/config/git/pipeline/config.py) | `stack-files` with no front end is accepted then ignored, as `is_empty()` is true. Refuse it like `SEPipelineConfigNoPlaywright`, or say in the model README that it does nothing alone. |
| [`project.py`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py) | The shell lines (docker build and push, sign loop, cp/cmp/rm) are written in Python, not in the templates. Consider moving them to the host parts or a catalogue. The `{seed}=N {export-command}` prefix applies only to the first simple command of a compound export command: document this in the model README. |
| [`github document.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml) | It has a redundant id comment above the job key that the other three GitHub parts lack. Drop it. |
| [`TICKET.md`](TICKET.md) | "What it delivers" still names `src/hscaffold/extension/adapter/git/<host>/templates/`, but the templates live in `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/project/`. Align the wording, or record it as an assumption. |
