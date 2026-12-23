🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F2-01 Adopt an existing project

# 🔀 FL-F2-01 Adopt an existing project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

From `hscaffold adopt` in an existing project to an installed harness and an adoption report: scan, extraction from four sources, review, installation.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold adopt"] --> B["Scan the project, UC-F2-01"]
    B --> C{"Project found?"}
    C -- "No" --> E1["Error: nothing found, suggest init"]
    C -- "Yes" --> D["Extract from AI tool instructions, UC-F2-02"]
    D --> F["Extract from linter and formatter config, UC-F2-03"]
    F --> G["Extract from CI, hooks, CODEOWNERS, protection, UC-F2-04"]
    G --> H{"Inference enabled?"}
    H -- "No" --> I
    H -- "Yes" --> J["Infer conventions with a read-only agent, UC-F2-05"]
    J --> K{"Folder unchanged?"}
    K -- "No" --> E2["Error: stop, discard inferred rules"]
    K -- "Yes" --> I["Merge same rules, mark unenforced"]
    I --> L["Review: confirm, edit, reject, UC-F2-06"]
    L --> M{"Summary confirmed?"}
    M -- "No" --> E3["Error: cancelled, review kept"]
    M -- "Yes" --> N["Install with backups, UC-F2-07"]
    N --> O{"Install succeeded?"}
    O -- "No" --> E4["Error: restore from backups"]
    O -- "Yes" --> P["Doctor and adoption report"]
    P --> Q{"Project has a GUI?"}
    Q -- "Yes" --> R["Hand off to F10, UC-F10-06"]
    Q -- "No" --> S["Done"]
    R --> S
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor M as Maintainer
    participant H as hscaffold
    participant E as Engine
    participant A as Packs and adapters
    participant G as Inference agent
    M->>H: hscaffold adopt
    H->>E: scan
    E->>A: recognise languages, host, AI tool files
    E->>A: extract rules from three sources
    A-->>E: rules with sources
    E->>G: infer conventions, read-only
    G-->>E: proposed conventions
    E-->>H: merged rules
    H-->>M: review screen
    M->>H: confirm, edit, reject
    H->>E: install with backups
    E->>A: render and write managed files
    E-->>H: report
    H-->>M: adoption report and next steps
```

## 👣 Steps

1. Scan the existing project: [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).
2. Extract one proposed rule per instruction of the AI coding tool files: [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
3. Extract one rule per enforced setting of the linter and formatter configuration: [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md).
4. Extract what CI, hooks, CODEOWNERS and branch protection enforce: [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md).
5. Infer the conventions of the code with a read-only agent: [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md).
6. Merge the same rule from several sources ([BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)) and list the unenforced ones ([BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)).
7. Review and confirm the proposed rules: [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md).
8. Install the harness with backups and write the report: [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).
9. For a project with a GUI, the maintainer continues with [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), the screens of the existing application, and for the code with [FL-F4-02](../../../02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md).

## 🚨 Errors

- **Nothing found at step 1:** the flow stops with a pointer to `hscaffold init` ([FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md)).
- **A source cannot be read (steps 2 to 4):** it is listed as not read and the flow continues; no rule is guessed.
- **The inference agent changed a file (step 5):** the flow stops, discards the inferred rules and lists the changed files ([BR-F2-06](../../../02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)).
- **Review cancelled (step 7):** nothing is installed; decisions are kept and the next run resumes.
- **Write failure at step 8:** replaced files are restored from their backups ([BR-F2-01](../../../02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)).
- **Interrupted flow:** each step can run again and skips what is done ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (a repository that mixes language packs), [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits of the inference run).

---

⬆️ [Up](README.md)
