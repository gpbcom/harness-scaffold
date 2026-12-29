🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-08 Update the workflow packs and model catalogues

# 📝 UC-F3-08 Update the workflow packs and model catalogues

**Status:** ✅ specified

## 📑 Summary

A [U01](../../../01-users/personas/u01-team-lead.md) or a [U04](../../../01-users/personas/u04-platform-engineer.md) updates the workflow packs and the model catalogues of a project without reinstalling the engine: `hscaffold workflow update` fetches newer ones, checks their signature and their engine range, shows what would change, and changes nothing until the person confirms.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

The project runs the newer packs or catalogues the person chose, pinned in the lock, with every difference seen first, and can go back to the previous pin.

## ⚡ Trigger

The command `hscaffold workflow update`, or `hscaffold workflow new`, `check` or `explain` for the team's own pack. Phase P5 (T5.19). It follows [D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md).

## ⏰ Frequency

When a provider changes its models or prices, or a pack is released: a few times a quarter per project.

## 🛫 Preconditions

- A valid `harness.yaml`, with the pins `orchestrator.workflow` and `catalogues` if the project has set them. A project that says nothing runs the `default` pack and the first catalogue, which is today's behaviour ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The source of the packs is reachable: the engine's release channel by default, or the Git repository the team names ([UC-F3-09](uc-f3-09-install-a-pack-from-a-git-repository.md)).

## 🛬 Postconditions

- **Succeeded:** the pins and the lock hold the new versions, hashes and signatures ([E-F3-04](../data/e-f3-04-pack-pin-and-lock.md)). The engine itself is not reinstalled.
- **Declined or refused:** nothing changed. The previous pins are still in force.

## 👣 Main flow

1. The person runs `hscaffold workflow update`.
2. `hscaffold` reads the pins and the lock, and asks the source for newer packs and catalogues.
3. The engine verifies each one's signature and its `engine` range against the installed engine.
4. The engine builds the list of differences: the models each tier maps to, the reasoning settings, the turn limits, the prices, and the steps of each workflow.
5. `hscaffold` shows the preview and writes nothing yet ([BR-F3-07](../business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
6. The person confirms, pack by pack or as a whole.
7. The engine writes the new pins to `harness.yaml` and the new hashes to the lock, and keeps the previous version in the pack store.
8. `hscaffold` prints what changed and exits with `0`.

## 🛤️ Alternative flows

- **A1, from step 1: dry run.** `--dry-run` stops after the preview and exits with `0`.
- **A2, from step 4: nothing newer.** `hscaffold` prints "Already up to date." and exits with `0`.
- **A3, from step 1: rollback.** `hscaffold workflow update --rollback <pack>` returns to the previous pin, after the same preview and confirmation. A rollback is the previous pin, nothing else.
- **A4, from step 1: the team's own pack.** `hscaffold workflow new --from default` writes an extension of the `default` pack into the project's own packs folder, `.hscaffold/workflows/` ([REQ-T06-26](../../../03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)), `hscaffold workflow check` validates it, and `hscaffold workflow explain` draws its steps as a diagram ([REQ-T06-14](../../../03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)).
- **A5, from step 6: non-interactive.** With `--yes`, the writing follows the preview. With no terminal and no `--yes`, the preview is printed, nothing is written and the exit code is `1`.
- **A6, from step 4: a pack names a provider, a tool or a model.** `workflow check` refuses it: a pack is provider-neutral ([BR-F5-13](../../f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).

## 🚨 Error flows

- **E1, step 2: the source is unreachable.** The command names the source, changes nothing and exits with `1`. The pins in force still work.
- **E2, step 3: a signature does not verify.** That pack is not offered, the others are, and the report names it.
- **E3, step 3: the pack's `engine` range excludes the installed engine.** The pack is listed as incompatible with the range it needs, and is not installed.
- **E4, step 7: a write fails.** The failing file is named, the pins and the lock are not left half written, and the exit code is `1`.
- **E5: a pack tries to remove a control of the person.** The pack schema cannot express it and `workflow check` refuses the pack ([BR-F5-12](../../f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).

## 📏 Business rules

[BR-F3-07](../business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F5-12](../../f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [BR-F5-13](../../f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).

## 🗃️ Entities

[E-F3-04](../data/e-f3-04-pack-pin-and-lock.md), read and rewritten. [E-F3-01](../data/e-f3-01-manifest-of-managed-files.md), whose manifest records each pack's version and hash.

## 🎛️ Commands and configuration

- `hscaffold workflow update [--dry-run] [--yes] [--rollback <pack>]`, `hscaffold workflow new --from default`, `hscaffold workflow check`, `hscaffold workflow explain`.
- `harness.yaml`: `orchestrator.workflow`, `catalogues`, `packs` (all optional, with today's behaviour as the default).

## 📁 Files written

`harness.yaml` (the pins), the lock file ([E-F3-04](../data/e-f3-04-pack-pin-and-lock.md)), the pack store, and the team's own pack in the overrides folder. Nothing outside the project and the user's scope.

## 🪛 Adapters involved

None for the update itself. The AI coding tool adapters read the catalogue of their provider afterwards ([REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).

## 🤖 AI involvement

None: the update is deterministic and starts no agent. An agent never answers the confirmation for the person ([BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).

## 🖥️ Terminal screens

The preview has the layout of [S-F3-01](../screens/s-f3-01-upgrade-preview.md), with the pack changes in their own block.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold workflow update"] --> B["Read the pins and the lock"]
    B --> C{"Source reachable?"}
    C -->|no| E1["Error: source named, nothing changed, exit 1"]
    C -->|yes| D["Verify signature and engine range"]
    D --> D1{"Signature and range ok?"}
    D1 -->|no| E2["Pack not offered, named in the report"]
    D1 -->|yes| E["Build the differences"]
    E2 --> E
    E --> F{"Anything newer?"}
    F -->|no| A2["Print Already up to date, exit 0"]
    F -->|yes| G["Show the preview, write nothing"]
    G -->|"dry run"| A1["Stop, exit 0"]
    G --> H{"Confirmed or yes option?"}
    H -->|"no terminal and no yes option"| A5["Nothing written, exit 1"]
    H -->|declined| A6["Nothing changed, exit 0"]
    H -->|yes| I["Write the pins and the lock"]
    I -->|"write fails"| E4["Error: file named, exit 1"]
    I --> J["Print what changed, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine lifecycle module
    participant S as Pack source
    participant F as Project files
    P->>H: hscaffold workflow update
    H->>E: read pins and lock
    E->>S: ask for newer packs and catalogues
    S-->>E: packs, signatures, engine ranges
    E->>E: verify, build the differences
    E-->>H: preview
    H-->>P: models, reasoning, turns, prices, steps
    P->>H: confirm
    H->>E: apply
    E->>F: write pins and lock
    E-->>H: done
    H-->>P: summary, exit 0
```

## ☑️ Acceptance criteria

1. Given a newer catalogue, when `hscaffold workflow update --dry-run` runs, then the preview lists the changed models, reasoning settings, turn limits and prices, no file changes and the exit code is `0`.
2. Given the preview was confirmed, when the update ends, then `harness.yaml` and the lock hold the new pins and hashes, and the engine was not reinstalled.
3. Given a pack whose signature does not verify, when the update runs, then that pack is not offered and the report names it.
4. Given a pack whose `engine` range excludes the installed engine, when the update runs, then it is listed as incompatible and not installed.
5. Given `--rollback <pack>` confirmed, when it ends, then the previous pin and hash are back in force.
6. Given no terminal and no `--yes`, when the update runs, then the preview is printed, nothing is written and the exit code is `1`.
7. Given a project with no `orchestrator.workflow` key, when it runs a ticket, then it runs the `default` pack exactly as before ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
8. Given a pack that names a model, when `hscaffold workflow check` runs, then it refuses the pack ([BR-F5-13](../../f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).

## 🎚️ Non-functional notes

- The signature check needs no account: the public keys ship with the engine.
- The lock is written whole or not at all, as the manifest is ([UC-F3-01](uc-f3-01-upgrade-the-engine-and-the-managed-files.md)).
- The command logs no credential ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📝 Related use cases

[UC-F3-01](uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-09](uc-f3-09-install-a-pack-from-a-git-repository.md), [UC-F5-12](../../f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).

## ❓ Open questions

None.

---

⬅️ [UC-F3-07 Add or remove a language, an adapter or a module](uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md) · ⬆️ [Up](README.md) · ➡️ [UC-F3-09 Install a pack from a Git repository](uc-f3-09-install-a-pack-from-a-git-repository.md)
