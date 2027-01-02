🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-06 Release a version

# 📝 UC-F6-06 Release a version

**Status:** ✅ specified

**Built:** ⬜ not yet: `release.first-version`, `release.groups`, `release.notes-dir`.

## 📑 Summary

A person starts a release on the development branch. The host's release workflow runs every suite, writes the changelog, the release notes and the test reports on a release branch, and automerge merges it into the main branch, tags it, publishes it and brings it back to the development branch, with no commit or merge by hand.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U05 Product owner](../../../01-users/personas/u05-product-owner.md).

## 🎯 Goal

The main branch is brought up to date with a tagged, documented, tested release, and the person typed one command.

## ⚡ Trigger

The person types `hscaffold release [<version>]`, or the `release` skill of the AI coding tool starts it after the person asked. Starting a release is always the person's decision ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## ⏰ Frequency

Per release: once per sprint or per milestone, as the team decides.

## 🛫 Preconditions

- The release workflow of the host is installed (a managed file of the Git host adapter) and the development branch is pushed.
- The release credential exists on the host (a token able to open pull requests that start CI, and to merge into the main branch), as the adapter's documentation says ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)). Without it, the command stops at once and says so.
- The person holds the role that may release ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).

## 🛬 Postconditions

- **Succeeded:** `CHANGELOG.md` has a new section; `docs/releases/v<version>/` holds the release notes, the test report and the raw reports; the main branch has the merge; the tag `v<version>` exists; the host's release is published with the notes; the development branch has the release back; `release/<version>` is deleted ([E-F6-03](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)).
- **Failed:** a failing suite creates no tag and no merge, and the release branch is not written. A failure after the merge is finished by running the command again.

## 👣 Main flow

1. The person types `hscaffold release 1.2.0`, or no version.
2. The engine checks that the release credential exists on the host and that the development branch is pushed.
3. It says what will be released: the last tag, the version (when none is given, the first reached release of the roadmap if releases are defined ([BR-F6-10](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)), otherwise the next minor after the last `v*` tag, `0.1.0` first), the number of pull requests merged since, and the artefacts it will build ([UC-F6-11](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)).
4. It asks the person to confirm. With `--yes`, it does not ask, for a person's own scripted use only.
5. The Git host adapter starts the release workflow on the development branch with the version.
6. The workflow runs every suite of CI on that commit, with every package and front end selected, and keeps each suite's reports.
7. When every suite has passed, the workflow writes on `release/<version>` the changelog section (one line per pull request merged since the last release, grouped by kind), the release notes (the tickets delivered, with the features, use cases and rules they deliver, the test summary and the changes), the test report (one row per suite with passed, failed, skipped and time, and the verdict) and the raw reports ([BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).
8. It opens the pull request of the release branch to the main branch, with the automerge label.
9. The host's automerge merges it into the main branch with a merge commit once every check passed, tags `v<version>`, and publishes the release with the notes.
10. It opens the way back to the development branch, merges it the same way, and deletes the release branch.
11. The command follows the run, then reports each job as passed or failed, and prints the address of the published release, the changelog section and the test report's verdict ([FL-F6-02](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md)).

## 🛤️ Alternative flows

- **A1. `--dry-run`.** Steps 2 and 3 are printed, nothing is started.
- **A2. No host** (`git.host: plain`). The command cannot start a workflow. It writes the changelog, the release notes and a test report from a local run of the suites to `release/<version>`, says that the pull request, the merge, the tag and the publication are not done, and prints the Git commands a person types ([REQ-T03-05](../../../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)). Nothing is merged or tagged by the tool.
- **A3. Each host.** GitHub starts a workflow dispatch, GitLab a pipeline with the version as a variable, Bitbucket a custom pipeline ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)). The merge, tag and publication are the host's own steps.
- **A4. A hotfix.** A `hotfix/` branch goes to the main branch the same way, and back to the development branch (the same workflow, started on the hotfix branch).
- **A5. The person gives a version below the last tag or an existing tag.** The command refuses it at step 3.
- **A6. A release is already running.** The command says so and does not start a second one.

## 🚨 Error flows

- **2a. The release credential is missing.** The command stops, says the credential is the person's to create, and points to the adapter's documentation.
- **2b. The development branch is not pushed or is behind its remote.** The command stops and says what to do.
- **4a. The person declines.** Nothing is started, exit code zero.
- **5a. The host refuses to start the workflow** (no rights, no workflow file). The message names the managed file and `hscaffold upgrade`.
- **6a. A suite fails.** The workflow stops before writing anything: no tag, no release branch, no merge. The failing job and its log address are printed ([BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).
- **7a. CI left no report.** Nothing is written: no release reaches the main branch without its test reports.
- **9a. The merge is refused** (a required reviewer, a conflict). The pull request is left to a person with a label and a comment, and the tool does not retry by merging.
- **10a. The way back conflicts.** The pull request is left open for a person.
- **11a. Following the run is interrupted** (network). The release continues on the host. `hscaffold release --follow <version>` follows it again (Proposed).

## 📏 Business rules

[BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [BR-F9-03](../../../02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).

## 🗃️ Entities

[E-F6-03](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md), [E-F6-02](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [E-F9-04 Approval](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md).

## 🎛️ Commands and configuration

- `hscaffold release [<version>] [--dry-run] [--yes] [--follow <version>]` (the options after `--dry-run` Proposed).
- `release.first-version`: `0.1.0` by default.
- `release.notes-dir`: `docs/releases` by default.
- `release.groups`: the kinds that group the changelog lines.
- `git.host`, `git.main-branch`, `git.development-branch`.

## 📁 Files written

- On the release branch: `CHANGELOG.md`, `docs/releases/v<version>/RELEASE_NOTES.md`, `docs/releases/v<version>/TEST_REPORT.md` and `docs/releases/v<version>/tests/` (the paths are those of the project the engine was extracted from, the folder is configurable).
- The release workflow of each host, rendered from the adapter's templates as a managed file ([UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)), installed by `init` and `upgrade`, not by `release`.
- Nothing in the user's scope.

## 🪛 Adapters involved

The Git host adapter: start a workflow, follow a run, read pull requests, and the host's own merge, tag and release steps ([T3](../../../03-technical/t03-git-host-adapters/README.md)). The language packs give the suites and the format of their reports ([T2](../../../03-technical/t02-language-packs/README.md)). The project-management adapter closes the delivered items and milestones ([UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).

## 🤖 AI involvement

An agent may explain what a release would contain and, when the person asks, run this command, which then asks the person to confirm. An agent never commits, merges, tags or pushes for a release, never sets a bypass, and never creates the release credential. When a step fails, it reports the failing job with its log and stops.

## 🖥️ Terminal screens

None: the command prints the confirmation prompt and one line per job. Its progress uses the terminal kit's progress bar ([T9](../../../03-technical/t09-terminal-experience/README.md)).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person types hscaffold release"] --> B["Check credential and pushed development branch"]
    B -->|"Credential missing"| E1["Error: stop, say it is the person's to create"]
    B -->|"Branch not pushed or behind"| E2["Error: stop, say what to do"]
    B --> C["Say what will be released"]
    C -->|"Version below last tag or tag exists"| E3["Error: refuse the version"]
    C --> D{"Host is plain?"}
    D -->|"Yes"| P["Write changelog, notes and report locally, list what was not done"]
    D -->|"No"| F{"Person confirms?"}
    F -->|"No"| Z["Nothing started, exit zero"]
    F -->|"Yes"| G["Start the release workflow on the development branch"]
    G -->|"Host refuses"| E4["Error: name the managed file and upgrade"]
    G -->|"Already running"| E5["Error: say so, start no second"]
    G --> H["Run every suite"]
    H -->|"A suite fails"| E6["Error: no tag, no branch, no merge, print the job"]
    H --> I{"Every report present?"}
    I -->|"No"| E7["Error: write nothing"]
    I -->|"Yes"| J["Write changelog, notes and reports on the release branch"]
    J --> K["Open the pull request to the main branch with automerge"]
    K --> L["Merge, tag and publish"]
    L -->|"Merge refused"| E8["Left to a person"]
    L --> M["Merge back to the development branch and delete the release branch"]
    M -->|"Conflict on the way back"| E9["Pull request left open for a person"]
    M --> N["Report each job and the release address"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant G as Git host adapter
    participant R as Host workflow
    P->>H: release 1.2.0
    H->>E: prepare
    E->>G: check credential and branches
    G-->>E: ok
    E-->>P: what will be released, confirm
    P-->>E: yes
    E->>G: start release workflow with version
    G->>R: dispatch
    R->>R: run every suite
    R->>R: write changelog, notes, reports on release branch
    R->>R: pull request, merge, tag, publish
    R->>R: way back to the development branch
    loop until the run ends
        E->>G: read the run
        G-->>E: jobs and state
    end
    E-->>H: jobs, release address, verdict
    H-->>P: report
```

## ☑️ Acceptance criteria

1. Given a sample repository with merged pull requests since the last tag, when the release completes on a stand-in host, then the changelog groups them, and the notes and a test report file exist.
2. Given a failing suite, then no tag exists, no release branch was written and nothing was merged.
3. Given the release credential is missing, then the command stops before starting anything and the message says it is the person's to create.
4. Given the person declines the confirmation, then nothing is started and the exit code is zero.
5. Given each host's rendered workflow, then it passes its syntax check.
6. Given `git.host: plain`, then the files are written locally, the output lists the pull request, the merge, the tag and the publication as not done, and nothing is merged or tagged.
7. Given no version, then the next minor after the last `v*` tag is used, and `0.1.0` when there is none.
8. Given a version at or below an existing tag, then the command refuses it.
9. Given CI left no report, then nothing is written.
10. Given the release succeeded, then the development branch holds the changelog and the notes, and the release branch is deleted.
11. Given the same sample on Windows, macOS and Linux, then the files written are identical but for line endings set by Git.

## 🎚️ Non-functional notes

- The command can run again after a failure: each step checks what exists, and the workflow does its steps in an order that a re-run can finish.
- The credential is read from the host's secrets by the workflow, never from the person's keyring, and is never printed ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- The command keeps no state of its own: the host's run is the source of truth.

## 📝 Related use cases

[UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md).

## ❓ Open questions

None.

---

⬅️ [UC-F6-05 Give each branch its verdict and prune](uc-f6-05-give-each-branch-its-verdict-and-prune.md) · ⬆️ [Up](README.md) · ➡️ [UC-F6-07 Report a customer issue](uc-f6-07-report-a-customer-issue.md)
