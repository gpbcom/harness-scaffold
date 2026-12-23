🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-04 Technical documentation

# 📌 REQ-T11-04 Technical documentation

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must have technical documentation in `docs/technical/` that describes the architecture, the engine and every interface that a pack or an adapter implements, with the data they exchange, in step with the code.

## 💭 Why

[U07](../../../01-users/personas/u07-adapter-contributor.md) writes packs and adapters from this documentation, and the maintainers of the engine need it to change the engine safely. The interfaces are specified in this specification; the technical documentation is the version that ships with the tool and the site.

## ☑️ Acceptance criteria

1. Given `docs/technical/`, when it is read, then it holds: the architecture (the engine, the packs, the adapters, the managed files and the orchestrator, with a Mermaid diagram), the layout of the repository, the configuration `harness.yaml`, and the coding rules the code follows ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
2. Given each interface ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), [I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md), [I-T12-01](../../../03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)), when the documentation is read, then each has a page with its operations, its models, its errors and its contract tests, and the page's text agrees with the code's signatures.
3. Given the code of an interface, when its signature changes, then a test fails until the page is updated (Proposed: the page lists the signatures and a test compares them).
4. Given the documentation, when it names a file or a class, then it exists, and every relative link resolves.
5. Given the documentation, when it describes how a pack or an adapter registers, then it names the entry-point group and shows a working example ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
6. Given the documentation, when it is published, then it is part of the site of [REQ-T11-02](../../../03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md).

## 📊 Measure

Interfaces with a documented page: all of those listed in criterion 2. Signatures that differ between page and code: 0. Links that do not resolve: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T11 Documentation](../../../03-technical/t11-documentation/README.md) is the capability. It serves [F1 Project setup](../../../02-functional/f01-project-setup/README.md) to [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) indirectly, and the authors of packs and adapters ([U07](../../../01-users/personas/u07-adapter-contributor.md)) directly.

## 🧪 Tests

- A test that reads the signatures from the pages and compares them with the abstract classes of the code.
- The link check of [REQ-T11-02](../../../03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md).
- A review by an adapter contributor of the first version of the page of each interface (T9.09).

## ❓ Open questions

None.

---

⬅️ [REQ-T11-03 User manual](req-t11-03-user-manual.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T11-05 Guides to write a language pack or an adapter](req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md)
