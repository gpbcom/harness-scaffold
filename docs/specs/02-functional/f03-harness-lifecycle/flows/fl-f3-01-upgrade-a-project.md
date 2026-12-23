🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F3-01 Upgrade a project

# 🔀 FL-F3-01 Upgrade a project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The life of a project's harness after setup: an engine release arrives, `hscaffold upgrade` previews and rewrites the managed files, the team's overrides survive, CI catches a hand edit, and `doctor` confirms the result.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["A newer engine is installed"] --> B["Run hscaffold doctor"]
    B -->|"drift found"| C["Move the edit to an override"]
    B -->|"healthy"| D["Run hscaffold upgrade"]
    C --> D
    D -->|"configuration invalid"| E1["Error: fix harness.yaml, nothing written"]
    D --> F["Preview of the changes"]
    F -->|"declined"| G["Nothing written, stop"]
    F --> H["Confirm"]
    H -->|"write fails"| E2["Error: file named, re-run finishes"]
    H --> I["Files and manifest written, overrides kept"]
    I --> J["Commit the changes of the project scope"]
    J --> K["CI runs the drift check"]
    K -->|"a managed file differs"| E3["Error: CI fails, file named"]
    K -->|"clean"| L["Done"]
    E3 --> C
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor L as Team lead
    participant H as hscaffold
    participant E as Engine
    participant G as Git and CI
    L->>H: hscaffold doctor
    H-->>L: healthy
    L->>H: hscaffold upgrade
    H->>E: render, merge overrides, compare
    E-->>H: changes
    H-->>L: preview
    L->>H: confirm
    H->>E: write files and manifest
    E-->>H: done
    H-->>L: summary
    L->>G: commit and push
    G->>H: hscaffold doctor --drift-only
    H-->>G: exit 0
```

## 👣 Steps

1. The team installs a newer `hscaffold` (T10).
2. The lead runs `hscaffold doctor` to see the starting state ([UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)).
3. If a managed file was edited by hand, the edit moves to an override ([UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)).
4. The lead runs `hscaffold upgrade`, reads the preview, and confirms ([UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)).
5. The lead commits the project-scope files and the manifest (Proposed: the manifest is committed, so that CI can check it).
6. CI runs `hscaffold doctor --drift-only` on the pull request ([UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)).
7. Teammates pull, and run `hscaffold upgrade` for their global scope if they use one ([FL-F3-02](../../../02-functional/f03-harness-lifecycle/flows/fl-f3-02-install-the-harness-at-global-scope.md)).

## 🚨 Errors

- **The configuration is invalid** at step 4: nothing is written, the message names the field.
- **A write fails** at step 4: the manifest keeps the real hashes and a second run finishes the work.
- **A hand edit reaches CI** at step 6: the check fails and names the file, and the author moves the edit to an override and pushes again.
- **A drifted file at upgrade:** it is not overwritten without the person's confirmation for that file, and a backup copy is saved (Proposed).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [FL-F3-02 Install the harness at global scope](fl-f3-02-install-the-harness-at-global-scope.md)
