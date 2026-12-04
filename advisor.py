"""Farmer Advisor core engine.

Loads the offline knowledge base, matches a plain-words farming question to
the best topic using keyword scoring with crop awareness, and answers season
questions from the per-crop calendar stored in the knowledge base.

No network, no external services: everything comes from knowledge.json.
"""

import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KB_PATH = os.path.join(BASE_DIR, "knowledge.json")

# Words that carry no meaning for matching.
STOPWORDS = {
    "a", "an", "the", "my", "our", "your", "is", "are", "was", "were", "in",
    "on", "of", "for", "to", "and", "or", "what", "how", "when", "why",
    "which", "can", "i", "we", "should", "do", "does", "me", "it", "this",
    "that", "with", "from", "about", "please", "tell", "give", "get",
    "there", "some", "any", "has", "have", "had", "will", "would",
}

MIN_SCORE = 2  # a topic must score at least this to be offered as an answer


def load_kb(path=KB_PATH):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


KB = load_kb()
TOPICS = KB["topics"]
CROPS = KB["crops"]
TOPIC_BY_ID = {t["id"]: t for t in TOPICS}


def _tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]


def detect_crop(text):
    """Return the crop key named in the text, or None."""
    low = " " + text.lower() + " "
    for crop, info in CROPS.items():
        for alias in info["aliases"]:
            if " " + alias + " " in low or " " + alias + "," in low or " " + alias + "." in low:
                return crop
    return None


def score_topic(topic, question, question_tokens, named_crop):
    """Score one topic against the question.

    Keyword hits are the base. A topic about the crop the farmer named gets a
    strong boost; a topic about a different crop is pushed down so a paddy
    question never receives a wheat answer.
    """
    low = question.lower()
    score = 0
    for kw in topic["keywords"]:
        kw = kw.lower()
        if " " in kw:
            if kw in low:
                score += 3  # full phrase match is a strong signal
        elif kw in question_tokens:
            score += 2
    if named_crop:
        if topic["crop"] == named_crop:
            score += 4
        elif topic["crop"] != "general":
            score -= 6
    return score


def match_question(question):
    """Return the best topic dict for a question, or None if nothing fits."""
    tokens = set(_tokens(question))
    named_crop = detect_crop(question)
    best, best_score = None, 0
    for topic in TOPICS:
        s = score_topic(topic, question, tokens, named_crop)
        if s > best_score:
            best, best_score = topic, s
    if best is None or best_score < MIN_SCORE:
        return None
    return best


def format_answer(topic):
    """Render a topic as a short, practical answer in simple words."""
    lines = [topic["title"], ""]
    for i, step in enumerate(topic["steps"], 1):
        lines.append("{}. {}".format(i, step))
    if topic.get("caution"):
        lines.append("")
        lines.append(topic["caution"])
    lines.append("")
    lines.append(topic["escalation"])
    return "\n".join(lines)


def honest_fallback():
    """Reply used when no topic matches: say what the base does cover."""
    crop_names = [info["display"] for info in CROPS.values()]
    lines = [
        "I do not have advice for that question in my knowledge base yet, "
        "so I will not guess. Wrong advice can cost a season.",
        "",
        "Crops I cover: " + ", ".join(crop_names) + ".",
        "",
        "Topics I can answer:",
    ]
    for topic in TOPICS:
        lines.append("- " + topic["title"])
    lines.append("")
    lines.append(
        "Next step near you: for this question, please ask at your nearest "
        "Krishi Vigyan Kendra (KVK), agriculture office or soil testing "
        "centre, where an officer can see your field's details."
    )
    return "\n".join(lines)


def answer_question(question):
    topic = match_question(question)
    if topic is None:
        return honest_fallback()
    return format_answer(topic)


def resolve_crop(name):
    """Accept a crop name or alias and return the canonical crop key."""
    if not name:
        return None
    low = name.strip().lower()
    for crop, info in CROPS.items():
        if low == crop or low in info["aliases"]:
            return crop
    return None


def season_info(crop_name, month):
    """Return (stage, [topic dicts]) for a crop in a month, from the calendar."""
    crop = resolve_crop(crop_name)
    if crop is None:
        return None
    try:
        month = int(month)
    except (TypeError, ValueError):
        return None
    if month < 1 or month > 12:
        return None
    for entry in CROPS[crop]["calendar"]:
        if month in entry["months"]:
            topics = [TOPIC_BY_ID[tid] for tid in entry["topics"] if tid in TOPIC_BY_ID]
            return entry["stage"], topics[:3]
    return "Off-season", []


def format_season(crop_name, month):
    result = season_info(crop_name, month)
    if result is None:
        names = ", ".join(info["display"] for info in CROPS.values())
        return "I do not have season details for '{}'. Crops I cover: {}.".format(
            crop_name, names
        )
    stage, topics = result
    display = CROPS[resolve_crop(crop_name)]["display"]
    lines = [
        "{} in month {}: {}".format(display, month, stage),
        "",
        "Most useful topics for this stage:",
    ]
    for topic in topics:
        lines.append("- " + topic["title"])
    return "\n".join(lines)
