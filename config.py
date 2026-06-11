import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL      = "claude-haiku-4-5-20251001"
CLAUDE_MAX_TOKENS = 600

TICKER            = "EURBRL=X"
HISTORICAL_PERIOD = "2y"
FORECAST_DAYS     = 180

MONTHLY_CHANGE_THRESHOLD = 0.03
DAILY_SPIKE_THRESHOLD    = 0.02

BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
DATA_DIR       = os.path.join(BASE_DIR, "data")
CACHE_FILE     = os.path.join(DATA_DIR, "cache", "claude_cache.json")
HISTORICAL_CSV = os.path.join(DATA_DIR, "historical", "eurbrl_data.csv")
