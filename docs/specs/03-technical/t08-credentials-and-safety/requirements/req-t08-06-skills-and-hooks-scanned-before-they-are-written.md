🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🔐 [T8 Credentials and safety](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T08-06 Skills and hooks scanned before they are written

# 📌 REQ-T08-06 Skills and hooks scanned before they are written

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must scan every skill and hook it generates or imports for the commands it runs, the network access it makes and the secrets it holds, before it is written, and must turn each finding into a clarification question for the person.

## 💭 Why

A skill or a hook is code an agent or a tool runs with the person's rights. The benchmark of BMAD and OpenSpec (2026-12-03) found a rival that scans a skill at install ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) wants a check to ask and never to refuse.

## ☑️ Acceptance criteria

1. Given a generated or imported skill or hook, when it is about to be written, then it is scanned for the commands it runs, for network access and for secrets.
2. Given a finding, when it is shown, then it names the file, the line and what looks fishy, and offers the options with the recommended one first, in the preview ([S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)).
3. Given no terminal, when a finding is raised, then it is printed as a warning in the report, and the exit code is unchanged.
4. Given the person's answer, when it is applied, then it is applied only with their approval ([BR-F3-08](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
5. Given the skills and hooks the engine ships, when the scan runs on them, then it finds nothing it has not listed as accepted in its tests.
6. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Skills and hooks written without a scan: 0. Scan findings that refuse a write on their own: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md), [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md).

## 🧪 Tests

`tests/engine/managed/generation/scan/` scans sample skills and hooks with a risky command, a network call and a secret, with and without a terminal, on the three systems ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.16).

## ❓ Open questions

None.

---

⬅️ [REQ-T08-05 Least-privilege tokens documented per adapter](req-t08-05-least-privilege-tokens-documented-per-adapter.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T08-07 An agent never confirms a write for the person](req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)
