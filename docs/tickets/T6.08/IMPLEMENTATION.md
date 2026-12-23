# 🎫 T6.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The account is the verified one of the host, never `git config` (D44, TICKET.md criterion 5).
- Credentials and personal settings stay out of the shared `harness.yaml` (BR-F9-06, criterion 4).
- The layers `command` to `model` import only downward (D54, `layer-imports`), and a command class holds no logic (AGENT.md).
- Every function logs and every `raise` is preceded by an ERROR log (`silent-function`, `raise-log`).
- The tests pass on Windows, macOS and Linux (criterion 7).
- No mocks, real things (AGENT.md "Tests"), and at most five Python files per folder.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the CI-actor logic lives | Written once in `GitHostAdapter`; each adapter sets `CI_FLAG`/`CI_ACTOR` and passes a read | Logic per adapter, or a separate helper class | One place to test, no duplication across GitHub, GitLab and Bitbucket |
| [📜 D2](#d2) | What happens when the credential is refused and no actor stands in | Log at ERROR, then a bare re-raise | Wrap in a new exception, or return a `Degradation` | Keeps the original error type and satisfies `raise-log` |
| [📜 D3](#d3) | How the line of a refusal is found | `PeopleLine` walks `yaml.compose` nodes | Search the text for the key, or use ruamel.yaml | Exact for block and flow styles, comments and CRLF, with no new dependency |
| [📜 D4](#d4) | How `core` reaches the host's account look-up | `PeopleAccounts` takes the look-up as a callable | Import the git adapter in `core` | Keeps the layer rule: `core` never imports an adapter (D54) |
| [📜 D5](#d5) | Where the refusal is logged and raised in `load` | Build the refusal first, then one log and one `raise` | Two branches, one for team errors and one for the others | One raise satisfies `raise-log` |
| [📜 D6](#d6) | The team section's validators | Three before-validators plus three after-validators, building sub-models in the before step | One combined after-validator, or letting pydantic build the sub-models and wrapping its errors | Each validator has one error and a short body; the section keeps its own exception and cause chain |
| [📜 D7](#d7) | How the section error carries its location | `location` as a third constructor argument, stored in an attribute | Encode it only in the message | Callers and tests read a structured path, and `SEException` is untouched |
| [📜 D8](#d8) | Validators of the plan, push and release approver lists | One shared `validate_roles`, choosing its exception from an `ERRORS` ClassVar by field name | Three validators calling a helper, or three duplicated validators | AGENT.md lets fields with one rule share a validator; a helper would need a banned static method |
| [📜 D9](#d9) | Pattern check on ids and role names | `re.match` with `^...$` on the person id and role name | `re.fullmatch` | Simple and consistent with the first draft |
| [📜 D10](#d10) | How `record_me` writes the personal settings | Read first, compare whole settings, write only when different, through `HarnessConfigFile().write` | Always write, or write with its own temporary file | The file and its mtime stay untouched when unchanged, and the same-bytes atomic writer is reused |
| [📜 D11](#d11) | Plain Git account source | `PlainAccount` reads the stated handle at each `current_account` call; harness.yaml existence tested before `load` | Read once at construction, or catch `SEHarnessFileMissing` | A handle stated later is seen at once, building reads nothing, and no ERROR is logged for an absent file |
| [📜 D12](#d12) | Who filters people who left | `Identity.resolve` filters inactive people and automation accounts itself | Change `TeamConfig.person_of` to skip them | `person_of` includes people who left by design and is outside this task |
| [📜 D13](#d13) | Where the answer of `whoami` is checked | The typed answer goes through the same `_state` check as `--set` | Separate validation for typed answers | Same refusals and no duplicated code |
| [📜 D14](#d14) | How the Doctor passes the team check to `doctor()` | A public `team_check` attribute reset at each `diagnose()`; `doctor()` calls `record()` after display | Return it through `Diagnostic`, or record inside `diagnose()` | `Diagnostic` unchanged and `diagnose()` writes nothing, which `hscaffold init` relies on |
| [📜 D15](#d15) | How `TeamCheck` looks accounts up | It calls `adapter.find_account` itself, one line per person | Call `PeopleAccounts.check()` | One refusal can stop later look-ups and give an 'account not checked' line |
| [📜 D16](#d16) | Whoami and the Typer command | `WhoamiCommand` takes only a lookup and a logger, builds `Whoami(self._roots(), self.lookup)`, registered after doctor | Pass settings and console from the command, or the version like doctor | Command stays logic-free like `DoctorCommand` |
| [📜 D17](#d17) | Host stand-ins in tests | Per-class state on a static `build()` subclass (`PeopleHost`, `TeamHost`) | Constructor state, or a module-level factory | The registry builds hosts with only `(config, caller)`; `StandInHost.scenario` does the same |
| [📜 D18](#d18) | Plain Git tests | The real `PlainGitAdapter` with a real `git init` clone holding `user.name` and `user.email` | A stand-in plain host, or only a settings file | Proves `git config` is never read (criterion 5) |
| [📜 D19](#d19) | Parametrising the account tests over hosts | One parametrised fixture `automation_host` for GitHub, GitLab and Bitbucket | A class or file per host | Identical assertions and five files or fewer |
| [📜 D20](#d20) | Platform of the unwritable-file test | Skip inline on win32 or for root | Check `os.access` after chmod | Declared up front, as `NOT_ROOT` is elsewhere; `chmod(0o500)` does not stop writes on Windows |
| [📜 D21](#d21) | README graphs | Not drawn; existing Code graph sections left unchanged | Draw them as the brief asked | TKT-29 says no ticket draws a graph; `readmes.py graph --all` draws them when a phase ends |
| [📜 D22](#d22) | Wording of the doctor and D44 claims in the README | 'Writes nothing but `team.me`', and the D44 row says who the user is from the verified account or stated id, never `git config` | Keep the older wording | The old text was false once `TeamCheck.record()` writes `team.me`; the claim of tickets belongs to T6.09 |
| [📜 D23](#d23) | Documenting the Windows/CI account | One Business logic bullet per host README and a paragraph in the GitHub adapter page | A new section or a table row | Keeps the template's section order (TKT-29) |

## <a id="d1"></a>📜 D1: Where the CI-actor logic lives

**Chosen:** Written once in `GitHostAdapter`; each adapter sets `CI_FLAG`/`CI_ACTOR` and passes a read · **Where:** [`src/hscaffold/extension/adapter/git/host.py:163-206`](../../../src/hscaffold/extension/adapter/git/host.py#L163-L206) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Logic once in the base adapter | One place to test; the three adapters differ only by two variable names | The base class grows |
| Per-adapter logic | Each adapter is self-contained | Triplicate code and tests; AGENT.md wants similar logic written once |
| A separate helper class | Keeps the base smaller | Not argued by the worker beyond the base choice |

**Trade-off:** Accepted as stated: a bigger base adapter against no duplication.

**Revisit when:** a fourth host needs different CI rules.

## <a id="d2"></a>📜 D2: What happens when the credential is refused and no actor stands in

**Chosen:** Log at ERROR, then a bare re-raise · **Where:** [`src/hscaffold/extension/adapter/git/host.py:180-206`](../../../src/hscaffold/extension/adapter/git/host.py#L180-L206) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Log then bare re-raise | `raise-log` satisfied; callers already catch `SEGitHostError` | No team context in the error |
| Wrap in a new exception | Could carry context | Changes the type callers catch |
| Return a `Degradation` | No exception | Hides a refused credential as a soft result |

**Trade-off:** Keep the original error because callers handle host errors already.

**Revisit when:** a caller needs the team context in the error.

## <a id="d3"></a>📜 D3: How the line of a refusal is found

**Chosen:** `PeopleLine` walks `yaml.compose` nodes · **Where:** [`src/hscaffold/core/config/people/line/line.py:33`](../../../src/hscaffold/core/config/people/line/line.py#L33) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `yaml.compose` nodes | Exact marks, no dependency | More code |
| `safe_load` plus text search | Short | Can pick the wrong line when a key repeats |
| ruamel.yaml | Line information built in | A new dependency |

**Trade-off:** More code for an exact line.

**Revisit when:** the project already needs ruamel.yaml.

## <a id="d4"></a>📜 D4: How `core` reaches the host's account look-up

**Chosen:** `PeopleAccounts` takes the look-up as a callable · **Where:** [`src/hscaffold/core/config/people/account/account.py:31`](../../../src/hscaffold/core/config/people/account/account.py#L31) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ A callable | Layers respected | Caller wiring |
| Import the adapter | No wiring | Breaks D54, `layer-imports` fails |

**Trade-off:** Wiring in the caller.

**Revisit when:** the layers change.

## <a id="d5"></a>📜 D5: Where the refusal is logged and raised in `load`

**Chosen:** Build the refusal first, then one log and one `raise` · **Where:** [`src/hscaffold/core/config/file.py:308-318`](../../../src/hscaffold/core/config/file.py#L308-L318) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One place | One `raise`, one log | Assigns `location` after building |
| Two branches | Simpler to read per case | Two raises, two logs |

**Trade-off:** A small assignment for one raise.

**Revisit when:** a third kind of refusal needs its own handling.

## <a id="d6"></a>📜 D6: The team section's validators

**Chosen:** Three before-validators plus three after-validators, building sub-models in the before step · **Where:** [`src/hscaffold/model/core/config/team/config.py:41-177`](../../../src/hscaffold/model/core/config/team/config.py#L41-L177) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Several small validators | One error each | `type: ignore` comments |
| One combined after-validator | One method | A long body with several errors |
| Widen the return annotation | No ignores | Forbidden by the `any-object` rule |
| Let pydantic build and wrap its errors | No ignores | Loses the section's own exception and its location |

**Trade-off:** Ignores for clear errors.

**Revisit when:** pydantic allows a typed before-validator return.

## <a id="d7"></a>📜 D7: How the section error carries its location

**Chosen:** `location` as a third constructor argument, stored in an attribute · **Where:** [`src/hscaffold/model/core/config/team/exception/team_config_exceptions.py`](../../../src/hscaffold/model/core/config/team/exception/team_config_exceptions.py) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Attribute | `HarnessConfigFile.load` uses it to find the line | A different constructor |
| Message only | Simple | The line would need parsing text |

**Trade-off:** A richer exception.

**Revisit when:** more exceptions need a location.

## <a id="d8"></a>📜 D8: Validators of the plan, push and release approver lists

**Chosen:** One shared `validate_roles`, choosing its exception from an `ERRORS` ClassVar by field name · **Where:** [`src/hscaffold/model/core/config/team/approver/approver.py:42`](../../../src/hscaffold/model/core/config/team/approver/approver.py#L42) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ One shared validator | No duplication | Departs from the brief |
| Three validators with a helper | Matches the brief | Static method banned |
| Three duplicated | Matches the brief | Duplication |

**Trade-off:** A departure from the brief for the AGENT.md rule.

**Revisit when:** the three lists get different rules.

## <a id="d9"></a>📜 D9: Pattern check on ids and role names

**Chosen:** `re.match` with `^...$` on the person id and role name · **Where:** [`src/hscaffold/model/core/config/team/person/person.py:62`](../../../src/hscaffold/model/core/config/team/person/person.py#L62) · **Source:** read from the diff; review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `re.match` with `$` | Short | Accepts a trailing newline |
| `re.fullmatch` | Strict; `PersonalTeam` already uses it (K10) | Not done here |

**Trade-off:** A known gap, left as a follow-up by the reviewer, not blocking.

**Revisit when:** the follow-up is taken up.

## <a id="d10"></a>📜 D10: How `record_me` writes the personal settings

**Chosen:** Read first, compare whole settings, write only when different, through `HarnessConfigFile().write` · **Where:** [`src/hscaffold/core/config/people/settings/settings.py:114`](../../../src/hscaffold/core/config/people/settings/settings.py#L114) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare, then write | No needless write | An extra read |
| Always write | Simple | Rewrites an unchanged file |
| Compare only `team.me` | Narrower | Equivalent while `team.me` is the only key |
| Own temporary-file write | Independent | Duplicates the atomic writer |

**Trade-off:** One read for no needless write.

**Revisit when:** the settings gain other keys.

## <a id="d11"></a>📜 D11: Plain Git account source

**Chosen:** `PlainAccount` reads the stated handle at each `current_account` call; harness.yaml existence tested before `load` · **Where:** [`src/hscaffold/extension/adapter/git/plain/account/account.py:53`](../../../src/hscaffold/extension/adapter/git/plain/account/account.py#L53) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Read per call | Always current | Reads on every call |
| Read once | One read | Misses a later statement |
| Catch the missing error | No stat | `load` logs it at ERROR; the contract test allows none |

**Trade-off:** Repeated reads.

**Revisit when:** reads become costly.

## <a id="d12"></a>📜 D12: Who filters people who left

**Chosen:** `Identity.resolve` filters inactive people and automation accounts itself · **Where:** [`src/hscaffold/module/lifecycle/identity/identity.py:80`](../../../src/hscaffold/module/lifecycle/identity/identity.py#L80) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter in `Identity` | `person_of` unchanged | Logic in two places |
| Change `person_of` | One place | Alters a method another task owns |

**Trade-off:** Filtering stays local.

**Revisit when:** other callers need the same filter.

## <a id="d13"></a>📜 D13: Where the answer of `whoami` is checked

**Chosen:** The typed answer goes through the same `_state` check as `--set` · **Where:** [`src/hscaffold/module/lifecycle/whoami/whoami.py:130`](../../../src/hscaffold/module/lifecycle/whoami/whoami.py#L130) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One path | Same refusals | No retry |
| Separate validation | Could retry | Duplicates the checks |

**Trade-off:** No retry.

**Revisit when:** the specification asks for a retry.

## <a id="d14"></a>📜 D14: How the Doctor passes the team check to `doctor()`

**Chosen:** A public `team_check` attribute reset at each `diagnose()`; `doctor()` calls `record()` after display · **Where:** [`src/hscaffold/module/lifecycle/doctor/doctor.py:578-579`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L578-L579) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Attribute | No model change; no write in `diagnose` | Instance state |
| Return in `Diagnostic` | No state | Changes a model |
| Record in `diagnose()` | Simple | `diagnose()` would write |

**Trade-off:** Instance state.

**Revisit when:** `Diagnostic` is extended for another reason.

## <a id="d15"></a>📜 D15: How `TeamCheck` looks accounts up

**Chosen:** It calls `adapter.find_account` itself, one line per person · **Where:** [`src/hscaffold/module/lifecycle/doctor/team/team.py:115`](../../../src/hscaffold/module/lifecycle/doctor/team/team.py#L115) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Own loop | One line per person | Duplication |
| `PeopleAccounts.check()` | Reuse | Raises on the first refusal, so one line per person is impossible |

**Trade-off:** Duplicated loop, and an unused `check()` (follow-up).

**Revisit when:** T6.09 or T6.11 wire `check()` in.

## <a id="d16"></a>📜 D16: Whoami and the Typer command

**Chosen:** `WhoamiCommand` takes only a lookup and a logger, builds `Whoami(self._roots(), self.lookup)`, registered after doctor · **Where:** [`src/hscaffold/command/whoami.py:54`](../../../src/hscaffold/command/whoami.py#L54) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Module makes its settings | Less wiring | Module builds its own console |
| Pass them in | Explicit | More wiring |

**Trade-off:** Less wiring in the command.

**Revisit when:** tests need to inject the console.

## <a id="d17"></a>📜 D17: Host stand-ins in tests

**Chosen:** Per-class state on a static `build()` subclass (`PeopleHost`, `TeamHost`) · **Where:** [`tests/module/lifecycle/doctor/team/people_host.py:50`](../../../tests/module/lifecycle/doctor/team/people_host.py#L50) · **Source:** K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Class-level state | Works through a registry | A class per scenario |
| Constructor arguments | Simple | The registry cannot give them |

**Trade-off:** A class per scenario.

**Revisit when:** the registry takes arguments.

## <a id="d18"></a>📜 D18: Plain Git tests

**Chosen:** The real `PlainGitAdapter` with a real `git init` clone holding `user.name` and `user.email` · **Where:** [`tests/extension/adapter/git/account/test_plain.py:28`](../../../tests/extension/adapter/git/account/test_plain.py#L28) · **Source:** K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Real adapter and clone | Proves criterion 5 | Slower |
| A stand-in host | Faster | Would not exercise the adapter |

**Trade-off:** A little speed.

**Revisit when:** git is not available in CI.

## <a id="d19"></a>📜 D19: Parametrising the account tests over hosts

**Chosen:** One parametrised fixture `automation_host` for GitHub, GitLab and Bitbucket · **Where:** [`tests/extension/adapter/git/account/conftest.py:52`](../../../tests/extension/adapter/git/account/conftest.py#L52) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ One fixture | Same assertions for the three hosts | Branches in the fixture |
| A class per host | Clear | More files, folder limit |

**Trade-off:** A branching fixture.

**Revisit when:** a host needs different assertions.

## <a id="d20"></a>📜 D20: Platform of the unwritable-file test

**Chosen:** Skip inline on win32 or for root · **Where:** [`tests/module/lifecycle/doctor/team/user/test_record.py:43`](../../../tests/module/lifecycle/doctor/team/user/test_record.py#L43) · **Source:** K07; review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline `skipif` | Visible | Not shared |
| Check at run time | No platform list | Skip decided late |
| A parent that is a file | Works everywhere | Not done; a follow-up |

**Trade-off:** Windows does not run it.

**Revisit when:** the follow-up is done.

## <a id="d21"></a>📜 D21: README graphs

**Chosen:** Not drawn; existing Code graph sections left unchanged · **Where:** [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) · **Source:** K19, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave them | Follows TKT-29 | Stale graph |
| Draw now | Follows the brief | Breaks TKT-29 |

**Trade-off:** Stale graphs.

**Revisit when:** the phase ends.

## <a id="d22"></a>📜 D22: Wording of the doctor and D44 claims in the README

**Chosen:** 'Writes nothing but `team.me`', and the D44 row says who the user is from the verified account or stated id, never `git config` · **Where:** [`src/hscaffold/module/lifecycle/README.md:74`](../../../src/hscaffold/module/lifecycle/README.md#L74) · **Source:** K19; review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword | Checkable against code | None |
| Keep the claim wording | Anticipates T6.09 | Describes code that does not exist |

**Trade-off:** Nothing.

**Revisit when:** T6.09 lands.

## <a id="d23"></a>📜 D23: Documenting the Windows/CI account

**Chosen:** One Business logic bullet per host README and a paragraph in the GitHub adapter page · **Where:** [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Bullet and paragraph | No new heading | Brief |
| New section | Room | Changes the template shape |

**Trade-off:** Brevity.

**Revisit when:** the account logic grows.

## 🧐 Assumptions behind the choices

None.
