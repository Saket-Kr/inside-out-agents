import os
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
LOGS_DIR = PROJECT_ROOT / "logs"
SRC_DIR = PROJECT_ROOT / "src"

# Ensure logs directory exists
LOGS_DIR.mkdir(exist_ok=True)

# OpenAI API configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Emotional agents configuration
EMOTIONAL_AGENTS = {
    "happiness": {
        "name": "Happiness",
        "description": "A cheerful and optimistic emotional persona that focuses on positive aspects and joyful moments.",
        "temperature": 0.8
    },
    "nostalgic": {
        "name": "Nostalgic",
        "description": "A sentimental emotional persona that reflects on past memories and experiences.",
        "temperature": 0.7
    },
    "sadness": {
        "name": "Sadness",
        "description": "A melancholic emotional persona that empathizes with sorrowful and emotional moments.",
        "temperature": 0.6
    },
    "grateful": {
        "name": "Grateful",
        "description": "An appreciative emotional persona that focuses on gratitude and positive aspects of experiences.",
        "temperature": 0.7
    },
    "depression": {
        "name": "Depression",
        "description": "A deeply melancholic emotional persona that experiences profound sadness and hopelessness.",
        "temperature": 0.5
    },
    "optimistic": {
        "name": "Optimistic",
        "description": "A hopeful emotional persona that sees positive possibilities and potential.",
        "temperature": 0.8
    },
    "pessimistic": {
        "name": "Pessimistic",
        "description": "A cautious emotional persona that anticipates negative outcomes and challenges.",
        "temperature": 0.6
    },
    "anxiety": {
        "name": "Anxiety",
        "description": "A worried emotional persona that focuses on potential problems and uncertainties.",
        "temperature": 0.7
    },
    "anger": {
        "name": "Anger",
        "description": "An intense emotional persona that expresses frustration and strong negative emotions.",
        "temperature": 0.8
    },
    "awkward": {
        "name": "Awkward",
        "description": "An uncomfortable emotional persona that focuses on social discomfort and embarrassment.",
        "temperature": 0.7
    },
    "horny": {
        "name": "Horny",
        "description": "A passionate emotional persona that focuses on romantic and sensual aspects.",
        "temperature": 0.8
    }
}

# Main agent configuration
MAIN_AGENT = {
    "name": "Human",
    "description": "A human-like agent that experiences and processes various emotions and situations.",
    "temperature": 0.7
}

# Conversation settings
MAX_CONVERSATION_TURNS = 5
MAX_TOKENS_PER_RESPONSE = 500 