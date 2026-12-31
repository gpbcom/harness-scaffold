# 🎫 T9.41: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A name resolves through the indexes of `packs.index`, the first that holds it wins, and no default index ships ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), [TICKET.md](TICKET.md) criteria 1 and 2).
- An index that does not verify is refused as an unsigned pack is, and nothing is written to an index repository ([REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md), criteria 4 and 5).
- A licence is shown and recorded, never enforced ([D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).
- A project that sets none of the new keys behaves as before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), criterion 12).
- Nothing is written without approval ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
- One class per file, five Python files per folder at most, Pydantic models with their own exceptions, no secret in a log ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Index file format | `hscaffold-index.yaml`, top key `packs` | Another name or format | A proposed format the specification must confirm |
| [📜 D2](#d2) | Shape of `packs.index` | `{url, tag}` items, URL once | Not recorded | Key names are proposed |
| [📜 D3](#d3) | When a source is a name | Kebab word that names no folder | A separate option or command | A local folder shadows a name |
| [📜 D4](#d4) | Unverified index | Refused outright | Confirm by typing its name | No escape for an unsigned index |
| [📜 D5](#d5) | Branch hiding a tag | Refuse a symbolic HEAD | Trust the clone, or a rev-parse | Reads a Git internal file |
| [📜 D6](#d6) | Wrong kind or wrong name | Refused | Skip to the next index | A clash stops the resolution |
| [📜 D7](#d7) | Unstated licence in the lock | No key written | Write `not stated` | Old and silent pins look alike |
| [📜 D8](#d8) | Unset new fields in a dump | `exclude_if` | `exclude_none` or a serializer | Needs a recent Pydantic |
| [📜 D9](#d9) | Check on a licence | Form only | SPDX list | Unknown identifiers pass |
| [📜 D10](#d10) | Index of an updated pin | Kept for the same source | Drop it | The index is not read again on update |
| [📜 D11](#d11) | Confirming a licence change | The existing single question | A second question | `--yes` approves it too |
| [📜 D12](#d12) | How doctor reads indexes | Configured tags, warn only | The recorded tag, or fail | Runs Git during diagnose |
| [📜 D13](#d13) | Which commands change | None | A new command | Workflow update resolves no names |
| [📜 D14](#d14) | Where a name is resolved | Before the checkout folder | Inside the fetch | One more branch |
| [📜 D15](#d15) | Describing a fetched pack | `_describe` and `_pinned_now` | Read the lock again | Seven parameters |
| [📜 D16](#d16) | What reaches the fetch | The whole index match | Two optional values | Fetch knows the match model |
| [📜 D17](#d17) | Credential check on an index source | Checked again | Trust the entry | A possibly redundant check |
| [📜 D18](#d18) | Temporary index checkout | `discard` in `finally` | `remove` | A failed removal leaves a folder |
| [📜 D19](#d19) | Which indexes `withdrawn` reads | Each configured one, once | Lazy reads | Extra reads |
| [📜 D20](#d20) | Base class of the check | None | `DoctorSection` | Departs from a review rule |
| [📜 D21](#d21) | Where doctor adds warnings | After the language pack checks | A separate block | Git runs inside diagnose |
| [📜 D22](#d22) | Guard before reading | Lock and pins tested first | Call `withdrawn` directly | One extra condition |
| [📜 D23](#d23) | Quoting a value with `@` | Never quoted | Always, or parsed check | Harmless values hidden |
| [📜 D24](#d24) | Unparsable index URL | Refused | Accept, as the pin does | Stricter than the pin |
| [📜 D25](#d25) | Duplicate index URL | `model_validator` after | Before-mode check | A second validator |
| [📜 D26](#d26) | Proprietary URL check | Built as a `PackLink` | Repeat or share a helper | A throwaway model |
| [📜 D27](#d27) | Errors of a match entry | One exception | Let entry errors pass | Reason only in the cause |
| [📜 D28](#d28) | Delegating to other models | `model_validate` | Constructors | Less direct |
| [📜 D29](#d29) | `PackIndex.find` | Linear search | Name dictionary | Linear lookups |
| [📜 D30](#d30) | Licence validators on three models | One per model | Shared base | Repeated lines |
| [📜 D31](#d31) | The `not stated` words | Reuse `PackLicence` | A second literal | A dependency between models |
| [📜 D32](#d32) | Indent of terms lines | `TERM_LINE` constant | Indent in the model | One more constant |
| [📜 D33](#d33) | Terms under every update | Always printed | Only when stated | More output for every project |
| [📜 D34](#d34) | Passing data to the rule preview | The whole preview | An extra argument | A private signature changes |
| [📜 D35](#d35) | README edits | Edit in place | Rewrite | Less uniform order |
| [📜 D36](#d36) | Documenting the index | One diagram, numbered steps | A second README | A bigger diagram |
| [📜 D37](#d37) | Wording on enforcement | Shown, never enforced | Describe a refusal | A later change needs a README edit |
| [📜 D38](#d38) | README against code | Correct the README | Change the code | Entry values stay unused |
| [📜 D39](#d39) | Doctor in the README | Its own flowchart | Extend a diagram | More lines |
| [📜 D40](#d40) | Name form in the rule README | In step 1 | A separate section | Refusal found only there |
| [📜 D41](#d41) | Index model tests | Mappings only | Also instances | Instances untested there |
| [📜 D42](#d42) | Model test assertions | Classes and exit code | Exact messages | Looser wording |
| [📜 D43](#d43) | Existing model tests | Untouched, new ones added | Extend lists | Some repetition |
| [📜 D44](#d44) | Testing `terms()` | Exact list | Containment | Wording changes break tests |
| [📜 D45](#d45) | Field order test | Append `packs` | Leave it failing | Edits an existing test |
| [📜 D46](#d46) | Proving an unchanged dump | Exact top-level keys | Full literal | Nested values not compared |
| [📜 D47](#d47) | Proving later indexes unread | Unreachable URL | Recording subclass | Weaker proof |
| [📜 D48](#d48) | Proving no Git runs | Missing executable | A mock | Relies on an injectable repository |
| [📜 D49](#d49) | Proving signature first | Unsigned bad YAML | Refusals only | Fixes an order |
| [📜 D50](#d50) | `Registry.fetch` pass-through | Unsigned index error | A successful fetch | No success path there |
| [📜 D51](#d51) | Own Git configuration | `insteadOf` rule | A credential server | No credential helper exercised |
| [📜 D52](#d52) | Building index files in tests | `yaml.safe_dump` helpers | Hand-written YAML | A longer class |
| [📜 D53](#d53) | Extra rule pack add cases | Unknown name, untrusted tag | Brief's list only | One more Git-backed case |
| [📜 D54](#d54) | Console output matching | Collapse whitespace | Raw lines | Layout unchecked |
| [📜 D55](#d55) | Test project setup | Repeated per file | `helpers.py` | Duplicated lines |
| [📜 D56](#d56) | Workflow preview assertions | Exact block | Containment | Depends on layout |
| [📜 D57](#d57) | Preview test builder | New `an_offer` | Extend `a_pin` | A second builder |
| [📜 D58](#d58) | Extra preview cases | Added | The three setups | A few more tests |
| [📜 D59](#d59) | Doctor test builders | Fixtures in `conftest.py` | `helpers.py` | Loose types |
| [📜 D60](#d60) | Doctor signing fixture | Copied | Imported | Duplicated setup |
| [📜 D61](#d61) | Doctor warning assertions | Loose for index errors | Exact texts | Index texts unchecked |
| [📜 D62](#d62) | "Unchanged report" test | Compare before and after | Fixed report | Whole text not frozen |
| [📜 D63](#d63) | Typing `None` cases in tests | Annotate and widen aliases | Other constructions | Longer annotations |

## <a id="d1"></a>📜 D1: The index file format

**Chosen:** YAML file `hscaffold-index.yaml` at the repository root, top key `packs`, kebab-case entry keys, `withdrawn` holding the reason · **Where:** [`src/hscaffold/model/extension/registry/source/index/index.py:28`](../../../src/hscaffold/model/extension/registry/source/index/index.py#L28) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The proposed file | YAML with kebab-case keys, as the other files the engine reads (D38 in [AGENT.md](../../../AGENT.md)) | The specifications name no file or format |
| Another file name or format | Could match a later specification | None is stated anywhere |

**Trade-off:** a format is fixed before the specification states it.

**Revisit when:** the owner settles [REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md).

## <a id="d2"></a>📜 D2: The shape of `packs.index`

**Chosen:** a list of `{url, tag}` mappings read in order, a URL listed once · **Where:** [`src/hscaffold/model/core/config/harness/pack/index/index.py:32`](../../../src/hscaffold/model/core/config/harness/pack/index/index.py#L32) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `url` and `tag` items | The specification asks for Git URLs each with a pinned tag | The key names are proposed |
| Another shape | Open point: no other shape was recorded | Open point |

**Trade-off:** the key names may change with the specification.

**Revisit when:** the specification names the keys.

## <a id="d3"></a>📜 D3: When a source is a pack name

**Chosen:** a bare kebab-case word that names no folder or file of the project root · **Where:** [`src/hscaffold/extension/registry/source/source.py:330`](../../../src/hscaffold/extension/registry/source/source.py#L330) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Detect from the text | `rule pack add` keeps its one source argument and no command changes | A project entry of the same name is taken as a source |
| A separate option or command for a name | No ambiguity | Changes `command/`, which the plan leaves alone |

**Trade-off:** a local entry shadows an index name.

**Revisit when:** users meet the shadowing.

## <a id="d4"></a>📜 D4: An index whose signature does not verify

**Chosen:** refused outright, and it stops the resolution · **Where:** [`src/hscaffold/extension/registry/source/index/index.py:94`](../../../src/hscaffold/extension/registry/source/index/index.py#L94) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | More conservative (TKT-8), and no name is resolved past it | A team with an unsigned index cannot use it |
| Confirm by typing its name, as for an unsigned pack | Same behaviour as a pack | Criterion 4 says no name is resolved from it |

**Trade-off:** no override, the price of an index that decides which code is fetched.

**Revisit when:** the specification allows a confirmed unsigned index.

## <a id="d5"></a>📜 D5: A branch with the tag's name

**Chosen:** refuse a checkout whose `.git/HEAD` is symbolic · **Where:** [`src/hscaffold/extension/registry/source/index/index.py:131`](../../../src/hscaffold/extension/registry/source/index/index.py#L131) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Read `.git/HEAD` | No extra Git command, no file outside the task | Reads a Git internal file, with no `OSError` handler |
| Trust `clone --branch` and `verify-tag` | No extra code | Git clones a branch before a tag, which no signature covers |
| A `rev-parse` comparison in [`PackRepository`](../../../src/hscaffold/extension/registry/source/repository/repository.py) | Uses Git's own answer | Changes a file outside the task |

**Trade-off:** the pack install path has the same gap, already on develop, and is left as a follow-up.

**Revisit when:** the follow-up for packs is worked.

## <a id="d6"></a>📜 D6: An entry of another kind, or a manifest of another name

**Chosen:** refuse both · **Where:** [`src/hscaffold/extension/registry/source/index/index.py:226`](../../../src/hscaffold/extension/registry/source/index/index.py#L226), [`src/hscaffold/extension/registry/source/source.py:308`](../../../src/hscaffold/extension/registry/source/source.py#L308) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | The first index that holds a name decides it | A name clash across kinds stops |
| Skip to the next index | More names resolve | A later index would answer for a name the first holds |

**Trade-off:** fewer successful resolutions for a predictable order.

**Revisit when:** one index must list a name under several kinds.

## <a id="d7"></a>📜 D7: A pack that states no licence

**Chosen:** the lock gets no `licence` key, the preview says `licence: not stated`, and the lock reader still accepts `not stated` · **Where:** [`src/hscaffold/extension/registry/source/source.py:232`](../../../src/hscaffold/extension/registry/source/source.py#L232), [`src/hscaffold/model/extension/registry/source/pin/pin.py:286`](../../../src/hscaffold/model/extension/registry/source/pin/pin.py#L286) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No key | Unchanged lock bytes (D47, criterion 12) | An older pin and a silent pack look the same |
| Write `not stated` | What [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) describes | Changes the lock of every project |

**Trade-off:** a gap with E-F3-04, listed as a follow-up.

**Revisit when:** the specification settles it.

## <a id="d8"></a>📜 D8: Keeping dumps as before

**Chosen:** `Field(exclude_if=...)` on each new optional field · **Where:** [`src/hscaffold/model/extension/registry/source/pin/pin.py:73-78`](../../../src/hscaffold/model/extension/registry/source/pin/pin.py#L73-L78) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `exclude_if` | No caller changes | An unset key is absent, and it needs Pydantic 2.12 or later |
| `exclude_none=True` at callers | No model change | Every caller must remember it |
| A `model_serializer` | Works on older versions | More code per model |

**Trade-off:** acceptable, since [`pyproject.toml`](../../../pyproject.toml) requires 2.14 or later.

**Revisit when:** a caller needs the unset keys.

## <a id="d9"></a>📜 D9: How far a licence is checked

**Chosen:** the form only: an SPDX identifier or expression, or `proprietary <URL>` · **Where:** [`src/hscaffold/model/extension/registry/source/licence/licence.py:39`](../../../src/hscaffold/model/extension/registry/source/licence/licence.py#L39) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Form only | D61: shown, never enforced | An unknown identifier passes |
| Check the SPDX list | Catches typos | The list is data to maintain, and reads as enforcement |

**Trade-off:** typos are shown as written.

**Revisit when:** a decision asks for validation.

## <a id="d10"></a>📜 D10: The index of a pin being updated

**Chosen:** a pin from the same source keeps its `index` · **Where:** [`src/hscaffold/extension/registry/source/source.py:219`](../../../src/hscaffold/extension/registry/source/source.py#L219) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep it | Doctor keeps checking that pack for withdrawal | The index is not read again during the update |
| Drop it | The pin says only what this run did | Loses the withdrawal warning |

**Trade-off:** the recorded tag may be older than the configured one.

**Revisit when:** an update must refuse a withdrawn pack.

## <a id="d11"></a>📜 D11: Asking about a licence change

**Chosen:** shown in the preview, covered by each flow's one confirmation, `--yes` included · **Where:** [`src/hscaffold/module/rule/pack/install/install.py:224`](../../../src/hscaffold/module/rule/pack/install/install.py#L224) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One question | Criterion 9 asks before writing, BR-F3-08 approval unchanged | `--yes` approves it unread |
| A second question | Harder to miss | Changes the flows and their `--yes` |

**Trade-off:** an unattended run accepts a licence change.

**Revisit when:** a team needs a licence change to block `--yes`.

## <a id="d12"></a>📜 D12: How doctor reads the indexes

**Chosen:** the configured tags, only for pins that record an index, any read failure a warning · **Where:** [`src/hscaffold/extension/registry/source/index/index.py:246`](../../../src/hscaffold/extension/registry/source/index/index.py#L246) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Configured tag | A withdrawal published later is seen once the tag is moved | The recorded tag is not read |
| Recorded tag | Reproducible | Would never show a later withdrawal |
| Fail on an unreadable index | Louder | Doctor is meant to warn and change nothing |

**Trade-off:** a withdrawal is seen only after the project pins the newer index tag.

**Revisit when:** users expect the latest index without moving the tag.

## <a id="d13"></a>📜 D13: Which commands change

**Chosen:** `pack add` is `rule pack add`, `pack update` is `rule pack update` and `workflow update`, and no command file changes · **Where:** [`src/hscaffold/module/rule/pack/install/install.py:505`](../../../src/hscaffold/module/rule/pack/install/install.py#L505) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing flows | No new command, which the ticket does not ask for | `workflow update` resolves no names, it updates pins |
| A new command | Explicit | Not stated by any specification (TKT-8) |

**Trade-off:** names are accepted only where packs are added.

**Revisit when:** another pack kind gets an add command.

## <a id="d14"></a>📜 D14: When a name is resolved

**Chosen:** in `preview`, before the checkout folder is made · **Where:** [`src/hscaffold/extension/registry/source/source.py:466`](../../../src/hscaffold/extension/registry/source/source.py#L466) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Before | A refused name creates no checkout folder | One more branch in `preview` |
| Inside `_fetch` | Fewer branches | Relies on the failure handler to remove the folder |

**Trade-off:** a slightly longer `preview`.

**Revisit when:** `preview` grows further.

## <a id="d15"></a>📜 D15: Building the preview

**Chosen:** a `_describe` helper, with `_pinned_now` replacing `_previous` · **Where:** [`src/hscaffold/extension/registry/source/source.py:179-243`](../../../src/hscaffold/extension/registry/source/source.py#L179-L243) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | One lock read gives previous version, index and licence change | Seven parameters |
| Keep `_previous` and read the lock again | Smaller change | Several reads that could disagree |
| Build inline in `_fetch` | No new method | `_fetch` mixes cloning and description |

**Trade-off:** a wide signature for a single source of the pin.

**Revisit when:** the parameters grow again.

## <a id="d16"></a>📜 D16: What `_fetch` receives

**Chosen:** the whole `PackIndexMatch` · **Where:** [`src/hscaffold/extension/registry/source/source.py:272`](../../../src/hscaffold/extension/registry/source/source.py#L272) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ The match | One optional value carries the name and the index | `_fetch` knows the match model |
| Two optional values | Looser coupling | They must always be set together |

**Trade-off:** coupling for consistency.

**Revisit when:** another origin than an index appears.

## <a id="d17"></a>📜 D17: Credential check on an index source

**Chosen:** run it on the resolved source too · **Where:** [`src/hscaffold/extension/registry/source/source.py:469`](../../../src/hscaffold/extension/registry/source/source.py#L469) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Check again | An index source is treated as a typed one | Possibly redundant |
| Trust the entry validator | Less code | Two rules could drift apart |

**Trade-off:** a redundant call.

**Revisit when:** the two rules are merged into one.

## <a id="d18"></a>📜 D18: Removing the index checkout

**Chosen:** `FileTree.discard` in a `finally` block · **Where:** [`src/hscaffold/extension/registry/source/index/index.py:190`](../../../src/hscaffold/extension/registry/source/index/index.py#L190) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `discard` in `finally` | Runs on every path | A removal failure is only a warning |
| `FileTree.remove` | Failures surface | A cleanup error would hide the read's result |
| `except SEException`, then remove | Mirrors the pack path | Misses other exceptions |

**Trade-off:** a folder may be left behind.

**Revisit when:** leftovers are seen.

## <a id="d19"></a>📜 D19: Which indexes `withdrawn` reads

**Chosen:** every configured index a pin names, once, keyed by `url@tag` · **Where:** [`src/hscaffold/extension/registry/source/index/index.py:264-270`](../../../src/hscaffold/extension/registry/source/index/index.py#L264-L270) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Read all first | Simple, and no configured tag is ignored | May read more than needed |
| Lazy reads with a cache | Fewer clones | More code |
| One index per URL | Simple | Silently drops a tag |

**Trade-off:** extra Git work in doctor.

**Revisit when:** doctor is slow with many indexes.

## <a id="d20"></a>📜 D20: No shared base for the withdrawal check

**Chosen:** `PackWithdrawalCheck` does not subclass `DoctorSection` · **Where:** [`src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py:17`](../../../src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py#L17) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Standalone class | The plan fixes an async `checks(config)` | Departs from the shared method name rule of [AGENT.md](../../../AGENT.md), kept by review only |
| Subclass with the config in the constructor and a sync `checks()` | Follows the rule | Cannot await Git |
| Rename the method | Avoids the clash | Differs from the pinned interface |

**Trade-off:** a rule exception, listed as a follow-up.

**Revisit when:** the follow-up is worked.

## <a id="d21"></a>📜 D21: Where doctor adds the warnings

**Chosen:** right after the language pack checks, under the same condition · **Where:** [`src/hscaffold/module/lifecycle/doctor/doctor.py:746`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L746) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ With the pack checks | Pack lines stay in the Project scope section | Diagnose now runs Git for a project with a pinned index |
| A block after the MCP or Git host checks | Separates network work | Splits pack lines |

**Trade-off:** slower diagnose for those projects only.

**Revisit when:** diagnose needs an offline mode.

## <a id="d22"></a>📜 D22: Testing for a recorded index first

**Chosen:** read the lock and test its pins before `withdrawn`, in the same `try` · **Where:** [`src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py:75`](../../../src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py#L75) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Test first | The no-Git guarantee is visible, one handler for lock and index | An extra condition |
| Call `withdrawn` directly | Shorter | The guarantee is hidden in another class |

**Trade-off:** a duplicated condition.

**Revisit when:** another caller needs the same guard.

## <a id="d23"></a>📜 D23: Quoting a rejected value that holds `@`

**Chosen:** never quote it, and give a parsed credential its own message · **Where:** [`src/hscaffold/model/extension/registry/source/link/link.py:49-51`](../../../src/hscaffold/model/extension/registry/source/link/link.py#L49-L51), [`src/hscaffold/model/core/config/harness/pack/index/index.py:53`](../../../src/hscaffold/model/core/config/harness/pack/index/index.py#L53) · **Source:** K09, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Never quote | No password reaches a message or a log, even for an unparsable URL ([security](../../specs/05-non-functional/security.md#measure): 0 secrets) | A harmless ssh-style value is hidden |
| Always quote, as the field error form says | Easier to debug | Can print a password |
| Hide only when `urlsplit` finds a user | Shows more | Misses unparsable URLs |
| Never quote any URL | Simplest | Hides every mistake |

**Trade-off:** less helpful errors for values with `@`.

**Revisit when:** a safe redaction helper exists.

## <a id="d24"></a>📜 D24: A URL that cannot be parsed

**Chosen:** refuse it · **Where:** [`src/hscaffold/model/core/config/harness/pack/index/index.py:57-60`](../../../src/hscaffold/model/core/config/harness/pack/index/index.py#L57-L60) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | A value that cannot be checked for a credential is not accepted | Stricter than the pack pin |
| Treat it as credential free | As the pin's source check does | An unchecked value passes |

**Trade-off:** two sources of slightly different strictness.

**Revisit when:** the URL rules are unified.

## <a id="d25"></a>📜 D25: Refusing a URL listed twice

**Chosen:** a `model_validator(mode="after")` over validated entries · **Where:** [`src/hscaffold/model/core/config/harness/pack/config.py:52`](../../../src/hscaffold/model/core/config/harness/pack/config.py#L52) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ After | Compares stripped URLs, as the AI tool ids are compared | A second validator |
| Before, on raw mappings | One validator | Compares unstripped values |

**Trade-off:** one more method.

**Revisit when:** nothing foreseen.

## <a id="d26"></a>📜 D26: Checking a proprietary URL

**Chosen:** build a `PackLink` and chain its exception · **Where:** [`src/hscaffold/model/extension/registry/source/licence/licence.py:67-70`](../../../src/hscaffold/model/extension/registry/source/licence/licence.py#L67-L70) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Build a link | The rule is written once | A throwaway model |
| Repeat the checks | Self-contained | Duplicates logic (D36) |
| A URL helper | Shared | A new file and class |

**Trade-off:** one short-lived object.

**Revisit when:** a third URL rule appears.

## <a id="d27"></a>📜 D27: Errors of a match's entry

**Chosen:** turn entry errors and `ValidationError` into one exception, cause kept · **Where:** [`src/hscaffold/model/extension/registry/source/index/match/match.py:37`](../../../src/hscaffold/model/extension/registry/source/index/match/match.py#L37) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrap | One exception per field | The precise reason is only in the cause |
| Let them propagate, as [`PackIndex`](../../../src/hscaffold/model/extension/registry/source/index/index.py) does | Precise | Callers catch several types |

**Trade-off:** less precision at the top.

**Revisit when:** a caller needs the reason.

## <a id="d28"></a>📜 D28: Calling the licence and link models

**Chosen:** `model_validate` with a mapping · **Where:** [`src/hscaffold/model/extension/registry/source/index/entry/entry.py:185`](../../../src/hscaffold/model/extension/registry/source/index/entry/entry.py#L185) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | Matches how the pin calls `EngineRange`, type check left to the delegate | Less direct |
| Keyword constructor | Shorter | mypy refuses a `JsonValue` |
| `isinstance` narrowing first | Typed | Repeats the delegate's check |

**Trade-off:** a little indirection.

**Revisit when:** nothing foreseen.

## <a id="d29"></a>📜 D29: Finding an entry

**Chosen:** a linear search · **Where:** [`src/hscaffold/model/extension/registry/source/index/index.py:62`](../../../src/hscaffold/model/extension/registry/source/index/index.py#L62) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Linear | The frozen model holds no second copy | Linear lookups |
| A name dictionary | Constant time | Extra state built at validation |

**Trade-off:** speed, with no measurement made of index size.

**Revisit when:** an index is large enough to matter.

## <a id="d30"></a>📜 D30: Validators on manifest, pin and preview

**Chosen:** each model has its own, raising its own exception · **Where:** [`src/hscaffold/model/extension/registry/source/pin/pin.py:269`](../../../src/hscaffold/model/extension/registry/source/pin/pin.py#L269) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Per model | Follows the brief and the engine range pattern | Repeated lines across three models and the entry |
| Shared base or helper | Written once (D36) | Needs a file outside the task |

**Trade-off:** duplication, including the hidden-value code.

**Revisit when:** a fifth copy is wanted.

## <a id="d31"></a>📜 D31: The words `not stated`

**Chosen:** `PackPreview.NOT_STATED` is `PackLicence.NOT_STATED` · **Where:** [`src/hscaffold/model/extension/registry/source/preview/preview.py:39`](../../../src/hscaffold/model/extension/registry/source/preview/preview.py#L39) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | Written once, the model is imported anyway | A dependency between models |
| A second literal | Independent | Could drift |

**Trade-off:** none of weight.

**Revisit when:** the preview words differ from the lock's.

## <a id="d32"></a>📜 D32: Indenting the terms lines

**Chosen:** a `TERM_LINE` class constant · **Where:** [`src/hscaffold/module/lifecycle/workflow/preview/preview.py:43`](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py#L43) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Constant | Matches the other line templates of the view | One more constant |
| An f-string at the call | Local | Unlike its neighbours |
| `terms()` returns indented lines | No view code | Puts presentation in the model |

**Trade-off:** a constant.

**Revisit when:** nothing foreseen.

## <a id="d33"></a>📜 D33: Terms under every update offered

**Chosen:** the workflow update preview prints the terms of each change, so a pack with no licence gets `licence: not stated` · **Where:** [`src/hscaffold/module/lifecycle/workflow/preview/preview.py:73-74`](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py#L73-L74) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Always | Criterion 8 asks for the source, the licence and `not stated` in the update preview | Adds output for projects that set no new key, against the spirit of D47 |
| Only when something is stated | Unchanged output for old packs | Would not meet criterion 8 |

**Trade-off:** more lines on screen, with no change to what is written.

**Revisit when:** criterion 8 changes.

## <a id="d34"></a>📜 D34: What the rule pack preview receives

**Chosen:** `_show` takes the whole `PackPreview` · **Where:** [`src/hscaffold/module/rule/pack/install/install.py:207`](../../../src/hscaffold/module/rule/pack/install/install.py#L207) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ The preview | The whole output stays in one method, as the brief asks | Changes a private signature |
| An extra lines argument | Smaller change | Two sources for one preview |
| Print terms in `_steps` | No signature change | Splits the output |

**Trade-off:** a signature change.

**Revisit when:** nothing foreseen.

## <a id="d35"></a>📜 D35: Updating the READMEs

**Chosen:** new sections and rows in the existing files · **Where:** [`src/hscaffold/extension/registry/README.md:66`](../../../src/hscaffold/extension/registry/README.md#L66), [`src/hscaffold/model/core/config/README.md:812`](../../../src/hscaffold/model/core/config/README.md#L812), [`src/hscaffold/model/README.md:1032`](../../../src/hscaffold/model/README.md#L1032) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ In place | Keeps reviewed content | Less uniform reading order |
| Rewrite from the template | Uniform | Redoes approved text |
| Only the registry README | Less to edit | The models and config would be undocumented (TKT-29) |

**Trade-off:** reading order.

**Revisit when:** a README is rewritten anyway.

## <a id="d36"></a>📜 D36: Documenting the index

**Chosen:** numbered resolution steps and the existing diagram extended · **Where:** [`src/hscaffold/extension/registry/README.md:115`](../../../src/hscaffold/extension/registry/README.md#L115) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend | One diagram covers entry points and data packs | The diagram grows |
| A README for the index folder | Focused | Not in the brief's file list |
| A diagram of the index alone | Simple to read | A second picture to keep in step |

**Trade-off:** a busier diagram.

**Revisit when:** the diagram stops being readable.

## <a id="d37"></a>📜 D37: What the README says about licences

**Chosen:** shown, never enforced · **Where:** [`src/hscaffold/extension/registry/README.md:72`](../../../src/hscaffold/extension/registry/README.md#L72) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ No enforcement | Matches the code and D61 | Needs an edit if that changes |
| Describe a refusal of unlicensed packs | Matched an earlier draft of the specification | The code refuses nothing of the sort |

**Trade-off:** none for this ticket.

**Revisit when:** a licence check is decided.

## <a id="d38"></a>📜 D38: README and code on index entry values

**Chosen:** correct the README: the preview shows the manifest's values, the lock records the licence only, the entry's values are only validated · **Where:** [`src/hscaffold/extension/registry/README.md:72`](../../../src/hscaffold/extension/registry/README.md#L72), [`src/hscaffold/model/README.md:1034`](../../../src/hscaffold/model/README.md#L1034) · **Source:** K18, after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Correct the README | Describes what was built, no new code | Entry licence and homepage are unused |
| Show the entry's values in code | Would use them | No criterion asks for it |

**Trade-off:** fields read by nothing, listed as a follow-up.

**Revisit when:** a criterion asks for the entry's values.

## <a id="d39"></a>📜 D39: The doctor's check in the README

**Chosen:** a warning-only section with its own small flowchart · **Where:** [`src/hscaffold/module/lifecycle/README.md:296`](../../../src/hscaffold/module/lifecycle/README.md#L296) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Own flowchart | Shows the decision order | A few more lines |
| Add to an existing diagram | Fewer diagrams | Buries the order |
| Prose only | Shortest | Buries the order |

**Trade-off:** length.

**Revisit when:** the doctor gets one overall diagram.

## <a id="d40"></a>📜 D40: Name resolution in the rule README

**Chosen:** in step 1, Fetch, and its diagram node · **Where:** [`src/hscaffold/module/rule/README.md:320`](../../../src/hscaffold/module/rule/README.md#L320) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Step 1 | Steps stay numbered as the code runs | The refusal is only found there |
| A separate section | Easy to find | Breaks the step order |
| Only the command line form | Shortest | Omits the refusal |

**Trade-off:** one place to look.

**Revisit when:** resolution grows.

## <a id="d41"></a>📜 D41: Testing `PackIndex` with mappings

**Chosen:** mappings only in the list · **Where:** [`tests/model/extension/registry/source/index/test_index.py:30`](../../../tests/model/extension/registry/source/index/test_index.py#L30) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Mappings | The interface pins mappings only | Instances untested there |
| Also `PackIndexEntry` instances | Covers more | Constrains the implementer beyond the interface |

**Trade-off:** a gap in that test.

**Revisit when:** code builds an index from instances.

## <a id="d42"></a>📜 D42: What model tests assert on errors

**Chosen:** exception classes and the usage exit code · **Where:** [`tests/model/extension/registry/source/index/entry/test_entry.py`](../../../tests/model/extension/registry/source/index/entry/test_entry.py) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Classes | No message the plan does not pin is imposed | Wording unchecked |
| Exact texts, as the pin tests do | Stricter | Fixes wording early |

**Trade-off:** looser wording.

**Revisit when:** messages become a contract.

## <a id="d43"></a>📜 D43: Leaving existing model tests

**Chosen:** only new tests and imports · **Where:** [`tests/model/extension/registry/source/pin/test_pin.py:284`](../../../tests/model/extension/registry/source/pin/test_pin.py#L284) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Add only | Old behaviour stays provably unchanged (D47) | Some repeated structure |
| Extend the parametrised lists | Less repetition | Edits the proof |

**Trade-off:** repetition.

**Revisit when:** the tests are refactored.

## <a id="d44"></a>📜 D44: Asserting `terms()`

**Chosen:** the exact list, one test with all five lines · **Where:** [`tests/model/extension/registry/source/preview/test_preview.py:239`](../../../tests/model/extension/registry/source/preview/test_preview.py#L239) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact list | Pins order and wording | A wording change edits tests |
| Containment | Flexible | Misses order and extra lines |

**Trade-off:** brittleness by design.

**Revisit when:** the wording is translated or reworked.

## <a id="d45"></a>📜 D45: The existing field order test

**Chosen:** append `packs` to the list · **Where:** [`tests/model/core/config/harness/config/test_config.py:342`](../../../tests/model/core/config/harness/config/test_config.py#L342) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Append | The assertion stays exact, nothing is weakened | Edits an existing test, against the brief |
| Leave it for K12 to report | Brief kept | The pinned field cannot coexist with the old list |
| Report K03 blocked | Person decides | Stops the ticket |

**Trade-off:** one edited line.

**Revisit when:** nothing foreseen.

## <a id="d46"></a>📜 D46: Proving an unchanged dump

**Chosen:** exact ordered top-level keys of the minimal dump · **Where:** [`tests/model/core/config/harness/config/test_config.py:707`](../../../tests/model/core/config/harness/config/test_config.py#L707) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Keys | Catches an added or reordered key | Nested values not compared |
| A full literal of every default | Complete | Pins other sections' defaults |
| Assert only `packs` is absent | Small | Misses other changes |

**Trade-off:** nested values.

**Revisit when:** a nested default changes unnoticed.

## <a id="d47"></a>📜 D47: Proving a later index is not read

**Chosen:** make it an unreachable file URL · **Where:** [`tests/extension/registry/source/index/test_index.py:271`](../../../tests/extension/registry/source/index/test_index.py#L271) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Unreachable URL | Real Git, no extra file | Shows only that resolution succeeds |
| A recording repository subclass | Direct proof | A new helper file |
| Inspect log records | No file | Depends on log wording |

**Trade-off:** indirect proof.

**Revisit when:** resolution starts to tolerate unreachable indexes.

## <a id="d48"></a>📜 D48: Proving no Git runs

**Chosen:** inject a repository with a missing executable · **Where:** [`tests/extension/registry/source/index/test_index.py:71`](../../../tests/extension/registry/source/index/test_index.py#L71) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Missing executable | Any Git call raises | Relies on the injectable repository |
| A mock | Direct | `unittest.mock` is not used here |
| An unreachable URL only | Simple | Git would still run |

**Trade-off:** depends on the constructor.

**Revisit when:** the constructor changes.

## <a id="d49"></a>📜 D49: Proving the signature is checked first

**Chosen:** an unsigned index holding bad YAML · **Where:** [`tests/extension/registry/source/index/test_index.py:201`](../../../tests/extension/registry/source/index/test_index.py#L201) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Bad YAML, unsigned | An implementation that loads first fails | Fixes the order |
| Only the unsigned and untrusted refusals | Freer | Order unproven |

**Trade-off:** the order is fixed, as the interface states it.

**Revisit when:** nothing foreseen.

## <a id="d50"></a>📜 D50: Testing `Registry.fetch`

**Chosen:** expect the unsigned index error for a named pack · **Where:** [`tests/extension/registry/test_registry.py:204`](../../../tests/extension/registry/test_registry.py#L204) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Error path | No trust setup, and ignored indexes would raise another error | No successful named fetch through `Registry` |
| Import the source fixture | Asserts the pin's index | Couples two folders |
| Duplicate the signing setup | Full path | Much setup |

**Trade-off:** success is covered on `PackSource` only.

**Revisit when:** `fetch` does more than pass through.

## <a id="d51"></a>📜 D51: Proving the person's Git configuration is used

**Chosen:** a `url.insteadOf` rule to the local repository · **Where:** [`tests/extension/registry/source/test_source.py:571`](../../../tests/extension/registry/source/test_source.py#L571) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `insteadOf` | Real Git, and the configured address is pinned | No credential helper exercised |
| Only refuse a URL with a password | Small | Does not show the configuration is used |
| A local authenticated server | Complete | Heavy to set up |

**Trade-off:** credential helpers are trusted to Git.

**Revisit when:** a private-repository defect appears.

## <a id="d52"></a>📜 D52: Building index files in tests

**Chosen:** `yaml.safe_dump` through private helpers, `LocalSource` for signed repositories · **Where:** [`tests/extension/registry/source/test_source.py:74-80`](../../../tests/extension/registry/source/test_source.py#L74-L80) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers | Correct quoting for any URL, no new file | A longer test class |
| Hand-written YAML | Readable | Quoting errors |
| A builder class | Reusable | A new file |

**Trade-off:** class length.

**Revisit when:** a third class needs the builder.

## <a id="d53"></a>📜 D53: Extra cases for adding by name

**Chosen:** also an unknown name, and both unsigned and untrusted tags · **Where:** [`tests/module/rule/pack/install/test_index.py:95`](../../../tests/module/rule/pack/install/test_index.py#L95), [`tests/module/rule/pack/install/test_index.py:117`](../../../tests/module/rule/pack/install/test_index.py#L117) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Extra cases | Covers a pinned error and a failing verification | More Git-backed tests |
| Only the brief's list | Faster | Leaves both unchecked there |

**Trade-off:** test time.

**Revisit when:** the suite's run time is a problem.

## <a id="d54"></a>📜 D54: Matching wrapped console output

**Chosen:** collapse whitespace before matching · **Where:** [`tests/module/rule/pack/install/test_licence.py:34`](../../../tests/module/rule/pack/install/test_licence.py#L34) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Collapse | Survives wrapping of a long temporary URL | Line layout unchecked |
| Raw lines | Checks layout | Flaky with long paths |

**Trade-off:** layout.

**Revisit when:** the layout matters.

## <a id="d55"></a>📜 D55: Project setup in the rule pack tests

**Chosen:** repeated in each file · **Where:** [`tests/module/rule/pack/install/test_licence.py:19`](../../../tests/module/rule/pack/install/test_licence.py#L19) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Repeat | Folder stays at five Python files | A few duplicated lines |
| A shared `helpers.py` | Written once | Breaks the folder limit |

**Trade-off:** duplication.

**Revisit when:** the folder is split.

## <a id="d56"></a>📜 D56: Asserting the workflow preview

**Chosen:** compare the whole block under a change line · **Where:** [`tests/module/lifecycle/workflow/preview/test_preview.py:90-100`](../../../tests/module/lifecycle/workflow/preview/test_preview.py#L90-L100) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact block | Catches wrong indent, kind, order or extra line | Depends on the badge layout and no wrapping at 120 columns |
| Containment | Robust | Misses those faults |

**Trade-off:** brittleness.

**Revisit when:** the console layout changes.

## <a id="d57"></a>📜 D57: The preview test builder

**Chosen:** a new `an_offer` passing only set values · **Where:** [`tests/module/lifecycle/workflow/preview/test_preview.py:49`](../../../tests/module/lifecycle/workflow/preview/test_preview.py#L49) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ New builder | Existing tests passed before the fields existed | A second builder |
| Add parameters to `a_pin` | One builder | Touches the existing one |

**Trade-off:** two builders.

**Revisit when:** the builders are merged.

## <a id="d58"></a>📜 D58: Extra workflow preview cases

**Chosen:** add the index line, `not stated` on either side, and two changes with their own terms · **Where:** [`tests/module/lifecycle/workflow/preview/test_preview.py:175-209`](../../../tests/module/lifecycle/workflow/preview/test_preview.py#L175-L209) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ More cases | Covers more of the pinned interface | A few more tests |
| The three pin setups of the brief | Smaller | Less covered |

**Trade-off:** none of weight.

**Revisit when:** nothing foreseen.

## <a id="d59"></a>📜 D59: Shared builders of the doctor tests

**Chosen:** fixtures returning callables in `conftest.py` · **Where:** [`tests/module/lifecycle/doctor/withdrawal/conftest.py:51`](../../../tests/module/lifecycle/doctor/withdrawal/conftest.py#L51) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixtures | Shared without a file outside the task | Loose `Callable` types |
| A `helpers.py` | Precise types | Not among the task's files |
| Repeat per file | Independent | Duplication |

**Trade-off:** typing.

**Revisit when:** the folder is edited by a later task.

## <a id="d60"></a>📜 D60: The signing fixture of the doctor tests

**Chosen:** copy `local_source` into the folder's `conftest.py`, as the brief says · **Where:** [`tests/module/lifecycle/doctor/withdrawal/conftest.py:20`](../../../tests/module/lifecycle/doctor/withdrawal/conftest.py#L20) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy | No dependency on another folder's `conftest.py` | Duplicated signing setup |
| Import from [`tests/extension/registry/source/conftest.py`](../../../tests/extension/registry/source/conftest.py) | Written once | Couples the folders |

**Trade-off:** duplication.

**Revisit when:** a shared signing helper is made.

## <a id="d61"></a>📜 D61: Asserting the doctor's index warnings

**Chosen:** one WARN on `packs.index` with a fix, exact texts only for an unreadable lock · **Where:** [`tests/module/lifecycle/doctor/withdrawal/test_withdrawal.py:37`](../../../tests/module/lifecycle/doctor/withdrawal/test_withdrawal.py#L37) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Loose for index errors | Not tied to temporary clone paths, and the reader tests cover them | Texts unchecked here |
| Read the index in the test and compare | Exact | Depends on the reader and its paths |

**Trade-off:** looser assertions.

**Revisit when:** the warning text becomes a contract.

## <a id="d62"></a>📜 D62: Proving today's report is unchanged

**Chosen:** compare a healthy project's output before and after adding a pin with an index, with no `packs.index` · **Where:** [`tests/module/lifecycle/doctor/withdrawal/test_section.py:76`](../../../tests/module/lifecycle/doctor/withdrawal/test_section.py#L76) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Before and after | Survives unrelated report changes | Does not freeze the text |
| A fixed expected report | Exact | Breaks on any change |

**Trade-off:** no frozen text.

**Revisit when:** the report gets a snapshot test.

## <a id="d63"></a>📜 D63: Typing test values that hold `None`

**Chosen:** annotate the dictionary in the match test, and widen the `Values` alias so a pin mapping may hold `licence: None` · **Where:** [`tests/model/extension/registry/source/index/match/test_match.py:46`](../../../tests/model/extension/registry/source/index/match/test_match.py#L46), [`tests/model/extension/registry/source/preview/test_preview.py:37`](../../../tests/model/extension/registry/source/preview/test_preview.py#L37) · **Source:** K01, K02, their fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate and widen | States the types used, suppresses no check | Longer annotations |
| Build the dictionary in one expression | Shorter | Changes the test's shape |
| `# type: ignore` | Smallest | Suppresses a check |
| `PackPin.model_validate` in the licence test (K02's first fix) | Leaves the alias alone | Hands the preview an instance rather than a mapping. The final code widens the alias instead |
| Leave the `licence` key out when `None` | No alias change | No longer tests an explicit `None` |

**Trade-off:** verbosity.

**Revisit when:** the test values get a typed builder.

## 🧐 Assumptions behind the choices

None.
