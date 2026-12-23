🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D5 Git hosts of the first release

# 📜 D5 Git hosts of the first release

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

Teams use different Git hosts; the harness needs pull requests, labels, automerge, CI status and branch protection from them.

## ⚖️ Options

The owner could pick any of GitHub, GitLab, Bitbucket and plain Git for the first release, the others staying a documented adapter interface.

## 🔑 Choice

The first release supports GitHub, GitLab, Bitbucket and plain Git.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Four Git host adapters, and one CI pipeline per host, in P4.
- Plain Git runs with the hosting features off.

## 🔗 Related

[T3 Git host adapters](../../03-technical/t03-git-host-adapters/README.md)

---

⬅️ [D3 Language packs](d3-language-packs.md) · ⬆️ [Up](README.md) · ➡️ [D6 Project-management tools of the first release](d6-project-management-tools-of-the-first-release.md)
