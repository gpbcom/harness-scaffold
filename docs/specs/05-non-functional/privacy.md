🏠 [Harness-Scaffold specifications](../README.md) › 📏 [Non-functional requirements](README.md) › 🕶️ Privacy

# 🎚️ Privacy

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

1. **NFR-PRIV-01.** `hscaffold` must send no telemetry and no usage data of any kind (Proposed, [Q5](../07-questions/q5-telemetry.md)). It makes only the network calls that a command exists to make: to the project's Git host, its project-management tool, the AI coding tool the project chose, and the install channels.
2. **NFR-PRIV-02.** Source code and instruction text must leave the machine only through the AI coding tool that the maintainer chose, and the screen that starts such a step must say so and name the tool.
3. **NFR-PRIV-03.** The steps that read a project must be local and offline: the scan, the parsers, the checks, the preview, the doctor, the specification checks and the measures make no network call.
4. **NFR-PRIV-04.** The tool must collect no personal data: it asks for none, and the person's name appears only as the name that Git or the credential store already holds, in approval events and board items.
5. **NFR-PRIV-05.** What the tool uploads or files must be redacted first: findings, reports and board items hold no secret, no prompt text and no copy of the code, and cite items and pages by name and ID.
6. **NFR-PRIV-06.** A generated file must hold no timestamp, user name or absolute path of the machine that wrote it (Proposed).
7. **NFR-PRIV-07.** A personal preference (a colour, a CPU limit) and a credential must live in the person's own account, never in the shared `harness.yaml`; a global install names no repository.

## 💭 Why

A developer tool that phones home loses trust ([Q5](../07-questions/q5-telemetry.md)), and the tool reads the most sensitive thing a team has, its source code. Teams need to know exactly where code goes: nowhere but to the AI tool they picked ([UC-F2-05](../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [UC-F4-04](../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)). Shared files that carry a personal name, a path or a timestamp would leak the author's machine and break repeatable output ([BR-F9-06](../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [UC-F1-07](../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)).

## ☑️ Acceptance criteria

1. (NFR-PRIV-01) Given the engine run with the network traced, when every command that needs no host or tool runs, then no connection is opened ([UC-F3-04](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), [UC-F4-03](../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F7-02](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md)).
2. (NFR-PRIV-01) Given a release, when its source and dependencies are searched, then no telemetry call or analytics library is found (Proposed, [Q5](../07-questions/q5-telemetry.md)).
3. (NFR-PRIV-02) Given the adoption step that asks an agent to infer rules, when it starts, then its screen says that source code is sent to the named AI coding tool, and asks the person to confirm ([UC-F2-05](../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [S-F2-01](../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md)).
4. (NFR-PRIV-02) Given the reading of instruction files, when it runs, then no instruction text leaves the machine ([UC-F2-02](../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)).
5. (NFR-PRIV-03) Given a machine with no network, when the scan, the preview, the drift check, the doctor and the specification checks run, then they succeed ([UC-F2-01](../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F3-01](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-05](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)).
6. (NFR-PRIV-04) Given the setup wizard and the forms of [UC-F6-07](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), when their questions are listed, then none asks for personal data, and the issue form says to mask logs and screenshots.
7. (NFR-PRIV-05) Given a QA finding that quotes a token, when it is filed, then the token is redacted before any upload ([UC-F8-04](../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [UC-F8-05](../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [BR-F8-05](../02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).
8. (NFR-PRIV-05) Given a specification page written by an agent, when it is read, then it holds no secret and no copy of the code ([UC-F4-07](../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)).
9. (NFR-PRIV-06) Given two runs of the same generation by two people on two machines, when the files are compared, then no user name, absolute path or timestamp differs, because none is written (Proposed, [UC-F1-07](../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)).
10. (NFR-PRIV-07) Given a shared `harness.yaml`, when a personal setting is written, then it goes to the personal file and not to the shared one ([BR-F9-06](../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [BR-F3-05](../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).

## <a id="measure"></a>📊 Measure

Network connections opened by a command that needs none: 0. Telemetry calls (Proposed): 0. Generated files that hold a user name, an absolute path or a timestamp (Proposed): 0. Personal data fields in the forms and screens: 0.

## 🚦 Priority

Must for NFR-PRIV-02 to NFR-PRIV-05 and NFR-PRIV-07. Must for NFR-PRIV-01 once [Q5](../07-questions/q5-telemetry.md) is answered as proposed. Should for NFR-PRIV-06.

## 🔗 Capabilities served

[F1](../02-functional/f01-project-setup/README.md), [F2](../02-functional/f02-project-adoption/README.md), [F3](../02-functional/f03-harness-lifecycle/README.md), [F4](../02-functional/f04-specifications/README.md), [F6](../02-functional/f06-board-gitflow-and-release/README.md), [F8](../02-functional/f08-qa-persona-fleet/README.md), [F9](../02-functional/f09-team-collaboration/README.md), [T8](../03-technical/t08-credentials-and-safety/README.md).

## 🧪 Tests

A test runs each offline command in a network-denied environment on the three systems. A scan of the source and the lock file looks for telemetry libraries (Proposed). Golden-file tests compare generated folders made under different user names and paths. A redaction test files a finding with a planted token on a stand-in tool.

## ❓ Open questions

[Q5](../07-questions/q5-telemetry.md) (telemetry: the proposal is none).

---

⬅️ [Security](security.md) · ⬆️ [Up](README.md) · ➡️ [Accessibility](accessibility.md)
