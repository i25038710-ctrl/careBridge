# CareBridge Synthetic Intent Dataset v1

## Purpose

This dataset supports reproducible training and held-out evaluation of the CareBridge intent classifier. It covers appointment actions, non-clinical patient information, four IT categories, emergency escalation, clinical-advice refusal, and unrelated requests.

## Source and collection

The examples are custom synthetic utterances written for the INT4203E Group 4 prototype. They do not come from patients, staff, hospital logs, electronic health records, or a production service. No personal or medical records are included.

## Structure

- Format: UTF-8 CSV
- Columns: `text`, `intent`, `split`, `synthetic`
- Classes: 11
- Training examples: 66
- Held-out test examples: 33
- Split: fixed, stratified, three held-out examples per class
- Features: lowercase alphanumeric unigram and bigram tokens converted to multinomial token counts

## License

CC BY 4.0 for this student project. Cite the dataset as: Group 4. (2026). *CareBridge Synthetic Intent Dataset v1* [Data set]. INT4203E Artificial Intelligence.

## Limitations

The dataset is small, English-only, synthetic, and templated. It cannot demonstrate real-world hospital generalization, demographic fairness, multilingual performance, or clinical safety. Similar vocabulary across train and test may inflate performance. Report these limitations and do not call the classifier production-ready.

## Ethical use

Use only for education, testing, and demonstration. Do not infer health status or deploy it for clinical triage. Emergency routing requires broader, professionally validated testing before any real-world use.
