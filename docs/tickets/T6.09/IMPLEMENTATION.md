# 🎫 T6.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A second claim is refused, names the holder and leaves the item unchanged; the holder claiming again changes nothing (acceptance criteria 2 and 3 of [TICKET.md](TICKET.md)).
- The assignee is a verified account, never read from `git config` (criterion 7, [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- A command class holds no logic and calls a module; layers `command`, `module`, `engine`, `extension`, `core`, `model` use only the ones below ([`AGENT.md`](../../../AGENT.md)).
- One class and one file per entity, and at most five Python files per folder ([`AGENT.md`](../../../AGENT.md)).
- A real GitHub or Jira item gives an opaque account id and no handle ([REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- The idle time is an assumption of 7 days: BR-F9-07 and `team.claim-idle-days` give it as Proposed ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the holder of an item is found | Fast path on handles, then the tool account id of each person | Make every caller compare ids, or have adapters set the handle | One `find_account` call per active person when the fast path misses |
| [📜 D2](#d2) | How the held-item tests build a holder | Opaque account helpers beside the handle ones | Drop the handle from `account_of` everywhere | Two kinds of fixture to keep |
| [📜 D3](#d3) | How the claim group is registered | One `ClaimCommand` class with four sub-commands | One command class per sub-command, as `board` does | A larger class |
| [📜 D4](#d4) | How the conflict screen opens | `refused <ticket> <title>` in the warning colour | The `REFUSED` badge line | The title has no badge |
| [📜 D5](#d5) | The command test fixture | `pm-account` set for the people in `HARNESS_YAML` | Register stand-in accounts under the git accounts, or fall back on git accounts in the stand-in | The fixture mirrors a project that sets `pm-account` |
| [📜 D6](#d6) | How the command test matches the refusal | A regex with an optional leading badge | Split on the first space, or change the output | A looser match |
| [📜 D7](#d7) | How the tests assert on assignees | Compare with `tool.find_account(handle)` and list comprehensions | `isinstance` narrowing or shared helpers | Reads less directly |
| [📜 D8](#d8) | How the tests build the "In review" item | Copy an item of `tool.list_items()` | Narrow `read_item` with an assert | None noted |
| [📜 D9](#d9) | How the raw issue is typed in the assignee tests | `Dict[str, JsonValue]` | A cast or `type: ignore` | Two imports |
| [📜 D10](#d10) | How the READMEs document the flow | A flowchart for the board module, a class diagram for the models | A sequence diagram per operation, or prose only | One diagram cannot show adapter calls well |
| [📜 D11](#d11) | How the README states what is built | T6.09 marked built, its roadmap row removed, "no command calls the flow yet" said where relevant | Keep the row until the command exists | A row that says the flow has no command |
| [📜 D12](#d12) | How the READMEs name the command and the file write | Direct link to `command/claim.py`, and a statement that `ClaimFile.write` reads nothing back | A link to the folder README, or read-back in `ClaimFile` | Link breaks if the file moves; no check on the write |
| [📜 D13](#d13) | How the command README counts commands | Wording with no number | Update the number | The total is not stated |
| [📜 D14](#d14) | How much of the command README is updated | Every place that lists commands | Only the command list and the diagram | A longer page |
| [📜 D15](#d15) | Where the claim models and the record of a claim live | A merged `People` class, models in `model/module/board/claim/` | Read from the diff | Read from the diff, see D15 |

## <a id="d1"></a>📜 D1: How the holder of an item is found

**Chosen:** `_holder` takes the `ClaimItem` and matches the assignee id with `items.account_of(person).id`, after a handle fast path, trying the person of the local claim first · **Where:** [`src/hscaffold/module/board/claim/claim.py:152`](../../../src/hscaffold/module/board/claim/claim.py#L152) · **Source:** the fix of K18, K17, K06 and K07 after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ One `_holder` that compares account ids | One place fixes take, hand over, release and the conflict screen. Works with the opaque id GitHub and Jira give. Adapters stay untouched | One `find_account` call per active person when the fast path misses |
| Each caller (take, hand over, release) compares ids | No extra lookup in the callers that already know the person | The same comparison written three times |
| Adapters set the handle on the assignee | The fast path would always work | Changes three adapters. The handle is not what the tool stores |

**Trade-off:** the reviewer confirmed the match uses the id the tool gives back, so a display name cannot pass for the holder. The lookup cost is a small-team cost.

**Revisit when:** a team is large enough for the per-person lookups to be felt. Cache the accounts for a run (follow-up in [EXPLAIN.md](EXPLAIN.md)).

## <a id="d2"></a>📜 D2: How the held-item tests build a holder

**Chosen:** `opaque_account_of` and `hold_opaque`, an account with an id and no handle · **Where:** [`tests/module/board/claim/claim/helpers.py:74-98`](../../../tests/module/board/claim/claim/helpers.py#L74-L98) · **Source:** the same fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Add opaque helpers | The old handle tests still cover the fast path. The new ones cover what GitHub and Jira give | Two kinds of fixture |
| Remove the handle from `account_of` | One kind of fixture | The fast path would lose its tests |

**Trade-off:** more helpers for tests that fail without the fix of D1, which round 1 had missed.

**Revisit when:** the fast path is removed.

## <a id="d3"></a>📜 D3: How the claim group is registered

**Chosen:** one `ClaimCommand` with a `typer.Typer(no_args_is_help=True)` group and four methods added as sub-commands · **Where:** [`src/hscaffold/command/claim.py:56`](../../../src/hscaffold/command/claim.py#L56) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ One class | The brief gives all four methods to one class. One file | The class is larger |
| One class per sub-command, as `board` does | Smaller files | More files for four short methods |

**Trade-off:** a single file now. **Revisit when:** the group grows past a handful of commands.

## <a id="d4"></a>📜 D4: How the conflict screen opens

**Chosen:** `console.text(ThemeRole.WARNING)` printing `refused  <ticket> <title>` · **Where:** [`src/hscaffold/module/board/claim/conflict/conflict.py:108`](../../../src/hscaffold/module/board/claim/conflict/conflict.py#L108) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Warning text starting with `refused` | The output starts with the word `refused`, as the brief says | The title has no badge. The last line still has the `REFUSED` badge |
| Keep the badge line, change the command test's `startswith` | Keeps the badge | Departs from the brief |

**Trade-off:** a visual badge on the first line. **Revisit when:** S-F9-02 asks for the badge first.

## <a id="d5"></a>📜 D5: The command test fixture

**Chosen:** `pm-account: ana` and `pm-account: ben` in `HARNESS_YAML` · **Where:** [`tests/command/claim/conftest.py:27-37`](../../../tests/command/claim/conftest.py#L27-L37) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Add `pm-account` | Mirrors a real project that sets it. The tests keep their short handles | Resolution through git accounts is not exercised here |
| Register the stand-in accounts under `ana-martin` and `ben-hart` | No change to the fixture | Breaks tests that assert the holder handle is `ana` or `ben` |
| Make the stand-in's `find_account` fall back on git accounts | None in the diff | The real tool does not do it |

**Trade-off:** git-account to person resolution is covered elsewhere. **Revisit when:** the fixture and a real project's file differ.

## <a id="d6"></a>📜 D6: How the command test matches the refusal

**Chosen:** a regex with an optional leading badge · **Where:** [`tests/command/claim/test_claim.py:67`](../../../tests/command/claim/test_claim.py#L67) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Regex | Tolerates a badge, still needs `refused` first. Source untouched | Looser than an exact line |
| Split on the first space | Simple | Fragile with a badge |
| Drop the badge from the output | Exact match | Changes the source for a test |

**Trade-off:** a looser match. **Revisit when:** the output is fixed by S-F9-02.

## <a id="d7"></a>📜 D7: How the tests assert on assignees

**Chosen:** `tool.assignee(id) == tool.find_account(handle)`, and a list comprehension over `ClaimFile.read().claims` · **Where:** [`tests/module/board/claim/claim/test_release.py`](../../../tests/module/board/claim/claim/test_release.py), [`test_hand_over.py`](../../../tests/module/board/claim/claim/test_hand_over.py), [`test_release_idle.py`](../../../tests/module/board/claim/claim/test_release_idle.py) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare and comprehend | No narrowing, no extra imports | Reads less directly than `record.person` |
| `isinstance` asserts to narrow | Reads directly | Asserts after each read, for mypy only |
| Helpers from `helpers.py` | Reuse | More imports |

**Trade-off:** directness. **Revisit when:** the helpers are shared more widely.

## <a id="d8"></a>📜 D8: The "In review" item of the idle tests

**Chosen:** copy an item from `tool.list_items()` · **Where:** [`tests/module/board/claim/claim/test_release_idle.py:72`](../../../tests/module/board/claim/claim/test_release_idle.py#L72) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `list_items` | Returns plain `BoardItem`, mypy is satisfied without an assert | None named |
| Narrow `read_item` with `isinstance` | Same item | An assert for the type only |

**Trade-off:** none named by the worker. **Revisit when:** `read_item` stops returning a union.

## <a id="d9"></a>📜 D9: The type of the raw issue in the assignee tests

**Chosen:** `Dict[str, JsonValue]` · **Where:** [`tests/extension/adapter/pm/assignee/test_assignee.py:23`](../../../tests/extension/adapter/pm/assignee/test_assignee.py#L23) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate | Matches the holder signature, no cast | Two imports |
| `cast` or `type: ignore` | Fewer imports | Hides the type, and AGENT.md bans loose annotations |

**Trade-off:** two imports. **Revisit when:** never expected.

## <a id="d10"></a>📜 D10: How the README documents a claim

**Chosen:** a flowchart per operation in the board README, a class diagram in the model README · **Where:** [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md), [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart and class diagram | One flowchart shows the branches of `take` (done, held, idle, take-over, conflict) in one place | Adapter calls are less visible |
| A sequence diagram per operation | Shows adapter calls | One diagram per operation |
| Prose only | Short | TKT-29 wants a diagram in each README |

**Trade-off:** the adapter calls are described in prose. **Revisit when:** the adapters' order of calls matters to a reader.

## <a id="d11"></a>📜 D11: How the README states what is built

**Chosen:** mark T6.09 built in the Overview table and remove its roadmap row, noting that no command calls the flow yet · **Where:** [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Built, row removed | The Overview says what runs today | A row that says the flow has no command |
| Keep the row until the command exists | Accurate about the command | Stale once the code is merged |
| Name a command file the brief did not list | None | Departs from the brief |

**Open point:** the claim command now exists in [`src/hscaffold/command/claim.py`](../../../src/hscaffold/command/claim.py); whether the README still says that no command calls the flow was not checked by the explainer.

**Revisit when:** the README is next edited.

## <a id="d12"></a>📜 D12: How the board README names the command and the file write

**Chosen:** a direct relative link to the command file and its subcommands, and a statement that `ClaimFile.write` reads nothing back, only `ClaimItem.assign` does · **Where:** [`src/hscaffold/module/board/README.md:24`](../../../src/hscaffold/module/board/README.md#L24) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ File link, truthful description | Exact, and matches [`file.py:106`](../../../src/hscaffold/module/board/claim/file/file.py#L106) | The link breaks if the file moves; the write has no check of its own |
| Link to the command folder's README | More stable | Less specific |
| Read-back in `ClaimFile` | Verified write | More code |
| Drop the read-back sentence | Shorter | The reader would not know |

**Trade-off:** exactness over stability. **Revisit when:** the command moves or a write needs a check.

## <a id="d13"></a>📜 D13: The count of commands in the command README

**Chosen:** wording with no number · **Where:** [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ No number | Does not go stale at each new command | The total is not stated |
| Update the number | Stated | Stale again at the next command |
| Leave it | None | Already wrong |

**Trade-off:** no total. **Revisit when:** a test can check the count.

## <a id="d14"></a>📜 D14: How much of the command README is updated

**Chosen:** the command list, delivers table, diagram, classes table, structure tree and usage paragraph · **Where:** [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Every list | Consistent with every other command | A longer page |
| A section for the group only | Short | The lists would disagree |
| The diagram nodes and the list only | Short | The tables would miss the group |

**Trade-off:** length. **Revisit when:** the page is split.

## <a id="d15"></a>📜 D15: Where the claim models live and the merged `People`

**Chosen:** the claim models, enums and exceptions in `model/module/board/claim/`, and one `People` class in place of the account and line folders · **Where:** [`src/hscaffold/model/module/board/claim/enums.py`](../../../src/hscaffold/model/module/board/claim/enums.py), [`src/hscaffold/core/config/people/people.py:19`](../../../src/hscaffold/core/config/people/people.py#L19) · **Source:** read from the diff and the plan (tasks K23 to K25)

| Option | For | Against |
| --- | --- | --- |
| ✅ Models in `model/`, one `People` | D37 puts models in `model/<layer>/<folder>/<entity>/`. The `People` merge follows one class per entity | A wider diff: deleted files and changed callers |
| Keep the two `People` helper classes | Smaller diff | Not recorded by any worker; the reason is an open point |

**Open point:** no worker recorded why the account and line classes were merged here. The plan's tasks K23 to K25 do it, and the reason is not stated in the notes given to the explainer.

**Revisit when:** the reason is confirmed.

## 🧐 Assumptions behind the choices

- The idle time of 7 days, assumed in [TICKET.md](TICKET.md) because BR-F9-07 is Proposed: supports [D1](#d1) only indirectly, and the idle rule of the flow. No reviewer assumption was reported.
