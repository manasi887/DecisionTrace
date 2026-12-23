# DecisionTrace — Software Requirements Specification

**Version:** 1.0  
**Project:** AI-Powered Conversation Consistency & Decision Intelligence System  
**Status:** Initial Requirements

---

## 1. Project Overview

DecisionTrace is an AI-powered system designed to analyse text-based conversations and identify important decisions, commitments, deadlines, revisions, contradictions, and unresolved questions.

The system provides an organised view of how decisions evolve throughout a conversation and connects every identified finding to its original transcript evidence.

The primary goal is to improve conversation understanding, decision tracking, and consistency analysis.

## 2. Problem Statement

Important decisions and commitments are often discussed across lengthy conversations. As conversations progress, deadlines may change, responsibilities may be updated, and conflicting statements may appear.

Manually tracking these changes is time-consuming and can lead to misunderstandings.

DecisionTrace addresses this problem by automatically extracting and analysing conversation information while maintaining links to the original statements.

## 3. Project Objectives

1. Automatically identify important information from conversation transcripts.
2. Extract decisions, commitments, deadlines, and unresolved questions.
3. Identify changes made to previously stated decisions.
4. Detect potential contradictions within conversations.
5. Maintain a chronological history of decision changes.
6. Provide supporting transcript evidence for every finding.
7. Display confidence and uncertainty instead of presenting every AI prediction as a fact.

## 4. Scope of the Project

### 4.1 Included in MVP

- Upload `.txt` conversation transcripts.
- Support labelled and unlabelled transcripts.
- Analyse multiple independent conversations.
- Identify conversation segments and available speaker labels.
- Extract decisions and commitments.
- Extract deadlines and explicitly mentioned responsible persons.
- Identify unresolved questions.
- Detect decision revisions.
- Detect potential contradictions.
- Generate a chronological decision history.
- Display evidence for identified findings.
- Display confidence and uncertainty.
- Export an analysis report.

### 4.2 Outside the Initial Scope

- Audio and video transcription.
- Automatic voice-based speaker identification.
- Real-time meeting analysis.
- Cross-meeting decision tracking.
- Slack, Teams, and Zoom integrations.
- Automatic task assignment.
- Collaborative multi-user access.
- Mobile application.

## 5. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Upload `.txt` transcripts | Must Have |
| FR-02 | Accept labelled transcripts | Must Have |
| FR-03 | Accept unlabelled transcripts | Must Have |
| FR-04 | Segment conversation text | Must Have |
| FR-05 | Extract decisions | Must Have |
| FR-06 | Extract commitments | Must Have |
| FR-07 | Identify deadlines | Must Have |
| FR-08 | Detect decision revisions | Must Have |
| FR-09 | Detect potential contradictions | Must Have |
| FR-10 | Identify unresolved questions | Must Have |
| FR-11 | Maintain decision history | Must Have |
| FR-12 | Link findings to transcript evidence | Must Have |
| FR-13 | Display confidence and uncertainty | Must Have |
| FR-14 | Export analysis reports | Should Have |

## 6. Important System Behaviour

### 6.1 Decision Revision

A decision revision occurs when a previously stated decision is explicitly changed.

Example:

- Initial statement: "We will complete the dashboard by Monday."
- Later statement: "Let's move the deadline to Wednesday."

Expected result: DecisionTrace identifies Wednesday as the revised deadline and retains Monday as the original deadline in the decision history.

### 6.2 Contradiction Detection

A contradiction occurs when two statements appear to conflict without sufficient evidence that one explicitly replaces the other.

Example:

- Statement 1: "The final deadline is Monday."
- Statement 2: "The final deadline is Friday."

Expected result: DecisionTrace identifies a potential contradiction and displays both statements as evidence.

### 6.3 Uncertainty Handling

The system must distinguish between:

- Explicit revision.
- Potential contradiction.
- No contradiction detected.
- Insufficient context.

It must not automatically classify every changed statement as a contradiction.

### 6.4 Evidence Traceability

Every important finding must reference the original transcript segment that supports it.

The user should be able to inspect the source statement behind an extracted decision, commitment, revision, or contradiction.

### 6.5 Speaker Handling

- Use existing speaker labels when available.
- For unlabelled transcripts, preserve neutral segment references.
- Never invent a person's identity or attribute a statement to an unknown speaker without reliable evidence.

## 7. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | Findings must be supported by transcript evidence. |
| NFR-02 | Each conversation must be analysed independently. |
| NFR-03 | The system must handle empty or malformed transcripts gracefully. |
| NFR-04 | The architecture must be modular and maintainable. |
| NFR-05 | Sensitive transcript information must be protected. |
| NFR-06 | The system must communicate uncertainty clearly. |
| NFR-07 | Processing should be efficient for normal-sized text transcripts. |
| NFR-08 | NLP components must be independently testable. |

## 8. Proposed Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Frontend | React |
| Database | PostgreSQL |
| NLP Preprocessing | spaCy |
| Embedding Model | Sentence Transformers |
| Contradiction Analysis | Natural Language Inference (NLI) |
| Information Extraction | Open-source models + optional LLM API |
| Data Validation | Pydantic |
| Version Control | Git and GitHub |

## 9. Expected System Output

After analysing a transcript, the system should produce:

1. Extracted decisions.
2. Identified commitments.
3. Deadlines and responsible persons when explicitly stated.
4. Decision revision history.
5. Potential contradictions.
6. Unresolved questions.
7. Confidence and uncertainty indicators.
8. Supporting transcript evidence.

## 10. Evaluation Strategy

The system will be evaluated using manually annotated conversation transcripts.

Initial target: 100–150 test transcripts covering different conversation scenarios.

Evaluation metrics:

- Precision
- Recall
- F1-score
- Deadline extraction accuracy
- Revision detection accuracy
- Contradiction detection accuracy
- Evidence linking accuracy

A rule-based baseline will be compared with the proposed hybrid NLP and LLM approach.

## 11. Future Enhancements

- Audio transcription and speaker diarisation.
- Cross-meeting decision tracking.
- Project-level decision intelligence.
- Integration with meeting platforms.
- Multi-user collaboration.
- Advanced analytics and reporting.

---

**End of Requirements Specification — Version 1.0**