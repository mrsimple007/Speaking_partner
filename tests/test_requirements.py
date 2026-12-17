"""Guards the deploy: Railway fails the build if requirements.txt doesn't parse
(e.g. two requirements glued onto one line by a missing newline)."""
from pathlib import Path

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parent.parent


def test_requirements_parse_and_end_with_newline():
    for name in ("requirements.txt", "requirements-dev.txt"):
        text = (ROOT / name).read_text()
        assert text.endswith("\n"), f"{name} must end with a newline"
        for line in text.splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                Requirement(line)  # raises InvalidRequirement on bad lines


def test_ai_and_image_dependencies_listed():
    names = {Requirement(l).name.lower() for l in (ROOT / "requirements.txt").read_text().split()
             if l and not l.startswith("#")}
    assert {"google-genai", "pillow", "python-telegram-bot"} <= names
