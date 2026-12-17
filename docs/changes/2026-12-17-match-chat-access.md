# 2026-12-17 — Match-chat access control (security)

Branch: `fix/must-fix-bugs`

## What & why

**Severity: high.** `matchchat:start:<match_id>` never checked that the
caller belonged to that match. Telegram clients can send arbitrary
callback data, so any user could start a live, anonymous chat with
either member of any swipe match by guessing a match id (sequential
`bigserial`). The partner was pulled into the chat without consent, even
if they were searching for someone else at the time.

Fixes (`bot/handlers/swipe.py`, `bot/queue_manager.py`):
- `match_partner_id()` — a chat starts only if the caller is `user1_id` or
  `user2_id` of the match; otherwise "match not found" and a warning log.
- Partner who is banned → refused. Partner who is searching or chatting →
  "busy" (previously a searching partner was force-joined).
- `MatchingEngine.try_start_chat()` checks both users and starts the chat
  in one locked step, so concurrent starts can't overwrite an active chat.
- `handle_swipe` rejects swipes on yourself (which created a self-match)
  and on non-existent user ids.

Related data bug fixed at the same time: swipe chats were registered
with `source="queue"`, so their **swipe** match id was used as a
`lingo_matches` id — message logs, `end_match` and report `match_id` were
written against an unrelated queue chat. Swipe chats now use
`source="swipe"`, and Next/Report end the match only for queue chats.

Also: fixed the `\n\Biz` typo in the Uzbek welcome text (stray backslash
shown to users).

## How to test

- `python3 -m pytest -q` (42 tests; `tests/test_swipe_access.py` covers this change).
- Manual: two accounts A, B with a mutual like; a third account C.
  - A taps "Start chatting" → chat with B works.
  - From C, send callback `matchchat:start:<A-B match id>` (e.g. via a bot API
    test client) → "This match wasn't found", nobody is pulled into a chat.
  - B starts searching, then A taps "Start chatting" → "currently in another
    chat"; B stays in the queue.

## Rollback

Revert the commit. No DB changes.

## Not covered

- Existing rows written against wrong `lingo_matches` ids by the old
  swipe-chat bug are not cleaned up (can't be told apart reliably).
- A matched user can still start a chat with their match without the
  other confirming — that's the existing product behaviour, now limited to
  real matches.
