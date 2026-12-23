🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D50 Telemetry, opt-in and off by default

# 📜 D50 Telemetry, opt-in and off by default

**Status:** ✅ decided by the owner on 2026-12-11, answering [Q5](../../07-questions/q5-telemetry.md)

## 🗺️ Context

[Q5](../../07-questions/q5-telemetry.md) asked whether `hscaffold` sends any usage data, and proposed none. Usage figures would feed the head-to-head of [D46](../vision/d46-scope-of-v2-and-the-head-to-head.md) and the upkeep of the adapters, which chase moving vendors, but a developer tool that phones home loses trust.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Opt-in, off by default, counting only commands and outcomes** | The figures a comparison needs, from those who agree. Nothing is sent otherwise |
| None | No data, no risk, and no figures |
| On by default, with an opt-out | The most data, and the least trust |

## 🔑 Choice

Telemetry is **off unless the person turns it on**. When on, it counts only commands and their outcomes (which command, success or failure, the adapters in use), and **never code, a path, a name or any content**. It serves the head-to-head and the adapters' upkeep. A project that never turns it on sends nothing, so today's behaviour is unchanged ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🖋️ Decided by

The owner, on 2026-12-11, accepting the recommended option.

## 🌱 Consequences

- [❓ Q5](../../07-questions/q5-telemetry.md) is answered.
- [📌 REQ-T01-08](../../03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) requires it, and T9.14 of [P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md) builds it.
- It rules out any telemetry that is on by default, and any datum that is not a command count or an outcome.

## 🔗 Related

[Q5 Telemetry](../../07-questions/q5-telemetry.md), [D46](../vision/d46-scope-of-v2-and-the-head-to-head.md), [T1 Engine core](../../03-technical/t01-engine-core/README.md)

---

⬅️ [D49 Nothing is written without the person's approval, nor into the engine's own repository](d49-nothing-written-without-the-person-s-approval.md) · ⬆️ [Up](README.md) · ➡️ [D52 Tickets that share only mergeable files run at once](d52-tickets-that-share-only-mergeable-files-run-at-once.md)
