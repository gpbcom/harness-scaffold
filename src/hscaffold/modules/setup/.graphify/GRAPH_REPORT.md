# Graph Report - setup

## Corpus Check
- 32 files · ~29,878 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 372 nodes · 524 edges · 36 communities (6 shown, 30 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- AnswerRecorder
- FragmentFile
- Interview
- TopicSelection
- InterviewFile
- interviews/exceptions/interview_errors.py
- topics
- topics
- exceptions/interview_errors.py
- .skill_files
- QuestionScreen
- ProposalScan
- CoverageFile
- QuestionSource
- rows
- markers

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 16 edges
2. `AnswerRecorder` - 14 edges
3. `Interview` - 12 edges
4. `InterviewFile` - 11 edges
5. `topics` - 9 edges
6. `SEInterviewError` - 9 edges
7. `FragmentFile` - 9 edges
8. `SEInterviewError` - 9 edges
9. `topics` - 8 edges
10. `QuestionSource` - 8 edges

## Surprising Connections (you probably didn't know these)
- `CatalogFile` --uses--> `FragmentFile`  [INFERRED]
  catalogs/catalog_file.py → fragments/fragment_file.py
- `CatalogFile` --inherits--> `InterviewFile`  [EXTRACTED]
  catalogs/catalog_file.py → interview_file.py
- `CoverageFile` --inherits--> `InterviewFile`  [EXTRACTED]
  coverages/coverage_file.py → interview_file.py
- `FragmentFile` --inherits--> `InterviewFile`  [EXTRACTED]
  fragments/fragment_file.py → interview_file.py
- `Interview` --uses--> `AnswerRecorder`  [INFERRED]
  interviews/interview.py → interviews/answers/interview_answer_recorder.py

## Import Cycles
- None detected.

## Communities (36 total, 30 thin omitted)

### Community 9 - "interviews/exceptions/interview_errors.py"
Cohesion: 0.16
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 10 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 11 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 12 - "exceptions/interview_errors.py"
Cohesion: 0.17
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 18 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 20 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Interview` connect `Interview` to `InterviewRecordFile`, `AnswerRecorder`, `interview.py`, `.skill_files`, `ProposalScan`, `QuestionSource`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Interview` (e.g. with `AnswerRecorder` and `ProposalScan`) actually correct?**
  _`Interview` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.10227272727272728 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `Interview`, `typing`?**
  _High betweenness centrality (0.137) - this node is a cross-community bridge._
- **Should `AnswerRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.13548387096774195 - nodes in this community are weakly interconnected._
- **Why does `AnswerRecorder` connect `AnswerRecorder` to `Interview`, `typing`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Should `FragmentFile` be split into smaller, more focused modules?**
  _Cohesion score 0.09259259259259259 - nodes in this community are weakly interconnected._