# Graph Report - setup

## Corpus Check
- 18 files · ~5,178 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 217 nodes · 314 edges · 19 communities (2 shown, 17 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewRecordFile
- AnswerRecorder
- Interview
- interview_errors.py
- .skill_files
- QuestionScreen
- ProposalScan
- QuestionSource
- markers

## God Nodes (most connected - your core abstractions)
1. `InterviewRecordFile` - 16 edges
2. `AnswerRecorder` - 14 edges
3. `Interview` - 12 edges
4. `SEInterviewError` - 9 edges
5. `QuestionSource` - 8 edges
6. `ProposalScan` - 7 edges
7. `QuestionScreen` - 7 edges
8. `InterviewSkillInstall` - 6 edges
9. `markers` - 4 edges
10. `SEInterviewMarkersUnreadable` - 3 edges

## Surprising Connections (you probably didn't know these)
- `Interview` --uses--> `AnswerRecorder`  [INFERRED]
  interviews/interview.py → interviews/answers/interview_answer_recorder.py
- `Interview` --uses--> `ProposalScan`  [INFERRED]
  interviews/interview.py → interviews/proposals/interview_proposal_scan.py
- `Interview` --uses--> `InterviewRecordFile`  [INFERRED]
  interviews/interview.py → interviews/records/interview_record_file.py
- `Interview` --uses--> `InterviewSkillInstall`  [INFERRED]
  interviews/interview.py → interviews/skills/interview_skill_install.py
- `Interview` --uses--> `QuestionSource`  [INFERRED]
  interviews/interview.py → interviews/sources/interview_source.py

## Import Cycles
- None detected.

## Communities (19 total, 17 thin omitted)

### Community 4 - "interview_errors.py"
Cohesion: 0.15
Nodes (7): SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 9 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Interview` connect `Interview` to `interview.py`, `InterviewRecordFile`, `AnswerRecorder`, `.skill_files`, `ProposalScan`, `QuestionSource`?**
  _High betweenness centrality (0.424) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Interview` (e.g. with `AnswerRecorder` and `ProposalScan`) actually correct?**
  _`Interview` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `interview.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0753045404208195 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecordFile` connect `InterviewRecordFile` to `interview.py`, `Interview`?**
  _High betweenness centrality (0.253) - this node is a cross-community bridge._
- **Should `InterviewRecordFile` be split into smaller, more focused modules?**
  _Cohesion score 0.10227272727272728 - nodes in this community are weakly interconnected._
- **Why does `AnswerRecorder` connect `AnswerRecorder` to `interview.py`, `Interview`?**
  _High betweenness centrality (0.235) - this node is a cross-community bridge._
- **Should `AnswerRecorder` be split into smaller, more focused modules?**
  _Cohesion score 0.13548387096774195 - nodes in this community are weakly interconnected._