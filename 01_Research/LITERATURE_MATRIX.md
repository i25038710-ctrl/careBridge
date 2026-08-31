# Verified Literature Matrix

**Project:** CareBridge AI  
**Group:** Group 4  
**Search date:** 31 August 2026  
**Reference style:** APA 7th edition

The sources below were checked against publisher, journal, DOI, PubMed, or institutional bibliographic records. Group members must read the original papers before converting these notes into assessed literature-review prose.

| Source | Study type and method | Key findings relevant to CareBridge AI | Limitations and project implication |
|---|---|---|---|
| Yang et al. (2025) | Peer-reviewed perspective describing health-care RAG architecture and applications. | RAG combines indexing, retrieval, and generation and may improve reliability by grounding output in external knowledge. | RAG does not eliminate hallucination, bias, privacy, or poor-source risks. CareBridge therefore displays source identifiers, restricts its knowledge base, and blocks clinical advice. |
| Zakka et al. (2024) | Original study evaluating the retrieval-augmented Almanac system on 314 clinical questions across nine specialties, with clinician evaluation. | Retrieval from curated medical sources improved factuality, completeness, and usefulness relative to standard general-purpose LLM approaches. | The study focused on clinical questions, whereas CareBridge deliberately handles lower-risk administrative and IT support. Its method supports comparing grounded generation with an ungrounded or keyword baseline. |
| Wang et al. (2024) | PRISMA systematic review of 65 peer-reviewed conversational-LLM health-care studies selected from an initial 820 records. | Applications included summarization, knowledge inquiry, prediction, and administration; reliability, bias, privacy, and acceptability were recurrent concerns. | The reviewed literature contained limited experimental examination of bias and privacy mechanisms. CareBridge includes explicit privacy tests, role separation, safety cases, and administrative workflows. |
| Li et al. (2024) | Systematic review and taxonomy of ChatGPT use in health care. | The authors found only moderate or passing performance across many evaluations and argued that general chatbots were not reliable enough for clinical deployment. | This evidence supports CareBridge's non-diagnostic boundary, approved-context retrieval, and human escalation instead of clinical automation. |
| Haltaufderheide and Ranisch (2024) | Systematic review and meta-aggregative synthesis of 53 records concerning ethical issues in medical LLM applications. | Recurrent concerns included fairness, bias, non-maleficence, transparency, privacy, and convincing but inaccurate output; human oversight was repeatedly recommended. | Ethical requirements depend on the harm potential of each use case. CareBridge confines automation to synthetic appointment and IT-ticket operations and requires deterministic validation. |
| Ayers et al. (2023) | Cross-sectional blinded evaluation of 195 public patient questions; three licensed health professionals compared physician and ChatGPT responses. | Evaluators preferred chatbot responses in 78.6% of 585 evaluations and rated them higher for quality and empathy. | The study used public social-media questions, did not independently evaluate accuracy as its own outcome, and did not test real clinical deployment. CareBridge evaluates service support rather than claiming clinical equivalence. |
| Goodman et al. (2023) | Cross-sectional evaluation of 284 questions written by 33 physicians across 17 specialties. | Chatbot responses received high median accuracy and completeness ratings for questions with clear, guideline-based answers. | Questions were selected by physicians, ratings were subjective, and the experiment covered a limited set of model versions. CareBridge uses a held-out, labeled test set and records failure cases. |
| Martinengo et al. (2023) | Expert-interview study extending a framework for designing, evaluating, and implementing health-care conversational agents. | The framework emphasizes iterative design together with ethics, user involvement, privacy, and security. | The framework is not an effectiveness trial. It nevertheless provides a defensible structure for requirements, role-aware interface design, safety testing, and evaluation reporting. |
| Li et al. (2023) | Systematic review of randomized controlled trials evaluating AI-driven conversational-agent health interventions. | Conversational agents showed feasibility for supporting recovery and health-promotion needs, while reporting quality and trial heterogeneity remained concerns. | The interventions and outcomes varied substantially. CareBridge should avoid generalized health-effect claims and measure its own task-completion, response, usability, and safety outcomes. |
| Babayoff et al. (2023) | Development and evaluation of prediction models intended to improve outpatient appointment schedules by addressing no-shows and appointment duration. | Data-driven scheduling can improve clinic resource use when models address operational variables such as attendance and appointment length. | CareBridge currently demonstrates deterministic booking rather than schedule optimization. Predictive no-show or duration optimization is suitable future work, not a claimed current capability. |

## Research gap derived from the evidence

Prior research often evaluates either clinical question answering, health interventions, or scheduling optimization in isolation. Reviews repeatedly identify reliability, privacy, bias, transparency, and human oversight as unresolved issues. There is less evidence on a single, low-risk, role-aware hospital assistant that combines grounded administrative information, staff IT self-service, deterministic appointment transactions, explicit citations, and safety escalation.

CareBridge AI addresses this scoped gap as an educational prototype. It does not attempt diagnosis. Its contribution is the integration and evaluation of:

1. Retrieval from an approved hospital-service and IT knowledge base
2. Generative phrasing constrained by retrieved context
3. Deterministic appointment and IT-ticket functions
4. Patient/staff role separation
5. Emergency and clinical-advice blocking
6. Comparative evaluation against an offline keyword-retrieval baseline

## Recommended evidence mapping

- **Background and applications:** Wang et al. (2024); Li et al. (2024); Li et al. (2023)
- **RAG methodology:** Yang et al. (2025); Zakka et al. (2024)
- **Patient-response potential:** Ayers et al. (2023); Goodman et al. (2023)
- **Design framework:** Martinengo et al. (2023)
- **Ethics, privacy, and oversight:** Haltaufderheide and Ranisch (2024); Wang et al. (2024)
- **Appointment component and future optimization:** Babayoff et al. (2023)

