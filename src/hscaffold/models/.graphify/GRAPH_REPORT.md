# Graph Report - models

## Corpus Check
- 437 files · ~65,126 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3530 nodes · 4782 edges · 424 communities (108 shown, 316 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 52 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RelativePath
- SafetyScanFinding
- RunJournal
- InterviewQuestion
- SetupSummary
- ManagedFile
- Diagnostic
- ChangePreview
- InterviewAnswer
- RegistryEntry
- SEInvalidInterviewAnswerException
- CoverageRow
- DriftFinding
- adapter_errors.py
- SEInvalidInterviewQuestionException
- Manifest
- Handoff
- AgentRequest
- SEInvalidInterviewRecordException
- HarnessConfig
- PullRequest
- TopicQuestion
- Topic
- PlanTask
- RuleEntry
- SEInvalidPullRequestException
- InterviewRecord
- SEInvalidInterviewTopicException
- IntegrationResult
- SEInvalidPlanTaskException
- SEInvalidJournalTaskException
- SetupStep
- SEInvalidTopicException
- ToolchainCommand
- SEInvalidHandoffException
- SEInvalidSetupStepException
- WizardAnswers
- Catalog
- SEInvalidManagedFileException
- RuleReport
- SEGitHostError
- SEInvalidChangePreviewException
- SEInvalidIntegrationResultException
- SetupState
- BranchProtection
- CheckResult
- InterviewTopic
- PackOwnership
- RuleFinding
- RulePage
- SEInvalidAgentRequestException
- SEInvalidHarnessConfigException
- LanguageConfig
- SEInvalidBranchProtectionException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- OverrideReport
- Worktree
- SEInvalidRegistryEntryException
- SEInvalidRuleReportException
- SEInvalidRunJournalException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- FileSpec
- GitConfig
- PackDescription
- EnforcementRegistry
- ToolAvailability
- SEInvalidFileSpecException
- ScopeSpec
- RulesConfig
- CheckRun
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- ProjectFacts
- SEInvalidQuestionOptionException
- SEInvalidPackDescriptionException
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SEInvalidSafetyScanFindingException
- SEInvalidWorktreeException
- SEInvalidRuleEntryException
- SEInvalidRuleFindingException
- SEInvalidRulePageException
- LanguageChoice
- AdapterDescription
- HeadlessCommand
- SEInvalidRulesConfigException
- GitAccess
- Degradation
- git_adapters/enums.py
- WorkflowRun
- hscaffold_exceptions
- RenderedFile
- InterviewModel
- FragmentTopic
- GapChange
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- Approval
- SEInvalidCheckRunException
- SEInvalidDegradationException
- SEInvalidWorkflowRunException
- SEInvalidFragmentTopicException
- TopicOption
- SEInvalidCiStepException
- SEInvalidCodeItemException
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- ScopeRoots
- SEInvalidOverrideReportException
- SEInvalidSafetyScanPatternException
- Template
- GitRefusal
- SEInvalidGapChangeException
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- AgentOutput
- Lack
- SEInvalidGitConfigException
- enum
- FixedCommandResult
- GitAccount
- GitHostDescription
- TopicCondition
- ScanFinding
- ScanMarker
- PackRule
- Override
- Enforcer
- EnforcerKind
- SEInvalidAgentOutputException
- SEInvalidLackException
- ProjectManagementConfig
- SEInvalidFixedCommandResultException
- SEInvalidGitAccessException
- SEInvalidGitAccountException
- SEInvalidGitHostDescriptionException
- SEInvalidPipelineFileException
- SEInvalidCoverageException
- SEInvalidTopicOptionException
- SEInvalidScanFindingException
- SEInvalidScanMarkerException
- SEInvalidPackRuleException
- SEInvalidSkeletonFileException
- SEInvalidFileChangeException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidGitRefusalException
- SEInvalidRegistryContractException
- SEInvalidEnforcerException
- SEInvalidLanguageChoiceException
- SEInvalidSummaryClashException
- SEInvalidWizardAnswersException
- HarnessSection
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
- GitBranch
- GitIssue
- PageKind
- SetupStepState
- summaries/enums.py
- ProjectConfig
- SEInvalidApprovalException
- SEInvalidGitBranchException
- SEInvalidGitIssueException
- SEInvalidFragmentException
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- SEInvalidPackOwnershipException
- SEInvalidSafetyScanQuestionException
- AdapterCapability
- AiToolScope
- SEInvalidAiToolConfigException
- hscaffold_models_config_harness_config_exceptions
- ModulesConfig
- SEInvalidProjectConfigException
- FixedCommandStatus
- InterviewPart
- OverrideMode
- GitHost
- RecordStatus
- GitAction
- AgentRole
- CheckStatus

## God Nodes (most connected - your core abstractions)
1. `SetupStep` - 26 edges
2. `InterviewAnswer` - 21 edges
3. `InterviewRecord` - 21 edges
4. `HarnessConfig` - 19 edges
5. `Topic` - 19 edges
6. `SEInvalidInterviewAnswerException` - 19 edges
7. `TopicQuestion` - 17 edges
8. `SEInvalidHarnessConfigException` - 16 edges
9. `InterviewQuestion` - 16 edges
10. `InterviewTopic` - 16 edges

## Surprising Connections (you probably didn't know these)
- `WizardAnswers` --uses--> `GitConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/git/git_config.py
- `WizardAnswers` --uses--> `ModulesConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/modules/modules_config.py
- `WizardAnswers` --uses--> `ProjectConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/project/project_config.py
- `WizardAnswers` --uses--> `ProjectManagementConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/project_management/project_management_config.py
- `WizardAnswers` --uses--> `AiToolConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/ai_tools/ai_tool_config.py

## Import Cycles
- None detected.

## Communities (424 total, 316 thin omitted)

### Community 0 - "RelativePath"
Cohesion: 0.05
Nodes (5): CiStep, CodeItem, PackRecognition, RelativePath, PackSetting

### Community 1 - "SafetyScanFinding"
Cohesion: 0.06
Nodes (5): SafetyScanAnswer, SafetyScanKind, SafetyScanFinding, SafetyScanPattern, SafetyScanQuestion

### Community 2 - "RunJournal"
Cohesion: 0.06
Nodes (3): JournalTaskState, RunJournal, JournalTask

### Community 4 - "SetupSummary"
Cohesion: 0.06
Nodes (3): SummaryClash, SummaryFileGroup, SetupSummary

### Community 5 - "ManagedFile"
Cohesion: 0.07
Nodes (4): PipelineFile, SkeletonFile, ManagedFileKind, ManagedFile

### Community 6 - "Diagnostic"
Cohesion: 0.06
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Diagnostic

### Community 7 - "ChangePreview"
Cohesion: 0.07
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 9 - "RegistryEntry"
Cohesion: 0.08
Nodes (3): RegistryContract, RegistryEntry, RegistryKind

### Community 10 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 15 - "DriftFinding"
Cohesion: 0.09
Nodes (3): DriftFinding, DriftState, DriftReport

### Community 16 - "adapter_errors.py"
Cohesion: 0.09
Nodes (10): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown, SELanguagePackError, SELanguagePackSettingsUnreadableError (+2 more)

### Community 17 - "SEInvalidInterviewQuestionException"
Cohesion: 0.10
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 21 - "AgentRequest"
Cohesion: 0.14
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 22 - "SEInvalidInterviewRecordException"
Cohesion: 0.12
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 30 - "SEInvalidPullRequestException"
Cohesion: 0.13
Nodes (10): SEInvalidPullRequestException, SEPullRequestInvalidAddress, SEPullRequestInvalidApprovals, SEPullRequestInvalidBase, SEPullRequestInvalidChecks, SEPullRequestInvalidDraft, SEPullRequestInvalidHead, SEPullRequestInvalidLabels (+2 more)

### Community 32 - "SEInvalidInterviewTopicException"
Cohesion: 0.13
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 34 - "SEInvalidPlanTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 35 - "SEInvalidJournalTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidJournalTaskException, SEJournalTaskEndedBeforeStarted, SEJournalTaskInvalidDigest, SEJournalTaskInvalidEnded, SEJournalTaskInvalidHandoff, SEJournalTaskInvalidId, SEJournalTaskInvalidStarted, SEJournalTaskInvalidState (+2 more)

### Community 37 - "SEInvalidTopicException"
Cohesion: 0.14
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 38 - "ToolchainCommand"
Cohesion: 0.14
Nodes (3): CodeItemKind, CostClass, ToolchainCommand

### Community 39 - "SEInvalidHandoffException"
Cohesion: 0.14
Nodes (9): SEHandoffBlockedWithoutBlockers, SEHandoffInvalidAssumptions, SEHandoffInvalidBaseTree, SEHandoffInvalidBlockedBy, SEHandoffInvalidFiles, SEHandoffInvalidPatch, SEHandoffInvalidStatus, SEHandoffInvalidTask (+1 more)

### Community 40 - "SEInvalidSetupStepException"
Cohesion: 0.14
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 44 - "SEInvalidManagedFileException"
Cohesion: 0.14
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 46 - "SEGitHostError"
Cohesion: 0.15
Nodes (7): SEGitHostError, SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError, SEGitHostUnreachableError

### Community 47 - "SEInvalidChangePreviewException"
Cohesion: 0.16
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 48 - "SEInvalidIntegrationResultException"
Cohesion: 0.16
Nodes (8): SEIntegrationResultConflictWithoutTask, SEIntegrationResultInvalidAppended, SEIntegrationResultInvalidConflictOwners, SEIntegrationResultInvalidConflictTask, SEIntegrationResultInvalidIntegrated, SEIntegrationResultInvalidPending, SEIntegrationResultInvalidRefused, SEInvalidIntegrationResultException

### Community 57 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 59 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 61 - "SEInvalidBranchProtectionException"
Cohesion: 0.17
Nodes (7): SEBranchProtectionInvalidBranch, SEBranchProtectionInvalidForcePushAllowed, SEBranchProtectionInvalidNotes, SEBranchProtectionInvalidRequiredApprovals, SEBranchProtectionInvalidRequiredChecks, SEBranchProtectionInvalidSignedCommits, SEInvalidBranchProtectionException

### Community 62 - "SEInvalidTopicQuestionException"
Cohesion: 0.17
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 63 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 66 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 67 - "SEInvalidRuleReportException"
Cohesion: 0.17
Nodes (7): SEInvalidRuleReportException, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath, SERuleReportInvalidStatementLinesMax

### Community 68 - "SEInvalidRunJournalException"
Cohesion: 0.17
Nodes (7): SEInvalidRunJournalException, SERunJournalDuplicateTask, SERunJournalInvalidOwnFiles, SERunJournalInvalidPlanDigest, SERunJournalInvalidTasks, SERunJournalInvalidTicket, SERunJournalUnknownTask

### Community 69 - "SEInvalidSetupStateException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 70 - "SEInvalidSetupSummaryException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 77 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 82 - "SEInvalidCatalogException"
Cohesion: 0.20
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 83 - "SEInvalidCoverageRowException"
Cohesion: 0.20
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 84 - "SEInvalidProjectFactsException"
Cohesion: 0.20
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 86 - "SEInvalidQuestionOptionException"
Cohesion: 0.20
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 87 - "SEInvalidPackDescriptionException"
Cohesion: 0.20
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 88 - "SEInvalidDoctorCheckException"
Cohesion: 0.20
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 89 - "SEInvalidDiagnosticException"
Cohesion: 0.20
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 90 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 91 - "SEInvalidWorktreeException"
Cohesion: 0.20
Nodes (6): SEInvalidWorktreeException, SEWorktreeInvalidBaseTree, SEWorktreeInvalidPath, SEWorktreeInvalidStartCommit, SEWorktreeInvalidTask, SEWorktreeInvalidTicket

### Community 92 - "SEInvalidRuleEntryException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle

### Community 93 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 94 - "SEInvalidRulePageException"
Cohesion: 0.20
Nodes (6): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy

### Community 98 - "SEInvalidRulesConfigException"
Cohesion: 0.22
Nodes (6): SEInvalidRulesConfigException, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

### Community 101 - "git_adapters/enums.py"
Cohesion: 0.26
Nodes (5): CheckState, GitAccountKind, GitCaller, GitHostCapability, PullRequestState

### Community 103 - "hscaffold_exceptions"
Cohesion: 0.18
Nodes (4): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEEnforcementRegistryInvalidRules, SEInvalidEnforcementRegistryException

### Community 108 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 109 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 110 - "SEInvalidHeadlessCommandException"
Cohesion: 0.23
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 111 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 113 - "SEInvalidCheckRunException"
Cohesion: 0.23
Nodes (5): SECheckRunInvalidAddress, SECheckRunInvalidName, SECheckRunInvalidRunAt, SECheckRunInvalidState, SEInvalidCheckRunException

### Community 114 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidInstead, SEDegradationInvalidOff, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 115 - "SEInvalidWorkflowRunException"
Cohesion: 0.23
Nodes (5): SEInvalidWorkflowRunException, SEWorkflowRunInvalidAddress, SEWorkflowRunInvalidId, SEWorkflowRunInvalidState, SEWorkflowRunInvalidWorkflow

### Community 116 - "SEInvalidFragmentTopicException"
Cohesion: 0.23
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 118 - "SEInvalidCiStepException"
Cohesion: 0.23
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 119 - "SEInvalidCodeItemException"
Cohesion: 0.23
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 120 - "SEInvalidPackSettingException"
Cohesion: 0.23
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 121 - "SEInvalidToolchainCommandException"
Cohesion: 0.23
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 123 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 124 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 127 - "SEInvalidGapChangeException"
Cohesion: 0.23
Nodes (5): SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException

### Community 128 - "SEInvalidCheckResultException"
Cohesion: 0.23
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 129 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.23
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 132 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 145 - "SEInvalidAgentOutputException"
Cohesion: 0.27
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 146 - "SEInvalidLackException"
Cohesion: 0.27
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 148 - "SEInvalidFixedCommandResultException"
Cohesion: 0.27
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 149 - "SEInvalidGitAccessException"
Cohesion: 0.27
Nodes (4): SEGitAccessInvalidAccount, SEGitAccessInvalidNeededScopes, SEGitAccessInvalidScopes, SEInvalidGitAccessException

### Community 150 - "SEInvalidGitAccountException"
Cohesion: 0.27
Nodes (4): SEGitAccountInvalidDisplayName, SEGitAccountInvalidKind, SEGitAccountInvalidLogin, SEInvalidGitAccountException

### Community 151 - "SEInvalidGitHostDescriptionException"
Cohesion: 0.27
Nodes (4): SEGitHostDescriptionInvalidCapabilities, SEGitHostDescriptionInvalidId, SEGitHostDescriptionInvalidInterfaceVersion, SEInvalidGitHostDescriptionException

### Community 152 - "SEInvalidPipelineFileException"
Cohesion: 0.27
Nodes (4): SEInvalidPipelineFileException, SEPipelineFileInvalidKind, SEPipelineFileInvalidPath, SEPipelineFileInvalidTemplate

### Community 154 - "SEInvalidCoverageException"
Cohesion: 0.27
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 155 - "SEInvalidTopicOptionException"
Cohesion: 0.27
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 156 - "SEInvalidScanFindingException"
Cohesion: 0.27
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 157 - "SEInvalidScanMarkerException"
Cohesion: 0.27
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 158 - "SEInvalidPackRuleException"
Cohesion: 0.27
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 159 - "SEInvalidSkeletonFileException"
Cohesion: 0.27
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 160 - "SEInvalidFileChangeException"
Cohesion: 0.27
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 161 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 162 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 163 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 164 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 165 - "SEInvalidGitRefusalException"
Cohesion: 0.27
Nodes (4): SEGitRefusalInvalidAction, SEGitRefusalInvalidAt, SEGitRefusalInvalidTask, SEInvalidGitRefusalException

### Community 166 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 167 - "SEInvalidEnforcerException"
Cohesion: 0.27
Nodes (4): SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat, SEInvalidEnforcerException

### Community 168 - "SEInvalidLanguageChoiceException"
Cohesion: 0.27
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 169 - "SEInvalidSummaryClashException"
Cohesion: 0.27
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 170 - "SEInvalidWizardAnswersException"
Cohesion: 0.27
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 172 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 173 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 176 - "PageKind"
Cohesion: 0.33
Nodes (3): PageKind, TopicGroup, TopicPart

### Community 178 - "summaries/enums.py"
Cohesion: 0.33
Nodes (3): SummaryChoice, SummaryGroupKind, SummaryStep

### Community 180 - "SEInvalidApprovalException"
Cohesion: 0.32
Nodes (3): SEApprovalInvalidAccount, SEApprovalInvalidApprovedAt, SEInvalidApprovalException

### Community 181 - "SEInvalidGitBranchException"
Cohesion: 0.32
Nodes (3): SEGitBranchInvalidCommit, SEGitBranchInvalidName, SEInvalidGitBranchException

### Community 182 - "SEInvalidGitIssueException"
Cohesion: 0.32
Nodes (3): SEGitIssueInvalidAddress, SEGitIssueInvalidNumber, SEInvalidGitIssueException

### Community 183 - "SEInvalidFragmentException"
Cohesion: 0.32
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 184 - "SEInvalidPackRecognitionException"
Cohesion: 0.32
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 185 - "SEInvalidScopeRootsException"
Cohesion: 0.32
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 186 - "SEInvalidPackOwnershipException"
Cohesion: 0.32
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 187 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

### Community 191 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 194 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **316 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InterviewRecord` connect `InterviewRecord` to `.decisions`, `InterviewAnswer`, `record.py`, `.is_confirmable`, `.validate_confirmation`, `.open_topics`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `RelativePath` be split into smaller, more focused modules?**
  _Cohesion score 0.05224963715529753 - nodes in this community are weakly interconnected._
- **Why does `Topic` connect `Topic` to `InterviewModel`, `TopicCondition`, `Catalog`, `hscaffold_models_interview_interview_model`, `TopicQuestion`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `SafetyScanFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `Handoff` connect `Handoff` to `re`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `RunJournal` be split into smaller, more focused modules?**
  _Cohesion score 0.05551020408163265 - nodes in this community are weakly interconnected._
- **Should `InterviewQuestion` be split into smaller, more focused modules?**
  _Cohesion score 0.0666049953746531 - nodes in this community are weakly interconnected._