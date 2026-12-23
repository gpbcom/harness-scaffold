# 🎫 T3.27: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A pack is fetched at a version, checked and previewed, and nothing is written before the person confirms ([TICKET.md](TICKET.md), criteria 1, 2 and 4, BR-F3-08).
- The engine runs no code of a pack, and no credential reaches the lock or a log ([TICKET.md](TICKET.md), criterion 11, REQ-T08-03).
- The same pin installed twice gives the same bytes and hash, and a failed write leaves the lock listing only what is in the store ([TICKET.md](TICKET.md), criteria 8 and 10, the reliability budget).
- The specifications name no signature scheme and no word list for BR-F5-13 ([PLAN.md](PLAN.md), Assumptions).
- [`AGENT.md`](../../../AGENT.md) rules: one class per file, one folder per entity, no `@classmethod`, a logger per class, similar logic written once (D36). Git runs through the existing `GitCommandFactory`.
- `Registry.kinds()` keeps its four members so the existing tests pass unchanged (D47).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | What the pack signature is | A signed Git tag, verified by the person's own Git trust | A signature checked against a key the engine stores | The trust is the person's Git configuration, not the engine's |
| [📜 D2](#d2) | How a symbolic link in a pack is handled | Refuse every link | Resolve each link and check where it lands | A pack with a harmless internal link is refused |
| [📜 D3](#d3) | Where the pin is kept | The lock `hscaffold.lock` | A `packs` key of `harness.yaml` | The pin is not in the config the person edits |
| [📜 D4](#d4) | How the store swaps a pack | Copy aside, move, then write the lock, with a rollback | Write the lock first, then the folder | One version per pack, and a rollback re-fetches |
| [📜 D5](#d5) | What the content hash covers | Sorted paths, sizes and bytes, `.git` left out | The Git commit id | The hash is the engine's own, not Git's |
| [📜 D6](#d6) | How a workflow pack's neutrality is checked | Whole words from a data file, workflow packs only | Words hard-coded in Python, or every kind | The list is a proposal and may miss a vendor |
| [📜 D7](#d7) | Where the pack source is reached | `Registry` takes a `PackSource` and gets `pins()` and `fetch()` | Adding the pack kinds to `Registry.kinds()` | Pack kinds stay apart from entry-point kinds |
| [📜 D8](#d8) | How a pack with a credential in its source is treated | Refuse before Git runs | Strip it, or let Git fail | The person must remove it from the URL |

## <a id="d1"></a>📜 D1: What the pack signature is

**Chosen:** the version is a signed Git tag, checked with `git verify-tag --raw`. A bad signature is refused and named, an unsigned or lightweight tag is `unsigned` · **Where:** [`src/hscaffold/registry/source/git/signature.py:112-142`](../../../src/hscaffold/registry/source/git/signature.py#L112-L142) · **Source:** read from [PLAN.md](PLAN.md), flagged for the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Signed tag, Git's own trust | No new dependency, so [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock) stay unchanged. The person's keyring or allowed-signers file is used. The tests sign with `ssh-keygen` on the three systems | The engine does not choose the keys: a tag Git does not trust is refused |
| A signature checked against a key the engine keeps | The engine would own the trust | Needs a key store and a new dependency. E-F3-04 shows `ed25519:...` only as an example |

**Trade-off:** the engine delegates trust to Git, for no new dependency and no key store.

**Revisit when:** the specifications name a scheme, or a key store is built.

## <a id="d2"></a>📜 D2: How a symbolic link in a pack is handled

**Chosen:** `ContentDigest.files` refuses every symbolic link, naming it, before it follows it · **Where:** [`src/hscaffold/registry/source/digest/digest.py:59-64`](../../../src/hscaffold/registry/source/digest/digest.py#L59-L64) · **Source:** the review, accepted as an assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse every link | One function lists files for the hash, the preview, the neutrality scan, the store copy and the lock check, so a link to `~/.ssh/...` is never read, hashed or copied. The hash no longer depends on the machine | A pack with a link that stays inside the checkout is refused |
| Resolve each link and check where it lands | Keeps harmless internal links | More code in the one function every path uses. Not asked for by a specification |

**Trade-off:** a pack holds regular files only (TKT-8, conservative choice).

**Revisit when:** a real pack needs an internal link.

## <a id="d3"></a>📜 D3: Where the pin is kept

**Chosen:** the lock `hscaffold.lock`, written by a temporary file then a move · **Where:** [`src/hscaffold/registry/source/lock/file.py:120-135`](../../../src/hscaffold/registry/source/lock/file.py#L120-L135) · **Source:** read from [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ The lock file | E-F3-04 states it. Keeps the ticket inside its paths | The `packs` key of `harness.yaml` is not written |
| A `packs` key in `harness.yaml` | One file for the person | Changes the `harness.yaml` schema (I-T01-02), outside the ticket's paths |

**Trade-off:** the `hscaffold pack` command's ticket decides the config key.

**Revisit when:** that ticket builds the command.

## <a id="d4"></a>📜 D4: How the store swaps a pack

**Chosen:** copy into a fresh folder, move the old one aside, move the new one in, call `_commit` (re-hash, write the lock), then delete the old one. Any failure puts the old folder back · **Where:** [`src/hscaffold/registry/source/store/store.py:111-154`](../../../src/hscaffold/registry/source/store/store.py#L111-L154), [`src/hscaffold/registry/source/source.py:159-176`](../../../src/hscaffold/registry/source/source.py#L159-L176) · **Source:** read from [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Swap, then lock, with a rollback | A failed write leaves the lock listing only what is in the store (criterion 10). The swap stays on one file system because the temporary folder is below `.hscaffold/` | The store holds one version per pack |
| Write the lock first | Simpler | A failure after it would list a pack the store lacks |

**Trade-off:** a rollback to the previous pin re-fetches it, which gives the same bytes and hash (criterion 9).

**Revisit when:** a pack is too large to fetch again.

## <a id="d5"></a>📜 D5: What the content hash covers

**Chosen:** SHA-256 over each file's path, size and bytes in sorted order, `.git` left out · **Where:** [`src/hscaffold/registry/source/digest/digest.py:70-94`](../../../src/hscaffold/registry/source/digest/digest.py#L70-L94) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Hash of the files | The same value is re-checked on the stored copy, so `pinned()` finds a changed store | The engine computes it itself |
| The Git commit id | Free | Not checkable on the stored copy, which has no `.git` |

**Trade-off:** the hash is read and computed again at preview, install and `pinned()`.

**Revisit when:** the cost of re-hashing matters for large packs. No measurement was made.

## <a id="d6"></a>📜 D6: How a workflow pack's neutrality is checked

**Chosen:** whole-word, case-insensitive matches of the words in `vendor.yaml`, for workflow packs only · **Where:** [`src/hscaffold/registry/source/neutral/check.py:91-127`](../../../src/hscaffold/registry/source/neutral/check.py#L91-L127), [`src/hscaffold/registry/source/neutral/vendor.yaml`](../../../src/hscaffold/registry/source/neutral/vendor.yaml) · **Source:** read from [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Data file, workflow packs | Data is not hard-coded in Python ([`AGENT.md`](../../../AGENT.md)). BR-F5-13 concerns workflow packs. A rule pack may name a tool (tested) | BR-F5-13 gives no list, so the words are a proposal |
| Words in Python, or every kind | Simpler, or stricter | Breaks the data rule, or refuses legitimate rule packs |

**Trade-off:** a vendor missing from the list passes.

**Revisit when:** the owner confirms or extends the list.

## <a id="d7"></a>📜 D7: Where the pack source is reached

**Chosen:** `Registry` takes a `packs` argument and offers `pins()` and `async fetch()`. `PackKind` is its own enum · **Where:** [`src/hscaffold/registry/registry.py:240-263`](../../../src/hscaffold/registry/registry.py#L240-L263), [`src/hscaffold/model/registry/source/enums.py:8`](../../../src/hscaffold/model/registry/source/enums.py#L8) · **Source:** read from [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate enum and two methods | The existing registry tests pass unchanged (D47) | I-T01-03 proposes the three kinds in `kinds()`, so the interface is partly met |
| Add the kinds to `RegistryKind` | Matches I-T01-03 | Changes `kinds()` and the entry-point groups |

**Trade-off:** pack kinds and plug-in kinds are two lists.

**Revisit when:** I-T01-03 stops being Proposed.

## <a id="d8"></a>📜 D8: A source that holds a credential

**Chosen:** refuse before Git runs, without quoting the value · **Where:** [`src/hscaffold/registry/source/source.py:97-117`](../../../src/hscaffold/registry/source/source.py#L97-L117) · **Source:** read from [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | Nothing can reach the lock or a log (REQ-T08-03). `ssh://git@host` and `git@host:path` stay valid | The person edits the URL |
| Strip the credential and go on | Friendlier | Silently changes what the person typed, and the value was already handled |

**Trade-off:** one extra step for the person, for no leak.

**Revisit when:** a Git host needs a user name in an `https` URL.

## 🧐 Assumptions behind the choices

- Every symbolic link is refused, including one that stays inside the checkout, because a pack holds regular files only: supports [D2](#d2).
- The signature scheme, the manifest name, the lock name and the vendor word list are proposals of the plan, to be confirmed by the owner: support [D1](#d1), [D3](#d3) and [D6](#d6).
