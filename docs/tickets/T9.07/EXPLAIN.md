# 🎫 T9.07: One release pipeline for every channel

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- One `v*` tag, or a run started by hand, builds every install channel with one version: the frozen binaries of three systems, the wheel and source package, the Homebrew formula, the winget and Scoop manifests and the checksums.
- The release's own archives are installed with the install scripts on Linux, macOS and Windows, and must report the expected version before anything is published.
- Only a release tag `v<x.y.z>` equal to the project version publishes, in the order PyPI, GitHub release, Homebrew tap, winget, Scoop. A run by hand is a dry run by default.
- A second run on the same tag skips what is already there, so it completes a half-published release.
- A summary lists every channel with its install command and state, and names each failed job and step.

## 🏗️ How it works

1. **Trigger:** a `v*` tag, or a manual run with the `dry-run` input (`true` by default), starts the pipeline. Runs on one ref queue and are never cut, in [`.github/workflows/release.yml:7-23`](../../../.github/workflows/release.yml#L7-L23).
2. **Plan:** the `plan` job runs the planning script, which gives the version, the tag and the `publish` answer to every later job, in [`.github/workflows/release.yml:27-45`](../../../.github/workflows/release.yml#L27-L45). The script reads `[project].version` ([`packaging/release/plan.py:126`](../../../packaging/release/plan.py#L126)), refuses a release tag that names another version ([`packaging/release/plan.py:77-95`](../../../packaging/release/plan.py#L77-L95)) and publishes only for a release tag outside a dry run ([`packaging/release/plan.py:97-103`](../../../packaging/release/plan.py#L97-L103)).
3. **Build:** the four packaging workflows are called as they are, and the PyPI one is told never to publish, in [`.github/workflows/release.yml:48-71`](../../../.github/workflows/release.yml#L48-L71).
4. **Checksums:** the checksum workflow sums and attests the archives, the wheel and the source package of this run, in [`.github/workflows/release.yml:74-81`](../../../.github/workflows/release.yml#L74-L81).
5. **Verify:** on each of three systems, the files are laid out like a GitHub release and checked for completeness ([`.github/workflows/release.yml:104-112`](../../../.github/workflows/release.yml#L104-L112), [`packaging/release/assets.py:52`](../../../packaging/release/assets.py#L52)), served on `127.0.0.1` ([`.github/workflows/release.yml:113-125`](../../../.github/workflows/release.yml#L113-L125)), installed with [`packaging/install/install.sh`](../../../packaging/install/install.sh) or [`packaging/install/install.ps1`](../../../packaging/install/install.ps1) ([`.github/workflows/release.yml:126-140`](../../../.github/workflows/release.yml#L126-L140)) and asked for its version ([`.github/workflows/release.yml:141-154`](../../../.github/workflows/release.yml#L141-L154)).
6. **Manifests:** the formula and the winget and Scoop manifests of the release are written from its `SHA256SUMS` and the release's download address, in [`.github/workflows/release.yml:157-201`](../../../.github/workflows/release.yml#L157-L201).
7. **Publish to PyPI:** the job waits for every verification, asks the index whether the version exists and uploads only when it does not, in [`.github/workflows/release.yml:204-246`](../../../.github/workflows/release.yml#L204-L246).
8. **Publish the GitHub release:** the job creates the release if there is none, then uploads only the assets it lacks ([`.github/workflows/release.yml:249-294`](../../../.github/workflows/release.yml#L249-L294)). The list of what is missing comes from [`packaging/release/assets.py:79`](../../../packaging/release/assets.py#L79).
9. **Publish the manifests:** the tap, winget and Scoop jobs run one after the other ([`.github/workflows/release.yml:297-375`](../../../.github/workflows/release.yml#L297-L375)), each calling the push script. It reports `not-configured` when the destination or token is unset ([`packaging/release/push.sh:22-27`](../../../packaging/release/push.sh#L22-L27)) and commits only when a file changed ([`packaging/release/push.sh:49-62`](../../../packaging/release/push.sh#L49-L62)).
10. **Summary:** the job runs whatever happened, reads the run's jobs and steps through the GitHub API ([`.github/workflows/release.yml:378-421`](../../../.github/workflows/release.yml#L378-L421)) and writes the channel table and the failures ([`packaging/release/summary.py:229`](../../../packaging/release/summary.py#L229)).

```mermaid
flowchart LR
  plan --> builds[binaries, pypi, homebrew, winget-scoop]
  builds --> checksums
  checksums --> verify
  checksums --> manifests
  verify --> gate{publish?}
  manifests --> gate
  gate -->|yes| pypi[PyPI] --> gh[GitHub release] --> tap --> winget --> scoop
  scoop --> summary
  gate -->|no| summary
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [19-25](../../../.github/workflows/README.md#L19), [39](../../../.github/workflows/README.md#L39), [47](../../../.github/workflows/README.md#L47), [49](../../../.github/workflows/README.md#L49), [52-53](../../../.github/workflows/README.md#L52), [69-73](../../../.github/workflows/README.md#L69), [107](../../../.github/workflows/README.md#L107), [131-148](../../../.github/workflows/README.md#L131), [184-195](../../../.github/workflows/README.md#L184), [308-309](../../../.github/workflows/README.md#L308), [330](../../../.github/workflows/README.md#L330), [365](../../../.github/workflows/README.md#L365), [392-393](../../../.github/workflows/README.md#L392), [470-508](../../../.github/workflows/README.md#L470), [531-537](../../../.github/workflows/README.md#L531), [550](../../../.github/workflows/README.md#L550), [564-567](../../../.github/workflows/README.md#L564), [585-587](../../../.github/workflows/README.md#L585), [616](../../../.github/workflows/README.md#L616), [621-624](../../../.github/workflows/README.md#L621) | +113 | −34 |
| [`.github/workflows/package-binaries.yml`](../../../.github/workflows/package-binaries.yml) | Modified | [17](../../../.github/workflows/package-binaries.yml#L17) | +1 | −0 |
| [`.github/workflows/package-homebrew.yml`](../../../.github/workflows/package-homebrew.yml) | Modified | [16](../../../.github/workflows/package-homebrew.yml#L16) | +1 | −0 |
| [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml) | Modified | [15-19](../../../.github/workflows/package-pypi.yml#L15), [27-31](../../../.github/workflows/package-pypi.yml#L27), [61](../../../.github/workflows/package-pypi.yml#L61) | +11 | −1 |
| [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) | Added | [1-421](../../../.github/workflows/release.yml#L1) | +421 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [66-67](../../../packaging/README.md#L66), [297-325](../../../packaging/README.md#L297), [385-391](../../../packaging/README.md#L385), [433-445](../../../packaging/README.md#L433), [455-456](../../../packaging/README.md#L455) | +53 | −2 |
| [`packaging/release/assets.py`](../../../packaging/release/assets.py) | Added | [1-208](../../../packaging/release/assets.py#L1) | +208 | −0 |
| [`packaging/release/plan.py`](../../../packaging/release/plan.py) | Added | [1-206](../../../packaging/release/plan.py#L1) | +206 | −0 |
| [`packaging/release/push.sh`](../../../packaging/release/push.sh) | Added | [1-70](../../../packaging/release/push.sh#L1) | +70 | −0 |
| [`packaging/release/summary.py`](../../../packaging/release/summary.py) | Added | [1-301](../../../packaging/release/summary.py#L1) | +301 | −0 |
| [`tests/ci/workflows/test_package_workflows.py`](../../../tests/ci/workflows/test_package_workflows.py) | Modified | [183](../../../tests/ci/workflows/test_package_workflows.py#L183) | +1 | −1 |
| [`tests/packaging/freeze/workflow/test_package_binaries.py`](../../../tests/packaging/freeze/workflow/test_package_binaries.py) | Modified | [59-60](../../../tests/packaging/freeze/workflow/test_package_binaries.py#L59), [76-78](../../../tests/packaging/freeze/workflow/test_package_binaries.py#L76) | +5 | −2 |
| [`tests/packaging/homebrew/workflow/test_package_homebrew.py`](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py) | Modified | [58-59](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py#L58), [75-77](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py#L75) | +5 | −2 |
| [`tests/packaging/pypi/test_workflow.py`](../../../tests/packaging/pypi/test_workflow.py) | Modified | [69](../../../tests/packaging/pypi/test_workflow.py#L69), [82-91](../../../tests/packaging/pypi/test_workflow.py#L82), [200-202](../../../tests/packaging/pypi/test_workflow.py#L200) | +14 | −2 |
| [`tests/packaging/release/test_assets.py`](../../../tests/packaging/release/test_assets.py) | Added | [1-181](../../../tests/packaging/release/test_assets.py#L1) | +181 | −0 |
| [`tests/packaging/release/test_plan.py`](../../../tests/packaging/release/test_plan.py) | Added | [1-217](../../../tests/packaging/release/test_plan.py#L1) | +217 | −0 |
| [`tests/packaging/release/test_push.py`](../../../tests/packaging/release/test_push.py) | Added | [1-209](../../../tests/packaging/release/test_push.py#L1) | +209 | −0 |
| [`tests/packaging/release/test_summary.py`](../../../tests/packaging/release/test_summary.py) | Added | [1-380](../../../tests/packaging/release/test_summary.py#L1) | +380 | −0 |
| [`tests/packaging/release/workflow/test_build.py`](../../../tests/packaging/release/workflow/test_build.py) | Added | [1-155](../../../tests/packaging/release/workflow/test_build.py#L1) | +155 | −0 |
| [`tests/packaging/release/workflow/test_publish.py`](../../../tests/packaging/release/workflow/test_publish.py) | Added | [1-324](../../../tests/packaging/release/workflow/test_publish.py#L1) | +324 | −0 |
| [`tests/packaging/release/workflow/test_summary.py`](../../../tests/packaging/release/workflow/test_summary.py) | Added | [1-113](../../../tests/packaging/release/workflow/test_summary.py#L1) | +113 | −0 |
| [`tests/packaging/release/workflow/test_trigger.py`](../../../tests/packaging/release/workflow/test_trigger.py) | Added | [1-118](../../../tests/packaging/release/workflow/test_trigger.py#L1) | +118 | −0 |
| [`tests/packaging/release/workflow/test_verify.py`](../../../tests/packaging/release/workflow/test_verify.py) | Added | [1-128](../../../tests/packaging/release/workflow/test_verify.py#L1) | +128 | −0 |
| **23 files** | | | **+3235** | **−44** |
<!-- /changes -->

- [`.github/workflows/README.md`](../../../.github/workflows/README.md): describes the pipeline, its jobs in order ([`.github/workflows/README.md:470-510`](../../../.github/workflows/README.md#L470-L510)), the variables and secrets to set ([`.github/workflows/README.md:531-537`](../../../.github/workflows/README.md#L531-L537)) and replaces the older status notes ([`.github/workflows/README.md:19-23`](../../../.github/workflows/README.md#L19-L23)).
- [`.github/workflows/package-binaries.yml`](../../../.github/workflows/package-binaries.yml) and [`.github/workflows/package-homebrew.yml`](../../../.github/workflows/package-homebrew.yml): each gains only a bare `workflow_call` trigger ([`.github/workflows/package-binaries.yml:17`](../../../.github/workflows/package-binaries.yml#L17), [`.github/workflows/package-homebrew.yml:16`](../../../.github/workflows/package-homebrew.yml#L16)).
- [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml): a `version` input on both triggers ([`.github/workflows/package-pypi.yml:15-19`](../../../.github/workflows/package-pypi.yml#L15-L19), [`.github/workflows/package-pypi.yml:27-31`](../../../.github/workflows/package-pypi.yml#L27-L31)) takes precedence over the tag name when the wheel is checked ([`.github/workflows/package-pypi.yml:61`](../../../.github/workflows/package-pypi.yml#L61)), so a test tag can still be built.
- [`.github/workflows/release.yml`](../../../.github/workflows/release.yml): the new pipeline, described above.
- [`packaging/README.md`](../../../packaging/README.md): a section on the release scripts and their order ([`packaging/README.md:297-325`](../../../packaging/README.md#L297-L325)) and their inputs and exit codes ([`packaging/README.md:433-445`](../../../packaging/README.md#L433-L445)).
- [`packaging/release/assets.py`](../../../packaging/release/assets.py): names the files one version must hold ([`packaging/release/assets.py:110-129`](../../../packaging/release/assets.py#L110-L129)), and either checks a folder or lists what is still to attach ([`packaging/release/assets.py:179-204`](../../../packaging/release/assets.py#L179-L204)).
- [`packaging/release/plan.py`](../../../packaging/release/plan.py): the publish decision ([`packaging/release/plan.py:158-202`](../../../packaging/release/plan.py#L158-L202)).
- [`packaging/release/push.sh`](../../../packaging/release/push.sh): the one idempotent push of a channel. The token travels in an HTTP header, never in a URL ([`packaging/release/push.sh:38-39`](../../../packaging/release/push.sh#L38-L39)), and the work folder is removed on exit ([`packaging/release/push.sh:33-34`](../../../packaging/release/push.sh#L33-L34)).
- [`packaging/release/summary.py`](../../../packaging/release/summary.py): the install command of each channel ([`packaging/release/summary.py:143`](../../../packaging/release/summary.py#L143)), its state ([`packaging/release/summary.py:185`](../../../packaging/release/summary.py#L185)) and the failed jobs ([`packaging/release/summary.py:210`](../../../packaging/release/summary.py#L210)).
- [`tests/ci/workflows/test_package_workflows.py`](../../../tests/ci/workflows/test_package_workflows.py), [`tests/packaging/freeze/workflow/test_package_binaries.py`](../../../tests/packaging/freeze/workflow/test_package_binaries.py), [`tests/packaging/homebrew/workflow/test_package_homebrew.py`](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py) and [`tests/packaging/pypi/test_workflow.py`](../../../tests/packaging/pypi/test_workflow.py): expect the new trigger and the `version` input.
- [`tests/packaging/release/test_plan.py`](../../../tests/packaging/release/test_plan.py), [`tests/packaging/release/test_assets.py`](../../../tests/packaging/release/test_assets.py), [`tests/packaging/release/test_summary.py`](../../../tests/packaging/release/test_summary.py) and [`tests/packaging/release/test_push.py`](../../../tests/packaging/release/test_push.py): run each script as a child process, the push against a local bare repository.
- [`tests/packaging/release/workflow/test_trigger.py`](../../../tests/packaging/release/workflow/test_trigger.py), [`tests/packaging/release/workflow/test_build.py`](../../../tests/packaging/release/workflow/test_build.py), [`tests/packaging/release/workflow/test_verify.py`](../../../tests/packaging/release/workflow/test_verify.py), [`tests/packaging/release/workflow/test_publish.py`](../../../tests/packaging/release/workflow/test_publish.py) and [`tests/packaging/release/workflow/test_summary.py`](../../../tests/packaging/release/workflow/test_summary.py): read the YAML and fix its jobs, order, permissions and credentials.

## 🧪 How to test it

The scripts and the workflow's structure, from the repository root:

```bash
uv run pytest tests/packaging/release -n 2
uv run pytest tests/packaging/pypi -n 2
uv run pytest tests/ci/workflows -n 2
```

Once the workflow is on the remote, rehearse a release without publishing, then check the list of artefacts, that no `publish-*` job ran, and the summary. This run has not been made.

```bash
gh workflow run release.yml -f dry-run=true
```

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): all nine checks passed.
- [Merge onto develop](tests-evidences/onto-develop.txt): the code checks ran on the ticket's changes merged onto `origin/develop` a3a057f68.
- [pytest](tests-evidences/pytest.txt): 35543 passed, 58 skipped.
- [pytest harness and CI](tests-evidences/pytest-harness.txt): 4111 passed.
- [mypy](tests-evidences/mypy.txt): no issues.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): passed.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): passed.

## 🧐 Assumptions accepted

- [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) is open, so there is no platform signing step, only the checksums and the provenance of T9.06: it follows Q4 and REQ-T10-06.
- REQ-T10-07, T10 and the publishing order are Proposed and followed as written (TKT-8).
- The documentation site of criterion 5 is left to T9.10, whose roadmap row owns it.
- The smallest changes that make the packaging workflows callable are part of this ticket: a bare `workflow_call` on [`.github/workflows/package-binaries.yml`](../../../.github/workflows/package-binaries.yml) and [`.github/workflows/package-homebrew.yml`](../../../.github/workflows/package-homebrew.yml), and a `version` input on [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml). Triggers and behaviour otherwise stay the same, and [`packaging/pypi/metadata.py`](../../../packaging/pypi/metadata.py) already accepts a version without a leading `v`.
- The tap, winget and Scoop destinations are not invented: each is published only when its repository variable and token secret are set, and is otherwise reported as `not-configured`. It is the most conservative option.
- A release tag is `v<x.y.z>` equal to `[project].version`. Any other `v*` tag, and a manual run by default, is a dry run: it matches UC-F6-06 and criterion 4.
- PyPI is published by the `publish-pypi` job of [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) after verification, not by [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml), which keeps the order of criterion 2. The maintainer must point PyPI's trusted publisher at [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) with the `pypi` environment.
- The install scripts are not attached to the release but served from the repository at the tag: [`packaging/checksums/sums.py`](../../../packaging/checksums/sums.py) refuses other kinds of file and NFR-SEC-09 wants no artefact without a checksum.
- The verification is split: the release archives with the install scripts on three systems, the wheel by the install matrix of the PyPI workflow, Homebrew and winget or Scoop by their own workflows, with the published formula and manifests written from the release's `SHA256SUMS`.
- There is no third-party notices file (NFR-LIC-04 is Proposed and not asked for).
- The relayed request to claim and plan other tickets was not acted on (TKT-19).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`.github/workflows/release.yml:113-125`](../../../.github/workflows/release.yml#L113-L125), [`tests/packaging/release/workflow/test_verify.py`](../../../tests/packaging/release/workflow/test_verify.py) | The Serve step starts the local server on Windows with a Git Bash `nohup ... &`, while [`.github/workflows/package-winget-scoop.yml`](../../../.github/workflows/package-winget-scoop.yml) uses `Start-Process` in pwsh. Nothing proves the bash form keeps the server alive into the next step on a Windows runner. Use `Start-Process` on Windows, or confirm it in the first dry run on a test tag, and update the Serve assertions (K13, tests K05). |
| [`packaging/release/push.sh:38-40`](../../../packaging/release/push.sh#L38-L40) | GitHub does not mask the base64 credential built from the token. Nothing prints it today, but register it with `::add-mask::` before the first git call, and add a test in [`tests/packaging/release/test_push.py`](../../../tests/packaging/release/test_push.py) that the output never holds it (K11, tests K04). |
| [`docs/tickets/T9.07/PROGRESS.md`](PROGRESS.md) | The proof is structural: YAML tests and child-process tests of the scripts. The dry run on a test tag that REQ-T10-07 names can only run once [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) is on the remote. Make it the first thing after the merge: push a tag such as `v0.0.0-rc1` and check the artefact list, that no `publish-*` job ran, and the summary (K13). |
| [`packaging/release/plan.py:125-126`](../../../packaging/release/plan.py#L125-L126), [`tests/packaging/release/test_plan.py`](../../../tests/packaging/release/test_plan.py) | The static method `project_version` shares its name with the instance attribute that shadows it. Rename the method to `read_project_version`, or rename the attribute (K08, tests K01). |
| [`packaging/release/summary.py:169-172`](../../../packaging/release/summary.py#L169-L172), [`tests/packaging/release/test_summary.py`](../../../tests/packaging/release/test_summary.py) | The winget command is shown whenever `HSCAFFOLD_WINGET_REPOSITORY` is set, but the push script never opens the pull request to microsoft/winget-pkgs, so the command does not work until that repository accepts the manifest. Say so in the row (K10, tests K03). |
| [`.github/workflows/release.yml`](../../../.github/workflows/release.yml), [`docs/harness/rules/tkt-26.md`](../../harness/rules/tkt-26.md) | The dormant TKT-26 `/release` skill expects a workflow of this name started on `develop` with `-f version`, but this one takes only `dry-run`. The maintainer should settle the clash before TKT-26 is woken. |
