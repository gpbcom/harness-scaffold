# Graph Report - packaging

## Corpus Check
- 3 files · ~703 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 41 nodes · 46 edges · 10 communities (0 shown, 10 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RegistryListingEntry
- FreezeSetup

## God Nodes (most connected - your core abstractions)
1. `FreezeSetup` - 7 edges
2. `RegistryListingEntry` - 6 edges
3. `cx_Freeze set-up that freezes ``hscaffold`` into a build that needs no Python.…` - 1 edges
4. `Create the set-up. Args: root (Optional[Path]): Repository root, found from…` - 1 edges
5. `Find the dist-info folder of the distribution. Returns: List[Tuple[str, str]]:…` - 1 edges
6. `Build the ``build_exe`` options. Returns: Dict[str, Union[str, bool, List[str],…` - 1 edges
7. `Build the two executables. Returns: List[Executable]: The program ``hscaffold``…` - 1 edges
8. `Freeze the programs into the build folder. Notes: - cx_Freeze's errors…` - 1 edges
9. `Entry script of the frozen build that lists what the registry finds.…` - 1 edges
10. `Create the entry. Args: registry (Optional[Registry]): Registry to list, a new…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (10 total, 10 thin omitted)

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FreezeSetup` connect `FreezeSetup` to `freeze_setup.py`, `.__init__`, `._options`, `._executables`, `.freeze`?**
  _High betweenness centrality (0.508) - this node is a cross-community bridge._
- **Why does `RegistryListingEntry` connect `RegistryListingEntry` to `registry_listing_entry.py`, `.__init__`?**
  _High betweenness centrality (0.427) - this node is a cross-community bridge._