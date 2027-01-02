🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-08 Pipelines of projects with images, an API or front ends

# 📌 REQ-T03-08 Pipelines of projects with images, an API or front ends

**Status:** ✅ specified

## 🗣️ Statement

The generated pipelines must give a project that builds images, serves an API or has front ends four safeguards: one image tag per CI run with its signing retried, Playwright run only when a front end, an API document or the stack changes, each `openapi.json` exported under two hash seeds and compared byte for byte, and a local image scan that forces a fresh package layer.

## 💭 Why

The source project's pipelines learned these four lessons the hard way, and a project the engine sets up deserves them ([D42](../../../06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md) already spends CI minutes where they find faults). They belong in the generated pipelines of the three hosts, for the projects that need them only.

## ☑️ Acceptance criteria

1. Given a project whose files hold an image build, when its pipeline is rendered, then each run tags the images it builds with one tag of its own (the commit identifier and the run number) and the signing step is retried (up to three times) before the run fails.
2. Given a project with front ends and an API document, when a change touches none of a front end, an API document or the stack's files, then the Playwright job does not run, as [D42](../../../06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md) does for this repository.
3. Given an `openapi.json` committed in the project, when the pipeline runs, then it exports the document twice under two different hash seeds (`PYTHONHASHSEED` for Python projects) and fails when the two exports differ by a byte, naming the file.
4. Given a project that scans its images locally, when the scan step runs, then it builds the package layer afresh so that a cached layer never hides a vulnerable package.
5. Given a project with no image, no API document and no front end, when its pipeline is rendered, then the file is byte for byte the one rendered today ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
6. Given each of GitHub, GitLab and Bitbucket, when a pipeline with these steps is rendered, then it passes the host's own syntax check, and plain Git has none.
7. Given a pipeline file with these steps, when the manifest is read, then it is a managed file like the others, with a hash, a drift check and overrides ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
8. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Hosts whose rendered pipeline with these steps passes its syntax check: 3 of 3. Pipelines of a project without images, an API or front ends that differ from today's: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[T3 Git host adapters](../../../03-technical/t03-git-host-adapters/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md).

## 🧪 Tests

`tests/extension/adapter/git/` renders the pipelines for a sample project with images, an API document and a front end, and for a bare project, and validates each with the host's schema or linter. Run on the three systems ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.17).

## ❓ Open questions

None.

---

⬅️ [REQ-T03-07 The person behind each account](req-t03-07-the-person-behind-each-account.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T03-09 Every Git call runs untranslated and never prompts](req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md)
