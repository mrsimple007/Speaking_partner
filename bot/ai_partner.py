"""
AI speaking partner (Gemini): session store, prompt and limits.

Sessions live in memory only (like the human-chat engine) and message
text is never written to the database — only a per-day message count
(lingo_ai_usage) is stored, for the free-tier limit and weekly stats.
"""
import asyncio
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from time import time
from typing import Dict, List, Optional, Tuple

from bot import config
from bot.translations import language_name

# Uzbekistan has no DST: a fixed offset is exact.
TASHKENT_TZ = timezone(timedelta(hours=5))
MAX_USER_MESSAGE_CHARS = 800
IDLE_TIMEOUT_SECONDS = 30 * 60


def tashkent_today(now: Optional[datetime] = None) -> date:
    now = now or datetime.now(timezone.utc)
    return now.astimezone(TASHKENT_TZ).date()


@dataclass
class AISession:
    telegram_id: int
    user_db_id: int
    learning_language: str
    native_language: str
    level: str
    ui_language: str
    premium: bool
    history: List[Tuple[str, str]] = field(default_factory=list)
    messages_sent: int = 0
    started_at: float = field(default_factory=time)
    last_active: float = field(default_factory=time)
    recent_topics: List[str] = field(default_factory=list)
    lock: Optional[asyncio.Lock] = None

    def get_lock(self) -> asyncio.Lock:
        # Created lazily inside the running loop (Python 3.9 binds a Lock
        # to the loop that exists when it is constructed).
        if self.lock is None:
            self.lock = asyncio.Lock()
        return self.lock

    def add(self, role: str, text: str) -> None:
        self.history.append((role, text))
        self.last_active = time()

    def trimmed_history(self, max_turns: int) -> List[Tuple[str, str]]:
        """Last `max_turns` turns, starting on a user turn (Gemini expects
        the conversation to open with the user)."""
        hist = self.history[-max_turns:]
        while hist and hist[0][0] != "user":
            hist = hist[1:]
        return hist


class AISessionStore:
    def __init__(self) -> None:
        self._sessions: Dict[int, AISession] = {}

    def get(self, telegram_id: int) -> Optional[AISession]:
        return self._sessions.get(telegram_id)

    def has(self, telegram_id: int) -> bool:
        return telegram_id in self._sessions

    def start(self, session: AISession) -> AISession:
        self._sessions[session.telegram_id] = session
        return session

    def end(self, telegram_id: int) -> Optional[AISession]:
        return self._sessions.pop(telegram_id, None)

    def idle_ids(self, now: Optional[float] = None, timeout: float = IDLE_TIMEOUT_SECONDS) -> List[int]:
        now = now or time()
        return [tid for tid, s in self._sessions.items() if now - s.last_active > timeout]

    def __len__(self) -> int:
        return len(self._sessions)


ai_sessions = AISessionStore()


def remaining_free_messages(used_today: int, premium: bool) -> Optional[int]:
    """None = unlimited (Premium)."""
    if premium:
        return None
    return max(0, config.AI_FREE_DAILY_MESSAGES - used_today)


def _level_phrase(level: str) -> str:
    return "native-like" if level == "native" else f"CEFR {level}"


def build_system_prompt(session: AISession) -> str:
    target = language_name(session.learning_language or "en", "en")
    native = language_name(session.native_language or "", "en") or "unknown"
    return (
        f"You are LingoMatch AI, a friendly speaking partner helping a learner practise {target}.\n"
        f"Learner level: {_level_phrase(session.level or 'B1')}. Learner's native language: {native}.\n"
        "Rules:\n"
        f"- Always reply in {target} only, with vocabulary and grammar suitable for the learner's level.\n"
        "- Keep replies short: 1-3 sentences, then ask exactly ONE follow-up question.\n"
        "- If the learner's last message has mistakes, begin with one line starting with "
        "'✏️ ' that shows only the corrected sentence, then continue the conversation. "
        "If there are no mistakes, skip that line. Do not lecture about grammar.\n"
        "- Be warm, patient and encouraging. Prefer everyday topics.\n"
        "- You are an AI. Never claim to be human. Never ask for personal details "
        "(phone, address, social media, photos).\n"
        "- Politely refuse sexual, hateful or dangerous content and change the topic.\n"
        "- Plain text only, no markdown."
    )


OPENING_INSTRUCTION = (
    "(The learner just started a practice chat. Greet them in one short sentence "
    "and ask one easy, open question to start talking.)"
)


def topic_instruction(topic_text: str) -> str:
    return (
        "(The learner picked this conversation topic. Ask them the first question "
        f"from it in a natural way.)\n{topic_text}"
    )
