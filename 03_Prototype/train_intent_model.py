"""Train and evaluate the CareBridge intent classifier with a fixed held-out split."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import time

from PIL import Image, ImageDraw, ImageFont

from carebridge.intent_data import INTENT_EXAMPLES
from carebridge.intent_model import IntentModel


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
ARTIFACT_DIR = ROOT / "artifacts"
DATA_DIR.mkdir(exist_ok=True)
ARTIFACT_DIR.mkdir(exist_ok=True)


def examples(split):
    return [(text, label) for label, values in INTENT_EXAMPLES.items() for text in values[split]]


def metrics(y_true, y_pred, labels):
    matrix = {actual: {predicted: 0 for predicted in labels} for actual in labels}
    for actual, predicted in zip(y_true, y_pred):
        matrix[actual][predicted] += 1
    per_class = {}
    for label in labels:
        tp = matrix[label][label]
        fp = sum(matrix[a][label] for a in labels if a != label)
        fn = sum(matrix[label][p] for p in labels if p != label)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[label] = {"precision": precision, "recall": recall, "f1": f1, "support": sum(matrix[label].values())}
    accuracy = sum(a == p for a, p in zip(y_true, y_pred)) / len(y_true)
    macro = {name: sum(v[name] for v in per_class.values()) / len(labels) for name in ("precision", "recall", "f1")}
    return matrix, per_class, accuracy, macro


def draw_confusion_matrix(matrix, labels, path):
    cell, left, top = 46, 190, 150
    width, height = left + cell * len(labels) + 30, top + cell * len(labels) + 30
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    short = [label.replace("appointment_", "apt_").replace("patient_information", "patient_info") for label in labels]
    for i, label in enumerate(short):
        draw.text((left + i * cell + 3, 20), label, fill="black", font=font, anchor="la")
        draw.text((5, top + i * cell + 15), label, fill="black", font=font)
    max_value = max(max(row.values()) for row in matrix.values()) or 1
    for r, actual in enumerate(labels):
        for c, predicted in enumerate(labels):
            value = matrix[actual][predicted]
            intensity = int(245 - 170 * value / max_value)
            fill = (intensity, intensity + 5, 255)
            x0, y0 = left + c * cell, top + r * cell
            draw.rectangle((x0, y0, x0 + cell, y0 + cell), fill=fill, outline=(150, 150, 150))
            draw.text((x0 + cell / 2, y0 + cell / 2), str(value), fill="black", font=font, anchor="mm")
    draw.text((width / 2, 5), "Predicted intent", fill="black", font=font, anchor="ma")
    draw.text((5, top - 20), "Actual intent", fill="black", font=font)
    image.save(path)


def draw_learning_curve(points, path):
    image = Image.new("RGB", (900, 520), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    left, top, right, bottom = 80, 50, 850, 450
    draw.line((left, bottom, right, bottom), fill="black", width=2)
    draw.line((left, top, left, bottom), fill="black", width=2)
    draw.text(((left + right) / 2, 485), "Training examples", fill="black", font=font, anchor="mm")
    draw.text((10, 20), "Held-out accuracy", fill="black", font=font)
    max_n = max(n for n, _ in points)
    plotted = []
    for n, accuracy in points:
        x = left + (right - left) * n / max_n
        y = bottom - (bottom - top) * accuracy
        plotted.append((x, y))
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(25, 105, 180))
        draw.text((x, y - 14), f"{accuracy:.2f}", fill="black", font=font, anchor="mm")
        draw.text((x, bottom + 15), str(n), fill="black", font=font, anchor="mm")
    if len(plotted) > 1:
        draw.line(plotted, fill=(25, 105, 180), width=3)
    for value in (0, .25, .5, .75, 1):
        y = bottom - (bottom - top) * value
        draw.text((left - 10, y), f"{value:.2f}", fill="black", font=font, anchor="rm")
    image.save(path)


train = examples("train")
test = examples("test")
labels = sorted(INTENT_EXAMPLES)

with (DATA_DIR / "carebridge_intents_v1.csv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(("text", "intent", "split", "synthetic"))
    for split, rows in (("train", train), ("test", test)):
        for text, label in rows:
            writer.writerow((text, label, split, "true"))

started = time.perf_counter()
model = IntentModel(alpha=1.0).fit(train)
training_seconds = time.perf_counter() - started
model.save(ARTIFACT_DIR / "intent_model.json")

y_true = [label for _, label in test]
predictions = []
latencies = []
for text, _ in test:
    start = time.perf_counter()
    predictions.append(model.predict(text))
    latencies.append((time.perf_counter() - start) * 1000)

matrix, per_class, accuracy, macro = metrics(y_true, predictions, labels)
report = {
    "dataset": {"name": "CareBridge Synthetic Intent Dataset v1", "train": len(train), "test": len(test), "classes": len(labels), "format": "CSV", "license": "CC BY 4.0 for this student project"},
    "model": {"type": "Multinomial Naive Bayes", "alpha": 1.0, "tokenization": "lowercase alphanumeric tokens", "training_seconds": training_seconds},
    "test": {"accuracy": accuracy, "macro": macro, "median_latency_ms": sorted(latencies)[len(latencies) // 2], "predictions": [{"text": text, "actual": actual, "predicted": predicted} for (text, actual), predicted in zip(test, predictions)]},
    "per_class": per_class,
    "confusion_matrix": matrix,
}
(ARTIFACT_DIR / "intent_metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

with (ARTIFACT_DIR / "classification_report.csv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(("intent", "precision", "recall", "f1", "support"))
    for label in labels:
        values = per_class[label]
        writer.writerow((label, values["precision"], values["recall"], values["f1"], values["support"]))

draw_confusion_matrix(matrix, labels, ARTIFACT_DIR / "confusion_matrix.png")

curve = []
for per_class_count in (1, 2, 3, 4, 5, 6):
    subset = [(text, label) for label, values in INTENT_EXAMPLES.items() for text in values["train"][:per_class_count]]
    candidate = IntentModel(alpha=1.0).fit(subset)
    predicted = [candidate.predict(text) for text, _ in test]
    curve.append((len(subset), sum(a == p for a, p in zip(y_true, predicted)) / len(y_true)))
draw_learning_curve(curve, ARTIFACT_DIR / "learning_curve.png")
(ARTIFACT_DIR / "learning_curve.json").write_text(json.dumps(curve, indent=2), encoding="utf-8")

print(json.dumps({"train": len(train), "test": len(test), "classes": len(labels), "accuracy": accuracy, "macro_f1": macro["f1"]}, indent=2))

