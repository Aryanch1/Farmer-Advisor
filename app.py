"""Farmer Advisor web API (Flask).

Run:
    python app.py
Then:
    POST /ask     {"question": "stem borer is damaging my paddy"}
    POST /season  {"crop": "tomato", "month": 6}

Fully offline: all answers come from knowledge.json.
"""

from flask import Flask, jsonify, request

import advisor

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "topics": len(advisor.TOPICS)})


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Please send a 'question' in plain words."}), 400
    topic = advisor.match_question(question)
    if topic is None:
        return jsonify({"matched": False, "answer": advisor.honest_fallback()})
    return jsonify(
        {
            "matched": True,
            "topic": topic["title"],
            "crop": topic["crop"],
            "answer": advisor.format_answer(topic),
        }
    )


@app.route("/season", methods=["POST"])
def season():
    data = request.get_json(silent=True) or {}
    crop = data.get("crop")
    month = data.get("month")
    result = advisor.season_info(crop, month)
    if result is None:
        names = [info["display"] for info in advisor.CROPS.values()]
        return (
            jsonify(
                {
                    "error": "Unknown crop or month. Crops I cover: "
                    + ", ".join(names)
                    + ". Month must be 1 to 12."
                }
            ),
            400,
        )
    stage, topics = result
    return jsonify(
        {
            "crop": advisor.CROPS[advisor.resolve_crop(crop)]["display"],
            "month": int(month),
            "stage": stage,
            "topics": [t["title"] for t in topics],
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
