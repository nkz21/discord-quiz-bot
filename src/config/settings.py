import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
    DISCORD_GUILD_ID = int(os.getenv("DISCORD_GUILD_ID", 0))
    DATABASE_URL = os.getenv("DATABASE_URL")
    REDIS_URL = os.getenv("REDIS_URL")
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    LLAMA_MODEL = os.getenv("LLAMA_MODEL", "llama3.2")
    
    # Game settings
    QUESTION_TIMEOUT = int(os.getenv("QUESTION_TIMEOUT", 30))
    MAX_PLAYERS = int(os.getenv("MAX_PLAYERS", 50))
    MIN_PLAYERS = int(os.getenv("MIN_PLAYERS", 2))

settings = Settings()
