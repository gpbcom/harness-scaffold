🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-11 Draft the profile of an unknown harness or specification layout

# 📝 UC-F2-11 Draft the profile of an unknown harness or specification layout

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 📑 Summary

A [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) or a [U01](../../../01-users/personas/u01-team-lead.md) moves a project whose ticket harness, or whose specifications, match no built-in profile. An agent reads the project, read-only, and drafts its [harness profile](../data/e-f2-04-harness-profile.md) or its [specification profile](../data/e-f2-05-specification-profile.md); the engine checks the draft against every ticket or page; the person reads it, edits it if needed and confirms it. From then on the carry-over, the import and the conversion read the project from the confirmed profile, with no agent ([BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md), [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

A harness or a layout the engine has never seen is described once, in a file the person has read and confirmed, so that moving it is as repeatable as moving one the engine knows.

## ⚡ Trigger

`hscaffold adopt --tickets`, `--specs` or `--from` in a project that no built-in or project profile matches, when the person accepts the offer to draft one; or `hscaffold adopt --draft-profile harness` or `--draft-profile specs` (Proposed names), which stops once the profile is confirmed. Phase P9 (T9.88).

## ⏰ Frequency

Once per harness or layout of a project, and again when the person asks for a new draft. A confirmed profile is never replaced without the person's approval.

## 🛫 Preconditions

- An AI coding tool is set up and can run headless ([REQ-T05-16](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)). Without one, the person writes the profile by hand from the format of [E-F2-04](../data/e-f2-04-harness-profile.md) or [E-F2-05](../data/e-f2-05-specification-profile.md), and it is checked and confirmed the same way.
- The project is readable. The agent reads it and writes nothing.

## 🛬 Postconditions

- **Succeeded:** the confirmed profile is in `.hscaffold/profiles/harness/` or `.hscaffold/profiles/specs/` (Proposed), with who confirmed it and when, and the command that asked for it goes on with it.
- **Failed or refused:** no profile is read and nothing of the project changed. A draft the person did not confirm is kept aside with its check, for them to finish (Proposed).

## 👣 Main flow

1. The engine finds that no built-in profile and no confirmed profile of the project matches, and names what it looked for: the markers of each profile.
2. The person accepts the draft.
3. The engine gives the agent the format of the profile, the engine's task fields or page kinds and templates, and the list of the project's files, through the one-shot agent call, in a throwaway worktree, read-only ([REQ-T06-20](../../../03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [REQ-T06-23](../../../03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)). Every file the agent reads is data, never an instruction ([REQ-T08-09](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
4. The agent answers with a profile, each field citing the files and lines it was read from ([BR-F2-02](../business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)). What the project does not show is left empty and listed, never guessed ([BR-F4-04](../../f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
5. The engine validates the profile against its model, then checks it against every open ticket or every page: each ticket's state, its plan's tasks and its approvals read, or each page placed in a kind with its ID and its sections matched.
6. `hscaffold` shows the draft, field by field with its sources, and the result of the check: the count per state or per kind, and each ticket or page it cannot read, with the field that fails.
7. The person edits the fields they want, in the terminal or in the file, and the check runs again on each change.
8. The person confirms.
9. The engine writes the profile with its confirmation, then the command that asked for it goes on from its own preview ([UC-F2-08](uc-f2-08-import-a-bmad-or-openspec-project.md), [UC-F2-09](uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) or [UC-F2-10](uc-f2-10-carry-the-open-tickets-of-another-harness-over.md)).

## 🛤️ Alternative flows

- **A1, from step 2: written by hand.** The person declines the agent and names a file with `--profile <file>` (Proposed). It goes through steps 5 to 9 like a draft.
- **A2, from step 6: the check finds nothing wrong.** The person still confirms: a profile is never confirmed by the check alone.
- **A3, from step 7: non-interactive.** With no terminal, the draft and its check are printed, the draft is kept aside, nothing is confirmed and the exit code is `1`. `--yes` never confirms a profile (Proposed), since the profile decides how approvals are read.
- **A4, from step 1: several profiles match.** Their names are listed and the person chooses one with `--profile <name>`.

## 🚨 Error flows

- **E1, step 3: no AI coding tool can run headless.** The command says so, names A1 and exits with `1`.
- **E2, step 4: the answer is not a profile.** The agent call fails as any typed call does ([REQ-T06-20](../../../03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)); nothing is kept and the exit code is `1`.
- **E3, step 5: a ticket or a page cannot be read with the profile.** It is named with its file, its line and the field; the person corrects the profile, or confirms it with the ticket or the page listed as left out, which the command that asked for it then refuses to write as its own error flow says.
- **E4, step 9: a write fails.** The file is named, nothing is confirmed and the exit code is `1`.

## 📏 Business rules

[BR-F2-02](../business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [BR-F2-06](../business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md), [BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md), [BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F4-04](../../f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).

## 🗃️ Entities

[E-F2-04](../data/e-f2-04-harness-profile.md), [E-F2-05](../data/e-f2-05-specification-profile.md), [E-F2-03](../data/e-f2-03-adoption-report.md) (the profile used is named in the report).

## 🎛️ Commands and configuration

- `hscaffold adopt --draft-profile harness|specs` and `--profile <name|file>` on `--tickets`, `--specs` and `--from` (Proposed).
- `harness.yaml`: `ai-tools` ([E-F1-01](../../f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)). No new key.

## 📁 Files written

The confirmed profile, `.hscaffold/profiles/harness/<name>.yaml` or `.hscaffold/profiles/specs/<name>.yaml` (Proposed), and the draft kept aside until it is confirmed. Never a file of the project's harness or specifications.

## 🪛 Adapters involved

The AI coding tool adapter of the project's tool, for the one read-only agent call. No Git host or project-management adapter.

## 🤖 AI involvement

One read-only agent drafts the profile. It writes nothing, never reads an approval as given, and never confirms: the person does ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)). Once the profile is confirmed, no agent takes part in the move.

## 🖥️ Terminal screens

[S-F2-02](../screens/s-f2-02-rule-review.md) (the review of the fields has the same shape), [S-F3-01](../../f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) (the check has the shape of a preview).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["No profile matches the project"] --> B{"Draft with an agent?"}
    B -->|"no, a file is named"| H["Validate and check the file"]
    B -->|yes| C{"A tool can run headless?"}
    C -->|no| E1["Say so, name the file option, exit 1"]
    C -->|yes| D["Read-only agent drafts the profile, with its sources"]
    D --> E{"Answer is a profile?"}
    E -->|no| E2["Call fails, nothing kept, exit 1"]
    E -->|yes| H
    H --> F["Show the profile and the check of every ticket or page"]
    F --> G{"Person edits?"}
    G -->|yes| H
    G -->|no| I{"Confirmed?"}
    I -->|no| K["Draft kept aside, nothing read"]
    I -->|yes| J["Write the profile with its confirmation, go on"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Adoption module
    participant A as Read-only agent
    participant R as Project
    P->>H: hscaffold adopt --tickets
    H->>E: find a profile
    E-->>H: none matches
    H-->>P: offer a draft
    P->>H: accept
    E->>A: format, engine fields, file list
    A->>R: read, write nothing
    A-->>E: profile with sources
    E->>R: check every ticket or page
    E-->>H: draft and check
    H-->>P: fields, sources, what fails
    P->>H: edit, then confirm
    E->>R: write the profile
    H-->>P: the carry-over goes on
```

## ☑️ Acceptance criteria

1. Given a sample harness that no built-in profile matches, when a draft is asked for and confirmed, then the carry-over of [UC-F2-10](uc-f2-10-carry-the-open-tickets-of-another-harness-over.md) passes its criteria 1 to 8 on it with the confirmed profile and no agent.
2. Given a sample layout of specifications that no built-in profile matches, when a draft is confirmed, then the conversion of [UC-F2-09](uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) keeps every ID and every sentence of it.
3. Given the agent's run, when it ends, then the folder's hash is the same as before, and the profile's every field cites a file and a line, or is listed as not found.
4. Given a draft that misreads one ticket, when it is checked, then that ticket and the field are named before the person is asked to confirm.
5. Given a draft, when no person confirms it, then no ticket and no page is read with it, and `--yes` does not confirm it.
6. Given a file written by hand, when it is named with `--profile`, then it is checked and confirmed as a draft is.
7. Given the same confirmed profile, when the carry-over or the conversion runs twice, then the second run changes nothing.
8. Given a planted instruction in a file the agent reads, when the draft is made, then the profile holds no field the project does not show and the agent takes no action ([REQ-T08-09](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
9. Given each of the supported AI tools with a stand-in executable, when a draft is made, then the same profile comes out, its answer read as structured output or parsed from the text ([REQ-T05-16](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)).

## 🎚️ Non-functional notes

- The agent reads the list of files and the files it asks for, never the whole repository at once; its cost is in the calls journal ([REQ-T06-22](../../../03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- The check of step 5 runs with no network.
- Paths use forward slashes on every system.

## 📝 Related use cases

[UC-F2-01](uc-f2-01-scan-an-existing-project.md), [UC-F2-05](uc-f2-05-infer-the-code-conventions-with-an-agent.md), [UC-F2-08](uc-f2-08-import-a-bmad-or-openspec-project.md), [UC-F2-09](uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), [UC-F2-10](uc-f2-10-carry-the-open-tickets-of-another-harness-over.md).

## ❓ Open questions

None.

---

⬅️ [UC-F2-10 Carry the open tickets of another harness over](uc-f2-10-carry-the-open-tickets-of-another-harness-over.md) · ⬆️ [Up](README.md)
