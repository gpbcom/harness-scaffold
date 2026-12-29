🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-11 Make a release when its step is reached

# 📝 UC-F6-11 Make a release when its step is reached

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

When the last ticket of a defined release's step is merged, the engine tells the person that the release is reached.
The person starts it with one command, and the release flow of [UC-F6-06](uc-f6-06-release-a-version.md) runs every
suite, writes the version into the manifests, builds every artefact the release names through the language packs and
the project's settings, writes the release note from its tickets and changes, then merges, tags, publishes and brings
it back, with no commit or merge by hand.

## 👤 Personas

- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🎯 Goal

A planned release is published as soon as its step is done and the person says so, with its packages, images,
binaries or archives and a release note that says what it holds.

## ⚡ Trigger

The engine sees that a release is reached: after a merge, when the board follows it
([UC-F6-02](uc-f6-02-move-a-card-as-its-ticket-progresses.md)), and at each progress report and
`hscaffold release --list`. The person then types `hscaffold release <version>`, or `hscaffold release` with no
version, which takes the first reached release. Starting it is always the person's decision
([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## ⏰ Frequency

Once per defined release: as often as the roadmap's steps end, a few times per year for most projects.

## 🛫 Preconditions

- The release is defined and its page passes its check ([UC-F6-10](uc-f6-10-define-the-releases-in-the-roadmap.md)).
- Every ticket of its step is merged on the development branch ([BR-F6-10](../business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)).
- The preconditions of [UC-F6-06](uc-f6-06-release-a-version.md): the release workflow installed, the release
  credential on the host, the development branch pushed, the person holding the role that may release.
- Each artefact that is published outside the host's release has its secret on the host, under its `credential-key`.

## 🛬 Postconditions

- **Succeeded:** the record of [UC-F6-06](uc-f6-06-release-a-version.md) exists ([E-F6-03](../data/e-f6-03-release.md)),
  with this definition as its `definition`; every artefact was built at the version, is attached to the host's release
  and published where it names; the release note lists the tickets, the changes and each artefact with its checksum;
  the definition is `released`.
- **Failed:** a failing suite or build leaves no tag, no release branch and no merge, and the definition is `failed`;
  a failure after the tag leaves the release incomplete, finished by running the command again.

## 👣 Main flow

1. The last ticket of P3 is merged. The board follows the merge, and the engine finds `1.0.0` reached
   ([E-F6-05](../data/e-f6-05-release-definition.md)).
2. The progress report, the board view and `hscaffold release --list` show `🚀 1.0.0 First public release reached`,
   and a notification is sent when the project has a notification sink
   ([REQ-T06-25](../../../03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)). Nothing
   starts.
3. The team lead types `hscaffold release 1.0.0`.
4. The engine checks the definition, the credential and the branches, and says what will be released: the version, the
   step and its tickets, the pull requests merged since the last tag, and each artefact with where it is published.
5. The person confirms.
6. The Git host adapter starts the release workflow on the development branch with the version
   ([UC-F6-06](uc-f6-06-release-a-version.md), steps 5 and 6): every suite runs.
7. Once every suite has passed, the workflow writes the version into the manifests of each pack that builds an artefact
   ([REQ-T02-07](../../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).
8. It builds every artefact the release names, from that tree, and records each file with its SHA-256 checksum
   ([BR-F6-11](../business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
9. It writes on `release/1.0.0` the changelog section, the release note, the test report, the raw reports and the list
   of artefacts: the note opens with the release's name and step, lists the tickets of the release with the features,
   use cases and rules they deliver, the changes, the test summary, then each artefact, its checksum and its address.
10. The pull request, the merge, the tag and the way back are those of [UC-F6-06](uc-f6-06-release-a-version.md),
    steps 8 to 10.
11. After the tag, the host's release is published with the note and every artefact attached, then each artefact with a
    `publish-to` is published to its index or registry, with the host's secret.
12. The command reports each job, the address of the release and of each published artefact, and the definition shows
    `released` ([FL-F6-03](../flows/fl-f6-03-from-a-reached-step-to-a-published-release.md)).

## 🛤️ Alternative flows

1. At step 3, `hscaffold release` with no version takes the first reached release, and says which.
2. At step 3, two releases are reached: the first is proposed; the second waits until the first is released or removed
   from the page (Proposed).
3. At step 4, the project declares no artefact, or the definition says `none`: steps 7, 8 and 11's publication are
   skipped, and the note says no artefact was built.
4. At step 6, `git.host: plain`: the suites run locally, the artefacts are built into `release.artefacts-dir`
   (Proposed, `dist/release/<version>/`), the note is written, and the merge, the tag and every publication are listed
   as not done, with the commands a person types ([UC-F6-06](uc-f6-06-release-a-version.md) A2).
5. At step 11, an artefact of the same version is already on its index with the same checksum: it counts as published.
6. `--dry-run` at step 3: steps 1 to 4 are printed, with the build and publish commands of each artefact, and nothing
   starts.

## 🚨 Error flows

1. At step 3, the release is not reached: the command says which tickets are left and starts nothing; the person may
   still release a version by hand through [UC-F6-06](uc-f6-06-release-a-version.md).
2. At step 4, an artefact's secret is missing on the host: the command stops before starting anything and names the
   `credential-key`, which is the person's to create.
3. At step 5, the person declines: nothing starts, exit code zero.
4. At step 6, a suite fails: as [UC-F6-06](uc-f6-06-release-a-version.md) 6a, nothing written, the definition `failed`.
5. At step 7, a pack cannot write the version: the job fails before any build, and names the manifest.
6. At step 8, a build fails, or a file is built at another version than the release: nothing is written, no pull
   request, no tag; the failing step and its log are printed, and the definition is `failed`.
7. At step 11, the host release or one publication fails after the tag: the release is reported incomplete with the
   artefacts not published; the command run again publishes only those.
8. At step 11, the same version is on the index with another checksum: that publication is refused and left to a
   person; nothing is overwritten.

## 📏 Business rules

- [📏 BR-F6-10](../business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)
- [📏 BR-F6-11](../business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)
- [📏 BR-F6-03](../business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)
- [📏 BR-F6-01](../business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [📏 BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)

## 🗃️ Entities

- [🗃️ E-F6-05](../data/e-f6-05-release-definition.md): read, its state moved.
- [🗃️ E-F6-03](../data/e-f6-03-release.md): created, with its definition and its artefacts.
- [🗃️ E-F6-01](../data/e-f6-01-board-item.md): the tickets of the step, read.
- [🗃️ E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md): the person's confirmation.

## 🎛️ Commands and configuration

- `hscaffold release [<version>] [--dry-run] [--yes] [--follow <version>]`, as [UC-F6-06](uc-f6-06-release-a-version.md),
  and `hscaffold release --list` (Proposed).
- `release.definitions-file`, `release.artefacts`, `release.artefacts-dir` (Proposed), and the keys of
  [UC-F6-06](uc-f6-06-release-a-version.md).

## 📁 Files written

- On the release branch: the manifests at the new version, `CHANGELOG.md`, `docs/releases/v<version>/RELEASE_NOTES.md`,
  `docs/releases/v<version>/TEST_REPORT.md`, `docs/releases/v<version>/tests/` and
  `docs/releases/v<version>/ARTEFACTS.md` (Proposed), the list of artefacts with their checksums.
- The artefacts themselves are never committed: they are attached to the host's release and published.
- The release workflow, with its build and publish steps, rendered from the adapters' and the packs' neutral steps as a
  managed file, installed by `init` and `upgrade`, never by `release`.

## 🪛 Adapters involved

The language packs: the version written into each manifest, the build and publish commands of each package
([REQ-T02-07](../../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).
The Git host adapter: the workflow, the pull requests, the tag, the host's release and its attached files
([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)). The
project-management adapter: the tickets of the step, already Done ([UC-F6-02](uc-f6-02-move-a-card-as-its-ticket-progresses.md)).

## 🤖 AI involvement

An agent may say that a release is reached, explain what it holds and, when the person asks, run the command, which
then asks the person to confirm. An agent never starts the release workflow, merges, tags, publishes an artefact, or
creates a secret.

## 🖥️ Terminal screens

None: the confirmation and one line per job and per artefact, with the terminal kit's progress bar
([T9](../../../03-technical/t09-terminal-experience/README.md)).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Last ticket of the step merged"] --> B["Engine finds the release reached"]
    B --> C["Report, board view and list show it; nothing starts"]
    C --> D["Person types hscaffold release version"]
    D -->|"Not reached"| E1["Error: tickets left, nothing started"]
    D -->|"Artefact secret missing"| E2["Error: name the credential key"]
    D --> F["Say what will be released, with its artefacts"]
    F --> G{"Person confirms?"}
    G -->|"No"| Z["Nothing started, exit zero"]
    G -->|"Yes"| H["Release workflow runs every suite"]
    H -->|"A suite fails"| E3["No tag, no branch, no merge"]
    H --> I["Write the version into the manifests"]
    I -->|"Cannot write it"| E4["Fail before any build"]
    I --> J["Build every artefact, record checksums"]
    J -->|"A build fails or wrong version"| E5["No tag, no branch, no merge"]
    J --> K["Write changelog, note, reports and artefact list on the release branch"]
    K --> L["Pull request, merge, tag, way back"]
    L --> M["Publish the host release with the artefacts attached"]
    M --> N["Publish each artefact to its index or registry"]
    N -->|"A publication fails"| E6["Incomplete: run again publishes what is missing"]
    N -->|"Same version, other checksum"| E7["Left to a person, never overwritten"]
    N --> O["Report the release and each artefact; definition released"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant L as Language packs
    participant G as Git host adapter
    participant R as Host workflow
    E->>E: last ticket of the step merged, release reached
    E-->>P: 1.0.0 reached
    P->>H: release 1.0.0
    H->>E: prepare
    E->>G: credential, secrets, branches, last tag
    E-->>P: what will be released, confirm
    P-->>E: yes
    E->>G: start the release workflow with the version
    G->>R: dispatch
    R->>R: run every suite
    R->>L: write the version, build each package
    L-->>R: files
    R->>R: build images, binaries, archives; checksums
    R->>R: write changelog, note, reports, artefact list
    R->>R: pull request, merge, tag, way back
    R->>G: host release with the note and the files
    R->>R: publish to each index or registry
    E->>G: follow the run
    G-->>E: jobs, release and artefact addresses
    H-->>P: report
```

## ☑️ Acceptance criteria

1. Given a sample roadmap whose release `1.0.0` is reached when `P2`, when the last ticket of P2 is merged on a stand-in
   host, then `hscaffold release --list` shows it reached, and no workflow has started.
2. Given the person runs `hscaffold release 1.0.0` and confirms, when the release completes on the stand-in host, then
   the Python package is built at `1.0.0`, attached to the host's release, and the note lists its files and their
   SHA-256.
3. Given an artefact with no `publish-to`, when the release completes, then it is attached to the host's release and
   sent nowhere else.
4. Given an artefact whose build fails, when the release runs, then no tag exists, no release branch was written and
   nothing was merged.
5. Given a publication that fails after the tag, when the command runs again, then only that artefact is published,
   and nothing else is done twice.
6. Given the same version on the index with another checksum, when the release publishes, then it refuses that
   artefact and overwrites nothing.
7. Given a release not reached, when the person types its version, then the command names the tickets left and starts
   nothing.
8. Given no release defined, when `hscaffold release` runs, then it behaves as [UC-F6-06](uc-f6-06-release-a-version.md)
   does today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
9. Given `git.host: plain`, when the release runs, then the artefacts are built locally, the note written, and every
   publication listed as not done.
10. Given the same sample on Windows, macOS and Linux, when the artefacts are built from one tree, then their list and
    their names are the same.

## 🎚️ Non-functional notes

- The artefacts are built in the host's workflow, from the release branch's tree, never on the person's machine but
  for plain Git.
- The secrets of the indexes and registries are the host's, read by the workflow, never printed, never in a file
  ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- Every step checks what exists before it acts, so that the command can run again after any failure
  ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 📝 Related use cases

Before: [UC-F6-10](uc-f6-10-define-the-releases-in-the-roadmap.md), [UC-F6-02](uc-f6-02-move-a-card-as-its-ticket-progresses.md).
Instead of it, for a release by hand: [UC-F6-06](uc-f6-06-release-a-version.md).

## ❓ Open questions

None.

---

⬅️ [UC-F6-10 Define the releases in the roadmap](uc-f6-10-define-the-releases-in-the-roadmap.md) · ⬆️ [Up](README.md)
