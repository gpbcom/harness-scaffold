🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-11 The pack index and pack licences

# 📌 REQ-T01-11 The pack index and pack licences

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

"The engine's registry" of data packs that [REQ-T01-07](req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) and [UC-F3-09](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md) resolve a name through must be a **pack index**: one file in a Git repository, signed by a Git tag, that maps each pack name to its source; and every pack manifest may state its `licence` and `homepage` (Proposed names), which the engine shows in the preview and records in the lock, and never enforces ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

The rule pack command and `pack add` accept "a registry name", but no page says where that index lives, who may publish to it, how a name is reserved or how a pack is withdrawn. A pack has no licence field, so a person installs a pack without seeing on what terms. The owner decided that paid distribution stays the seller's private Git repository, whose access is the product: the engine shows and records a licence, and never checks an entitlement. [D8](../../../06-decisions/vision/d8-apache-2-licence.md) lets a separate pack carry any licence.

## ☑️ Acceptance criteria

1. Given the key `packs.index` (Proposed), a list of Git URLs each with a pinned tag, when a pack is named without a URL, then the name is resolved in those indexes in order, and the first one that holds it wins; the index file and its tag are recorded in the lock beside the pin ([E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)).
2. Given no `packs.index`, when a pack is named without a URL, then the command refuses, names the key and the URL form, and writes nothing. The engine ships no default index until its maintainers publish one (Proposed).
3. Given an index, when it is read, then each entry holds the pack's `name` (kebab-case, unique in the index), its `kind`, its `source` (a Git URL), its `owner`, and optionally `licence`, `homepage` and `withdrawn` with a reason; an index whose tag does not verify against the person's Git trust is refused as an unsigned pack is ([REQ-T01-07](req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)).
4. Given an index, when a name is published, then that is a pull request to the index's repository, reviewed by its maintainers: a name is reserved by the first merged entry, and the engine itself never writes to an index.
5. Given an entry marked `withdrawn`, when `pack add` resolves it, then it is refused with the reason; when `hscaffold doctor` runs on a project that pinned it, then it warns with the reason and changes nothing.
6. Given a pack whose manifest states `licence` (an SPDX identifier, or `proprietary` with a URL to its terms, Proposed) and `homepage`, when the preview of `pack add` or `pack update` is shown, then both are shown with the source, and the lock records the licence; a pack that states none is shown as `licence: not stated`.
7. Given a pack whose licence changed between two versions, when `pack update` shows its preview, then the change is shown and asked about, as any other change ([BR-F3-08](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
8. Given a pack in a private repository, when it is fetched, then the person's own Git credentials are used, as today, and the engine never stores, checks or reports an entitlement.

## 📊 Measure

Packs installed without their licence, or `not stated`, shown in the preview: 0. Names resolved from an index that did not verify: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T1 Engine core](../README.md).

## 🧪 Tests

`tests/extension/registry/` builds two local Git indexes with signed tags: a name resolved from the first, a name found only in the second, an unsigned index refused, a withdrawn entry refused and warned about, a pack with and without a licence shown in the preview and recorded in the lock, a licence change between two versions asked about. On Windows, macOS and Linux.

## ❓ Open questions

None. Whether the maintainers publish an engine index, and where, is their choice; nothing in the engine depends on it.

---

⬅️ [REQ-T01-10 Every class that does network input and output, or starts a thread or a process, is a runnable, in `src/` and `packaging/`](req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-12 Pack kinds for skills, hooks and MCP servers](req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md)
