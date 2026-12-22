# 🧭 Planner facts: T9.06

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `bdee17bb6` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.08** (open): `docs/technical/adapters/github.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/whoami.py`, `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/file.py`, `src/hscaffold/core/config/people/__init__.py`, `src/hscaffold/core/config/people/account/__init__.py`, `src/hscaffold/core/config/people/account/account.py`, `src/hscaffold/core/config/people/exception/__init__.py`, `src/hscaffold/core/config/people/exception/people_errors.py`, `src/hscaffold/core/config/people/line/__init__.py`, `src/hscaffold/core/config/people/line/line.py`, `src/hscaffold/core/config/people/settings/__init__.py`, `src/hscaffold/core/config/people/settings/exception/__init__.py`, `src/hscaffold/core/config/people/settings/exception/personal_settings_errors.py`, `src/hscaffold/core/config/people/settings/settings.py`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/github.py`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/git/host.py`, `src/hscaffold/extension/adapter/git/plain/README.md`, `src/hscaffold/extension/adapter/git/plain/account/__init__.py`, `src/hscaffold/extension/adapter/git/plain/account/account.py`, `src/hscaffold/extension/adapter/git/plain/plain.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/personal/__init__.py`, `src/hscaffold/model/core/config/personal/exception/__init__.py`, `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`, `src/hscaffold/model/core/config/personal/settings.py`, `src/hscaffold/model/core/config/personal/team/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py`, `src/hscaffold/model/core/config/personal/team/team.py`, `src/hscaffold/model/core/config/team/__init__.py`, `src/hscaffold/model/core/config/team/approver/__init__.py`, `src/hscaffold/model/core/config/team/approver/approver.py`, `src/hscaffold/model/core/config/team/approver/exception/__init__.py`, `src/hscaffold/model/core/config/team/approver/exception/team_approvers_exceptions.py`, `src/hscaffold/model/core/config/team/config.py`, `src/hscaffold/model/core/config/team/exception/__init__.py`, `src/hscaffold/model/core/config/team/exception/team_config_exceptions.py`, `src/hscaffold/model/core/config/team/person/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/team_person_exceptions.py`, `src/hscaffold/model/core/config/team/person/person.py`, `src/hscaffold/model/core/config/team/role/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/team_role_exceptions.py`, `src/hscaffold/model/core/config/team/role/role.py`, `src/hscaffold/model/module/lifecycle/README.md`, `src/hscaffold/model/module/lifecycle/doctor/check/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/team/__init__.py`, `src/hscaffold/module/lifecycle/doctor/team/team.py`, `src/hscaffold/module/lifecycle/exception/__init__.py`, `src/hscaffold/module/lifecycle/exception/lifecycle_errors.py`, `src/hscaffold/module/lifecycle/identity/__init__.py`, `src/hscaffold/module/lifecycle/identity/identity.py`, `src/hscaffold/module/lifecycle/whoami/__init__.py`, `src/hscaffold/module/lifecycle/whoami/whoami.py`, `tests/command/test_whoami.py`, `tests/core/config/people/account/test_account.py`, `tests/core/config/people/exception/test_people_errors.py`, `tests/core/config/people/line/test_line.py`, `tests/core/config/people/settings/exception/test_personal_settings_errors.py`, `tests/core/config/people/settings/test_settings.py`, `tests/core/config/people/test_load.py`, `tests/extension/adapter/git/account/cassette/bitbucket-actor.yaml`, `tests/extension/adapter/git/account/cassette/gitlab-actor.yaml`, `tests/extension/adapter/git/account/ci_host.py`, `tests/extension/adapter/git/account/conftest.py`, `tests/extension/adapter/git/account/test_actor.py`, `tests/extension/adapter/git/account/test_host.py`, `tests/extension/adapter/git/account/test_plain.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/personal/team/test_team.py`, `tests/model/core/config/personal/test_settings.py`, `tests/model/core/config/team/approver/test_approver.py`, `tests/model/core/config/team/person/test_person.py`, `tests/model/core/config/team/role/test_role.py`, `tests/model/core/config/team/test_config.py`, `tests/model/module/lifecycle/doctor/check/test_enums.py`, `tests/module/lifecycle/doctor/team/conftest.py`, `tests/module/lifecycle/doctor/team/helpers.py`, `tests/module/lifecycle/doctor/team/people_host.py`, `tests/module/lifecycle/doctor/team/test_people.py`, `tests/module/lifecycle/doctor/team/test_section.py`, `tests/module/lifecycle/doctor/team/test_user.py`, `tests/module/lifecycle/doctor/team/user/test_record.py`, `tests/module/lifecycle/doctor/team/user/test_user.py`, `tests/module/lifecycle/exception/test_lifecycle_errors.py`, `tests/module/lifecycle/identity/team_host.py`, `tests/module/lifecycle/identity/test_identity.py`, `tests/module/lifecycle/whoami/conftest.py`, `tests/module/lifecycle/whoami/helpers.py`, `tests/module/lifecycle/whoami/test_question.py`, `tests/module/lifecycle/whoami/test_statement.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/adapters/github.md` | T6.08 |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | free |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (.github/workflows/package-checksums.yml, packaging/checksums). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.01

Commits on `origin/develop`: `ce2681f26` T9.01: the tar archive test names its system, so it passes on Windows and macOS; `637678fdc` T9.01: Binaries for every platform.

- No Python or TypeScript source module: nothing to pin.

### T9.02

Commits on `origin/develop`: `a2094586b` T9.02: PyPI package.

- No Python or TypeScript source module: nothing to pin.
