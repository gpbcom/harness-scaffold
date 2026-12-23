# 🎫 T4.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One class per file, no logic in module level, no `@classmethod` in `src/`, models never log ([AGENT.md](../../../AGENT.md)).
- Models are Pydantic, with kebab-case keys (D37, D38, [AGENT.md](../../../AGENT.md)).
- A pack or adapter never imports another one, so shared logic cannot sit in a sibling feature ([AGENT.md](../../../AGENT.md)).
- Every function of several statements logs, but the exempt kinds ([AGENT.md](../../../AGENT.md), `silent-function`).
- A caller names no tool and the adapter is found through the registry (TICKET.md, criterion 9).
- The "no tool" adapter says once per run that it does nothing (TICKET.md, criterion 7).
- No invented facts: the README says only what the code does (TKT-8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Who raises errors and builds degradations | Helpers return the value, the caller raises | Helpers that raise | One more word at each call site |
| [📜 D2](#d2) | Default values of `ID` and `DISPLAY_NAME` | Bare `ClassVar`, no value | Placeholder values | A missing id is an `AttributeError` |
| [📜 D3](#d3) | Registry class check in the lookup | Cast only | `issubclass` check with an SE exception | Relies on the registry's contract check |
| [📜 D4](#d4) | Where the "no tool" notice is remembered | A `reported` flag on the instance | Module-level flag, or log on every call | Once per adapter, not per process |
| [📜 D5](#d5) | Empty answers of the no-tool adapter | Extra DEBUG line after `_no_op` | One-statement body, or exempt from the rule | One more log line per call |
| [📜 D6](#d6) | Validators of the nine models | Written out per field | A shared helper in `PmModel` | About 15 repeated lines per field |
| [📜 D7](#d7) | Naming a model by field or by key | `validate_by_name` on, `validate_default` off | Copy `HarnessSection` exactly | Defaults are not validated |
| [📜 D8](#d8) | Capability validator of `ToolDescription` | A copy of `AdapterDescription`'s | A generic enum-list validator | Duplicated logic |
| [📜 D9](#d9) | Reading the state column of a mapping | `getattr` on the lowercase state name | A dict or `match` | Couples state names to field names |
| [📜 D10](#d10) | Package `__init__` of `pm_adapters` | Empty | Re-export the enums | Callers import from the module |
| [📜 D11](#d11) | How the contract builds its adapters | A fresh adapter per check | One shared adapter | A few more constructions |
| [📜 D12](#d12) | How the incomplete stand-in is built | One builder copying operations | One subclass per missing operation | The class is no `ProjectToolAdapter` subclass |
| [📜 D13](#d13) | How tests check abstractness and order | Parametrised on `__abstractmethods__` and a literal list | Instantiate subclasses, compare to the class | Relies on ABCMeta's attribute |
| [📜 D14](#d14) | How enum tests compare | One full list per enum | Per-member tests, as for `ai_adapters` | A failure shows the whole list |
| [📜 D15](#d15) | How the lookup test checks it names no tool | AST of strings and imports | Grep or literal values only | A dynamic name escapes it |
| [📜 D16](#d16) | READMEs of the new folders | Flowcharts and a class diagram, grouped tables | One row per operation | Less detail per operation |

## <a id="d1"></a>📜 D1: Who raises errors and builds degradations

**Chosen:** `_degrade` and `_error` return the value, the caller writes `raise self._error(...)` · **Where:** [`src/hscaffold/adapters/pm/project_tool.py:99-132`](../../../src/hscaffold/adapters/pm/project_tool.py#L99-L132) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Return, caller raises | The type checker sees the `raise` at the call site; the helper is testable alone | Each call site repeats `raise` |
| Helpers that raise | Shorter call sites | The checker cannot see the end of the path |

**Trade-off:** a few characters at each call site, for flow the checker follows.

**Revisit when:** adapters of T4.09 onwards show the repetition to be a burden.

## <a id="d2"></a>📜 D2: Default values of `ID` and `DISPLAY_NAME`

**Chosen:** bare annotated `ClassVar`s · **Where:** [`src/hscaffold/adapters/pm/project_tool.py:74-75`](../../../src/hscaffold/adapters/pm/project_tool.py#L74-L75) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ No value | A missing id fails loudly | The error is an `AttributeError` at use |
| Placeholder values | Always readable | An adapter would silently report a wrong id |

**Trade-off:** a later, less friendly failure, against a silent wrong id.

**Revisit when:** the registry contract can check the two names itself.

## <a id="d3"></a>📜 D3: Registry class check in the lookup

**Chosen:** cast to `Type[ProjectToolAdapter]`, no runtime check · **Where:** [`src/hscaffold/adapters/pm/pm_tool_lookup.py:54`](../../../src/hscaffold/adapters/pm/pm_tool_lookup.py#L54) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Cast | The brief says cast; the registry already raises `SERegistryContractError` | A class that passes the contract but is no subclass would go through |
| `issubclass` and an SE exception, as `Toolset` does | Stricter | Adds an exception the specification does not name |

**Trade-off:** one check, in the registry, not two.

**Revisit when:** a specification names the exception for a wrong class.

## <a id="d4"></a>📜 D4: Where the notice is remembered

**Chosen:** `reported` flag on the instance, logged lazily at INFO · **Where:** [`src/hscaffold/adapters/pm/none/no_tool.py:75-77`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L75-L77) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Instance flag | No module-level state (AGENT.md) | Once per adapter, not per process |
| Module-level flag | Once per process | Forbidden at module level |
| Log on every call | Simplest | Breaks "reported once" (criterion 7) |

**Trade-off:** "once per run" holds when the run builds one adapter, which the lookup does.

**Revisit when:** a run builds several no-tool adapters.

## <a id="d5"></a>📜 D5: Empty answers of the no-tool adapter

**Chosen:** `check_columns`, `list_items`, `find_account` and `board_url` log a DEBUG line after `_no_op` · **Where:** [`src/hscaffold/adapters/pm/none/no_tool.py:273-314`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L273-L314) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Extra log line | `silent-function` passes unchanged | One more line per call |
| One statement | No extra log | The notice would not be said |
| Exempt from the rule | No log | Changes a rule for one file |

**Trade-off:** one DEBUG line, so the convention test stays as it is.

**Revisit when:** the rule gets a kind for such bodies.

## <a id="d6"></a>📜 D6: Validators of the nine models

**Chosen:** validators written out per field · **Where:** [`src/hscaffold/models/pm_adapters/degradations/degradation.py`](../../../src/hscaffold/models/pm_adapters/degradations/degradation.py) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Per field | Follows the `ai_adapters` shape; each field raises its own exception | About 15 lines repeated per field |
| Helper in `PmModel` or a factory | Less code | One class per file rules out a helper class |

**Trade-off:** repetition for the same shape as the sibling package.

**Revisit when:** a generic base for validators is agreed for every model package.

## <a id="d7"></a>📜 D7: Naming a model by field or by key

**Chosen:** `validate_by_name=True`, `validate_default` not set · **Where:** [`src/hscaffold/models/pm_adapters/pm_model.py:17-22`](../../../src/hscaffold/models/pm_adapters/pm_model.py#L17-L22) · **Source:** K08, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ By name too, defaults unchecked | Built by field name or kebab-case key, as the brief requires; `None` handled in the validator (`ItemLink.exact`, `ToolDescription.capabilities`) | Defaults are not validated, so validators return `True` or `[]` themselves |
| Copy `HarnessSection` | One shape for all | Does not allow construction by field name |

**Trade-off:** explicit `None` handling in two validators.

**Revisit when:** a shared base for adapter models replaces both.

## <a id="d8"></a>📜 D8: Capability validator of `ToolDescription`

**Chosen:** copy of `AdapterDescription`'s logic for `PmCapability` · **Where:** [`src/hscaffold/models/pm_adapters/descriptions/description.py`](../../../src/hscaffold/models/pm_adapters/descriptions/description.py) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy | No import across features | Logic duplicated |
| Generic enum-list validator | Written once | No shared base exists |

**Trade-off:** duplication, for the layering rule.

**Revisit when:** a shared base for such validators exists.

## <a id="d9"></a>📜 D9: Reading the state column of a mapping

**Chosen:** `getattr(self, state.name.lower())` · **Where:** [`src/hscaffold/models/pm_adapters/column_mappings/column_mapping.py:171`](../../../src/hscaffold/models/pm_adapters/column_mappings/column_mapping.py#L171) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `getattr` | Short | Field names must match state names |
| Dict or `match` | Explicit | Longer |

**Trade-off:** a naming coupling, covered by the model's tests.

**Revisit when:** a state is added whose name is not a field.

## <a id="d10"></a>📜 D10: Package `__init__` of `pm_adapters`

**Chosen:** empty, as `ai_adapters` · **Where:** [`src/hscaffold/models/pm_adapters/__init__.py`](../../../src/hscaffold/models/pm_adapters/__init__.py) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Empty | Matches the sibling; no import cycle | Callers import from the module |
| Re-export enums | Shorter imports | Cycle risk |

**Trade-off:** longer imports.

**Revisit when:** `ai_adapters` changes too.

## <a id="d11"></a>📜 D11: How the contract builds its adapters

**Chosen:** a fresh adapter per check in `check_all` · **Where:** [`tests/contracts/pm_adapters/pm_adapter_contract.py:259-269`](../../../tests/contracts/pm_adapters/pm_adapter_contract.py#L259-L269) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Fresh each | Checks do not share state | More constructions |
| One shared | Fewer constructions | A check could pass on another's leftovers |

**Trade-off:** a few constructions for independence.

**Revisit when:** an adapter is slow to build.

## <a id="d12"></a>📜 D12: How the incomplete stand-in is built

**Chosen:** `IncompletePmTool.without` copies operations from the fake onto a plain `type()` class · **Where:** [`tests/contracts/pm_adapters/fakes/incomplete_pm_tool.py`](../../../tests/contracts/pm_adapters/fakes/incomplete_pm_tool.py) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One builder | Covers all 21 operations, as `IncompleteLanguagePack` does | Not a `ProjectToolAdapter` subclass |
| One subclass per operation | Real subclasses | 21 hand-written classes |

**Trade-off:** a less faithful class for one builder.

**Revisit when:** a failure needs a real subclass.

## <a id="d13"></a>📜 D13: How tests check abstractness and order

**Chosen:** `__abstractmethods__` in a parametrised test, and a literal list of the 21 names · **Where:** [`tests/adapters/pm/test_project_tool.py:22`](../../../tests/adapters/pm/test_project_tool.py#L22), [`:57`](../../../tests/adapters/pm/test_project_tool.py#L57) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Attribute and literal | No subclass per case; the list is pinned apart from the code | Relies on ABCMeta's attribute |
| Instantiate subclasses; compare `OPERATIONS` to itself | Behaviour tested | A subclass per case; a self comparison proves nothing |

**Trade-off:** instantiating the base is still tested separately.

**Revisit when:** the interface stops using `ABC`.

## <a id="d14"></a>📜 D14: How enum tests compare

**Chosen:** one parametrised test on each enum's full `(name, value)` list · **Where:** [`tests/models/pm_adapters/test_enums.py:47`](../../../tests/models/pm_adapters/test_enums.py#L47) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Full list | Catches extra and reordered members | A failure shows the whole list |
| Per-member tests and a length check, as [`tests/models/ai_adapters/test_enums.py`](../../../tests/models/ai_adapters/test_enums.py) | Pinpoints a member | More repetition |

**Trade-off:** less precise failure text.

**Revisit when:** the lists grow long.

## <a id="d15"></a>📜 D15: How the lookup test checks it names no tool

**Chosen:** parse the source, collect strings and imports, check each against `hscaffold.adapters.pm.<value>` · **Where:** [`tests/adapters/pm/test_pm_tool_lookup.py:97`](../../../tests/adapters/pm/test_pm_tool_lookup.py#L97) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ AST | Ignores comments | A name built at run time escapes it |
| Grep | Simple | Matches comments |
| Literal tool values only | Narrow | Misses imports |

**Trade-off:** a dynamic name is not caught.

**Revisit when:** the lookup builds names dynamically.

## <a id="d16"></a>📜 D16: READMEs of the new folders

**Chosen:** flowcharts for `pm` and `none`, a class diagram for the models; operations grouped by purpose, the none README tabulates each answer · **Where:** [`src/hscaffold/adapters/pm/README.md`](../../../src/hscaffold/adapters/pm/README.md), [`src/hscaffold/adapters/pm/none/README.md`](../../../src/hscaffold/adapters/pm/none/README.md), [`src/hscaffold/models/pm_adapters/README.md`](../../../src/hscaffold/models/pm_adapters/README.md) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowcharts, grouped | Shows the order the code runs; short | Less per-operation detail |
| Sequence diagram, one row per operation | More detail | Longer |

**Trade-off:** the none README keeps the empty answers in their own rows. The round 1 review had the Usage section corrected to say `project-management.tool` is required.

**Revisit when:** a real adapter needs per-operation detail.

## 🧐 Assumptions behind the choices

None.
