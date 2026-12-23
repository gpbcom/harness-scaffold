# 🎫 T9.07: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

I found nothing that blocks the merge, and six follow-ups (listed below). All nine checks in `verdict.json` pass, run on the ticket's changes merged onto `origin/develop` a3a057f68. That includes the pytest harness check that stopped an earlier run of this ticket.

## 🆕 What changed

- A single `v*` tag, or a run started by hand, starts one pipeline. A run started by hand is a dry run unless told otherwise. The pipeline builds the binaries on three systems, the wheel and the source package, the Homebrew formula, the winget and Scoop manifests, and `SHA256SUMS`, all with one version.
- `plan.py` decides whether the run publishes. Only a tag `v<x.y.z>` that equals `[project].version`, outside a dry run, publishes. Any other ref builds and verifies everything and publishes nothing.
- The `verify` job installs the release's own archives on Linux, macOS and Windows with `install.sh` or `install.ps1`, from a local server laid out like a GitHub release, then checks the output of `hscaffold --version`. No publishing job can start before it passes.
- The channels publish in a fixed chain: PyPI, the GitHub release, the tap, winget, then Scoop. Each step skips what is already there, so a run on the same tag again completes a half-published release:
  - PyPI asks the index whether the version exists.
  - The GitHub release gets only the assets it lacks.
  - `push.sh` commits only when a file changed.
- A summary job always runs. It lists each channel with its URL or install command and its state, and names each failed job, with its system, and the step that failed.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A version tag builds the binaries on three systems, the wheel and sdist, the formula, the manifests, the install scripts and `SHA256SUMS`, all with one version | `tests/packaging/release/workflow/test_build.py` (`test_each_call_holds_exactly_its_keys_and_values`, `test_each_manifests_step_is_exact`), `test_assets.py`, `tests-evidences/pytest.txt` | ✅ Pass |
| 2. Each channel's artefact is installed on each system and `hscaffold --version` runs, before any publishing | `workflow/test_verify.py` (`test_each_system_installs_with_its_own_installer`, `test_the_version_step_holds_its_parts`), `workflow/test_publish.py::test_each_publishing_job_waits_for_the_one_before_it` | ✅ Pass (structural; see the follow-up on the Windows server) |
| 3. A failed build or verification stops the run, publishes nothing, and names the step and the system | `workflow/test_publish.py::test_the_needs_chain_fixes_the_publishing_order`, `test_summary.py::test_a_failed_job_names_itself_and_its_failed_step`, `test_the_failed_jobs_of_the_run_are_listed` | ✅ Pass |
| 4. A tag that is not a release tag, or a dry run, publishes nothing | `test_plan.py` (`test_a_ref_that_is_not_a_release_tag_publishes_nothing`, `test_a_dispatched_dry_run_on_a_release_tag_publishes_nothing`), `workflow/test_publish.py::test_a_publishing_job_runs_only_when_the_plan_says_to_publish` | ✅ Pass |
| 5. A real release tag publishes in one fixed order, PyPI and the release first | `workflow/test_publish.py::test_the_publishing_jobs_come_in_order`, `test_the_needs_chain_fixes_the_publishing_order` | ✅ Pass |
| 6. A second run on the same tag publishes nothing twice and completes a half-published release | `test_push.py::test_a_second_run_with_the_same_files_adds_no_commit`, `test_assets.py::test_only_the_files_not_yet_attached_are_listed_in_order`, `workflow/test_publish.py::test_the_package_is_uploaded_only_when_the_version_is_missing`, `test_the_release_is_created_or_completed` | ✅ Pass |
| 7. Credentials come from the Git host's secret store and no log prints one | `workflow/test_publish.py` (`test_the_three_push_tokens_are_the_only_secrets`, `test_no_secret_is_written_into_a_command`, `test_nothing_hands_on_or_echoes_a_credential`), `workflow/test_trigger.py::test_no_call_inherits_every_secret`, `test_summary.py::test_a_token_of_the_environment_never_appears_in_the_output` | ✅ Pass |
| 8. The summary lists each channel and the URL or command that installs it | `test_summary.py::test_each_channel_is_installed_by_its_pinned_string`, `workflow/test_summary.py::test_the_summary_step_names_each_channel_from_the_run` | ✅ Pass |

## 🔦 Look at first

- **Permissions and credentials:**
  - Only `publish-release` gets `contents: write`.
  - Only three jobs get `id-token: write`: the `pypi` call (needed because the called workflow declares it), `checksums` and `publish-pypi`.
  - The tap, winget and Scoop tokens are secrets passed only through `env` to `push.sh`. `push.sh` sends the token in an extra header, never in a URL.
  - Every `run:` block reads its values from `env`, never from `${{ }}`, so there is no script injection.
  - Files: `.github/workflows/release.yml`, `packaging/release/push.sh`.
- **Publishing gate:** every `publish-*` job has `if: needs.plan.outputs.publish == 'true'` and needs the job before it, and `publish-pypi` needs `verify`, `manifests`, `homebrew` and `winget-scoop`. `plan.py` refuses a release tag whose version differs from `pyproject.toml`. Files: `.github/workflows/release.yml`, `packaging/release/plan.py`.
- **Changes to the called workflows:** `package-binaries.yml` and `package-homebrew.yml` gain only a bare `workflow_call`. `package-pypi.yml` gains a `version` input, which feeds `HSCAFFOLD_RELEASE_TAG`; `metadata.py` already strips a leading `v`. The `scope` jobs still pick macOS for push and dispatch events. Files: `.github/workflows/package-{binaries,homebrew,pypi}.yml`.
- **Settings the maintainer must make before a real release:**
  - PyPI's trusted publisher must name `release.yml` with the environment `pypi`.
  - The three `HSCAFFOLD_*_REPOSITORY` variables and the three `HSCAFFOLD_*_TOKEN` secrets must be set, or those channels stay `not-configured`.

## 🧐 Assumptions accepted

- No platform signing while Q4 is open: accepted, it follows Q4 and REQ-T10-06.
- The Proposed items are followed as written: accepted under TKT-8.
- The documentation site is left to T9.10: accepted, its roadmap row owns it.
- The smallest changes that make the packaging workflows callable are part of this ticket: accepted, nothing else in those workflows changes.
- No destination address is invented, and an unset one reports `not-configured`: accepted, it is the most conservative option.
- A release tag is `v<x.y.z>` equal to the project version, and anything else is a dry run: accepted, it matches UC-F6-06.
- PyPI is published from `release.yml` after verification: accepted, it keeps criterion 2's ordering.
- The install scripts are served from the repository at the tag, not attached to the release: accepted, NFR-SEC-09 wants a checksum for every release artefact.
- The verification is split across the channel workflows: accepted.
- No third-party notices file: accepted, NFR-LIC-04 is Proposed and not asked for.
- The relayed request was not acted on: accepted (TKT-19).

## 🔜 Follow-ups

- On Windows, the `verify` job starts its local server with a bash `nohup &`, unlike the `Start-Process` that `package-winget-scoop.yml` uses. Confirm it stays up into the next step, or switch to `Start-Process`.
- `push.sh` should register the base64 credential with `::add-mask::` before its first git call.
- The first dry run on a test tag after the merge is the one proof of REQ-T10-07 not yet done. Check the list of artefacts, that no `publish-*` job ran, and the summary.
- Rename the `project_version` static method of `plan.py`, which shares its name with an instance attribute.
- The winget install command in the summary only works once microsoft/winget-pkgs has the manifest. Say so in that row.
- The maintainer should settle the `release.yml` name clash with the dormant TKT-26 `/release` skill.
