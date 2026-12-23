# 🎫 T0.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- stdout is identical at every log level, and logs go to stderr ([REQ-T01-04](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1 to 3 of [TICKET.md](TICKET.md)).
- Errors carry a cause, an action and exit code 1 or 2 ([REQ-T09-06](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- No output holds a typed secret ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [Security](../../specs/05-non-functional/security.md#measure)).
- A command class holds no logic, no `try` ([`AGENT.md`](../../../AGENT.md)), and the three SE roots sit in `base_exceptions.py` only.
- The console script points to [`HscaffoldCommand.main`](../../../src/hscaffold/commands/hscaffold_command.py#L83), an existing class of T0.05.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the exception is caught | `ErrorReport.guard` in `terminal/` | A `try` in the command class | One more class, in exchange for a command with no logic |
| [📜 D2](#d2) | Which logger is configured | Only `hscaffold` | The root logger | Third-party logs are not shown |
| [📜 D3](#d3) | How secrets are masked | One `SecretMask` filter shared by logs and reports | A mask per output | A mutable shared object |
| [📜 D4](#d4) | Exit codes | `ExitCode` IntEnum, 0, 1, 2 | Bare integers | An extra enum file |
| [📜 D5](#d5) | Where the code lives | `terminal/` and `exceptions/` | A new `logging/` folder | Terminal grows |
| [📜 D6](#d6) | Documentation of `main` | Extend the existing flowchart and describe exit codes | Add only new steps | More prose to keep in step |
| [📜 D7](#d7) | Narrowing in the catalogue test | Early `issubclass` `continue` | `cast` or `type: ignore` | Two lines |
| [📜 D8](#d8) | Exceptions README test paragraph | List only what the test checks | Keep the re-export claim | Re-export is documented as a convention test |

## <a id="d1"></a>📜 D1: Where the exception is caught

**Chosen:** [`ErrorReport.guard`](../../../src/hscaffold/terminal/error_report.py#L52) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `guard` in `terminal/` | `main` stays free of branch and `try` | One more class |
| `try` in `HscaffoldCommand.main` | Shorter | Forbidden: a command class holds no `try` ([`AGENT.md`](../../../AGENT.md)) |

**Trade-off:** an extra class for a rule-compliant command.

**Revisit when:** a sub-command needs its own handling.

## <a id="d2"></a>📜 D2: Which logger is configured

**Chosen:** only `hscaffold`, handler replaced by name ([`log_setup.py:95-123`](../../../src/hscaffold/terminal/log_setup.py#L95-L123)) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `hscaffold` logger | Leaves libraries and pytest `caplog` alone; configuring twice keeps one handler | Libraries' logs are not shown |
| Root logger | Shows everything | Changes pytest and library behaviour |

**Trade-off:** library logs stay at their defaults.

**Revisit when:** a dependency's log is needed for support.

## <a id="d3"></a>📜 D3: How secrets are masked

**Chosen:** one `SecretMask`, built in `main` and shared by `LogSetup` and `ErrorReport` ([`hscaffold_command.py:92-96`](../../../src/hscaffold/commands/hscaffold_command.py#L92-L96)) · **Source:** plan, review

| Option | For | Against |
| --- | --- | --- |
| ✅ One shared mask | A secret registered once is masked in logs and errors; text is `***` | A mutable object passed around |
| Separate masks | No sharing | A secret could be masked in one output only |

**Trade-off:** the mask text `***` is an assumption, as the specifications only say "masks". With no credential store before P4, criterion 7 is tested by registering a planted token.

**Revisit when:** P4 adds the credential store that registers real secrets. Open point: `filter` calls `getMessage` unprotected (see the follow-up in [EXPLAIN.md](EXPLAIN.md)).

## <a id="d4"></a>📜 D4: Exit codes

**Chosen:** `@unique` `ExitCode` IntEnum ([`enums.py:7-14`](../../../src/hscaffold/exceptions/enums.py#L7-L14)), 130 left out · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ IntEnum | Matches the `@unique` enum rule of [`AGENT.md`](../../../AGENT.md); names the meaning | An extra file |
| Bare 1 and 2 | Smaller | A magic number, no catalogue |

**Trade-off:** 130 for Ctrl+C is Proposed in the specifications, so it is not defined here.

**Revisit when:** the specifications settle 130.

## <a id="d5"></a>📜 D5: Where the code lives

**Chosen:** classes in the existing `terminal/`, the roots in `exceptions/` · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `terminal/` | The code writes to stderr, T9's concern; no new folder | Terminal gains three classes |
| A `logging/` folder | Clear name | Not in the [repository layout](../../specs/03-technical/repository-layout.md) page |

**Trade-off:** the layout page names no logging folder, so the existing one was reused.

**Revisit when:** T0.09 grows `terminal/` past the five-file limit.

## <a id="d6"></a>📜 D6: Documenting `main` in the commands README

**Chosen:** describe exit codes and level, extend the flowchart · **Where:** [`commands/README.md`](../../../src/hscaffold/commands/README.md) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose plus one extended chart | States the contract scripts rely on; one diagram | Denser chart, prose to keep current |
| Only new diagram steps, or a separate sequence diagram | Smaller change | Contract left unstated |

**Trade-off:** more to maintain. The step numbering left over is a follow-up.

**Revisit when:** the commands README is next edited.

## <a id="d7"></a>📜 D7: Narrowing in the catalogue test

**Chosen:** `if not issubclass(member, BaseException): continue` ([`test_exception_catalog.py:28-31`](../../../tests/exceptions/test_exception_catalog.py#L28-L31)) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Early `continue` | mypy narrows with no escape hatch | Two lines |
| `typing.cast` or `type: ignore` | One line | Hides the type from mypy |

**Trade-off:** two lines for a clean mypy run.

**Revisit when:** never needed unless the test is rewritten.

## <a id="d8"></a>📜 D8: What the exceptions README says the catalogue test checks

**Chosen:** list only name, root, `EXIT_CODE`, message shape, `exit_code` and `str`, and point at the `exception-exports` convention test for re-export; the Overview names `terminal/` for the mapping · **Where:** [`exceptions/README.md`](../../../src/hscaffold/exceptions/README.md) · **Source:** K12, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Match the test | The README is true | Re-export is documented elsewhere |
| Keep the re-export claim and add the check | Fuller catalogue test | A duplicate of a convention test |

**Trade-off:** the README is exact, at the price of splitting the rules between two tests.

**Revisit when:** the convention test is removed.

## 🧐 Assumptions behind the choices

None accepted by the reviewer. The plan's own assumptions, `***` as the mask and exit 2 for `SEInvalidModelException`, support [D3](#d3) and [D4](#d4).
