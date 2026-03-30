"""
Configuration for Salon Agent
"""
import os
from dotenv import load_dotenv

load_dotenv()

# APIs
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# ElevenLabs is optional - OpenAI TTS is the default
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", None)

# Database
DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/salon.db")

# Salon Info
SALON_NAME = os.getenv("SALON_NAME", "My Salon")
SALON_LOCATION = os.getenv("SALON_LOCATION", "City, Country")
SALON_PHONE = os.getenv("SALON_PHONE", "+1-234-567-8900")
SALON_EMAIL = os.getenv("SALON_EMAIL", "contact@mysalon.com")

# Service Menu (Default - can be loaded from DB)
SERVICE_MENU = {
    "Haircut": {"duration_minutes": 30, "price": 50, "description": "Professional haircut with styling"},
    "Shave": {"duration_minutes": 20, "price": 35, "description": "Traditional barber shave"},
    "Facial": {"duration_minutes": 60, "price": 80, "description": "Relaxing facial treatment"},
    "Hair Coloring": {"duration_minutes": 90, "price": 120, "description": "Professional hair coloring"},
    "Haircut & Shave": {"duration_minutes": 50, "price": 75, "description": "Haircut + shave combo"},
}

# Working Hours (24-hour format)
WORKING_HOURS = {
    "Monday": {"start": 9, "end": 18},
    "Tuesday": {"start": 9, "end": 18},
    "Wednesday": {"start": 9, "end": 18},
    "Thursday": {"start": 9, "end": 18},
    "Friday": {"start": 9, "end": 19},
    "Saturday": {"start": 10, "end": 16},
    "Sunday": {"closed": True},
}

# Time Slot Interval (in minutes)
TIME_SLOT_INTERVAL = 15
