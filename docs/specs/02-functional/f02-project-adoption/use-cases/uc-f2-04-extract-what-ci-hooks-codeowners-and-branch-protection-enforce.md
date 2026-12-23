🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-04 Extract what CI, hooks, CODEOWNERS and branch protection enforce

# 📝 UC-F2-04 Extract what CI, hooks, CODEOWNERS and branch protection enforce

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

`hscaffold adopt` reads what CI, pre-commit and Git hooks, CODEOWNERS and branch protection enforce, and proposes rules with those checks as their enforcers.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🎯 Goal

The checks that already guard the project (a CI job that lints, a hook that blocks a commit, a required review) become rules with an enforcer, and the harness later reuses them instead of duplicating them.

## ⚡ Trigger

The step after [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) in the same `hscaffold adopt` run.

## ⏰ Frequency

Once per adoption.

## 🛫 Preconditions

- The scan found CI files, hook files or a CODEOWNERS file, or a Git host adapter that can read branch protection ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
- Branch protection is read only with a credential held in the keyring or the environment ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).

## 🛬 Postconditions

- On success: [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) rules whose enforcer is a CI job, a hook, a CODEOWNERS entry or a protection setting, each with its source; every source that could not be read is listed as "not read".
- On failure: the other sources are kept.

## 👣 Main flow

1. The engine asks the Git host adapter ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)) for the CI files of its host and reads each one with the line of every job and step.
2. For each job or step that runs a check (a linter, a type checker, tests, a build, a licence scan), the engine proposes a rule: "The `lint` job passes before a merge", with the job as enforcer.
3. The engine reads `.pre-commit-config.yaml`, `.githooks/`, `.husky/` and `.git/hooks` that are tracked, and proposes a rule per hook, enforcer being the hook.
4. The engine reads `CODEOWNERS` (in the root, `.github/` or `docs/`) and proposes one rule per path pattern: "Changes under `docs/` are reviewed by the documentation team".
5. The engine asks the Git host adapter for the branch protection of the main and development branches (required checks, required reviews, no force push, signed commits). Each setting read becomes a rule, with the host setting as enforcer and the host's API resource as its source.
6. A rule whose enforcer is a CI job that is the same check as an enforcer found by [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) joins that rule ([BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
7. The engine continues with [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md).

## 🛤️ Alternative flows

1. **Plain Git or no credential (step 5).** Branch protection cannot be read. It is listed as "not read", with the least-privilege token to give ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)). Nothing is guessed.
2. **No CI (step 1).** The scan found none. No CI rule is proposed, and the report says "no CI found".
3. **A workflow that calls another workflow or a script (step 2).** The called script's path becomes part of the enforcer. The script is read for rules only if it is a check the adapter recognises; otherwise it is the enforcer's opaque command.
4. **Hooks installed per user (step 3).** Hooks outside the repository are not read, and the report says so.

## 🚨 Error flows

1. **Unparseable CI file (step 1).** The file is listed as not read with its line and error.
2. **Host API refuses (step 5).** Missing right, rate limit or network failure. The branch protection is listed as "not read" with the host's reason, and the run continues.
3. **Unknown CI system (step 1).** A CI file no adapter claims (Jenkinsfile, Buildkite) is listed as found and not read.
4. **Secret in CI file.** A literal token in a job's environment is replaced by the variable name in the rule ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📏 Business rules

[BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).

## 🗃️ Entities

Creates [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) and [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) in memory.

## 🎛️ Commands and configuration

`hscaffold adopt`. The host and its credential come from `git` of `harness.yaml` (Proposed) and from the keyring ([D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)); no credential is written to a file.

## 📁 Files written

None: this step only reads.

## 🪛 Adapters involved

The Git host adapter of the scanned project ([REQ-T03-02](../../../03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [REQ-T03-03](../../../03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [REQ-T03-04](../../../03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md), [REQ-T03-05](../../../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)) and its CI reading ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).

## 🤖 AI involvement

None: the reading is deterministic.

## 🖥️ Terminal screens

[S-F2-02](../../../02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md) (rules by source), [S-F2-03](../../../02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md) (what was not read).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Ask the Git host adapter for CI files"] --> B{"CI found?"}
    B -- "No" --> ALT2["Alternative: report no CI found"]
    B -- "Yes" --> C["Read a CI file with lines"]
    C --> D{"Parses?"}
    D -- "No" --> E1["Error: list the file as not read"]
    D -- "Yes" --> E["One rule per check job or step"]
    ALT2 --> H
    E1 --> H
    E --> H["Read pre-commit and Git hooks"]
    H --> I["Read CODEOWNERS"]
    I --> J{"Credential and host reachable?"}
    J -- "No credential" --> ALT1["Alternative: branch protection not read, name the token"]
    J -- "Refused or offline" --> E2["Error: branch protection not read, with the reason"]
    J -- "Yes" --> K["One rule per protection setting"]
    K --> L{"Same check as UC-F2-03?"}
    L -- "Yes" --> M["Merge into one rule"]
    L -- "No" --> N["Keep the rule"]
    ALT1 --> O["Go to UC-F2-05"]
    E2 --> O
    M --> O
    N --> O
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor M as Maintainer
    participant H as hscaffold
    participant E as Engine
    participant G as Git host adapter
    participant X as Git host
    M->>H: hscaffold adopt
    H->>E: extract(CI and hooks)
    E->>G: ci_files(project)
    G-->>E: jobs with file and line
    E->>E: read hooks and CODEOWNERS
    E->>G: branch-protection(main, develop)
    G->>X: read protection, token from the keyring
    X-->>G: settings, or refusal
    G-->>E: settings, or not read with reason
    E-->>H: rules, sources not read
    H-->>M: progress, then the next step
```

## ☑️ Acceptance criteria

1. Given a sample with a CI job that runs a linter and a CODEOWNERS file, when the step runs, then a rule exists for each, with its file and line.
2. Given plain Git or no token, when the step runs, then branch protection is listed as not read, the least-privilege token is named, and no rule is guessed.
3. Given a CI job that runs the same linter command as a ruff setting, when the step runs, then the rule has both the setting and the job as sources and enforcers.
4. Given a pre-commit configuration with three hooks, when the step runs, then three rules exist, each with its enforcer.
5. Given a CI file with a literal token, when the step runs, then no output holds the token.
6. Given the host API is unreachable, when the step runs, then the run ends and the report lists the protection as not read.

## 🎚️ Non-functional notes

- Network calls are limited to the Git host, are read-only and time out (Proposed: 10 seconds each) with a clear message.
- The token needs only read rights on repository settings.
- Works on every system; hook files are read as text, never executed.

## 📝 Related use cases

Before: [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md). Next: [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md). The hooks the harness installs later: [UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md).

## ❓ Open questions

None.

---

⬅️ [UC-F2-03 Extract the rules of the linter and formatter configuration](uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-05 Infer the code conventions with an agent](uc-f2-05-infer-the-code-conventions-with-an-agent.md)
