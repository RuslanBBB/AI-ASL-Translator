
import csv
import os
import json
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()
DATA_PATH = Path(os.getenv("DATA_DIR", "data")) / "landmarks_xyz.csv"


def log_sample(message):
    fields = {item.expression: item.value for item in message.interpolations}
    print(json.dumps(fields, ensure_ascii=False))


def save_sample(label, features, session_id):
    if len(features) != 63:
        raise ValueError("Ожидалось 63 признака")

    need_header = (
        not DATA_PATH.exists()
        or DATA_PATH.stat().st_size == 0
    )

    with open(DATA_PATH, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if need_header:
            header = ["label", "session_id"]

            for i in range(21):
                header.append(f"x{i}")
                header.append(f"y{i}")
                header.append(f"z{i}")

            writer.writerow(header)

        writer.writerow([label, session_id] + features)

    log_sample(t"{label} {session_id}")
    print("Путь к CSV:", DATA_PATH.resolve())
    print("Размер файла:", DATA_PATH.stat().st_size, "байт")