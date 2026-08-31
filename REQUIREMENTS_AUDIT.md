# INT4203E Group Assignment Requirement Audit

Authoritative source: `00_Instructions/Appendix B_INT4203E_Group_Assignment_Aug_2026.docx`

Status legend: COMPLETE means verified by a current artifact; PARTIAL means implemented but missing required evidence; MISSING means no adequate artifact exists; USER-OWNED means only the group can provide or approve it.

| Requirement | Evidence required | Current status | Corrective action |
|---|---|---|---|
| Group of 3-5, maximum 5 | Names, IDs, signatures, dates, type | USER-OWNED | Keep five-row declaration placeholders and obtain final details. |
| One case study and domain | Case Study 3, one specific domain | COMPLETE | Hospital administrative and IT support domain is fixed. |
| Problem, AI advantage, solution, outcomes | Report introduction and measured comparison | PARTIAL | Retain problem framing; add measured RAG vs no-retrieval evidence. |
| Title and SDG alignment | Accurate title; SDG references | PARTIAL | Title exists; add formal SDG 3 and SDG 9 citations/justification. |
| Abstract <=250 words | Topic, problem, method, actual results, strengths | PARTIAL | Finalize only after evaluation results exist. |
| 4-6 keywords | Report keywords | COMPLETE | Current draft has five. |
| Minimum five articles | Original sources read and cited | PARTIAL | Ten verified citations exist; group must read originals and approve summaries. |
| Research-tool visualization | Citation map or topic cluster screenshot | MISSING | Generate a traceable citation-network visualization from DOI relationships or add exported Litmaps/Connected Papers evidence. |
| Literature summary table | Title/authors/year/link/method/results/narrative | PARTIAL | Markdown matrix exists; rebuild Word table with every required field. |
| Research gap | Explicit synthesis and contribution | PARTIAL | Gap exists but must be tied to measured hallucination reduction. |
| Transformer/model architecture | Technical explanation and configuration | PARTIAL | Add Gemini architecture-level explanation, model ID, context, temperature, output limit, prompt design, and constraints. |
| Training approach | Pre-training/fine-tuning/prompt engineering | PARTIAL | Document that foundation pre-training is external; implement and measure prompt variants plus a trained intent classifier. |
| Context and conversation flow | Diagram, state handling, role flow | PARTIAL | Basic flow exists; add complete intent/action/confirmation/error paths. |
| Intent recognition and response generation | Model, preprocessing, inference, evaluation | MISSING | Add labeled custom conversation-intent dataset, train classifier, save model, and report held-out metrics. |
| Dataset details | Name/source/size/classes/features/format/link/license | MISSING | Create versioned synthetic hospital-intent and evaluation datasets with data card and license. |
| Data preprocessing and cleaning | Reproducible code and report | MISSING | Add normalization, tokenization, duplicate checks, class distribution, and fixed split. |
| Model configuration and training | Code, hyperparameters, optimization | MISSING | Add reproducible intent-model training and prompt-ablation configuration. |
| Inference pipeline | Runnable code | PARTIAL | Integrate trained intent model into chat routing and retain deterministic tools. |
| Evaluation metrics | Response accuracy, relevance, satisfaction, task completion, perplexity | MISSING | Build evaluation harness; Gemini comparison requires API key. |
| Confusion matrix/classification report | Generated from held-out labels | MISSING | Generate after intent-model training. |
| Baseline comparison chart | Proposed system vs baseline | MISSING | Evaluate RAG vs no retrieval with identical prompts. |
| Sample outputs | Labeled screenshots/examples | MISSING | Capture after API evaluation and final UI run. |
| Training curve | Loss/accuracy over training or applicable learning curve | MISSING | Produce learning curve for the trained intent model; explain that Gemini itself is not fine-tuned. |
| Error/failure analysis | False positives/negatives and unsafe cases | MISSING | Generate from held-out and adversarial evaluation sets. |
| Discussion | Interpretation, baseline, limitations, compute, scale, real time | MISSING | Write only from measured results. |
| Ethics | Bias, privacy, fairness, societal impact | PARTIAL | Expand with dataset and model-specific evidence. |
| Working Python prototype | Runnable, commented, documented | PARTIAL | Core tests pass; install/run Streamlit and live Gemini path still require verification. |
| Reproducibility package | Code/notebooks/README/requirements/data instructions | PARTIAL | Add data card, training/evaluation scripts, saved outputs, and notebook or equivalent reproducible script. |
| Workload matrix | Tasks/subtasks and percentages | USER-OWNED | Create template; members must approve percentages. |
| Presentation | 10-15 min + 5 min Q&A, live demo, metrics | MISSING | Build after evaluation. |
| Final report | Journal format, PDF | MISSING | Replace current draft after measured results and group-authored revisions. |
| Final code ZIP | `Group4_INT4203_Code.zip` | MISSING | Package only after clean-environment verification. |
| Turnitin appendix <20% | Turnitin report | USER-OWNED | Group must generate and append before submission. |
| AI acknowledgment <=20% | Tool/purpose/percentage/review confirmation | USER-OWNED | Group must state actual use and rewrite/verify all assisted content. |

## Current conclusion

The current Word document is a planning draft, not a completed assignment. It must not be submitted. Completion requires actual dataset work, training, RAG/no-retrieval evaluation, visual results, group review and authorship, workload allocation, presentation preparation, Turnitin evidence, and final packaging.

