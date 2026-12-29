🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 📦 [Distribution and documentation](README.md) › 📜 D65 The first published release is 1.0.0, with every P9 epic

# 📜 D65 The first published release is 1.0.0, with every P9 epic

**Status:** ✅ decided by the owner on 2026-12-29

## 🗺️ Context

T9.12 prepared the 1.0 release: the version, the head-to-head published with it and the release flow of
[UC-F6-06](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md). No tag and no
release were made, so no version of the engine has been published. On 2026-12-29 the owner added four epics to
[🛣️ P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md): the agent calls
([D59](../technical/d59-one-path-for-every-one-off-agent-call.md)), the desktop apps
([D60](../product/d60-claude-desktop-and-chatgpt-desktop.md)), extensibility, the bootstrap harness's improvements and
the optional releases ([D61](../product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md),
[D62](../product/d62-optional-releases-defined-in-the-roadmap.md),
[D63](../technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)), and promotion
([D64](d64-promotion.md)). One of them makes the adapters' methods asynchronous, which changes the interface that a
third-party adapter implements ([I-T03-01](../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md),
[I-T04-01](../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)).
The owner had to say which version is published, and when.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **1.0.0 once every P9 epic is merged** | The first published version holds everything, and no published interface ever breaks. The release waits for the four epics |
| 1.0.0 now, as T9.12 prepared it, then 2.0.0 for the epics | A release sooner, but the asynchronous adapters break the interface of a published version at once, which semantic versioning makes a major version |
| 1.0.0 now, then 1.1.0 | A release sooner, but a minor version would break third-party adapters, against semantic versioning |

## 🔑 Choice

The first published release is **1.0.0**, made by the release flow of
[UC-F6-06](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) once every
ticket of P9 is merged, the four epics of 2026-12-29 included.

## 🖋️ Decided by

The owner, on 2026-12-29, accepting the recommended option.

## 🌱 Consequences

- The last ticket of [🛣️ P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md) publishes 1.0.0. It
  waits for every other ticket of P9, updates the changelog and the release notes that T9.12 prepared, runs the
  head-to-head again ([REQ-T11-06](../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
  and starts the release flow, whose acceptance is that of T9.12.
- Until then no tag is made, and no channel of [D17](d17-install-channels.md) publishes anything.
- The interfaces of [I-T03-01](../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
  and [I-T04-01](../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
  may change before 1.0.0 without a major version, since nothing was published.
- It rules out publishing any version before P9 is done.

## 🔗 Related

[D17 Install channels](d17-install-channels.md), [D18 MkDocs Material documentation site](d18-mkdocs-material-site.md),
[D46](../vision/d46-scope-of-v2-and-the-head-to-head.md), [D51 The repository goes public once P5 is done](d51-the-repository-goes-public-once-p5-is-done.md),
[UC-F6-06](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)

---

⬅️ [D64 Promotion](d64-promotion.md) · ⬆️ [Up](README.md)
