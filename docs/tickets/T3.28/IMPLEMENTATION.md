# 🎫 T3.28: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The pack implements I-T02-01 and its contract suite (criteria 1, 5 and 6 of [TICKET.md](TICKET.md)).
- A project that sets none of the new keys behaves as today, and Python and TypeScript are unchanged (criteria 7 and 8, D47).
- A lack is reported and the run goes on (criterion 2); `adopt` proposes and writes nothing before confirmation (criterion 3).
- Every folder keeps to the layout rules of [`AGENT.md`](../../../AGENT.md) (one class per file, five files per folder, layers) and every README follows TKT-29.
- Nothing is invented (TKT-8): only what the specifications and the code state is written.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the pack's new behaviour sits | Optional operations with defaults on the base pack | Required operations | Not in `OPERATIONS`, so the contract suite does not demand them |
| [📜 D2](#d2) | Where lacks are collected and logged | `PackSet.lacks` over `packs()` | Build packs apart, or log in `SetupGeneration` | Packs rebuilt on each call |
| [📜 D3](#d3) | How lacks reach the done screen | Rows in the skipped list of `finish()` | Change `show_done`'s signature | Reuses the skipped wording |
| [📜 D4](#d4) | How the doctor reports packs | Private `_pack_checks`, once after the scope loop | Inline `try`, or catch in `PackSet.lacks` | Reported once, only with the project scope installed |
| [📜 D5](#d5) | Order of packs in the language step | Reorder in `_ask`, command-taking packs last | Sort only the names, or sort in `packs()` | Registry order kept in `packs()` |
| [📜 D6](#d6) | Typing the commands of the tests | `JsonValue` for the entry, built in a helper | `cast`, `type: ignore`, a wider helper | Needs a helper |
| [📜 D7](#d7) | The generic pack's skeleton test | Skip paths holding `builtin-generics` | Match the whole word only | A skeleton file under that path is not checked |
| [📜 D8](#d8) | Documentation scope | Edit existing READMEs by line, correct the generic one | Rewrite them in full | Setup README stays partly out of date |

## <a id="d1"></a>📜 D1: Where the pack's new behaviour sits

**Chosen:** the flag [`TAKES_COMMANDS`](../../../src/hscaffold/extension/pack/pack.py#L63) and three non-abstract operations with defaults ([`pack.py:104-142`](../../../src/hscaffold/extension/pack/pack.py#L104-L142)) · **Source:** read from the diff, with the I-T02-01 versioning paragraph named in the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional operations with defaults | A pack written before them still passes the registry check; Python and TypeScript are unchanged (criterion 7) | The contract suite does not require them |
| Required operations | One rule for every pack | Breaks existing packs and third-party packs |

**Trade-off:** the spec does not list the operations yet (a follow-up).

**Revisit when:** I-T02-01 records them, or a second pack needs them.

## <a id="d2"></a>📜 D2: Where lacks are collected and logged

**Chosen:** `PackSet.lacks` logs each message at WARNING and reuses `packs(config)` ([`set.py:84`](../../../src/hscaffold/module/setup/generation/pack/set.py#L84)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ In `PackSet` | One place builds and configures packs, so configured entries are seen | Packs are rebuilt on each call, which is cheap |
| Build packs separately | None given | Duplicates the building |
| Log in `SetupGeneration` | None given | The doctor would not log them |

**Trade-off:** a rebuild per call.

**Revisit when:** building a pack becomes costly.

## <a id="d3"></a>📜 D3: How lacks reach the done screen

**Chosen:** add `"<pack> <command>"` with `no command is declared, <replacement>` to the skipped list ([`generation.py:251`](../../../src/hscaffold/module/setup/generation/generation.py#L251)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Skipped rows | `finish()` keeps its signature; the exit code is unchanged | The lack shares the skipped wording |
| Change `show_done`'s signature | A dedicated section | Touches a signature other code calls |

**Trade-off:** one list for two kinds of skip.

**Revisit when:** the done screen needs a separate section.

## <a id="d4"></a>📜 D4: How the doctor reports packs

**Chosen:** a private helper `_pack_checks` ([`doctor.py:316`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L316)), called once after the per-scope loop and gated on the project scope ([`doctor.py:521`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L521)) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper, once | `diagnose()` stays flat; the doctor never raises; `PackSet` has no report concern; packs listed once, report unchanged when nothing is lacking | Silent when the project scope is not installed |
| Inline `try` in `diagnose()` | Fewer methods | Makes `diagnose()` longer |
| Catch in `PackSet.lacks` | None given | Mixes report concerns into `PackSet` |
| Inside the per-scope loop | None given | Lists packs per scope |

**Trade-off:** a pack that refuses its entry is a FAIL with its fix, other load errors return no check.

**Revisit when:** packs become per-scope.

## <a id="d5"></a>📜 D5: Order of packs in the language step

**Chosen:** reorder in `_ask`, so the printed list and the choices both put `TAKES_COMMANDS` packs last ([`language.py:137`](../../../src/hscaffold/module/setup/wizard/step/language/language.py#L137)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Reorder in `_ask` | `packs()` keeps the registry order; list and choices agree; the default is still the first pack listed | Order logic lives in the step |
| Sort only the names | Smaller | The printed list would differ from the choices |
| Sort in `packs()` | One place | Changes the required registry order |

**Trade-off:** the step owns the ordering.

**Revisit when:** another step needs the same order.

## <a id="d6"></a>📜 D6: Typing the commands of the tests

**Chosen:** the entry typed `JsonValue`, built in `_declared_entry` ([`test_commands.py`](../../../tests/extension/pack/generic/test_commands.py)); the model's None case built with `model_validate` ([`test_config.py:39`](../../../tests/model/core/config/language/command/test_config.py#L39)) · **Source:** K04, K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `JsonValue` and a helper | `Dict` is invariant, so `Dict[str, JsonValue]` rejected nested literals; no cast or ignore; raw input is what the before-validator expects | A helper to read |
| `cast()` | Short | Hides the type |
| `type: ignore` | Short | Suppression |
| Widen `_config`'s parameter | None given | Changes a shared helper |

K04 reported three variants on the way (`Dict[str, JsonValue]` first); the last one stands.

**Trade-off:** a helper in the tests.

**Revisit when:** the helper signature of `_config` changes.

## <a id="d7"></a>📜 D7: The generic pack's skeleton test

**Chosen:** skip skeleton files whose target path or template contains `builtin-generics` before looking for `generic` ([`test_unchanged.py:62`](../../../tests/extension/pack/generic/test_unchanged.py#L62)) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip `builtin-generics` | `generic.py.txt` of the Python pack's fixture path would match the word `generic` | A file under that path is never checked for the generic pack |
| Match the whole word only | Simpler | Still matches `generic.py.txt` |
| Change the templates | None | The brief forbids it |

**Trade-off:** narrow, and it is the Python pack's own scanner.

**Revisit when:** the fixtures are renamed.

## <a id="d8"></a>📜 D8: Documentation scope

**Chosen:** line edits in existing READMEs and a correction of the generic README ([`generic/README.md`](../../../src/hscaffold/extension/pack/generic/README.md)), the pack and model READMEs in the shape of their entries, the lifecycle README with one paragraph in "The doctor", the setup README with lines in four places ([`README.md:316`](../../../src/hscaffold/module/setup/README.md#L316)) · **Source:** K16, K18, K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Targeted edits | Smallest diff; does not collide with the other ticket editing the setup README; less to verify (TKT-8) | The setup README stays partly out of date (a follow-up) |
| Rewrite in full | Current everywhere | More claims to check, more collisions |
| A new section or heading for the lacks | Easier to find | Structure the brief did not ask for |

The generic README mirrors the TypeScript README's order with fewer sections, as the pack has no rules, toolchains or skeleton, and the lacks are described as logged warnings. The proposal order follows `CommandProposer.propose` ([`proposal.py:44-59`](../../../src/hscaffold/extension/pack/generic/proposal/proposal.py#L44-L59)).

**Trade-off:** the review found the lack wording and a repeated list left in the generic README (follow-ups).

**Revisit when:** the setup README gets its full pass.

## 🧐 Assumptions behind the choices

- The three READMEs above the ticket's folders go to K16, the doc-writer: supports [D8](#d8).
