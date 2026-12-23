# 🎫 T2.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Nothing is written before the summary is confirmed, and the default answer is no (BR-F1-01, AC 1, 2 and 5 of [TICKET.md](TICKET.md)).
- `harness.yaml` loads and writes back unchanged, holds no credential, and leaves no partial file when the write fails (AC 3, 4 and 6).
- A `languages` entry is a bare id or `{id, toolchain}`, and an undeclared toolchain is refused with the pack's toolchains named (AC 7 and 8, D39).
- Models never log and import only `hscaffold.models` (AGENT.md, D37); a command class holds no logic; one class per file; `Any` and `object` never appear in an annotation (D577, [`AGENT.md`](../../../AGENT.md)).
- A `match`/`case` on enums is kept by review only ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Write `harness.yaml` | Temporary file then `os.replace` | `write_text` on the target | Mode, fsync and interrupt gaps remain (follow-up) |
| [📜 D2](#d2) | Clash on confirm | Return edit with the clash's first step, no question | Ask the step, limited to the clash | Nothing is asked, against S-F1-03 (follow-up) |
| [📜 D3](#d3) | Branching on the choice | `if` statements | `match`/`case` on `SummaryChoice` | Not the preferred style |
| [📜 D4](#d4) | Failure handling in `confirm` | Helpers `_check` and `_save` | Inline `try`/`except` | Two small helpers |
| [📜 D5](#d5) | Documenting the flow | Two flowcharts, summary marked not called | One flowchart continuing the wizard | Two diagrams to read |
| [📜 D6](#d6) | How the README presents the summary | Built but not called, T2.13 named | Describe as wired | README needs an update at T2.13 |
| [📜 D7](#d7) | Code graph | Keep the redrawn graph, cite its god nodes | Edit the report by hand | Prose may go stale |
| [📜 D8](#d8) | Flow diagram kind | Flowchart | Sequence diagram | Call order less visible |
| [📜 D9](#d9) | Test annotations for raw input | `JsonValue` | `Union[str, List[str]]`, a `TypedDict` | Extra annotations for invariance |
| [📜 D10](#d10) | Languages list in a test | Loop typed `List[JsonValue]` | `typing.cast` | A few more lines |
| [📜 D11](#d11) | Enum argument type in a test | `Type[Enum]` | Union of the three enums | Less exact |
| [📜 D12](#d12) | Message check in a test | Compare with whitespace removed | Wider console | Hides spacing differences |

## <a id="d1"></a>📜 D1: Write `harness.yaml`

**Chosen:** a temporary file beside the target, renamed with `os.replace` · **Where:** [`src/hscaffold/config/harness_config_file.py:134`](../../../src/hscaffold/config/harness_config_file.py#L134) · **Source:** read from the diff, from "written to a temporary name and renamed" in [TICKET.md](TICKET.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Temporary file and rename | The target is untouched when the write fails (AC 6) | `mkstemp` gives mode 0600, there is no `fsync`, and the file is removed only on `OSError` (review follow-up) |
| `path.write_text` as before | Simple, keeps the file's mode | A failure can leave a half-written file |

**Trade-off:** three gaps are listed as follow-ups rather than blocking, since the tests of AC 6 pass.

**Revisit when:** the follow-up on mode, `fsync` and `finally` is done, or `harness.yaml` is shared between users.

## <a id="d2"></a>📜 D2: What a clash does at the confirmation

**Chosen:** return `EDIT` with the first step of the first clash, without asking · **Where:** [`src/hscaffold/modules/setup/confirmations/confirmation.py:166`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L166) · **Source:** read from the diff, raised by the review

| Option | For | Against |
| --- | --- | --- |
| ✅ First step, no question | Short; the clash test is simple ([`tests/setup/confirmations/test_confirmation.py:190`](../../../tests/setup/confirmations/test_confirmation.py#L190)) | S-F1-03 asks only `e` and then which step; "nothing is decided for the person" |
| Ask `ask_step()` limited to the clash's steps | Matches S-F1-03 | More code and a changed test |

**Trade-off:** the person does not choose, accepted as non-blocking by the review.

**Revisit when:** T2.13 wires the loop, or the follow-up is taken.

## <a id="d3"></a>📜 D3: Branching on the choice

**Chosen:** `if` statements · **Where:** [`confirmation.py:156-175`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L156-L175) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `if` | Short, and mypy needs no exhaustiveness fallback | AGENT.md prefers `match`/`case` on enums |
| `match`/`case` | The stated style | The worker judged it unneeded |

**Trade-off:** style only, since the rule is kept by review. **Revisit when:** the follow-up is taken (it asks for `match`).

## <a id="d4"></a>📜 D4: Failure handling in `confirm`

**Chosen:** private helpers `_check` and `_save` hold the `try`/`except` and the `ERROR` log before the re-raise · **Where:** [`confirmation.py:73`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L73), [`:89`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L89) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers | `confirm` stays linear and short; the log-before-raise rule is met | Two small helpers |
| Inline `try`/`except` | Fewer methods | A longer `confirm` |

**Trade-off:** two methods for readability. **Revisit when:** the flow grows more failure paths.

## <a id="d5"></a>📜 D5: Two flowcharts in the setup README

**Chosen:** a second flowchart starting from `WizardAnswers` in memory · **Where:** [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) (How it works) · **Source:** K15, after the review's blocking finding

| Option | For | Against |
| --- | --- | --- |
| ✅ Two flowcharts | Each matches a real call path: `SetupWizard.init()` ends after the steps and nothing calls the summary | Longer to read |
| One continuous flowchart with summary nodes marked unwired | One picture | Mixes real and future flow |
| Drop the summary from the diagram | Short | Hides the delivered work |

**Trade-off:** length for accuracy. **Revisit when:** T2.13 wires the summary, and the two charts become one.

## <a id="d6"></a>📜 D6: Present the summary as built but not called

**Chosen:** state it is not called and name T2.13 · **Where:** [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) (status note, overview, usage) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Not yet called, T2.13 | True to the code; matches the roadmap row of T2.13 | Needs an edit when T2.13 lands |
| Describe as wired, as the stub did | No later edit | The review found it false |
| Leave the ticket unnamed or name T2.07 | None given | T2.07 is not what the roadmap names |

**Trade-off:** one README update later. **Revisit when:** T2.13 merges.

## <a id="d7"></a>📜 D7: Code graph

**Chosen:** keep the graph redrawn from the code and cite its god nodes in prose · **Where:** [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) (Code graph) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Cite the generated report | The report is generated, never hand-edited (TKT-29) | The prose can go stale on the next redraw |
| Edit the report by hand | Matches the prose | Overwritten on redraw |
| Omit the god nodes | Nothing to go stale | A thinner README |

**Trade-off:** possible staleness. **Revisit when:** the graph is next redrawn.

## <a id="d8"></a>📜 D8: Kind of diagram

**Chosen:** flowchart · **Where:** [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart | Shows the decision points (clash, y/n/e) that matter for BR-F1-01 | Call order is less visible |
| Sequence diagram across `SummaryConfirmation`, `SummaryScreen` and `HarnessConfigFile` | Shows the call order | Hides the branches |

**Trade-off:** branches over call order. **Revisit when:** the flow gains more collaborators.

## <a id="d9"></a>📜 D9: Annotating raw input in the screen tests

**Chosen:** `JsonValue` for `a_summary`, `a_group` and the local clash variables, `paths` as `List[JsonValue]` · **Where:** [`tests/setup/summaries/screens/test_summary_screen.py:9-45`](../../../tests/setup/summaries/screens/test_summary_screen.py#L9-L45) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `JsonValue` | It is the model's validator input, and already imported in `src` | `List` is invariant, so the locals needed it too |
| `Union[str, List[str]]` | More exact | More annotations |
| Sequence types | None given | Not chosen |
| A `TypedDict` | Typed keys | Adds a class (one class per file) |

**Trade-off:** looser types in tests. **Revisit when:** more tests share these builders.

## <a id="d10"></a>📜 D10: The languages list in the builder test

**Chosen:** a loop typed `List[JsonValue]`, strings kept and dicts copied · **Where:** [`tests/setup/summaries/test_summary_builder.py:33-36`](../../../tests/setup/summaries/test_summary_builder.py#L33-L36) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Loop | No cast, no change to the signature other tests use | A few more lines |
| `typing.cast` | Shorter | Hides the type |
| Narrow the type of `_config` | Exact | Changes the signature other tests use |

**Trade-off:** lines for type safety. **Revisit when:** `_config` is reworked.

## <a id="d11"></a>📜 D11: Enum argument type in the enum test

**Chosen:** `Type[Enum]` · **Where:** [`tests/models/setup/summaries/test_enums.py:33`](../../../tests/models/setup/summaries/test_enums.py#L33) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `Type[Enum]` | Lets mypy allow iteration, no ignore | Less exact than the three classes |
| `type` with a type-ignore | Short | An ignore |
| Union of the three enums | Exact | Longer |

**Trade-off:** precision for brevity. **Revisit when:** the enums diverge in what the test needs.

## <a id="d12"></a>📜 D12: Checking the written message

**Chosen:** compare the expected message and the output with all whitespace removed · **Where:** [`tests/setup/confirmations/test_confirmation.py:123`](../../../tests/setup/confirmations/test_confirmation.py#L123) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Strip whitespace | Ignores where the console wraps a long path | Also hides spacing differences in the message |
| Widen the test console | Exact text | Needs a change to the terminal fixture, which the worker did not own |
| Assert "Wrote" and the path separately | Exact pieces | Not chosen; no reason given |

**Trade-off:** a weaker spacing check. **Revisit when:** the terminal fixture gets a wide console.

## 🧐 Assumptions behind the choices

- T2.13 wires the summary and the confirmation into `hscaffold init` (roadmap row of T2.13): supports [D5](#d5) and [D6](#d6).
