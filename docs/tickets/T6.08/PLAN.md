# 🎫 T6.08: People and their approval roles

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F9-01](../../specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md)
- [🗃️ E-F9-02](../../specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md)
- [📌 REQ-T03-07](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)
- [🔀 FL-F9-02](../../specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md)
- [📝 UC-F9-02](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md)
- [📝 UC-F9-08](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)
- [📜 D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📝 UC-F9-01 Name the people of the project and their roles](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)
- [🗃️ E-F9-05 Personal settings](../../specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)
- [📏 BR-F9-05 The shared configuration changes only through a pull request](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)
- [📏 BR-F9-06 Each person keeps their own credentials and personal settings](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)
- [📜 D27 Several people work on one project with the tool](../../specs/06-decisions/product/d27-several-people-work-with-the-tool.md)
- [🐙 GitHub adapter](../../technical/adapters/github.md#capabilities)
- [🦊 GitLab adapter](../../technical/adapters/gitlab.md#what-hscaffold-doctor-reports)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T6.08 adds the people of the project and their approval roles. harness.yaml gets an optional `team` section (team.people, team.roles, team.approvers), validated when it is read, and a refusal names the file and the line. Personal settings hold only team.me, outside the repository. The Git host adapters give the verified account: in a CI run they fall back to the verified actor, and plain Git uses the handle the person stated, never git config. `hscaffold whoami [--set <handle>]` shows or records who the person is. `hscaffold doctor` gets a Team section that lists each person with their roles, the approvals nobody may give and the person behind the credential. The plan has 18 tasks: 7 test-writer tasks in wave 1, then 8 implementer tasks from the models up to the command, then 3 doc-writer tasks for the READMEs, their graphs and the GitHub adapter page. The start rule makes the ticket wait for T5.28 and T5.07, which hold READMEs that TKT-29 requires it to update.

## 🧐 Assumptions

- The key names of the configuration (`team.people`, `team.roles`, `team.approvers`, `team.me`) and the command `hscaffold whoami --set` are Proposed in the specifications; the ticket sets them as the roadmap row says.
- The `hscaffold team add`, `remove`, `list` and `init` commands of [UC-F9-01](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md) are Proposed and are not named in the roadmap row, so they are not built here; the people are edited in the configuration.
- The roadmap row lists `src/hscaffold/command/whoami.py`, while the use cases write `hscaffold team whoami` (Proposed); the roadmap row is followed.
- No design page of `docs/technical/` describes the people model; the adapter pages above are the closest ones, and the requirement and entities carry the rules.
- The roadmap row lists no Bitbucket page under `docs/technical/`; the Bitbucket reader follows REQ-T03-07 alone.
- File locks: K17, K18 and K19 own files that open tickets hold. T5.28 holds the README.md and .graphify/ of src/hscaffold/core/config, src/hscaffold/module/lifecycle, src/hscaffold/extension/adapter/git/github and src/hscaffold/extension/adapter/git/gitlab, and T5.07 holds those of src/hscaffold/command. This cannot be planned around: the roadmap row puts the code in these folders, and TKT-29 and check_plan.py want one task to own each README and its graph. The start rule (TKT-16) therefore makes T6.08 wait until T5.28 and T5.07 are merged.
- The configuration keys are the Proposed ones: team.people, team.roles (a list of {name, description, take-over}), team.approvers.{plan, push, release} in harness.yaml, and team.me in the personal settings. The whole team section is optional, and without it the engine behaves as for one person, with no Team section in doctor.
- E-F9-01 makes an account the host does not know a warning in doctor, while acceptance criterion 2 wants the person refused with the line. Both are built: PeopleAccounts.check refuses with the file and the line, and doctor shows a warning with the same line. In this ticket no command calls PeopleAccounts.check: the claim (T6.09) and the approvals (T6.11) are its first callers. The person reviewing the plan should confirm this reading of criterion 2.
- HarnessConfigFile.load cannot ask the host, as core never imports the adapters (D54) and a read must work offline. It refuses an unknown role, a duplicate or an invalid person with the line, and the account check is a separate step that is given the adapter's find_account.
- Of the personal settings of E-F9-05, only team.me is built, as no code reads the others yet. A settings file with another key is refused until the ticket that uses that key adds it.
- The handle of `hscaffold whoami --set <handle>` is the person's id in team.people, the value E-F9-05 gives team.me. On a host with accounts the verified account decides, and --set with another person's id is refused (D44).
- On plain Git the question is asked once by `hscaffold whoami` in a terminal. doctor never asks: it names the command to run. Without a terminal, whoami asks nothing and fails with that command.
- doctor records team.me the first time it matches a verified person, as UC-F9-02 and FL-F9-02 say. It is the only file doctor writes, and diagnose(), which hscaffold init uses, still writes nothing.
- A valid token of an account in no entry of team.people is a failed check, so doctor exits non-zero, as error flow 5b of UC-F9-02 treats it as an error. Its fix says to ask the team lead for a pull request, as `hscaffold team add` is not built here.
- A role of team.approvers that no active person holds is a failed check of doctor with its line, as E-F9-02 proposes, and not a refusal when the file is read.
- Accounts are compared without regard to case, as the specifications do not say and logins that differ only by case would name the same person. As git-account is unique, alternative flow 5a of UC-F9-02 (a credential that matches several people) cannot happen and is not built.
- Criterion 7 of REQ-T03-07, the verified actor of a CI run, is built once in GitHostAdapter (src/hscaffold/extension/adapter/git/host.py) instead of in the github/account/, gitlab/reader/ and bitbucket/reader/ folders of the roadmap row, because AGENT.md wants similar logic written once. The actor comes from the CI's own variables (GITHUB_ACTOR, GITLAB_USER_LOGIN, BITBUCKET_STEP_TRIGGERER_UUID) and is verified with find_account.
- The account tests are in tests/extension/adapter/git/account/, as the roadmap row says, and not in tests/contract/, which REQ-T03-07 names.
- The pull request of a change to the shared configuration is opened by `hscaffold board publish` (T6.04). Here, UC-F9-08 and BR-F9-05 are covered by the validation of the file, the refusal of credentials and personal keys in it, the fact that no command of this ticket writes harness.yaml, and the READMEs. The line is named for a refusal inside team.people, team.roles and team.approvers, and the other sections keep their present messages.
- The README texts of container folders (src/hscaffold, src/hscaffold/core, src/hscaffold/model, src/hscaffold/module, src/hscaffold/extension and its adapter folders, tests) belong to no task, as TKT-29 and TKT-16 say.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K10](#k10), [K12](#k12) | 3 of 3 |
| 3 | [K09](#k09) | 1 of 1 |
| 4 | [K11](#k11), [K13](#k13), [K14](#k14) | 3 of 3 |
| 5 | [K15](#k15), [K16](#k16), [K18](#k18) | 3 of 3 |
| 6 | [K17](#k17), [K19](#k19) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the person, role and approvers models | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the team section and of its place in harness.yaml | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the personal settings and their file | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the line of a refusal and of the accounts of the people | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the person behind each account of the Git hosts | 🧪 test-writer | none | [K12](#k12), [K13](#k13) |
| 1 | [K06](#k06) Tests of the identity and of hscaffold whoami | 🧪 test-writer | none | [K14](#k14), [K15](#k15) |
| 1 | [K07](#k07) Tests of the Team section of hscaffold doctor | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K08](#k08) Person, role and approvers models | 🐍 implementer | [K01](#k01) | [K09](#k09) |
| 2 | [K10](#k10) Personal settings and their file | 🐍 implementer | [K03](#k03) | [K11](#k11), [K13](#k13), [K14](#k14) |
| 2 | [K12](#k12) The verified actor of a CI run on GitHub, GitLab and Bitbucket | 🐍 implementer | [K05](#k05) | [K18](#k18) |
| 3 | [K09](#k09) The team section of harness.yaml | 🐍 implementer | [K02](#k02), [K08](#k08) | [K11](#k11), [K13](#k13), [K14](#k14) |
| 4 | [K11](#k11) The line of a refused person, and the check of their accounts | 🐍 implementer | [K04](#k04), [K09](#k09), [K10](#k10) | [K16](#k16), [K17](#k17) |
| 4 | [K13](#k13) The stated handle on plain Git | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10) | [K18](#k18) |
| 4 | [K14](#k14) The identity of the user and the whoami flow | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10) | [K15](#k15), [K16](#k16) |
| 5 | [K15](#k15) The hscaffold whoami command | 🐍 implementer | [K06](#k06), [K14](#k14) | [K19](#k19) |
| 5 | [K16](#k16) The Team section of hscaffold doctor | 🐍 implementer | [K07](#k07), [K11](#k11), [K14](#k14) | [K17](#k17), [K19](#k19) |
| 5 | [K18](#k18) READMEs of the Git host adapters and the GitHub adapter page | 📝 doc-writer | [K12](#k12), [K13](#k13) | none |
| 6 | [K17](#k17) READMEs of the configuration, its models and the lifecycle models | 📝 doc-writer | [K11](#k11), [K16](#k16) | none |
| 6 | [K19](#k19) READMEs of the lifecycle module and of the commands | 📝 doc-writer | [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the person, role and approvers models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the team section and of its place in harness.yaml"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the personal settings and their file"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the line of a refusal and of the accounts of the people"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the person behind each account of the Git hosts"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the identity and of hscaffold whoami"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the Team section of hscaffold doctor"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Person, role and approvers models"]:::implementer
    K10["K10 · 🐍 implementer<br/>Personal settings and their file"]:::implementer
    K12["K12 · 🐍 implementer<br/>The verified actor of a CI run on GitHub, GitLab and Bitbucket"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The team section of harness.yaml"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The line of a refused person, and the check of their accounts"]:::implementer
    K13["K13 · 🐍 implementer<br/>The stated handle on plain Git"]:::implementer
    K14["K14 · 🐍 implementer<br/>The identity of the user and the whoami flow"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The hscaffold whoami command"]:::implementer
    K16["K16 · 🐍 implementer<br/>The Team section of hscaffold doctor"]:::implementer
    K18["K18 · 📝 doc-writer<br/>READMEs of the Git host adapters and the GitHub adapter page"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of the configuration, its models and the lifecycle models"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>READMEs of the lifecycle module and of the commands"]:::doc_writer
  end
  K01 --> K08
  K03 --> K10
  K05 --> K12
  K02 --> K09
  K08 --> K09
  K04 --> K11
  K09 --> K11
  K10 --> K11
  K05 --> K13
  K09 --> K13
  K10 --> K13
  K06 --> K14
  K09 --> K14
  K10 --> K14
  K06 --> K15
  K14 --> K15
  K07 --> K16
  K11 --> K16
  K14 --> K16
  K12 --> K18
  K13 --> K18
  K11 --> K17
  K16 --> K17
  K15 --> K19
  K16 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the person, role and approvers models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/team/person/test_person.py`
- `tests/model/core/config/team/role/test_role.py`
- `tests/model/core/config/team/approver/test_approver.py`

**Done when:** `uv run pytest --collect-only -q tests/model/core/config/team/person tests/model/core/config/team/role tests/model/core/config/team/approver` fails only on the import of the modules the interface names, and `uv run ruff check` passes on the three files.

**Brief:**

Write the tests of the three sub-models of the `team` section of harness.yaml, before the code exists.

Specifications: E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md).

One `Test<Model>` class per file with the six tests AGENT.md asks for (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), built with the kebab-case keys of the file (`git-account`, `pm-account`, `take-over`). Also cover:
- an id with upper case, a space or an underscore is refused, and so is an id that is no string;
- a person with no role is refused, and so is a boolean where a string is expected;
- `active` accepts only a boolean and defaults to true;
- `tracker_account` falls back to the Git account;
- a credential key such as `token` in a person is refused with SEHarnessConfigCredential;
- `may_take_over` is true for `lead` by default, false for any other role, and follows `take-over` when it is written;
- an approval kind other than plan, push or release is refused with SEHarnessConfigUnknownKey, a missing kind with SEHarnessConfigMissingKey, and an empty list of roles is refused.

Follow tests/model/core/config/rule/test_config.py for the style. Import only names the interface pins.

Interface (the tests and the code meet on it): Base of every model: `hscaffold.model.core.config.harness_section.HarnessSection` (exists: kebab-case keys, extra keys refused with SEHarnessConfigUnknownKey, a missing required key with SEHarnessConfigMissingKey, a credential key with SEHarnessConfigCredential, all three from `hscaffold.model.core.config.harness.config.exception`).

Module `hscaffold.model.core.config.team.person.person`:
class TeamPerson(HarnessSection)
  SECTION: ClassVar[str] = "team.people"
  ID_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"
  id: str (required, matches ID_PATTERN)
  name: str (required, non-empty, stripped)
  git_account: str (key git-account, required, non-empty, stripped)
  pm_account: Optional[str] = None (key pm-account, non-empty when given)
  roles: List[str] (required, at least one, each matches ID_PATTERN, none twice)
  email: Optional[str] = None (non-empty and holds "@" when given)
  active: bool = True (None becomes True, only a bool is accepted)
  @property tracker_account -> str: pm_account, else git_account
Package `hscaffold.model.core.config.team.person.exception` (file team_person_exceptions.py): SEInvalidTeamPersonException(SEInvalidHarnessConfigException), then SETeamPersonInvalidActive, SETeamPersonInvalidEmail, SETeamPersonInvalidGitAccount, SETeamPersonInvalidId, SETeamPersonInvalidName, SETeamPersonInvalidPmAccount, SETeamPersonInvalidRoles.

Module `hscaffold.model.core.config.team.role.role`:
class TeamRole(HarnessSection)
  SECTION: ClassVar[str] = "team.roles"
  NAME_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"
  LEAD: ClassVar[str] = "lead"
  name: str (required, matches NAME_PATTERN)
  description: Optional[str] = None (one non-empty line when given)
  take_over: Optional[bool] = None (key take-over, only a bool when given)
  @property may_take_over -> bool: take_over when written, else name == LEAD
Package `hscaffold.model.core.config.team.role.exception` (file team_role_exceptions.py): SEInvalidTeamRoleException(SEInvalidHarnessConfigException), then SETeamRoleInvalidDescription, SETeamRoleInvalidName, SETeamRoleInvalidTakeOver.

Module `hscaffold.model.core.config.team.approver.approver`:
class TeamApprovers(HarnessSection)
  SECTION: ClassVar[str] = "team.approvers"
  plan: List[str]; push: List[str]; release: List[str] (each required, a non-empty list of non-empty role names, stripped, none twice)
  def by_kind(self) -> Dict[str, List[str]]: the roles by kind, in the order plan, push, release
Package `hscaffold.model.core.config.team.approver.exception` (file team_approvers_exceptions.py): SEInvalidTeamApproversException(SEInvalidHarnessConfigException), then SETeamApproversInvalidPlan, SETeamApproversInvalidPush, SETeamApproversInvalidRelease.

### <a id="k02"></a>K02: Tests of the team section and of its place in harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/team/test_config.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run pytest --collect-only -q tests/model/core/config/team/test_config.py tests/model/core/config/harness/config/test_config.py` fails only on the import of modules the interface names, and `uv run ruff check` passes on both files.

**Brief:**

Write the tests of the whole `team` section and extend the tests of HarnessConfig, before the code exists.

Specifications: UC-F9-01 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md).

In tests/model/core/config/team/test_config.py, one class TestTeamConfig with the six tests AGENT.md asks for of a model, and:
- two people with the same id, or the same git-account whatever its case, are refused with SETeamConfigDuplicatePerson and the location of the second one;
- an unknown role of a person, and of an approval kind, is refused with SETeamConfigUnknownRole, its location, and a message that lists the roles that exist;
- an invalid person is refused with SETeamConfigInvalidPeople, whose location names the index and whose `__cause__` is the person's own exception, also for a credential key and an unknown key of the person;
- an invalid role and an invalid approvers section are refused the same way with their own exceptions;
- `person`, `person_of` (any case, a person who left included, None for an unknown login) and `unheld_approvers` (a role held only by a person with `active: false` is unheld).

In tests/model/core/config/harness/config/test_config.py, keep every test and change `test_the_fields_follow_the_order_of_the_file` so that `team` comes last, after `rules`. Add: a config without a `team` key has `team` None and dumps no `team` key; a `team` mapping becomes a TeamConfig; `team: null` stays None; the personal setting `team.me` is refused with SEHarnessConfigUnknownKey; a top-level `colour` and a top-level `token` are refused.

Interface (the tests and the code meet on it): Existing: `hscaffold.model.core.config.harness_section.HarnessSection`; `SEInvalidHarnessConfigException`, `SEHarnessConfigCredential`, `SEHarnessConfigMissingKey`, `SEHarnessConfigUnknownKey` of `hscaffold.model.core.config.harness.config.exception`.

Sub-models used: `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, pm_account, roles: List[str], email, active: bool = True), `hscaffold.model.core.config.team.role.role.TeamRole` (name, description, take_over), `hscaffold.model.core.config.team.approver.approver.TeamApprovers` (plan, push, release: List[str]; by_kind() -> Dict[str, List[str]] in the order plan, push, release). Their exceptions subclass SEInvalidHarnessConfigException.

Module `hscaffold.model.core.config.team.config`:
class TeamConfig(HarnessSection)
  SECTION: ClassVar[str] = "team"
  people: List[TeamPerson] (required, at least one)
  roles: List[TeamRole] (required, at least one)
  approvers: TeamApprovers (required)
  def person(self, person_id: str) -> Optional[TeamPerson]: the person of that exact id
  def person_of(self, login: str) -> Optional[TeamPerson]: the person whose git_account is the login, compared with casefold(), a person who left included
  def unheld_approvers(self) -> List[Tuple[str, str]]: the (kind, role) pairs of approvers whose role no active person holds, in the order plan, push, release

Package `hscaffold.model.core.config.team.exception` (file team_config_exceptions.py):
class SEInvalidTeamConfigException(SEInvalidHarnessConfigException)
  def __init__(self, cause: str, action: str, location: Tuple[Union[str, int], ...] = ()) -> None
  location: Tuple[Union[str, int], ...], the path of the refused value from the root of harness.yaml
Subclasses and their locations:
  SETeamConfigDuplicatePerson: ("team", "people", &lt;index of the second>, "id" or "git-account")
  SETeamConfigInvalidApprovers: ("team", "approvers")
  SETeamConfigInvalidPeople: ("team", "people") for a value that is no non-empty list, ("team", "people", &lt;index>) for one person, the person's exception being its __cause__ and its cause text being kept in the message
  SETeamConfigInvalidRoles: ("team", "roles"), or ("team", "roles", &lt;index>) for one role or for a role name given twice
  SETeamConfigUnknownRole: ("team", "people", &lt;index>, "roles") or ("team", "approvers", &lt;kind>); its cause names the person id or the kind and the role, its action lists the roles that exist

Module `hscaffold.model.core.config.harness.config.config` (changed): HarnessConfig gets, after `rules`, the field `team: Optional[TeamConfig] = None` and the before-validator `validate_team`, which leaves None and any other value as they are.

### <a id="k03"></a>K03: Tests of the personal settings and their file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/personal/test_settings.py`
- `tests/model/core/config/personal/team/test_team.py`
- `tests/core/config/people/settings/test_settings.py`
- `tests/core/config/people/settings/exception/test_personal_settings_errors.py`

**Done when:** `uv run pytest --collect-only -q tests/model/core/config/personal tests/core/config/people/settings` fails only on the import of the modules the interface names, and `uv run ruff check` passes on the four files.

**Brief:**

Write the tests of the personal settings: the models and the file that holds `team.me` outside the repository.

Specifications: E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), platforms (docs/specs/05-non-functional/platforms.md).

Models: the six tests AGENT.md asks for of each model, and the refusal of a shared key (`team.approvers`), of an unknown key and of a credential key.

File, always under `tmp_path`, never the real home:
- the path on each system, with `platform` given as linux, darwin and win32: `.config/hscaffold/settings.yaml`, `Library/Application Support/hscaffold/settings.yaml` and, on Windows, `%APPDATA%` when the home is the user's own, else `AppData/Roaming` under the home given;
- a missing file and an empty file read as empty settings, and reading writes nothing;
- `record_me` creates the folders and the file, returns True, then False the second time with the same id, with the file left untouched;
- recording another id replaces the first;
- the bytes written are exactly `team:\n  me: ana\n`, the same on the three systems;
- an unknown key, a shared key and a token are refused with SEPersonalSettingsInvalid naming the file, text that is no YAML or no UTF-8 with SEPersonalSettingsUnreadable, and a folder that cannot be created (a file stands in its place) with SEPersonalSettingsUnwritable;
- no value is in a log record.

Compare paths as `Path` objects, so that the tests pass on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.team.team`:
class PersonalTeam(HarnessSection)
  SECTION: ClassVar[str] = "team"
  ID_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"
  me: Optional[str] = None (the id of a person of team.people, matches ID_PATTERN when given)
Package `hscaffold.model.core.config.personal.team.exception` (file personal_team_exceptions.py): SEInvalidPersonalTeamException(SEInvalidHarnessConfigException), SEPersonalTeamInvalidMe.

Module `hscaffold.model.core.config.personal.settings`:
class PersonalSettings(HarnessSection)
  SECTION: ClassVar[str] = ""
  team: PersonalTeam = PersonalTeam() (None becomes the default)
Package `hscaffold.model.core.config.personal.exception` (file personal_settings_exceptions.py): SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException), SEPersonalSettingsInvalidTeam (raised when team is neither a mapping, None nor a PersonalTeam).

Module `hscaffold.core.config.people.settings.settings`:
class PersonalSettingsFile
  def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   (defaults: Path.home(), os.environ, sys.platform)
  def path(self) -> Path
    linux and any other system: &lt;home>/.config/hscaffold/settings.yaml
    darwin: &lt;home>/Library/Application Support/hscaffold/settings.yaml
    win32: &lt;APPDATA>/hscaffold/settings.yaml when APPDATA is set and home is Path.home(), else &lt;home>/AppData/Roaming/hscaffold/settings.yaml
  def read(self) -> PersonalSettings: empty settings for a missing or empty file
  def record_me(self, person_id: str) -> bool: True when the file was written, False when it already held the id
Package `hscaffold.core.config.people.settings.exception` (file personal_settings_errors.py): SEPersonalSettingsError(SEError), SEPersonalSettingsInvalid (EXIT_CODE ExitCode.USAGE), SEPersonalSettingsUnreadable, SEPersonalSettingsUnwritable. The cause of each names the path of the file.

### <a id="k04"></a>K04: Tests of the line of a refusal and of the accounts of the people

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/core/config/people/line/test_line.py`
- `tests/core/config/people/account/test_account.py`
- `tests/core/config/people/exception/test_people_errors.py`
- `tests/core/config/people/test_load.py`

**Done when:** `uv run pytest --collect-only -q tests/core/config/people/line tests/core/config/people/account tests/core/config/people/exception tests/core/config/people/test_load.py` fails only on the import of the modules the interface names, and `uv run ruff check` passes on the four files.

**Brief:**

Write the tests that a wrong person of harness.yaml is refused with the file and the line.

Specifications: UC-F9-01 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).

- test_line.py (TestPeopleLine): a key, a list item, a key of a list item, flow style, comments and blank lines, CRLF line ends, a step that does not exist (the line of the last step found), an empty location and an empty text (None).
- test_load.py (TestPeopleLoad): write a whole harness.yaml with two people under `tmp_path` and load it with HarnessConfigFile. It loads and gives both people. An unknown role, a duplicate id, a duplicate account, a person with no role, an unknown field and a `token` key of the second person are each refused, with the path and the exact line number in `cause`. `team.me` and a top-level `colour` are refused, so that no personal setting is in the shared file. An error outside `team` keeps its message `<path>: <cause>`, with no line. A file written back with HarnessConfigFile.write then loaded gives the same team.
- test_account.py (TestPeopleAccounts): with a plain function as `find`, check() passes when every account is a person; it raises SEPeopleAccountUnknown with the line of `git-account`, the person and the account when one is unknown; SEPeopleAccountAutomation for an automation; a Degradation and a person with `active: false` are skipped, the latter without a call of `find`.
- test_people_errors.py: the family, its base and its exit codes.

Interface (the tests and the code meet on it): Models used: `hscaffold.model.core.config.team.config.TeamConfig` (people: List[TeamPerson], roles: List[TeamRole], approvers: TeamApprovers); `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, roles, active); `SEInvalidTeamConfigException` of `hscaffold.model.core.config.team.exception` with `location: Tuple[Union[str, int], ...]` and its subclasses SETeamConfigDuplicatePerson, SETeamConfigInvalidApprovers, SETeamConfigInvalidPeople, SETeamConfigInvalidRoles, SETeamConfigUnknownRole; `HarnessConfig.team: Optional[TeamConfig]`. Locations: ("team", "people", i) for an invalid person, ("team", "people", i, "id" or "git-account") for a duplicate, ("team", "people", i, "roles") for an unknown role. Existing: `GitAccount` (login, display_name, kind: GitAccountKind) of `hscaffold.model.extension.adapter.git.account.account`, `Degradation` (operation, reason, instead, off) of `hscaffold.model.extension.adapter.git.degradation.degradation`.

Module `hscaffold.core.config.people.line.line`:
class PeopleLine
  def __init__(self, logger: Optional[Logger] = None) -> None
  def find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line, from 1, of the key or list item the location leads to in the YAML text; the line of the last step found when a step is missing; None for an empty location, a first step that is missing or a text that holds no YAML node

Module `hscaffold.core.config.people.account.account`:
class PeopleAccounts
  def __init__(self, path: Path, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]], logger: Optional[Logger] = None) -> None
  def line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line in the file at path
  def check(self) -> None: for each active person, in order, calls find(git_account); raises SEPeopleAccountUnknown for None and SEPeopleAccountAutomation for an account of kind GitAccountKind.AUTOMATION; a Degradation is skipped; an error of find propagates
Package `hscaffold.core.config.people.exception` (file people_errors.py): SEPeopleError(SEError), SEPeopleAccountAutomation, SEPeopleAccountUnknown, both with EXIT_CODE ExitCode.USAGE. Their cause reads `<path>, line <n>: ...` and names the person id and the account.

Module `hscaffold.core.config.file` (changed): HarnessConfigFile.load(path: Path) -> HarnessConfig raises the same exception type as before; when it is an SEInvalidTeamConfigException whose location gives a line, its cause reads `<path>, line <n>: <cause>`, else `<path>: <cause>` as today.

### <a id="k05"></a>K05: Tests of the person behind each account of the Git hosts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/account/conftest.py`
- `tests/extension/adapter/git/account/ci_host.py`
- `tests/extension/adapter/git/account/test_actor.py`
- `tests/extension/adapter/git/account/test_host.py`
- `tests/extension/adapter/git/account/test_plain.py`
- `tests/extension/adapter/git/account/cassette/gitlab-actor.yaml`
- `tests/extension/adapter/git/account/cassette/bitbucket-actor.yaml`

**Done when:** `uv run pytest --collect-only -q tests/extension/adapter/git/account` fails only on the import of the modules the interface names, and `uv run ruff check tests/extension/adapter/git/account` passes.

**Brief:**

Write the tests of the account each Git host adapter gives: the credential's, the verified actor of a CI run, and the handle stated on plain Git.

Specifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md, criteria 1, 5, 6 and 7), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), platforms (docs/specs/05-non-functional/platforms.md).

- test_actor.py (TestCiActor), on `ci_host.py`, a small subclass of `tests.module.lifecycle.doctor.git.stand_in_host.StandInHost` with its own CI_FLAG and CI_ACTOR, a `find_account` that answers from a dictionary, and a `current_account` that calls `_verified_account`: a person's account is returned with no look-up, in CI too; an automation's account becomes the actor in CI, and stays itself outside CI; a refused credential gives the actor in CI and propagates outside it; an actor the host does not know, or that is an automation, is never returned; an unreachable host propagates.
- test_host.py (TestHostActor): on the real GitHub, GitLab and Bitbucket adapters against the existing local replay servers (`tests.contract.git.host.github.replay.server.GitHubReplay`, `tests.contract.git.host.gitlab.recorded.server.RecordedGitLab`, `tests.contract.git.host.bitbucket.fake.server.server.RecordedBitbucketServer`, used as their own conftest files do), with the automation's account behind the token and the CI variables set with monkeypatch: the answer is the actor, and the token is in no answer and no log record.
- test_plain.py (TestPlainAccount): in a real clone made under `tmp_path` whose `git config user.name` and `user.email` are set, `current_account()` gives an off Degradation that names `hscaffold whoami --set`; once the personal settings hold `team.me`, it gives the person's `git-account` and name; an id that is not in team.people, a person who left, a missing or invalid harness.yaml and unreadable settings give the Degradation. No answer ever holds the name or email of the Git configuration.

In conftest.py, an autouse fixture removes GITHUB_ACTIONS, GITHUB_ACTOR, GITLAB_CI, GITLAB_USER_LOGIN, BITBUCKET_BUILD_NUMBER and BITBUCKET_STEP_TRIGGERER_UUID from the environment, as these tests run in CI too. Every settings file is under `tmp_path`.

Interface (the tests and the code meet on it): Existing: `GitAccount` (login: str, display_name: Optional[str], kind: GitAccountKind PERSON or AUTOMATION) of `hscaffold.model.extension.adapter.git.account.account`; `Degradation` (operation, reason, instead, off); `SEGitHostRefusedError`, `SEGitHostUnauthorizedError`, `SEGitHostUnreachableError` of `hscaffold.model.extension.adapter.git.exception`.

Module `hscaffold.extension.adapter.git.host` (changed), class GitHostAdapter(ABC):
  CI_FLAG: ClassVar[str] = ""   (the environment variable the host's CI sets in a run)
  CI_ACTOR: ClassVar[str] = ""   (the environment variable that holds the actor of the run)
  def _ci_account(self) -> Optional[GitAccount]: find_account(ci_actor()) when it is a GitAccount of kind PERSON, else None
  def _verified_account(self, read: Callable[[], GitAccount]) -> GitAccount: the account read() gives; when it is an AUTOMATION, the _ci_account() if there is one, else the automation; when read raises SEGitHostRefusedError or SEGitHostUnauthorizedError, the _ci_account() if there is one, else the error propagates
  def ci_actor(self) -> Optional[str]: the stripped value of CI_ACTOR in os.environ, read at each call, when CI_FLAG is set and not empty, else None
GitHubAdapter: CI_FLAG "GITHUB_ACTIONS", CI_ACTOR "GITHUB_ACTOR". GitLabAdapter: CI_FLAG "GITLAB_CI", CI_ACTOR "GITLAB_USER_LOGIN". BitbucketAdapter: CI_FLAG "BITBUCKET_BUILD_NUMBER", CI_ACTOR "BITBUCKET_STEP_TRIGGERER_UUID". The current_account() of each returns self._verified_account(...) of its own read; its signature is unchanged.

Module `hscaffold.extension.adapter.git.plain.account.account`:
class PlainAccount
  CONFIG_FILE: ClassVar[str] = "harness.yaml"
  def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None) -> None
  def read(self) -> Optional[GitAccount]: GitAccount(login=person.git_account, display_name=person.name, kind=PERSON) of the active person of team.people whose id is team.me of the personal settings; None when harness.yaml is missing, invalid or has no team, when nothing is stated, when the id is unknown or the person left, or when the settings cannot be used (logged as a warning)
Module `hscaffold.extension.adapter.git.plain.plain` (changed): PlainGitAdapter.__init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, root: Optional[Path] = None, executable: str = "git", settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None); attribute account: PlainAccount; current_account() gives account.read(), else the off Degradation of "current_account" whose instead is "State who you are once: hscaffold whoami --set &lt;handle>, an id of team.people." find_account() stays off.

Used: `hscaffold.core.config.people.settings.settings.PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool.

### <a id="k06"></a>K06: Tests of the identity and of hscaffold whoami

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/identity/team_host.py`
- `tests/module/lifecycle/identity/test_identity.py`
- `tests/module/lifecycle/whoami/conftest.py`
- `tests/module/lifecycle/whoami/helpers.py`
- `tests/module/lifecycle/whoami/test_statement.py`
- `tests/module/lifecycle/whoami/test_question.py`
- `tests/module/lifecycle/exception/test_lifecycle_errors.py`
- `tests/command/test_whoami.py`

**Done when:** `uv run pytest --collect-only -q tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/module/lifecycle/exception tests/command/test_whoami.py` fails only on the import of the modules and names the interface pins, and `uv run ruff check` passes on the files.

**Brief:**

Write the tests of who the machine's user is in the team, and of the command that shows or records it.

Specifications: D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md).

- team_host.py: one stand-in adapter class, a subclass of `tests.module.lifecycle.doctor.git.stand_in_host.StandInHost`, whose `current_account` and `find_account` give what the test told it and whose CAPABILITIES hold or leave out GitHostCapability.ACCOUNTS.
- test_identity.py (TestIdentity): hosted and self-stated hosts, an account of no person, an automation, a person who left, a Degradation, an error that propagates.
- whoami tests, with real folders under `tmp_path`, `tests.module.lifecycle.tty.TtyProbe` for the answers, a harness.yaml of two people and a lookup on a registry as in tests/module/lifecycle/doctor/helpers.py (`tests.module.lifecycle.fixed_lookup.FixedLookup`): on plain Git with nothing stated, a terminal is asked exactly once and the answer is recorded, and the next run asks nothing; with no terminal it asks nothing, fails and names `hscaffold whoami --set`; `--set` records the answer, and can correct it; an unknown handle and a person who left are refused and list the ids; on a host with accounts, the verified person is shown and recorded, and `--set` with another person's id is refused; a harness.yaml with no team is refused. harness.yaml never changes. In a clone whose `git config user.name` names another person, that name appears nowhere.
- test_lifecycle_errors.py: keep every test and add the three new errors.
- tests/command/test_whoami.py (TestWhoamiCommand): the command is registered in the application with its help, `--set` passes the handle, and the exit code is the flow's. Use typer's CliRunner, with the current folder and the home moved to `tmp_path` by monkeypatch (HOME, USERPROFILE and APPDATA), so that no real file is touched on any system.

Interface (the tests and the code meet on it): Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person(person_id) -> Optional[TeamPerson], person_of(login) -> Optional[TeamPerson]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; `GitHostAdapter`, `GitAccount`, `Degradation`, `GitHostCapability.ACCOUNTS` (existing); `LifecycleFlow`, `AdapterLookup.git_host(config)`, `ScopeRoots(project, home)`, `TerminalConsole`, `ExitCode` (existing).

Module `hscaffold.module.lifecycle.identity.identity`:
class Identity
  def __init__(self, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None
  def self_stated(self) -> bool: True when GitHostCapability.ACCOUNTS is not in adapter.CAPABILITIES
  def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]
    self-stated host: (None, the active person whose id is team.me of the settings, or None), with no call of the adapter
    other host: the account of adapter.current_account() (None for a Degradation) and its active person by person_of; the person is None for an automation, an unknown account or a person who left; an SEGitHostError propagates

Module `hscaffold.module.lifecycle.whoami.whoami`:
class Whoami(LifecycleFlow)
  COMMAND: ClassVar[str] = "whoami"
  QUESTION: ClassVar[str] = "Who are you? Type your id in team.people."
  def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None   (settings default: PersonalSettingsFile(home=roots.home))
  def whoami(self, handle: Optional[str] = None) -> ExitCode
    handle given: checks it, records it in the settings, prints the person's id, name and roles, SUCCESS
    none given: prints the person when resolved and records the id when team.me is unset, SUCCESS; on a self-stated host with nothing stated, asks QUESTION once when console.probe.is_interactive(), and treats the answer as a handle given; with no terminal, no answer or an account of no person, prints what is missing and the next step, FAILURE
    Nothing is written but the personal settings file.
Package `hscaffold.module.lifecycle.exception` gets, in lifecycle_errors.py, three SELifecycleError with EXIT_CODE ExitCode.USAGE: SELifecycleAccountMismatch (a handle that is not the person of the verified account, naming the account and both ids, or that the host cannot verify), SELifecyclePersonUnknown (a handle that is no active person, its action listing the ids), SELifecycleTeamMissing (harness.yaml has no team section).

Module `hscaffold.command.whoami`:
class WhoamiCommand(LifecycleCommand)
  NAME: ClassVar[str] = "whoami"; HELP: ClassVar[str]; SET_HELP: ClassVar[str]
  def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
  def callback(self) -> Callable[..., None]
  def whoami(self, ctx: typer.Context, handle: Annotated[Optional[str], typer.Option("--set", help=WhoamiCommand.SET_HELP)] = None) -> None
Registered by HscaffoldCommand.application() of `hscaffold.command.hscaffold` after the doctor command.

### <a id="k07"></a>K07: Tests of the Team section of hscaffold doctor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/model/module/lifecycle/doctor/check/test_enums.py`
- `tests/module/lifecycle/doctor/team/conftest.py`
- `tests/module/lifecycle/doctor/team/helpers.py`
- `tests/module/lifecycle/doctor/team/people_host.py`
- `tests/module/lifecycle/doctor/team/test_people.py`
- `tests/module/lifecycle/doctor/team/test_user.py`
- `tests/module/lifecycle/doctor/team/test_section.py`
- `tests/module/lifecycle/doctor/team/user/test_record.py`
- `tests/module/lifecycle/doctor/team/user/test_user.py`

**Done when:** `uv run pytest --collect-only -q tests/module/lifecycle/doctor/team tests/model/module/lifecycle/doctor/check/test_enums.py` fails only on the import of the modules the interface names, and `uv run ruff check` passes on the files.

**Brief:**

Write the tests of the Team section of the doctor report: each person with their roles, and who the user of the machine is.

Specifications: UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), FL-F9-02 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), security (docs/specs/05-non-functional/security.md).

- people_host.py: one stand-in adapter class, a subclass of `tests.module.lifecycle.doctor.git.stand_in_host.StandInHost`, with the accounts it knows, the current account or the error to raise, and the calls received. Its check_access gives the scopes held.
- test_people.py (TestTeamPeople): every status the interface lists for a person and for an approver; a host that fails once is not called again for the other people.
- test_user.py (TestTeamUser): every status the interface lists for the subject `you`, and record(): team.me written once, not when it is already set, not when nobody matched, and no error when the file cannot be written.
- test_section.py (TestTeamSection), through Doctor on a sample project with two people and real folders (build it from HARNESS_YAML and the helpers of tests/module/lifecycle/doctor/helpers.py): the printed report has a Team section after Git host that lists both people with their roles; the exit code is SUCCESS when both match; a valid token of an account in no entry of team.people is said and gives FAILURE; `doctor()` records team.me while `diagnose()` writes nothing; a harness.yaml with no team has no Team section; drift_only=True and git_host=False give none either; a person with an unknown role is a usage error with the line; no token is in the report or a log record.
- test_enums.py: add CheckSection.TEAM with its value, and six sections.

Use `tmp_path` for the project and the home only.

Interface (the tests and the code meet on it): Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person, person_of, unheld_approvers() -> List[Tuple[kind, role]]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path(), read() (its team.me) and record_me(person_id) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `DoctorCheck` (section, status, subject, detail, fix), `CheckStatus` (OK, WARN, FAIL, INFO), `GitHostAdapter`, `GitAccount`, `Degradation`, `SEGitHostError` (existing).

Module `hscaffold.model.module.lifecycle.doctor.check.enums` (changed): CheckSection.TEAM = "team".

Module `hscaffold.module.lifecycle.doctor.team.team`:
class TeamCheck
  def __init__(self, path: Path, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None   (path is the harness.yaml)
  person: Optional[TeamPerson], the person checks() resolved, None before
  def checks(self) -> List[DoctorCheck]: all of section TEAM: one line per person in the order of the file, one per unheld approver, then the lines of `you`
  def record(self) -> bool: records person.id as team.me when a person was resolved and team.me is unset; a settings error is logged as a warning and gives False

Line of a person: subject = id; detail starts with "&lt;name>, roles &lt;role, role>, account &lt;git-account>".
  account found, of a person: OK
  account unknown (find_account gives None): WARN, detail adds ", unknown to the host (harness.yaml, line &lt;n>)" with the line of git-account, fix "Correct git-account in team.people of harness.yaml through a pull request."
  account of an automation: WARN, detail adds ", an automation and not a person (harness.yaml, line &lt;n>)", same fix
  Degradation, or an SEGitHostError: INFO, detail adds ", account not checked"; after an error the host is not called again for the next people
  active false: INFO, detail "&lt;name>, left the project", no call of the host
Line of an unheld approver: FAIL, subject "team.approvers.&lt;kind>", detail "no active person holds the role &lt;role> (harness.yaml, line &lt;n>)" with the line of the kind, fix "Give the role to a person, or name another role, through a pull request."
Lines of the user, subject "you":
  host with accounts, person found: OK "account &lt;login> is &lt;id>, roles &lt;role, role>"; when team.me is another id, also WARN "team.me is &lt;me>, but the account &lt;login> is &lt;id>", fix "Run: hscaffold whoami --set &lt;id>"
  account of no active person: FAIL "the account &lt;login> is in no active entry of team.people", fix "Ask the team lead to add it to team.people of harness.yaml through a pull request."
  account of an automation: INFO "the account &lt;login> is an automation, never an assignee"
  Degradation: INFO "account not read"; SEGitHostError: INFO "account not read: &lt;cause>", fix = its action
  host without accounts (plain Git), person stated: OK "you said you are &lt;id>, roles &lt;role, role>"; nothing stated: WARN "not stated: the Git host has no account", fix "Run: hscaffold whoami --set &lt;handle>, an id of team.people."
  settings that cannot be used (SEPersonalSettingsError): WARN, detail = its cause, fix = its action

Module `hscaffold.module.lifecycle.doctor.doctor` (changed): the constructor is unchanged; SECTION_TITLES[CheckSection.TEAM] = "Team", printed after the Git host section; diagnose() adds TeamCheck(...).checks() when harness.yaml has a team, git_host is true, drift_only is false and the adapter loads, with PersonalSettingsFile(home=roots.home), and writes nothing; doctor() calls record() after diagnose().

### <a id="k08"></a>K08: Person, role and approvers models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/team/__init__.py`
- `src/hscaffold/model/core/config/team/person/__init__.py`
- `src/hscaffold/model/core/config/team/person/person.py`
- `src/hscaffold/model/core/config/team/person/exception/__init__.py`
- `src/hscaffold/model/core/config/team/person/exception/team_person_exceptions.py`
- `src/hscaffold/model/core/config/team/role/__init__.py`
- `src/hscaffold/model/core/config/team/role/role.py`
- `src/hscaffold/model/core/config/team/role/exception/__init__.py`
- `src/hscaffold/model/core/config/team/role/exception/team_role_exceptions.py`
- `src/hscaffold/model/core/config/team/approver/__init__.py`
- `src/hscaffold/model/core/config/team/approver/approver.py`
- `src/hscaffold/model/core/config/team/approver/exception/__init__.py`
- `src/hscaffold/model/core/config/team/approver/exception/team_approvers_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config/team/person tests/model/core/config/team/role tests/model/core/config/team/approver -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the three sub-models of the `team` section of harness.yaml, with their exceptions, so that the tests of K01 pass.

Specifications: E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), repository layout (docs/specs/03-technical/repository-layout.md).

Follow src/hscaffold/model/core/config/rule/config.py and its exception package: one before-validator per field, named `validate_<field>`, with no `@classmethod`, each raising its own exception with a cause `Invalid <key>: {value!r}.` and an action. A model never logs and imports only `hscaffold.model` and `hscaffold.core.exception`. Keep the checks that need several people out of here: they belong to TeamConfig.

Interface (the tests and the code meet on it): Base of every model: `hscaffold.model.core.config.harness_section.HarnessSection` (exists: kebab-case keys, extra keys refused with SEHarnessConfigUnknownKey, a missing required key with SEHarnessConfigMissingKey, a credential key with SEHarnessConfigCredential, all three from `hscaffold.model.core.config.harness.config.exception`).

Module `hscaffold.model.core.config.team.person.person`:
class TeamPerson(HarnessSection)
  SECTION: ClassVar[str] = "team.people"
  ID_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"
  id: str (required, matches ID_PATTERN)
  name: str (required, non-empty, stripped)
  git_account: str (key git-account, required, non-empty, stripped)
  pm_account: Optional[str] = None (key pm-account, non-empty when given)
  roles: List[str] (required, at least one, each matches ID_PATTERN, none twice)
  email: Optional[str] = None (non-empty and holds "@" when given)
  active: bool = True (None becomes True, only a bool is accepted)
  @property tracker_account -> str: pm_account, else git_account
Package `hscaffold.model.core.config.team.person.exception` (file team_person_exceptions.py): SEInvalidTeamPersonException(SEInvalidHarnessConfigException), then SETeamPersonInvalidActive, SETeamPersonInvalidEmail, SETeamPersonInvalidGitAccount, SETeamPersonInvalidId, SETeamPersonInvalidName, SETeamPersonInvalidPmAccount, SETeamPersonInvalidRoles.

Module `hscaffold.model.core.config.team.role.role`:
class TeamRole(HarnessSection)
  SECTION: ClassVar[str] = "team.roles"
  NAME_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"
  LEAD: ClassVar[str] = "lead"
  name: str (required, matches NAME_PATTERN)
  description: Optional[str] = None (one non-empty line when given)
  take_over: Optional[bool] = None (key take-over, only a bool when given)
  @property may_take_over -> bool: take_over when written, else name == LEAD
Package `hscaffold.model.core.config.team.role.exception` (file team_role_exceptions.py): SEInvalidTeamRoleException(SEInvalidHarnessConfigException), then SETeamRoleInvalidDescription, SETeamRoleInvalidName, SETeamRoleInvalidTakeOver.

Module `hscaffold.model.core.config.team.approver.approver`:
class TeamApprovers(HarnessSection)
  SECTION: ClassVar[str] = "team.approvers"
  plan: List[str]; push: List[str]; release: List[str] (each required, a non-empty list of non-empty role names, stripped, none twice)
  def by_kind(self) -> Dict[str, List[str]]: the roles by kind, in the order plan, push, release
Package `hscaffold.model.core.config.team.approver.exception` (file team_approvers_exceptions.py): SEInvalidTeamApproversException(SEInvalidHarnessConfigException), then SETeamApproversInvalidPlan, SETeamApproversInvalidPush, SETeamApproversInvalidRelease.

### <a id="k10"></a>K10: Personal settings and their file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K11](#k11), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/personal/__init__.py`
- `src/hscaffold/model/core/config/personal/settings.py`
- `src/hscaffold/model/core/config/personal/exception/__init__.py`
- `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`
- `src/hscaffold/model/core/config/personal/team/__init__.py`
- `src/hscaffold/model/core/config/personal/team/team.py`
- `src/hscaffold/model/core/config/personal/team/exception/__init__.py`
- `src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py`
- `src/hscaffold/core/config/people/__init__.py`
- `src/hscaffold/core/config/people/settings/__init__.py`
- `src/hscaffold/core/config/people/settings/settings.py`
- `src/hscaffold/core/config/people/settings/exception/__init__.py`
- `src/hscaffold/core/config/people/settings/exception/personal_settings_errors.py`

**Done when:** `uv run pytest tests/model/core/config/personal tests/core/config/people/settings -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the personal settings of the person at the machine, kept outside the repository, so that the tests of K03 pass.

Specifications: E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), platforms (docs/specs/05-non-functional/platforms.md).

- Only `team.me` is a key here: every other key is refused by HarnessSection.
- PersonalSettingsFile reads with `HarnessConfigFile().read_data(path)` and writes with `HarnessConfigFile().write(settings, path)` of `hscaffold.core.config.file`, which writes the same bytes on every system through a temporary file. It turns their SEHarnessFileError, the OSError of `mkdir` and SEInvalidHarnessConfigException into its own errors, keeping the cause.
- Never log a value of the file, only its path and the names of the errors. Log at ERROR before each raise, and at INFO when the file is written.
- The file never goes into the project folder.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.team.team`:
class PersonalTeam(HarnessSection)
  SECTION: ClassVar[str] = "team"
  ID_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"
  me: Optional[str] = None (the id of a person of team.people, matches ID_PATTERN when given)
Package `hscaffold.model.core.config.personal.team.exception` (file personal_team_exceptions.py): SEInvalidPersonalTeamException(SEInvalidHarnessConfigException), SEPersonalTeamInvalidMe.

Module `hscaffold.model.core.config.personal.settings`:
class PersonalSettings(HarnessSection)
  SECTION: ClassVar[str] = ""
  team: PersonalTeam = PersonalTeam() (None becomes the default)
Package `hscaffold.model.core.config.personal.exception` (file personal_settings_exceptions.py): SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException), SEPersonalSettingsInvalidTeam (raised when team is neither a mapping, None nor a PersonalTeam).

Module `hscaffold.core.config.people.settings.settings`:
class PersonalSettingsFile
  def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   (defaults: Path.home(), os.environ, sys.platform)
  def path(self) -> Path
    linux and any other system: &lt;home>/.config/hscaffold/settings.yaml
    darwin: &lt;home>/Library/Application Support/hscaffold/settings.yaml
    win32: &lt;APPDATA>/hscaffold/settings.yaml when APPDATA is set and home is Path.home(), else &lt;home>/AppData/Roaming/hscaffold/settings.yaml
  def read(self) -> PersonalSettings: empty settings for a missing or empty file
  def record_me(self, person_id: str) -> bool: True when the file was written, False when it already held the id
Package `hscaffold.core.config.people.settings.exception` (file personal_settings_errors.py): SEPersonalSettingsError(SEError), SEPersonalSettingsInvalid (EXIT_CODE ExitCode.USAGE), SEPersonalSettingsUnreadable, SEPersonalSettingsUnwritable. The cause of each names the path of the file.

### <a id="k12"></a>K12: The verified actor of a CI run on GitHub, GitLab and Bitbucket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/host.py`
- `src/hscaffold/extension/adapter/git/github/github.py`
- `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`
- `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`

**Done when:** `uv run pytest tests/extension/adapter/git/account/test_actor.py tests/extension/adapter/git/account/test_host.py tests/extension/adapter/git/github tests/extension/adapter/git/gitlab tests/extension/adapter/git/test_host.py tests/contract/git -n 2`, the same command with GITHUB_ACTIONS=true and GITHUB_ACTOR=someone set, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Make `current_account()` of the three hosted adapters give a person in a CI run: the verified actor of the run when the credential is an automation's or may not read its own account. test_actor.py and test_host.py of K05 must pass.

Specifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md, criteria 1, 6 and 7), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md). Design page: docs/technical/adapters/github.md (Capabilities).

- The logic is written once, in GitHostAdapter of host.py: each adapter only sets CI_FLAG and CI_ACTOR and passes its present read to `_verified_account`.
- The credential always comes first: outside CI, and for a person's token in CI, nothing changes and no other call is made. The existing tests run in GitHub Actions, where GITHUB_ACTOR is set, and must still pass.
- The actor is verified by the host with `find_account`, and an automation is never returned as one.
- `check_access`, `find_account` and the abstract methods keep their signatures and behaviour, so that the stand-in adapters of the tests still work. No token is in a log, an answer or an error. Never read `git config`.

Interface (the tests and the code meet on it): Existing: `GitAccount` (login: str, display_name: Optional[str], kind: GitAccountKind PERSON or AUTOMATION) of `hscaffold.model.extension.adapter.git.account.account`; `Degradation` (operation, reason, instead, off); `SEGitHostRefusedError`, `SEGitHostUnauthorizedError`, `SEGitHostUnreachableError` of `hscaffold.model.extension.adapter.git.exception`.

Module `hscaffold.extension.adapter.git.host` (changed), class GitHostAdapter(ABC):
  CI_FLAG: ClassVar[str] = ""   (the environment variable the host's CI sets in a run)
  CI_ACTOR: ClassVar[str] = ""   (the environment variable that holds the actor of the run)
  def _ci_account(self) -> Optional[GitAccount]: find_account(ci_actor()) when it is a GitAccount of kind PERSON, else None
  def _verified_account(self, read: Callable[[], GitAccount]) -> GitAccount: the account read() gives; when it is an AUTOMATION, the _ci_account() if there is one, else the automation; when read raises SEGitHostRefusedError or SEGitHostUnauthorizedError, the _ci_account() if there is one, else the error propagates
  def ci_actor(self) -> Optional[str]: the stripped value of CI_ACTOR in os.environ, read at each call, when CI_FLAG is set and not empty, else None
GitHubAdapter: CI_FLAG "GITHUB_ACTIONS", CI_ACTOR "GITHUB_ACTOR". GitLabAdapter: CI_FLAG "GITLAB_CI", CI_ACTOR "GITLAB_USER_LOGIN". BitbucketAdapter: CI_FLAG "BITBUCKET_BUILD_NUMBER", CI_ACTOR "BITBUCKET_STEP_TRIGGERER_UUID". The current_account() of each returns self._verified_account(...) of its own read; its signature is unchanged.

### <a id="k09"></a>K09: The team section of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K11](#k11), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/team/config.py`
- `src/hscaffold/model/core/config/team/exception/__init__.py`
- `src/hscaffold/model/core/config/team/exception/team_config_exceptions.py`
- `src/hscaffold/model/core/config/harness/config/config.py`

**Done when:** `uv run pytest tests/model/core/config tests/core/config -n 2` passes but for tests/core/config/people, which later tasks build, and `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write TeamConfig, which checks the people, the roles and the approvers together, and add it to HarnessConfig, so that the tests of K02 pass.

Specifications: UC-F9-01 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md).

- The before-validators `validate_people`, `validate_roles` and `validate_approvers` build each sub-model themselves, catch SEInvalidHarnessConfigException and raise the section's own exception with the location, keeping the cause (`from error`) and its text.
- The checks across fields are after-validators: duplicate ids and accounts (accounts with `casefold()`), duplicate role names, unknown roles of people and of approvers.
- A role of the approvers that nobody holds is not refused here: `unheld_approvers` gives it to the doctor.
- With no `team` section, the engine behaves as for one person: `team` stays None and is not dumped. Keep every other field and validator of HarnessConfig, and update its docstring.

Interface (the tests and the code meet on it): Existing: `hscaffold.model.core.config.harness_section.HarnessSection`; `SEInvalidHarnessConfigException`, `SEHarnessConfigCredential`, `SEHarnessConfigMissingKey`, `SEHarnessConfigUnknownKey` of `hscaffold.model.core.config.harness.config.exception`.

Sub-models used: `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, pm_account, roles: List[str], email, active: bool = True), `hscaffold.model.core.config.team.role.role.TeamRole` (name, description, take_over), `hscaffold.model.core.config.team.approver.approver.TeamApprovers` (plan, push, release: List[str]; by_kind() -> Dict[str, List[str]] in the order plan, push, release). Their exceptions subclass SEInvalidHarnessConfigException.

Module `hscaffold.model.core.config.team.config`:
class TeamConfig(HarnessSection)
  SECTION: ClassVar[str] = "team"
  people: List[TeamPerson] (required, at least one)
  roles: List[TeamRole] (required, at least one)
  approvers: TeamApprovers (required)
  def person(self, person_id: str) -> Optional[TeamPerson]: the person of that exact id
  def person_of(self, login: str) -> Optional[TeamPerson]: the person whose git_account is the login, compared with casefold(), a person who left included
  def unheld_approvers(self) -> List[Tuple[str, str]]: the (kind, role) pairs of approvers whose role no active person holds, in the order plan, push, release

Package `hscaffold.model.core.config.team.exception` (file team_config_exceptions.py):
class SEInvalidTeamConfigException(SEInvalidHarnessConfigException)
  def __init__(self, cause: str, action: str, location: Tuple[Union[str, int], ...] = ()) -> None
  location: Tuple[Union[str, int], ...], the path of the refused value from the root of harness.yaml
Subclasses and their locations:
  SETeamConfigDuplicatePerson: ("team", "people", &lt;index of the second>, "id" or "git-account")
  SETeamConfigInvalidApprovers: ("team", "approvers")
  SETeamConfigInvalidPeople: ("team", "people") for a value that is no non-empty list, ("team", "people", &lt;index>) for one person, the person's exception being its __cause__ and its cause text being kept in the message
  SETeamConfigInvalidRoles: ("team", "roles"), or ("team", "roles", &lt;index>) for one role or for a role name given twice
  SETeamConfigUnknownRole: ("team", "people", &lt;index>, "roles") or ("team", "approvers", &lt;kind>); its cause names the person id or the kind and the role, its action lists the roles that exist

Module `hscaffold.model.core.config.harness.config.config` (changed): HarnessConfig gets, after `rules`, the field `team: Optional[TeamConfig] = None` and the before-validator `validate_team`, which leaves None and any other value as they are.

### <a id="k11"></a>K11: The line of a refused person, and the check of their accounts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K09](#k09), [K10](#k10) | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/people/line/__init__.py`
- `src/hscaffold/core/config/people/line/line.py`
- `src/hscaffold/core/config/people/account/__init__.py`
- `src/hscaffold/core/config/people/account/account.py`
- `src/hscaffold/core/config/people/exception/__init__.py`
- `src/hscaffold/core/config/people/exception/people_errors.py`
- `src/hscaffold/core/config/file.py`

**Done when:** `uv run pytest tests/core/config -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Make a refusal of the `team` section name its line, and refuse a person whose account the host does not know, so that the tests of K04 pass.

Specifications: UC-F9-01 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).

- PeopleLine walks the node tree of `yaml.compose(text, Loader=yaml.SafeLoader)`: a string step is a key of a mapping, an integer step an item of a sequence, and the line is the node's start mark plus one.
- PeopleAccounts is in `core`, which may not import the adapters: the host's look-up is the `find` callable given to it, the adapter's `find_account`. It imports GitAccount and Degradation from `hscaffold.model.extension.adapter.git`.
- In `src/hscaffold/core/config/file.py`, change only `load`: keep the text it read, and name the line for an SEInvalidTeamConfigException that has a location. Every other message stays as it is. No value of the file is logged.

Interface (the tests and the code meet on it): Models used: `hscaffold.model.core.config.team.config.TeamConfig` (people: List[TeamPerson], roles: List[TeamRole], approvers: TeamApprovers); `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, roles, active); `SEInvalidTeamConfigException` of `hscaffold.model.core.config.team.exception` with `location: Tuple[Union[str, int], ...]` and its subclasses SETeamConfigDuplicatePerson, SETeamConfigInvalidApprovers, SETeamConfigInvalidPeople, SETeamConfigInvalidRoles, SETeamConfigUnknownRole; `HarnessConfig.team: Optional[TeamConfig]`. Locations: ("team", "people", i) for an invalid person, ("team", "people", i, "id" or "git-account") for a duplicate, ("team", "people", i, "roles") for an unknown role. Existing: `GitAccount` (login, display_name, kind: GitAccountKind) of `hscaffold.model.extension.adapter.git.account.account`, `Degradation` (operation, reason, instead, off) of `hscaffold.model.extension.adapter.git.degradation.degradation`.

Module `hscaffold.core.config.people.line.line`:
class PeopleLine
  def __init__(self, logger: Optional[Logger] = None) -> None
  def find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line, from 1, of the key or list item the location leads to in the YAML text; the line of the last step found when a step is missing; None for an empty location, a first step that is missing or a text that holds no YAML node

Module `hscaffold.core.config.people.account.account`:
class PeopleAccounts
  def __init__(self, path: Path, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]], logger: Optional[Logger] = None) -> None
  def line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line in the file at path
  def check(self) -> None: for each active person, in order, calls find(git_account); raises SEPeopleAccountUnknown for None and SEPeopleAccountAutomation for an account of kind GitAccountKind.AUTOMATION; a Degradation is skipped; an error of find propagates
Package `hscaffold.core.config.people.exception` (file people_errors.py): SEPeopleError(SEError), SEPeopleAccountAutomation, SEPeopleAccountUnknown, both with EXIT_CODE ExitCode.USAGE. Their cause reads `<path>, line <n>: ...` and names the person id and the account.

Module `hscaffold.core.config.file` (changed): HarnessConfigFile.load(path: Path) -> HarnessConfig raises the same exception type as before; when it is an SEInvalidTeamConfigException whose location gives a line, its cause reads `<path>, line <n>: <cause>`, else `<path>: <cause>` as today.

### <a id="k13"></a>K13: The stated handle on plain Git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09), [K10](#k10) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/plain/account/__init__.py`
- `src/hscaffold/extension/adapter/git/plain/account/account.py`
- `src/hscaffold/extension/adapter/git/plain/plain.py`

**Done when:** `uv run pytest tests/extension/adapter/git/account/test_plain.py tests/extension/adapter/git/plain tests/contract/git/host/plain -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Make the plain Git adapter give the account of the person who stated who they are, so that test_plain.py of K05 passes.

Specifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md, criterion 5), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md).

- PlainAccount reads harness.yaml of the repository folder first, with HarnessConfigFile of `hscaffold.core.config.file`, and the personal settings only when it has a team. It runs no Git at all and never reads `git config`.
- It catches SEHarnessFileError, SEInvalidHarnessConfigException and SEPersonalSettingsError, logs a warning with the name of the error, and gives None. A missing harness.yaml is logged at DEBUG only, as the contract tests allow no warning.
- In plain.py, change only the constructor, `current_account` and the docstrings. Building the adapter still reads no file and runs no Git, and no hosting capability is added.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.plain.account.account`:
class PlainAccount
  CONFIG_FILE: ClassVar[str] = "harness.yaml"
  def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None) -> None
  def read(self) -> Optional[GitAccount]: GitAccount(login=person.git_account, display_name=person.name, kind=PERSON) of the active person of team.people whose id is team.me of the personal settings; None when harness.yaml is missing, invalid or has no team, when nothing is stated, when the id is unknown or the person left, or when the settings cannot be used (logged as a warning)
Module `hscaffold.extension.adapter.git.plain.plain` (changed): PlainGitAdapter.__init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, root: Optional[Path] = None, executable: str = "git", settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None); attribute account: PlainAccount; current_account() gives account.read(), else the off Degradation of "current_account" whose instead is "State who you are once: hscaffold whoami --set &lt;handle>, an id of team.people." find_account() stays off.

Used: `hscaffold.core.config.people.settings.settings.PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `HarnessConfig.team: Optional[TeamConfig]` with person(person_id: str) -> Optional[TeamPerson], a TeamPerson having id, name, git_account, roles and active.

### <a id="k14"></a>K14: The identity of the user and the whoami flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K09](#k09), [K10](#k10) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/identity/__init__.py`
- `src/hscaffold/module/lifecycle/identity/identity.py`
- `src/hscaffold/module/lifecycle/whoami/__init__.py`
- `src/hscaffold/module/lifecycle/whoami/whoami.py`
- `src/hscaffold/module/lifecycle/exception/__init__.py`
- `src/hscaffold/module/lifecycle/exception/lifecycle_errors.py`

**Done when:** `uv run pytest tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/module/lifecycle/exception -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write who the machine's user is in the team, and the flow that shows or records it, so that tests/module/lifecycle/identity, tests/module/lifecycle/whoami and tests/module/lifecycle/exception of K06 pass.

Specifications: D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).

- Identity names no adapter: the capability ACCOUNTS tells a host with accounts from plain Git.
- Whoami subclasses LifecycleFlow (src/hscaffold/module/lifecycle/flow.py): use its `_load_config`, its console and its roots. Ask with `console.read`, only when `console.probe.is_interactive()`, once and with no retry: a wrong answer is refused like a wrong `--set`.
- On a host with accounts, the verified account decides: `--set` only confirms it, and a handle of another person is refused, so that nobody can state an identity the host denies.
- Write nothing but the personal settings, never harness.yaml, and never read `git config`. Log no name, account or typed value: log ids of people only.

Interface (the tests and the code meet on it): Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person(person_id) -> Optional[TeamPerson], person_of(login) -> Optional[TeamPerson]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; `GitHostAdapter`, `GitAccount`, `Degradation`, `GitHostCapability.ACCOUNTS` (existing); `LifecycleFlow`, `AdapterLookup.git_host(config)`, `ScopeRoots(project, home)`, `TerminalConsole`, `ExitCode` (existing).

Module `hscaffold.module.lifecycle.identity.identity`:
class Identity
  def __init__(self, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None
  def self_stated(self) -> bool: True when GitHostCapability.ACCOUNTS is not in adapter.CAPABILITIES
  def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]
    self-stated host: (None, the active person whose id is team.me of the settings, or None), with no call of the adapter
    other host: the account of adapter.current_account() (None for a Degradation) and its active person by person_of; the person is None for an automation, an unknown account or a person who left; an SEGitHostError propagates

Module `hscaffold.module.lifecycle.whoami.whoami`:
class Whoami(LifecycleFlow)
  COMMAND: ClassVar[str] = "whoami"
  QUESTION: ClassVar[str] = "Who are you? Type your id in team.people."
  def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None   (settings default: PersonalSettingsFile(home=roots.home))
  def whoami(self, handle: Optional[str] = None) -> ExitCode
    handle given: checks it, records it in the settings, prints the person's id, name and roles, SUCCESS
    none given: prints the person when resolved and records the id when team.me is unset, SUCCESS; on a self-stated host with nothing stated, asks QUESTION once when console.probe.is_interactive(), and treats the answer as a handle given; with no terminal, no answer or an account of no person, prints what is missing and the next step, FAILURE
    Nothing is written but the personal settings file.
Package `hscaffold.module.lifecycle.exception` gets, in lifecycle_errors.py, three SELifecycleError with EXIT_CODE ExitCode.USAGE: SELifecycleAccountMismatch (a handle that is not the person of the verified account, naming the account and both ids, or that the host cannot verify), SELifecyclePersonUnknown (a handle that is no active person, its action listing the ids), SELifecycleTeamMissing (harness.yaml has no team section).

### <a id="k15"></a>K15: The hscaffold whoami command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K14](#k14) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/whoami.py`
- `src/hscaffold/command/hscaffold.py`
- `docs/technical/interfaces/git-host.md`

**Done when:** `uv run pytest tests/command -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass, and `uv run hscaffold whoami --help` lists `--set`.

**Brief:**

Add the command `hscaffold whoami [--set <handle>]`, so that tests/command/test_whoami.py of K06 passes.

Specifications: D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md).

Follow src/hscaffold/command/lifecycle/doctor.py: a command class holds no logic (no branch, loop, `try`, `with` or comprehension). It builds Whoami with `self._roots()` and its lookup, calls it, and leaves with `self._leave(ctx, code)`. Register it in HscaffoldCommand.application() after the doctor command, and name it in that method's docstring.

Interface (the tests and the code meet on it): Used: `hscaffold.module.lifecycle.whoami.whoami.Whoami(roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)` with whoami(handle: Optional[str] = None) -> ExitCode; `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` (existing: _roots(), _leave(ctx, code), register(app), abstract callback()).

Module `hscaffold.command.whoami`:
class WhoamiCommand(LifecycleCommand)
  NAME: ClassVar[str] = "whoami"; HELP: ClassVar[str]; SET_HELP: ClassVar[str]
  def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
  def callback(self) -> Callable[..., None]
  def whoami(self, ctx: typer.Context, handle: Annotated[Optional[str], typer.Option("--set", help=WhoamiCommand.SET_HELP)] = None) -> None
Registered by HscaffoldCommand.application() of `hscaffold.command.hscaffold` after the doctor command.

### <a id="k16"></a>K16: The Team section of hscaffold doctor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K11](#k11), [K14](#k14) | [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/lifecycle/doctor/check/enums.py`
- `src/hscaffold/module/lifecycle/doctor/team/__init__.py`
- `src/hscaffold/module/lifecycle/doctor/team/team.py`
- `src/hscaffold/module/lifecycle/doctor/doctor.py`
- `tests/module/lifecycle/doctor/test_report.py`

**Done when:** `uv run pytest tests/module/lifecycle tests/model/module/lifecycle tests/module/setup tests/contract/git/host/github/test_doctor.py -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Make `hscaffold doctor` list each person of the project with their roles and say who the user of the machine is, so that the tests of K07 pass.

Specifications: UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), FL-F9-02 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).

- TeamCheck finds the person with `Identity` and the lines of harness.yaml with `PeopleAccounts(path, team, adapter.find_account).line_of(...)`. It goes through the adapter's interface only.
- In doctor.py, build the adapter with `self.lookup.git_host(config)`. On SERegistryError add no Team section: the Git host section already reports it. Keep the TeamCheck of the run on the instance, so that `doctor()` can call `record()` after `diagnose()`. `diagnose()` still writes nothing, as `hscaffold init` relies on it.
- Change the Notes of the Doctor class: it writes nothing but `team.me` of the personal settings, once, for a verified person.
- No token, email or file content is logged or printed.

Interface (the tests and the code meet on it): Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person, person_of, unheld_approvers() -> List[Tuple[kind, role]]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path(), read() (its team.me) and record_me(person_id) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `hscaffold.core.config.people.account.account.PeopleAccounts(path, team, find, logger=None)` with line_of(location: Tuple[Union[str, int], ...]) -> Optional[int]; `hscaffold.module.lifecycle.identity.identity.Identity(team, adapter, settings, logger=None)` with self_stated() -> bool and resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]]; `DoctorCheck` (section, status, subject, detail, fix), `CheckStatus` (OK, WARN, FAIL, INFO), `GitHostAdapter`, `GitAccount`, `Degradation`, `SEGitHostError` (existing).

Module `hscaffold.model.module.lifecycle.doctor.check.enums` (changed): CheckSection.TEAM = "team".

Module `hscaffold.module.lifecycle.doctor.team.team`:
class TeamCheck
  def __init__(self, path: Path, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None   (path is the harness.yaml)
  person: Optional[TeamPerson], the person checks() resolved, None before
  def checks(self) -> List[DoctorCheck]: all of section TEAM: one line per person in the order of the file, one per unheld approver, then the lines of `you`
  def record(self) -> bool: records person.id as team.me when a person was resolved and team.me is unset; a settings error is logged as a warning and gives False

Line of a person: subject = id; detail starts with "&lt;name>, roles &lt;role, role>, account &lt;git-account>".
  account found, of a person: OK
  account unknown (find_account gives None): WARN, detail adds ", unknown to the host (harness.yaml, line &lt;n>)" with the line of git-account, fix "Correct git-account in team.people of harness.yaml through a pull request."
  account of an automation: WARN, detail adds ", an automation and not a person (harness.yaml, line &lt;n>)", same fix
  Degradation, or an SEGitHostError: INFO, detail adds ", account not checked"; after an error the host is not called again for the next people
  active false: INFO, detail "&lt;name>, left the project", no call of the host
Line of an unheld approver: FAIL, subject "team.approvers.&lt;kind>", detail "no active person holds the role &lt;role> (harness.yaml, line &lt;n>)" with the line of the kind, fix "Give the role to a person, or name another role, through a pull request."
Lines of the user, subject "you":
  host with accounts, person found: OK "account &lt;login> is &lt;id>, roles &lt;role, role>"; when team.me is another id, also WARN "team.me is &lt;me>, but the account &lt;login> is &lt;id>", fix "Run: hscaffold whoami --set &lt;id>"
  account of no active person: FAIL "the account &lt;login> is in no active entry of team.people", fix "Ask the team lead to add it to team.people of harness.yaml through a pull request."
  account of an automation: INFO "the account &lt;login> is an automation, never an assignee"
  Degradation: INFO "account not read"; SEGitHostError: INFO "account not read: &lt;cause>", fix = its action
  host without accounts (plain Git), person stated: OK "you said you are &lt;id>, roles &lt;role, role>"; nothing stated: WARN "not stated: the Git host has no account", fix "Run: hscaffold whoami --set &lt;handle>, an id of team.people."
  settings that cannot be used (SEPersonalSettingsError): WARN, detail = its cause, fix = its action

Module `hscaffold.module.lifecycle.doctor.doctor` (changed): the constructor is unchanged; SECTION_TITLES[CheckSection.TEAM] = "Team", printed after the Git host section; diagnose() adds TeamCheck(...).checks() when harness.yaml has a team, git_host is true, drift_only is false and the adapter loads, with PersonalSettingsFile(home=roots.home), and writes nothing; doctor() calls record() after diagnose().

### <a id="k18"></a>K18: READMEs of the Git host adapters and the GitHub adapter page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/github/README.md`
- `src/hscaffold/extension/adapter/git/github/.graphify/`
- `src/hscaffold/extension/adapter/git/gitlab/README.md`
- `src/hscaffold/extension/adapter/git/gitlab/.graphify/`
- `src/hscaffold/extension/adapter/git/bitbucket/README.md`
- `src/hscaffold/extension/adapter/git/bitbucket/.graphify/`
- `src/hscaffold/extension/adapter/git/plain/README.md`
- `src/hscaffold/extension/adapter/git/plain/.graphify/`
- `docs/technical/adapters/github.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/github`, and the same for the folders gitlab, bitbucket and plain beside it, print nothing.

**Brief:**

Update the READMEs of the four Git host adapters, redraw their graphs, and say in the GitHub adapter page how the current account is found, with the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Read the code first, and describe only what it does.

Specifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md).

- github, gitlab, bitbucket: the account of the credential comes first; in a CI run, the verified actor replaces an automation's account or a credential that may not read its own; name the two environment variables of each host.
- plain: the `account/` folder, the handle stated once with `hscaffold whoami --set <handle>`, and that `git config` is never read for it.
- docs/technical/adapters/github.md: a short paragraph under Capabilities on `current_account` in GitHub Actions. Keep every other section as it is.

Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

### <a id="k17"></a>K17: READMEs of the configuration, its models and the lifecycle models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/README.md`
- `src/hscaffold/core/config/.graphify/`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`
- `src/hscaffold/model/module/lifecycle/README.md`
- `src/hscaffold/model/module/lifecycle/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/config`, the same with `--folder src/hscaffold/model/core/config` and with `--folder src/hscaffold/model/module/lifecycle` print nothing.

**Brief:**

Update three READMEs and redraw their graphs, with the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Read the code first, and describe only what it does.

Specifications: E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md).

- core/config: the `people/` folder (the line of a refusal, the check of the accounts, the personal settings file and its path on each system), and what `load` now says for a wrong person. Say that harness.yaml is shared and changes through a pull request, and that credentials and personal settings never go into it.
- model/core/config: the `team` section with a short YAML example of two people, the roles and the approvers, what is refused, and the `personal` models.
- model/module/lifecycle: the `team` section of the doctor report.

Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

### <a id="k19"></a>K19: READMEs of the lifecycle module and of the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/lifecycle/.graphify/`
- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and the same with `--folder src/hscaffold/command` print nothing.

**Brief:**

Update two READMEs and redraw their graphs, with the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Read the code first, and describe only what it does.

Specifications: UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), FL-F9-02 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md).

- module/lifecycle: the `identity/` and `whoami/` folders, the Team section of the doctor report with what each status means, and the newcomer's path: install, `hscaffold credentials set <host>`, `hscaffold doctor`, and on plain Git `hscaffold whoami --set <handle>`. Say that doctor writes only `team.me` in the personal settings.
- command: `hscaffold whoami` and its `--set` option, with its exit codes.

Name no command that does not exist yet, such as `hscaffold team add`. Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the person, role and approvers models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/team/person/test_person.py",
      "tests/model/core/config/team/role/test_role.py",
      "tests/model/core/config/team/approver/test_approver.py"
    ],
    "brief": "Write the tests of the three sub-models of the `team` section of harness.yaml, before the code exists.\n\nSpecifications: E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md).\n\nOne `Test<Model>` class per file with the six tests AGENT.md asks for (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), built with the kebab-case keys of the file (`git-account`, `pm-account`, `take-over`). Also cover:\n- an id with upper case, a space or an underscore is refused, and so is an id that is no string;\n- a person with no role is refused, and so is a boolean where a string is expected;\n- `active` accepts only a boolean and defaults to true;\n- `tracker_account` falls back to the Git account;\n- a credential key such as `token` in a person is refused with SEHarnessConfigCredential;\n- `may_take_over` is true for `lead` by default, false for any other role, and follows `take-over` when it is written;\n- an approval kind other than plan, push or release is refused with SEHarnessConfigUnknownKey, a missing kind with SEHarnessConfigMissingKey, and an empty list of roles is refused.\n\nFollow tests/model/core/config/rule/test_config.py for the style. Import only names the interface pins.\n\nInterface (the tests and the code meet on it): Base of every model: `hscaffold.model.core.config.harness_section.HarnessSection` (exists: kebab-case keys, extra keys refused with SEHarnessConfigUnknownKey, a missing required key with SEHarnessConfigMissingKey, a credential key with SEHarnessConfigCredential, all three from `hscaffold.model.core.config.harness.config.exception`).\n\nModule `hscaffold.model.core.config.team.person.person`:\nclass TeamPerson(HarnessSection)\n  SECTION: ClassVar[str] = \"team.people\"\n  ID_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  id: str (required, matches ID_PATTERN)\n  name: str (required, non-empty, stripped)\n  git_account: str (key git-account, required, non-empty, stripped)\n  pm_account: Optional[str] = None (key pm-account, non-empty when given)\n  roles: List[str] (required, at least one, each matches ID_PATTERN, none twice)\n  email: Optional[str] = None (non-empty and holds \"@\" when given)\n  active: bool = True (None becomes True, only a bool is accepted)\n  @property tracker_account -> str: pm_account, else git_account\nPackage `hscaffold.model.core.config.team.person.exception` (file team_person_exceptions.py): SEInvalidTeamPersonException(SEInvalidHarnessConfigException), then SETeamPersonInvalidActive, SETeamPersonInvalidEmail, SETeamPersonInvalidGitAccount, SETeamPersonInvalidId, SETeamPersonInvalidName, SETeamPersonInvalidPmAccount, SETeamPersonInvalidRoles.\n\nModule `hscaffold.model.core.config.team.role.role`:\nclass TeamRole(HarnessSection)\n  SECTION: ClassVar[str] = \"team.roles\"\n  NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  LEAD: ClassVar[str] = \"lead\"\n  name: str (required, matches NAME_PATTERN)\n  description: Optional[str] = None (one non-empty line when given)\n  take_over: Optional[bool] = None (key take-over, only a bool when given)\n  @property may_take_over -> bool: take_over when written, else name == LEAD\nPackage `hscaffold.model.core.config.team.role.exception` (file team_role_exceptions.py): SEInvalidTeamRoleException(SEInvalidHarnessConfigException), then SETeamRoleInvalidDescription, SETeamRoleInvalidName, SETeamRoleInvalidTakeOver.\n\nModule `hscaffold.model.core.config.team.approver.approver`:\nclass TeamApprovers(HarnessSection)\n  SECTION: ClassVar[str] = \"team.approvers\"\n  plan: List[str]; push: List[str]; release: List[str] (each required, a non-empty list of non-empty role names, stripped, none twice)\n  def by_kind(self) -> Dict[str, List[str]]: the roles by kind, in the order plan, push, release\nPackage `hscaffold.model.core.config.team.approver.exception` (file team_approvers_exceptions.py): SEInvalidTeamApproversException(SEInvalidHarnessConfigException), then SETeamApproversInvalidPlan, SETeamApproversInvalidPush, SETeamApproversInvalidRelease.",
    "done_when": "`uv run pytest --collect-only -q tests/model/core/config/team/person tests/model/core/config/team/role tests/model/core/config/team/approver` fails only on the import of the modules the interface names, and `uv run ruff check` passes on the three files.",
    "interface": "Base of every model: `hscaffold.model.core.config.harness_section.HarnessSection` (exists: kebab-case keys, extra keys refused with SEHarnessConfigUnknownKey, a missing required key with SEHarnessConfigMissingKey, a credential key with SEHarnessConfigCredential, all three from `hscaffold.model.core.config.harness.config.exception`).\n\nModule `hscaffold.model.core.config.team.person.person`:\nclass TeamPerson(HarnessSection)\n  SECTION: ClassVar[str] = \"team.people\"\n  ID_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  id: str (required, matches ID_PATTERN)\n  name: str (required, non-empty, stripped)\n  git_account: str (key git-account, required, non-empty, stripped)\n  pm_account: Optional[str] = None (key pm-account, non-empty when given)\n  roles: List[str] (required, at least one, each matches ID_PATTERN, none twice)\n  email: Optional[str] = None (non-empty and holds \"@\" when given)\n  active: bool = True (None becomes True, only a bool is accepted)\n  @property tracker_account -> str: pm_account, else git_account\nPackage `hscaffold.model.core.config.team.person.exception` (file team_person_exceptions.py): SEInvalidTeamPersonException(SEInvalidHarnessConfigException), then SETeamPersonInvalidActive, SETeamPersonInvalidEmail, SETeamPersonInvalidGitAccount, SETeamPersonInvalidId, SETeamPersonInvalidName, SETeamPersonInvalidPmAccount, SETeamPersonInvalidRoles.\n\nModule `hscaffold.model.core.config.team.role.role`:\nclass TeamRole(HarnessSection)\n  SECTION: ClassVar[str] = \"team.roles\"\n  NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  LEAD: ClassVar[str] = \"lead\"\n  name: str (required, matches NAME_PATTERN)\n  description: Optional[str] = None (one non-empty line when given)\n  take_over: Optional[bool] = None (key take-over, only a bool when given)\n  @property may_take_over -> bool: take_over when written, else name == LEAD\nPackage `hscaffold.model.core.config.team.role.exception` (file team_role_exceptions.py): SEInvalidTeamRoleException(SEInvalidHarnessConfigException), then SETeamRoleInvalidDescription, SETeamRoleInvalidName, SETeamRoleInvalidTakeOver.\n\nModule `hscaffold.model.core.config.team.approver.approver`:\nclass TeamApprovers(HarnessSection)\n  SECTION: ClassVar[str] = \"team.approvers\"\n  plan: List[str]; push: List[str]; release: List[str] (each required, a non-empty list of non-empty role names, stripped, none twice)\n  def by_kind(self) -> Dict[str, List[str]]: the roles by kind, in the order plan, push, release\nPackage `hscaffold.model.core.config.team.approver.exception` (file team_approvers_exceptions.py): SEInvalidTeamApproversException(SEInvalidHarnessConfigException), then SETeamApproversInvalidPlan, SETeamApproversInvalidPush, SETeamApproversInvalidRelease.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the team section and of its place in harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/team/test_config.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Write the tests of the whole `team` section and extend the tests of HarnessConfig, before the code exists.\n\nSpecifications: UC-F9-01 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md).\n\nIn tests/model/core/config/team/test_config.py, one class TestTeamConfig with the six tests AGENT.md asks for of a model, and:\n- two people with the same id, or the same git-account whatever its case, are refused with SETeamConfigDuplicatePerson and the location of the second one;\n- an unknown role of a person, and of an approval kind, is refused with SETeamConfigUnknownRole, its location, and a message that lists the roles that exist;\n- an invalid person is refused with SETeamConfigInvalidPeople, whose location names the index and whose `__cause__` is the person's own exception, also for a credential key and an unknown key of the person;\n- an invalid role and an invalid approvers section are refused the same way with their own exceptions;\n- `person`, `person_of` (any case, a person who left included, None for an unknown login) and `unheld_approvers` (a role held only by a person with `active: false` is unheld).\n\nIn tests/model/core/config/harness/config/test_config.py, keep every test and change `test_the_fields_follow_the_order_of_the_file` so that `team` comes last, after `rules`. Add: a config without a `team` key has `team` None and dumps no `team` key; a `team` mapping becomes a TeamConfig; `team: null` stays None; the personal setting `team.me` is refused with SEHarnessConfigUnknownKey; a top-level `colour` and a top-level `token` are refused.\n\nInterface (the tests and the code meet on it): Existing: `hscaffold.model.core.config.harness_section.HarnessSection`; `SEInvalidHarnessConfigException`, `SEHarnessConfigCredential`, `SEHarnessConfigMissingKey`, `SEHarnessConfigUnknownKey` of `hscaffold.model.core.config.harness.config.exception`.\n\nSub-models used: `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, pm_account, roles: List[str], email, active: bool = True), `hscaffold.model.core.config.team.role.role.TeamRole` (name, description, take_over), `hscaffold.model.core.config.team.approver.approver.TeamApprovers` (plan, push, release: List[str]; by_kind() -> Dict[str, List[str]] in the order plan, push, release). Their exceptions subclass SEInvalidHarnessConfigException.\n\nModule `hscaffold.model.core.config.team.config`:\nclass TeamConfig(HarnessSection)\n  SECTION: ClassVar[str] = \"team\"\n  people: List[TeamPerson] (required, at least one)\n  roles: List[TeamRole] (required, at least one)\n  approvers: TeamApprovers (required)\n  def person(self, person_id: str) -> Optional[TeamPerson]: the person of that exact id\n  def person_of(self, login: str) -> Optional[TeamPerson]: the person whose git_account is the login, compared with casefold(), a person who left included\n  def unheld_approvers(self) -> List[Tuple[str, str]]: the (kind, role) pairs of approvers whose role no active person holds, in the order plan, push, release\n\nPackage `hscaffold.model.core.config.team.exception` (file team_config_exceptions.py):\nclass SEInvalidTeamConfigException(SEInvalidHarnessConfigException)\n  def __init__(self, cause: str, action: str, location: Tuple[Union[str, int], ...] = ()) -> None\n  location: Tuple[Union[str, int], ...], the path of the refused value from the root of harness.yaml\nSubclasses and their locations:\n  SETeamConfigDuplicatePerson: (\"team\", \"people\", <index of the second>, \"id\" or \"git-account\")\n  SETeamConfigInvalidApprovers: (\"team\", \"approvers\")\n  SETeamConfigInvalidPeople: (\"team\", \"people\") for a value that is no non-empty list, (\"team\", \"people\", <index>) for one person, the person's exception being its __cause__ and its cause text being kept in the message\n  SETeamConfigInvalidRoles: (\"team\", \"roles\"), or (\"team\", \"roles\", <index>) for one role or for a role name given twice\n  SETeamConfigUnknownRole: (\"team\", \"people\", <index>, \"roles\") or (\"team\", \"approvers\", <kind>); its cause names the person id or the kind and the role, its action lists the roles that exist\n\nModule `hscaffold.model.core.config.harness.config.config` (changed): HarnessConfig gets, after `rules`, the field `team: Optional[TeamConfig] = None` and the before-validator `validate_team`, which leaves None and any other value as they are.",
    "done_when": "`uv run pytest --collect-only -q tests/model/core/config/team/test_config.py tests/model/core/config/harness/config/test_config.py` fails only on the import of modules the interface names, and `uv run ruff check` passes on both files.",
    "interface": "Existing: `hscaffold.model.core.config.harness_section.HarnessSection`; `SEInvalidHarnessConfigException`, `SEHarnessConfigCredential`, `SEHarnessConfigMissingKey`, `SEHarnessConfigUnknownKey` of `hscaffold.model.core.config.harness.config.exception`.\n\nSub-models used: `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, pm_account, roles: List[str], email, active: bool = True), `hscaffold.model.core.config.team.role.role.TeamRole` (name, description, take_over), `hscaffold.model.core.config.team.approver.approver.TeamApprovers` (plan, push, release: List[str]; by_kind() -> Dict[str, List[str]] in the order plan, push, release). Their exceptions subclass SEInvalidHarnessConfigException.\n\nModule `hscaffold.model.core.config.team.config`:\nclass TeamConfig(HarnessSection)\n  SECTION: ClassVar[str] = \"team\"\n  people: List[TeamPerson] (required, at least one)\n  roles: List[TeamRole] (required, at least one)\n  approvers: TeamApprovers (required)\n  def person(self, person_id: str) -> Optional[TeamPerson]: the person of that exact id\n  def person_of(self, login: str) -> Optional[TeamPerson]: the person whose git_account is the login, compared with casefold(), a person who left included\n  def unheld_approvers(self) -> List[Tuple[str, str]]: the (kind, role) pairs of approvers whose role no active person holds, in the order plan, push, release\n\nPackage `hscaffold.model.core.config.team.exception` (file team_config_exceptions.py):\nclass SEInvalidTeamConfigException(SEInvalidHarnessConfigException)\n  def __init__(self, cause: str, action: str, location: Tuple[Union[str, int], ...] = ()) -> None\n  location: Tuple[Union[str, int], ...], the path of the refused value from the root of harness.yaml\nSubclasses and their locations:\n  SETeamConfigDuplicatePerson: (\"team\", \"people\", <index of the second>, \"id\" or \"git-account\")\n  SETeamConfigInvalidApprovers: (\"team\", \"approvers\")\n  SETeamConfigInvalidPeople: (\"team\", \"people\") for a value that is no non-empty list, (\"team\", \"people\", <index>) for one person, the person's exception being its __cause__ and its cause text being kept in the message\n  SETeamConfigInvalidRoles: (\"team\", \"roles\"), or (\"team\", \"roles\", <index>) for one role or for a role name given twice\n  SETeamConfigUnknownRole: (\"team\", \"people\", <index>, \"roles\") or (\"team\", \"approvers\", <kind>); its cause names the person id or the kind and the role, its action lists the roles that exist\n\nModule `hscaffold.model.core.config.harness.config.config` (changed): HarnessConfig gets, after `rules`, the field `team: Optional[TeamConfig] = None` and the before-validator `validate_team`, which leaves None and any other value as they are.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the personal settings and their file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/personal/test_settings.py",
      "tests/model/core/config/personal/team/test_team.py",
      "tests/core/config/people/settings/test_settings.py",
      "tests/core/config/people/settings/exception/test_personal_settings_errors.py"
    ],
    "brief": "Write the tests of the personal settings: the models and the file that holds `team.me` outside the repository.\n\nSpecifications: E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), platforms (docs/specs/05-non-functional/platforms.md).\n\nModels: the six tests AGENT.md asks for of each model, and the refusal of a shared key (`team.approvers`), of an unknown key and of a credential key.\n\nFile, always under `tmp_path`, never the real home:\n- the path on each system, with `platform` given as linux, darwin and win32: `.config/hscaffold/settings.yaml`, `Library/Application Support/hscaffold/settings.yaml` and, on Windows, `%APPDATA%` when the home is the user's own, else `AppData/Roaming` under the home given;\n- a missing file and an empty file read as empty settings, and reading writes nothing;\n- `record_me` creates the folders and the file, returns True, then False the second time with the same id, with the file left untouched;\n- recording another id replaces the first;\n- the bytes written are exactly `team:\\n  me: ana\\n`, the same on the three systems;\n- an unknown key, a shared key and a token are refused with SEPersonalSettingsInvalid naming the file, text that is no YAML or no UTF-8 with SEPersonalSettingsUnreadable, and a folder that cannot be created (a file stands in its place) with SEPersonalSettingsUnwritable;\n- no value is in a log record.\n\nCompare paths as `Path` objects, so that the tests pass on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.team.team`:\nclass PersonalTeam(HarnessSection)\n  SECTION: ClassVar[str] = \"team\"\n  ID_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  me: Optional[str] = None (the id of a person of team.people, matches ID_PATTERN when given)\nPackage `hscaffold.model.core.config.personal.team.exception` (file personal_team_exceptions.py): SEInvalidPersonalTeamException(SEInvalidHarnessConfigException), SEPersonalTeamInvalidMe.\n\nModule `hscaffold.model.core.config.personal.settings`:\nclass PersonalSettings(HarnessSection)\n  SECTION: ClassVar[str] = \"\"\n  team: PersonalTeam = PersonalTeam() (None becomes the default)\nPackage `hscaffold.model.core.config.personal.exception` (file personal_settings_exceptions.py): SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException), SEPersonalSettingsInvalidTeam (raised when team is neither a mapping, None nor a PersonalTeam).\n\nModule `hscaffold.core.config.people.settings.settings`:\nclass PersonalSettingsFile\n  def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   (defaults: Path.home(), os.environ, sys.platform)\n  def path(self) -> Path\n    linux and any other system: <home>/.config/hscaffold/settings.yaml\n    darwin: <home>/Library/Application Support/hscaffold/settings.yaml\n    win32: <APPDATA>/hscaffold/settings.yaml when APPDATA is set and home is Path.home(), else <home>/AppData/Roaming/hscaffold/settings.yaml\n  def read(self) -> PersonalSettings: empty settings for a missing or empty file\n  def record_me(self, person_id: str) -> bool: True when the file was written, False when it already held the id\nPackage `hscaffold.core.config.people.settings.exception` (file personal_settings_errors.py): SEPersonalSettingsError(SEError), SEPersonalSettingsInvalid (EXIT_CODE ExitCode.USAGE), SEPersonalSettingsUnreadable, SEPersonalSettingsUnwritable. The cause of each names the path of the file.",
    "done_when": "`uv run pytest --collect-only -q tests/model/core/config/personal tests/core/config/people/settings` fails only on the import of the modules the interface names, and `uv run ruff check` passes on the four files.",
    "interface": "Module `hscaffold.model.core.config.personal.team.team`:\nclass PersonalTeam(HarnessSection)\n  SECTION: ClassVar[str] = \"team\"\n  ID_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  me: Optional[str] = None (the id of a person of team.people, matches ID_PATTERN when given)\nPackage `hscaffold.model.core.config.personal.team.exception` (file personal_team_exceptions.py): SEInvalidPersonalTeamException(SEInvalidHarnessConfigException), SEPersonalTeamInvalidMe.\n\nModule `hscaffold.model.core.config.personal.settings`:\nclass PersonalSettings(HarnessSection)\n  SECTION: ClassVar[str] = \"\"\n  team: PersonalTeam = PersonalTeam() (None becomes the default)\nPackage `hscaffold.model.core.config.personal.exception` (file personal_settings_exceptions.py): SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException), SEPersonalSettingsInvalidTeam (raised when team is neither a mapping, None nor a PersonalTeam).\n\nModule `hscaffold.core.config.people.settings.settings`:\nclass PersonalSettingsFile\n  def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   (defaults: Path.home(), os.environ, sys.platform)\n  def path(self) -> Path\n    linux and any other system: <home>/.config/hscaffold/settings.yaml\n    darwin: <home>/Library/Application Support/hscaffold/settings.yaml\n    win32: <APPDATA>/hscaffold/settings.yaml when APPDATA is set and home is Path.home(), else <home>/AppData/Roaming/hscaffold/settings.yaml\n  def read(self) -> PersonalSettings: empty settings for a missing or empty file\n  def record_me(self, person_id: str) -> bool: True when the file was written, False when it already held the id\nPackage `hscaffold.core.config.people.settings.exception` (file personal_settings_errors.py): SEPersonalSettingsError(SEError), SEPersonalSettingsInvalid (EXIT_CODE ExitCode.USAGE), SEPersonalSettingsUnreadable, SEPersonalSettingsUnwritable. The cause of each names the path of the file.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the line of a refusal and of the accounts of the people",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/config/people/line/test_line.py",
      "tests/core/config/people/account/test_account.py",
      "tests/core/config/people/exception/test_people_errors.py",
      "tests/core/config/people/test_load.py"
    ],
    "brief": "Write the tests that a wrong person of harness.yaml is refused with the file and the line.\n\nSpecifications: UC-F9-01 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).\n\n- test_line.py (TestPeopleLine): a key, a list item, a key of a list item, flow style, comments and blank lines, CRLF line ends, a step that does not exist (the line of the last step found), an empty location and an empty text (None).\n- test_load.py (TestPeopleLoad): write a whole harness.yaml with two people under `tmp_path` and load it with HarnessConfigFile. It loads and gives both people. An unknown role, a duplicate id, a duplicate account, a person with no role, an unknown field and a `token` key of the second person are each refused, with the path and the exact line number in `cause`. `team.me` and a top-level `colour` are refused, so that no personal setting is in the shared file. An error outside `team` keeps its message `<path>: <cause>`, with no line. A file written back with HarnessConfigFile.write then loaded gives the same team.\n- test_account.py (TestPeopleAccounts): with a plain function as `find`, check() passes when every account is a person; it raises SEPeopleAccountUnknown with the line of `git-account`, the person and the account when one is unknown; SEPeopleAccountAutomation for an automation; a Degradation and a person with `active: false` are skipped, the latter without a call of `find`.\n- test_people_errors.py: the family, its base and its exit codes.\n\nInterface (the tests and the code meet on it): Models used: `hscaffold.model.core.config.team.config.TeamConfig` (people: List[TeamPerson], roles: List[TeamRole], approvers: TeamApprovers); `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, roles, active); `SEInvalidTeamConfigException` of `hscaffold.model.core.config.team.exception` with `location: Tuple[Union[str, int], ...]` and its subclasses SETeamConfigDuplicatePerson, SETeamConfigInvalidApprovers, SETeamConfigInvalidPeople, SETeamConfigInvalidRoles, SETeamConfigUnknownRole; `HarnessConfig.team: Optional[TeamConfig]`. Locations: (\"team\", \"people\", i) for an invalid person, (\"team\", \"people\", i, \"id\" or \"git-account\") for a duplicate, (\"team\", \"people\", i, \"roles\") for an unknown role. Existing: `GitAccount` (login, display_name, kind: GitAccountKind) of `hscaffold.model.extension.adapter.git.account.account`, `Degradation` (operation, reason, instead, off) of `hscaffold.model.extension.adapter.git.degradation.degradation`.\n\nModule `hscaffold.core.config.people.line.line`:\nclass PeopleLine\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line, from 1, of the key or list item the location leads to in the YAML text; the line of the last step found when a step is missing; None for an empty location, a first step that is missing or a text that holds no YAML node\n\nModule `hscaffold.core.config.people.account.account`:\nclass PeopleAccounts\n  def __init__(self, path: Path, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]], logger: Optional[Logger] = None) -> None\n  def line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line in the file at path\n  def check(self) -> None: for each active person, in order, calls find(git_account); raises SEPeopleAccountUnknown for None and SEPeopleAccountAutomation for an account of kind GitAccountKind.AUTOMATION; a Degradation is skipped; an error of find propagates\nPackage `hscaffold.core.config.people.exception` (file people_errors.py): SEPeopleError(SEError), SEPeopleAccountAutomation, SEPeopleAccountUnknown, both with EXIT_CODE ExitCode.USAGE. Their cause reads `<path>, line <n>: ...` and names the person id and the account.\n\nModule `hscaffold.core.config.file` (changed): HarnessConfigFile.load(path: Path) -> HarnessConfig raises the same exception type as before; when it is an SEInvalidTeamConfigException whose location gives a line, its cause reads `<path>, line <n>: <cause>`, else `<path>: <cause>` as today.",
    "done_when": "`uv run pytest --collect-only -q tests/core/config/people/line tests/core/config/people/account tests/core/config/people/exception tests/core/config/people/test_load.py` fails only on the import of the modules the interface names, and `uv run ruff check` passes on the four files.",
    "interface": "Models used: `hscaffold.model.core.config.team.config.TeamConfig` (people: List[TeamPerson], roles: List[TeamRole], approvers: TeamApprovers); `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, roles, active); `SEInvalidTeamConfigException` of `hscaffold.model.core.config.team.exception` with `location: Tuple[Union[str, int], ...]` and its subclasses SETeamConfigDuplicatePerson, SETeamConfigInvalidApprovers, SETeamConfigInvalidPeople, SETeamConfigInvalidRoles, SETeamConfigUnknownRole; `HarnessConfig.team: Optional[TeamConfig]`. Locations: (\"team\", \"people\", i) for an invalid person, (\"team\", \"people\", i, \"id\" or \"git-account\") for a duplicate, (\"team\", \"people\", i, \"roles\") for an unknown role. Existing: `GitAccount` (login, display_name, kind: GitAccountKind) of `hscaffold.model.extension.adapter.git.account.account`, `Degradation` (operation, reason, instead, off) of `hscaffold.model.extension.adapter.git.degradation.degradation`.\n\nModule `hscaffold.core.config.people.line.line`:\nclass PeopleLine\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line, from 1, of the key or list item the location leads to in the YAML text; the line of the last step found when a step is missing; None for an empty location, a first step that is missing or a text that holds no YAML node\n\nModule `hscaffold.core.config.people.account.account`:\nclass PeopleAccounts\n  def __init__(self, path: Path, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]], logger: Optional[Logger] = None) -> None\n  def line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line in the file at path\n  def check(self) -> None: for each active person, in order, calls find(git_account); raises SEPeopleAccountUnknown for None and SEPeopleAccountAutomation for an account of kind GitAccountKind.AUTOMATION; a Degradation is skipped; an error of find propagates\nPackage `hscaffold.core.config.people.exception` (file people_errors.py): SEPeopleError(SEError), SEPeopleAccountAutomation, SEPeopleAccountUnknown, both with EXIT_CODE ExitCode.USAGE. Their cause reads `<path>, line <n>: ...` and names the person id and the account.\n\nModule `hscaffold.core.config.file` (changed): HarnessConfigFile.load(path: Path) -> HarnessConfig raises the same exception type as before; when it is an SEInvalidTeamConfigException whose location gives a line, its cause reads `<path>, line <n>: <cause>`, else `<path>: <cause>` as today.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the person behind each account of the Git hosts",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/account/conftest.py",
      "tests/extension/adapter/git/account/ci_host.py",
      "tests/extension/adapter/git/account/test_actor.py",
      "tests/extension/adapter/git/account/test_host.py",
      "tests/extension/adapter/git/account/test_plain.py",
      "tests/extension/adapter/git/account/cassette/gitlab-actor.yaml",
      "tests/extension/adapter/git/account/cassette/bitbucket-actor.yaml"
    ],
    "brief": "Write the tests of the account each Git host adapter gives: the credential's, the verified actor of a CI run, and the handle stated on plain Git.\n\nSpecifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md, criteria 1, 5, 6 and 7), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), platforms (docs/specs/05-non-functional/platforms.md).\n\n- test_actor.py (TestCiActor), on `ci_host.py`, a small subclass of `tests.module.lifecycle.doctor.git.stand_in_host.StandInHost` with its own CI_FLAG and CI_ACTOR, a `find_account` that answers from a dictionary, and a `current_account` that calls `_verified_account`: a person's account is returned with no look-up, in CI too; an automation's account becomes the actor in CI, and stays itself outside CI; a refused credential gives the actor in CI and propagates outside it; an actor the host does not know, or that is an automation, is never returned; an unreachable host propagates.\n- test_host.py (TestHostActor): on the real GitHub, GitLab and Bitbucket adapters against the existing local replay servers (`tests.contract.git.host.github.replay.server.GitHubReplay`, `tests.contract.git.host.gitlab.recorded.server.RecordedGitLab`, `tests.contract.git.host.bitbucket.fake.server.server.RecordedBitbucketServer`, used as their own conftest files do), with the automation's account behind the token and the CI variables set with monkeypatch: the answer is the actor, and the token is in no answer and no log record.\n- test_plain.py (TestPlainAccount): in a real clone made under `tmp_path` whose `git config user.name` and `user.email` are set, `current_account()` gives an off Degradation that names `hscaffold whoami --set`; once the personal settings hold `team.me`, it gives the person's `git-account` and name; an id that is not in team.people, a person who left, a missing or invalid harness.yaml and unreadable settings give the Degradation. No answer ever holds the name or email of the Git configuration.\n\nIn conftest.py, an autouse fixture removes GITHUB_ACTIONS, GITHUB_ACTOR, GITLAB_CI, GITLAB_USER_LOGIN, BITBUCKET_BUILD_NUMBER and BITBUCKET_STEP_TRIGGERER_UUID from the environment, as these tests run in CI too. Every settings file is under `tmp_path`.\n\nInterface (the tests and the code meet on it): Existing: `GitAccount` (login: str, display_name: Optional[str], kind: GitAccountKind PERSON or AUTOMATION) of `hscaffold.model.extension.adapter.git.account.account`; `Degradation` (operation, reason, instead, off); `SEGitHostRefusedError`, `SEGitHostUnauthorizedError`, `SEGitHostUnreachableError` of `hscaffold.model.extension.adapter.git.exception`.\n\nModule `hscaffold.extension.adapter.git.host` (changed), class GitHostAdapter(ABC):\n  CI_FLAG: ClassVar[str] = \"\"   (the environment variable the host's CI sets in a run)\n  CI_ACTOR: ClassVar[str] = \"\"   (the environment variable that holds the actor of the run)\n  def _ci_account(self) -> Optional[GitAccount]: find_account(ci_actor()) when it is a GitAccount of kind PERSON, else None\n  def _verified_account(self, read: Callable[[], GitAccount]) -> GitAccount: the account read() gives; when it is an AUTOMATION, the _ci_account() if there is one, else the automation; when read raises SEGitHostRefusedError or SEGitHostUnauthorizedError, the _ci_account() if there is one, else the error propagates\n  def ci_actor(self) -> Optional[str]: the stripped value of CI_ACTOR in os.environ, read at each call, when CI_FLAG is set and not empty, else None\nGitHubAdapter: CI_FLAG \"GITHUB_ACTIONS\", CI_ACTOR \"GITHUB_ACTOR\". GitLabAdapter: CI_FLAG \"GITLAB_CI\", CI_ACTOR \"GITLAB_USER_LOGIN\". BitbucketAdapter: CI_FLAG \"BITBUCKET_BUILD_NUMBER\", CI_ACTOR \"BITBUCKET_STEP_TRIGGERER_UUID\". The current_account() of each returns self._verified_account(...) of its own read; its signature is unchanged.\n\nModule `hscaffold.extension.adapter.git.plain.account.account`:\nclass PlainAccount\n  CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n  def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None) -> None\n  def read(self) -> Optional[GitAccount]: GitAccount(login=person.git_account, display_name=person.name, kind=PERSON) of the active person of team.people whose id is team.me of the personal settings; None when harness.yaml is missing, invalid or has no team, when nothing is stated, when the id is unknown or the person left, or when the settings cannot be used (logged as a warning)\nModule `hscaffold.extension.adapter.git.plain.plain` (changed): PlainGitAdapter.__init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, root: Optional[Path] = None, executable: str = \"git\", settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None); attribute account: PlainAccount; current_account() gives account.read(), else the off Degradation of \"current_account\" whose instead is \"State who you are once: hscaffold whoami --set <handle>, an id of team.people.\" find_account() stays off.\n\nUsed: `hscaffold.core.config.people.settings.settings.PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool.",
    "done_when": "`uv run pytest --collect-only -q tests/extension/adapter/git/account` fails only on the import of the modules the interface names, and `uv run ruff check tests/extension/adapter/git/account` passes.",
    "interface": "Existing: `GitAccount` (login: str, display_name: Optional[str], kind: GitAccountKind PERSON or AUTOMATION) of `hscaffold.model.extension.adapter.git.account.account`; `Degradation` (operation, reason, instead, off); `SEGitHostRefusedError`, `SEGitHostUnauthorizedError`, `SEGitHostUnreachableError` of `hscaffold.model.extension.adapter.git.exception`.\n\nModule `hscaffold.extension.adapter.git.host` (changed), class GitHostAdapter(ABC):\n  CI_FLAG: ClassVar[str] = \"\"   (the environment variable the host's CI sets in a run)\n  CI_ACTOR: ClassVar[str] = \"\"   (the environment variable that holds the actor of the run)\n  def _ci_account(self) -> Optional[GitAccount]: find_account(ci_actor()) when it is a GitAccount of kind PERSON, else None\n  def _verified_account(self, read: Callable[[], GitAccount]) -> GitAccount: the account read() gives; when it is an AUTOMATION, the _ci_account() if there is one, else the automation; when read raises SEGitHostRefusedError or SEGitHostUnauthorizedError, the _ci_account() if there is one, else the error propagates\n  def ci_actor(self) -> Optional[str]: the stripped value of CI_ACTOR in os.environ, read at each call, when CI_FLAG is set and not empty, else None\nGitHubAdapter: CI_FLAG \"GITHUB_ACTIONS\", CI_ACTOR \"GITHUB_ACTOR\". GitLabAdapter: CI_FLAG \"GITLAB_CI\", CI_ACTOR \"GITLAB_USER_LOGIN\". BitbucketAdapter: CI_FLAG \"BITBUCKET_BUILD_NUMBER\", CI_ACTOR \"BITBUCKET_STEP_TRIGGERER_UUID\". The current_account() of each returns self._verified_account(...) of its own read; its signature is unchanged.\n\nModule `hscaffold.extension.adapter.git.plain.account.account`:\nclass PlainAccount\n  CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n  def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None) -> None\n  def read(self) -> Optional[GitAccount]: GitAccount(login=person.git_account, display_name=person.name, kind=PERSON) of the active person of team.people whose id is team.me of the personal settings; None when harness.yaml is missing, invalid or has no team, when nothing is stated, when the id is unknown or the person left, or when the settings cannot be used (logged as a warning)\nModule `hscaffold.extension.adapter.git.plain.plain` (changed): PlainGitAdapter.__init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, root: Optional[Path] = None, executable: str = \"git\", settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None); attribute account: PlainAccount; current_account() gives account.read(), else the off Degradation of \"current_account\" whose instead is \"State who you are once: hscaffold whoami --set <handle>, an id of team.people.\" find_account() stays off.\n\nUsed: `hscaffold.core.config.people.settings.settings.PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the identity and of hscaffold whoami",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/identity/team_host.py",
      "tests/module/lifecycle/identity/test_identity.py",
      "tests/module/lifecycle/whoami/conftest.py",
      "tests/module/lifecycle/whoami/helpers.py",
      "tests/module/lifecycle/whoami/test_statement.py",
      "tests/module/lifecycle/whoami/test_question.py",
      "tests/module/lifecycle/exception/test_lifecycle_errors.py",
      "tests/command/test_whoami.py"
    ],
    "brief": "Write the tests of who the machine's user is in the team, and of the command that shows or records it.\n\nSpecifications: D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md).\n\n- team_host.py: one stand-in adapter class, a subclass of `tests.module.lifecycle.doctor.git.stand_in_host.StandInHost`, whose `current_account` and `find_account` give what the test told it and whose CAPABILITIES hold or leave out GitHostCapability.ACCOUNTS.\n- test_identity.py (TestIdentity): hosted and self-stated hosts, an account of no person, an automation, a person who left, a Degradation, an error that propagates.\n- whoami tests, with real folders under `tmp_path`, `tests.module.lifecycle.tty.TtyProbe` for the answers, a harness.yaml of two people and a lookup on a registry as in tests/module/lifecycle/doctor/helpers.py (`tests.module.lifecycle.fixed_lookup.FixedLookup`): on plain Git with nothing stated, a terminal is asked exactly once and the answer is recorded, and the next run asks nothing; with no terminal it asks nothing, fails and names `hscaffold whoami --set`; `--set` records the answer, and can correct it; an unknown handle and a person who left are refused and list the ids; on a host with accounts, the verified person is shown and recorded, and `--set` with another person's id is refused; a harness.yaml with no team is refused. harness.yaml never changes. In a clone whose `git config user.name` names another person, that name appears nowhere.\n- test_lifecycle_errors.py: keep every test and add the three new errors.\n- tests/command/test_whoami.py (TestWhoamiCommand): the command is registered in the application with its help, `--set` passes the handle, and the exit code is the flow's. Use typer's CliRunner, with the current folder and the home moved to `tmp_path` by monkeypatch (HOME, USERPROFILE and APPDATA), so that no real file is touched on any system.\n\nInterface (the tests and the code meet on it): Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person(person_id) -> Optional[TeamPerson], person_of(login) -> Optional[TeamPerson]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; `GitHostAdapter`, `GitAccount`, `Degradation`, `GitHostCapability.ACCOUNTS` (existing); `LifecycleFlow`, `AdapterLookup.git_host(config)`, `ScopeRoots(project, home)`, `TerminalConsole`, `ExitCode` (existing).\n\nModule `hscaffold.module.lifecycle.identity.identity`:\nclass Identity\n  def __init__(self, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None\n  def self_stated(self) -> bool: True when GitHostCapability.ACCOUNTS is not in adapter.CAPABILITIES\n  def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]\n    self-stated host: (None, the active person whose id is team.me of the settings, or None), with no call of the adapter\n    other host: the account of adapter.current_account() (None for a Degradation) and its active person by person_of; the person is None for an automation, an unknown account or a person who left; an SEGitHostError propagates\n\nModule `hscaffold.module.lifecycle.whoami.whoami`:\nclass Whoami(LifecycleFlow)\n  COMMAND: ClassVar[str] = \"whoami\"\n  QUESTION: ClassVar[str] = \"Who are you? Type your id in team.people.\"\n  def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None   (settings default: PersonalSettingsFile(home=roots.home))\n  def whoami(self, handle: Optional[str] = None) -> ExitCode\n    handle given: checks it, records it in the settings, prints the person's id, name and roles, SUCCESS\n    none given: prints the person when resolved and records the id when team.me is unset, SUCCESS; on a self-stated host with nothing stated, asks QUESTION once when console.probe.is_interactive(), and treats the answer as a handle given; with no terminal, no answer or an account of no person, prints what is missing and the next step, FAILURE\n    Nothing is written but the personal settings file.\nPackage `hscaffold.module.lifecycle.exception` gets, in lifecycle_errors.py, three SELifecycleError with EXIT_CODE ExitCode.USAGE: SELifecycleAccountMismatch (a handle that is not the person of the verified account, naming the account and both ids, or that the host cannot verify), SELifecyclePersonUnknown (a handle that is no active person, its action listing the ids), SELifecycleTeamMissing (harness.yaml has no team section).\n\nModule `hscaffold.command.whoami`:\nclass WhoamiCommand(LifecycleCommand)\n  NAME: ClassVar[str] = \"whoami\"; HELP: ClassVar[str]; SET_HELP: ClassVar[str]\n  def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]\n  def whoami(self, ctx: typer.Context, handle: Annotated[Optional[str], typer.Option(\"--set\", help=WhoamiCommand.SET_HELP)] = None) -> None\nRegistered by HscaffoldCommand.application() of `hscaffold.command.hscaffold` after the doctor command.",
    "done_when": "`uv run pytest --collect-only -q tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/module/lifecycle/exception tests/command/test_whoami.py` fails only on the import of the modules and names the interface pins, and `uv run ruff check` passes on the files.",
    "interface": "Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person(person_id) -> Optional[TeamPerson], person_of(login) -> Optional[TeamPerson]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; `GitHostAdapter`, `GitAccount`, `Degradation`, `GitHostCapability.ACCOUNTS` (existing); `LifecycleFlow`, `AdapterLookup.git_host(config)`, `ScopeRoots(project, home)`, `TerminalConsole`, `ExitCode` (existing).\n\nModule `hscaffold.module.lifecycle.identity.identity`:\nclass Identity\n  def __init__(self, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None\n  def self_stated(self) -> bool: True when GitHostCapability.ACCOUNTS is not in adapter.CAPABILITIES\n  def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]\n    self-stated host: (None, the active person whose id is team.me of the settings, or None), with no call of the adapter\n    other host: the account of adapter.current_account() (None for a Degradation) and its active person by person_of; the person is None for an automation, an unknown account or a person who left; an SEGitHostError propagates\n\nModule `hscaffold.module.lifecycle.whoami.whoami`:\nclass Whoami(LifecycleFlow)\n  COMMAND: ClassVar[str] = \"whoami\"\n  QUESTION: ClassVar[str] = \"Who are you? Type your id in team.people.\"\n  def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None   (settings default: PersonalSettingsFile(home=roots.home))\n  def whoami(self, handle: Optional[str] = None) -> ExitCode\n    handle given: checks it, records it in the settings, prints the person's id, name and roles, SUCCESS\n    none given: prints the person when resolved and records the id when team.me is unset, SUCCESS; on a self-stated host with nothing stated, asks QUESTION once when console.probe.is_interactive(), and treats the answer as a handle given; with no terminal, no answer or an account of no person, prints what is missing and the next step, FAILURE\n    Nothing is written but the personal settings file.\nPackage `hscaffold.module.lifecycle.exception` gets, in lifecycle_errors.py, three SELifecycleError with EXIT_CODE ExitCode.USAGE: SELifecycleAccountMismatch (a handle that is not the person of the verified account, naming the account and both ids, or that the host cannot verify), SELifecyclePersonUnknown (a handle that is no active person, its action listing the ids), SELifecycleTeamMissing (harness.yaml has no team section).\n\nModule `hscaffold.command.whoami`:\nclass WhoamiCommand(LifecycleCommand)\n  NAME: ClassVar[str] = \"whoami\"; HELP: ClassVar[str]; SET_HELP: ClassVar[str]\n  def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]\n  def whoami(self, ctx: typer.Context, handle: Annotated[Optional[str], typer.Option(\"--set\", help=WhoamiCommand.SET_HELP)] = None) -> None\nRegistered by HscaffoldCommand.application() of `hscaffold.command.hscaffold` after the doctor command.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the Team section of hscaffold doctor",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/lifecycle/doctor/check/test_enums.py",
      "tests/module/lifecycle/doctor/team/conftest.py",
      "tests/module/lifecycle/doctor/team/helpers.py",
      "tests/module/lifecycle/doctor/team/people_host.py",
      "tests/module/lifecycle/doctor/team/test_people.py",
      "tests/module/lifecycle/doctor/team/test_user.py",
      "tests/module/lifecycle/doctor/team/test_section.py",
      "tests/module/lifecycle/doctor/team/user/test_record.py",
      "tests/module/lifecycle/doctor/team/user/test_user.py"
    ],
    "brief": "Write the tests of the Team section of the doctor report: each person with their roles, and who the user of the machine is.\n\nSpecifications: UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), FL-F9-02 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), security (docs/specs/05-non-functional/security.md).\n\n- people_host.py: one stand-in adapter class, a subclass of `tests.module.lifecycle.doctor.git.stand_in_host.StandInHost`, with the accounts it knows, the current account or the error to raise, and the calls received. Its check_access gives the scopes held.\n- test_people.py (TestTeamPeople): every status the interface lists for a person and for an approver; a host that fails once is not called again for the other people.\n- test_user.py (TestTeamUser): every status the interface lists for the subject `you`, and record(): team.me written once, not when it is already set, not when nobody matched, and no error when the file cannot be written.\n- test_section.py (TestTeamSection), through Doctor on a sample project with two people and real folders (build it from HARNESS_YAML and the helpers of tests/module/lifecycle/doctor/helpers.py): the printed report has a Team section after Git host that lists both people with their roles; the exit code is SUCCESS when both match; a valid token of an account in no entry of team.people is said and gives FAILURE; `doctor()` records team.me while `diagnose()` writes nothing; a harness.yaml with no team has no Team section; drift_only=True and git_host=False give none either; a person with an unknown role is a usage error with the line; no token is in the report or a log record.\n- test_enums.py: add CheckSection.TEAM with its value, and six sections.\n\nUse `tmp_path` for the project and the home only.\n\nInterface (the tests and the code meet on it): Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person, person_of, unheld_approvers() -> List[Tuple[kind, role]]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path(), read() (its team.me) and record_me(person_id) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `DoctorCheck` (section, status, subject, detail, fix), `CheckStatus` (OK, WARN, FAIL, INFO), `GitHostAdapter`, `GitAccount`, `Degradation`, `SEGitHostError` (existing).\n\nModule `hscaffold.model.module.lifecycle.doctor.check.enums` (changed): CheckSection.TEAM = \"team\".\n\nModule `hscaffold.module.lifecycle.doctor.team.team`:\nclass TeamCheck\n  def __init__(self, path: Path, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None   (path is the harness.yaml)\n  person: Optional[TeamPerson], the person checks() resolved, None before\n  def checks(self) -> List[DoctorCheck]: all of section TEAM: one line per person in the order of the file, one per unheld approver, then the lines of `you`\n  def record(self) -> bool: records person.id as team.me when a person was resolved and team.me is unset; a settings error is logged as a warning and gives False\n\nLine of a person: subject = id; detail starts with \"<name>, roles <role, role>, account <git-account>\".\n  account found, of a person: OK\n  account unknown (find_account gives None): WARN, detail adds \", unknown to the host (harness.yaml, line <n>)\" with the line of git-account, fix \"Correct git-account in team.people of harness.yaml through a pull request.\"\n  account of an automation: WARN, detail adds \", an automation and not a person (harness.yaml, line <n>)\", same fix\n  Degradation, or an SEGitHostError: INFO, detail adds \", account not checked\"; after an error the host is not called again for the next people\n  active false: INFO, detail \"<name>, left the project\", no call of the host\nLine of an unheld approver: FAIL, subject \"team.approvers.<kind>\", detail \"no active person holds the role <role> (harness.yaml, line <n>)\" with the line of the kind, fix \"Give the role to a person, or name another role, through a pull request.\"\nLines of the user, subject \"you\":\n  host with accounts, person found: OK \"account <login> is <id>, roles <role, role>\"; when team.me is another id, also WARN \"team.me is <me>, but the account <login> is <id>\", fix \"Run: hscaffold whoami --set <id>\"\n  account of no active person: FAIL \"the account <login> is in no active entry of team.people\", fix \"Ask the team lead to add it to team.people of harness.yaml through a pull request.\"\n  account of an automation: INFO \"the account <login> is an automation, never an assignee\"\n  Degradation: INFO \"account not read\"; SEGitHostError: INFO \"account not read: <cause>\", fix = its action\n  host without accounts (plain Git), person stated: OK \"you said you are <id>, roles <role, role>\"; nothing stated: WARN \"not stated: the Git host has no account\", fix \"Run: hscaffold whoami --set <handle>, an id of team.people.\"\n  settings that cannot be used (SEPersonalSettingsError): WARN, detail = its cause, fix = its action\n\nModule `hscaffold.module.lifecycle.doctor.doctor` (changed): the constructor is unchanged; SECTION_TITLES[CheckSection.TEAM] = \"Team\", printed after the Git host section; diagnose() adds TeamCheck(...).checks() when harness.yaml has a team, git_host is true, drift_only is false and the adapter loads, with PersonalSettingsFile(home=roots.home), and writes nothing; doctor() calls record() after diagnose().",
    "done_when": "`uv run pytest --collect-only -q tests/module/lifecycle/doctor/team tests/model/module/lifecycle/doctor/check/test_enums.py` fails only on the import of the modules the interface names, and `uv run ruff check` passes on the files.",
    "interface": "Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person, person_of, unheld_approvers() -> List[Tuple[kind, role]]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path(), read() (its team.me) and record_me(person_id) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `DoctorCheck` (section, status, subject, detail, fix), `CheckStatus` (OK, WARN, FAIL, INFO), `GitHostAdapter`, `GitAccount`, `Degradation`, `SEGitHostError` (existing).\n\nModule `hscaffold.model.module.lifecycle.doctor.check.enums` (changed): CheckSection.TEAM = \"team\".\n\nModule `hscaffold.module.lifecycle.doctor.team.team`:\nclass TeamCheck\n  def __init__(self, path: Path, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None   (path is the harness.yaml)\n  person: Optional[TeamPerson], the person checks() resolved, None before\n  def checks(self) -> List[DoctorCheck]: all of section TEAM: one line per person in the order of the file, one per unheld approver, then the lines of `you`\n  def record(self) -> bool: records person.id as team.me when a person was resolved and team.me is unset; a settings error is logged as a warning and gives False\n\nLine of a person: subject = id; detail starts with \"<name>, roles <role, role>, account <git-account>\".\n  account found, of a person: OK\n  account unknown (find_account gives None): WARN, detail adds \", unknown to the host (harness.yaml, line <n>)\" with the line of git-account, fix \"Correct git-account in team.people of harness.yaml through a pull request.\"\n  account of an automation: WARN, detail adds \", an automation and not a person (harness.yaml, line <n>)\", same fix\n  Degradation, or an SEGitHostError: INFO, detail adds \", account not checked\"; after an error the host is not called again for the next people\n  active false: INFO, detail \"<name>, left the project\", no call of the host\nLine of an unheld approver: FAIL, subject \"team.approvers.<kind>\", detail \"no active person holds the role <role> (harness.yaml, line <n>)\" with the line of the kind, fix \"Give the role to a person, or name another role, through a pull request.\"\nLines of the user, subject \"you\":\n  host with accounts, person found: OK \"account <login> is <id>, roles <role, role>\"; when team.me is another id, also WARN \"team.me is <me>, but the account <login> is <id>\", fix \"Run: hscaffold whoami --set <id>\"\n  account of no active person: FAIL \"the account <login> is in no active entry of team.people\", fix \"Ask the team lead to add it to team.people of harness.yaml through a pull request.\"\n  account of an automation: INFO \"the account <login> is an automation, never an assignee\"\n  Degradation: INFO \"account not read\"; SEGitHostError: INFO \"account not read: <cause>\", fix = its action\n  host without accounts (plain Git), person stated: OK \"you said you are <id>, roles <role, role>\"; nothing stated: WARN \"not stated: the Git host has no account\", fix \"Run: hscaffold whoami --set <handle>, an id of team.people.\"\n  settings that cannot be used (SEPersonalSettingsError): WARN, detail = its cause, fix = its action\n\nModule `hscaffold.module.lifecycle.doctor.doctor` (changed): the constructor is unchanged; SECTION_TITLES[CheckSection.TEAM] = \"Team\", printed after the Git host section; diagnose() adds TeamCheck(...).checks() when harness.yaml has a team, git_host is true, drift_only is false and the adapter loads, with PersonalSettingsFile(home=roots.home), and writes nothing; doctor() calls record() after diagnose().",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Person, role and approvers models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/team/__init__.py",
      "src/hscaffold/model/core/config/team/person/__init__.py",
      "src/hscaffold/model/core/config/team/person/person.py",
      "src/hscaffold/model/core/config/team/person/exception/__init__.py",
      "src/hscaffold/model/core/config/team/person/exception/team_person_exceptions.py",
      "src/hscaffold/model/core/config/team/role/__init__.py",
      "src/hscaffold/model/core/config/team/role/role.py",
      "src/hscaffold/model/core/config/team/role/exception/__init__.py",
      "src/hscaffold/model/core/config/team/role/exception/team_role_exceptions.py",
      "src/hscaffold/model/core/config/team/approver/__init__.py",
      "src/hscaffold/model/core/config/team/approver/approver.py",
      "src/hscaffold/model/core/config/team/approver/exception/__init__.py",
      "src/hscaffold/model/core/config/team/approver/exception/team_approvers_exceptions.py"
    ],
    "brief": "Write the three sub-models of the `team` section of harness.yaml, with their exceptions, so that the tests of K01 pass.\n\nSpecifications: E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), repository layout (docs/specs/03-technical/repository-layout.md).\n\nFollow src/hscaffold/model/core/config/rule/config.py and its exception package: one before-validator per field, named `validate_<field>`, with no `@classmethod`, each raising its own exception with a cause `Invalid <key>: {value!r}.` and an action. A model never logs and imports only `hscaffold.model` and `hscaffold.core.exception`. Keep the checks that need several people out of here: they belong to TeamConfig.\n\nInterface (the tests and the code meet on it): Base of every model: `hscaffold.model.core.config.harness_section.HarnessSection` (exists: kebab-case keys, extra keys refused with SEHarnessConfigUnknownKey, a missing required key with SEHarnessConfigMissingKey, a credential key with SEHarnessConfigCredential, all three from `hscaffold.model.core.config.harness.config.exception`).\n\nModule `hscaffold.model.core.config.team.person.person`:\nclass TeamPerson(HarnessSection)\n  SECTION: ClassVar[str] = \"team.people\"\n  ID_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  id: str (required, matches ID_PATTERN)\n  name: str (required, non-empty, stripped)\n  git_account: str (key git-account, required, non-empty, stripped)\n  pm_account: Optional[str] = None (key pm-account, non-empty when given)\n  roles: List[str] (required, at least one, each matches ID_PATTERN, none twice)\n  email: Optional[str] = None (non-empty and holds \"@\" when given)\n  active: bool = True (None becomes True, only a bool is accepted)\n  @property tracker_account -> str: pm_account, else git_account\nPackage `hscaffold.model.core.config.team.person.exception` (file team_person_exceptions.py): SEInvalidTeamPersonException(SEInvalidHarnessConfigException), then SETeamPersonInvalidActive, SETeamPersonInvalidEmail, SETeamPersonInvalidGitAccount, SETeamPersonInvalidId, SETeamPersonInvalidName, SETeamPersonInvalidPmAccount, SETeamPersonInvalidRoles.\n\nModule `hscaffold.model.core.config.team.role.role`:\nclass TeamRole(HarnessSection)\n  SECTION: ClassVar[str] = \"team.roles\"\n  NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  LEAD: ClassVar[str] = \"lead\"\n  name: str (required, matches NAME_PATTERN)\n  description: Optional[str] = None (one non-empty line when given)\n  take_over: Optional[bool] = None (key take-over, only a bool when given)\n  @property may_take_over -> bool: take_over when written, else name == LEAD\nPackage `hscaffold.model.core.config.team.role.exception` (file team_role_exceptions.py): SEInvalidTeamRoleException(SEInvalidHarnessConfigException), then SETeamRoleInvalidDescription, SETeamRoleInvalidName, SETeamRoleInvalidTakeOver.\n\nModule `hscaffold.model.core.config.team.approver.approver`:\nclass TeamApprovers(HarnessSection)\n  SECTION: ClassVar[str] = \"team.approvers\"\n  plan: List[str]; push: List[str]; release: List[str] (each required, a non-empty list of non-empty role names, stripped, none twice)\n  def by_kind(self) -> Dict[str, List[str]]: the roles by kind, in the order plan, push, release\nPackage `hscaffold.model.core.config.team.approver.exception` (file team_approvers_exceptions.py): SEInvalidTeamApproversException(SEInvalidHarnessConfigException), then SETeamApproversInvalidPlan, SETeamApproversInvalidPush, SETeamApproversInvalidRelease.",
    "done_when": "`uv run pytest tests/model/core/config/team/person tests/model/core/config/team/role tests/model/core/config/team/approver -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Base of every model: `hscaffold.model.core.config.harness_section.HarnessSection` (exists: kebab-case keys, extra keys refused with SEHarnessConfigUnknownKey, a missing required key with SEHarnessConfigMissingKey, a credential key with SEHarnessConfigCredential, all three from `hscaffold.model.core.config.harness.config.exception`).\n\nModule `hscaffold.model.core.config.team.person.person`:\nclass TeamPerson(HarnessSection)\n  SECTION: ClassVar[str] = \"team.people\"\n  ID_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  id: str (required, matches ID_PATTERN)\n  name: str (required, non-empty, stripped)\n  git_account: str (key git-account, required, non-empty, stripped)\n  pm_account: Optional[str] = None (key pm-account, non-empty when given)\n  roles: List[str] (required, at least one, each matches ID_PATTERN, none twice)\n  email: Optional[str] = None (non-empty and holds \"@\" when given)\n  active: bool = True (None becomes True, only a bool is accepted)\n  @property tracker_account -> str: pm_account, else git_account\nPackage `hscaffold.model.core.config.team.person.exception` (file team_person_exceptions.py): SEInvalidTeamPersonException(SEInvalidHarnessConfigException), then SETeamPersonInvalidActive, SETeamPersonInvalidEmail, SETeamPersonInvalidGitAccount, SETeamPersonInvalidId, SETeamPersonInvalidName, SETeamPersonInvalidPmAccount, SETeamPersonInvalidRoles.\n\nModule `hscaffold.model.core.config.team.role.role`:\nclass TeamRole(HarnessSection)\n  SECTION: ClassVar[str] = \"team.roles\"\n  NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  LEAD: ClassVar[str] = \"lead\"\n  name: str (required, matches NAME_PATTERN)\n  description: Optional[str] = None (one non-empty line when given)\n  take_over: Optional[bool] = None (key take-over, only a bool when given)\n  @property may_take_over -> bool: take_over when written, else name == LEAD\nPackage `hscaffold.model.core.config.team.role.exception` (file team_role_exceptions.py): SEInvalidTeamRoleException(SEInvalidHarnessConfigException), then SETeamRoleInvalidDescription, SETeamRoleInvalidName, SETeamRoleInvalidTakeOver.\n\nModule `hscaffold.model.core.config.team.approver.approver`:\nclass TeamApprovers(HarnessSection)\n  SECTION: ClassVar[str] = \"team.approvers\"\n  plan: List[str]; push: List[str]; release: List[str] (each required, a non-empty list of non-empty role names, stripped, none twice)\n  def by_kind(self) -> Dict[str, List[str]]: the roles by kind, in the order plan, push, release\nPackage `hscaffold.model.core.config.team.approver.exception` (file team_approvers_exceptions.py): SEInvalidTeamApproversException(SEInvalidHarnessConfigException), then SETeamApproversInvalidPlan, SETeamApproversInvalidPush, SETeamApproversInvalidRelease.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Personal settings and their file",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/core/config/personal/__init__.py",
      "src/hscaffold/model/core/config/personal/settings.py",
      "src/hscaffold/model/core/config/personal/exception/__init__.py",
      "src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py",
      "src/hscaffold/model/core/config/personal/team/__init__.py",
      "src/hscaffold/model/core/config/personal/team/team.py",
      "src/hscaffold/model/core/config/personal/team/exception/__init__.py",
      "src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py",
      "src/hscaffold/core/config/people/__init__.py",
      "src/hscaffold/core/config/people/settings/__init__.py",
      "src/hscaffold/core/config/people/settings/settings.py",
      "src/hscaffold/core/config/people/settings/exception/__init__.py",
      "src/hscaffold/core/config/people/settings/exception/personal_settings_errors.py"
    ],
    "brief": "Write the personal settings of the person at the machine, kept outside the repository, so that the tests of K03 pass.\n\nSpecifications: E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), platforms (docs/specs/05-non-functional/platforms.md).\n\n- Only `team.me` is a key here: every other key is refused by HarnessSection.\n- PersonalSettingsFile reads with `HarnessConfigFile().read_data(path)` and writes with `HarnessConfigFile().write(settings, path)` of `hscaffold.core.config.file`, which writes the same bytes on every system through a temporary file. It turns their SEHarnessFileError, the OSError of `mkdir` and SEInvalidHarnessConfigException into its own errors, keeping the cause.\n- Never log a value of the file, only its path and the names of the errors. Log at ERROR before each raise, and at INFO when the file is written.\n- The file never goes into the project folder.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.team.team`:\nclass PersonalTeam(HarnessSection)\n  SECTION: ClassVar[str] = \"team\"\n  ID_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  me: Optional[str] = None (the id of a person of team.people, matches ID_PATTERN when given)\nPackage `hscaffold.model.core.config.personal.team.exception` (file personal_team_exceptions.py): SEInvalidPersonalTeamException(SEInvalidHarnessConfigException), SEPersonalTeamInvalidMe.\n\nModule `hscaffold.model.core.config.personal.settings`:\nclass PersonalSettings(HarnessSection)\n  SECTION: ClassVar[str] = \"\"\n  team: PersonalTeam = PersonalTeam() (None becomes the default)\nPackage `hscaffold.model.core.config.personal.exception` (file personal_settings_exceptions.py): SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException), SEPersonalSettingsInvalidTeam (raised when team is neither a mapping, None nor a PersonalTeam).\n\nModule `hscaffold.core.config.people.settings.settings`:\nclass PersonalSettingsFile\n  def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   (defaults: Path.home(), os.environ, sys.platform)\n  def path(self) -> Path\n    linux and any other system: <home>/.config/hscaffold/settings.yaml\n    darwin: <home>/Library/Application Support/hscaffold/settings.yaml\n    win32: <APPDATA>/hscaffold/settings.yaml when APPDATA is set and home is Path.home(), else <home>/AppData/Roaming/hscaffold/settings.yaml\n  def read(self) -> PersonalSettings: empty settings for a missing or empty file\n  def record_me(self, person_id: str) -> bool: True when the file was written, False when it already held the id\nPackage `hscaffold.core.config.people.settings.exception` (file personal_settings_errors.py): SEPersonalSettingsError(SEError), SEPersonalSettingsInvalid (EXIT_CODE ExitCode.USAGE), SEPersonalSettingsUnreadable, SEPersonalSettingsUnwritable. The cause of each names the path of the file.",
    "done_when": "`uv run pytest tests/model/core/config/personal tests/core/config/people/settings -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module `hscaffold.model.core.config.personal.team.team`:\nclass PersonalTeam(HarnessSection)\n  SECTION: ClassVar[str] = \"team\"\n  ID_PATTERN: ClassVar[str] = r\"^[a-z0-9-]+$\"\n  me: Optional[str] = None (the id of a person of team.people, matches ID_PATTERN when given)\nPackage `hscaffold.model.core.config.personal.team.exception` (file personal_team_exceptions.py): SEInvalidPersonalTeamException(SEInvalidHarnessConfigException), SEPersonalTeamInvalidMe.\n\nModule `hscaffold.model.core.config.personal.settings`:\nclass PersonalSettings(HarnessSection)\n  SECTION: ClassVar[str] = \"\"\n  team: PersonalTeam = PersonalTeam() (None becomes the default)\nPackage `hscaffold.model.core.config.personal.exception` (file personal_settings_exceptions.py): SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException), SEPersonalSettingsInvalidTeam (raised when team is neither a mapping, None nor a PersonalTeam).\n\nModule `hscaffold.core.config.people.settings.settings`:\nclass PersonalSettingsFile\n  def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   (defaults: Path.home(), os.environ, sys.platform)\n  def path(self) -> Path\n    linux and any other system: <home>/.config/hscaffold/settings.yaml\n    darwin: <home>/Library/Application Support/hscaffold/settings.yaml\n    win32: <APPDATA>/hscaffold/settings.yaml when APPDATA is set and home is Path.home(), else <home>/AppData/Roaming/hscaffold/settings.yaml\n  def read(self) -> PersonalSettings: empty settings for a missing or empty file\n  def record_me(self, person_id: str) -> bool: True when the file was written, False when it already held the id\nPackage `hscaffold.core.config.people.settings.exception` (file personal_settings_errors.py): SEPersonalSettingsError(SEError), SEPersonalSettingsInvalid (EXIT_CODE ExitCode.USAGE), SEPersonalSettingsUnreadable, SEPersonalSettingsUnwritable. The cause of each names the path of the file.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The verified actor of a CI run on GitHub, GitLab and Bitbucket",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/host.py",
      "src/hscaffold/extension/adapter/git/github/github.py",
      "src/hscaffold/extension/adapter/git/gitlab/gitlab.py",
      "src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py"
    ],
    "brief": "Make `current_account()` of the three hosted adapters give a person in a CI run: the verified actor of the run when the credential is an automation's or may not read its own account. test_actor.py and test_host.py of K05 must pass.\n\nSpecifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md, criteria 1, 6 and 7), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md). Design page: docs/technical/adapters/github.md (Capabilities).\n\n- The logic is written once, in GitHostAdapter of host.py: each adapter only sets CI_FLAG and CI_ACTOR and passes its present read to `_verified_account`.\n- The credential always comes first: outside CI, and for a person's token in CI, nothing changes and no other call is made. The existing tests run in GitHub Actions, where GITHUB_ACTOR is set, and must still pass.\n- The actor is verified by the host with `find_account`, and an automation is never returned as one.\n- `check_access`, `find_account` and the abstract methods keep their signatures and behaviour, so that the stand-in adapters of the tests still work. No token is in a log, an answer or an error. Never read `git config`.\n\nInterface (the tests and the code meet on it): Existing: `GitAccount` (login: str, display_name: Optional[str], kind: GitAccountKind PERSON or AUTOMATION) of `hscaffold.model.extension.adapter.git.account.account`; `Degradation` (operation, reason, instead, off); `SEGitHostRefusedError`, `SEGitHostUnauthorizedError`, `SEGitHostUnreachableError` of `hscaffold.model.extension.adapter.git.exception`.\n\nModule `hscaffold.extension.adapter.git.host` (changed), class GitHostAdapter(ABC):\n  CI_FLAG: ClassVar[str] = \"\"   (the environment variable the host's CI sets in a run)\n  CI_ACTOR: ClassVar[str] = \"\"   (the environment variable that holds the actor of the run)\n  def _ci_account(self) -> Optional[GitAccount]: find_account(ci_actor()) when it is a GitAccount of kind PERSON, else None\n  def _verified_account(self, read: Callable[[], GitAccount]) -> GitAccount: the account read() gives; when it is an AUTOMATION, the _ci_account() if there is one, else the automation; when read raises SEGitHostRefusedError or SEGitHostUnauthorizedError, the _ci_account() if there is one, else the error propagates\n  def ci_actor(self) -> Optional[str]: the stripped value of CI_ACTOR in os.environ, read at each call, when CI_FLAG is set and not empty, else None\nGitHubAdapter: CI_FLAG \"GITHUB_ACTIONS\", CI_ACTOR \"GITHUB_ACTOR\". GitLabAdapter: CI_FLAG \"GITLAB_CI\", CI_ACTOR \"GITLAB_USER_LOGIN\". BitbucketAdapter: CI_FLAG \"BITBUCKET_BUILD_NUMBER\", CI_ACTOR \"BITBUCKET_STEP_TRIGGERER_UUID\". The current_account() of each returns self._verified_account(...) of its own read; its signature is unchanged.",
    "done_when": "`uv run pytest tests/extension/adapter/git/account/test_actor.py tests/extension/adapter/git/account/test_host.py tests/extension/adapter/git/github tests/extension/adapter/git/gitlab tests/extension/adapter/git/test_host.py tests/contract/git -n 2`, the same command with GITHUB_ACTIONS=true and GITHUB_ACTOR=someone set, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Existing: `GitAccount` (login: str, display_name: Optional[str], kind: GitAccountKind PERSON or AUTOMATION) of `hscaffold.model.extension.adapter.git.account.account`; `Degradation` (operation, reason, instead, off); `SEGitHostRefusedError`, `SEGitHostUnauthorizedError`, `SEGitHostUnreachableError` of `hscaffold.model.extension.adapter.git.exception`.\n\nModule `hscaffold.extension.adapter.git.host` (changed), class GitHostAdapter(ABC):\n  CI_FLAG: ClassVar[str] = \"\"   (the environment variable the host's CI sets in a run)\n  CI_ACTOR: ClassVar[str] = \"\"   (the environment variable that holds the actor of the run)\n  def _ci_account(self) -> Optional[GitAccount]: find_account(ci_actor()) when it is a GitAccount of kind PERSON, else None\n  def _verified_account(self, read: Callable[[], GitAccount]) -> GitAccount: the account read() gives; when it is an AUTOMATION, the _ci_account() if there is one, else the automation; when read raises SEGitHostRefusedError or SEGitHostUnauthorizedError, the _ci_account() if there is one, else the error propagates\n  def ci_actor(self) -> Optional[str]: the stripped value of CI_ACTOR in os.environ, read at each call, when CI_FLAG is set and not empty, else None\nGitHubAdapter: CI_FLAG \"GITHUB_ACTIONS\", CI_ACTOR \"GITHUB_ACTOR\". GitLabAdapter: CI_FLAG \"GITLAB_CI\", CI_ACTOR \"GITLAB_USER_LOGIN\". BitbucketAdapter: CI_FLAG \"BITBUCKET_BUILD_NUMBER\", CI_ACTOR \"BITBUCKET_STEP_TRIGGERER_UUID\". The current_account() of each returns self._verified_account(...) of its own read; its signature is unchanged.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The team section of harness.yaml",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/model/core/config/team/config.py",
      "src/hscaffold/model/core/config/team/exception/__init__.py",
      "src/hscaffold/model/core/config/team/exception/team_config_exceptions.py",
      "src/hscaffold/model/core/config/harness/config/config.py"
    ],
    "brief": "Write TeamConfig, which checks the people, the roles and the approvers together, and add it to HarnessConfig, so that the tests of K02 pass.\n\nSpecifications: UC-F9-01 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md).\n\n- The before-validators `validate_people`, `validate_roles` and `validate_approvers` build each sub-model themselves, catch SEInvalidHarnessConfigException and raise the section's own exception with the location, keeping the cause (`from error`) and its text.\n- The checks across fields are after-validators: duplicate ids and accounts (accounts with `casefold()`), duplicate role names, unknown roles of people and of approvers.\n- A role of the approvers that nobody holds is not refused here: `unheld_approvers` gives it to the doctor.\n- With no `team` section, the engine behaves as for one person: `team` stays None and is not dumped. Keep every other field and validator of HarnessConfig, and update its docstring.\n\nInterface (the tests and the code meet on it): Existing: `hscaffold.model.core.config.harness_section.HarnessSection`; `SEInvalidHarnessConfigException`, `SEHarnessConfigCredential`, `SEHarnessConfigMissingKey`, `SEHarnessConfigUnknownKey` of `hscaffold.model.core.config.harness.config.exception`.\n\nSub-models used: `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, pm_account, roles: List[str], email, active: bool = True), `hscaffold.model.core.config.team.role.role.TeamRole` (name, description, take_over), `hscaffold.model.core.config.team.approver.approver.TeamApprovers` (plan, push, release: List[str]; by_kind() -> Dict[str, List[str]] in the order plan, push, release). Their exceptions subclass SEInvalidHarnessConfigException.\n\nModule `hscaffold.model.core.config.team.config`:\nclass TeamConfig(HarnessSection)\n  SECTION: ClassVar[str] = \"team\"\n  people: List[TeamPerson] (required, at least one)\n  roles: List[TeamRole] (required, at least one)\n  approvers: TeamApprovers (required)\n  def person(self, person_id: str) -> Optional[TeamPerson]: the person of that exact id\n  def person_of(self, login: str) -> Optional[TeamPerson]: the person whose git_account is the login, compared with casefold(), a person who left included\n  def unheld_approvers(self) -> List[Tuple[str, str]]: the (kind, role) pairs of approvers whose role no active person holds, in the order plan, push, release\n\nPackage `hscaffold.model.core.config.team.exception` (file team_config_exceptions.py):\nclass SEInvalidTeamConfigException(SEInvalidHarnessConfigException)\n  def __init__(self, cause: str, action: str, location: Tuple[Union[str, int], ...] = ()) -> None\n  location: Tuple[Union[str, int], ...], the path of the refused value from the root of harness.yaml\nSubclasses and their locations:\n  SETeamConfigDuplicatePerson: (\"team\", \"people\", <index of the second>, \"id\" or \"git-account\")\n  SETeamConfigInvalidApprovers: (\"team\", \"approvers\")\n  SETeamConfigInvalidPeople: (\"team\", \"people\") for a value that is no non-empty list, (\"team\", \"people\", <index>) for one person, the person's exception being its __cause__ and its cause text being kept in the message\n  SETeamConfigInvalidRoles: (\"team\", \"roles\"), or (\"team\", \"roles\", <index>) for one role or for a role name given twice\n  SETeamConfigUnknownRole: (\"team\", \"people\", <index>, \"roles\") or (\"team\", \"approvers\", <kind>); its cause names the person id or the kind and the role, its action lists the roles that exist\n\nModule `hscaffold.model.core.config.harness.config.config` (changed): HarnessConfig gets, after `rules`, the field `team: Optional[TeamConfig] = None` and the before-validator `validate_team`, which leaves None and any other value as they are.",
    "done_when": "`uv run pytest tests/model/core/config tests/core/config -n 2` passes but for tests/core/config/people, which later tasks build, and `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Existing: `hscaffold.model.core.config.harness_section.HarnessSection`; `SEInvalidHarnessConfigException`, `SEHarnessConfigCredential`, `SEHarnessConfigMissingKey`, `SEHarnessConfigUnknownKey` of `hscaffold.model.core.config.harness.config.exception`.\n\nSub-models used: `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, pm_account, roles: List[str], email, active: bool = True), `hscaffold.model.core.config.team.role.role.TeamRole` (name, description, take_over), `hscaffold.model.core.config.team.approver.approver.TeamApprovers` (plan, push, release: List[str]; by_kind() -> Dict[str, List[str]] in the order plan, push, release). Their exceptions subclass SEInvalidHarnessConfigException.\n\nModule `hscaffold.model.core.config.team.config`:\nclass TeamConfig(HarnessSection)\n  SECTION: ClassVar[str] = \"team\"\n  people: List[TeamPerson] (required, at least one)\n  roles: List[TeamRole] (required, at least one)\n  approvers: TeamApprovers (required)\n  def person(self, person_id: str) -> Optional[TeamPerson]: the person of that exact id\n  def person_of(self, login: str) -> Optional[TeamPerson]: the person whose git_account is the login, compared with casefold(), a person who left included\n  def unheld_approvers(self) -> List[Tuple[str, str]]: the (kind, role) pairs of approvers whose role no active person holds, in the order plan, push, release\n\nPackage `hscaffold.model.core.config.team.exception` (file team_config_exceptions.py):\nclass SEInvalidTeamConfigException(SEInvalidHarnessConfigException)\n  def __init__(self, cause: str, action: str, location: Tuple[Union[str, int], ...] = ()) -> None\n  location: Tuple[Union[str, int], ...], the path of the refused value from the root of harness.yaml\nSubclasses and their locations:\n  SETeamConfigDuplicatePerson: (\"team\", \"people\", <index of the second>, \"id\" or \"git-account\")\n  SETeamConfigInvalidApprovers: (\"team\", \"approvers\")\n  SETeamConfigInvalidPeople: (\"team\", \"people\") for a value that is no non-empty list, (\"team\", \"people\", <index>) for one person, the person's exception being its __cause__ and its cause text being kept in the message\n  SETeamConfigInvalidRoles: (\"team\", \"roles\"), or (\"team\", \"roles\", <index>) for one role or for a role name given twice\n  SETeamConfigUnknownRole: (\"team\", \"people\", <index>, \"roles\") or (\"team\", \"approvers\", <kind>); its cause names the person id or the kind and the role, its action lists the roles that exist\n\nModule `hscaffold.model.core.config.harness.config.config` (changed): HarnessConfig gets, after `rules`, the field `team: Optional[TeamConfig] = None` and the before-validator `validate_team`, which leaves None and any other value as they are.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The line of a refused person, and the check of their accounts",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/core/config/people/line/__init__.py",
      "src/hscaffold/core/config/people/line/line.py",
      "src/hscaffold/core/config/people/account/__init__.py",
      "src/hscaffold/core/config/people/account/account.py",
      "src/hscaffold/core/config/people/exception/__init__.py",
      "src/hscaffold/core/config/people/exception/people_errors.py",
      "src/hscaffold/core/config/file.py"
    ],
    "brief": "Make a refusal of the `team` section name its line, and refuse a person whose account the host does not know, so that the tests of K04 pass.\n\nSpecifications: UC-F9-01 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).\n\n- PeopleLine walks the node tree of `yaml.compose(text, Loader=yaml.SafeLoader)`: a string step is a key of a mapping, an integer step an item of a sequence, and the line is the node's start mark plus one.\n- PeopleAccounts is in `core`, which may not import the adapters: the host's look-up is the `find` callable given to it, the adapter's `find_account`. It imports GitAccount and Degradation from `hscaffold.model.extension.adapter.git`.\n- In `src/hscaffold/core/config/file.py`, change only `load`: keep the text it read, and name the line for an SEInvalidTeamConfigException that has a location. Every other message stays as it is. No value of the file is logged.\n\nInterface (the tests and the code meet on it): Models used: `hscaffold.model.core.config.team.config.TeamConfig` (people: List[TeamPerson], roles: List[TeamRole], approvers: TeamApprovers); `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, roles, active); `SEInvalidTeamConfigException` of `hscaffold.model.core.config.team.exception` with `location: Tuple[Union[str, int], ...]` and its subclasses SETeamConfigDuplicatePerson, SETeamConfigInvalidApprovers, SETeamConfigInvalidPeople, SETeamConfigInvalidRoles, SETeamConfigUnknownRole; `HarnessConfig.team: Optional[TeamConfig]`. Locations: (\"team\", \"people\", i) for an invalid person, (\"team\", \"people\", i, \"id\" or \"git-account\") for a duplicate, (\"team\", \"people\", i, \"roles\") for an unknown role. Existing: `GitAccount` (login, display_name, kind: GitAccountKind) of `hscaffold.model.extension.adapter.git.account.account`, `Degradation` (operation, reason, instead, off) of `hscaffold.model.extension.adapter.git.degradation.degradation`.\n\nModule `hscaffold.core.config.people.line.line`:\nclass PeopleLine\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line, from 1, of the key or list item the location leads to in the YAML text; the line of the last step found when a step is missing; None for an empty location, a first step that is missing or a text that holds no YAML node\n\nModule `hscaffold.core.config.people.account.account`:\nclass PeopleAccounts\n  def __init__(self, path: Path, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]], logger: Optional[Logger] = None) -> None\n  def line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line in the file at path\n  def check(self) -> None: for each active person, in order, calls find(git_account); raises SEPeopleAccountUnknown for None and SEPeopleAccountAutomation for an account of kind GitAccountKind.AUTOMATION; a Degradation is skipped; an error of find propagates\nPackage `hscaffold.core.config.people.exception` (file people_errors.py): SEPeopleError(SEError), SEPeopleAccountAutomation, SEPeopleAccountUnknown, both with EXIT_CODE ExitCode.USAGE. Their cause reads `<path>, line <n>: ...` and names the person id and the account.\n\nModule `hscaffold.core.config.file` (changed): HarnessConfigFile.load(path: Path) -> HarnessConfig raises the same exception type as before; when it is an SEInvalidTeamConfigException whose location gives a line, its cause reads `<path>, line <n>: <cause>`, else `<path>: <cause>` as today.",
    "done_when": "`uv run pytest tests/core/config -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Models used: `hscaffold.model.core.config.team.config.TeamConfig` (people: List[TeamPerson], roles: List[TeamRole], approvers: TeamApprovers); `hscaffold.model.core.config.team.person.person.TeamPerson` (id, name, git_account, roles, active); `SEInvalidTeamConfigException` of `hscaffold.model.core.config.team.exception` with `location: Tuple[Union[str, int], ...]` and its subclasses SETeamConfigDuplicatePerson, SETeamConfigInvalidApprovers, SETeamConfigInvalidPeople, SETeamConfigInvalidRoles, SETeamConfigUnknownRole; `HarnessConfig.team: Optional[TeamConfig]`. Locations: (\"team\", \"people\", i) for an invalid person, (\"team\", \"people\", i, \"id\" or \"git-account\") for a duplicate, (\"team\", \"people\", i, \"roles\") for an unknown role. Existing: `GitAccount` (login, display_name, kind: GitAccountKind) of `hscaffold.model.extension.adapter.git.account.account`, `Degradation` (operation, reason, instead, off) of `hscaffold.model.extension.adapter.git.degradation.degradation`.\n\nModule `hscaffold.core.config.people.line.line`:\nclass PeopleLine\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line, from 1, of the key or list item the location leads to in the YAML text; the line of the last step found when a step is missing; None for an empty location, a first step that is missing or a text that holds no YAML node\n\nModule `hscaffold.core.config.people.account.account`:\nclass PeopleAccounts\n  def __init__(self, path: Path, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]], logger: Optional[Logger] = None) -> None\n  def line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]: the line in the file at path\n  def check(self) -> None: for each active person, in order, calls find(git_account); raises SEPeopleAccountUnknown for None and SEPeopleAccountAutomation for an account of kind GitAccountKind.AUTOMATION; a Degradation is skipped; an error of find propagates\nPackage `hscaffold.core.config.people.exception` (file people_errors.py): SEPeopleError(SEError), SEPeopleAccountAutomation, SEPeopleAccountUnknown, both with EXIT_CODE ExitCode.USAGE. Their cause reads `<path>, line <n>: ...` and names the person id and the account.\n\nModule `hscaffold.core.config.file` (changed): HarnessConfigFile.load(path: Path) -> HarnessConfig raises the same exception type as before; when it is an SEInvalidTeamConfigException whose location gives a line, its cause reads `<path>, line <n>: <cause>`, else `<path>: <cause>` as today.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The stated handle on plain Git",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/plain/account/__init__.py",
      "src/hscaffold/extension/adapter/git/plain/account/account.py",
      "src/hscaffold/extension/adapter/git/plain/plain.py"
    ],
    "brief": "Make the plain Git adapter give the account of the person who stated who they are, so that test_plain.py of K05 passes.\n\nSpecifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md, criterion 5), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md).\n\n- PlainAccount reads harness.yaml of the repository folder first, with HarnessConfigFile of `hscaffold.core.config.file`, and the personal settings only when it has a team. It runs no Git at all and never reads `git config`.\n- It catches SEHarnessFileError, SEInvalidHarnessConfigException and SEPersonalSettingsError, logs a warning with the name of the error, and gives None. A missing harness.yaml is logged at DEBUG only, as the contract tests allow no warning.\n- In plain.py, change only the constructor, `current_account` and the docstrings. Building the adapter still reads no file and runs no Git, and no hosting capability is added.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.git.plain.account.account`:\nclass PlainAccount\n  CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n  def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None) -> None\n  def read(self) -> Optional[GitAccount]: GitAccount(login=person.git_account, display_name=person.name, kind=PERSON) of the active person of team.people whose id is team.me of the personal settings; None when harness.yaml is missing, invalid or has no team, when nothing is stated, when the id is unknown or the person left, or when the settings cannot be used (logged as a warning)\nModule `hscaffold.extension.adapter.git.plain.plain` (changed): PlainGitAdapter.__init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, root: Optional[Path] = None, executable: str = \"git\", settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None); attribute account: PlainAccount; current_account() gives account.read(), else the off Degradation of \"current_account\" whose instead is \"State who you are once: hscaffold whoami --set <handle>, an id of team.people.\" find_account() stays off.\n\nUsed: `hscaffold.core.config.people.settings.settings.PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `HarnessConfig.team: Optional[TeamConfig]` with person(person_id: str) -> Optional[TeamPerson], a TeamPerson having id, name, git_account, roles and active.",
    "done_when": "`uv run pytest tests/extension/adapter/git/account/test_plain.py tests/extension/adapter/git/plain tests/contract/git/host/plain -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module `hscaffold.extension.adapter.git.plain.account.account`:\nclass PlainAccount\n  CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n  def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None) -> None\n  def read(self) -> Optional[GitAccount]: GitAccount(login=person.git_account, display_name=person.name, kind=PERSON) of the active person of team.people whose id is team.me of the personal settings; None when harness.yaml is missing, invalid or has no team, when nothing is stated, when the id is unknown or the person left, or when the settings cannot be used (logged as a warning)\nModule `hscaffold.extension.adapter.git.plain.plain` (changed): PlainGitAdapter.__init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, root: Optional[Path] = None, executable: str = \"git\", settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None); attribute account: PlainAccount; current_account() gives account.read(), else the off Degradation of \"current_account\" whose instead is \"State who you are once: hscaffold whoami --set <handle>, an id of team.people.\" find_account() stays off.\n\nUsed: `hscaffold.core.config.people.settings.settings.PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `HarnessConfig.team: Optional[TeamConfig]` with person(person_id: str) -> Optional[TeamPerson], a TeamPerson having id, name, git_account, roles and active.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "The identity of the user and the whoami flow",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/identity/__init__.py",
      "src/hscaffold/module/lifecycle/identity/identity.py",
      "src/hscaffold/module/lifecycle/whoami/__init__.py",
      "src/hscaffold/module/lifecycle/whoami/whoami.py",
      "src/hscaffold/module/lifecycle/exception/__init__.py",
      "src/hscaffold/module/lifecycle/exception/lifecycle_errors.py"
    ],
    "brief": "Write who the machine's user is in the team, and the flow that shows or records it, so that tests/module/lifecycle/identity, tests/module/lifecycle/whoami and tests/module/lifecycle/exception of K06 pass.\n\nSpecifications: D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).\n\n- Identity names no adapter: the capability ACCOUNTS tells a host with accounts from plain Git.\n- Whoami subclasses LifecycleFlow (src/hscaffold/module/lifecycle/flow.py): use its `_load_config`, its console and its roots. Ask with `console.read`, only when `console.probe.is_interactive()`, once and with no retry: a wrong answer is refused like a wrong `--set`.\n- On a host with accounts, the verified account decides: `--set` only confirms it, and a handle of another person is refused, so that nobody can state an identity the host denies.\n- Write nothing but the personal settings, never harness.yaml, and never read `git config`. Log no name, account or typed value: log ids of people only.\n\nInterface (the tests and the code meet on it): Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person(person_id) -> Optional[TeamPerson], person_of(login) -> Optional[TeamPerson]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; `GitHostAdapter`, `GitAccount`, `Degradation`, `GitHostCapability.ACCOUNTS` (existing); `LifecycleFlow`, `AdapterLookup.git_host(config)`, `ScopeRoots(project, home)`, `TerminalConsole`, `ExitCode` (existing).\n\nModule `hscaffold.module.lifecycle.identity.identity`:\nclass Identity\n  def __init__(self, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None\n  def self_stated(self) -> bool: True when GitHostCapability.ACCOUNTS is not in adapter.CAPABILITIES\n  def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]\n    self-stated host: (None, the active person whose id is team.me of the settings, or None), with no call of the adapter\n    other host: the account of adapter.current_account() (None for a Degradation) and its active person by person_of; the person is None for an automation, an unknown account or a person who left; an SEGitHostError propagates\n\nModule `hscaffold.module.lifecycle.whoami.whoami`:\nclass Whoami(LifecycleFlow)\n  COMMAND: ClassVar[str] = \"whoami\"\n  QUESTION: ClassVar[str] = \"Who are you? Type your id in team.people.\"\n  def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None   (settings default: PersonalSettingsFile(home=roots.home))\n  def whoami(self, handle: Optional[str] = None) -> ExitCode\n    handle given: checks it, records it in the settings, prints the person's id, name and roles, SUCCESS\n    none given: prints the person when resolved and records the id when team.me is unset, SUCCESS; on a self-stated host with nothing stated, asks QUESTION once when console.probe.is_interactive(), and treats the answer as a handle given; with no terminal, no answer or an account of no person, prints what is missing and the next step, FAILURE\n    Nothing is written but the personal settings file.\nPackage `hscaffold.module.lifecycle.exception` gets, in lifecycle_errors.py, three SELifecycleError with EXIT_CODE ExitCode.USAGE: SELifecycleAccountMismatch (a handle that is not the person of the verified account, naming the account and both ids, or that the host cannot verify), SELifecyclePersonUnknown (a handle that is no active person, its action listing the ids), SELifecycleTeamMissing (harness.yaml has no team section).",
    "done_when": "`uv run pytest tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/module/lifecycle/exception -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person(person_id) -> Optional[TeamPerson], person_of(login) -> Optional[TeamPerson]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path() -> Path, read() -> PersonalSettings (its team.me: Optional[str]) and record_me(person_id: str) -> bool; `GitHostAdapter`, `GitAccount`, `Degradation`, `GitHostCapability.ACCOUNTS` (existing); `LifecycleFlow`, `AdapterLookup.git_host(config)`, `ScopeRoots(project, home)`, `TerminalConsole`, `ExitCode` (existing).\n\nModule `hscaffold.module.lifecycle.identity.identity`:\nclass Identity\n  def __init__(self, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None\n  def self_stated(self) -> bool: True when GitHostCapability.ACCOUNTS is not in adapter.CAPABILITIES\n  def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]\n    self-stated host: (None, the active person whose id is team.me of the settings, or None), with no call of the adapter\n    other host: the account of adapter.current_account() (None for a Degradation) and its active person by person_of; the person is None for an automation, an unknown account or a person who left; an SEGitHostError propagates\n\nModule `hscaffold.module.lifecycle.whoami.whoami`:\nclass Whoami(LifecycleFlow)\n  COMMAND: ClassVar[str] = \"whoami\"\n  QUESTION: ClassVar[str] = \"Who are you? Type your id in team.people.\"\n  def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None   (settings default: PersonalSettingsFile(home=roots.home))\n  def whoami(self, handle: Optional[str] = None) -> ExitCode\n    handle given: checks it, records it in the settings, prints the person's id, name and roles, SUCCESS\n    none given: prints the person when resolved and records the id when team.me is unset, SUCCESS; on a self-stated host with nothing stated, asks QUESTION once when console.probe.is_interactive(), and treats the answer as a handle given; with no terminal, no answer or an account of no person, prints what is missing and the next step, FAILURE\n    Nothing is written but the personal settings file.\nPackage `hscaffold.module.lifecycle.exception` gets, in lifecycle_errors.py, three SELifecycleError with EXIT_CODE ExitCode.USAGE: SELifecycleAccountMismatch (a handle that is not the person of the verified account, naming the account and both ids, or that the host cannot verify), SELifecyclePersonUnknown (a handle that is no active person, its action listing the ids), SELifecycleTeamMissing (harness.yaml has no team section).",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The hscaffold whoami command",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K14"
    ],
    "files": [
      "src/hscaffold/command/whoami.py",
      "src/hscaffold/command/hscaffold.py",
      "docs/technical/interfaces/git-host.md"
    ],
    "brief": "Add the command `hscaffold whoami [--set <handle>]`, so that tests/command/test_whoami.py of K06 passes.\n\nSpecifications: D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md).\n\nFollow src/hscaffold/command/lifecycle/doctor.py: a command class holds no logic (no branch, loop, `try`, `with` or comprehension). It builds Whoami with `self._roots()` and its lookup, calls it, and leaves with `self._leave(ctx, code)`. Register it in HscaffoldCommand.application() after the doctor command, and name it in that method's docstring.\n\nInterface (the tests and the code meet on it): Used: `hscaffold.module.lifecycle.whoami.whoami.Whoami(roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)` with whoami(handle: Optional[str] = None) -> ExitCode; `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` (existing: _roots(), _leave(ctx, code), register(app), abstract callback()).\n\nModule `hscaffold.command.whoami`:\nclass WhoamiCommand(LifecycleCommand)\n  NAME: ClassVar[str] = \"whoami\"; HELP: ClassVar[str]; SET_HELP: ClassVar[str]\n  def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]\n  def whoami(self, ctx: typer.Context, handle: Annotated[Optional[str], typer.Option(\"--set\", help=WhoamiCommand.SET_HELP)] = None) -> None\nRegistered by HscaffoldCommand.application() of `hscaffold.command.hscaffold` after the doctor command.",
    "done_when": "`uv run pytest tests/command -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass, and `uv run hscaffold whoami --help` lists `--set`.",
    "interface": "Used: `hscaffold.module.lifecycle.whoami.whoami.Whoami(roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, settings: Optional[PersonalSettingsFile] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)` with whoami(handle: Optional[str] = None) -> ExitCode; `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` (existing: _roots(), _leave(ctx, code), register(app), abstract callback()).\n\nModule `hscaffold.command.whoami`:\nclass WhoamiCommand(LifecycleCommand)\n  NAME: ClassVar[str] = \"whoami\"; HELP: ClassVar[str]; SET_HELP: ClassVar[str]\n  def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]\n  def whoami(self, ctx: typer.Context, handle: Annotated[Optional[str], typer.Option(\"--set\", help=WhoamiCommand.SET_HELP)] = None) -> None\nRegistered by HscaffoldCommand.application() of `hscaffold.command.hscaffold` after the doctor command.",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "The Team section of hscaffold doctor",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K14"
    ],
    "files": [
      "src/hscaffold/model/module/lifecycle/doctor/check/enums.py",
      "src/hscaffold/module/lifecycle/doctor/team/__init__.py",
      "src/hscaffold/module/lifecycle/doctor/team/team.py",
      "src/hscaffold/module/lifecycle/doctor/doctor.py",
      "tests/module/lifecycle/doctor/test_report.py"
    ],
    "brief": "Make `hscaffold doctor` list each person of the project with their roles and say who the user of the machine is, so that the tests of K07 pass.\n\nSpecifications: UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), FL-F9-02 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md), E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).\n\n- TeamCheck finds the person with `Identity` and the lines of harness.yaml with `PeopleAccounts(path, team, adapter.find_account).line_of(...)`. It goes through the adapter's interface only.\n- In doctor.py, build the adapter with `self.lookup.git_host(config)`. On SERegistryError add no Team section: the Git host section already reports it. Keep the TeamCheck of the run on the instance, so that `doctor()` can call `record()` after `diagnose()`. `diagnose()` still writes nothing, as `hscaffold init` relies on it.\n- Change the Notes of the Doctor class: it writes nothing but `team.me` of the personal settings, once, for a verified person.\n- No token, email or file content is logged or printed.\n\nInterface (the tests and the code meet on it): Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person, person_of, unheld_approvers() -> List[Tuple[kind, role]]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path(), read() (its team.me) and record_me(person_id) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `hscaffold.core.config.people.account.account.PeopleAccounts(path, team, find, logger=None)` with line_of(location: Tuple[Union[str, int], ...]) -> Optional[int]; `hscaffold.module.lifecycle.identity.identity.Identity(team, adapter, settings, logger=None)` with self_stated() -> bool and resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]]; `DoctorCheck` (section, status, subject, detail, fix), `CheckStatus` (OK, WARN, FAIL, INFO), `GitHostAdapter`, `GitAccount`, `Degradation`, `SEGitHostError` (existing).\n\nModule `hscaffold.model.module.lifecycle.doctor.check.enums` (changed): CheckSection.TEAM = \"team\".\n\nModule `hscaffold.module.lifecycle.doctor.team.team`:\nclass TeamCheck\n  def __init__(self, path: Path, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None   (path is the harness.yaml)\n  person: Optional[TeamPerson], the person checks() resolved, None before\n  def checks(self) -> List[DoctorCheck]: all of section TEAM: one line per person in the order of the file, one per unheld approver, then the lines of `you`\n  def record(self) -> bool: records person.id as team.me when a person was resolved and team.me is unset; a settings error is logged as a warning and gives False\n\nLine of a person: subject = id; detail starts with \"<name>, roles <role, role>, account <git-account>\".\n  account found, of a person: OK\n  account unknown (find_account gives None): WARN, detail adds \", unknown to the host (harness.yaml, line <n>)\" with the line of git-account, fix \"Correct git-account in team.people of harness.yaml through a pull request.\"\n  account of an automation: WARN, detail adds \", an automation and not a person (harness.yaml, line <n>)\", same fix\n  Degradation, or an SEGitHostError: INFO, detail adds \", account not checked\"; after an error the host is not called again for the next people\n  active false: INFO, detail \"<name>, left the project\", no call of the host\nLine of an unheld approver: FAIL, subject \"team.approvers.<kind>\", detail \"no active person holds the role <role> (harness.yaml, line <n>)\" with the line of the kind, fix \"Give the role to a person, or name another role, through a pull request.\"\nLines of the user, subject \"you\":\n  host with accounts, person found: OK \"account <login> is <id>, roles <role, role>\"; when team.me is another id, also WARN \"team.me is <me>, but the account <login> is <id>\", fix \"Run: hscaffold whoami --set <id>\"\n  account of no active person: FAIL \"the account <login> is in no active entry of team.people\", fix \"Ask the team lead to add it to team.people of harness.yaml through a pull request.\"\n  account of an automation: INFO \"the account <login> is an automation, never an assignee\"\n  Degradation: INFO \"account not read\"; SEGitHostError: INFO \"account not read: <cause>\", fix = its action\n  host without accounts (plain Git), person stated: OK \"you said you are <id>, roles <role, role>\"; nothing stated: WARN \"not stated: the Git host has no account\", fix \"Run: hscaffold whoami --set <handle>, an id of team.people.\"\n  settings that cannot be used (SEPersonalSettingsError): WARN, detail = its cause, fix = its action\n\nModule `hscaffold.module.lifecycle.doctor.doctor` (changed): the constructor is unchanged; SECTION_TITLES[CheckSection.TEAM] = \"Team\", printed after the Git host section; diagnose() adds TeamCheck(...).checks() when harness.yaml has a team, git_host is true, drift_only is false and the adapter loads, with PersonalSettingsFile(home=roots.home), and writes nothing; doctor() calls record() after diagnose().",
    "done_when": "`uv run pytest tests/module/lifecycle tests/model/module/lifecycle tests/module/setup tests/contract/git/host/github/test_doctor.py -n 2`, `uv run pytest tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Used: `TeamConfig` of `hscaffold.model.core.config.team.config` (people, person, person_of, unheld_approvers() -> List[Tuple[kind, role]]); `TeamPerson` (id, name, git_account, roles, active); `PersonalSettingsFile(home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None)` of `hscaffold.core.config.people.settings.settings` with path(), read() (its team.me) and record_me(person_id) -> bool; its errors SEPersonalSettingsError of `hscaffold.core.config.people.settings.exception`; `hscaffold.core.config.people.account.account.PeopleAccounts(path, team, find, logger=None)` with line_of(location: Tuple[Union[str, int], ...]) -> Optional[int]; `hscaffold.module.lifecycle.identity.identity.Identity(team, adapter, settings, logger=None)` with self_stated() -> bool and resolve() -> Tuple[Optional[GitAccount], Optional[TeamPerson]]; `DoctorCheck` (section, status, subject, detail, fix), `CheckStatus` (OK, WARN, FAIL, INFO), `GitHostAdapter`, `GitAccount`, `Degradation`, `SEGitHostError` (existing).\n\nModule `hscaffold.model.module.lifecycle.doctor.check.enums` (changed): CheckSection.TEAM = \"team\".\n\nModule `hscaffold.module.lifecycle.doctor.team.team`:\nclass TeamCheck\n  def __init__(self, path: Path, team: TeamConfig, adapter: GitHostAdapter, settings: PersonalSettingsFile, logger: Optional[Logger] = None) -> None   (path is the harness.yaml)\n  person: Optional[TeamPerson], the person checks() resolved, None before\n  def checks(self) -> List[DoctorCheck]: all of section TEAM: one line per person in the order of the file, one per unheld approver, then the lines of `you`\n  def record(self) -> bool: records person.id as team.me when a person was resolved and team.me is unset; a settings error is logged as a warning and gives False\n\nLine of a person: subject = id; detail starts with \"<name>, roles <role, role>, account <git-account>\".\n  account found, of a person: OK\n  account unknown (find_account gives None): WARN, detail adds \", unknown to the host (harness.yaml, line <n>)\" with the line of git-account, fix \"Correct git-account in team.people of harness.yaml through a pull request.\"\n  account of an automation: WARN, detail adds \", an automation and not a person (harness.yaml, line <n>)\", same fix\n  Degradation, or an SEGitHostError: INFO, detail adds \", account not checked\"; after an error the host is not called again for the next people\n  active false: INFO, detail \"<name>, left the project\", no call of the host\nLine of an unheld approver: FAIL, subject \"team.approvers.<kind>\", detail \"no active person holds the role <role> (harness.yaml, line <n>)\" with the line of the kind, fix \"Give the role to a person, or name another role, through a pull request.\"\nLines of the user, subject \"you\":\n  host with accounts, person found: OK \"account <login> is <id>, roles <role, role>\"; when team.me is another id, also WARN \"team.me is <me>, but the account <login> is <id>\", fix \"Run: hscaffold whoami --set <id>\"\n  account of no active person: FAIL \"the account <login> is in no active entry of team.people\", fix \"Ask the team lead to add it to team.people of harness.yaml through a pull request.\"\n  account of an automation: INFO \"the account <login> is an automation, never an assignee\"\n  Degradation: INFO \"account not read\"; SEGitHostError: INFO \"account not read: <cause>\", fix = its action\n  host without accounts (plain Git), person stated: OK \"you said you are <id>, roles <role, role>\"; nothing stated: WARN \"not stated: the Git host has no account\", fix \"Run: hscaffold whoami --set <handle>, an id of team.people.\"\n  settings that cannot be used (SEPersonalSettingsError): WARN, detail = its cause, fix = its action\n\nModule `hscaffold.module.lifecycle.doctor.doctor` (changed): the constructor is unchanged; SECTION_TITLES[CheckSection.TEAM] = \"Team\", printed after the Git host section; diagnose() adds TeamCheck(...).checks() when harness.yaml has a team, git_host is true, drift_only is false and the adapter loads, with PersonalSettingsFile(home=roots.home), and writes nothing; doctor() calls record() after diagnose().",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "READMEs of the Git host adapters and the GitHub adapter page",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/github/README.md",
      "src/hscaffold/extension/adapter/git/github/.graphify/",
      "src/hscaffold/extension/adapter/git/gitlab/README.md",
      "src/hscaffold/extension/adapter/git/gitlab/.graphify/",
      "src/hscaffold/extension/adapter/git/bitbucket/README.md",
      "src/hscaffold/extension/adapter/git/bitbucket/.graphify/",
      "src/hscaffold/extension/adapter/git/plain/README.md",
      "src/hscaffold/extension/adapter/git/plain/.graphify/",
      "docs/technical/adapters/github.md"
    ],
    "brief": "Update the READMEs of the four Git host adapters, redraw their graphs, and say in the GitHub adapter page how the current account is found, with the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Read the code first, and describe only what it does.\n\nSpecifications: REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md).\n\n- github, gitlab, bitbucket: the account of the credential comes first; in a CI run, the verified actor replaces an automation's account or a credential that may not read its own; name the two environment variables of each host.\n- plain: the `account/` folder, the handle stated once with `hscaffold whoami --set <handle>`, and that `git config` is never read for it.\n- docs/technical/adapters/github.md: a short paragraph under Capabilities on `current_account` in GitHub Actions. Keep every other section as it is.\n\nDraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/github`, and the same for the folders gitlab, bitbucket and plain beside it, print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "READMEs of the configuration, its models and the lifecycle models",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K16"
    ],
    "files": [
      "src/hscaffold/core/config/README.md",
      "src/hscaffold/core/config/.graphify/",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/",
      "src/hscaffold/model/module/lifecycle/README.md",
      "src/hscaffold/model/module/lifecycle/.graphify/"
    ],
    "brief": "Update three READMEs and redraw their graphs, with the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Read the code first, and describe only what it does.\n\nSpecifications: E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md), E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md).\n\n- core/config: the `people/` folder (the line of a refusal, the check of the accounts, the personal settings file and its path on each system), and what `load` now says for a wrong person. Say that harness.yaml is shared and changes through a pull request, and that credentials and personal settings never go into it.\n- model/core/config: the `team` section with a short YAML example of two people, the roles and the approvers, what is refused, and the `personal` models.\n- model/module/lifecycle: the `team` section of the doctor report.\n\nDraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/config`, the same with `--folder src/hscaffold/model/core/config` and with `--folder src/hscaffold/model/module/lifecycle` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K19",
    "title": "READMEs of the lifecycle module and of the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/lifecycle/.graphify/",
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update two READMEs and redraw their graphs, with the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Read the code first, and describe only what it does.\n\nSpecifications: UC-F9-02 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), FL-F9-02 (docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md), D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), UC-F9-08 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md).\n\n- module/lifecycle: the `identity/` and `whoami/` folders, the Team section of the doctor report with what each status means, and the newcomer's path: install, `hscaffold credentials set <host>`, `hscaffold doctor`, and on plain Git `hscaffold whoami --set <handle>`. Say that doctor writes only `team.me` in the personal settings.\n- command: `hscaffold whoami` and its `--set` option, with its exit codes.\n\nName no command that does not exist yet, such as `hscaffold team add`. Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and the same with `--folder src/hscaffold/command` print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
