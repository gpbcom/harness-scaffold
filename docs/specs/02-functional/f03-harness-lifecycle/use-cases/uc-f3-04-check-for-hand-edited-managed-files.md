🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-04 Check for hand-edited managed files

# 📝 UC-F3-04 Check for hand-edited managed files

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md) or a [U01 Team lead](../../../01-users/personas/u01-team-lead.md) runs the drift check, in CI or by hand, to fail on a managed file edited by hand, so that a change goes through an override and the next upgrade does not lose it.

## 👤 Personas

- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), who adds the check to the pipeline.
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md), who wants the harness to stay as generated.
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md), who is told which file to move into an override.

## 🎯 Goal

Every managed file still holds the hash of the manifest, or the person is told which one does not and what to do.

## ⚡ Trigger

A CI job, a pre-commit hook (Proposed) or a person runs `hscaffold doctor --drift-only` (Proposed spelling), or `hscaffold doctor`, which includes the drift check.

## ⏰ Frequency

On every pull request in CI, and by hand when `doctor` reports a problem.

## 🛫 Preconditions

- The manifest of the scope exists ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).
- For CI: `hscaffold` is available on the runner, installed with one of the channels of T10.

## 🛬 Postconditions

- **Clean:** exit code `0`, nothing written.
- **Drift found:** exit code `1`, every drifted file listed with its path and scope; no file is changed by the check.

## 👣 Main flow

1. The runner or the person runs `hscaffold doctor --drift-only`.
2. `hscaffold` reads the manifest of each scope in `harness.yaml`.
3. For each managed file, the engine reads the file, normalises its line endings and encoding ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)) and hashes it.
4. The engine compares the hash with the manifest's.
5. `hscaffold` prints the files whose hash differs, and the files that are missing.
6. `hscaffold` exits with `1` when any file is listed, otherwise `0`.

## 🛤️ Alternative flows

- **A1, step 3: an override changed.** A change in the overrides folder is not drift: the check hashes the managed file, which an upgrade regenerates ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)).
- **A2, step 5: the person moves the change to an override.** The person copies the edited content into an override ([UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)), restores the file with `hscaffold upgrade`, and runs the check again.
- **A3, step 5: the person accepts the edit.** Accepting an edited file as the new managed version is not offered. A file the team owns outright is removed from the manifest by the team (Proposed: `hscaffold unmanage <path>`).
- **A4: a file differs only in line endings.** It is not drift ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).

## 🚨 Error flows

- **E1, step 2: no manifest.** The check says the harness is not installed in that scope and exits with `2`; it is not reported as clean.
- **E2, step 2: the manifest is unreadable or invalid.** The check names the manifest and the problem and exits with `2`.
- **E3, step 3: a managed file cannot be read.** It is listed as unreadable with the system's reason, and counts as a failure.
- **E4, step 5: a managed file was deleted.** It is listed as missing; `hscaffold upgrade` restores it.

## 📏 Business rules

- [📏 BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)

## 🗃️ Entities

- [🗃️ E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), read.
- [🗃️ E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), read, to tell an override from a managed file.

## 🎛️ Commands and configuration

- `hscaffold doctor --drift-only` (Proposed spelling); `hscaffold doctor` runs it with the other checks ([UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)).
- Exit codes (Proposed): `0` clean, `1` drift or missing files, `2` not installed or a manifest error.

## 📁 Files written

None: the check only reads.

## 🪛 Adapters involved

The AI coding tool adapters name each scope's root so that the check finds the manifests and the files ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)).

## 🤖 AI involvement

An agent may run the check. It never "fixes" drift by rewriting the manifest hash to match its edit: the check compares against the manifest written by the tool, and the hooks refuse edits to the manifest (Proposed).

## 🖥️ Terminal screens

Its output is the drift section of [S-F3-02](../../../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold doctor --drift-only"] --> B["Read the manifest of each scope"]
    B -->|"no manifest"| E1["Error: not installed, exit 2"]
    B -->|"manifest invalid"| E2["Error: manifest named, exit 2"]
    B --> C["For each managed file: normalise and hash"]
    C -->|"file unreadable"| E3["Error: file listed as unreadable"]
    C -->|"file missing"| E4["Error: file listed as missing"]
    C --> D{"Hash equals the manifest?"}
    D -->|"yes"| F["File is clean"]
    D -->|"only line endings differ"| F
    D -->|"no"| G["File listed as drifted"]
    E3 --> H
    E4 --> H
    G --> H["Print the list"]
    F --> H
    H --> I{"Any file listed?"}
    I -->|"no"| J["Exit 0"]
    I -->|"yes"| K["Exit 1, say: move the change to an override"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    participant C as CI job or person
    participant H as hscaffold
    participant E as Engine
    C->>H: hscaffold doctor --drift-only
    H->>E: read manifests
    E->>E: normalise and hash each managed file
    E-->>H: clean, drifted and missing files
    H-->>C: list on stdout, logs on stderr
    H-->>C: exit code 0 or 1
```

## ☑️ Acceptance criteria

1. Given a managed file edited by hand, when the check runs, then it lists that file and exits with `1`.
2. Given only a file of the overrides folder changed, when the check runs, then it exits with `0`.
3. Given a file whose only difference is CRLF against LF, when the check runs on any system, then it exits with `0` ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).
4. Given a managed file deleted, when the check runs, then it lists the file as missing and exits with `1`.
5. Given no manifest, when the check runs, then it exits with `2` and does not say the project is clean.
6. Given the check runs in CI with no TTY and `NO_COLOR` set, when it finishes, then its output is plain text with no colour code.
7. Given the check ran, when the files are compared before and after, then no file and no manifest changed.

## 🎚️ Non-functional notes

- The check hashes files in chunks and finishes in about a second for a few hundred files (Proposed target).
- It makes no network call and needs no credential.
- Its stdout is the list of files, stable and parsable, and its logs go to stderr ([REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).

## 📝 Related use cases

- Before: [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md).
- After: [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), which restores a drifted file with its confirmation.
- Includes: [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md).

## ❓ Open questions

None.

---

⬅️ [UC-F3-03 Install the AI coding tool files at project or global scope](uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md) · ⬆️ [Up](README.md) · ➡️ [UC-F3-05 Diagnose an installation](uc-f3-05-diagnose-an-installation.md)
