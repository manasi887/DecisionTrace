# Ground Truth Annotation – 04 Unresolved Questions

**Transcript:** `04_unresolved_questions.txt`  
**Annotation Version:** 1.1  
**Purpose:** Expected findings for evaluating DecisionTrace.

## 1. Conversation Summary

The project manager and developer discuss developing a mobile application for customers. However, the target platforms, project budget, UI design responsibility, and development start date have not been finalised.

The project manager states that development can begin once the target platform and budget are confirmed. The developer agrees to wait for the final requirements.

## 2. Annotated Conversation Segments

| Segment ID | Speaker | Statement |
|---|---|---|
| S1 | Project Manager | We need to develop a mobile application for our customers. |
| S2 | Developer | Should we build the application for Android only or for both Android and iOS? |
| S3 | Project Manager | We haven't finalised that yet. |
| S4 | Developer | What is the expected project budget? |
| S5 | Project Manager | The finance team is still reviewing the budget. |
| S6 | Developer | Who will be responsible for designing the application UI? |
| S7 | Project Manager | I will discuss the design responsibility with the design team. |
| S8 | Developer | When should we start the development? |
| S9 | Project Manager | We can begin once the platform and budget are confirmed. |
| S10 | Developer | Understood. I will wait for the final requirements. |

## 3. Expected Findings

### Finding 1: Mobile Application Project Objective

- **Type:** `project_objective`
- **Description:** Develop a mobile application for customers.
- **Status:** `proposed`
- **Evidence:** S1
- **Reason:** The project manager establishes the project objective, but the conversation does not contain an explicit confirmation of final project approval.

### Finding 2: Target Platform

- **Type:** `unresolved_question`
- **Description:** Whether the application should support Android only or both Android and iOS.
- **Status:** `unresolved`
- **Evidence:** S2, S3, S9
- **Reason:** The developer asks about the target platforms, and the manager confirms that the decision has not been finalised.

### Finding 3: Project Budget

- **Type:** `unresolved_question`
- **Description:** What is the expected or approved budget for the mobile application?
- **Status:** `unresolved`
- **Evidence:** S4, S5, S9
- **Reason:** The finance team is still reviewing the budget, and no final amount is provided.

### Finding 4: UI Design Responsibility

- **Type:** `unresolved_question`
- **Description:** Who will be responsible for designing the application's UI?
- **Status:** `unresolved`
- **Evidence:** S6, S7
- **Reason:** The manager has not assigned the responsibility and intends to discuss it with the design team.

### Finding 5: Development Start Condition

- **Type:** `pending_action`
- **Description:** Development can begin once the target platform and budget are confirmed.
- **Status:** `pending`
- **Evidence:** S8, S9, S10
- **Reason:** The developer asks when development should begin. The manager provides conditions for starting, but no calendar start date is established.

### Finding 6: Developer's Waiting Commitment

- **Type:** `commitment`
- **Responsible Person:** Developer
- **Description:** Wait for the final project requirements.
- **Status:** `active`
- **Evidence:** S10
- **Reason:** The developer explicitly agrees to wait for the final requirements.

## 4. Dependency Analysis

Development is dependent on two conditions:

1. The target platform must be finalised.
2. The project budget must be confirmed.

The UI design responsibility is also pending, but the conversation does not explicitly state that it is a condition for starting development.

## 5. Contradiction and Revision Analysis

- **Contradictions:** None.
- **Explicit Revisions:** None.
- **Unresolved Questions:** Three main information gaps: target platform, project budget, and UI design responsibility.
- **Pending Start Condition:** Development must wait until the platform and budget are confirmed.
- **Confirmed Development Start Date:** Not available.

## 6. Important Annotation Rules Demonstrated

1. Questions that receive no final answer should be identified as unresolved.
2. A project objective is not automatically an approved project decision.
3. Do not assume Android, iOS, or both as the selected platform.
4. Do not invent a project budget or development start date.
5. A person's intention to discuss responsibility does not mean that responsibility has been assigned.
6. Identify dependencies between pending decisions and future activities.
7. Distinguish an explicit commitment to wait from a commitment to perform development work.

## 7. Expected Evaluation Outcome

- 1 proposed project objective
- 1 developer waiting commitment
- 3 unresolved information questions
- 1 pending development start condition
- 2 explicit development dependencies
- 0 contradictions
- 0 explicit revisions

**Annotation Status:** Validated against the original transcript for Phase 1.