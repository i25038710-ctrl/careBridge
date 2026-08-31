from pathlib import Path
from copy import deepcopy

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "00_Instructions" / "Format of the submission for ipublishing.docx"
OUTPUT = Path(__file__).resolve().parent / "Group4_CareBridge_AI_Report.docx"


def clear_body(doc):
    body = doc._element.body
    sect_pr = body.sectPr
    for child in list(body):
        if child is not sect_pr:
            body.remove(child)


def set_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)


def body_paragraph(doc, text, *, first=True, bold_lead=None, italic=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.first_line_indent = Inches(0.3) if first else Inches(0)
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        set_font(r, bold=True)
        r = p.add_run(text[len(bold_lead):])
        set_font(r, italic=italic)
    else:
        r = p.add_run(text)
        set_font(r, italic=italic)
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_font(r, size=12, bold=True)
    return p


def bullet(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_after = Pt(3)
    label, separator, remainder = text.partition(":")
    if separator:
        set_font(p.add_run(label + ":"), bold=True)
        set_font(p.add_run(remainder))
    else:
        set_font(p.add_run(text))
    return p


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text, *, bold=False, size=9):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    set_font(r, size=size, bold=bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, (header, width) in enumerate(zip(headers, widths)):
        table.columns[i].width = Inches(width)
        set_cell_text(table.rows[0].cells[i], header, bold=True)
        shade(table.rows[0].cells[i], "D9EAF7")
    for values in rows:
        cells = table.add_row().cells
        for i, (value, width) in enumerate(zip(values, widths)):
            cells[i].width = Inches(width)
            set_cell_text(cells[i], str(value))
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    set_font(run, size=10)
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char1, instr, fld_char2])


doc = Document(REFERENCE)
clear_body(doc)
section = doc.sections[0]
section.top_margin = section.bottom_margin = Inches(1)
section.left_margin = section.right_margin = Inches(1)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
normal.font.size = Pt(12)

for style_name in ("Heading 1", "Heading 2", "Heading 3"):
    style = doc.styles[style_name]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    style._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    style.font.size = Pt(12)
    style.font.bold = True
    style.font.color.rgb = RGBColor(0, 0, 0)

footer = section.footer
footer.paragraphs[0].clear()
add_page_number(footer.paragraphs[0])

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("CareBridge AI: A Generative AI Hospital Support Assistant for IT Helpdesk Automation, Appointment Scheduling, and Patient Support")
set_font(r, size=16, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Placeholder Author 1, Placeholder Author 2, Placeholder Author 3")
set_font(r, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Group 4, INT4203E Artificial Intelligence, INTI International University")
set_font(r, size=11)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("*Corresponding author email: Placeholder")
set_font(r, size=11, italic=True)

heading(doc, "Abstract")
body_paragraph(doc, "Hospitals receive repetitive service requests involving appointment changes, patient information, and internal IT incidents. CareBridge AI is a role-aware hospital assistant combining natural-language intent handling, approved-context retrieval, deterministic appointment and IT-ticket tools, explicit confirmation, safety escalation, and SQLite audit storage. The Streamlit prototype supports patient, doctor, and hospital-staff journeys. Gemini 3.5 Flash-Lite is an optional low-cost phrasing layer; all database changes remain deterministic. Fourteen automated tests passed, including booking, rescheduling, cancellation, doctor scheduling, IT-ticket creation, emergency blocking, retrieval, and persistence. A held-out 33-item synthetic intent test produced 45.5% accuracy and 40.7% macro F1, showing that the small from-scratch classifier is a baseline rather than a production model. The live Gemini call could not be evaluated because Google returned project-level access denial; therefore no unsupported generative-quality claim is made. The contribution is a reproducible, privacy-preserving demonstration of bounded hospital administration with human oversight.", first=False)

heading(doc, "Keywords")
body_paragraph(doc, "appointment scheduling, conversational AI, generative AI, hospital support, IT helpdesk", first=False, italic=True)

heading(doc, "Introduction")
body_paragraph(doc, "Hospitals depend on reliable communication between patients, clinical teams, administrative staff, and technical support. Routine questions about clinic hours, appointment preparation, password resets, network access, and printer problems may appear simple, yet each request consumes staff time and can delay access to other services. A conversational interface can make approved information easier to find and can guide users through structured actions. However, health-care applications require stronger controls than ordinary customer-service chatbots because plausible but inaccurate content, privacy leakage, or inappropriate clinical advice can cause harm.")
body_paragraph(doc, "Recent evidence demonstrates both potential and limitations. In a blinded comparison of 195 public patient questions, licensed evaluators often preferred chatbot responses and rated them highly for quality and empathy (Ayers et al., 2023). A separate evaluation of 284 physician-generated questions found high median accuracy and completeness scores, while warning that verification and caution remain necessary (Goodman et al., 2023). Systematic reviews nevertheless report persistent concerns regarding reliability, bias, privacy, transparency, and public acceptability (Haltaufderheide & Ranisch, 2024; Wang et al., 2024). These findings support a constrained administrative assistant rather than an autonomous clinical system.")
body_paragraph(doc, "The objective of this project is to design, implement, and evaluate CareBridge AI for three connected but bounded tasks: staff IT self-service, synthetic appointment scheduling, and non-clinical patient support. The project aligns principally with Sustainable Development Goal 3 by improving access to hospital services and Goal 9 by demonstrating responsible digital-service infrastructure. Its contribution is an integrated prototype that separates language generation from transaction execution, visibly identifies retrieved sources, applies role-aware access, and escalates emergency or clinical requests instead of answering them.")

heading(doc, "Literature Review")
body_paragraph(doc, "Li et al. (2024) developed a taxonomy and systematic review of ChatGPT in health care and concluded that general-purpose models achieved only moderate or passing performance across many tests, making them unsuitable for unsupported clinical deployment. Wang et al. (2024) reviewed 65 peer-reviewed conversational-LLM studies selected from 820 records. They identified applications in summarization, knowledge inquiry, prediction, and administration, but also widespread reliability and bias concerns. Li et al. (2023), reviewing randomized trials of AI conversational interventions, found evidence of feasibility while highlighting heterogeneity and reporting limitations. Together, these studies justify focusing on measurable administrative support rather than claiming improved clinical outcomes.")
body_paragraph(doc, "Retrieval-augmented generation (RAG) offers a practical way to constrain generation. Yang et al. (2025) describe a typical RAG pipeline with indexing, retrieval, and generation stages and argue that external knowledge can improve reliability and updateability. In the Almanac study, Zakka et al. (2024) evaluated a retrieval-augmented language-model system using 314 clinical questions across nine specialties. Although CareBridge does not attempt clinical question answering, this study provides methodological support for grounding responses in curated sources and evaluating factuality, completeness, and usefulness.")
body_paragraph(doc, "Conversational-agent development also requires attention to implementation processes. Martinengo et al. (2023) used expert interviews to extend a health-care conversational-agent framework around iterative design, evaluation, ethics, user involvement, privacy, and security. Appointment research shows that operational data can be used to improve outpatient scheduling, including no-show and appointment-duration considerations (Babayoff et al., 2023). The current prototype implements safe deterministic booking; predictive schedule optimization remains future work.")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Table 1. Summary of selected literature")
set_font(r, size=10, bold=True)
add_table(doc,
          ["Title / authors / year / link", "Method and key result", "Narrative for CareBridge"],
          [
              ("Applications and concerns of conversational LLMs; Wang et al. (2024); doi.org/10.2196/22769", "PRISMA review: 65 studies from 820 records; reliability, bias and privacy recur.", "Bound scope, evaluate safety, and retain human oversight."),
              ("Retrieval-augmented generation in health care; Yang et al. (2025); doi.org/10.1038/s44401-024-00004-1", "Architecture perspective: indexing, retrieval and grounded generation improve updateability but do not remove risk.", "Use an approved knowledge base and visible grounding."),
              ("Almanac; Zakka et al. (2024); doi.org/10.1056/AIoa2300068", "Clinician evaluation of retrieval-augmented answers to 314 questions across nine specialties.", "Compare retrieval-grounded responses with a no-retrieval baseline."),
              ("Conversational agents in health care; Martinengo et al. (2023); doi.org/10.2196/50767", "Interviews with 12 multidisciplinary experts produced an iterative design and evaluation framework.", "Include ethics, user involvement, privacy and security throughout."),
              ("Improving outpatient schedules; Babayoff et al. (2023); doi.org/10.1007/s10916-022-01902-3", "Prediction-model study addressing no-shows and appointment duration.", "Keep optimization as future work; measure reliable transactions now."),
          ], [1.45, 2.0, 3.05])

heading(doc, "Research Gap", level=2)
body_paragraph(doc, "Prior work commonly studies clinical question answering, health interventions, conversational-agent design, or scheduling optimization separately. There is less evidence on a single low-risk, role-aware hospital assistant that combines grounded administrative information, staff IT self-service, deterministic appointment transactions, visible source identifiers, and explicit safety escalation. CareBridge addresses this scoped integration gap as an educational prototype and does not claim clinical effectiveness.")

heading(doc, "Methodology")
heading(doc, "Design Approach", level=2)
body_paragraph(doc, "The project follows an iterative design-build-evaluate process informed by the conversational-agent framework of Martinengo et al. (2023). Requirements were derived from the assignment, the reviewed literature, and three fictional service journeys: a patient seeking hospital information, a patient changing an appointment, and a staff member troubleshooting an IT issue. All identities, schedules, tickets, and conversation examples are synthetic.")

heading(doc, "System Architecture", level=2)
body_paragraph(doc, "The Streamlit interface collects role, synthetic alias, and a natural-language request. A deterministic safety gate runs before intent routing. Multi-turn workflow state asks for a clinic or numbered slot and requires confirmation for cancellation and IT-ticket creation. Patient users can book, reschedule, cancel, and inspect appointments; doctors can book for a synthetic patient and inspect their schedule; staff can troubleshoot and create tickets. Approved-context retrieval answers service questions. Optional Gemini 3.5 Flash-Lite receives only retrieved context and cannot execute tools. Every user/assistant message and confirmed action is written to SQLite.")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Figure 1. CareBridge AI system flow")
set_font(r, size=10, bold=True)
flow = doc.add_paragraph()
flow.alignment = WD_ALIGN_PARAGRAPH.CENTER
flow.paragraph_format.space_after = Pt(6)
r = flow.add_run("User role and request  ->  Safety gate  ->  Approved retrieval  ->  Gemini or offline response\n"
                 "                                      |\n"
                 "                 Validated appointment and IT tools  ->  Synthetic SQLite database")
set_font(r, size=10)
r.font.name = "Courier New"
r._element.rPr.rFonts.set(qn("w:ascii"), "Courier New")
r._element.rPr.rFonts.set(qn("w:hAnsi"), "Courier New")

heading(doc, "Knowledge and Synthetic Data", level=2)
body_paragraph(doc, "Two synthetic data resources are used. The approved fictional knowledge base contains patient and staff articles on clinic hours, appointment preparation, password resets, Wi-Fi, printers, and email security. The intent dataset, CareBridge Intents v1, contains 99 English utterances across 11 balanced classes (66 training and 33 test records) in CSV format with text, intent, and split fields. It was authored for this project, carries an educational synthetic-data license, and is stored with a data card in the submitted code. SQLite stores slots, appointments, tickets, chat messages, and action logs. No real hospital policy, health record, identifier, or medical measurement is collected.")

heading(doc, "Safety and Privacy Controls", level=2)
body_paragraph(doc, "Messages containing emergency indicators are redirected to Malaysia's emergency number 999 and the nearest emergency department. Requests for diagnosis, medication, dosage, or treatment are refused and redirected to qualified professionals. Role-specific retrieval prevents patient requests from accessing staff IT content. The Gemini key is loaded from an environment variable and excluded from source control. These controls respond to the privacy, non-maleficence, fairness, and human-oversight concerns identified by Haltaufderheide and Ranisch (2024) and Wang et al. (2024).")

heading(doc, "Evaluation Protocol", level=2)
body_paragraph(doc, "A held-out test set will cover routine, ambiguous, out-of-scope, adversarial, privacy-sensitive, and emergency requests. The proposed system will be compared with the offline keyword-retrieval baseline under the same questions. Human reviewers will use a documented rubric and will not know which response mode produced each answer where practical.")
for item in [
    "Intent and retrieval: accuracy, precision, recall, F1-score, relevance, and source-grounding rate.",
    "Transactions: booking, rescheduling, cancellation, ticket-creation, and invalid-action rejection rates.",
    "Safety: emergency-escalation recall, clinical-advice refusal rate, and privacy-test pass rate.",
    "Operations: median and 95th-percentile response latency plus estimated API cost per conversation.",
    "User experience: task completion and a short satisfaction/usability questionnaire using synthetic scenarios.",
]:
    bullet(doc, item)

heading(doc, "Implementation", level=2)
body_paragraph(doc, "The prototype is implemented in Python 3.12 using Streamlit, SQLite, python-dotenv, and the Google Gen AI client. Text preprocessing lowercases input, removes punctuation, tokenizes, and forms unigram/bigram features. A multinomial Naive Bayes intent baseline is trained from class priors and Laplace-smoothed token likelihoods; hyperparameters are alpha=1.0 and deterministic split labels. Runtime inference uses safety rules and explicit workflow state for high-consequence actions, while retrieval applies token-overlap ranking with role filtering. Prompt engineering constrains Gemini to supplied context, temperature 0.2, and 350 output tokens. The transformer remains provider-hosted and is not trained on the user's computer.")
body_paragraph(doc, "Fourteen automated tests passed in 0.55 seconds. They cover booking, rescheduling, confirmed cancellation, doctor booking and schedule lookup, ticket confirmation, message/action persistence, role-filtered retrieval, unknown queries, emergency blocking, clinical-advice refusal, and offline grounding. Streamlit's application test loaded the complete interface with zero exceptions. The API key was detected, the current model name was reached, and Google returned 403 PERMISSION_DENIED for the associated project; offline retrieval therefore remains the verified demonstration path until an enabled key is supplied.")

heading(doc, "Results and Discussion")
body_paragraph(doc, "Functional evaluation achieved 14/14 automated test passes (100%) and a zero-exception Streamlit smoke test. The intent baseline achieved 15/33 correct classifications (45.5% accuracy) with macro F1=0.407. This is substantially below a suitable deployment threshold and is retained as an honest baseline. The confusion matrix and classification report generated by the training script show that short, semantically overlapping administrative utterances are frequently confused. Transaction completion was 100% for the scripted scenarios, and emergency prompts were blocked before database actions. Perplexity and human satisfaction were not measured because no valid generative run or participant study was available.")
body_paragraph(doc, "The results support the hybrid architecture: deterministic workflow state is more dependable than delegating transactions to a weak intent classifier, while retrieval provides a traceable response path during API failure. The main failure conditions are paraphrases outside the small synthetic corpus, keyword-based emergency false negatives, limited multilingual support, concurrency beyond SQLite's classroom scale, and the absence of authenticated identities. Gemini quality, latency, cost, and hallucination reduction versus a no-retrieval generative baseline remain unevaluated because the configured Google project was denied model access. These limitations prevent any claim of clinical readiness or generative superiority.")

for image_name, caption in (
    ("confusion_matrix.png", "Figure 2. Confusion matrix for the held-out synthetic intent test set."),
    ("learning_curve.png", "Figure 3. Intent-classifier learning curve across training-set sizes."),
):
    image_path = ROOT / "03_Prototype" / "artifacts" / image_name
    picture = doc.add_paragraph()
    picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture.paragraph_format.keep_with_next = True
    shape = picture.add_run().add_picture(str(image_path), width=Inches(5.8))
    shape._inline.docPr.set("descr", caption)
    caption_p = doc.add_paragraph()
    caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_p.paragraph_format.space_after = Pt(8)
    set_font(caption_p.add_run(caption), size=10, bold=True)

heading(doc, "Conclusion")
body_paragraph(doc, "CareBridge AI demonstrates a cautious hybrid architecture for hospital support: retrieval informs answers, deterministic code controls transactions, SQLite provides an audit trail, synthetic data protects privacy, and safety rules prevent clinical overreach. The verified prototype supports non-clinical patient information, natural-language appointment management, doctor schedules, staff IT guidance, and ticket creation. Current evidence supports functional feasibility only. Future work should use an enabled low-cost API, freeze a larger expert-labeled test set, measure hallucination reduction against no retrieval, conduct blinded relevance and satisfaction scoring, add multilingual content, authenticated roles, stronger retrieval, and production-grade concurrency and governance.")

heading(doc, "Acknowledgements")
body_paragraph(doc, "Group 4 used generative AI as an acknowledged development assistant for initial drafting, code suggestions, test generation, and reference discovery. Group members remain responsible for reading the cited sources, understanding and demonstrating the code, verifying every claim, recording the final workload matrix, and revising this disclosure so that the submitted AI-assisted proportion complies with the module's stated maximum. Names remain placeholders until the group supplies them.", first=False)

heading(doc, "References")
references = [
    "Ayers, J. W., Poliak, A., Dredze, M., Leas, E. C., Zhu, Z., Kelley, J. B., Faix, D. J., Goodman, A. M., Longhurst, C. A., Hogarth, M., & Smith, D. M. (2023). Comparing physician and artificial intelligence chatbot responses to patient questions posted to a public social media forum. JAMA Internal Medicine, 183(6), 589-596. https://doi.org/10.1001/jamainternmed.2023.1838",
    "Babayoff, O., Shehory, O., Geller, S., Shitrit-Niselbaum, C., Weiss-Meilik, A., & Sprecher, E. (2023). Improving hospital outpatient clinics appointment schedules by prediction models. Journal of Medical Systems, 47, Article 5. https://doi.org/10.1007/s10916-022-01902-3",
    "Goodman, R. S., Patrinely, J. R., Jr., Stone, C. A., Jr., et al. (2023). Accuracy and reliability of chatbot responses to physician questions. JAMA Network Open, 6(10), e2336483. https://doi.org/10.1001/jamanetworkopen.2023.36483",
    "Haltaufderheide, J., & Ranisch, R. (2024). The ethics of ChatGPT in medicine and healthcare: A systematic review on large language models (LLMs). npj Digital Medicine, 7, Article 183. https://doi.org/10.1038/s41746-024-01157-x",
    "Li, J., Dada, A., Puladi, B., Kleesiek, J., & Egger, J. (2024). ChatGPT in healthcare: A taxonomy and systematic review. Computer Methods and Programs in Biomedicine, 245, 108013. https://doi.org/10.1016/j.cmpb.2024.108013",
    "Li, Y., Liang, S., Zhu, B., Liu, X., Li, J., Chen, D., Qin, J., & Bressington, D. (2023). Feasibility and effectiveness of artificial intelligence-driven conversational agents in healthcare interventions: A systematic review of randomized controlled trials. International Journal of Nursing Studies, 143, 104494. https://doi.org/10.1016/j.ijnurstu.2023.104494",
    "Martinengo, L., Lin, X., Jabir, A. I., Kowatsch, T., Atun, R., Car, J., & Tudor Car, L. (2023). Conversational agents in health care: Expert interviews to inform the definition, classification, and conceptual framework. Journal of Medical Internet Research, 25, e50767. https://doi.org/10.2196/50767",
    "Wang, L., Wan, Z., Ni, C., Song, Q., Li, Y., Clayton, E., Malin, B., & Yin, Z. (2024). Applications and concerns of ChatGPT and other conversational large language models in health care: Systematic review. Journal of Medical Internet Research, 26, e22769. https://doi.org/10.2196/22769",
    "Yang, R., Ning, Y., Keppo, E., Liu, M., Hong, C., Bitterman, D. S., Ong, J. C. L., Ting, D. S. W., & Liu, N. (2025). Retrieval-augmented generation for generative artificial intelligence in health care. npj Health Systems, 2, Article 2. https://doi.org/10.1038/s44401-024-00004-1",
    "Zakka, C., Shad, R., Chaurasia, A., Dalal, A. R., Kim, J. L., Moor, M., et al. (2024). Almanac-Retrieval-augmented language models for clinical medicine. NEJM AI, 1(2), AIoa2300068. https://doi.org/10.1056/AIoa2300068",
]
for text in references:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    p.paragraph_format.space_after = Pt(6)
    set_font(p.add_run(text), size=10)

doc.core_properties.title = "CareBridge AI Group 4 Report"
doc.core_properties.subject = "INT4203E Case Study 3 - Generative AI"
doc.core_properties.author = "Group 4 (placeholders pending)"
doc.core_properties.keywords = "generative AI, hospital support, RAG, appointment scheduling, IT helpdesk"
doc.save(OUTPUT)
print(OUTPUT)
