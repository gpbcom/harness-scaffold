🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F6-02 Release a version

# 🔀 FL-F6-02 Release a version

**Status:** ✅ specified

## 📑 Summary

A release from the person's command to the main branch, the tag, the publication and the way back to the development branch: confirmation, every suite, files written on the release branch, the automerge pull request, the merge, the tag, the host release, and the way back. A failing suite stops it before any tag.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U05 Product owner](../../../01-users/personas/u05-product-owner.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person types hscaffold release"] --> B["Check credential, branches and version"]
    B -->|"Credential missing or version refused"| E1["Stop before starting"]
    B --> C["Person confirms"]
    C -->|"Declines"| Z["Nothing started"]
    C --> D["Host starts the release workflow on the development branch"]
    D --> E["Run every suite"]
    E -->|"A suite fails"| E2["No tag, no branch, no merge, report the job"]
    E -->|"A report is missing"| E3["Write nothing"]
    E --> F["Write changelog, notes and test reports on release branch"]
    F --> G["Open pull request to the main branch with automerge"]
    G --> H["Checks on the pull request"]
    H -->|"A check fails"| E4["Left to a person"]
    H --> I["Merge into the main branch"]
    I --> J["Tag the version and publish the host release"]
    J --> K["Open and merge the way back to the development branch"]
    K -->|"Conflict"| E5["Left to a person"]
    K --> L["Delete the release branch"]
    L --> M["Report each job and the release address"]
    P["Plain Git"] -.-> Q["Files written locally, steps not done are listed"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant G as Git host adapter
    participant W as Host workflow
    participant M as Automerge
    P->>H: release 1.2.0
    H->>G: check credential and branches
    H-->>P: confirm
    P-->>H: yes
    H->>G: start the workflow
    G->>W: dispatch
    W->>W: run every suite
    W->>W: write files on release branch
    W->>M: pull request with automerge label
    M->>M: merge into the main branch when checks pass
    M->>M: tag and publish
    M->>M: merge the way back and delete the release branch
    H->>G: follow the run
    G-->>H: jobs and result
    H-->>P: report
```

## 👣 Steps

1. **Prepare.** The engine checks the release credential, the pushed development branch and the version, and says what will be released ([UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)).
2. **Confirm.** The person says yes. No agent confirms for them ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
3. **Test.** The host's workflow runs every suite on the development branch's commit. Every CI run keeps its test reports, failed runs included.
4. **Write.** Only when all pass, the changelog, the release notes, the test report and the raw reports are written on `release/<version>` ([BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).
5. **Pull request.** It opens to the main branch with the automerge label, started through the release credential so that its checks run ([UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
6. **Merge.** The host merges it into the main branch with a merge commit once every check passed. Only `release/` and `hotfix/` branches go to the main branch ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
7. **Tag and publish.** The tag `v<version>` is created, and the host's release is published with the notes.
8. **Way back.** A pull request of the same branch to the development branch is opened and merged the same way, then the release branch is deleted ([UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)).
9. **Close the board.** The delivered tickets are Done already ([FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)), and the milestone of a finished phase is closed ([UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).
10. **Report.** The command prints each job and the address of the release ([E-F6-03](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)).

## 🚨 Errors

- **A suite fails.** The flow ends before anything is written, tagged or merged. The failing job's log address is printed. Running the release again, once fixed, is the recovery.
- **No report from CI.** Nothing is written.
- **A step after the merge fails** (publication, the way back). The main branch is merged and the tag exists or not: running the command again finishes the missing steps, since each checks what exists.
- **The release credential is missing or expired.** The flow stops at once, or, if it expires mid-run, leaves the pull request to a person with a comment.
- **A required approval is missing.** The pull request waits for the person who holds the role ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
- **Plain Git.** There is no workflow: the flow stops after the files are written locally, lists the pull request, merge, tag and publication as not done, and prints the Git commands a person types.
- **The host's merge refuses a change to its CI files.** The pull request is left to a person.

## ❓ Open questions

None.

---

⬅️ [FL-F6-01 A ticket from Backlog to Done](fl-f6-01-a-ticket-from-backlog-to-done.md) · ⬆️ [Up](README.md) · ➡️ [FL-F6-03 From a reached step to a published release](fl-f6-03-from-a-reached-step-to-a-published-release.md)
