# 🎫 T2.12: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Six acceptance criteria: check names a topic with no state, coverage report, resume, revisit with history, keys carried, unconfirmed record reported ([TICKET.md](TICKET.md)).
- A command class holds no logic and calls a module; Typer only in `commands/` ([`AGENT.md`](../../../AGENT.md)).
- One class and one file per entity, at most five Python files per folder ([`AGENT.md`](../../../AGENT.md)).
- Every function of several statements logs, and nothing logs a value of `harness.yaml` ([`AGENT.md`](../../../AGENT.md)).
- A write is whole or not at all, and a second run changes no file (NFR-REL-01, NFR-REL-03, NFR-REL-04, REQ-T01-03; [`PLAN.md`](PLAN.md) lists the pages).
- An invalid value prints the field, the value and the expected values, exit 2 (REQ-T09-06).
- The specifications fix no exit code for an unconfirmed record and mark the option names Proposed (TKT-8, [`PLAN.md`](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Differences between `harness.yaml` and the record | List them, overwrite nothing | Ask the person which value stands | The person edits the file or revisits the topic |
| [📜 D2](#d2) | Where the keys are written | `write_keys` of `HarnessConfigFile`, atomic, validated | Write them from the interview module | One more method in the config class |
| [📜 D3](#d3) | Exit codes of the modes | 2 for two modes, 0 or 1 for `--report` | Fix an exit code for an unconfirmed record | A confirmed and a ready record both exit 0 |
| [📜 D4](#d4) | Folder check after an interview | Ignore `docs/` holding only `INTERVIEW.md` | Keep refusing `docs/` | Strays in `docs/` still refuse the folder |
| [📜 D5](#d5) | Resume | Never rewrite the record | Write a resume date in the header | No "Paused on" line |
| [📜 D6](#d6) | Logging in `_left_by_interview` | One DEBUG log before the listing | Log in the early return too, or exempt the function | Silent early return |
| [📜 D7](#d7) | Unknown topic id | Nearest topics by difflib | Plain error | Heuristic cutoff 0.4 |

## <a id="d1"></a>📜 D1: Differences between `harness.yaml` and the record

**Chosen:** list the differing keys and overwrite nothing · **Where:** [`src/hscaffold/modules/setup/interviews/keys/interview_key_carrier.py:163`](../../../src/hscaffold/modules/setup/interviews/keys/interview_key_carrier.py#L163) · **Source:** [`PLAN.md`](PLAN.md), accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ List, do not settle | The conservative option when the specifications do not say (TKT-8); `carry` writes only missing keys unless the caller names keys to overwrite ([`interview_key_carrier.py:181`](../../../src/hscaffold/modules/setup/interviews/keys/interview_key_carrier.py#L181)) | The review refuses to confirm until the person acts |
| Ask which value stands | UC-F11-04 and UC-F11-05 mention a choice | Interactive choice left out of the plan; more terminal code |

**Trade-off:** one more manual step for the person, in exchange for no silent overwrite of `harness.yaml`.

**Revisit when:** a ticket adds the interactive choice.

## <a id="d2"></a>📜 D2: Where the keys are written

**Chosen:** `HarnessConfigFile.write_keys` · **Where:** [`src/hscaffold/config/harness_config_file.py:394`](../../../src/hscaffold/config/harness_config_file.py#L394) · **Source:** [`PLAN.md`](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ A method of `HarnessConfigFile` | One class reads and writes `harness.yaml` ([`AGENT.md`](../../../AGENT.md)); credentials refused first, sections validated, atomic replace ([`harness_config_file.py:251`](../../../src/hscaffold/config/harness_config_file.py#L251)), no value logged | The class grows |
| Write from the interview module | Fewer changes in `config/` | Breaks the one-class-per-entity rule and duplicates validation |

**Trade-off:** a larger config class for one place that validates and writes.

**Revisit when:** another module writes `harness.yaml` keys and needs a different policy.

## <a id="d3"></a>📜 D3: Exit codes of the modes

**Chosen:** 2 for two modes at once, and for `--report` 0 when confirmed or confirmable, 1 otherwise · **Where:** [`src/hscaffold/modules/setup/interviews/reports/interview_report.py:112`](../../../src/hscaffold/modules/setup/interviews/reports/interview_report.py#L112) and [`interview.py:243`](../../../src/hscaffold/modules/setup/interviews/interview.py#L243) · **Source:** [`PLAN.md`](PLAN.md), accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ 0 or 1 by confirmability | Criterion 1 needs non-zero for a topic with no state; the specifications fix no code for "not confirmed" | A record ready but unconfirmed exits 0, told apart only by its line |
| Non-zero for an unconfirmed record | Stricter | Not stated by the specifications; would break a script run before confirming |

**Trade-off:** a script reads the "not confirmed" line to tell the two successes apart.

**Revisit when:** the specifications fix an exit code for an unconfirmed record.

## <a id="d4"></a>📜 D4: Folder check after an interview

**Chosen:** ignore `docs/` when it holds exactly `INTERVIEW.md` · **Where:** [`src/hscaffold/modules/setup/folders/folder_check.py:42`](../../../src/hscaffold/modules/setup/folders/folder_check.py#L42) · **Source:** review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow exception | Lets criterion 5 work (BR-F11-07 with BR-F1-04); another file in `docs/` still counts as a project | A stray temp file or `.DS_Store` in `docs/` refuses the folder |
| Keep refusing `docs/` | BR-F1-04 as written | `hscaffold init` could never follow an interview, so criterion 5 fails |
| Ignore any content of `docs/` | Robust to strays | Hides real documentation of an existing project; not stated anywhere |

**Trade-off:** the narrowest rule that works, with a known gap (follow-up).

**Revisit when:** the follow-up on strays is taken.

## <a id="d5"></a>📜 D5: Resume never rewrites the record

**Chosen:** `resume` reads and prints only · **Where:** [`src/hscaffold/modules/setup/interviews/resumes/interview_resume.py:178`](../../../src/hscaffold/modules/setup/interviews/resumes/interview_resume.py#L178) · **Source:** [`PLAN.md`](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Read only | Earlier answers stay byte for byte (criterion 3); no write to lose | The resume date and "Paused on" line (Proposed in UC-F11-04) are not written |
| Write them in the header | Follows the proposed use case | Changes the file on each resume; `retired` topics need a state `TopicState` lacks |

**Trade-off:** less history in the header for a stable record.

**Revisit when:** UC-F11-04 stops being Proposed.

## <a id="d6"></a>📜 D6: Logging in `_left_by_interview`

**Chosen:** one DEBUG log before the directory listing · **Where:** [`src/hscaffold/modules/setup/folders/folder_check.py:49`](../../../src/hscaffold/modules/setup/folders/folder_check.py#L49) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One log on the decision path | Satisfies `silent-function` with little noise | The early return is silent |
| Log in the early return too | Every branch traced | Logs on each entry of the folder |
| Exempt the function | No log | The exempt kinds do not cover it ([`AGENT.md`](../../../AGENT.md)) |

**Trade-off:** one line per `docs/` entry only.

**Revisit when:** the check is debugged and needs the other branch traced.

## <a id="d7"></a>📜 D7: Unknown topic id

**Chosen:** the three nearest topics by difflib, cutoff 0.4, ids before titles · **Where:** [`src/hscaffold/modules/setup/interviews/revisits/interview_revisit.py:101`](../../../src/hscaffold/modules/setup/interviews/revisits/interview_revisit.py#L101) · **Source:** [`PLAN.md`](PLAN.md), UC-F11-06 error flow 1

| Option | For | Against |
| --- | --- | --- |
| ✅ difflib suggestions | The use case asks for nearest topics; standard library | The cutoff is a judgement; open point whether 0.4 suits the real catalogue |
| Plain error | Simple | Does not say what to do (REQ-T09-06) |

**Trade-off:** a heuristic for a clearer message.

**Revisit when:** the T2.10 catalogue shows suggestions that mislead.

## 🧐 Assumptions behind the choices

- Differences between `harness.yaml` and the record are listed, not settled: supports [D1](#d1).
- Keys are carried only for the sections the wizard reads: supports [D1](#d1) and [D2](#d2).
- Exit code 2 for two modes, 0 or 1 for `--report`: supports [D3](#d3).
- A `docs/` folder holding only `INTERVIEW.md` does not count as a project: supports [D4](#d4).
- Nearest topics use difflib with cutoff 0.4: supports [D7](#d7).
