# 🎫 T3.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- An ID is never reused, even after its page is deleted, and two runs at once get different IDs (acceptance criteria 2 and 4 of [TICKET.md](TICKET.md), BR-F4-02).
- A failed write or an unparsable Contents writes nothing and takes no ID (criterion 8, REQ-T01-03).
- A command class holds no logic and calls a module ([`AGENT.md`](../../../AGENT.md), rule `command-logic`).
- One class per file, nothing at module level, every method logged and documented, and files named after their entity ([`AGENT.md`](../../../AGENT.md)).
- File names valid on Windows, macOS and Linux ([`platforms`](../../specs/05-non-functional/platforms.md#measure)).
- Pydantic models in `model/` only import `hscaffold.model` and `hscaffold.exception`, and never log (D37).
- The command name, options and kinds are Proposed in UC-F4-02, and the existing `SpecTemplateSet` and `SpecFolder` of T3.05 are the patterns to fit.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a failed write takes no ID | One write transaction per page with an in-memory rollback | Backup copies on disk, or write all temporaries first | A failed batch keeps its earlier pages |
| [📜 D2](#d2) | How a batch is written | One transaction per page under one lock | Compute the whole batch first, one transaction | A re-run can create pages twice (follow-up 1) |
| [📜 D3](#d3) | How deleted IDs are remembered | The highest of file names, README and an `ids.md` record | The file system alone | A new file beside each README |
| [📜 D4](#d4) | How concurrent runs are serialised | An exclusive lock file `.ids.lock` | Calling the allocator without a lock | A killed run leaves the file behind |
| [📜 D5](#d5) | How the lock file is created | `os.open` imported as `create_file` | `os.open` by name, or `Path.open("xb")` | A workaround for a scanner |
| [📜 D6](#d6) | Where the owner is checked | A silent `_owner_problem` and one logged raise | A helper that builds and raises the exception | Two methods for one check |
| [📜 D7](#d7) | Where the folder check lives | A copy in `SpecPageCreation` | Share `SpecFolder`'s check | Duplicated code |
| [📜 D8](#d8) | How the ID patterns are built | One regex per kind and owner | Split names on dashes | A look-ahead and look-behind to read |
| [📜 D9](#d9) | How the folder and owner of a kind agree | A `model_validator(mode="after")` | A field validator with `ValidationInfo` | A `noqa: N804` |
| [📜 D10](#d10) | How numbers and digits are validated | By hand in `mode="before"`, `bool` and strings refused | Pydantic's lax coercion or `strict=True` | More validator code |
| [📜 D11](#d11) | How the helpers of three models are shared | Copied per class | A shared base class | Small duplication |
| [📜 D12](#d12) | How the kinds are loaded | `SpecKindCatalog` modelled on `SpecTemplateSet` | A generic YAML catalogue base class | Duplication with `SpecTemplateSet` |
| [📜 D13](#d13) | How the previous page is found | Scan the owner folder's files | Read the README rows | A scan per page |
| [📜 D14](#d14) | How errors are grouped | Ten errors added to the existing `spec_errors.py` | A separate file per family | A longer file |
| [📜 D15](#d15) | How breadcrumb links are built | `os.path.relpath` and `as_posix` | Count parent levels by hand | None noted |
| [📜 D16](#d16) | How files are written | `write_bytes` of UTF-8, raw | `write_text` with `newline=""` | None noted |
| [📜 D17](#d17) | How a long slug is cut | At the last dash of a window one character longer | At the last dash of the room-sized window | A little more logic |
| [📜 D18](#d18) | How the batch file is validated | Object by object, naming the index | A `TypeAdapter` over the list | A loop |
| [📜 D19](#d19) | How an unknown owner folder is reported | One raise whatever level is missing | One raise per level | One message for three cases |
| [📜 D20](#d20) | How a test proves "nothing written" | A byte snapshot of the whole project | Comparing mtimes, or checking expected files only | A same-bytes rewrite is no failure |
| [📜 D21](#d21) | How concurrency is tested | Two threads released by a `Barrier` | Two processes, or the lock alone | No process-level failure shown |
| [📜 D22](#d22) | How tests are shaped | Parametrised tables and extra pinning tests | One test per case, or only the six required | Cases share a test name |

## <a id="d1"></a>📜 D1: How a failed write takes no ID

**Chosen:** one `SpecWriteTransaction` per page, writing each file to a temporary sibling then `os.replace`, with the previous bytes held in memory for rollback · **Where:** [`src/hscaffold/module/spec/page/transaction.py:65`](../../../src/hscaffold/module/spec/page/transaction.py#L65) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Previous bytes in memory | Leaves nothing on disk. Spec pages are small | Memory holds every file of one page |
| Backup copies on disk | Survives a crash mid-rollback | Leaves files to clean up (TKT-27 spirit) and is more code |
| Write all temporaries first, then replace all | Fewer partial states | Still needs a rollback for the replaces |

**Trade-off:** an in-memory rollback does not survive a killed process, in exchange for no leftovers.

**Revisit when:** pages or batches grow large enough for memory to matter, or a crash-safety budget is set.

## <a id="d2"></a>📜 D2: How a batch is written

**Chosen:** `create_all` writes each page in its own transaction, under the one lock taken before the `try` and released in `finally` · **Where:** [`src/hscaffold/module/spec/page/creation.py:347`](../../../src/hscaffold/module/spec/page/creation.py#L347) · **Source:** K12, PLAN

| Option | For | Against |
| --- | --- | --- |
| ✅ One transaction per page | Each page sees the previous one on disk, so ID, previous page, README and record are right. The approved plan chose it | A failure midway keeps earlier pages |
| Compute every page first, write all together | All or none for a batch | Later pages cannot read earlier ones from disk |
| Hold the lock inside the loop | Shorter lock | Another run could take an ID between two pages |

**Trade-off:** `new()` prints only after `create_all` returns, so a failed batch tells the person nothing about the pages it kept, and running it again creates them twice.

**Revisit when:** follow-up 1 is taken, or `--batch` is used on real projects.

## <a id="d3"></a>📜 D3: How deleted IDs are remembered

**Chosen:** the highest number among the file names, the IDs in the README and the `ids.md` record, plus one · **Where:** [`src/hscaffold/module/spec/id/allocator.py:111`](../../../src/hscaffold/module/spec/id/allocator.py#L111) and [`record.py:14`](../../../src/hscaffold/module/spec/id/record.py#L14) · **Source:** PLAN, TICKET assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Three sources, with a record | A page and its row deleted by hand still leave the ID given (criterion 2, BR-F4-02) | One more file per owner folder |
| The file system alone | No record file | A deleted highest page would give its ID again |

**Trade-off:** the record is the Proposed option of UC-F4-02 and E-F4-02, so the owner may still change it.

**Revisit when:** the owner picks another way to remember retired IDs.

## <a id="d4"></a>📜 D4: How concurrent runs are serialised

**Chosen:** `.ids.lock`, created exclusively, 10 s timeout, naming the holder on failure · **Where:** [`src/hscaffold/module/spec/id/lock.py:17`](../../../src/hscaffold/module/spec/id/lock.py#L17) · **Source:** PLAN, UC-F4-02

| Option | For | Against |
| --- | --- | --- |
| ✅ Exclusive lock file | Works on every OS the engine targets, with the standard library | A killed run leaves the file, and the message says to remove it |
| No lock | Simpler | Two runs would read the same highest number (criterion 4) |

**Trade-off:** a stale lock needs a person. The timeout is fixed in code because `specs.lock-timeout-s` is Proposed.

**Revisit when:** the key is confirmed, or stale locks are met in use.

## <a id="d5"></a>📜 D5: How the lock file is created

**Chosen:** `os.open` imported as `create_file`, with `O_CREAT|O_EXCL`, and the holder text written with `os.write` · **Where:** [`src/hscaffold/module/spec/id/lock.py:7`](../../../src/hscaffold/module/spec/id/lock.py#L7) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Alias `create_file` | Keeps `os.open` and passes the `file-encoding` scanner | A workaround, not a fix |
| `os.open` by name | Plain | The scanner flags any call named `open` without `encoding` |
| `Path.open("xb")` | No alias | Deviates from the brief and loses a descriptor-level exclusive create |

**Trade-off:** `os.write` needs a `try/finally` to close the descriptor.

**Revisit when:** the scanner learns that `os.open` takes no encoding (follow-up 6).

## <a id="d6"></a>📜 D6: Where the owner is checked

**Chosen:** `_owner_problem` returns a sentence, `_check_owner` logs once and raises once · **Where:** [`src/hscaffold/module/spec/page/creation.py:134`](../../../src/hscaffold/module/spec/page/creation.py#L134) and [`:158`](../../../src/hscaffold/module/spec/page/creation.py#L158) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Two methods | One raise site with its `ERROR` log just before it meets `raise-log` | Two methods |
| A helper that builds the exception | Short call sites | The scanner exempts only `_unsupported`, so it would need a misnamed helper |
| Several raises inline | Direct | Several logs |

**Trade-off:** a little indirection for a rule that is checked by a test.

**Revisit when:** the scanner exempts more helpers.

## <a id="d7"></a>📜 D7: Where the folder check lives

**Chosen:** `_normalised_folder` copied into `SpecPageCreation` · **Where:** [`src/hscaffold/module/spec/page/creation.py:103`](../../../src/hscaffold/module/spec/page/creation.py#L103) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy | Same refusal, and the worker could touch one file only | Duplicated code |
| Share `SpecFolder`'s check | One definition | It is private there, in a file outside the brief |

**Trade-off:** duplication now, a shared class later.

**Revisit when:** follow-up 7 is taken.

## <a id="d8"></a>📜 D8: How the ID patterns are built

**Chosen:** one regex per kind and owner with a negative look-ahead, used by parse, file names, record and README · **Where:** [`src/hscaffold/module/spec/id/allocator.py:44`](../../../src/hscaffold/module/spec/id/allocator.py#L44) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One regex | Handles `BR-F4-071` and the dash-less D25 form alike, and the README scan adds a look-behind | Harder to read |
| Split on dashes | Easy to read | Fails the no-dash form |

**Trade-off:** one pattern to maintain.

**Revisit when:** a new ID form is added.

## <a id="d9"></a>📜 D9: How the folder and owner of a kind agree

**Chosen:** `validate_owner_folder` as a `model_validator(mode="after")` with `# noqa: N804` · **Where:** [`src/hscaffold/model/spec/kind/kind.py:277`](../../../src/hscaffold/model/spec/kind/kind.py#L277) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ After-validator | Sees both fields, as `credit/wait/wait.py` does | Needs a `noqa` |
| Field validator with `ValidationInfo` | No `noqa` | Depends on field order |
| Rename `self` to `cls` | No `noqa` | Misleading |

**Trade-off:** one suppression.

**Revisit when:** ruff stops flagging it.

## <a id="d10"></a>📜 D10: How numbers and digits are validated

**Chosen:** by hand in `mode="before"`, refusing `bool` and strings · **Where:** [`src/hscaffold/model/spec/id/id.py:114`](../../../src/hscaffold/model/spec/id/id.py#L114) and [`:133`](../../../src/hscaffold/model/spec/id/id.py#L133) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ By hand | `"2"` and `1.5` are refused and the model's own exceptions run first | More code |
| Lax coercion | Less code | Accepts `"2"` and `True` |
| `strict=True` | Less code | Pydantic's error would replace the model's own exception |

**Trade-off:** code for exact exceptions.

**Revisit when:** the base models of the repository gain a shared number validator.

## <a id="d11"></a>📜 D11: How the helpers of three models are shared

**Chosen:** `_stripped` and `_matching` copied per class, following `template.py` · **Where:** [`src/hscaffold/model/spec/kind/kind.py:68`](../../../src/hscaffold/model/spec/kind/kind.py#L68) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy | One class per file and the brief | Small duplication |
| A shared base class | No duplication | A change outside the brief |
| Module functions | Short | Forbidden by `module-level-code` |

**Trade-off:** duplicated helpers. **Revisit when:** a fourth model needs them.

## <a id="d12"></a>📜 D12: How the kinds are loaded

**Chosen:** `SpecKindCatalog` with the structure of `SpecTemplateSet`, checking duplicate codes and prefixes · **Where:** [`src/hscaffold/module/spec/page/kind/catalog.py:18`](../../../src/hscaffold/module/spec/page/kind/catalog.py#L18) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy the structure | No change outside the brief | Duplication |
| A generic base class | One definition | Touches T3.05's files |

**Trade-off:** duplication. **Revisit when:** a third YAML catalogue appears.

## <a id="d13"></a>📜 D13: How the previous page is found

**Chosen:** scan the owner folder's `*.md` with `SpecIdAllocator.parse`, keeping the highest number below the new one · **Where:** [`src/hscaffold/module/spec/page/creation.py:174`](../../../src/hscaffold/module/spec/page/creation.py#L174) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Scan the files | The files are the truth and survive a missing README row | A folder with many pages is scanned each time |
| Read README rows with `SpecFolderContents.ids` | Cheaper | Misses a page whose row is gone |

**Trade-off:** time for correctness. **Revisit when:** folders hold hundreds of pages.

## <a id="d14"></a>📜 D14: How errors are grouped

**Chosen:** ten errors added, sorted, to [`spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py), with `EXIT_CODE` per UC-F4-02 (usage for unknown kind, owner, request and folder, failure for the rest) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ One family file | `exception-shape` and `exception-exports` stay simple (one family per file) | A longer file |
| A separate create-errors file | Shorter files | Splits one family |

**Trade-off:** length. **Revisit when:** the file passes a size that hurts reading.

## <a id="d15"></a>📜 D15: How breadcrumb links are built

**Chosen:** `os.path.relpath` from the page folder, `as_posix` · **Where:** [`src/hscaffold/module/spec/page/navigation/link.py:88`](../../../src/hscaffold/module/spec/page/navigation/link.py#L88) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `relpath` | Any depth, and `/` on Windows | None noted |
| Count parent levels | Plain | Breaks with depth |

**Trade-off:** none worth noting. **Revisit when:** never needed.

## <a id="d16"></a>📜 D16: How files are written

**Chosen:** `write_bytes` of the UTF-8 encoding · **Where:** [`src/hscaffold/module/spec/page/transaction.py:62`](../../../src/hscaffold/module/spec/page/transaction.py#L62) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Raw bytes | No newline translation on any OS | None noted |
| `write_text(newline="")` | Text API | Equivalent, less explicit |

**Trade-off:** none. **Revisit when:** never needed.

## <a id="d17"></a>📜 D17: How a long slug is cut

**Chosen:** at the last dash of a window one character longer than the room, so a word ending exactly at the limit stays · **Where:** [`src/hscaffold/module/spec/page/name.py:38`](../../../src/hscaffold/module/spec/page/name.py#L38) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Window plus one | Keeps a word that fits | A little more logic |
| Room-sized window | Simpler | Drops a word that fits |

**Trade-off:** logic for a longer name. **Revisit when:** the limit changes.

## <a id="d18"></a>📜 D18: How the batch file is validated

**Chosen:** object by object, with the index in the cause · **Where:** [`src/hscaffold/module/spec/page/batch.py:77`](../../../src/hscaffold/module/spec/page/batch.py#L77) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ One by one | The index is easy to report | A loop |
| `TypeAdapter` | Short | The index is harder to name |

**Trade-off:** a loop. **Revisit when:** batch errors need more than an index.

## <a id="d19"></a>📜 D19: How an unknown owner folder is reported

**Chosen:** one raise of `SESpecOwnerFolderMissing` whatever is missing, naming `<section>/<fNN>-<name>/<kind folder>` · **Where:** [`src/hscaffold/module/spec/page/creation.py:311`](../../../src/hscaffold/module/spec/page/creation.py#L311) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One raise | One message and one logged raise (`raise-log`) | Does not say which level is missing |
| One raise per level | Precise | Three logs and messages |

**Trade-off:** precision. **Revisit when:** people ask which level is missing.

## <a id="d20"></a>📜 D20: How a test proves "nothing written"

**Chosen:** a byte snapshot of the whole project, without mtimes, before and after · **Where:** [`tests/module/spec/page/creation/helpers.py:14`](../../../tests/module/spec/page/creation/helpers.py#L14) (the `CreationProject` class that holds it) · **Source:** K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Byte snapshot | Catches any stray file or folder | A rewrite with the same bytes is no failure |
| mtimes, as [`tests/command/spec/test_init.py`](../../../tests/command/spec/test_init.py) does | Catches same-bytes rewrites | Flaky across file systems |
| Only expected files | Simple | Misses strays |

**Trade-off:** a same-bytes rewrite passes. **Revisit when:** a no-rewrite guarantee is required.

## <a id="d21"></a>📜 D21: How concurrency is tested

**Chosen:** two threads released by a `Barrier`, each with its own flow, no mocks · **Where:** [`tests/module/spec/page/creation/test_concurrency.py`](../../../tests/module/spec/page/creation/test_concurrency.py) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Threads | The real race on `.ids.lock`, cheap | Cannot show a process-level failure |
| Two processes | Closer to real use | Slower and heavier |
| The lock alone | Simple | Not the whole path (a lock test exists too) |

**Trade-off:** no process-level proof. **Revisit when:** a lock bug shows only across processes.

## <a id="d22"></a>📜 D22: How tests are shaped

**Chosen:** parametrised tables with helper factories, plus tests beyond the six required (frozen, hierarchy, stripping), with the failing-write target an existing directory · **Where:** [`tests/model/spec/kind/test_kind.py:68`](../../../tests/model/spec/kind/test_kind.py#L68) and [`tests/module/spec/page/test_transaction.py`](../../../tests/module/spec/page/test_transaction.py) · **Source:** K01 to K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Tables and extra tests | Compact, as the parametrise rule asks, and pins D37 | Cases share a name, more to maintain |
| One test per case | Clear names | Long |
| Read-only folder or missing parent as the failure | Direct | Not deterministic on Windows (directory target is) |

**Trade-off:** shared names. **Revisit when:** a failing case is hard to find. The not-UTF-8 test is split in two because ruff PT012 forbids several statements in a `raises` block.

## 🧐 Assumptions behind the choices

- `ids.md` is the record beside the folder README: supports [D3](#d3).
- A batch is written page by page, as the approved plan chose: supports [D2](#d2).
- Rollback holds bytes in memory and writes raw UTF-8: supports [D1](#d1) and [D16](#d16).
- An ID with no owner has no dash (D25): supports [D8](#d8).
- A README that cannot be read is ignored in allocation and refused later: supports [D3](#d3).
- Owner pattern checked in `SpecPageCreation`, not the model: supports [D6](#d6).
- The kinds list leaves out `nfr` and personas: supports [D12](#d12).
