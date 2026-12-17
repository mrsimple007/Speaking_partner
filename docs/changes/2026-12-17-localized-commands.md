# 2026-12-17 — Command menu in English, Uzbek and Russian

## What & why
`bot/commands.py` defines the "/" menu (start, menu, stop, stats, profile,
premium, invite, leaderboard) in en/uz/ru. `main._post_init` registers it
with `setMyCommands` on every start: English as the default list, plus
`language_code="uz"` and `"ru"`. Telegram shows the list matching the
user's **Telegram app language** (not the bot's UI-language setting);
everyone else sees English.

Admin commands (/admin, /send) are not listed; /share is omitted (same as /invite).
This replaces any list set manually in BotFather on the next restart.

## How to test
- `python3 -m pytest -q tests/test_commands.py`
- After deploy: startup log shows `Registered 3/3 command lists`. In Telegram,
  switch the app language to Русский / O'zbek, reopen the chat, tap "/"
  (may need an app restart — Telegram caches the menu).

## Rollback
Revert the commit. The last registered lists stay on Telegram's side until
replaced (BotFather `/setcommands` or `deleteMyCommands`).
