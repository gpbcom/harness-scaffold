# 🎫 T6.16: Open pull requests rebased after a merge

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A new optional key, `git.rebase-after-merge`, strictly a boolean and false by default.
- With the key on, the generated GitHub or GitLab pipeline gets one `rebase` job that runs on a push to the development branch and asks the host to rebase every open pull request (or merge request) onto it.
- A pull request that is up to date is skipped. One that conflicts, or that the host refuses to rebase, is commented on and left as it is. Nothing is forced.
- Bitbucket and plain Git get no job: the render logs a warning and can describe the lack.
- With the key off or absent, the generated pipeline and a re-written configuration are as before.

## 🏗️ How it works

1. **Read the key:** `GitConfig` declares the field in [`src/hscaffold/model/core/config/git/config.py:73`](../../../src/hscaffold/model/core/config/git/config.py#L73), and accepts only a boolean or nothing in [`src/hscaffold/model/core/config/git/config.py:240`](../../../src/hscaffold/model/core/config/git/config.py#L240). Anything else raises the exception of [`src/hscaffold/model/core/config/git/exception/git_config_exceptions.py:31`](../../../src/hscaffold/model/core/config/git/exception/git_config_exceptions.py#L31).
2. **Write it back:** a false value is left out of a dump, in [`src/hscaffold/model/core/config/git/config.py:295`](../../../src/hscaffold/model/core/config/git/config.py#L295).
3. **Render the other jobs:** `render()` builds the pack jobs, the project jobs and then the release job, whose `needs` list only holds the jobs before it, in [`src/hscaffold/module/setup/generation/pipeline/render.py:406`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L406).
4. **Fill the rebase job:** `_rebase()` returns nothing when the key is off, warns and returns nothing when the host has no rebase part, and otherwise fills the part with the two branch names, in [`src/hscaffold/module/setup/generation/pipeline/render.py:344`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L344).
5. **Append it:** the job is added after the release job has been computed, so the release never waits for it, in [`src/hscaffold/module/setup/generation/pipeline/render.py:407`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L407).
6. **GitHub, start:** the job runs only on a push to the development branch, one run at a time for that branch, with write access to contents and pull requests, in [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:3`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L3).
7. **GitHub, list:** it lists up to 1000 open pull requests of the branch with their head commit and mergeable state, in [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:19`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L19).
8. **GitHub, handle each:** a conflicting one gets a comment, one with `behind_by` 0 is skipped, the others are rebased with `gh pr update-branch --rebase`, and a refusal gets the same comment, in [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:24-35`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L24-L35).
9. **GitLab, start:** the job sits in the `.post` stage with `needs: []`, runs only on a push to the development branch and clones nothing, in [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:1-9`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L1-L9).
10. **GitLab, list:** a Python standard library script collects the ids of all open merge requests of the branch, page by page, in [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:63-71`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L63-L71).
11. **GitLab, handle each:** it reads the state of each one, reports a conflict, skips one that has diverged by no commit and asks for the rebase of the others, in [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:46-60`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L46-L60). The note is posted by [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:35`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L35).
12. **Describe the lack:** `rebase_lack()` returns a `Degradation` named `rebase-after-merge` when the key is on and the host's pipeline cannot hold the job, in [`src/hscaffold/module/setup/generation/pipeline/render.py:422`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L422). No code of the engine calls it yet (see the follow-ups).

```mermaid
flowchart LR
    key{git.rebase-after-merge} -- off or absent --> same[pipeline as before]
    key -- on --> part{host has a rebase part?}
    part -- no --> warn[WARNING, no job]
    part -- yes --> job[rebase job in the CI file]
    job -- push to development branch --> each{each open pull request}
    each -- up to date --> skip[skipped]
    each -- conflict or refused --> note[comment]
    each -- behind --> rebase[host rebases it]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md) | Modified | [62-75](../../../docs/technical/adapters/github.md#L62) | +14 | −2 |
| [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md) | Modified | [77-87](../../../docs/technical/adapters/gitlab.md#L77), [removed after 90](../../../docs/technical/adapters/gitlab.md#L90) | +11 | −1 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [311-330](../../../src/hscaffold/conf/README.md#L311) | +20 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml) | Added | [1-35](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L1) | +35 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml) | Added | [1-78](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L1) | +78 | −0 |
| [`src/hscaffold/extension/adapter/git/bitbucket/README.md`](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md) | Modified | [233-236](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md#L233) | +4 | −2 |
| [`src/hscaffold/extension/adapter/git/github/README.md`](../../../src/hscaffold/extension/adapter/git/github/README.md) | Modified | [278-291](../../../src/hscaffold/extension/adapter/git/github/README.md#L278), [removed after 273](../../../src/hscaffold/extension/adapter/git/github/README.md#L273) | +14 | −1 |
| [`src/hscaffold/extension/adapter/git/gitlab/README.md`](../../../src/hscaffold/extension/adapter/git/gitlab/README.md) | Modified | [172](../../../src/hscaffold/extension/adapter/git/gitlab/README.md#L172), [176-189](../../../src/hscaffold/extension/adapter/git/gitlab/README.md#L176) | +15 | −1 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [203](../../../src/hscaffold/model/core/config/README.md#L203), [406-408](../../../src/hscaffold/model/core/config/README.md#L406), [610](../../../src/hscaffold/model/core/config/README.md#L610) | +5 | −1 |
| [`src/hscaffold/model/core/config/git/config.py`](../../../src/hscaffold/model/core/config/git/config.py) | Modified | [18](../../../src/hscaffold/model/core/config/git/config.py#L18), [42-43](../../../src/hscaffold/model/core/config/git/config.py#L42), [48-49](../../../src/hscaffold/model/core/config/git/config.py#L48), [73-78](../../../src/hscaffold/model/core/config/git/config.py#L73), [240-261](../../../src/hscaffold/model/core/config/git/config.py#L240), [283](../../../src/hscaffold/model/core/config/git/config.py#L283), [289-290](../../../src/hscaffold/model/core/config/git/config.py#L289), [295-297](../../../src/hscaffold/model/core/config/git/config.py#L295) | +39 | −2 |
| [`src/hscaffold/model/core/config/git/exception/__init__.py`](../../../src/hscaffold/model/core/config/git/exception/__init__.py) | Modified | [9](../../../src/hscaffold/model/core/config/git/exception/__init__.py#L9), [22](../../../src/hscaffold/model/core/config/git/exception/__init__.py#L22) | +2 | −0 |
| [`src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`](../../../src/hscaffold/model/core/config/git/exception/git_config_exceptions.py) | Modified | [31-34](../../../src/hscaffold/model/core/config/git/exception/git_config_exceptions.py#L31) | +4 | −0 |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) | Modified | [470](../../../src/hscaffold/module/setup/README.md#L470), [677-704](../../../src/hscaffold/module/setup/README.md#L677) | +29 | −0 |
| [`src/hscaffold/module/setup/generation/pipeline/render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py) | Modified | [20](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L20), [37-38](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L37), [56-57](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L56), [344-367](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L344), [406-409](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L406), [414](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L414), [421-445](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L421) | +59 | −1 |
| [`tests/extension/adapter/git/rebase/helpers.py`](../../../tests/extension/adapter/git/rebase/helpers.py) | Added | [1-41](../../../tests/extension/adapter/git/rebase/helpers.py#L1) | +41 | −0 |
| [`tests/extension/adapter/git/rebase/run/stand_in_gh.py`](../../../tests/extension/adapter/git/rebase/run/stand_in_gh.py) | Added | [1-80](../../../tests/extension/adapter/git/rebase/run/stand_in_gh.py#L1) | +80 | −0 |
| [`tests/extension/adapter/git/rebase/run/stand_in_gitlab.py`](../../../tests/extension/adapter/git/rebase/run/stand_in_gitlab.py) | Added | [1-96](../../../tests/extension/adapter/git/rebase/run/stand_in_gitlab.py#L1) | +96 | −0 |
| [`tests/extension/adapter/git/rebase/run/test_github.py`](../../../tests/extension/adapter/git/rebase/run/test_github.py) | Added | [1-117](../../../tests/extension/adapter/git/rebase/run/test_github.py#L1) | +117 | −0 |
| [`tests/extension/adapter/git/rebase/run/test_gitlab.py`](../../../tests/extension/adapter/git/rebase/run/test_gitlab.py) | Added | [1-156](../../../tests/extension/adapter/git/rebase/run/test_gitlab.py#L1) | +156 | −0 |
| [`tests/extension/adapter/git/rebase/test_lack.py`](../../../tests/extension/adapter/git/rebase/test_lack.py) | Added | [1-46](../../../tests/extension/adapter/git/rebase/test_lack.py#L1) | +46 | −0 |
| [`tests/extension/adapter/git/rebase/test_manifest.py`](../../../tests/extension/adapter/git/rebase/test_manifest.py) | Added | [1-53](../../../tests/extension/adapter/git/rebase/test_manifest.py#L1) | +53 | −0 |
| [`tests/extension/adapter/git/rebase/test_render.py`](../../../tests/extension/adapter/git/rebase/test_render.py) | Added | [1-95](../../../tests/extension/adapter/git/rebase/test_render.py#L1) | +95 | −0 |
| [`tests/extension/adapter/git/rebase/test_syntax.py`](../../../tests/extension/adapter/git/rebase/test_syntax.py) | Added | [1-60](../../../tests/extension/adapter/git/rebase/test_syntax.py#L1) | +60 | −0 |
| [`tests/model/core/config/git/test_config.py`](../../../tests/model/core/config/git/test_config.py) | Modified | [20](../../../tests/model/core/config/git/test_config.py#L20), [43](../../../tests/model/core/config/git/test_config.py#L43), [55-57](../../../tests/model/core/config/git/test_config.py#L55), [60](../../../tests/model/core/config/git/test_config.py#L60), [256-281](../../../tests/model/core/config/git/test_config.py#L256) | +32 | −1 |
| **24 files** | | | **+1105** | **−12** |
<!-- /changes -->

- [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml) and [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml): the two new job templates (steps 6 to 11).
- [`src/hscaffold/module/setup/generation/pipeline/render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py): two constants ([`src/hscaffold/module/setup/generation/pipeline/render.py:56-57`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L56-L57)), `_rebase()`, the append in `render()` and `rebase_lack()` ([`src/hscaffold/module/setup/generation/pipeline/render.py:421-445`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L421-L445)).
- [`src/hscaffold/model/core/config/git/config.py`](../../../src/hscaffold/model/core/config/git/config.py), [`src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`](../../../src/hscaffold/model/core/config/git/exception/git_config_exceptions.py) and [`src/hscaffold/model/core/config/git/exception/__init__.py`](../../../src/hscaffold/model/core/config/git/exception/__init__.py): the key, its validator, the dump and the new exception with its re-export.
- [`tests/model/core/config/git/test_config.py`](../../../tests/model/core/config/git/test_config.py): the defaults ([`tests/model/core/config/git/test_config.py:43`](../../../tests/model/core/config/git/test_config.py#L43)) and the cases of the new key ([`tests/model/core/config/git/test_config.py:256-281`](../../../tests/model/core/config/git/test_config.py#L256-L281)).
- [`tests/extension/adapter/git/rebase/helpers.py`](../../../tests/extension/adapter/git/rebase/helpers.py), [`tests/extension/adapter/git/rebase/test_render.py`](../../../tests/extension/adapter/git/rebase/test_render.py), [`tests/extension/adapter/git/rebase/test_syntax.py`](../../../tests/extension/adapter/git/rebase/test_syntax.py), [`tests/extension/adapter/git/rebase/test_manifest.py`](../../../tests/extension/adapter/git/rebase/test_manifest.py) and [`tests/extension/adapter/git/rebase/test_lack.py`](../../../tests/extension/adapter/git/rebase/test_lack.py): the rendered job, its schema, secrets, manifest hash, drift and the lack.
- [`tests/extension/adapter/git/rebase/run/test_github.py`](../../../tests/extension/adapter/git/rebase/run/test_github.py) with [`tests/extension/adapter/git/rebase/run/stand_in_gh.py`](../../../tests/extension/adapter/git/rebase/run/stand_in_gh.py), and [`tests/extension/adapter/git/rebase/run/test_gitlab.py`](../../../tests/extension/adapter/git/rebase/run/test_gitlab.py) with [`tests/extension/adapter/git/rebase/run/stand_in_gitlab.py`](../../../tests/extension/adapter/git/rebase/run/stand_in_gitlab.py): they run the rendered scripts in `bash` against a stand-in `gh` and a local stand-in GitLab server.
- [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md) and [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md): the rebase job of each adapter, and its removal from the list of what is missing.
- [`src/hscaffold/extension/adapter/git/github/README.md`](../../../src/hscaffold/extension/adapter/git/github/README.md), [`src/hscaffold/extension/adapter/git/gitlab/README.md`](../../../src/hscaffold/extension/adapter/git/gitlab/README.md) and [`src/hscaffold/extension/adapter/git/bitbucket/README.md`](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md): a section on the rebase for the first two, and the gap for Bitbucket.
- [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md), [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) and [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md): the key and its exception, the rendering and the two template parts.

## 🧪 How to test it

```bash
uv run pytest tests/extension/adapter/git/rebase tests/model/core/config/git -n 2
uv run pytest tests/convention -n 2
```

The first runs the render, the schema, the scripts against the stand-ins and the key. The second checks the conventions. The script tests are skipped where `bash` is missing. No test calls a real GitHub or GitLab.

## 🧾 Evidence

The code checks ran on the ticket's own changes merged onto `origin/develop` ([onto develop](tests-evidences/onto-develop.txt)); the [verdict](tests-evidences/verdict.json) is passed.

- [pytest](tests-evidences/pytest.txt): 35313 passed, 58 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 5432 source files.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): 14 files already formatted.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.

## 🧐 Assumptions accepted

- K02/K04: until K05 landed, the tests that set `git.rebase-after-merge` failed on an unknown key. They pass now (pytest evidence: 35313 passed).
- K02: the GitLab test accepts any way the script can read `REBASE_TOKEN` from the environment and requires that the job's variables do not set it. This guards against the secret being committed.
- K02: the Bitbucket reason names the adapter's `DISPLAY_NAME`. K06: plain Git falls back to its id, `plain`. Both are complete sentences and the specification fixes no wording.
- K02: with the key on, GitLab's `stages:` is the same as with it off. The job sits in the built-in `.post` stage with `needs: []`.
- K02: `oauth2:` is checked only inside the rebase job, because the release job already holds the variable reference `oauth2:${RELEASE_TOKEN}`, which is not a secret.
- K03: the stand-in `gh` is strict about the shape of each call, and "no git command" is checked only where git would run as a command. Both make the tests stricter, not weaker.
- K03: an `UNKNOWN` mergeable state is rebased like `MERGEABLE`. A real conflict then fails the update and gets a comment, so nothing is forced (BR-F6-01).
- K04: the stand-in follows [`tests/module/adoption/screen/link/stand_in_site.py`](../../../tests/module/adoption/screen/link/stand_in_site.py), because the file the brief named does not exist. It pages its results and returns `diverged_commits_count` only when the query asks for it, as GitLab does.
- K06: `rebase_lack` keeps the `Degradation` default `off=False`, and a host with several pipeline files lacks nothing only when every file has a rebase part. Both are conservative.
- K07/K08: a failed compare, a failed comment or note, or an error on one merge request is logged as a warning and the run moves on. Only a failed list call fails the job.
- K07/K08: a refused rebase and a conflict share one comment text, which names both causes. The job and step names are not in the specifications and are only labels.
- K09: the key is documented as Proposed, as REQ-T03-06 calls it. T5.15 is treated as merged, and the README matches the model.
- K09/K04/K02: the worktree path and the mypy fixes that were already in place come from earlier attempts in the same ticket copy. The diff holds only T6.16's files.
- K10/K12: the README text was written from the brief and the templates, and the templates in the diff match it.
- K11: [`docs/technical/README.md`](../../../docs/technical/README.md) is unchanged, because its index entries do not mention the rebase.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md), [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md), [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md), [`src/hscaffold/extension/adapter/git/bitbucket/README.md`](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md) | Nothing in the engine calls `PipelineRender.rebase_lack`. On Bitbucket or plain Git the person sees the lack only as a warning log line, while these pages read as if it is reported. The approved [plan](PLAN.md) left init, upgrade and doctor unchanged, so this is not blocking. Reword the pages to "returns the lack for a caller to show", or show the `Degradation` on the setup done screen or in doctor in a later ticket. |
| [`src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`](../../../src/hscaffold/model/core/config/git/exception/git_config_exceptions.py), [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | The other exceptions say "Raised when the `git.<key>` of harness.yaml is invalid.", the new one does not, and the README table has a third wording. Use one wording in both places. |
| [`src/hscaffold/model/core/config/git/config.py`](../../../src/hscaffold/model/core/config/git/config.py) | `serialize_without_absent_pipeline` now also drops `rebase-after-merge` when false. Give it a name that covers both keys, such as `serialize_without_defaults`, in a later ticket if the interface allows it. |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | In the GitLab row, "skips each one with no commit missing from the development branch" reads two ways. Say "skips each one that is not behind the development branch (`diverged_commits_count` 0)". |
