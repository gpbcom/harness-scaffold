🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-14 MCP servers are checked before they are written

# 📌 REQ-T13-14 MCP servers are checked before they are written

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must check every MCP server entry it writes, merges or finds (from a pack, from an adoption, or the team's own in a key-managed file) for what the MCP security guidance warns about, show the exact command or address each server runs in the preview, and turn each finding into a question for the person before anything is written ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

The MCP files are among the kinds [REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) scans, but only with its generic patterns, and nothing checks a pinned version, a remote address or a tool list. Claude Code's documentation says: "Verify you trust each server before connecting it. Servers that fetch external content can expose you to prompt injection risk" (<https://code.claude.com/docs/en/mcp>). The MCP security guidance asks that the person see the exact command that will run, that local servers be limited and that scopes be least privilege (<https://modelcontextprotocol.io/specification/draft/basic/security_best_practices>), and Codex lets each server enable only the tools it names (<https://learn.chatgpt.com/docs/extend/mcp?surface=cli>). With MCP server packs ([REQ-T01-12](../../../03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md)), servers reach many projects at once.

## ☑️ Acceptance criteria

1. Given an MCP entry started by a package runner (`npx`, `uvx`, `pipx run`, `bunx`, `docker run`, Proposed list) without an exact version or image digest, when it is checked, then a finding names the server and the unpinned package.
2. Given an entry that is a remote address, when it is checked, then a finding names the host, and an address that is not `https` is a finding of its own.
3. Given an entry whose environment, headers or arguments hold a literal value that looks like a credential, when it is checked, then it is refused, as [REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) refuses a credential in a file; a reference to an environment variable passes.
4. Given an entry the scan patterns of [REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) match, or a server that fetches external content as its pack declares, when it is checked, then the finding is listed, and the latter says that the server's results reach agents as untrusted data ([REQ-T08-09](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
5. Given any server to be written, when the preview is shown, then it shows the exact command with its arguments, or the address, of each server, with its findings, and nothing is written until the person answers each finding and confirms ([BR-F3-08](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
6. Given a server whose pack lists the tools it enables, when it is written for a tool that has a per-server tool list (`enabled_tools` for Codex), then the list is written; for a tool without one, the lack is reported ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
7. Given the team's own servers in a key-managed file, when adoption or `hscaffold doctor` checks them, then the findings are listed and asked about in a terminal and reported in CI, and the team's entries are never rewritten or removed ([REQ-T07-11](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)).
8. Given an answer recorded for a finding, when the same entry is checked again unchanged, then the question is not asked again; a changed entry is checked anew.

## 📊 Measure

MCP servers written whose command or address was not shown in the preview: 0. Unanswered findings at the time of a write: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T8 Credentials and safety](../../../03-technical/t08-credentials-and-safety/README.md).

## 🧪 Tests

A fixture per finding: an unpinned `npx` server, an `http` address, a literal token in `env`, a server that fetches web pages; each found, shown with its exact command in the preview, and asked about; a token refused; `enabled_tools` written for Codex and reported as a lack elsewhere; the team's servers checked by `doctor` and left as they are. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-13 The generated files follow the vendors' published practice](req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-15 Writing Claude Code runs go through the tool's sandbox](req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)
