🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-01 One interface for every Git host

# 📌 REQ-T03-01 One interface for every Git host

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must reach a Git host only through one interface, [I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), that every host implements, and every adapter must pass one contract test suite that fails by name on any operation it lacks.

## 💭 Why

[D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md) chose four hosts for the first release and a documented interface for the others. The tickets, the board and the release call the host through the interface, so a new host changes no caller ([U07](../../../01-users/personas/u07-adapter-contributor.md)). SimpleERP's harness calls `gh` directly, which the engine generalises.

## ☑️ Acceptance criteria

1. Given the interface, when it is read, then it covers branches, pull requests, labels, automerge, CI status, branch protection, issue forms, the CI pipeline file, workflows and the account behind a credential ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)).
2. Given an adapter that lacks an operation, when the contract suite runs, then it fails and names the operation and the adapter.
3. Given a stand-in adapter registered through an entry point, when the registry loads, then it is found and passes the suite ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
4. Given a host that has no equivalent of an operation, when the engine calls it, then the adapter returns a reported degradation that says what was not done and why, and the engine tells the person once; it is never dropped silently ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) does the same for AI coding tools).
5. Given an operation that only a person may do (merge, push to a long-lived branch, release, approve, set branch protection), when the interface is read, then it is marked reserved, apart from the calls an agent may make ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
6. Given any adapter, when it calls its host, then it reads its credential through the store ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)), and an error names the credential and never its value ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
7. Given a caller, when it is read, then it names no host: it asks the registry for `git.host` of `harness.yaml`.

## 📊 Measure

Operations of the interface covered by the contract suite: 100 %. Host names in the code of the callers (`module/`): 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5](../../../02-functional/f05-tickets/README.md) (the pull request of each ticket), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (GitFlow, branches, release), [F2](../../../02-functional/f02-project-adoption/README.md) (what the host enforces), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the QA fleet's pull requests), [F9](../../../02-functional/f09-team-collaboration/README.md) (accounts and approvals).

## 🧪 Tests

`tests/contract/` holds the suite and runs it against a stand-in, a recorded API per host and a local bare repository for plain Git. Run on Windows, macOS and Linux ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.02). The suite lives beside the one of [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [REQ-T03-02 GitHub](req-t03-02-github.md)
