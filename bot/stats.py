"""
Weekly practice stats — pure computation over rows fetched from the DB.

Counts only queue chats (lingo_matches) and AI usage. Swipe-match chats
aren't tracked in lingo_matches, so they don't appear here.
"""
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Dict, Iterable, List, Optional, Set

from bot.ai_partner import TASHKENT_TZ
from bot.premium_utils import parse_ts

WEEK_DAYS = 7
STREAK_LOOKBACK_DAYS = 30


@dataclass
class WeeklyStats:
    chats: int = 0
    minutes: int = 0
    messages: int = 0
    ai_messages: int = 0
    active_days: int = 0
    streak: int = 0

    @property
    def is_empty(self) -> bool:
        return self.chats == 0 and self.messages == 0 and self.ai_messages == 0


def _local_day(ts) -> Optional[date]:
    dt = parse_ts(ts)
    return dt.astimezone(TASHKENT_TZ).date() if dt else None


def _to_date(value) -> Optional[date]:
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def streak_from_days(days: Set[date], today: date) -> int:
    """Consecutive active days ending today — or yesterday, so the streak
    isn't shown as broken before the user has had a chance to practise today."""
    cursor = today if today in days else today - timedelta(days=1)
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def compute_all(matches: Iterable[dict], message_senders: Iterable[int],
                ai_usage: Iterable[dict], today: date) -> Dict[int, WeeklyStats]:
    """Stats per lingo_users.id.

    `matches` / `ai_usage` may cover up to STREAK_LOOKBACK_DAYS (for the
    streak); counts only include the last WEEK_DAYS days. `message_senders`
    must already be limited to the last WEEK_DAYS days.
    """
    week_start = today - timedelta(days=WEEK_DAYS - 1)
    stats: Dict[int, WeeklyStats] = {}
    active: Dict[int, Set[date]] = {}

    def s(uid: int) -> WeeklyStats:
        return stats.setdefault(uid, WeeklyStats())

    for m in matches:
        day = _local_day(m.get("started_at"))
        if day is None:
            continue
        for uid in (m.get("user1_id"), m.get("user2_id")):
            if uid is None:
                continue
            active.setdefault(uid, set()).add(day)
            if day >= week_start:
                st = s(uid)
                st.chats += 1
                st.minutes += int(m.get("duration_seconds") or 0)  # seconds for now

    for uid in message_senders:
        s(uid).messages += 1

    for row in ai_usage:
        day = _to_date(row.get("day"))
        uid = row.get("user_id")
        if day is None or uid is None or not row.get("messages"):
            continue
        active.setdefault(uid, set()).add(day)
        if day >= week_start:
            s(uid).ai_messages += int(row["messages"])

    for uid, st in stats.items():
        st.minutes = round(st.minutes / 60)
        days = active.get(uid, set())
        st.active_days = len([d for d in days if d >= week_start])
        st.streak = streak_from_days(days, today)
    return stats


def week_label_range(today: date) -> List[date]:
    return [today - timedelta(days=WEEK_DAYS - 1), today]
