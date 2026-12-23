# 🎫 T6.06: Review note (confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/T6.06`

## 🆕 What changed

- On GitLab and Bitbucket, the release job keeps a Python image (`image/release.txt`, `python:3.13`) whenever the image the first tool would choose is not a Python one. A project whose pack already gives `python:3.11` keeps that image.
- When a pack uses pnpm or node, the release job installs Node.js through a new `tool/node.yml` part (nodesource, using the pack's version or `lts`), placed before the pnpm line and before `pip install harness-scaffold` and `hscaffold release`.
- A new parametrised test covers pnpm only and uv with pnpm on both hosts. The digests of the bare-project pipelines are updated.

## ☑️ Acceptance criteria

This round only confirms the fix. Criteria 1 to 8 stand as in the round-1 review. The fix affects criterion 2, the rendered workflow of each host: its syntax still checks, and on GitLab and Bitbucket the release job can now start for TypeScript projects (`tests/module/setup/generation/pipeline/test_release.py`, `tests-evidences/pytest.txt`: 26635 passed).

| Criterion | Evidence | Result |
| --- | --- | --- |
| 2. Rendered workflow of each host passes its syntax check | `tests/module/setup/generation/pipeline/test_release.py`, `tests/extension/adapter/git/pipeline/project/test_bare.py`, `tests-evidences/pytest.txt` | ✅ Pass |

## 🔦 Look at first

- `PipelineRender._release`, which chooses the image and adds Node: `src/hscaffold/module/setup/generation/pipeline/render.py` (around lines 316-326).
- `_setups` fills every `tool/<tool>.yml` that exists, so the new node part also reaches the TypeScript pack jobs and the project jobs (see the first follow-up): `src/hscaffold/conf/templates/adapter/git/{gitlab,bitbucket}/pipeline/tool/node.yml`.

## 🧐 Assumptions accepted

- Node `lts` when no step names a Node version: accepted. No specification names one, and the real TypeScript pack always gives `22`.

## 🔜 Follow-ups

- The node part also runs in TypeScript jobs on `node:22`, which already have Node. Those jobs now spend time on a reinstall and fetch the nodesource script. Fill the part only in the release job, or skip it when node chose the image.
- The setup and conf READMEs do not yet describe how the release job chooses its image, or the node part.
- Image names are compared with `split(":")[0]`, which breaks for a registry with a port.
