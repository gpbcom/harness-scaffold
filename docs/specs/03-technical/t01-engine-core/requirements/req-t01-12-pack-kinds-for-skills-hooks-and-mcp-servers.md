🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-12 Pack kinds for skills, hooks and MCP servers

# 📌 REQ-T01-12 Pack kinds for skills, hooks and MCP servers

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must install three more kinds of data pack through the mechanism of [REQ-T01-07](req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): `skill`, `hook` and `mcp-server` (Proposed names), each tool-neutral data that every adapter renders into its own tool's files, scanned before it is written, so that a company ships "our deploy skill, our security hook, our Sentry MCP server" once for every AI coding tool its projects use ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

The pack kinds are `workflow`, `agent`, `rule`, `language` and `catalogue`. D43 says an agent pack holds agent instructions and does not say whether it holds skills, so a company's skills, hooks and MCP servers have no pack kind and are copied by hand into each project and each tool's folder. The agent pack stays agents only. Step kinds stay code (D43): none of these kinds adds a step, and a hook pack cannot remove a control of the person.

## ☑️ Acceptance criteria

1. Given the pack kinds, when they are listed ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md), [E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)), then they hold `skill`, `hook` and `mcp-server` beside the five of today, each versioned, signed, pinned in `harness.yaml` under `packs` and in the lock.
2. Given a skill pack, when it is read, then each skill is a folder in the Agent Skills layout (`SKILL.md` with `name` and `description`, Markdown only, Proposed), and each chosen adapter writes it into its tool's skills folder ([REQ-T13-09](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)) as a managed file of the manifest, with the pack's version and hash.
3. Given a hook pack, when it is read, then each hook names a generic event (before a tool, after an edit, at the end of an agent, at session start, Proposed list), a matcher of generic tools, the command it runs, which must already be installed on the machine, and its time-out; each adapter writes it into its tool's hook surface, after the harness's own guards, and a tool that has no surface for that event is a reported lack ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
4. Given an MCP server pack, when it is read, then each server has a name, either a command with its arguments and a pinned version or a remote URL, the names of the environment variables it reads (never their values) and, optionally, the tools it enables; each adapter merges it into its tool's MCP file key by key ([REQ-T07-11](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)), with its tool list where the tool has one, and it is checked by [REQ-T13-14](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md).
5. Given any of these packs, when it is installed or updated, then every skill, hook and server is scanned for the commands it runs, the network it reaches and the secrets it holds ([REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)), the findings are shown in the preview and asked about, and nothing is written until the person confirms.
6. Given a pack that carries a script, a binary, or a file outside the layout of its kind, when it is read, then it is refused and the file named: these packs are data, and no code of a pack is imported or run by the engine (Proposed, as [REQ-T01-07](req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) says).
7. Given a hook that would replace, disable or run before one of the harness's guards, or a skill or server named like one of the harness's, when the pack is read, then it is refused and names the clash ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
8. Given a skill, hook or server pack that names a provider, a tool or a model, when `workflow check` or `pack add` reads it, then it is refused as a workflow pack is ([BR-F5-13](../../../02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).

## 📊 Measure

Skills, hooks and servers of a pack written without a scan, or for one tool only when several are chosen: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md).

## 🧪 Tests

A local Git repository per kind with a signed tag: a skill rendered for every adapter, a hook written after the guards and reported where the tool lacks the event, a server merged into every MCP file; a pack with a script refused; a hook that replaces a guard refused; a hook that reaches the network asked about in the preview. `tests/contract/ai/` renders each kind on every adapter. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T01-11 The pack index and pack licences](req-t01-11-the-pack-index-and-pack-licences.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-13 A company level, by source](req-t01-13-a-company-level-by-source.md)
