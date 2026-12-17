"""
Topic cards: a conversation prompt in the learner's target language.

Gemini writes the card in the learning language at the learner's level;
if Gemini is disabled or fails, a built-in English card for the level
band is used instead, so the button always works.
"""
import logging
import random
from typing import List, Optional, Tuple

from bot import gemini
from bot.translations import language_name

logger = logging.getLogger(__name__)

_BANDS = {
    "A1": "beginner", "A2": "beginner",
    "B1": "intermediate", "B2": "intermediate",
    "C1": "advanced", "C2": "advanced", "native": "advanced",
}

FALLBACK_TOPICS = {
    "beginner": [
        "My day\n1. What time do you get up?\n2. What do you eat for breakfast?\n3. What do you do in the evening?",
        "Family\n1. How many people are in your family?\n2. Who do you live with?\n3. Who is your favourite relative? Why?",
        "Food\n1. What is your favourite food?\n2. Can you cook? What can you cook?\n3. What do people eat on holidays in your country?",
        "My city\n1. Where do you live?\n2. What is there to see in your city?\n3. Do you like your city? Why?",
        "Hobbies\n1. What do you do at the weekend?\n2. Do you like sport?\n3. What music do you like?",
        "Shopping\n1. Where do you buy clothes?\n2. What did you buy last week?\n3. Do you like shopping online?",
        "Weather\n1. What is the weather like today?\n2. What is your favourite season?\n3. What do you do when it rains?",
        "Friends\n1. Who is your best friend?\n2. What do you do together?\n3. How did you meet?",
    ],
    "intermediate": [
        "Travel\n1. What is the best trip you have ever taken?\n2. Do you prefer the sea or the mountains? Why?\n3. Which country would you like to visit next?",
        "Work and study\n1. What do you study or do for work?\n2. What do you like most about it?\n3. What would be your dream job?",
        "Technology\n1. How many hours a day do you use your phone?\n2. Which app could you not live without?\n3. Is technology making us more or less social?",
        "Films and series\n1. What was the last film you watched?\n2. Would you recommend it? Why?\n3. Do you prefer films at home or at the cinema?",
        "Learning languages\n1. Why are you learning this language?\n2. What is the hardest part for you?\n3. What tips would you give a new learner?",
        "Healthy life\n1. What do you do to stay healthy?\n2. Is it easy to eat well where you live?\n3. How do you deal with stress?",
        "Childhood\n1. What games did you play as a child?\n2. What did you want to be when you grew up?\n3. How is childhood different today?",
        "Celebrations\n1. What is the most important holiday for you?\n2. How do you celebrate it?\n3. Tell me about a memorable celebration.",
    ],
    "advanced": [
        "Cities of the future\n1. How will cities change in the next 20 years?\n2. Should cars be banned from city centres?\n3. Would you rather live in a big city or a small town?",
        "AI and jobs\n1. Which jobs will AI change the most?\n2. Should schools teach students to use AI?\n3. What skills will always need humans?",
        "Education\n1. Is university still worth it?\n2. What would you change about schools in your country?\n3. Is online learning as good as classroom learning?",
        "Social media\n1. Does social media bring people together or apart?\n2. Should there be an age limit?\n3. How has it changed the news?",
        "Success\n1. What does success mean to you?\n2. Is talent or hard work more important?\n3. Who is someone you consider truly successful?",
        "Environment\n1. Whose responsibility is protecting the environment?\n2. What small changes have you made?\n3. Is it fair to ask developing countries to cut emissions?",
        "Culture and tradition\n1. Which traditions should be kept, and which changed?\n2. How does globalisation affect local culture?\n3. What would a foreigner find surprising in your country?",
        "Money and happiness\n1. Can money buy happiness?\n2. Would you take a well-paid job you didn't enjoy?\n3. How should young people learn about money?",
    ],
}


def level_band(level: Optional[str]) -> str:
    return _BANDS.get(level or "", "intermediate")


def fallback_topic(level: Optional[str], rng: random.Random = random) -> str:
    return rng.choice(FALLBACK_TOPICS[level_band(level)])


def _topic_prompt(language: str, level: str, avoid: List[str]) -> str:
    avoid_line = ""
    if avoid:
        avoid_line = "Do not repeat these recent topics: " + "; ".join(avoid) + ".\n"
    return (
        f"Write ONE conversation topic card for two people practising {language} "
        f"at CEFR level {level}.\n"
        f"Write it entirely in {language}.\n"
        "Format exactly:\n"
        "line 1: a short topic title (2-4 words)\n"
        "then 3 numbered questions, each on its own line, using vocabulary suitable for the level.\n"
        f"{avoid_line}"
        "Plain text only. No markdown, no emoji, no introduction, no translation."
    )


_SYSTEM = (
    "You write short, friendly conversation prompts for language learners. "
    "Topics are everyday, safe and inclusive: no politics, religion, dating or personal data."
)


async def generate_topic(learning_language: str, level: Optional[str],
                         avoid: Optional[List[str]] = None) -> Tuple[str, bool]:
    """Returns (topic_text, from_ai)."""
    level = level or "B1"
    language = language_name(learning_language or "en", "en")
    try:
        text = await gemini.generate(
            _SYSTEM,
            [("user", _topic_prompt(language, level, avoid or []))],
            max_tokens=250,
            temperature=1.0,
        )
        # Defensive cleanup: strip markdown the model may still add.
        text = text.replace("**", "").replace("#", "").strip()
        if len(text) > 900:
            text = text[:900].rsplit("\n", 1)[0]
        return text, True
    except gemini.GeminiError:
        return fallback_topic(level), False


def topic_title(topic_text: str) -> str:
    return topic_text.split("\n", 1)[0].strip()[:60]
