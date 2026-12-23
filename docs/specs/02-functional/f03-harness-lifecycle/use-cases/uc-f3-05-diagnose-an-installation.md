🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-05 Diagnose an installation

# 📝 UC-F3-05 Diagnose an installation

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), a [U01 Team lead](../../../01-users/personas/u01-team-lead.md) or a [U02 Developer](../../../01-users/personas/u02-developer.md) runs `hscaffold doctor` to see what is installed in each scope and whether it is healthy: the engine version, the adapters and their scopes, the managed files, drift, overrides and what a tool lacks.

## 👤 Personas

- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), who diagnoses a developer machine or a CI runner.
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md), who checks a project before an upgrade.
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md), who finds why an agent does not behave as expected.

## 🎯 Goal

The person knows, in one report, what is wrong and what to run to fix it.

## ⚡ Trigger

The person runs `hscaffold doctor`, optionally with `--scope project|global`.

## ⏰ Frequency

On demand, and in CI with the drift check.

## 🛫 Preconditions

- `hscaffold` is installed.
- A `harness.yaml` exists, or the person gives a scope: without a configuration `doctor` still reports the manifests it finds.

## 🛬 Postconditions

- **Healthy:** exit code `0`.
- **Problems found:** exit code `1`, each problem on its own line with the command that fixes it.
- Nothing is written by `doctor`.

## 👣 Main flow

1. The person runs `hscaffold doctor`.
2. `hscaffold` loads `harness.yaml` and finds the manifest of each scope.
3. The engine reports the engine version and the template version of each manifest.
4. For each configured AI coding tool, the adapter reports whether the tool is installed, its version, the scopes declared and the features it lacks ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
5. The engine lists the managed files, the overrides applied and the orphan overrides.
6. The engine runs the drift check ([UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)).
7. The engine checks the files that exist in both scopes and says which one wins ([BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
8. `hscaffold` prints the report ([S-F3-02](../../../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)) and exits with `0` or `1`.

## 🛤️ Alternative flows

- **A1, step 1: one scope.** With `--scope global`, only the global manifest is checked.
- **A2, step 1: machine-readable.** With `--json` (Proposed), the report is a JSON document on stdout ([REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
- **A3, step 4: the tool is not installed.** The report says so as a warning, not as a failure, when the tool is only used by teammates.
- **A4, step 6: `--drift-only`.** Only step 6 runs.

## 🚨 Error flows

- **E1, step 2: `harness.yaml` is invalid.** The report names the field, still lists the manifests, and exits with `2`.
- **E2, step 2: no harness installed.** The report says nothing is installed in that scope, and suggests `hscaffold upgrade` (Proposed: or `init`); exit `2`.
- **E3, step 4: the tool's command cannot be run to read its version.** The version is shown as unknown; the check does not fail for it.
- **E4, step 5: a managed file is missing or an override is orphaned.** Each is listed as a problem with its fix.

## 📏 Business rules

- [📏 BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)
- [📏 BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)

## 🗃️ Entities

- [🗃️ E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), read.
- [🗃️ E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), read.
- [🗃️ E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md), read.

## 🎛️ Commands and configuration

- `hscaffold doctor [--scope project|global] [--drift-only] [--json]`. `--json` is Proposed.
- Exit codes (Proposed): `0` healthy, `1` problems, `2` nothing installed or a configuration error.

## 📁 Files written

None: `doctor` only reads.

## 🪛 Adapters involved

The AI coding tool adapters report their tool's version, installation, scopes and lacks. The Git host and project-management adapters add their own checks as their phases land (P4, Proposed).

## 🤖 AI involvement

None. An agent may read the report to decide what to run, and it runs only the commands the report names.

## 🖥️ Terminal screens

1. [S-F3-02](../../../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold doctor"] --> B["Load harness.yaml and find the manifests"]
    B -->|"configuration invalid"| E1["Error: field named, manifests still listed, exit 2"]
    B -->|"nothing installed"| E2["Error: nothing installed, suggest upgrade, exit 2"]
    B --> C["Report engine and template versions"]
    C --> D["Ask each adapter: tool, version, scopes, lacks"]
    D -->|"version unreadable"| E3["Warning: version unknown"]
    D -->|"tool not installed"| A3["Warning: tool not installed"]
    D --> F["List managed files and overrides"]
    F -->|"missing file or orphan override"| E4["Problem listed with its fix"]
    F --> G["Run the drift check"]
    G --> H["Say which file wins when both scopes hold one"]
    H --> I["Print the report"]
    E4 --> I
    I --> J{"Any problem?"}
    J -->|"no"| K["Exit 0"]
    J -->|"yes"| L["Exit 1"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapter
    P->>H: hscaffold doctor
    H->>E: load configuration and manifests
    E->>A: tool version, scopes, what is lacking
    A-->>E: facts
    E->>E: list files and overrides, run the drift check
    E-->>H: report
    H-->>P: report on screen
    H-->>P: exit code 0 or 1
```

## ☑️ Acceptance criteria

1. Given a healthy project, when `hscaffold doctor` runs, then every line is marked healthy and the exit code is `0`.
2. Given a managed file edited by hand, when `doctor` runs, then it names the file, says how to fix it and exits with `1`.
3. Given Cursor with no command-line agent, when `doctor` runs, then the report says that runs are not available and that rules are written (P1 demo).
4. Given a file in both scopes, when `doctor` runs, then it says the project file wins.
5. Given `--scope global`, when `doctor` runs, then it reports only the global manifest.
6. Given no TTY or `NO_COLOR`, when `doctor` runs, then the report is plain text, and each status is a word as well as a symbol.
7. Given `doctor` ran twice, when the files are compared, then nothing changed and the two reports are equal.

## 🎚️ Non-functional notes

- `doctor` runs in a few seconds, and the check of a tool's version has a short time limit (Proposed: 5 seconds).
- It names the version of each tool the adapter was written for (P1 risk table, Proposed).
- It reads no credential, and prints none ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- The report is the same on Windows, macOS and Linux apart from path separators.

## 📝 Related use cases

- Includes: [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md).
- Suggests: [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md).

## ❓ Open questions

None.

---

⬅️ [UC-F3-04 Check for hand-edited managed files](uc-f3-04-check-for-hand-edited-managed-files.md) · ⬆️ [Up](README.md) · ➡️ [UC-F3-06 Uninstall the harness from a scope](uc-f3-06-uninstall-the-harness-from-a-scope.md)
