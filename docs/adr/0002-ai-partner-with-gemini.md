# ADR 0002 — AI speaking partner with Gemini

Date: 2026-12-17 · Status: Accepted

## Context
Users who wait too long for a human partner leave. The bot needs a
partner that is always available, without hurting latency for everyone
else (updates are processed one at a time) and without storing chat text.

## Decision
- **Provider:** Google Gemini (`gemini-2.5-flash` by default, thinking off
  for lower latency/cost) via the `google-genai` SDK. Chosen by the product
  owner. The SDK reads `GEMINI_API_KEY` from the environment; the code never
  handles the key.
- **Text only** for now (voice notes cost more and need transcription).
- **Non-blocking:** every Gemini call runs in a background task with a hard
  timeout; a per-session lock keeps one user's turns in order.
- **In-memory sessions**, same model as the human-chat engine; idle sessions
  close after 30 min. Only a per-day **message count** is stored
  (`lingo_ai_usage`) for the free limit and weekly stats.
- **Limits:** 15 free AI messages/day (Tashkent day), Premium unlimited.
  Opening lines and topic follow-ups are not counted.
- **Honesty:** AI replies are always prefixed with 🤖 and the prompt forbids
  claiming to be human.
- When AI is enabled, the "pair with anyone after 45 s" fallback is replaced
  by the AI offer; without a key the old behaviour stays.

## Consequences
- Cost scales with free users × 15 messages/day at most; tune with
  `AI_FREE_DAILY_MESSAGES`.
- Sessions are lost on restart (users see "chat finished" and can restart).
- If the usage table is unreachable the limit fails open (logged), so a DB
  outage doesn't block practice.
