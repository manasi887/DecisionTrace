# DecisionTrace — System Architecture

**Version:** 1.0  
**Architecture:** Modular Client-Server Architecture  
**Backend:** FastAPI  
**Frontend:** React  
**Database:** PostgreSQL

## 1. Architecture Overview

DecisionTrace follows a modular client-server architecture.

The frontend handles transcript uploads and displays analysis results. The backend manages application logic and coordinates the NLP processing pipeline. PostgreSQL stores conversation data, extracted findings, evidence, and decision history.

The NLP pipeline processes each conversation independently.

## 2. High-Level Architecture

```text
                 USER
                   |
                   v
            REACT FRONTEND
                   |
                   v
             FASTAPI BACKEND
                   |
          +--------+--------+
          |                 |
          v                 v
    TRANSCRIPT          APPLICATION
     INGESTION            SERVICES
          |                 |
          v                 v
    TEXT PARSER       NLP PROCESSING
                            |
              +-------------+-------------+
              |             |             |
              v             v             v
          DECISION       SEMANTIC       TEMPORAL
          EXTRACTION     ANALYSIS       ANALYSIS
              |             |             |
              +-------------+-------------+
                            |
                            v
                    CONSISTENCY ANALYSIS
                            |
                            v
                     EVIDENCE LINKING
                            |
                            v
                      POSTGRESQL
                            |
                            v
                    REACT DASHBOARD
```

## 3. Main System Components

### 3.1 Frontend — React

Responsibilities:

- Upload conversation transcripts.
- Display uploaded conversations.
- Show extracted decisions and commitments.
- Display deadlines and responsible persons.
- Show potential contradictions.
- Display unresolved questions.
- Present decision revision history.
- Highlight supporting transcript evidence.
- Display confidence and uncertainty.

### 3.2 Backend — FastAPI

Responsibilities:

- Handle frontend API requests.
- Validate uploaded files.
- Manage conversation records.
- Trigger NLP processing.
- Coordinate application services.
- Store extracted findings.
- Return analysis results to the frontend.

### 3.3 Transcript Processing Module

Responsibilities:

- Read uploaded `.txt` files.
- Identify labelled or unlabelled input.
- Extract speaker labels where available.
- Divide transcripts into segments.
- Preserve original text.
- Maintain character offsets and segment order.

### 3.4 Information Extraction Module

Responsibilities:

- Identify decisions.
- Extract commitments.
- Identify deadlines.
- Extract explicitly assigned responsibilities.
- Identify questions and possible unresolved issues.

The module will use structured outputs to ensure that extracted information follows a consistent format.

### 3.5 Semantic Analysis Module

Technology: Sentence Transformers.

Responsibilities:

- Generate sentence embeddings.
- Compare the semantic meaning of statements.
- Identify potentially related statements.
- Find statements that may refer to the same decision or commitment.

Semantic similarity will help identify related statements but will not independently determine whether they contradict each other.

### 3.6 Temporal Analysis Module

Responsibilities:

- Identify dates and deadlines.
- Compare earlier and later statements.
- Detect explicit changes to deadlines.
- Maintain the chronological order of decision updates.

### 3.7 Consistency Analysis Module

Technology: NLI models combined with contextual rules.

Responsibilities:

- Compare related statements.
- Identify potential contradictions.
- Distinguish explicit revisions from conflicting statements.
- Identify insufficient context.
- Avoid unsupported conclusions.

### 3.8 Evidence Linking Module

Responsibilities:

- Connect findings to transcript segments.
- Identify supporting statements.
- Identify conflicting statements.
- Link revisions to the statements that introduced changes.
- Preserve references to the original transcript.

### 3.9 Database Layer — PostgreSQL

Stores:

- Conversations.
- Speakers.
- Transcript segments.
- Findings.
- Evidence.
- Decision events.

## 4. End-to-End Processing Workflow

### Step 1: Transcript Upload

The user uploads a `.txt` file through the React interface.

### Step 2: Input Validation

FastAPI validates the file extension, encoding, and content.

### Step 3: Transcript Parsing

The transcript parser identifies the input format and creates structured conversation segments.

### Step 4: Information Extraction

The extraction engine identifies:

- Decisions.
- Commitments.
- Deadlines.
- Responsible persons.
- Questions.

### Step 5: Semantic Matching

Sentence Transformers generates embeddings and identifies statements that may relate to the same topic or decision.

### Step 6: Temporal Analysis

The temporal analyzer identifies dates, deadlines, and chronological changes.

### Step 7: Consistency Analysis

The consistency engine examines related statements and classifies potential revisions, contradictions, or uncertain cases.

### Step 8: Evidence Linking

Each extracted finding is connected to the relevant original transcript segments.

### Step 9: Database Storage

The system stores the analysis results, evidence relationships, and decision history in PostgreSQL.

### Step 10: Result Presentation

The React dashboard displays the completed analysis to the user.

## 5. Proposed Backend Modules

| Module | Responsibility |
|---|---|
| transcript_parser.py | Parse transcript files |
| extraction_engine.py | Extract decisions and commitments |
| embedding_engine.py | Generate sentence embeddings |
| temporal_analyzer.py | Identify dates and revisions |
| decision_matcher.py | Match related decisions |
| contradiction_detector.py | Analyse conflicting statements |
| question_analyzer.py | Identify unresolved questions |
| evidence_linker.py | Connect findings to source segments |

## 6. Proposed API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/conversations/upload | Upload transcript |
| GET | /api/conversations | List conversations |
| GET | /api/conversations/{id} | Get conversation details |
| POST | /api/conversations/{id}/analyze | Start analysis |
| GET | /api/conversations/{id}/findings | Retrieve findings |
| GET | /api/conversations/{id}/timeline | Retrieve decision history |
| GET | /api/findings/{id}/evidence | Retrieve supporting evidence |
| GET | /api/conversations/{id}/report | Export analysis report |

Long-running NLP processing will be handled separately from the upload request.

## 7. Processing Principles

1. Every conversation is analysed independently.
2. Original transcript content must be preserved.
3. Findings must be connected to source evidence.
4. Semantic similarity alone must not establish contradictions.
5. Explicit revisions must be distinguished from contradictions.
6. Unknown speaker identities must remain unknown.
7. Uncertain findings must be clearly identified.
8. Each processing module should be independently testable.

## 8. Future Architecture Improvements

The following can be considered after the MVP:

- Background task queues for larger transcripts.
- Cloud object storage.
- Multi-user authentication.
- Cross-meeting decision intelligence.
- External meeting platform integrations.
- Advanced analytics.

---

**End of System Architecture — Version 1.0**