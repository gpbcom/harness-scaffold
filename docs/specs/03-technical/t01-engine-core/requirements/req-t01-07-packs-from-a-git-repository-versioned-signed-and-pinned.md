🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-07 Packs from a Git repository, versioned, signed and pinned

# 📌 REQ-T01-07 Packs from a Git repository, versioned, signed and pinned

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must install workflow packs, agent packs, rule packs, language packs and model catalogues from a Git repository or from the engine's registry, each versioned, signed and pinned in `harness.yaml` and in a lock file, through one mechanism that never changes a project until the person confirms.

## 💭 Why

The owner's request of 2026-12-11 asks for packs a team can share and a project can pin ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D45](../../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), [D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). A pack of data (a workflow, an agent's instructions, rules, a catalogue) changes more often than the engine, so it must come from a source of its own, with a version that can be pinned and rolled back ([UC-F3-09](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md), [UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)). The Python entry points of [REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) stay for packages installed beside the engine.

## ☑️ Acceptance criteria

1. Given `packs` in `harness.yaml` (Proposed) that names a Git repository, a tag or version and the kind of the pack (`workflow`, `agent`, `rule`, `language` or `catalogue`, Proposed names), when the pack is fetched, then it is listed in a preview with its name, kind, version, source and the files it adds or changes, and nothing is written until the person confirms ([BR-F3-08](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
2. Given a fetched pack, when its signature is checked, then a signature that does not verify is refused and named, and an unsigned pack is installed only if the person confirms it by name in the preview (Proposed).
3. Given a pack that declares an `engine` range, when the engine is outside it, then the pack is not installed and the message names the range and the engine's version.
4. Given an installed pack, when the lock file is read, then it holds for each pack its kind, name, source, version, signature and content hash ([E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)), and a second install of the same pin gives bytes with the same hash.
5. Given a pack from a Git repository, when it is loaded, then it is data only: no code of the pack is imported or run by the engine, and the Python code of a registry entry point stays the business of [I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) (Proposed).
6. Given a pin changed back to the previous version, when the update is confirmed, then the previous content is restored, which is the rollback.
7. Given a Git source that needs credentials, when it is fetched, then it uses the person's own Git credentials and no token is written to `harness.yaml`, the lock file or a log ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
8. Given a package installed beside the engine that declares an entry point, when the registry loads, then it is found as before ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
9. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Packs installed without the person's confirmation: 0. Installs whose content hash differs from the lock file's: 0. Packs whose code the engine runs: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T2 Language packs](../../../03-technical/t02-language-packs/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md), [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md).

## 🧪 Tests

`tests/extension/registry/source/` fetches packs from a local Git repository that stands in for the source: a good pin, a bad signature, an unsigned pack, an engine out of range, a rollback, and a project with no `packs` key. Run on the three systems ([P3](../../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md), ticket T3.27).

## ❓ Open questions

None.

---

⬅️ [REQ-T01-06 The engine's code follows SimpleERP's AGENT.md](req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-08 Telemetry, opt-in and off by default](req-t01-08-telemetry-opt-in-and-off-by-default.md)
