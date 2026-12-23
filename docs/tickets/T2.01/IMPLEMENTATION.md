# 🎫 T2.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A language is added by a pack, never by a change of the engine (REQ-T02-01); a pack imports the engine's interfaces and no other pack (AGENT.md, "Layout rule").
- The interface has the operations of I-T02-01, and the registry of I-T01-03 checks a pack against a contract.
- AGENT.md: one class per file, one folder per entity, Pydantic models in `models/` (D37), no `@classmethod`, nothing at module level.
- A target path must stay inside the pack's folders, and the same input gives the same answer (acceptance criteria 6 and 7 of [TICKET.md](TICKET.md)).
- No language name in the engine outside packs, tests and docs (acceptance criterion 4).
- The P0 registry already exists in `src/hscaffold/registry/`.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the interface is expressed | Abstract class `LanguagePack` | Rely on the registry's operation check alone | A pack must subclass the engine's class |
| [📜 D2](#d2) | Where the contract of the kind lives | `LanguagePack.CONTRACT`, passed by the caller | Change the registry's defaults | Every caller passes the contract |
| [📜 D3](#d3) | How a toolchain command is returned | A list of arguments plus a working folder | One shell string | The engine must run commands itself |
| [📜 D4](#d4) | How paths are kept inside the pack's folders | One shared `RelativePath` checked by each path field | A check per model | One more class and folder |
| [📜 D5](#d5) | Scope of the operations | All twelve of the page | The five of the roadmap row | Seven more operations to build |
| [📜 D6](#d6) | Model names | The Proposed names, plus three added | Names of the planner's own | Names stay Proposed |
| [📜 D7](#d7) | How criterion 4 is checked | An AST scan test, and the `languages` message reworded | A convention scanner | The test mirrors no source file |

## <a id="d1"></a>📜 D1: How the interface is expressed

**Chosen:** an abstract class with twelve abstract methods · **Where:** [`src/hscaffold/packs/language_pack.py:23`](../../../src/hscaffold/packs/language_pack.py#L23) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Abstract class | A pack missing an operation cannot be instantiated; it sits beside the packs as the engine's interface, the way the AI tool adapter does ([`src/hscaffold/packs/language_pack.py`](../../../src/hscaffold/packs/language_pack.py)) | A pack must import and subclass it |
| The registry's check alone | Nothing for a pack to import | The existing verifier counts an abstract method as present because it is callable, so the contract suite also checks that an operation is not abstract ([`language_pack_contract.py:47-58`](../../../tests/contracts/language_packs/language_pack_contract.py#L47-L58)) |

**Trade-off:** the contract suite still repeats the check the abstract class makes, to name the operation. **Revisit when:** the registry's verifier itself refuses abstract operations.

## <a id="d2"></a>📜 D2: Where the contract of the kind lives

**Chosen:** `LanguagePack.CONTRACT`, passed as `Registry(contracts=[LanguagePack.CONTRACT])` · **Where:** [`src/hscaffold/packs/language_pack.py:56`](../../../src/hscaffold/packs/language_pack.py#L56) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Contract on the interface | The AI tool kind set this precedent; the P0 registry stays as it is | Each caller passes it |
| Add it to the registry's defaults | Callers pass nothing | It would break the existing `tests/registry` tests, which load bare classes of kind language-pack |

**Trade-off:** one extra argument. **Revisit when:** the registry's tests stop using bare language packs.

## <a id="d3"></a>📜 D3: How a toolchain command is returned

**Chosen:** a list of arguments and a working folder · **Where:** [`src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py:20`](../../../src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py#L20) · **Source:** acceptance criterion 6

| Option | For | Against |
| --- | --- | --- |
| ✅ Arguments plus working folder | A command line the engine runs itself, as criterion 6 requires; nothing is parsed by a shell | The engine owns running |
| One shell string | Simple to write | Criterion 6 says a command line with a working folder, run by the engine |

**Trade-off:** a pack cannot use shell syntax. **Revisit when:** a toolchain needs a pipe or redirection. Reason for rejecting the string beyond the criterion is not recorded.

## <a id="d4"></a>📜 D4: How paths are kept inside the pack's folders

**Chosen:** one `RelativePath` class used by every path field · **Where:** [`src/hscaffold/models/language_packs/relative_paths/relative_path.py:13`](../../../src/hscaffold/models/language_packs/relative_paths/relative_path.py#L13) · **Source:** PLAN.md ("written once", AGENT.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared checker | The logic is written once, as AGENT.md asks of similar logic; three models use it | An extra folder and class |
| Check in each model | No extra class | Three copies of the rule to keep equal |

**Trade-off:** one more entity folder. **Revisit when:** a check needs the real file system, which this pure-text check cannot give.

## <a id="d5"></a>📜 D5: Scope of the operations

**Chosen:** all twelve of the I-T02-01 table · **Where:** [`src/hscaffold/packs/language_pack.py:41-54`](../../../src/hscaffold/packs/language_pack.py#L41-L54) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Twelve | The contract suite must name each missing operation, so it needs the full list | More to build now |
| The five of the roadmap row | Smaller | The ticket says eleven, the roadmap five and the page twelve; a partial list would leave the contract incomplete |

**Trade-off:** the ticket text says eleven; the code follows the page. **Revisit when:** the page or the ticket is corrected.

## <a id="d6"></a>📜 D6: Model names

**Chosen:** the Proposed names of I-T02-01, plus `PackRecognition`, `PackRule` and `CiStep` · **Where:** [`src/hscaffold/models/language_packs/`](../../../src/hscaffold/models/language_packs/enums.py) · **Source:** PLAN.md, accepted by the reviewer

The page leaves three return types unnamed; the plan gave them the most conservative names (TKT-8). No other naming was considered in the plan. **Revisit when:** the page settles the names.

## <a id="d7"></a>📜 D7: How criterion 4 is checked

**Chosen:** a test that scans the engine's AST, and the `languages` message reworded · **Where:** [`tests/packs/test_language_name.py:102`](../../../tests/packs/test_language_name.py#L102), [`harness_config.py:57`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L57) · **Source:** PLAN.md and review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ A test in `tests/packs/` | Fast to write; the plan scopes it to strings and identifiers outside docstrings | It mirrors no source file |
| A scanner with a broken fixture in `tests/conventions/` | The convention suite's shape; the reviewer suggests it | More work in this ticket; not planned |

**Trade-off:** the reviewer logged the placement as a follow-up. **Revisit when:** the follow-up on this test is taken.

## 🧐 Assumptions behind the choices

- The Proposed names of I-T02-01 are followed: supports [D6](#d6).
- The P0 registry is reused and not rebuilt: supports [D1](#d1) and [D2](#d2).
- Every operation of I-T02-01 is built: supports [D5](#d5).
- Windows, macOS and Linux are left to CI, and paths are POSIX and relative: supports [D4](#d4).
