import csv
import json
from string.templatelib import Template
from backend.config import DATA_PATH
from backend.preprocessing import COORDINATE_COLUMNS


def log_sample(message: Template):
    fields = {item.expression: item.value for item in message.interpolations}
    print(json.dumps(fields, ensure_ascii=False))


def save_sample(label, features, session_id):
    if len(features) != 63:
        raise ValueError("Ожидалось 63 признака")

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    need_header = (
        not DATA_PATH.exists()
        or DATA_PATH.stat().st_size == 0
    )

    with open(DATA_PATH, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if need_header:
            writer.writerow(["label", "session_id"] + COORDINATE_COLUMNS)

        writer.writerow([label, session_id] + features)

    log_sample(t"{label} {session_id}")
