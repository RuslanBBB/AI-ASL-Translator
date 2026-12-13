
import csv
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "landmarks_xyz.csv"

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DATA_PATHS = {
    "ASL": DATA_DIR / "landmarks_xyz.csv",
    "RSL": DATA_DIR / "rsl_landmarks_xyz.csv"
}


def save_sample(label, features, session_id, language="ASL"):

    data_path = DATA_PATHS[language]
    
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

    print("Путь к CSV:", DATA_PATH.resolve())
    print("Размер файла:", DATA_PATH.stat().st_size, "байт")