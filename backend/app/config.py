
import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables from the project root
load_dotenv(BASE_DIR / ".env")


# Application settings
PROJECT_NAME = "DecisionTrace"
PROJECT_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"


# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL")
