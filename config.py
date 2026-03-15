import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "instance", "studisync.db")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
MAX_PDF_MB = 20
ALLOWED_EXT = {"pdf"}

DOC_TYPES = ["exam", "summary", "exercise", "solution", "other"]
SEMESTERS = [
    "WS2122", "SS22", "WS2223", "SS23",
    "WS2324", "SS24", "WS2425", "SS25", "WS2526"
]
