🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 📦 [Distribution and documentation](README.md) › 📜 D51 The repository goes public once P5 is done

# 📜 D51 The repository goes public once P5 is done

**Status:** ✅ decided by the owner on 2026-12-11

## 🗺️ Context

The repository is private ([D4](../vision/d4-new-github-repository.md)). Maturity and community, the two aspects of the benchmark that cannot be built ([D46](../vision/d46-scope-of-v2-and-the-head-to-head.md)), grow only in the open. The owner had to say when the repository opens.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Once P5 is done and the engine runs its own tickets** | Community and maturity start growing before 1.0, on an engine that has proved itself on its own work |
| At 1.0, with the head-to-head published at the same time | A complete first impression, but the two aspects start growing last |
| Now | The earliest start, but the engine cannot run its tickets yet |

## 🔑 Choice

The repository goes public once P5 is done, when the engine runs its own tickets and the bootstrap harness is on its way out ([D34](../technical/d34-bootstrap-harness-copied-from-simpleerp.md)).

## 🖋️ Decided by

The owner, on 2026-12-11, accepting the recommended option.

## 🌱 Consequences

- [🛣️ P5](../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) ends with the repository ready to open (Proposed): licence ([D8](../vision/d8-apache-2-licence.md)), description and topics ([D31](d31-repository-description-and-topics.md)), and documentation.
- The head-to-head is published with 1.0, after the repository is open ([REQ-T11-06](../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)).
- Telemetry stays off by default ([D50](../product/d50-telemetry-opt-in-and-off-by-default.md)).
- It rules out opening the repository before the engine runs its own tickets.

## 🔗 Related

[D4 A new GitHub repository](../vision/d4-new-github-repository.md), [D46](../vision/d46-scope-of-v2-and-the-head-to-head.md), [D17 Install channels](d17-install-channels.md)

---

⬅️ [D31 Repository description and topics, battle tested on the source project](d31-repository-description-and-topics.md) · ⬆️ [Up](README.md) · ➡️ [D64 Promotion](d64-promotion.md)
