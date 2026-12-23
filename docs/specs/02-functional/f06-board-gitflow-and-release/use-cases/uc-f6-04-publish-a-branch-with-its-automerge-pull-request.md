🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-04 Publish a branch with its automerge pull request

# 📝 UC-F6-04 Publish a branch with its automerge pull request

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A developer publishes the branch checked out in their clone: the engine refuses a long-lived or non-GitFlow branch, pushes the branch, and opens its pull request with the automerge label to the right base, or labels the one already open. On plain Git, only the push is done, and the missing pull request is reported.

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The committed work reaches the development branch through a pull request that the host merges once CI passes, with no one merging by hand.

## ⚡ Trigger

The developer types `hscaffold board publish --title "<title>" --body-file <file>` (Proposed name; SimpleERP's `publish.py`), from the branch's checkout. The ticket commands call the same code at their finish ([UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).

## ⏰ Frequency

Once per branch of work, and again after each new commit pushed to it.

## 🛫 Preconditions

- The work is committed on a `feature/`, `bugfix/` or `hotfix/` branch ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
- For a pull request, `git.host` is GitHub, GitLab or Bitbucket, a remote is set, and the credentials are available.

## 🛬 Postconditions

- **Succeeded:** the branch is on the remote and one pull request of it is open with the automerge label, to the development branch (to the main branch for a hotfix). The command prints its address.
- **Failed:** nothing is pushed when the branch is refused. When the push worked but the pull request did not, the branch stays pushed and the message says so.

## 👣 Main flow

1. The developer types `hscaffold board publish` with a title and a body.
2. The engine reads the current branch of the checkout.
3. It refuses the long-lived branches and any branch outside the GitFlow prefixes ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)), before it pushes anything.
4. It pushes the branch to the remote and sets its upstream.
5. The Git host adapter finds the open pull request of the branch.
6. With none, the adapter ensures the automerge label exists and opens the pull request, from the branch, to the base GitFlow gives: the development branch, or the main branch for a hotfix.
7. The adapter labels the pull request with the automerge label.
8. The command prints the branch, its base and the address of the pull request.
9. The host merges the pull request once every check of CI has passed, each check judged by its latest run only, and deletes the branch unless it moved since ([UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)).

## 🛤️ Alternative flows

- **A1. A pull request is already open.** The engine labels it if it lacks the label, opens no second one, and prints its address.
- **A2. Plain Git** (`git.host: plain`). Step 4 is done, steps 5 to 7 are not: the command says the host has no pull request, that a person merges the branch into the development branch, and what the person types to do it ([REQ-T03-05](../../../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)). With no remote, nothing is pushed and the command says so. The exit code is zero.
- **A3. Each host merges its own way.** GitHub: a workflow of the project merges once checks pass, where the repository has no native auto-merge. GitLab: merge when the pipeline succeeds. Bitbucket: the adapter's own mechanism ([REQ-T03-02](../../../03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [REQ-T03-03](../../../03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [REQ-T03-04](../../../03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)). The rendered pipeline files are managed files ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
- **A4. A pull request that changes the CI files.** Where the host does not let its automation token merge it, the pull request is left to a person with a label and a comment saying why (as SimpleERP's `needs-person`).
- **A5. A draft pull request** of an agent team is never merged by the automation, only by a person ([UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md)).
- **A6. A person's own approval is required** (a reviewer role named for the repository). The pull request waits for it, and the automerge label does not override the host's required approvals ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).

## 🚨 Error flows

- **3a. The branch is the main branch, the development branch or the shared tickets branch.** Exit non-zero, nothing pushed, the reason printed.
- **3b. The branch name is outside the GitFlow prefixes.** Same.
- **4a. The push fails** (no rights, the remote refuses, no network). The command prints the Git message and exits non-zero. No pull request is touched.
- **5a. The credential is missing or refused.** The branch is pushed, and the message says the pull request could not be opened and how to set the credential.
- **6a. The host refuses the pull request** (no difference with the base, a protected-branch rule). The branch stays pushed and the message quotes the host's reason.
- **7a. The label cannot be applied.** The message says the pull request exists but will not merge by itself.
- **9a. A check fails.** The pull request stays open for the person, and the board shows it In review with its failed checks ([UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md)).

## 📏 Business rules

[BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [BR-F5-05](../../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md).

## 🗃️ Entities

[E-F6-02](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) (the branch's verdict after its merge).

## 🎛️ Commands and configuration

- `hscaffold board publish --title <title> --body-file <file>` (Proposed name).
- `git.host`: `github`, `gitlab`, `bitbucket` or `plain` (Proposed).
- `git.main-branch`, `git.development-branch`: `main` and `develop` by default (Proposed).
- `git.automerge-label`: `automerge` by default (Proposed).

## 📁 Files written

None in the project. The remote gets the branch, the host gets the pull request and the label.

## 🪛 Adapters involved

The Git host adapter ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)): push, find a pull request, create a label, open a pull request, label it. Plain Git implements only the push.

## 🤖 AI involvement

An agent may run it for a branch it was asked to publish, without asking again, as the project's rules say. An agent never merges, never pushes to a long-lived branch and never sets the bypass ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

None: the command prints three lines.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Developer types hscaffold board publish"] --> B["Read the current branch"]
    B --> C{"Long-lived, shared or outside GitFlow?"}
    C -->|"Yes"| E1["Error: refuse before any push, exit non-zero"]
    C -->|"No"| D["Push and set upstream"]
    D -->|"Push fails"| E2["Error: print the Git message, exit non-zero"]
    D --> F{"git.host is plain?"}
    F -->|"Yes"| P["Report: no pull request, say how to merge, exit zero"]
    F -->|"No"| G["Find the open pull request of the branch"]
    G -->|"Credential missing"| E3["Error: branch pushed, say how to set it"]
    G --> H{"Open one exists?"}
    H -->|"Yes"| I["Label it if it lacks the label"]
    H -->|"No"| J["Ensure the label, open the pull request to the right base"]
    J -->|"Host refuses"| E4["Error: branch stays pushed, quote the reason"]
    J --> I
    I -->|"Label cannot be applied"| E5["Error: pull request will not merge by itself"]
    I --> K["Print branch, base and address"]
    K --> L["Host merges when checks pass"]
    L -->|"A check fails"| E6["Pull request stays open for the person"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor D as Developer
    participant H as hscaffold
    participant E as Engine
    participant G as Git host adapter
    participant R as Remote host
    D->>H: board publish with title and body
    H->>E: current branch
    E->>E: refuse long-lived or non-GitFlow branch
    E->>G: push branch
    G->>R: push
    R-->>G: pushed
    E->>G: find open pull request
    G->>R: list pull requests of the branch
    R-->>G: none
    E->>G: open pull request with automerge label
    G->>R: create pull request and label
    R-->>G: address
    G-->>E: address
    E-->>H: branch, base and address
    H-->>D: three lines
    R->>R: merge when every check passes
```

## ☑️ Acceptance criteria

1. Given a stand-in host for each of GitHub, GitLab and Bitbucket, when a `feature/` branch is published, then it is pushed and one pull request is open with the automerge setting, to the development branch.
2. Given a `hotfix/` branch, then its pull request goes to the main branch.
3. Given the command is run twice, then one pull request exists.
4. Given the current branch is the main branch, the development branch or `feature/tickets`, then the exit code is non-zero and nothing was pushed.
5. Given a branch named `wip/x`, then it is refused before any push.
6. Given `git.host: plain`, then the branch is pushed, the output says there is no pull request and how to merge, and the exit code is zero.
7. Given the push fails, then no pull request call is made.
8. Given the credential is missing after the push, then the message says the branch is pushed and how to set the credential, and prints no secret.
9. Given a draft pull request, then the host's automation does not merge it.
10. Given the same stand-in on Windows, macOS and Linux, then the calls made are identical.

## 🎚️ Non-functional notes

- The command is safe to run again after a failure: each step checks what exists ([REQ-T03-01](../../../03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).
- Least-privilege tokens per host are documented ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
- Path and line-ending handling follows Git on each system.

## 📝 Related use cases

[UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md), [UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md).

## ❓ Open questions

[Q10 Hooks on Windows](../../../07-questions/q10-hooks-on-windows.md): the generated hooks that refuse a direct push may behave differently on Windows.

---

⬅️ [UC-F6-03 Show the board in the terminal](uc-f6-03-show-the-board-in-the-terminal.md) · ⬆️ [Up](README.md) · ➡️ [UC-F6-05 Give each branch its verdict and prune](uc-f6-05-give-each-branch-its-verdict-and-prune.md)
