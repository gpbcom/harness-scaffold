🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🔍 F2 Project adoption

# 🧩 F2 Project adoption

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P7, and P9 for E9.12 and E9.13, of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

A maintainer brings an existing project under the harness with `hscaffold adopt`. The tool scans the project, extracts the rules it already has from four sources (the AI coding tool instructions, the linter and formatter configuration, CI and hooks, and the conventions an agent infers from the code), proposes them as rules with their sources and enforcers, and installs the harness once the maintainer has confirmed them.

## 🧺 Scope

- **Scan:** languages, package managers, Git host, CI, the instruction, settings and hook files of every AI coding tool, a ticket harness and specifications if any, each harness and layout recognised by its profile.
- **Extraction:** one proposed rule per instruction, enforced setting or check found, each citing its file and line.
- **Inference:** conventions the code follows without a written rule, proposed by a read-only agent as "(Proposed)".
- **Review:** the maintainer confirms, edits or rejects each proposed rule.
- **Import (V2):** a project specified with BMAD, OpenSpec or any other method described by a spec profile imported into the specifications, every source ID kept as an alias.
- **Conversion:** the specifications a project already has, in any layout its spec profile describes, rewritten in the engine's format, every ID and sentence kept ([UC-F2-09](use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md)).
- **Open tickets:** those of any ticket harness, read through its harness profile, carried over at the step they reached ([UC-F2-10](use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), [BR-F2-09](business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)).
- **Profiles:** a harness or a layout no built-in profile describes drafted by a read-only agent and confirmed by the person before anything reads it ([UC-F2-11](use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md), [BR-F2-10](business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md)).
- **Installation:** the harness installed beside what exists, every replaced file backed up first.

## 👤 Personas

[U03 Maintainer of an existing project](../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01 Team lead](../../01-users/personas/u01-team-lead.md).

## 🚫 Out of scope

- Specifying the existing code: F4 (retro-specs).
- An empty project: F1.

## ⚙️ Technical capabilities used

- [⚙️ T2 Language packs](../../03-technical/t02-language-packs/README.md)
- [⚙️ T3 Git host adapters](../../03-technical/t03-git-host-adapters/README.md)
- [⚙️ T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)
- [⚙️ T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)
- [⚙️ T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md)

## 📜 Decisions

[D11](../../06-decisions/product/d11-adopt-extracts-from-four-sources.md), [D46](../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md), [D69](../../06-decisions/product/d69-a-seamless-move-of-simpleerp-onto-the-engine.md), [D70](../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | ✅ |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |

---

⬅️ [F1 Project setup](../f01-project-setup/README.md) · ⬆️ [Up](../README.md) · ➡️ [F3 Harness lifecycle](../f03-harness-lifecycle/README.md)
