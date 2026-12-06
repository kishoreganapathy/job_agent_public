import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
INTERESTS_PATH = BASE_DIR / "data" / "interests.txt"
SEEN_PATH = BASE_DIR / "data" / "seen_jobs.json"
MIN_SCORE = int(os.getenv("MIN_SCORE", "10"))
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

MAX_JOBS_PER_RUN = int(os.getenv("MAX_JOBS_PER_RUN", "15"))


WEB_QUERIES = [
    # Software Development
    "Software Development Engineer Intern India",
    "Software Engineer Intern India",
    "SDE Intern 2027 India",
    "SWE Intern India",
    "Backend Developer Intern India",
    "Frontend Developer Intern India",
    "Full Stack Developer Intern India",

    # Specialized Engineering
    "AI Engineer Intern India",
    "Machine Learning Engineer Intern India",
    "Deep Learning Intern India",
    "Data Engineer Intern India",
    "DevOps Engineer Intern India",
    "Cloud Engineer Intern India",
    "Platform Engineer Intern India",

    # Forward Deployed & Applied Engineering
    "Forward Deployed Engineer Intern India",
    "Solutions Engineer Intern India",
    "Applied AI Engineer Intern India",
    "AI Software Engineer Intern India",

    # General internships
    "Technology Intern India 2027",
    "Computer Science Engineering Internship India",
    "Software Engineering Intern Remote India",

    # International & Remote
    "SWE Intern Europe",
    "Software Engineer Intern Remote Worldwide",
    "AI ML Intern Remote Worldwide",
]
REMOTE_KEYWORDS = ["python", "machine learning"]