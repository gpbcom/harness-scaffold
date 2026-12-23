🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D12 Wizard and configuration file, equal paths

# 📜 D12 Wizard and configuration file, equal paths

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The setup must be guided for people and repeatable in CI.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| Guided wizard | rich prompts, a summary, then progress bars; answers saved for replay |
| Configuration file first | `harness.yaml` written by hand, then applied with no question |
| **Both, the wizard writes the file** | The wizard saves `harness.yaml`, and `init --config harness.yaml` is an equal, documented path |

## 🔑 Choice

The wizard writes `harness.yaml`, and `hscaffold init --config harness.yaml` replays the same setup with no question.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Every wizard question has its `harness.yaml` key.
- Non-interactive mode asks nothing ([T9](../../03-technical/t09-terminal-experience/README.md)).

## 🔗 Related

[F1 Project setup](../../02-functional/f01-project-setup/README.md)

---

⬅️ [D11 `adopt` extracts the rules from four sources](d11-adopt-extracts-from-four-sources.md) · ⬆️ [Up](README.md) · ➡️ [D14 The QA fleet is a module built with Harness-Scaffold](d14-qa-fleet-module-built-with-it.md)
