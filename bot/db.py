"""
Thin data-access layer around the Supabase client.
All functions are sync (supabase-py is sync); they're called from
async handlers via run_in_executor where needed, but for MVP scale
we just call them directly (PostgREST calls are fast enough).
"""
import asyncio
import secrets
import string
from datetime import datetime, timedelta, timezone
from typing import Optional

from supabase import create_client, Client

from bot import config
from bot.premium_utils import compute_premium_until

supabase: Client = create_client(config.SUPABASE_URL, config.SUPABASE_SERVICE_KEY)


# ---------------------------------------------------------------
# USERS
# ---------------------------------------------------------------
def get_user_by_telegram_id(telegram_id: int) -> Optional[dict]:
    res = (
        supabase.table("lingo_users")
        .select("*")
        .eq("telegram_id", telegram_id)
        .limit(1)
        .execute()
    )
    return res.data[0] if res.data else None


def create_user(
    telegram_id: int,
    ui_language: str = "en",
    first_name: str = "",
    last_name: str = "",
    username: str = "",
) -> dict:
    res = (
        supabase.table("lingo_users")
        .insert(
            {
                "telegram_id": telegram_id,
                "ui_language": ui_language,
                "native_language": "",
                "first_name": first_name or "",
                "last_name": last_name or "",
                "username": username or "",
            }
        )
        .execute()
    )
    return res.data[0]


def get_or_create_user(
    telegram_id: int,
    ui_language: str = "en",
    first_name: str = "",
    last_name: str = "",
    username: str = "",
) -> dict:
    user = get_user_by_telegram_id(telegram_id)
    if user:
        return user
    return create_user(telegram_id, ui_language, first_name, last_name, username)


def set_premium_filters(telegram_id: int, filter_gender, filter_interests: list) -> None:
    supabase.table("lingo_users").update(
        {"filter_gender": filter_gender, "filter_interests": filter_interests}
    ).eq("telegram_id", telegram_id).execute()


def update_user(telegram_id: int, fields: dict) -> dict:
    fields["last_active"] = datetime.now(timezone.utc).isoformat()
    res = (
        supabase.table("lingo_users")
        .update(fields)
        .eq("telegram_id", telegram_id)
        .execute()
    )
    return res.data[0] if res.data else None


def touch_last_active(telegram_id: int) -> None:
    supabase.table("lingo_users").update(
        {"last_active": datetime.now(timezone.utc).isoformat()}
    ).eq("telegram_id", telegram_id).execute()


def set_status(telegram_id: int, status: str) -> None:
    supabase.table("lingo_users").update({"status": status}).eq(
        "telegram_id", telegram_id
    ).execute()


def delete_user(telegram_id: int) -> None:
    supabase.table("lingo_users").delete().eq("telegram_id", telegram_id).execute()


# ---------------------------------------------------------------
# INTERESTS
# ---------------------------------------------------------------
def get_all_interests() -> list:
    res = supabase.table("lingo_interests").select("*").order("id").execute()
    return res.data or []


def set_user_interests(user_id: int, interest_codes: list) -> None:
    # clear existing
    supabase.table("lingo_user_interests").delete().eq("user_id", user_id).execute()
    if not interest_codes:
        return
    interests = get_all_interests()
    code_to_id = {i["code"]: i["id"] for i in interests}
    rows = [
        {"user_id": user_id, "interest_id": code_to_id[c]}
        for c in interest_codes
        if c in code_to_id
    ]
    if rows:
        supabase.table("lingo_user_interests").insert(rows).execute()


def get_user_interests(user_id: int) -> list:
    res = (
        supabase.table("lingo_user_interests")
        .select("interest_id, lingo_interests(code, name)")
        .eq("user_id", user_id)
        .execute()
    )
    return [row["lingo_interests"]["code"] for row in (res.data or []) if row.get("lingo_interests")]


# ---------------------------------------------------------------
# MATCHES
# ---------------------------------------------------------------
def create_match(user1_id: int, user2_id: int) -> dict:
    res = (
        supabase.table("lingo_matches")
        .insert({"user1_id": user1_id, "user2_id": user2_id})
        .execute()
    )
    return res.data[0]


def end_match(match_id: int, reason: str) -> None:
    match_res = supabase.table("lingo_matches").select("started_at").eq("id", match_id).execute()
    duration = None
    if match_res.data:
        started_at = datetime.fromisoformat(match_res.data[0]["started_at"].replace("Z", "+00:00"))
        duration = int((datetime.now(timezone.utc) - started_at).total_seconds())
    supabase.table("lingo_matches").update(
        {
            "ended_at": datetime.now(timezone.utc).isoformat(),
            "end_reason": reason,
            "duration_seconds": duration,
        }
    ).eq("id", match_id).execute()


def log_message(match_id: int, sender_id: int) -> None:
    supabase.table("lingo_messages").insert(
        {"match_id": match_id, "sender_id": sender_id}
    ).execute()


# ---------------------------------------------------------------
# REPORTS
# ---------------------------------------------------------------
def create_report(reporter_id: int, reported_id: int, reason: str, match_id: Optional[int] = None) -> None:
    supabase.table("lingo_reports").insert(
        {
            "reporter_id": reporter_id,
            "reported_id": reported_id,
            "reason": reason,
            "match_id": match_id,
        }
    ).execute()
    # increment report_count on the reported user
    user_res = supabase.table("lingo_users").select("id, report_count").eq("id", reported_id).execute()
    if user_res.data:
        current = user_res.data[0]["report_count"] or 0
        supabase.table("lingo_users").update({"report_count": current + 1}).eq(
            "id", reported_id
        ).execute()


# ---------------------------------------------------------------
# PAYMENTS
# ---------------------------------------------------------------
def create_payment(user_id: int, method: str, amount, currency: str) -> dict:
    res = (
        supabase.table("lingo_payments")
        .insert(
            {
                "user_id": user_id,
                "method": method,
                "amount": amount,
                "currency": currency,
                "status": "pending",
            }
        )
        .execute()
    )
    return res.data[0]


def attach_payment_proof(payment_id: int, file_id: str) -> None:
    supabase.table("lingo_payments").update({"proof_screenshot_file_id": file_id}).eq(
        "id", payment_id
    ).execute()


def confirm_payment(payment_id: int, admin_note: str = "") -> dict:
    res = (
        supabase.table("lingo_payments")
        .update(
            {
                "status": "confirmed",
                "confirmed_at": datetime.now(timezone.utc).isoformat(),
                "admin_note": admin_note,
            }
        )
        .eq("id", payment_id)
        .execute()
    )
    return res.data[0] if res.data else None


def reject_payment(payment_id: int, admin_note: str = "") -> None:
    supabase.table("lingo_payments").update(
        {"status": "rejected", "admin_note": admin_note}
    ).eq("id", payment_id).execute()


def get_pending_payment_for_user(user_id: int) -> Optional[dict]:
    res = (
        supabase.table("lingo_payments")
        .select("*")
        .eq("user_id", user_id)
        .eq("status", "pending")
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )
    return res.data[0] if res.data else None


def activate_premium(telegram_id: int, days: int) -> datetime:
    """Grants `days` of Premium, stacked on top of any time still left.
    Returns the new expiry."""
    res = (
        supabase.table("lingo_users")
        .select("premium_until")
        .eq("telegram_id", telegram_id)
        .limit(1)
        .execute()
    )
    current = res.data[0].get("premium_until") if res.data else None
    until = compute_premium_until(current, days)
    supabase.table("lingo_users").update(
        {"premium": True, "premium_until": until.isoformat()}
    ).eq("telegram_id", telegram_id).execute()
    return until


def expire_lapsed_premium() -> int:
    """Turns the premium flag off for everyone whose premium_until has
    passed. Returns how many users were expired."""
    res = (
        supabase.table("lingo_users")
        .update({"premium": False})
        .eq("premium", True)
        .lt("premium_until", datetime.now(timezone.utc).isoformat())
        .execute()
    )
    return len(res.data or [])


def _select_all(query_builder_fn, page_size: int = 1000) -> list:
    """Pages through a PostgREST select. Supabase caps a single response
    at 1000 rows, so a plain .execute() silently truncates."""
    rows, start = [], 0
    while True:
        page = query_builder_fn().range(start, start + page_size - 1).execute().data or []
        rows.extend(page)
        if len(page) < page_size:
            return rows
        start += page_size


def get_banned_telegram_ids() -> list:
    rows = _select_all(
        lambda: supabase.table("lingo_users").select("telegram_id").eq("banned", True).order("id")
    )
    return [r["telegram_id"] for r in rows]


def get_confirmed_payment_totals() -> dict:
    """{currency: {"count": n, "amount": total}} for confirmed payments."""
    rows = _select_all(
        lambda: supabase.table("lingo_payments")
        .select("amount, currency")
        .eq("status", "confirmed")
        .order("id")
    )
    totals: dict = {}
    for r in rows:
        bucket = totals.setdefault(r.get("currency") or "?", {"count": 0, "amount": 0})
        bucket["count"] += 1
        bucket["amount"] += float(r.get("amount") or 0)
    return totals


def get_pending_manual_payments(limit: int = 10) -> list:
    res = (
        supabase.table("lingo_payments")
        .select("id, user_id, amount, currency, created_at, lingo_users(telegram_id)")
        .eq("status", "pending")
        .eq("method", "manual_transfer")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data or []


def get_unbanned_telegram_ids() -> list:
    rows = _select_all(
        lambda: supabase.table("lingo_users").select("telegram_id").neq("banned", True).order("id")
    )
    return [r["telegram_id"] for r in rows]


# ---------------------------------------------------------------
# REFERRALS
# ---------------------------------------------------------------
def _generate_referral_code(length: int = 8) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def get_user_by_referral_code(code: str) -> Optional[dict]:
    res = (
        supabase.table("lingo_users")
        .select("*")
        .eq("referral_code", code)
        .limit(1)
        .execute()
    )
    return res.data[0] if res.data else None


def ensure_referral_code(telegram_id: int) -> str:
    """Returns the user's referral code, generating and persisting one
    the first time it's needed (existing users won't have one until
    they first open /invite)."""
    user = get_user_by_telegram_id(telegram_id)
    if not user:
        return ""
    if user.get("referral_code"):
        return user["referral_code"]

    for _ in range(5):  # retry on the rare random collision
        code = _generate_referral_code()
        if get_user_by_referral_code(code):
            continue
        supabase.table("lingo_users").update({"referral_code": code}).eq(
            "telegram_id", telegram_id
        ).execute()
        return code
    return ""


def record_referral(referrer_id: int, referred_id: int) -> bool:
    """Links a newly-onboarded user to whoever referred them and bumps
    the referrer's count by one. `referrer_id`/`referred_id` are
    lingo_users.id values (not telegram ids).

    Returns False (no-op) if:
      - referrer_id == referred_id (can't refer yourself), or
      - this referred_id was already recorded before (e.g. handler
        retried after a network blip) — prevents double counting.
    """
    if referrer_id == referred_id:
        return False

    existing = (
        supabase.table("lingo_referrals")
        .select("id")
        .eq("referred_id", referred_id)
        .limit(1)
        .execute()
    )
    if existing.data:
        return False

    supabase.table("lingo_referrals").insert(
        {"referrer_id": referrer_id, "referred_id": referred_id}
    ).execute()

    referrer_res = (
        supabase.table("lingo_users").select("referral_count").eq("id", referrer_id).execute()
    )
    current = (referrer_res.data[0]["referral_count"] or 0) if referrer_res.data else 0
    supabase.table("lingo_users").update({"referral_count": current + 1}).eq(
        "id", referrer_id
    ).execute()
    return True


def get_referral_leaderboard(limit: int = 10) -> list:
    res = (
        supabase.table("lingo_users")
        .select("telegram_id, first_name, username, referral_count")
        .gt("referral_count", 0)
        .order("referral_count", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data or []


# ---------------------------------------------------------------
# ADMIN STATS
# ---------------------------------------------------------------
def get_admin_stats() -> dict:
    res = supabase.table("lingo_admin_stats").select("*").limit(1).execute()
    return res.data[0] if res.data else {}


# ---------------------------------------------------------------
# ASYNC WRAPPERS
# ---------------------------------------------------------------
# supabase-py is a *synchronous* client. Every function above does a
# blocking network round-trip. Calling them directly from an async
# handler blocks the single-threaded event loop, which means ONE
# user's DB call stalls every other user's messages/button presses
# until it returns. That's the #1 cause of the bot slowing down
# under concurrent load.
#
# These wrappers push the blocking call onto a worker thread via
# asyncio.to_thread, so the event loop stays free to handle other
# updates while the network call is in flight. Handlers should
# `await db.<name>_async(...)` instead of calling the sync version
# directly wherever they're inside an async def.
def _make_async(fn):
    async def wrapper(*args, **kwargs):
        return await asyncio.to_thread(fn, *args, **kwargs)
    wrapper.__name__ = f"{fn.__name__}_async"
    return wrapper

# ---------------------------------------------------------------
# SWIPES / DISCOVERY
# ---------------------------------------------------------------
def get_user_by_id(user_id: int) -> Optional[dict]:
    res = supabase.table("lingo_users").select("*").eq("id", user_id).limit(1).execute()
    return res.data[0] if res.data else None


def record_swipe(swiper_id: int, swiped_id: int, action: str) -> None:
    supabase.table("lingo_swipes").upsert(
        {"swiper_id": swiper_id, "swiped_id": swiped_id, "action": action},
        on_conflict="swiper_id,swiped_id",
    ).execute()


def get_swiped_ids(swiper_id: int) -> list:
    res = supabase.table("lingo_swipes").select("swiped_id").eq("swiper_id", swiper_id).execute()
    return [row["swiped_id"] for row in (res.data or [])]


def has_liked(swiper_id: int, swiped_id: int) -> bool:
    res = (
        supabase.table("lingo_swipes").select("id")
        .eq("swiper_id", swiper_id).eq("swiped_id", swiped_id).eq("action", "like")
        .limit(1).execute()
    )
    return bool(res.data)

import random

def get_swipe_candidates(user_id: int, exclude_ids: list, ref_learning: str,
                          ref_level: str, ref_interests: set, limit: int = 15) -> list:
    """Scores a pool of candidates by learning-language match, level
    closeness, and shared interests — using exactly 2 Supabase queries
    total, regardless of pool size. (The previous version called
    get_user_interests() once per candidate in a loop, which meant up
    to 200 sequential network round-trips per swipe — that was the
    cause of the multi-second delays and stale-callback-query errors.)
    """
    LEVEL_ORDER = ["A1", "A2", "B1", "B2", "C1", "C2", "native"]

    def level_idx(level: str) -> int:
        return LEVEL_ORDER.index(level) if level in LEVEL_ORDER else len(LEVEL_ORDER) // 2

    exclude = set(exclude_ids) | {user_id}
    pool_size = 60  # smaller pool than before; scoring is now cheap so this is plenty
    res = (
        supabase.table("lingo_users").select("*")
        .neq("id", user_id)
        .neq("learning_language", "")
        .limit(pool_size + len(exclude))
        .execute()
    )
    pool = [r for r in (res.data or []) if r["id"] not in exclude]
    if not pool:
        return []

    # ONE bulk query for every candidate's interests, instead of one
    # query per candidate.
    pool_ids = [c["id"] for c in pool]
    interests_res = (
        supabase.table("lingo_user_interests")
        .select("user_id, lingo_interests(code)")
        .in_("user_id", pool_ids)
        .execute()
    )
    interests_by_user: dict = {}
    for row in (interests_res.data or []):
        code = (row.get("lingo_interests") or {}).get("code")
        if code:
            interests_by_user.setdefault(row["user_id"], set()).add(code)

    def score(candidate: dict) -> float:
        s = 0.0
        if candidate["learning_language"] == ref_learning:
            s += 5.0
        level_gap = abs(level_idx(candidate.get("level", "")) - level_idx(ref_level))
        s += max(0, 3 - level_gap)
        if ref_interests:
            overlap = len(ref_interests & interests_by_user.get(candidate["id"], set()))
            s += overlap * 0.5
        return s

    scored = sorted(pool, key=score, reverse=True)
    top_slice = scored[: max(limit * 3, 15)]
    random.shuffle(top_slice)
    return top_slice[:limit]

def create_swipe_match(user1_id: int, user2_id: int) -> dict:
    a, b = sorted([user1_id, user2_id])
    try:
        res = supabase.table("lingo_swipe_matches").insert({"user1_id": a, "user2_id": b}).execute()
        return res.data[0]
    except Exception:
        existing = (
            supabase.table("lingo_swipe_matches").select("*")
            .eq("user1_id", a).eq("user2_id", b).limit(1).execute()
        )
        return existing.data[0] if existing.data else {"id": None, "user1_id": a, "user2_id": b}


def get_match_by_id(match_id: int) -> Optional[dict]:
    res = supabase.table("lingo_swipe_matches").select("*").eq("id", match_id).limit(1).execute()
    return res.data[0] if res.data else None


def get_user_matches(user_id: int) -> list:
    res = (
        supabase.table("lingo_swipe_matches").select("*")
        .or_(f"user1_id.eq.{user_id},user2_id.eq.{user_id}")
        .order("created_at", desc=True)
        .execute()
    )
    out = []
    for m in res.data or []:
        partner_id = m["user2_id"] if m["user1_id"] == user_id else m["user1_id"]
        partner = get_user_by_id(partner_id)
        if partner:
            out.append({"match_id": m["id"], "partner": partner})
    return out


# ---------------------------------------------------------------
# AI PARTNER USAGE (counts only — message text is never stored)
# ---------------------------------------------------------------
def get_ai_usage(user_id: int, day: str) -> int:
    res = (
        supabase.table("lingo_ai_usage").select("messages")
        .eq("user_id", user_id).eq("day", day).limit(1).execute()
    )
    return int(res.data[0]["messages"]) if res.data else 0


def increment_ai_usage(user_id: int, day: str) -> int:
    """Adds one AI message for `day` (YYYY-MM-DD, Tashkent). Returns the
    new count. Read-then-write is safe here: updates are processed one
    at a time and each AI session serialises its own messages."""
    current = get_ai_usage(user_id, day)
    supabase.table("lingo_ai_usage").upsert(
        {"user_id": user_id, "day": day, "messages": current + 1},
        on_conflict="user_id,day",
    ).execute()
    return current + 1


# ---------------------------------------------------------------
# WEEKLY STATS
# ---------------------------------------------------------------
def get_matches_since(since_iso: str, user_id: Optional[int] = None) -> list:
    def q():
        b = (
            supabase.table("lingo_matches")
            .select("id, user1_id, user2_id, started_at, duration_seconds")
            .gte("started_at", since_iso)
        )
        if user_id is not None:
            b = b.or_(f"user1_id.eq.{int(user_id)},user2_id.eq.{int(user_id)}")
        return b.order("id")
    return _select_all(q)


def get_message_senders_since(since_iso: str, user_id: Optional[int] = None) -> list:
    """sender_id of every logged message since `since_iso` (no content)."""
    def q():
        b = supabase.table("lingo_messages").select("sender_id").gte("created_at", since_iso)
        if user_id is not None:
            b = b.eq("sender_id", user_id)
        return b.order("id")
    return [r["sender_id"] for r in _select_all(q)]


def get_ai_usage_since(since_day: str, user_id: Optional[int] = None) -> list:
    def q():
        b = supabase.table("lingo_ai_usage").select("user_id, day, messages").gte("day", since_day)
        if user_id is not None:
            b = b.eq("user_id", user_id)
        return b.order("user_id").order("day")
    return _select_all(q)


def get_weekly_stats_recipients() -> list:
    """Onboarded, not banned, not opted out of the weekly card."""
    return _select_all(
        lambda: supabase.table("lingo_users")
        .select("id, telegram_id, ui_language, first_name")
        .neq("learning_language", "")
        .eq("banned", False)
        .eq("weekly_stats_enabled", True)
        .order("id")
    )


def set_weekly_stats_enabled(telegram_id: int, enabled: bool) -> None:
    supabase.table("lingo_users").update({"weekly_stats_enabled": enabled}).eq(
        "telegram_id", telegram_id
    ).execute()


def get_onboarded_users_for_broadcast() -> list:
    return _select_all(
        lambda: supabase.table("lingo_users")
        .select("id, telegram_id, ui_language, learning_language, level")
        .neq("learning_language", "")
        .neq("banned", True)
        .order("id")
    )


# async wrappers
get_ai_usage_async = _make_async(get_ai_usage)
increment_ai_usage_async = _make_async(increment_ai_usage)
get_matches_since_async = _make_async(get_matches_since)
get_message_senders_since_async = _make_async(get_message_senders_since)
get_ai_usage_since_async = _make_async(get_ai_usage_since)
get_weekly_stats_recipients_async = _make_async(get_weekly_stats_recipients)
set_weekly_stats_enabled_async = _make_async(set_weekly_stats_enabled)
get_onboarded_users_for_broadcast_async = _make_async(get_onboarded_users_for_broadcast)

get_user_by_id_async = _make_async(get_user_by_id)
record_swipe_async = _make_async(record_swipe)
get_swiped_ids_async = _make_async(get_swiped_ids)
has_liked_async = _make_async(has_liked)
get_swipe_candidates_async = _make_async(get_swipe_candidates)
create_swipe_match_async = _make_async(create_swipe_match)
get_match_by_id_async = _make_async(get_match_by_id)
get_user_matches_async = _make_async(get_user_matches)



get_user_by_telegram_id_async = _make_async(get_user_by_telegram_id)
create_user_async = _make_async(create_user)
get_or_create_user_async = _make_async(get_or_create_user)
set_premium_filters_async = _make_async(set_premium_filters)
update_user_async = _make_async(update_user)
touch_last_active_async = _make_async(touch_last_active)
set_status_async = _make_async(set_status)
delete_user_async = _make_async(delete_user)

get_all_interests_async = _make_async(get_all_interests)
set_user_interests_async = _make_async(set_user_interests)
get_user_interests_async = _make_async(get_user_interests)

create_match_async = _make_async(create_match)
end_match_async = _make_async(end_match)
log_message_async = _make_async(log_message)

create_report_async = _make_async(create_report)

create_payment_async = _make_async(create_payment)
attach_payment_proof_async = _make_async(attach_payment_proof)
confirm_payment_async = _make_async(confirm_payment)
reject_payment_async = _make_async(reject_payment)
get_pending_payment_for_user_async = _make_async(get_pending_payment_for_user)
activate_premium_async = _make_async(activate_premium)
expire_lapsed_premium_async = _make_async(expire_lapsed_premium)

get_admin_stats_async = _make_async(get_admin_stats)
get_banned_telegram_ids_async = _make_async(get_banned_telegram_ids)
get_confirmed_payment_totals_async = _make_async(get_confirmed_payment_totals)
get_pending_manual_payments_async = _make_async(get_pending_manual_payments)
get_unbanned_telegram_ids_async = _make_async(get_unbanned_telegram_ids)

get_user_by_referral_code_async = _make_async(get_user_by_referral_code)
ensure_referral_code_async = _make_async(ensure_referral_code)
record_referral_async = _make_async(record_referral)
get_referral_leaderboard_async = _make_async(get_referral_leaderboard)