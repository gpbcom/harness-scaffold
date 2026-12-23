🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F3-02 Install the harness at global scope

# 🔀 FL-F3-02 Install the harness at global scope

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A person installs the harness of Claude Code or Gemini CLI at global scope, so that its agents and skills serve every project, while what only makes sense in one repository stays in that project, and the project file wins over the global one of the same name.

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Choose scope global for a tool in harness.yaml"] --> B["Run hscaffold upgrade --scope global"]
    B -->|"adapter does not declare global"| E1["Error: scope refused, scope named"]
    B --> C["Adapter lists files per kind"]
    C --> D["Split: repository-only kinds stay in the project"]
    D --> F["Preview of both roots"]
    F --> G["Confirm"]
    G -->|"home folder not writable"| E2["Error: file named, exit 1"]
    G --> H["Write the global files and the global manifest"]
    H --> I["Write or keep the project files and the project manifest"]
    I --> J["Run hscaffold doctor"]
    J -->|"same file in both scopes"| K["Report: the project file wins"]
    J --> L["Done"]
    K --> L
    H -->|"same-named file not in the manifest"| E3["Error: conflict reported, file kept"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapter
    participant G as Global folder
    participant R as Repository
    P->>H: hscaffold upgrade --scope global
    H->>E: load harness.yaml
    E->>A: files and roots per scope
    A-->>E: generic files and repository-only files
    E-->>H: preview of both roots
    H-->>P: preview
    P->>H: confirm
    H->>E: apply
    E->>G: write generic files and manifest
    E->>R: write repository-only files and manifest
    H-->>P: summary
    P->>H: hscaffold doctor
    H-->>P: report with the file that wins
```

## 👣 Steps

1. The person sets the tool's scope to `global` in `harness.yaml` or in the wizard ([UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)).
2. The person runs `hscaffold upgrade --scope global` ([UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)).
3. The adapter splits its files: agents, skills and generic instructions may go global, while the rule index, `enforcement.json`, the hooks that call the repository's scripts, the specifications and the CI files stay in the project ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
4. The preview shows both roots, and the person confirms ([S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)).
5. The engine writes each scope's files and manifest.
6. The person runs `hscaffold doctor`, which reports the files present in both scopes and the one that wins ([UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
7. To remove the global files later, the person runs `hscaffold uninstall --scope global` ([UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md)).

## 🚨 Errors

- **The adapter does not declare the scope:** refused with the scope named ([REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)); nothing is written for it.
- **The home folder is not writable:** the file is named and the global manifest keeps only what was written.
- **A file of the same name exists in the global folder and is not in the manifest:** the engine reports a conflict and keeps the file ([BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).
- **The configuration lists a repository-only kind at global scope:** it is written to the project and reported.

## ❓ Open questions

None.

---

⬅️ [FL-F3-01 Upgrade a project](fl-f3-01-upgrade-a-project.md) · ⬆️ [Up](README.md)
