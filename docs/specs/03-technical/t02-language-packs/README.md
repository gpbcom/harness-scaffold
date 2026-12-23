🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › 🧩 T2 Language packs

# ⚙️ T2 Language packs

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P2 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

Everything the harness knows of one language lives in its pack (D3): the skeleton, the toolchain commands (install, format, lint, type check, test), the rules and convention tests, the agents' instructions, the hook commands, the CI steps and the retro-spec scanners. Python and TypeScript ship first, each with its toolchains, the one of each chosen pack asked by the wizard (D39, superseding D22); Go and Rust come by adding a pack, and a generic pack takes the commands of any language from `harness.yaml` ([REQ-T02-06](../../03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)).

## 🔗 Used by

[F1 Project setup](../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../02-functional/f02-project-adoption/README.md), [F4 Specifications](../../02-functional/f04-specifications/README.md), [F5 Tickets](../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../02-functional/f07-rules-and-enforcement/README.md)

## 📜 Decisions

[D3](../../06-decisions/product/d3-language-packs.md), [D22](../../06-decisions/product/d22-one-default-toolchain-per-pack.md), [D39](../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [D45](../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | 🔄 |
| 🔌 |  | [Interfaces](interfaces/README.md) | 🔄 |

---

⬅️ [T1 Engine core](../t01-engine-core/README.md) · ⬆️ [Up](../README.md) · ➡️ [T3 Git host adapters](../t03-git-host-adapters/README.md)
