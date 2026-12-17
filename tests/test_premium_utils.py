from datetime import datetime, timedelta, timezone

from bot.premium_utils import compute_premium_until, is_premium_active, parse_ts

NOW = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)


def test_parse_ts_handles_supabase_formats():
    assert parse_ts("2026-12-17T12:00:00+00:00") == NOW
    assert parse_ts("2026-12-17T12:00:00Z") == NOW
    assert parse_ts("2026-12-17T12:00:00") == NOW  # naive -> UTC
    assert parse_ts(None) is None
    assert parse_ts("") is None
    assert parse_ts("garbage") is None


def test_active_when_until_in_future():
    user = {"premium": True, "premium_until": (NOW + timedelta(days=1)).isoformat()}
    assert is_premium_active(user, now=NOW)


def test_inactive_when_until_passed():
    user = {"premium": True, "premium_until": (NOW - timedelta(seconds=1)).isoformat()}
    assert not is_premium_active(user, now=NOW)


def test_inactive_without_flag_even_with_future_until():
    user = {"premium": False, "premium_until": (NOW + timedelta(days=5)).isoformat()}
    assert not is_premium_active(user, now=NOW)


def test_flag_without_until_is_manual_grant():
    assert is_premium_active({"premium": True, "premium_until": None}, now=NOW)


def test_no_user():
    assert not is_premium_active(None)
    assert not is_premium_active({})


def test_new_purchase_starts_now():
    assert compute_premium_until(None, 30, now=NOW) == NOW + timedelta(days=30)


def test_renewal_stacks_on_remaining_time():
    current = (NOW + timedelta(days=10)).isoformat()
    assert compute_premium_until(current, 30, now=NOW) == NOW + timedelta(days=40)


def test_renewal_after_expiry_starts_now():
    current = (NOW - timedelta(days=10)).isoformat()
    assert compute_premium_until(current, 30, now=NOW) == NOW + timedelta(days=30)
