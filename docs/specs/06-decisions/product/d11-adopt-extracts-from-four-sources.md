🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D11 `adopt` extracts the rules from four sources

# 📜 D11 `adopt` extracts the rules from four sources

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

An existing project already has rules, written or enforced; adopting it must keep them.

## ⚖️ Options

The owner could pick any of the AI coding tool instructions, the linter and formatter configuration, CI and hooks, and code conventions inferred by an AI agent.

## 🔑 Choice

`hscaffold adopt` extracts rules from all four sources: AI coding tool instructions, linter and formatter configuration, CI and hooks, and conventions an agent infers from the code, proposed as "(Proposed)" for the team to confirm.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Every extracted rule cites its source; inferred ones wait for confirmation.

## 🔗 Related

[F2 Project adoption](../../02-functional/f02-project-adoption/README.md)

---

⬅️ [D10 `init` creates the harness and the project skeleton](d10-init-creates-the-harness-and-the-skeleton.md) · ⬆️ [Up](README.md) · ➡️ [D12 Wizard and configuration file, equal paths](d12-wizard-and-configuration-file.md)
