import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(".env")
LANGUAGE = os.getenv("LANGUAGE_CODE", "asl").lower()
if LANGUAGE not in ("asl", "rsl"):
    raise ValueError("LANGUAGE_CODE должен быть asl или rsl")

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
MODELS_DIR = Path(os.getenv("MODELS_DIR", "models"))
DATA_PATH = DATA_DIR / ("landmarks_xyz.csv" if LANGUAGE == "asl" else "rsl_xyz.csv")
