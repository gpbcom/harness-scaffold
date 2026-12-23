# 🎫 T0.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Plain output has no colour code, no cursor movement and no redrawn bar, and wraps down to 40 columns without breaking an icon from its word ([TICKET.md](TICKET.md)).
- Layout rules: one class per file, at most five files per folder, one folder per entity ([`AGENT.md`](../../../AGENT.md)).
- The theme and icons are held only in the kit ([`test_theme_ownership.py`](../../../tests/terminal/themes/test_theme_ownership.py)).
- Rich-mode snapshots are compared as text ([`test_screen_snapshots.py`](../../../tests/terminal/screens/test_screen_snapshots.py)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Keeping a badge on one line with its word | `keep` argument and a glue character in `LineWrapper` | Glue it in `ProgressTracker` | One more argument, and U+E000 must never be in the input |
| [📜 D2](#d2) | Glue character | Private-use U+E000 | Non-breaking space | A reserved character in the input is unsupported |
| [📜 D3](#d3) | Carriage return in the snapshot check | Treated as a line break | Strip it, drop the rich width check | Redraw frames are no longer glued together |
| [📜 D4](#d4) | Checkbox prefixes in the marker check | Removed by a narrow regex | Skip the multiple-choice screen | A regex to maintain |
| [📜 D5](#d5) | Marker check strictness | One space between marker and word, plus a 40-column test | Keep the loosened regex | Tests fail if a marker is separated from its word |
| [📜 D6](#d6) | Terminal README shape | One tree entry per sub-folder, behaviour read from the code | List every file | Files are not named in the tree |
| [📜 D7](#d7) | Package README graph | Prose only; graph left to integration | Redraw it here | `readmes.py check` reports it stale until then |
| [📜 D8](#d8) | README claims on progress and prompts | Reworded to match the code | Keep them and wait for a code change | Revisit if a total check is added |

## <a id="d1"></a>📜 D1: Keeping a badge on one line with its word

**Chosen:** `keep` argument of `LineWrapper.wrap` · **Where:** [`line_wrapper.py:35`](../../../src/hscaffold/terminal/lines/line_wrapper.py#L35) · **Source:** FIX task, after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ `keep` in the wrapper | The wrapper owns the logic, so any caller can use it | A new argument on `wrap` |
| Glue in `ProgressTracker` and restore after wrapping | No change to the wrapper | Each caller would repeat it |

**Trade-off:** the wrapper's interface grows by one optional argument.

**Revisit when:** `Console.line` also needs the guarantee; the review suggests passing `keep=badge` there.

## <a id="d2"></a>📜 D2: Glue character

**Chosen:** U+E000 · **Where:** [`line_wrapper.py:47`](../../../src/hscaffold/terminal/lines/line_wrapper.py#L47) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ Private-use U+E000 | One column wide, so `cell_width` stays correct | Must not occur in the input |
| Non-breaking space | Standard character | `str.split()` treats it as whitespace, so it would still break |

**Trade-off:** one reserved character.

**Revisit when:** input may carry private-use characters. The review asks for a `Notes:` bullet.

## <a id="d3"></a>📜 D3: Carriage return in the snapshot check

**Chosen:** a CR is a line break · **Where:** [`test_screen_snapshots.py:138`](../../../tests/terminal/screens/test_screen_snapshots.py#L138) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ CR as a line break | Each redrawn frame is checked as its own line, so the width check stays meaningful | Frames are no longer glued |
| Strip CR, drop the rich width check | Simpler | Loses the width check on progress |
| Parse each frame separately | Exact | More code (no reason given for rejecting it beyond this) |

**Trade-off:** frames are checked one by one.

**Revisit when:** the redraw format changes.

## <a id="d4"></a>📜 D4: Checkbox prefixes in the marker check

**Chosen:** a narrow regex removes numbered checkbox prefixes · **Where:** [`test_screen_snapshots.py:222`](../../../tests/terminal/screens/test_screen_snapshots.py#L222) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow regex | The check stays on every other marker, including `[!] warning` | The `[x]` checkbox clashes textually with the FAILED marker, so the regex must be kept in step |
| Change the kit's glyph | Removes the clash | Source was off limits to that task |
| Skip the screen | Simple | Loses coverage of that screen |

**Trade-off:** one regex to maintain.

**Revisit when:** the checkbox glyph changes.

## <a id="d5"></a>📜 D5: Marker check strictness

**Chosen:** exactly one space, plus a parametrised 40-column test, rich and plain · **Where:** [`test_screen_snapshots.py:222`](../../../tests/terminal/screens/test_screen_snapshots.py#L222), [`test_progress_tracker.py`](../../../tests/terminal/progress/test_progress_tracker.py) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ Strict | Fails when a marker is split from its word, as the review found | Less tolerant of layout changes |
| Keep the loosened regex | Fewer failures | Let the split through in round 1 |

**Trade-off:** stricter tests.

**Revisit when:** a screen legitimately puts two spaces after a marker.

## <a id="d6"></a>📜 D6: Terminal README shape

**Chosen:** one tree entry per sub-folder · **Where:** [`README.md`](../../../src/hscaffold/terminal/README.md) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Folder level | Short and stable as files move | Files are not named in the tree |
| Every file | Complete | Goes stale on each move |
| Public classes only | Short | Leaves the tree at folder level only |

**Trade-off:** less detail in the tree.

**Revisit when:** the kit grows past a page.

## <a id="d7"></a>📜 D7: Package README graph

**Chosen:** update the prose of [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) only · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose only | The container graph is redrawn at integration (TKT-29) | The check reports it stale until then |
| Redraw here | Check passes at once | Not this task's remit |
| Leave unchanged | Nothing to do | README would not mention the kit |

**Trade-off:** a stale graph for a while.

**Revisit when:** integration redraws the graph.

## <a id="d8"></a>📜 D8: README claims about progress and prompts

**Chosen:** reword to the code · **Where:** [`README.md:122-132`](../../../src/hscaffold/terminal/README.md#L122-L132) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword: no "advanced past its total" claim; `ChoicePrompt` typed by value, only `MultipleChoicePrompt` numbered | The README matches the code | Two prompts now read differently |
| Describe a total check K16 would add | Anticipates | Not in the code |
| Keep the claim and wait | None | A false claim meanwhile |

**Trade-off:** none to the code.

**Revisit when:** a total check is added to [`progress_tracker.py`](../../../src/hscaffold/terminal/progress/progress_tracker.py).

## 🧐 Assumptions behind the choices

None.
