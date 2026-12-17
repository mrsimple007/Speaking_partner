"""
Pure Premium helpers (no DB / Telegram imports, so they are unit-testable).

`lingo_users.premium` is only a cached flag. The source of truth is
`premium_until`: a user is Premium only while premium_until is in the
future. A periodic job (see main.py) also flips the flag off in the DB
once it lapses, so admin stats stay accurate.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional


def parse_ts(value) -> Optional[datetime]:
    """Parses a Supabase timestamptz string (or datetime) to an aware datetime."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def is_premium_active(user: Optional[dict], now: Optional[datetime] = None) -> bool:
    """True only if the premium flag is set AND premium_until is in the future.

    A premium flag with no premium_until is treated as active: every code
    path that grants Premium sets premium_until, so a NULL can only come
    from a manual grant in the DB, which we respect as "no expiry".
    """
    if not user or not user.get("premium"):
        return False
    until = parse_ts(user.get("premium_until"))
    if until is None:
        return True
    now = now or datetime.now(timezone.utc)
    return until > now


def compute_premium_until(current_until, days: int, now: Optional[datetime] = None) -> datetime:
    """New expiry when `days` of Premium are purchased.

    Renewals stack on top of any remaining time instead of resetting it:
    paying for 30 days with 10 days left gives 40 days, not 30.
    """
    now = now or datetime.now(timezone.utc)
    current = parse_ts(current_until)
    start = current if current and current > now else now
    return start + timedelta(days=days)
