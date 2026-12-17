"""
Test setup. Env vars are set BEFORE any bot module is imported:
bot/config.py calls load_dotenv(), which never overrides variables that
already exist, so this keeps the real .env (tokens, Supabase URL) out of
tests. No test talks to Telegram or Supabase — all I/O is mocked.
"""
import asyncio
import os
import sys
from pathlib import Path

os.environ["BOT_TOKEN"] = "TEST_BOT_TOKEN"
os.environ["SUPABASE_URL"] = "https://example.supabase.co"
os.environ["SUPABASE_SERVICE_KEY"] = "TEST_SUPABASE_KEY"
os.environ["ADMIN_IDS"] = "1000"
os.environ["NOTIFICATION_ADMIN_IDS"] = ""
os.environ["ADMIN_CHAT_ID"] = "1000"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


# One shared loop for all tests: on Python 3.9, asyncio.Lock() (used by
# MatchingEngine) binds to the current loop at creation, so a fresh
# asyncio.run() loop per call would break it.
_LOOP = asyncio.new_event_loop()
asyncio.set_event_loop(_LOOP)


def run(coro):
    return _LOOP.run_until_complete(coro)
