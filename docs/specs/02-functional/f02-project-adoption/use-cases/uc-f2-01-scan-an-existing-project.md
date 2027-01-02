🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-01 Scan an existing project

# 📝 UC-F2-01 Scan an existing project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A maintainer starts `hscaffold adopt` in a repository that already has code. The tool scans the folder and names the languages, package managers, Git host, CI, the files of every AI coding tool (instructions, settings and hooks), the ticket harness and the specifications it finds, and changes nothing. A harness and a layout of specifications are recognised by their profiles, never by fixed names ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) (runs it), [U01](../../../01-users/personas/u01-team-lead.md) (runs it on a team repository).

## 🎯 Goal

The maintainer knows what `hscaffold adopt` found, and what it will read for rules, before anything is extracted or written.

## ⚡ Trigger

`hscaffold adopt` in a project folder, or `hscaffold adopt --scan-only` (named in the P7 roadmap page) to stop after the scan.

## ⏰ Frequency

Once per project at adoption, and again whenever the maintainer wants to see what a changed repository would give.

## 🛫 Preconditions

- The folder is a Git working tree, or a plain folder (the Git host is then "none", [REQ-T03-05](../../../03-technical/t03-git-host-adapters/README.md)).
- The folder holds code. An empty folder is refused with a pointer to `hscaffold init` ([F1](../../../02-functional/f01-project-setup/README.md)).
- `hscaffold` is installed on Windows, macOS or Linux, with the packs and adapters registered ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).

## 🛬 Postconditions

- On success: a scan result in memory, shown on [S-F2-01](../../../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), and a scan section kept for the adoption report ([E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)). No file of the project is created, changed or deleted; the folder's hash is the same before and after.
- On failure: nothing is written, and the message says what to do.

## 👣 Main flow

1. The maintainer runs `hscaffold adopt` (or `hscaffold adopt --scan-only`) in the project folder.
2. `hscaffold` finds the project root and checks that it is not already managed (no `harness.yaml` and no manifest; see Alternative flows 1).
3. The engine asks every registered language pack ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)) whether it recognises the folder, from its marker files (`pyproject.toml`, `package.json`...), and records the languages and package managers.
4. The engine reads the Git remote and asks the Git host adapters ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)) which one claims it. A folder with no remote is "plain Git".
5. The engine lists the CI files each Git host adapter knows (`.github/workflows/`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml`), the pre-commit and Git hook folders, and `CODEOWNERS`.
6. The engine asks every AI coding tool adapter ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), each of the six and the common layer, for the instruction, settings and hook files it owns: `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` and the folders `.claude/`, `.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/` and `.opencode/`, with `opencode.json`.
7. The engine looks for a ticket harness by the markers of the harness profiles, the built-in ones and those the project holds ([E-F2-04](../../../02-functional/f02-project-adoption/data/e-f2-04-harness-profile.md)), and names the profile that matches. With none, it reports no known harness and names the draft of [UC-F2-11](../../../02-functional/f02-project-adoption/use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md) for a team that has one (Proposed).
8. The engine looks for specifications by the markers of the spec profiles, the engine's own layout among them ([E-F2-05](../../../02-functional/f02-project-adoption/data/e-f2-05-specification-profile.md)), and for UI projects (a GUI is only noted here; see Alternative flows 3).
9. `hscaffold` shows the result on [S-F2-01](../../../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md): each finding with its path, and each source that the later extraction will read.
10. With `--scan-only`, the command stops with exit code 0. Otherwise the maintainer continues with [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).

## 🛤️ Alternative flows

1. **Already managed (step 2).** The folder holds a manifest of a previous adoption or `init`. The tool says so and points to `hscaffold upgrade` and `hscaffold doctor` ([UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)). Running `adopt` again on a folder adopted with nothing changed finds nothing to do and changes nothing ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
2. **Several languages (step 3).** The scan lists every pack that recognises a folder. Which pack owns a shared file is [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md); until it is answered, each pack owns its own folders (Proposed, [REQ-T02-04](../../../03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)).
3. **A project with a GUI (step 8).** The scan notes the graphical interface. The screens of the existing application are found later, by [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), and are not part of this use case. A project with no GUI sees no mention of it.
4. **Plain Git or no credential (step 4).** The Git host is "plain Git". Hosting features, such as branch protection, are marked "not readable" for [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), never guessed.

## 🚨 Error flows

1. **Not a folder with code (step 2).** The folder is empty or holds no recognised file. The tool prints that nothing was found and suggests `hscaffold init`. Exit code non-zero, nothing written.
2. **Unreadable path (steps 3 to 8).** A file or folder cannot be read (permission, broken link). The scan lists it as "not read" with the reason, continues, and the report keeps the list ([BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)).
3. **Pack, adapter or profile fails (steps 3 to 8).** An adapter raises an error. The scan names the adapter and the error, marks its part "not scanned" and continues; it never prints a guess.
4. **Secret in a scanned file.** A scanned file holds a secret. The scan prints its path only, never the value ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📏 Business rules

[BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) (every finding cites its file), [BR-F2-01](../../../02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) (the scan writes nothing, so it needs no backup).

## 🗃️ Entities

Creates, in memory, the scan section of [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md). Reads nothing of [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) or [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) yet.

## 🎛️ Commands and configuration

- `hscaffold adopt` and `hscaffold adopt --scan-only`.
- `harness.yaml` is not read, as it does not exist yet. The `languages`, `git` and `ai-tools` keys are filled from the scan only by [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).

## 📁 Files written

None: the scan only reads. The scan section is written into the adoption report at the end of [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).

## 🪛 Adapters involved

Every registered language pack ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)), Git host adapter ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)) and AI coding tool adapter ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), each asked "do you recognise this folder?", and every harness and spec profile, whose markers are matched.

## 🤖 AI involvement

None: the scan is deterministic. No agent runs: a harness or a layout no profile describes is only reported, and drafting its profile is [UC-F2-11](../../../02-functional/f02-project-adoption/use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md).

## 🖥️ Terminal screens

[S-F2-01](../../../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md) Scan results.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold adopt"] --> B["Find the project root"]
    B --> C{"Folder holds code?"}
    C -- "No" --> E1["Error: nothing found, suggest init"]
    C -- "Yes" --> D{"Already managed?"}
    D -- "Yes" --> ALT1["Alternative: point to upgrade and doctor"]
    D -- "No" --> F["Ask the language packs"]
    F --> G["Read the Git remote, ask the Git host adapters"]
    G --> H["List CI, hooks and CODEOWNERS"]
    H --> I["Ask the AI tool adapters for instruction, settings and hook files"]
    I --> T["Match the harness profiles"]
    T --> J["Match the spec profiles, look for a GUI"]
    J --> K{"Adapter or path failed?"}
    K -- "Yes" --> E2["Error: list it as not read, continue"]
    E2 --> L
    K -- "No" --> L["Show S-F2-01"]
    L --> M{"scan-only?"}
    M -- "Yes" --> N["Stop, exit 0"]
    M -- "No" --> O["Continue with UC-F2-02"]
    J --> ALT3["Alternative: GUI noted, handed to F10"]
    ALT3 --> K
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor M as Maintainer
    participant H as hscaffold
    participant E as Engine
    participant A as Packs and adapters
    M->>H: hscaffold adopt --scan-only
    H->>E: scan(project root)
    E->>A: recognise(folder), per pack and adapter
    A-->>E: languages, Git host, CI files, AI tool files, harness and spec profiles matched
    E-->>H: scan result, with what was not read
    H-->>M: S-F2-01, exit 0
```

## ☑️ Acceptance criteria

1. Given a Python sample and a TypeScript sample, when `hscaffold adopt --scan-only` runs, then each sample's languages, package managers, Git host, CI files and AI tool files are listed, on Windows, macOS and Linux.
2. Given any sample, when the scan ends, then the hash of the folder is the same as before.
3. Given an empty folder, when `hscaffold adopt` runs, then it exits non-zero, writes nothing and names `hscaffold init`.
4. Given a file the process cannot read, when the scan runs, then it is listed as "not read" with its reason and the scan still ends.
5. Given a folder with no remote, when the scan runs, then the Git host is "plain Git" and no network call is made.
6. Given a scanned file that holds a secret, when the scan runs, then the output and the log hold its path and never its value.
7. Given one sample per supported AI tool, when the scan runs, then the instruction, settings and hook files of that tool are listed.
8. Given a sample of the bootstrap harness format, when the scan runs, then it names its harness and the built-in profile that matched; a sample with no known harness reports none.
9. Given specifications in a folder of none of the usual names, described by a confirmed spec profile, when the scan runs, then the folder is found through the profile.

## 🎚️ Non-functional notes

- A scan of a repository of 10,000 files ends in a few seconds and reads file names and the few known configuration files only.
- Paths print with forward slashes on every system.
- The scan follows no link outside the project root.

## 📝 Related use cases

Next: [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md). Instead, for an empty folder: [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (a repository that mixes language packs).

---

⬆️ [Up](README.md) · ➡️ [UC-F2-02 Extract the rules of the AI coding tool instructions](uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
