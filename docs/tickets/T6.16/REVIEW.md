## T6.16 review: approved

**Verdict:** 🟢 Approved, with no blocking findings and four follow-ups. Mode: full review (round 1).

The relayed request ("Resume") was addressed to the coordinator. I acted on it in no way.

### What changed

- A new optional key, `git.rebase-after-merge`, strictly a boolean and false by default. While it is false it is left out of a dump, so an existing `harness.yaml` is written back exactly as before (D47, NFR-MAINT-10).
- When the key is on, `PipelineRender` adds a `rebase` job to the host's existing CI file, after the release job's `needs` list is computed, so the release never waits for the rebase. There is no new workflow file.
- **GitHub:** the job runs on a push to the development branch, in one concurrency group, using `gh pr update-branch --rebase`. It skips pull requests with `behind_by == 0`, comments on CONFLICTING ones or on a refused update, and never runs `git` or `--force`. The token is `REBASE_TOKEN`, falling back to `GITHUB_TOKEN`.
- **GitLab:** a Python standard-library job in `.post`, with `needs: []` and only on a push to the development branch. It calls the GitLab API rebase (`PUT /merge_requests/:iid/rebase`), skips merge requests with `diverged_commits_count == 0`, and posts a note on a conflict or a refusal. The token is the `REBASE_TOKEN` CI/CD variable.
- A host with no `rebase.yml` (Bitbucket) or no pipeline (plain Git) logs a WARNING and adds no job. `PipelineRender.rebase_lack()` returns a `Degradation` for it.

### Acceptance criteria

| # | Criterion | Evidence | Result |
| --- | --- | --- | --- |
| 1 | The key is on: two open pull requests are rebased in one run | `run/test_github.py::test_two_open_pull_requests_that_are_behind_are_rebased_in_one_run`, `run/test_gitlab.py::test_two_merge_requests_behind_are_rebased_in_one_run`, `test_render.py::test_the_pipeline_has_exactly_one_rebase_job_with_no_matrix` | ✅ |
| 2 | A pull request that is up to date is skipped | `test_a_pull_request_that_is_up_to_date_is_skipped`, `test_an_up_to_date_merge_request_is_skipped` | ✅ |
| 3 | A conflict is reported and nothing is forced | `test_a_conflicting_pull_request_gets_a_comment_and_is_not_rebased`, `test_a_conflict_is_reported_on_the_merge_request_without_a_rebase`, `test_the_script_holds_no_git_command_and_forces_nothing`, `test_syntax.py::test_the_rebase_job_never_forces` | ✅ |
| 4 | The job passes the host's schema and holds no secret | `test_syntax.py::test_the_pipeline_with_the_rebase_job_passes_the_schema_of_its_host`, `test_the_pipeline_holds_no_secret`, and the two token tests | ✅ |
| 5 | The key is off or absent: today's files are unchanged and there is no rebase job | `test_render.py::test_a_key_off_or_absent_renders_the_same_pipeline_with_no_rebase_job` | ✅ |
| 6 | A host that cannot rebase reports the lack | `test_lack.py` (Bitbucket and plain Git) | ✅ (the lack shows only as a log line; see the follow-ups) |
| 7 | The manifest lists the file with its hash, and a hand edit is flagged as drift | `test_manifest.py`, all three tests | ✅ |
| 8 | The existing tests pass unchanged | `tests-evidences/pytest.txt`: 35313 passed and 58 skipped, run against `origin/develop` (`onto-develop.txt`); `verdict.json` passed | ✅ |

### What to look at first

- `src/hscaffold/module/setup/generation/pipeline/render.py`, `render()` around line 406: `release` is computed before `rebase` is appended. If those two lines are swapped, the release waits on a job that is skipped on `workflow_dispatch`, and the release itself is skipped.
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`:
  - **Permissions:** the job has `contents: write` and `pull-requests: write` at job level, and runs only on a push to the development branch. That is a trusted context: no code from a fork runs there.
  - **Script input:** it uses only numbers, SHAs and the mergeable state returned by the API. No branch name taken from a pull request reaches the shell.
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`:
  - **Token:** the token is read from the environment and never written in the file.
  - **Errors:** an HTTP error is caught as `OSError`, and only the list call can fail the job.
  - **Braces:** the dictionaries are built with `dict(...)`, so no `{{ }}` can reach `TemplateRenderer`.
- `src/hscaffold/model/core/config/git/config.py`: the validator refuses anything but a boolean or None. The serializer drops the key in both of its spellings while it is false.

### Assumptions accepted

- The stand-ins are stricter than the real hosts, which makes the tests stronger.
- UNKNOWN is treated as MERGEABLE. A real conflict then fails the update and is commented on, so nothing is forced.
- One failed pull request gives a warning and the run moves on. Only a failed list call fails the job.
- The key is documented as Proposed, following REQ-T03-06.
- Bitbucket and plain Git are named by their DISPLAY_NAME, or by their id when it is empty.
- `oauth2:` is checked only inside the rebase job, because release.yml already holds a variable reference with it.

### Follow-ups

1. Nothing calls `rebase_lack()`, so the person sees the lack only as a WARNING log line. The setup README and the adapter pages read as if setup reports it. Reword them, or show the Degradation on the setup done screen or in doctor in a later ticket.
2. The docstring of the new exception, and its row in the README's exception table, do not use the wording of the other exceptions in that file.
3. `serialize_without_absent_pipeline` now handles two keys. Rename it.
4. In `conf/README.md`, the GitLab "skips" wording reads two ways. Name `diverged_commits_count == 0`.