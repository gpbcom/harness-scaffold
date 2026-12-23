## 🔍 Review of T4.07: confirming the fixes (round 1, continued)

**Verdict:** 🟢 Approved. The one blocking finding is fixed and the fix adds no new blocking defect.

### What changed since the last review
- The parent README of the Git host adapters, `src/hscaffold/extension/adapter/git/README.md`, now describes the pipeline files as the code builds them. There are three edits: the Status note, the `pipeline_files` row of the operations table and the capabilities sentence.
- The rest of the diff since tree `85672239` comes from `develop` (T5.22, the telemetry bugfix and harness fixes). None of it is this ticket's own fix, so I did not review it here.

### Previous blocking finding
| Finding | Evidence | Result |
| --- | --- | --- |
| The git adapter README said `pipeline_files` returns a degradation, and that GitHub and GitLab lack `pipeline` | README lines 20-23, 113 and 125-126, checked against the code. `PIPELINE_PATH` is `.github/workflows/ci.yml` in `github/github.py`, `.gitlab-ci.yml` in `gitlab/gitlab.py` and `bitbucket-pipelines.yml` in `bitbucket/bitbucket.py`. `CAPABILITIES` in the same three files match the README. The templates are in `conf/templates/adapter/git/<host>/pipeline/ci.yml` and the renderer is `module/setup/generation/pipeline/render.py` | ✅ Resolved |

### What to look at first
- `src/hscaffold/extension/adapter/git/README.md`, lines 18-23 and 113-126. This is documentation only and touches no identity, permission or data isolation path.

### Assumptions accepted
- None were reported in this round.

### Follow-ups
- Add the output of `readmes.py check` to `tests-evidences/` as proof that the README gate passes.