🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-09 Install a pack from a Git repository

# 📝 UC-F3-09 Install a pack from a Git repository

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U01](../../../01-users/personas/u01-team-lead.md), a [U04](../../../01-users/personas/u04-platform-engineer.md) or a [U07](../../../01-users/personas/u07-adapter-contributor.md) installs a workflow pack, an agent pack, a rule pack or a language pack from a Git repository or from the registry: the pack is versioned, signed and pinned in the lock, and nothing is written before the person confirms.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md), [U07](../../../01-users/personas/u07-adapter-contributor.md).

## 🎯 Goal

The pack is installed at a version the person chose, its signature and its hash are in the lock, and every file it brings was shown first.

## ⚡ Trigger

The command `hscaffold pack add <git-url>[@<version>]` (Proposed name), or the same by name from the registry. Phase P3 (T3.27). It follows [REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).

## ⏰ Frequency

When a project adds a pack: a few times per project.

## 🛫 Preconditions

- A valid `harness.yaml` ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
- The repository or the registry is reachable, and a Git client is installed.
- The person has the right to read the repository. The tool never stores its credential in a file ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🛬 Postconditions

- **Succeeded:** the pack is in the pack store at the pinned version, `harness.yaml` lists it, and the lock holds its kind, source, version, signature and hash ([E-F3-04](../data/e-f3-04-pack-pin-and-lock.md)).
- **Refused or declined:** nothing changed.

## 👣 Main flow

1. The person runs `hscaffold pack add https://example.org/team/rules-pack@1.2.0`.
2. `hscaffold` fetches the repository at that version into a temporary folder.
3. The engine reads the pack's manifest: its kind (workflow, agent, rule or language), its name, its `engine` range and its signature.
4. The engine verifies the signature and the engine range.
5. The engine scans every skill and hook the pack would write for the commands they run, the network they use and the secrets they touch ([REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)). Findings are asked about, never silently ignored.
6. `hscaffold` shows the preview: the pack, its files, its rules or steps, and the findings ([BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
7. The person confirms.
8. The engine copies the pack into the pack store, writes the pin to `harness.yaml` and the hash to the lock, and removes the temporary folder.
9. `hscaffold` prints what was installed and exits with `0`.

## 🛤️ Alternative flows

- **A1, from step 1: no version.** The newest version whose range fits the engine is proposed, and the pin written is the exact version, never "latest".
- **A2, from step 1: from the registry.** `hscaffold pack add <name>` resolves the name through the registry ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)) and goes on from step 2.
- **A3, from step 6: dry run.** `--dry-run` stops after the preview and exits with `0`.
- **A4, from step 6: non-interactive.** With `--yes`, the writing follows the preview. With no terminal and no `--yes`, the preview is printed, nothing is written and the exit code is `1`.
- **A5, from step 1: remove.** `hscaffold pack remove <name>` shows what would go, removes only what the lock lists, and never touches an override ([BR-F3-02](../business-rules/br-f3-02-an-override-is-never-overwritten.md)).

## 🚨 Error flows

- **E1, step 2: the repository is unreachable or the version does not exist.** The command names both, changes nothing and exits with `1`.
- **E2, step 4: the signature is missing or does not verify.** The pack is not installed. A person who trusts the source may install it unsigned by confirming it by name, which the lock records as "unsigned" (Proposed).
- **E3, step 4: the engine range excludes the installed engine.** The pack is refused with the range it needs.
- **E4, step 3: the pack names a provider, a tool or a model.** A workflow pack is refused ([BR-F5-13](../../f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).
- **E5, step 8: a write fails.** The failing file is named, the lock is not left half written, and the exit code is `1`.

## 📏 Business rules

[BR-F3-01](../business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F5-12](../../f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [BR-F5-13](../../f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).

## 🗃️ Entities

[E-F3-04](../data/e-f3-04-pack-pin-and-lock.md), written. [E-F3-01](../data/e-f3-01-manifest-of-managed-files.md), whose manifest lists the files the pack generates.

## 🎛️ Commands and configuration

- `hscaffold pack add <source>[@<version>] [--dry-run] [--yes]`, `hscaffold pack remove <name>` (Proposed names).
- `harness.yaml`: `packs` (sources and pins), `rules.packs`, `orchestrator.workflow` (Proposed keys, all optional).

## 📁 Files written

The pack store, `harness.yaml`, the lock file and the files a pack generates, which are managed files listed in the manifest. A temporary folder, removed at the end even on failure.

## 🪛 Adapters involved

A Git host adapter only if the repository is on a host the project already uses. The Git client itself fetches.

## 🤖 AI involvement

None: installing a pack is deterministic. An agent never confirms the install for the person ([BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).

## 🖥️ Terminal screens

The preview has the layout of [S-F3-01](../screens/s-f3-01-upgrade-preview.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold pack add"] --> B["Fetch the repository at the version"]
    B -->|"unreachable or no such version"| E1["Error: named, nothing changed, exit 1"]
    B --> C["Read the pack manifest"]
    C --> D{"Signature and range ok?"}
    D -->|"no signature"| E2["Refused, unless the person trusts it by name"]
    D -->|"range excludes engine"| E3["Refused with the range needed"]
    D -->|"model or provider named"| E4["Refused: a pack is provider-neutral"]
    D -->|yes| F["Scan skills and hooks"]
    E2 --> F
    F --> G["Show the preview and the findings"]
    G -->|"dry run"| A3["Stop, exit 0"]
    G --> H{"Confirmed or yes option?"}
    H -->|"no terminal and no yes option"| A4["Nothing written, exit 1"]
    H -->|declined| A6["Nothing written, exit 0"]
    H -->|yes| I["Copy to the pack store, write the pin and the lock"]
    I -->|"write fails"| E5["Error: file named, exit 1"]
    I --> J["Print what was installed, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine registry module
    participant G as Git repository
    participant F as Project files
    P->>H: hscaffold pack add url@1.2.0
    H->>E: install request
    E->>G: fetch at the version
    G-->>E: pack files, manifest, signature
    E->>E: verify, check range, scan skills and hooks
    E-->>H: preview and findings
    H-->>P: pack, files, findings
    P->>H: confirm
    H->>E: apply
    E->>F: pack store, pin, lock
    E-->>H: done
    H-->>P: summary, exit 0
```

## ☑️ Acceptance criteria

1. Given a signed pack at a Git URL and a version, when `hscaffold pack add` is confirmed, then the pack is in the store and the lock holds its kind, source, version, signature and hash.
2. Given no version, when the command runs, then the pin written is an exact version, never "latest".
3. Given a pack with an invalid signature, when the command runs, then nothing is installed.
4. Given a pack whose range excludes the engine, when the command runs, then it is refused with the range it needs.
5. Given `--dry-run`, when the command runs, then nothing changes and the exit code is `0`.
6. Given no terminal and no `--yes`, when the command runs, then the preview is printed, nothing is written and the exit code is `1`.
7. Given a pack with a hook that reaches the network, when the preview is shown, then the finding is listed and asked about, and the pack is not written until confirmed.
8. Given a failed write, when the command ends, then the lock lists only what is really in the store.

## 🎚️ Non-functional notes

- The pack is fetched with the user's own Git credentials, which the tool never reads or logs.
- The same pins give the same files on every system.

## 📝 Related use cases

[UC-F3-01](uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-07](uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), [UC-F3-08](uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [UC-F7-09](../../f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md).

## ❓ Open questions

None.

---

⬅️ [UC-F3-08 Update the workflow packs and model catalogues](uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) · ⬆️ [Up](README.md)
