🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-09 Choose the rule packs of a project

# 📝 UC-F7-09 Choose the rule packs of a project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A team adds a rule pack from a Git repository, pinned, or turns off one rule of a pack with its reason. The rules of the language packs stay on by default, exactly as today.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

The team shares its own rules across its repositories and keeps the pack rules it wants, while a project that chooses nothing gets what it gets today ([D45](../../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## ⚡ Trigger

`hscaffold rule pack add <source>`, `hscaffold rule pack off <rule> --reason "<text>"` (Proposed names), or the choice offered by `init` and `adopt`.

## ⏰ Frequency

Once per pack, and again when a rule is turned off or a pack is updated.

## 🛫 Preconditions

- The harness is installed, and the language packs of the project are chosen (`languages`).
- For a pack from Git, the repository is reachable ([UC-F3-09](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)).

## 🛬 Postconditions

- **Succeeded:** the pack is pinned (version, hash and signature) in the lock, its rules are in the index and its enforcers in the registry, or the rule is off and its reason recorded.
- **Failed:** nothing is written.

## 👣 Main flow

1. The team lead runs `hscaffold rule pack add <git source>`.
2. The engine fetches the pack, checks its signature and its `engine` range, and lists its rules with their kinds and severities.
3. The engine runs the pack's own examples: each rule must fail on its broken example and pass on its clean one ([BR-F7-06](../business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
4. The engine shows the preview: the rules added to the index, the bytes they add to what every session loads, and the backlog of each rule on the project's code.
5. The team lead approves. The engine pins the pack in `harness.yaml` and the lock ([E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)), and writes the rules, as warnings with their backlogs ([BR-F7-08](../business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).

## 🛤️ Alternative flows

1. **Turn a pack rule off.** `rule pack off PY-3 --reason "generated code"`: the engine asks for the reason if none is given, and removes the rule's page, entry and enforcer together, recording the reason in the pack's data ([E-F7-04](../data/e-f7-04-rule-pack.md)). A rule is never turned off without its reason.
2. **No choice made.** The language packs' rules and convention tests stay on, as [BR-F7-05](../business-rules/br-f7-05-language-rules-come-from-the-language-packs.md) says today. Nothing is asked.
3. **Update a pack.** `workflow update` style: the new version is shown, and nothing changes until the person confirms ([UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)).
4. **Remove a pack.** Its rules, pages and enforcers leave together.

## 🚨 Error flows

1. The signature or the `engine` range is not valid (step 2): the pack is not installed, and the engine says why.
2. A rule of the pack does not prove itself on its examples (step 3): the pack is not installed, and the rule is named.
3. The index would pass its byte budget (step 4): the engine reports it and asks which rules to leave out ([BR-F7-02](../business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
4. No terminal and no `--yes` (step 5): the preview is printed, nothing is written and the exit code is 1.

## 📏 Business rules

- [📏 BR-F7-05](../business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)
- [📏 BR-F7-06](../business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [📏 BR-F7-08](../business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)
- [📏 BR-F7-02](../business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)

## 🗃️ Entities

- [🗃️ E-F7-04](../data/e-f7-04-rule-pack.md) (created, changed)
- [🗃️ E-F7-01](../data/e-f7-01-rule.md)
- [🗃️ E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)

## 🎛️ Commands and configuration

- `hscaffold rule pack add|off|update|remove` (Proposed).
- `harness.yaml`: `rules.packs` (the packs and the pack rules switched on or off, with their sources and pins, Proposed).

## 📁 Files written

- `harness.yaml` and the lock (the pin), the rule files, pages and index entries of the pack, the registry, and the reasons of the rules turned off.

## 🪛 Adapters involved

- None to choose. The language packs bring their own rules ([T2](../../../03-technical/t02-language-packs/README.md)), and a pack is fetched as [REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) says.

## 🤖 AI involvement

- None: the pack is data, and the engine checks it. An agent never turns a rule off.

## 🖥️ Terminal screens

- [🖥️ S-F7-01](../screens/s-f7-01-rules-check-report.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["rule pack add, a Git source"] --> B["Fetch, check signature and engine range"]
    B -->|"invalid"| X1["Error: pack not installed, reason named"]
    B -->|"valid"| C["Run each rule on its examples"]
    C -->|"a rule does not prove itself"| X2["Error: pack not installed, rule named"]
    C -->|"all prove themselves"| D["Show the preview: rules, bytes, backlogs"]
    D --> E{"Within the byte budget?"}
    E -->|"no"| F["Ask which rules to leave out"]
    F --> D
    E -->|"yes"| G{"Approved?"}
    G -->|"no terminal and no yes"| X3["Nothing written, exit 1"]
    G -->|"yes"| H["Pin the pack, write the rules as warnings"]
    I["rule pack off, with a reason"] --> J["Remove page, entry and enforcer together, record the reason"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Lead as Team lead
    participant HS as hscaffold
    participant EN as Engine
    participant GT as Git source
    Lead->>HS: rule pack add source
    HS->>EN: add the pack
    EN->>GT: fetch the pack
    GT-->>EN: pack, signature, version
    EN->>EN: check, run the examples, count bytes and backlogs
    EN-->>Lead: preview
    Lead->>EN: approve
    EN->>EN: pin in harness.yaml and the lock, write the rules
    EN-->>Lead: pack added, rules as warnings
```

## ☑️ Acceptance criteria

1. Given a project that chooses no rule pack, when it is set up, then the language packs' rules and tests are on, as today.
2. Given a pack with a bad signature, when it is added, then it is not installed and nothing is written.
3. Given a pack whose rule passes on its broken example, when it is added, then the pack is refused with the rule named.
4. Given `rule pack off` without a reason, when it runs, then the engine asks for the reason and turns nothing off before.
5. Given a rule turned off, when `hscaffold rule check` runs, then its page, entry and enforcer are all absent and its reason is recorded.
6. Given an approved pack, when it is added, then its version, hash and signature are pinned in the lock.

## 🎚️ Non-functional notes

- A pack is fetched once and cached, and the check of its examples needs no network.
- The same steps run on Windows, macOS and Linux.

## 📝 Related use cases

- [📝 UC-F7-03](uc-f7-03-run-the-convention-tests-of-the-language-packs.md), [UC-F7-08](uc-f7-08-add-a-rule-from-the-chat.md), [UC-F3-09](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)

## ❓ Open questions

None.

---

⬅️ [UC-F7-08 Add a rule from the chat](uc-f7-08-add-a-rule-from-the-chat.md) · ⬆️ [Up](README.md) · ➡️ [UC-F7-10 Write the efficiency report of an epic](uc-f7-10-write-the-efficiency-report-of-an-epic.md)
