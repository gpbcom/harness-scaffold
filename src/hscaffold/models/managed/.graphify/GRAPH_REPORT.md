# Graph Report - managed

## Corpus Check
- 29 files · ~3,980 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 231 nodes · 297 edges · 26 communities (5 shown, 21 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Manifest
- ManagedFile
- hscaffold_exceptions
- SEInvalidManagedFileException
- SEInvalidManifestException
- OverrideReport
- SEInvalidOverrideReportException
- Template
- Override
- RenderedFile
- SEInvalidTemplateException
- OverrideMode

## God Nodes (most connected - your core abstractions)
1. `ManagedFile` - 12 edges
2. `Manifest` - 12 edges
3. `SEInvalidManagedFileException` - 9 edges
4. `SEInvalidManifestException` - 9 edges
5. `OverrideReport` - 8 edges
6. `SEInvalidOverrideReportException` - 7 edges
7. `ManagedFileKind` - 6 edges
8. `ManifestEntry` - 6 edges
9. `SEInvalidOverrideException` - 6 edges
10. `Override` - 6 edges

## Surprising Connections (you probably didn't know these)
- `ManagedFile` --uses--> `ManagedFileKind`  [INFERRED]
  managed_files/managed_file.py → enums.py
- `ManifestEntry` --inherits--> `ManagedFile`  [EXTRACTED]
  manifest_entries/manifest_entry.py → managed_files/managed_file.py
- `Manifest` --uses--> `ManifestEntry`  [INFERRED]
  manifests/manifest.py → manifest_entries/manifest_entry.py
- `SEInvalidManifestEntryException` --inherits--> `SEInvalidManagedFileException`  [EXTRACTED]
  manifest_entries/exceptions/manifest_entry_exceptions.py → managed_files/exceptions/managed_file_exceptions.py

## Import Cycles
- None detected.

## Communities (26 total, 21 thin omitted)

### Community 2 - "hscaffold_exceptions"
Cohesion: 0.12
Nodes (8): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath, SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 4 - "SEInvalidManagedFileException"
Cohesion: 0.13
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 5 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 7 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 11 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ManagedFile` connect `ManagedFile` to `Manifest`, `pydantic`?**
  _High betweenness centrality (0.231) - this node is a cross-community bridge._
- **Should `Manifest` be split into smaller, more focused modules?**
  _Cohesion score 0.09359605911330049 - nodes in this community are weakly interconnected._
- **Should `hscaffold_exceptions` be split into smaller, more focused modules?**
  _Cohesion score 0.12380952380952381 - nodes in this community are weakly interconnected._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.12380952380952381 - nodes in this community are weakly interconnected._
- **Should `SEInvalidManagedFileException` be split into smaller, more focused modules?**
  _Cohesion score 0.13157894736842105 - nodes in this community are weakly interconnected._