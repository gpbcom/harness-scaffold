# 🎫 T1.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A fake adapter passes the contract, an undeclared scope is refused by name, a lack is reported, and a missing executable gives an answer ([TICKET.md](TICKET.md)).
- Models are Pydantic, in `models/`, which imports only `models` and `exceptions`, never logs and has no `@classmethod` (D37, [AGENT.md](../../../AGENT.md)).
- A pack or adapter never imports another pack or adapter (`pack-adapter-imports` of [AGENT.md](../../../AGENT.md)).
- What belongs to one repository never goes to the global scope (BR-F3-05).
- The suite runs on the three systems of the [Platforms](../../specs/05-non-functional/platforms.md#measure) budget.
- Nothing is invented (TKT-8): a question the specifications leave open gets the most conservative option.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the shared rules live | Concrete public methods in one ABC, abstract private hooks | Each adapter implements the full interface | Adapters cannot override the checks |
| [📜 D2](#d2) | Where the interface and its errors sit | ABC directly in `adapters/ai/`, errors in `models/ai_adapters/exceptions/` | A sub-folder `adapters/ai/exceptions/` | Errors are away from the adapter |
| [📜 D3](#d3) | Where the fake sits | `tests/contracts/ai_adapters/fakes/` | `src/hscaffold/adapters/ai/` | Not importable by the product |
| [📜 D4](#d4) | Global scope and repository-only kinds | Refused in `ScopeSpec` and again in `files()` | One of the two only | Two checks to keep aligned |
| [📜 D5](#d5) | Which kinds are repository-only | rule, hook, ci, skeleton | A wider or narrower list | May need widening |
| [📜 D6](#d6) | `adapter_id` on errors and the catalogue test | Required, `_build` inspects the signature | Special-case by `issubclass`, or change the signature | One `type: ignore[call-arg]` |
| [📜 D7](#d7) | Size of the data models | ScopeSpec and AgentRequest subsets | The full E-F3-03 and I-T06-01 shapes | T6 and T7 add fields |
| [📜 D8](#d8) | Stand-in and "unavailable" | `sys.executable`, `installed=False` | A real tool or a script | Version not exercised |
| [📜 D9](#d9) | `read_output` in the contract | Left out for now | Check it now | Gap until T1.06 |

## <a id="d1"></a>📜 D1: Where the shared rules live

**Chosen:** public methods concrete in the base class, tool parts as private abstract hooks · **Where:** [`ai_tool_adapter.py:32`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L32), [`ai_tool_adapter.py:185`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L185) · **Source:** read from the diff, PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ One ABC with the checks | The scope gate, kind gate, separator change and gap report are written once ([`ai_tool_adapter.py:160`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L160), [`:211`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L211), [`:260`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L260)); AGENT.md asks for similar logic in one base class | An adapter cannot change a check |
| Each adapter writes it all | More freedom per tool | Four adapters (T1.06 to T1.09) would repeat the checks, and the contract would have to catch each drift |

**Trade-off:** less freedom for each adapter, in return for one place for the rules. The reason for rejecting the second option is not recorded by a worker: this is read from the diff.

**Revisit when:** a tool needs a different scope rule than the base gives.

## <a id="d2"></a>📜 D2: Where the interface and its errors sit

**Chosen:** one ABC directly in `adapters/ai/`, the SEAdapter family in [`adapter_errors.py:11`](../../../src/hscaffold/models/ai_adapters/exceptions/adapter_errors.py#L11) · **Source:** PLAN.md, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Flat file, errors in models | The `pack-adapter-imports` scanner treats each sub-folder of `adapters/ai/` as an adapter, so the flat file satisfies it; `models/` may be imported by every layer | Errors sit apart from the interface |
| `adapters/ai/exceptions/` | Closer to the interface | The scanner would see an adapter that the others may not import |

**Trade-off:** the errors are found under models, not beside the interface.

**Revisit when:** the scanner learns to exempt shared sub-folders.

## <a id="d3"></a>📜 D3: Where the fake sits

**Chosen:** [`fake_ai_tool_adapter.py:24`](../../../tests/contracts/ai_adapters/fakes/fake_ai_tool_adapter.py#L24) in `tests/` · **Source:** PLAN.md, accepted

| Option | For | Against |
| --- | --- | --- |
| ✅ In `tests/` | A fake in `src/` would end up in the frozen binary as a tool of the product | It is not reusable outside the tests |
| In `src/hscaffold/adapters/ai/` | Reusable by later code | Ships in the binary |

**Trade-off:** none for the product; later tests import it by its full path.

**Revisit when:** a command of the product needs a dry-run adapter.

## <a id="d4"></a>📜 D4: Global scope and repository-only kinds

**Chosen:** refused in [`scope_spec.py:116`](../../../src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py#L116) and in [`files()`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L211) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Both places | The model refuses a wrong declaration, `files()` refuses a wrong `FileSpec` (BR-F3-05); each has its own test | Two checks, kept in line by hand |
| Model only | One check | A `FileSpec` marked repository-only would pass at the global scope |

**Trade-off:** a duplicated rule, accepted to cover declaration and output.

**Revisit when:** the set of repository-only kinds changes.

## <a id="d5"></a>📜 D5: Which kinds are repository-only

**Chosen:** rule, hook, ci, skeleton, at [`scope_spec.py:33`](../../../src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py#L33) · **Source:** PLAN.md, accepted as the conservative reading (TKT-8)

| Option | For | Against |
| --- | --- | --- |
| ✅ The BR-F3-05 examples | Taken from the rule's own examples; hooks stay in the project until Q10 is decided | May miss a kind |
| A different list | Not named by any worker | No source in the specifications |

**Trade-off:** conservative, so more stays at the project scope.

**Revisit when:** Q10 is decided or a tool needs a hook at the global scope.

## <a id="d6"></a>📜 D6: `adapter_id` on errors and the catalogue test

**Chosen:** `adapter_id` required on SEAdapterError; `_build` inspects the signature · **Where:** [`test_exception_catalog.py:41-45`](../../../tests/exceptions/test_exception_catalog.py#L41-L45) · **Source:** K03, approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Inspect the signature for `adapter_id` | Generic for later families with extra leading arguments; I-T05-01 requires the id on every error | One `type: ignore[call-arg]` |
| `issubclass` of SEAdapterError | Explicit | One special case per future family |
| Change SEAdapterError's signature | No test change | Drops the id the interface requires; not K03's file |

**Trade-off:** a typing ignore for a generic test.

**Revisit when:** a second family takes extra arguments, which may call for a shared convention.

## <a id="d7"></a>📜 D7: Size of the data models

**Chosen:** ScopeSpec with name, root, kinds; AgentRequest and AgentOutput as subsets · **Source:** PLAN.md, accepted

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsets | I-T05-01 lists only those fields for ScopeSpec; T6's Versioning section allows added fields with defaults | T6 and T7 must extend them |
| The full shapes | Fewer later changes | Builds fields of T6 and T7 now, which the ticket does not ask |

**Trade-off:** later tickets extend the models.

**Revisit when:** T6 or T7 starts.

## <a id="d8"></a>📜 D8: Stand-in executable and "not installed"

**Chosen:** `sys.executable`, and `ToolAvailability(installed=False)` at [`ai_tool_adapter.py:275`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L275) · **Source:** PLAN.md, accepted

| Option | For | Against |
| --- | --- | --- |
| ✅ `sys.executable` | Exists on Windows, macOS and Linux, so the suite runs unchanged on the Platforms budget | Does not exercise a real tool's version output |
| Raising on a missing executable | Louder | The criterion asks for an answer, with no crash |

**Trade-off:** version reading is left to each adapter's own tests.

**Revisit when:** a real adapter needs its stand-in.

## <a id="d9"></a>📜 D9: `read_output` in the contract

**Chosen:** left out of the cross-adapter contract · **Source:** PLAN.md, accepted

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave it | Each tool's output format differs; no criterion asks for it | The gap is not tested yet |
| Check it now | Complete contract | Needs a stand-in output per adapter, which none has yet |

**Trade-off:** recorded as a follow-up.

**Revisit when:** the first real adapter of T1.06 to T1.09 lands.

## 🧐 Assumptions behind the choices

- The repository-only kinds are rule, hook, ci and skeleton: supports [D4](#d4) and [D5](#d5).
- The fake is in `tests/` and the ABC sits flat in `adapters/ai/`: supports [D2](#d2) and [D3](#d3).
- `adapter_id` stays required on errors, approved by the person: supports [D6](#d6).
- ScopeSpec and the agent-run models are subsets: supports [D7](#d7).
- `sys.executable` is the stand-in: supports [D8](#d8).
- `read_output` is not in the contract yet: supports [D9](#d9).
