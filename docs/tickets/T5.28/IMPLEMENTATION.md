# 🎫 T5.28: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Facilitation off must leave the interview unchanged, and nothing enters the record unchosen (criteria 1 and 3 of [TICKET.md](TICKET.md), BR-F11-03).
- Agents start through the AI coding tool adapter (REQ-T06-02), and models are Pydantic classes in `model/` that never log (D37, [AGENT.md](../../../AGENT.md)).
- UC-F11-08 and BR-F11-08 are Proposed, so the ticket builds no command or key beyond the roadmap row (TKT-8).
- The engine's data lives in one `conf/` folder, with a test that refuses other files (D56, the person's request in [PROGRESS.md](PROGRESS.md)).
- A phase of the code layout (D54) allows no Python file outside the six layers.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the engine's data lives | One `app.yaml` with a section per catalogue | One file per catalogue beside its module | A 7,419-line file |
| [📜 D2](#d2) | How the panel fails | One failing role fails the whole panel | Show the partial results | No partial help |
| [📜 D3](#d3) | How facilitation is started | `InterviewFacilitation(enabled=False)`, not wired | Wire it to a command and `harness.yaml` | Users cannot start it yet |
| [📜 D4](#d4) | An unchosen proposal | Dropped | Recorded as proposed | A proposal cannot be found later |
| [📜 D5](#d5) | Agent permissions | Tier MID, no tools, 600 s | Give tools or a stronger tier | Agents only read the text sent |
| [📜 D6](#d6) | Reading `app.yaml` | Parsed once per process, shared | Parse per instance with `safe_load` | Callers must not change a value |
| [📜 D7](#d7) | The log level | Applies to the console only | Make it set the logger | The file keeps every DEBUG line |
| [📜 D8](#d8) | The Git hosts' templates link | The GitHub and GitLab adapter classes | `lookup.py` or the host base class | Two links |
| [📜 D9](#d9) | The coverage error message | One f-string on one line | An `f` on the second piece only | A long line with `noqa: E501` |
| [📜 D10](#d10) | Testing a missing section | A real `AppConfigFile` on a temporary file | Patch the shipped file or mock | A temporary file per test |
| [📜 D11](#d11) | The conflicting README hunk | develop's side with `git merge-file --theirs` | Keep ours or hand-merge | One stale tree line |

## <a id="d1"></a>📜 D1: Where the engine's data lives

**Chosen:** one `app.yaml` section per catalogue, `logger.yaml` and `conf/templates/<owner>/` · **Where:** [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) · **Source:** plan, D56

| Option | For | Against |
| --- | --- | --- |
| ✅ One `app.yaml` | One place to read; [`data-placement`](../../../tests/convention/scanner/layout/data_placement.py#L25) can refuse any other file | A very large file |
| Beside each module | Data next to its code | YAML and Markdown among Python modules, and a search to find them (D56) |
| One file per catalogue in `conf/` | Small files | Their number grows with each pack and adapter (D56) |

**Trade-off:** a large file for one place to look.

**Revisit when:** the file becomes too slow to read or edit by hand.

## <a id="d2"></a>📜 D2: How the panel fails

**Chosen:** one failing role fails the panel · **Where:** [`panel.py:93`](../../../src/hscaffold/module/setup/interview/facilitation/panel/panel.py#L93) · **Source:** plan, UC-F11-08 error flow 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole panel fails | Allowed by error flow 1; criterion 6 holds simply | A good proposal from four roles is lost |
| Partial results | More proposals | The specifications do not say how to show them |

**Trade-off:** simplicity for completeness.

**Revisit when:** UC-F11-08 is confirmed with a rule for partial results.

## <a id="d3"></a>📜 D3: How facilitation is started

**Chosen:** an entry class, off by default, wired nowhere · **Where:** [`facilitation.py:45`](../../../src/hscaffold/module/setup/interview/facilitation/facilitation.py#L45) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Not wired | The names `--facilitate`, `interview.facilitation` and `interview.panel` are Proposed; criterion 1 holds | A user cannot start it |
| Wire it | Usable at once | Builds names nobody confirmed (TKT-8) |

**Trade-off:** no user can start it yet.

**Revisit when:** the owner confirms UC-F11-08.

## <a id="d4"></a>📜 D4: An unchosen proposal

**Chosen:** dropped · **Where:** [`choice.py:167`](../../../src/hscaffold/module/setup/interview/facilitation/choice/choice.py#L167) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop | Criterion 3: nothing enters unchosen | Not kept for later |
| Record as `proposed` | UC-F11-08 allows "stay proposed" | Puts an unchosen item in the record |

**Trade-off:** the more conservative option.

**Revisit when:** a later ticket needs to resume a proposal.

## <a id="d5"></a>📜 D5: Agent permissions

**Chosen:** tier MID, no tools, 600 seconds · **Where:** [`headless.py:126`](../../../src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py#L126) · **Source:** plan (an assumption)

The specifications fix none of these values. No tools is the most conservative: the agents can neither read nor change files. The values of the tier and timeout have no measurement behind them (open point).

**Trade-off:** agents see only the text sent.

**Revisit when:** a specification fixes the values.

## <a id="d6"></a>📜 D6: Reading `app.yaml`

**Chosen:** the C safe loader when present, with the parsed document shared while the file is unchanged · **Where:** [`file.py:59-88`](../../../src/hscaffold/core/config/app/file.py#L59-L88) · **Source:** FIX-K28+K30+K17+K33+K29

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared document | The 7,419-line file is parsed once per process | A caller must never change a value in place |
| `yaml.safe_load` per instance | No sharing | Parses the large file each time |

The README now says what the code does. The reason for sharing is not stated by the worker beyond this (open point).

**Revisit when:** a caller needs to change a value.

## <a id="d7"></a>📜 D7: The log level

**Chosen:** the level applies to the console handler; the logger and file stay at DEBUG · **Where:** [`setup.py:182`](../../../src/hscaffold/core/terminal/log/setup.py#L182) · **Source:** FIX-K28+K30+K17+K33+K29

| Option | For | Against |
| --- | --- | --- |
| ✅ Correct the README | No behaviour change outside this ticket; the file keeps every DEBUG line | The variable does not set the logger as first written |
| Change the code | Matches the first README | A behaviour change |

**Revisit when:** the person wants a quieter file.

## <a id="d8"></a>📜 D8: The Git hosts' templates link

**Chosen:** link to the GitHub and GitLab adapter classes · **Where:** [`conf/README.md`](../../../src/hscaffold/conf/README.md) · **Source:** FIX-K28+K30+K17+K33+K29

| Option | For | Against |
| --- | --- | --- |
| ✅ The adapters | They use the templates | Two links |
| `lookup.py` | One link | It does not use them |
| `host.py` base | One link | No template logic |

**Revisit when:** the templates are read in one place.

## <a id="d9"></a>📜 D9: The coverage error message

**Chosen:** one f-string on one line · **Where:** [`coverage.py:64`](../../../src/hscaffold/module/setup/interview/catalog/coverage/coverage.py#L64) · **Source:** K22

The brief asked for one line; the alternative was an `f` on the second piece only. The cost is a long line with `noqa: E501`.

## <a id="d10"></a>📜 D10: Testing a missing section

**Chosen:** swap the reader's config for an `AppConfigFile` on a temporary `app.yaml` · **Where:** [`test_missing_section.py`](../../../tests/module/setup/interview/catalog/coverage/coverage/test_missing_section.py) · **Source:** K22

Patching the shipped file or mocking were the alternatives. AGENT.md asks for real objects, and the shipped file stays untouched.

## <a id="d11"></a>📜 D11: The conflicting README hunk

**Chosen:** develop's side with `git merge-file --theirs` · **Where:** [`module/ticket/README.md:300-308`](../../../src/hscaffold/module/ticket/README.md#L300-L308) · **Source:** FIX-K28+K34

| Option | For | Against |
| --- | --- | --- |
| ✅ develop's side | Clean merge, no new conflict | One stale tree line stays |
| Keep ours | More accurate | Conflicts with develop again |
| Hand-edit | Mixed | Risk of a third version |

**Revisit when:** the branch holds develop's version (see the follow-up in [EXPLAIN.md](EXPLAIN.md)).

## 🧐 Assumptions behind the choices

- Facilitation is not wired: supports [D3](#d3).
- Unchosen proposals are dropped: supports [D4](#d4).
- Tier MID, no tools, 600 seconds: supports [D5](#d5).
- One failing role fails the panel: supports [D2](#d2).
- The move to `conf/` has no criterion, the person asked for it: supports [D1](#d1).
