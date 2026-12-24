# 🎫 T7.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The agent run has only read, search and list tools, a write attempt fails the run and the folder is checked by hash ([BR-F2-06](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md), criteria 2 and 3 of [TICKET.md](TICKET.md)).
- An inferred convention is `proposed` until confirmed ([BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)), and the same rule from several sources is one rule ([BR-F2-05](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
- No code of the module names an AI coding tool ([REQ-T06-02](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), [AI coding tool interface](../../technical/interfaces/ai-tool.md)).
- No public method of `src/hscaffold/` or `packaging/` returns a dictionary (the person's requests of 2026-12-21, 2026-12-22 and 2026-12-23, in [TICKET.md](TICKET.md)).
- Pydantic models in `model/`, no `@classmethod`, at most five Python files per folder, layers one way, no exemption from a scanner ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | What a public method returns | Pydantic models or lists of them, everywhere, with a scanner | Private methods or exemptions | A very large diff, and a model for each shape |
| [📜 D2](#d2) | The three generic transports | Generic over the answer model, one model per GraphQL document or REST resource kind | Exemption for the transports | More files and stricter failures: these clients returned an empty value or None before |
| [📜 D3](#d3) | How strict the answer models are | GraphQL models forbid unknown keys; the transport drops unknown keys of REST answers | One setting for both | The strictness depends on the protocol |
| [📜 D4](#d4) | How the read-only guarantee is enforced | Read tools only, checked before the run, and a folder digest compared after it; changes are reported, never reverted | Tool limit alone | The cost of two full digests, never measured |
| [📜 D5](#d5) | What the digest covers | Every file under the root, git's own folder included, symlinks not followed | Skip `.git/index` | A possible false failure, for no blind spot |
| [📜 D6](#d6) | How secret files are kept from the agent | The prompt forbids reading them, and evidence citing one is refused by name and by symlink target | Deny list in the tool limits | The exclusion is advisory for the agent |
| [📜 D7](#d7) | Where the inference settings live | An `InferenceConfig` field on `AdoptState`, with defaults, and no command-line flag | Keys in the configuration file | The settings cannot be changed today; timeout 1800 s is a chosen default, as REQ-T06-02 gives no value |
| [📜 D8](#d8) | Which tool runs the inference by default | The first tool the scan found whose adapter is registered, installed and headless | Any installed tool | Fewer runs, for a predictable choice |
| [📜 D9](#d9) | Who decides the status of an inferred rule | The engine sets `proposed`; a claimed status is accepted by the model and ignored | Refuse the key | One unused field |
| [📜 D10](#d10) | What a failing piece of evidence costs | The whole convention is dropped | Drop the evidence only | Some true conventions may be lost |
| [📜 D11](#d11) | When a convention restates an extracted rule | Statements equal once casefolded, whitespace collapsed and final full stop removed | Looser matching | Some duplicates until the review step |
| [📜 D12](#d12) | How the packaging scripts get their models | Models in `hscaffold.model.core.packaging`, and the workflows run the scripts with the project | Exempt `packaging/` | The release path now depends on the project installing |
| [📜 D13](#d13) | Open JSON documents: settings file and JSON Schema | `SettingsFile` keeps only file-level public methods; `FleetContract.schema` returns JSON text | Wrapper models | Two smaller public interfaces |
| [📜 D14](#d14) | How a test constructs a model by field name (K66) | Pass a typed model built with `model_validate` from the wire mapping | Raw mapping with an ignore | The mapping branch is exercised only through `model_validate(VALID)` |
| [📜 D15](#d15) | Testing that a frozen answer refuses assignment (K60) | Direct assignment with `# type: ignore[attr-defined]` | Assert the configuration only | One unchecked line |
| [📜 D16](#d16) | Proving an accepted request (K02) | Call `check` and let an exception fail the test | Return a value | A test whose assertion is implicit |
| [📜 D17](#d17) | The verdict fixture after `example()` returns a model (K48) | Use `FleetContract(ContractName.VERDICT).example()` directly, keeping the `isinstance` narrowing | Dump and load again | Less incidental coverage of `load()` |

## <a id="d1"></a>📜 D1: What a public method returns

**Chosen:** Pydantic models or lists of them, everywhere, with a scanner · **Where:** [`tests/convention/scanner/annotation/raw_dict.py:10-57`](../../../tests/convention/scanner/annotation/raw_dict.py#L10-L57) · **Source:** plan and [TICKET.md](TICKET.md) (the person, 2026-12-21 to 23)

| Option | For | Against |
| --- | --- | --- |
| ✅ Models everywhere, enforced by `public-raw-dict` | The person asked for it project wide; typed fields for callers; the scanner covers new packages unchanged | 52, then 6, then 16 more public methods, their callers and tests change, with many new model files |
| Hide the dictionary behind a private method | Far smaller diff | [TICKET.md](TICKET.md) forbids it while another class still calls the method |

**Trade-off:** a very large diff, and a model for each shape.

**Revisit when:** the rule is extended to the bootstrap harness or `tests/`, which stay outside it today.

## <a id="d2"></a>📜 D2: The three generic transports

**Chosen:** Generic over the answer model, one model per GraphQL document or REST resource kind · **Where:** [`src/hscaffold/extension/adapter/pm/github/client/client.py:343`](../../../src/hscaffold/extension/adapter/pm/github/client/client.py#L343), [`src/hscaffold/extension/adapter/pm/linear/client/client.py:234`](../../../src/hscaffold/extension/adapter/pm/linear/client/client.py#L234), [`src/hscaffold/extension/adapter/pm/gitlab/client/client.py:346`](../../../src/hscaffold/extension/adapter/pm/gitlab/client/client.py#L346) · **Source:** plan, decided by the person on 2026-12-21

| Option | For | Against |
| --- | --- | --- |
| ✅ Generic over an `AnswerT` model | A wrong shape is refused where it arrives, with `SEProjectToolRefusedError`; callers read attributes | Many answer and node models; a changed GraphQL document needs its model changed |
| Exempt the transports and keep raw JSON | No new models | The person refused an exemption; every caller would keep reading keys by hand |

**Trade-off:** more files and stricter failures: these clients returned an empty value or None before.

**Revisit when:** a tool changes its answers often enough that strict models cost more than they catch.

## <a id="d3"></a>📜 D3: How strict the answer models are

**Chosen:** GraphQL models forbid unknown keys; the transport drops unknown keys of REST answers · **Where:** [`src/hscaffold/model/extension/adapter/pm/linear/model.py:22-29`](../../../src/hscaffold/model/extension/adapter/pm/linear/model.py#L22-L29), [`src/hscaffold/extension/adapter/pm/gitlab/client/client.py:221`](../../../src/hscaffold/extension/adapter/pm/gitlab/client/client.py#L221), [`src/hscaffold/extension/adapter/pm/github/client/client.py:295`](../../../src/hscaffold/extension/adapter/pm/github/client/client.py#L295) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Strict GraphQL, `extra="ignore"` at the REST transport | A GraphQL answer holds exactly what its document selects; REST answers hold many keys nobody reads; the models themselves keep `extra="forbid"` as [`AGENT.md`](../../../AGENT.md) asks | Two behaviours to know |
| `extra="ignore"` in the models | One behaviour | Breaks the [`AGENT.md`](../../../AGENT.md) rule `extra="forbid"`, and hides a document and model that drift apart |
| Strict everywhere | One behaviour | Every REST answer holds keys the adapter never reads and would be refused |

**Trade-off:** the strictness depends on the protocol.

**Revisit when:** a REST resource is read where an unknown key must be noticed.

## <a id="d4"></a>📜 D4: How the read-only guarantee is enforced

**Chosen:** Read tools only, checked before the run, and a folder digest compared after it; changes are reported, never reverted · **Where:** [`src/hscaffold/module/adoption/inference/request/request.py:40-83`](../../../src/hscaffold/module/adoption/inference/request/request.py#L40-L83), [`src/hscaffold/module/adoption/inference/inference/inference.py:78-97`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L78-L97) · **Source:** plan, from BR-F2-06 and UC-F2-05

| Option | For | Against |
| --- | --- | --- |
| ✅ Tool limit plus digest, no revert | Two independent checks; the person sees which files changed and keeps them | Hashes the whole project twice; detects a write but does not prevent it |
| Trust the tool limit alone | No hashing cost | BR-F2-06 asks for the folder to be checked unchanged |
| Revert the changed files | The folder is left as before | UC-F2-05 error flow 2 reverts nothing, and a revert could destroy the person's own edits made during the run |

**Trade-off:** the cost of two full digests, never measured.

**Revisit when:** the digest becomes slow on a large repository (not measured), or an adapter can sandbox the run.

## <a id="d5"></a>📜 D5: What the digest covers

**Chosen:** Every file under the root, git's own folder included, symlinks not followed · **Where:** [`src/hscaffold/module/adoption/inference/digest/digest.py:76-94`](../../../src/hscaffold/module/adoption/inference/digest/digest.py#L76-L94) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole folder | No write can hide in an ignored folder | `git status` can rewrite `.git/index` and stop a clean adoption (review follow-up) |
| Leave git bookkeeping files out | Avoids that false alarm | A write by the agent to those files would go unseen |

**Trade-off:** a possible false failure, for no blind spot.

**Revisit when:** a real tool run shows `.git/index` changing; the follow-up asks for the decision to be written down.

## <a id="d6"></a>📜 D6: How secret files are kept from the agent

**Chosen:** The prompt forbids reading them, and evidence citing one is refused by name and by symlink target · **Where:** [`src/hscaffold/module/adoption/inference/brief/brief.py:71`](../../../src/hscaffold/module/adoption/inference/brief/brief.py#L71), [`src/hscaffold/module/adoption/inference/evidence/evidence.py:56-58`](../../../src/hscaffold/module/adoption/inference/evidence/evidence.py#L56-L58), [`src/hscaffold/module/adoption/inference/secret/secret.py:18`](../../../src/hscaffold/module/adoption/inference/secret/secret.py#L18) · **Source:** plan and reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Prompt and evidence check | Needs no change to the adapter interface, which no task of this ticket owns | The read tool can still open `.env` |
| A deny list in the run | The tool itself enforces it | `AgentRequest` carries tools only, so the adapter interface would have to change |
| A YAML catalogue for the patterns | Data belongs in catalogues (AGENT.md) | [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) was held by open tickets, so the patterns are a `ClassVar` |

**Trade-off:** the exclusion is advisory for the agent.

**Revisit when:** the adapter interface can pass a deny list; move the patterns to `conf/` once free.

## <a id="d7"></a>📜 D7: Where the inference settings live

**Chosen:** An `InferenceConfig` field on `AdoptState`, with defaults, and no command-line flag · **Where:** [`src/hscaffold/model/module/adoption/state/state.py:55-57`](../../../src/hscaffold/model/module/adoption/state/state.py#L55-L57), [`src/hscaffold/model/module/adoption/inference/config/config.py:46-48`](../../../src/hscaffold/model/module/adoption/inference/config/config.py#L46-L48) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Field on the state | `adopt` refuses a project that already has a harness configuration, so no project file exists to read; the keys are only Proposed | Nothing sets them yet, while the messages name the `ai-tool` setting |
| Keys in [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | A person could set them | Held by T3.33 and T5.11 when the plan was written |
| A command-line flag | Settable per run | The specifications state no flag |

**Trade-off:** the settings cannot be changed today; timeout 1800 s is a chosen default, as REQ-T06-02 gives no value.

**Revisit when:** the Proposed keys are settled.

## <a id="d8"></a>📜 D8: Which tool runs the inference by default

**Chosen:** The first tool the scan found whose adapter is registered, installed and headless · **Where:** [`src/hscaffold/module/adoption/inference/tool/tool.py:61-77`](../../../src/hscaffold/module/adoption/inference/tool/tool.py#L61-L77) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Tools of the project only | Never starts a tool the project does not use | A project with no detected tool gets no inference |
| Any registered tool installed on the machine | Inference runs more often | Would start a tool the project does not use |

**Trade-off:** fewer runs, for a predictable choice.

**Revisit when:** a harness configuration with `ai-tools` exists at adoption time.

## <a id="d9"></a>📜 D9: Who decides the status of an inferred rule

**Chosen:** The engine sets `proposed`; a claimed status is accepted by the model and ignored · **Where:** [`src/hscaffold/model/module/adoption/inference/convention/convention.py:44`](../../../src/hscaffold/model/module/adoption/inference/convention/convention.py#L44), [`src/hscaffold/module/adoption/inference/rule/rule.py:107`](../../../src/hscaffold/module/adoption/inference/rule/rule.py#L107) · **Source:** plan and BR-F2-03

| Option | For | Against |
| --- | --- | --- |
| ✅ Accept and ignore | A convention with a claimed status is kept, as `proposed` | A field that is read and never used |
| Refuse the extra key | The model is smaller | `extra="forbid"` would drop an otherwise valid convention |

**Trade-off:** one unused field.

**Revisit when:** the answer shape is enforced by the tool itself.

## <a id="d10"></a>📜 D10: What a failing piece of evidence costs

**Chosen:** The whole convention is dropped · **Where:** [`src/hscaffold/module/adoption/inference/evidence/evidence.py:85-90`](../../../src/hscaffold/module/adoption/inference/evidence/evidence.py#L85-L90) · **Source:** plan (conservative, TKT-8)

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop the convention | Never keeps a rule whose support was partly invented (criterion 4) | One wrong line loses a rule with other good evidence |
| Drop only the bad evidence | Keeps more rules | Keeps a claim the agent supported with something false |

**Trade-off:** some true conventions may be lost.

**Revisit when:** review by the person (T7.06) makes a partly supported rule safe to show.

## <a id="d11"></a>📜 D11: When a convention restates an extracted rule

**Chosen:** Statements equal once casefolded, whitespace collapsed and final full stop removed · **Where:** [`src/hscaffold/module/adoption/inference/rule/rule.py:44-57`](../../../src/hscaffold/module/adoption/inference/rule/rule.py#L44-L57) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact normalised equality | Deterministic and testable; never merges two different rules | Misses a restatement in other words |
| Looser matching of meaning | Fewer duplicates | Left to T7.06, which merges rules found by several sources |

**Trade-off:** some duplicates until the review step.

**Revisit when:** T7.06 merges rules.

## <a id="d12"></a>📜 D12: How the packaging scripts get their models

**Chosen:** Models in `hscaffold.model.core.packaging`, and the workflows run the scripts with the project · **Where:** [`packaging/release/summary.py:13-14`](../../../packaging/release/summary.py#L13-L14), [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) · **Source:** plan, the person on 2026-12-23

| Option | For | Against |
| --- | --- | --- |
| ✅ Import from `hscaffold` | One model library, as the freeze scripts already import `hscaffold`; the person chose Pydantic in `packaging/` | Workflows must sync the project (no more `--no-project`), slower and only proved on a real release |
| Keep `packaging/` outside the rule | No workflow change | The person asked for it to be covered |

**Trade-off:** the release path now depends on the project installing.

**Revisit when:** the first real release, which the review asks to check.

## <a id="d13"></a>📜 D13: Open JSON documents: settings file and JSON Schema

**Chosen:** `SettingsFile` keeps only file-level public methods; `FleetContract.schema` returns JSON text · **Where:** [`src/hscaffold/engine/managed/file/settings/settings.py:200-214`](../../../src/hscaffold/engine/managed/file/settings/settings.py#L200-L214), [`src/hscaffold/module/qa/contract/contract.py:159`](../../../src/hscaffold/module/qa/contract/contract.py#L159) · **Source:** plan and reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Private methods and text | No model that only wraps a dictionary | Callers of the schema must parse it; only tests call it |
| Wrapper models | Keeps the public methods | [TICKET.md](TICKET.md) says no model only wraps a dictionary |

**Trade-off:** two smaller public interfaces.

**Revisit when:** a caller outside the class needs the parsed document.

## <a id="d14"></a>📜 D14: How a test constructs a model by field name (K66)

**Chosen:** Pass a typed model built with `model_validate` from the wire mapping · **Where:** [`tests/model/extension/adapter/pm/linear/answer/project/test_project.py:37`](../../../tests/model/extension/adapter/pm/linear/answer/project/test_project.py#L37), [`tests/model/extension/adapter/pm/linear/answer/project/create/test_create.py:30`](../../../tests/model/extension/adapter/pm/linear/answer/project/create/test_create.py#L30), [`tests/model/extension/adapter/pm/linear/answer/project/update/test_update.py:30`](../../../tests/model/extension/adapter/pm/linear/answer/project/update/test_update.py#L30) · **Source:** K66

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed model from `model_validate` | No ignore comment, construction by field name stays type-checked, as the sibling `issue/create` test does | The constructor no longer gets a raw mapping |
| Raw mapping with `type: ignore[arg-type]` | Exercises the constructor with a mapping | Silences the check |
| `model_validate` of the whole answer with the snake_case key, as the viewer test does | One call | The worker did not choose it; no further reason recorded (open point) |

**Trade-off:** the mapping branch is exercised only through `model_validate(VALID)`.

**Revisit when:** the constructor gains its own mapping logic.

## <a id="d15"></a>📜 D15: Testing that a frozen answer refuses assignment (K60)

**Chosen:** Direct assignment with `# type: ignore[attr-defined]` · **Where:** [`tests/model/extension/adapter/pm/linear/answer/test_answer.py:34`](../../../tests/model/extension/adapter/pm/linear/answer/test_answer.py#L34) · **Source:** K60

| Option | For | Against |
| --- | --- | --- |
| ✅ Targeted ignore | Still checks the refusal at run time on a model with no field, as other model tests do | mypy does not check that line |
| `setattr` with a constant name | No ignore | ruff B010 flags it |
| Assert only `model_config["frozen"]` | No assignment | Does not test the refusal |

**Trade-off:** one unchecked line.

**Revisit when:** the model gains a field that can be assigned in the test.

## <a id="d16"></a>📜 D16: Proving an accepted request (K02)

**Chosen:** Call `check` and let an exception fail the test · **Where:** [`tests/module/adoption/inference/request/test_request.py:43`](../../../tests/module/adoption/inference/request/test_request.py#L43) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Call with no assert | mypy passes with no suppression; the `-> None` signature stays | No explicit assert |
| `assert ... is None` with `type: ignore[func-returns-value]` | Explicit assert | Adds a suppression |
| Return a value from `check` | Assertable | Changes the pinned interface |

**Trade-off:** a test whose assertion is implicit.

**Revisit when:** `check` returns something for a real caller.

## <a id="d17"></a>📜 D17: The verdict fixture after `example()` returns a model (K48)

**Chosen:** Use `FleetContract(ContractName.VERDICT).example()` directly, keeping the `isinstance` narrowing · **Where:** [`tests/module/qa/report/text/conftest.py:31`](../../../tests/module/qa/report/text/conftest.py#L31) · **Source:** K48

| Option | For | Against |
| --- | --- | --- |
| ✅ Use `example()` directly | No second validation, no production change, matches the run report tests' fixture | No longer exercises `load()`, covered in [`tests/module/qa/contract/`](../../../tests/module/qa/contract) |
| Dump and pass to `load()` again | Keeps `load()` in the path | Validates twice |
| Widen `load` to accept a model | One call for both inputs | A production change made for a test |

**Trade-off:** less incidental coverage of `load()`.

**Revisit when:** `load()` loses its own tests.

## 🧐 Assumptions behind the choices

- The keys `rules.adoption.inference.enabled` and `ai-tool` take their defaults: supports [D7](#d7) and [D8](#d8).
- Secret-file exclusion (Proposed in UC-F2-05 and BR-F2-06) is built as the most conservative option: supports [D6](#d6).
- `SettingsFile` and `FleetContract.schema` are open JSON documents: supports [D13](#d13).
- The transports take one answer model per document, with no exemption: supports [D2](#d2).
- One agent run for the whole project (one per top-level folder is Proposed and not built), so the digest covers the whole root: supports [D5](#d5).
