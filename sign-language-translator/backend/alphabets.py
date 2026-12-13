from typing import Literal

Language = Literal["ASL", "RSL"]

ALPHABET = {
    "ASL": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "RSL": "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
}

# Letters without a single-frame training class.
MOTION = {"ASL": "JZ", "RSL": "ЁЗЙКЦЩЪЬ"}
