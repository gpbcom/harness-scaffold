🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F6-03 From a reached step to a published release

# 🔀 FL-F6-03 From a reached step to a published release

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A release defined in the roadmap, from its definition to its publication: the definition checked, the tickets of its
step merged one by one, the release reached and shown to the person, the person's start, every suite, the version
written, the artefacts built and checksummed, the release note written, the merge, the tag, the host's release with its
files, the publication to each index or registry, and the way back. A failure before the tag leaves nothing behind, and
one after it is finished by running the command again.

## 👤 Personas

- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)
- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Release defined in releases.md, artefacts in harness.yaml"] --> B["Definition checked"]
    B -->|"Refused"| E1["No release defined until fixed"]
    B --> C["Tickets of the step merged one by one"]
    C --> D{"Every ticket of the step merged?"}
    D -->|"No"| C
    D -->|"Yes"| F["Release reached: report, board view, list, notification"]
    F --> G["Person types hscaffold release version and confirms"]
    G -->|"Declines"| Z["Nothing started"]
    G --> H["Every suite runs on the development branch"]
    H -->|"A suite fails"| E2["No tag, no branch, no merge"]
    H --> I["Version written into each manifest"]
    I --> J["Every artefact built and checksummed"]
    J -->|"A build fails"| E3["No tag, no branch, no merge"]
    J --> K["Changelog, release note, reports and artefact list on the release branch"]
    K --> L["Pull request, merge into the main branch, tag"]
    L --> M["Host release with the note and the files"]
    M --> N["Each artefact published to its index or registry"]
    N -->|"A publication fails"| E4["Incomplete: the command run again finishes it"]
    N --> O["Way back to the development branch, release branch deleted"]
    O --> P["Definition released, addresses reported"]
    Q["Plain Git"] -.-> R["Artefacts built locally, note written, publication listed as not done"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor O as Product owner
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant L as Language packs
    participant G as Git host adapter
    participant W as Host workflow
    O->>H: spec check
    H->>E: check releases.md against the roadmap
    E-->>O: no problem
    E->>E: a merge completes the step
    E-->>P: 1.0.0 reached
    P->>H: release 1.0.0
    H-->>P: what will be released, confirm
    P-->>H: yes
    H->>G: start the release workflow
    G->>W: dispatch
    W->>W: every suite
    W->>L: version and build of each package
    W->>W: images, binaries, archives, checksums
    W->>W: changelog, note, reports, artefact list
    W->>W: pull request, merge, tag
    W->>G: host release with the files
    W->>W: publish to the indexes and registries
    W->>W: way back
    H->>G: follow the run
    G-->>H: jobs and addresses
    H-->>P: report
```

## 👣 Steps

1. **Define.** The product owner writes the release in the roadmap and the platform engineer declares its artefacts;
   the check passes ([UC-F6-10](../use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md)).
2. **Work the step.** The tickets of the step are planned, run and merged, each through its own flow
   ([FL-F6-01](fl-f6-01-a-ticket-from-backlog-to-done.md)).
3. **Reached.** When the last of them is merged, the engine shows the release reached and starts nothing
   ([BR-F6-10](../business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md),
   [UC-F6-11](../use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)).
4. **Start.** The person starts the release and confirms what it holds
   ([UC-F6-11](../use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md), [UC-F6-06](../use-cases/uc-f6-06-release-a-version.md)).
5. **Test.** The host's workflow runs every suite ([FL-F6-02](fl-f6-02-release-a-version.md), step 3).
6. **Build.** The version is written into each manifest, and every artefact is built from that tree and checksummed
   ([REQ-T02-07](../../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md),
   [BR-F6-11](../business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
7. **Write.** The changelog, the release note, the test reports and the list of artefacts are written on the release
   branch ([BR-F6-03](../business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).
8. **Merge and tag.** As [FL-F6-02](fl-f6-02-release-a-version.md), steps 5 to 7.
9. **Publish.** The host's release gets the note and the files; each artefact with a target is published there.
10. **Way back and report.** As [FL-F6-02](fl-f6-02-release-a-version.md), steps 8 to 10; the definition is
    `released` ([E-F6-05](../data/e-f6-05-release-definition.md)).

## 🚨 Errors

- **The definition is refused.** No release is defined until it is fixed; the tickets run as usual.
- **A suite or a build fails.** The flow ends before anything is written, tagged or merged; the definition is `failed`,
  and running the release again, once fixed, is the recovery.
- **A secret of an artefact is missing.** The flow stops before it starts, naming the `credential-key`.
- **A publication fails after the tag.** The tag and the host's release stay; the command run again publishes only the
  artefacts missing, and refuses to overwrite one published with another checksum.
- **The step is reopened after the release.** The release stays released; a later release takes the new work.
- **Plain Git.** The flow stops after the local build and the note, and lists the merge, the tag and every publication
  as not done.

## ❓ Open questions

None.

---

⬅️ [FL-F6-02 Release a version](fl-f6-02-release-a-version.md) · ⬆️ [Up](README.md)
