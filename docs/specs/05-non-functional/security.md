🏠 [Harness-Scaffold specifications](../README.md) › 📏 [Non-functional requirements](README.md) › 🔐 Security

# 🎚️ Security

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

1. **NFR-SEC-01.** Credentials for Jira, GitLab, Bitbucket and the GitHub API must be stored in the operating system's keyring (Keychain, Windows Credential Manager, Secret Service), may be overridden by environment variables in CI, and must never be written to a configuration file, a generated file or a log.
2. **NFR-SEC-02.** No output may hold a secret or a typed value: logs, reports, `PROGRESS.md`, briefs to agents, findings and run files. A log that could quote one holds the exception type name only. No token is typed in the terminal, so none is echoed or kept in the shell history.
3. **NFR-SEC-03.** An agent must never take an action reserved to a person: merge, push to a long-lived branch, release, approve a plan, remove an approval label. The guard is the adapter's, not the agent's reading.
4. **NFR-SEC-04.** Tokens must have the least privilege that the use needs, and the least-privilege token of each adapter is documented; a token that only reads settings has no write right.
5. **NFR-SEC-05.** The tool must write and remove only inside the root it was given: no path with `..`, no symbolic link followed outside the project or the scope's root, no removal of a folder that holds a file the tool did not write.
6. **NFR-SEC-06.** What reads must not run: scans, parsers, the doctor and the hook readers read files and never run project code or hook files; the planner and the reviewer have read-only tools.
7. **NFR-SEC-07.** A black-box QA runner must be isolated: non-root, ephemeral, with an egress allowlist, and holding no credential for the code's repository or registry.
8. **NFR-SEC-08.** Files that match known secret files (`.env`, key files) must be excluded from what an agent reads (Proposed, [REQ-T08-03](../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
9. **NFR-SEC-09.** What the tool downloads must be verified: the install scripts and package manifests check the checksum of every binary and refuse a mismatch; the artefacts are signed as far as [Q4](../07-questions/q4-code-signing-of-the-binaries.md) allows (Proposed: checksums and Sigstore signatures first).
10. **NFR-SEC-10.** YAML and other data files must be parsed with safe loaders only (Proposed), and the dependencies are pinned in a lock file and scanned for known vulnerabilities in CI (Proposed).

## 💭 Why

`harness.yaml` is committed and shared, so a secret in it would be published ([BR-F1-06](../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [BR-F9-06](../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)). An agent with a merge or release right could ship unreviewed code, so those actions stay a person's ([REQ-T08-04](../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [UC-F6-07](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)). A tool that installs files in many places, removes them on `uninstall` and downloads binaries is a target for path tricks and tampering ([UC-F3-06](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [UC-F3-02](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F5-05](../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)). The behaviours come from [D19](../06-decisions/technical/d19-os-keyring-and-environment-variables.md) and the pages of [T8](../03-technical/t08-credentials-and-safety/README.md) ([REQ-T08-01](../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [REQ-T08-02](../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md), [REQ-T08-03](../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [REQ-T08-05](../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).

## ☑️ Acceptance criteria

1. (NFR-SEC-01) Given a token stored with the credentials command, when it is read, then it comes from the system keyring of the platform, and no file of the project or of the user's folder holds it ([REQ-T08-01](../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [BR-F9-06](../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)).
2. (NFR-SEC-01) Given a token in the keyring and the same one in an environment variable, when a command runs in CI, then the variable wins ([REQ-T08-02](../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
3. (NFR-SEC-01) Given a `harness.yaml` that holds a field named like a credential, when it is loaded or written, then it is refused, and the value is never printed ([REQ-T01-02](../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [BR-F1-06](../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
4. (NFR-SEC-02) Given a DEBUG run of every command with a known token set, when the stdout, the stderr, the log and the written files are searched, then the token appears nowhere ([REQ-T01-04](../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), [REQ-T08-03](../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
5. (NFR-SEC-02) Given a failure whose message might quote a typed value, when it is logged, then the line holds the exception type name only (Proposed, [REQ-T08-03](../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
6. (NFR-SEC-02) Given the setup wizard, when it asks for a host, then it asks for no token and points to the credentials command ([UC-F1-03](../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md)).
7. (NFR-SEC-03) Given an agent's credential, when it tries to merge, to push to the main or development branch, to release or to remove the approval label, then the adapter refuses and logs the refusal ([REQ-T08-04](../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [UC-F6-07](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)).
8. (NFR-SEC-03) Given a plan, when no person has written the approval line, then nothing is built ([BR-F5-01](../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).
9. (NFR-SEC-04) Given each adapter, when its documentation is read, then it lists the minimal token scopes, and the read-only settings call of adoption works with read rights only ([REQ-T08-05](../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md), [UC-F2-04](../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md)).
10. (NFR-SEC-05) Given an override path with `..`, when the overrides are merged, then it is refused ([UC-F3-02](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)).
11. (NFR-SEC-05) Given a symbolic link inside the scope's root that points outside it, when `uninstall` runs, then nothing outside the root is touched, and a folder that holds a foreign file is kept ([UC-F3-06](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md)).
12. (NFR-SEC-06) Given a repository whose hook file would do harm if run, when adoption reads it, then it is read as text and never executed ([UC-F2-04](../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F2-03](../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md)).
13. (NFR-SEC-06) Given the reviewer agent, when its tools are listed, then it has no write tool ([UC-F5-06](../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [UC-F5-02](../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)).
14. (NFR-SEC-07) Given a QA run, when its runner starts, then it is non-root, ephemeral, limited to its allowlist, and holds no credential for the code's repository ([UC-F8-03](../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [BR-F8-01](../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)).
15. (NFR-SEC-08) Given a project with a `.env` file, when an agent brief is built, then the file is excluded from the agent's reading (Proposed, [UC-F2-05](../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md)).
16. (NFR-SEC-09) Given a binary whose checksum does not match, when an install script runs, then it stops and says so, and installs nothing ([REQ-T10-05](../03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md), [REQ-T10-06](../03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
17. (NFR-SEC-10) Given a dependency with a known vulnerability, when CI runs, then the job fails and names the package (Proposed).

## <a id="measure"></a>📊 Measure

Secrets found in the output, the logs and the files of a DEBUG run of every command: 0. Actions reserved to a person that an agent credential can take: 0. Files written or removed outside the given root: 0. Artefacts of a release without a checksum: 0. Known high or critical vulnerabilities in the locked dependencies at release (Proposed): 0.

## 🚦 Priority

Must for NFR-SEC-01 to NFR-SEC-06 and NFR-SEC-09. Must for NFR-SEC-07 in the QA module. Should for NFR-SEC-08 and NFR-SEC-10 (Proposed).

## 🔗 Capabilities served

[F1](../02-functional/f01-project-setup/README.md), [F2](../02-functional/f02-project-adoption/README.md), [F3](../02-functional/f03-harness-lifecycle/README.md), [F5](../02-functional/f05-tickets/README.md), [F6](../02-functional/f06-board-gitflow-and-release/README.md), [F8](../02-functional/f08-qa-persona-fleet/README.md), [F9](../02-functional/f09-team-collaboration/README.md), [T8](../03-technical/t08-credentials-and-safety/README.md), [T10](../03-technical/t10-distribution/README.md).

## 🧪 Tests

`tests/core/credential/` runs every command at DEBUG with a known token and searches every output and file for it, on the three systems, with each OS keyring or its test backend ([REQ-T08-03](../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)). Adapter tests try each reserved action with an agent credential on a stand-in host. File tests use traversal paths and symbolic links (symbolic links need a privilege on Windows, so that test uses a junction there). The install scripts are tested with a tampered binary ([P9](../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)).

## ❓ Open questions

[Q4](../07-questions/q4-code-signing-of-the-binaries.md) (code signing of the binaries), [Q11](../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits of agent runs).

---

⬅️ [Reliability and repeatability](reliability-and-repeatability.md) · ⬆️ [Up](README.md) · ➡️ [Privacy](privacy.md)
