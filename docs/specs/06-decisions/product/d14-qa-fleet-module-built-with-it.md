🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D14 The QA fleet is a module built with Harness-Scaffold

# 📜 D14 The QA fleet is a module built with Harness-Scaffold

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The source project's QA persona fleet (`qa/`) is at phase Q0: its contracts and agent runtime exist, the rest is stubs.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **A module, built with it** | A generic QA fleet module designed from `qa/`'s design document; the source project's Q1 to Q11 are built on it |
| Port `qa/` as it grows | The source project builds first, Harness-Scaffold ports later |
| Skeleton in the first release | Structure and contracts only |

## 🔑 Choice

The QA persona fleet is a generic module of Harness-Scaffold, designed from `qa/docs/<PROJECT>-QA-FLEET.md`, and the source project's QA phases Q1 to Q11 are built on it rather than in `qa/`.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- The source project's `qa/` stops growing on its own.
- The fleet is phase P8.

## 🔗 Related

[F8 QA persona fleet](../../02-functional/f08-qa-persona-fleet/README.md)

---

⬅️ [D12 Wizard and configuration file, equal paths](d12-wizard-and-configuration-file.md) · ⬆️ [Up](README.md) · ➡️ [D15 Managed files plus overrides](d15-managed-files-plus-overrides.md)
