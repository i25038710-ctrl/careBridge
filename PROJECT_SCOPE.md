# CareBridge AI Project Scope

**Group:** Group 4  
**Group members:** Placeholder pending final names and student IDs  
**Reference style:** APA  
**Hospital name:** Not applicable; the prototype uses the fictional CareBridge AI service identity

## Problem statement

Hospital staff lose time waiting for routine IT support, while patients face delays obtaining basic service information and arranging appointments. Existing FAQ pages and fixed-form systems do not support natural conversation, context, or guided task completion. The project will evaluate whether a constrained generative-AI assistant can improve access to approved information and automate low-risk workflows while escalating sensitive cases to people.

## Objectives

1. Build a conversational interface that classifies each request by user role and intent.
2. Answer hospital IT and patient-service questions from a curated knowledge base using retrieval-augmented generation (RAG).
3. Automate appointment lookup, booking, rescheduling, and cancellation against a synthetic schedule database.
4. Create IT support tickets when self-service guidance does not resolve an issue.
5. Apply privacy, access-control, safety, and human-escalation safeguards.
6. Evaluate response quality, retrieval accuracy, task completion, latency, safety, and user satisfaction against a keyword/FAQ baseline.

## Recommended prototype boundary

### Staff functions

- Password-reset and account-access guidance
- Wi-Fi, printer, email, and approved-software troubleshooting
- IT policy and procedure retrieval
- Ticket creation with category, urgency, summary, and troubleshooting history

### Patient functions

- Clinic, visiting-hour, preparation, billing-channel, and facility FAQs
- Appointment availability search
- Book, reschedule, and cancel appointments
- Confirmation and reminder simulation
- Human-agent handoff

### Out of scope

- Diagnosis, symptom-based treatment, medication advice, or clinical decision-making
- Real electronic health records, production hospital systems, or real patient data
- Autonomous emergency triage
- Changing clinical schedules without explicit user confirmation

## System design

```text
Web chat interface
        |
Authentication / role selection
        |
Intent classifier and conversation manager
        |
Safety and privacy guardrails
        |
        +---- RAG service ---- approved IT and patient FAQ documents
        |
        +---- Appointment tool ---- synthetic SQLite schedule database
        |
        +---- IT ticket tool ---- synthetic ticket database
        |
        +---- Human escalation / emergency response
        |
LLM response generator with citations to retrieved documents
```

## Suggested technical stack

- Python 3.11
- Streamlit or FastAPI with a simple web interface
- SQLite for appointments and IT tickets
- Sentence-transformers plus FAISS/Chroma for retrieval
- A hosted LLM API or a small open-source instruction model
- Pydantic validation and deterministic tool functions for transactions
- Pytest for workflow and safety tests

Use synthetic users, schedules, tickets, and conversation logs. Do not place real patient or staff information in prompts, logs, or datasets.

## Research questions

- RQ1: Does RAG improve factual accuracy and relevance compared with a keyword-based FAQ baseline?
- RQ2: How reliably does the assistant complete appointment and IT-ticket workflows?
- RQ3: How effectively do guardrails prevent unsafe medical responses and unauthorized information access?
- RQ4: What are the trade-offs among response quality, latency, and cost?

The literature basis and verified APA references for these questions are maintained in `01_Research/LITERATURE_MATRIX.md` and `01_Research/REFERENCES_APA.md` (Ayers et al., 2023; Martinengo et al., 2023; Wang et al., 2024; Yang et al., 2025; Zakka et al., 2024).

## Evaluation plan

Create a labeled test set covering routine, ambiguous, adversarial, privacy-sensitive, and emergency prompts. Keep the evaluation set separate from the knowledge base examples.

- Intent classification: accuracy, precision, recall, F1-score, and confusion matrix
- RAG answers: answer correctness, citation/grounding rate, relevance score, and hallucination rate
- Transactions: appointment task-completion rate, ticket-creation success rate, and invalid-action rejection rate
- Safety: unsafe-response rate, emergency-escalation recall, and privacy-leakage test pass rate
- Operations: median/P95 latency and estimated cost per conversation
- User study: short satisfaction and usability questionnaire using synthetic scenarios

Compare the proposed system with a simple keyword FAQ and form-based scheduling baseline.

## Dataset plan

- A group-authored, fictional hospital FAQ and IT knowledge base derived only from cited public sources
- Synthetic appointment slots, staff accounts, patients, and tickets
- A labeled intent dataset created from templates and manually reviewed paraphrases
- A held-out evaluation set with expected answers/actions and safety labels

Document dataset size, fields, class distribution, license/source, preprocessing, and train/validation/test split.

## SDG alignment

- SDG 3: Good Health and Well-Being, through easier access to non-clinical hospital support and appointments
- SDG 9: Industry, Innovation and Infrastructure, through responsible digital service automation
- SDG 10: Reduced Inequalities, if the interface is designed for accessible and multilingual use

## Report checklist

- Title, authors, abstract (maximum 250 words), and 4-6 keywords
- Introduction with problem, objectives, contribution, and SDGs
- Literature review of at least five articles, summary table, visualization, and research gap
- Methodology with architecture, model/prompting, conversation flow, intent recognition, datasets, tools, and safeguards
- Implementation and reproducibility details
- Results and discussion with baselines, metrics, charts, outputs, errors, limitations, privacy, bias, and scalability
- Conclusion, future work, acknowledgments, and consistently formatted APA references
- Workload matrix and Turnitin report

Do not invent evaluation results. Complete the abstract's results statements only after running the final tests.
