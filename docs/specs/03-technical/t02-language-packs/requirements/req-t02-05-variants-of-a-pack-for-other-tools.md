🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T02-05 Variants of a pack for other tools

# 📌 REQ-T02-05 Variants of a pack for other tools

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Statement

The pack format should allow a pack to offer variants of its toolchain (Poetry or npm instead of uv or pnpm, Jest instead of Vitest), selected in `harness.yaml`, without building any variant in the first release.

## Why

[D22](../../../06-decisions/product/d22-one-default-toolchain-per-pack.md) chose one default toolchain per pack and said the format allows variants later. A format that cannot hold a variant would force a change of the interface when the first one is added.

## Acceptance criteria

1. Given the pack interface, when a pack is read, then it declares its default toolchain under a name (`default`) and may declare others under other names, each with its five commands.
2. Given a pack with only the default, when `harness.yaml` names no variant, then the default is used and nothing is asked.
3. Given a test pack with two toolchains, when `harness.yaml` selects the second, then the engine runs the second's commands and generates its files (Proposed: a `languages` entry is a pack id, as in E-F1-01, or `{id, toolchain}` to pick a variant, the default toolchain otherwise).
4. Given a variant name the pack does not declare, when the file is loaded, then it is refused with the declared names ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
5. Given the first release, when `hscaffold init` runs, then the wizard offers no variant and the Python and TypeScript packs declare `default` only.

## Measure

Variants built in the first release: 0. Contract tests for the declaration of a variant: 1 fake pack with two toolchains.

## Priority

Could (the format only; no variant is built).

## Capabilities served

[T2](../../../03-technical/t02-language-packs/README.md), [F1](../../../02-functional/f01-project-setup/README.md), [F3](../../../02-functional/f03-harness-lifecycle/README.md) (adding a variant later is an upgrade).

## Tests

`tests/contracts/` runs the suite on a fake pack with two toolchains and on a pack with one. Run on the three systems; planned for a later release ([P2](../../../00-vision/roadmap/phases/03-p2-language-packs-and-init.md) closes the format).

## Open questions

None.

---

⬅️ [REQ-T02-04 Several packs in one repository](req-t02-04-several-packs-in-one-repository.md) · ⬆️ [Up](README.md)
