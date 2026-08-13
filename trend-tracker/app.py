import json
import os
import re
from typing import Any

import requests
from flask import Flask, jsonify, render_template, request


app = Flask(__name__, static_url_path="/api/static")

YOUTUBE_COMMENTS_URL = "https://www.googleapis.com/youtube/v3/commentThreads"
GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-flash-latest:generateContent"
)
MAX_COMMENTS = 500
SAMPLE_COMMENT_COUNT = 200
TEST_VIDEO_ID = "dQw4w9WgXcQ"


class AnalyzerError(Exception):
    """An expected, user-facing analysis error."""


def required_secret(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise AnalyzerError(f"The {name} secret is not configured.")
    return value


def extract_video_id(url: str) -> str:
    value = url.strip()
    patterns = [
        r"(?:youtube\.com/watch\?(?:[^#&]+&)*v=)([A-Za-z0-9_-]{11})",
        r"(?:youtu\.be/)([A-Za-z0-9_-]{11})",
        r"(?:youtube\.com/(?:shorts|embed|live)/)([A-Za-z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, value, flags=re.IGNORECASE)
        if match:
            return match.group(1)
    raise AnalyzerError("Invalid URL. Please enter a valid YouTube URL.")


SAMPLE_COMMENTS = [
    "OMG this song is everything! Can't wait for the world tour!",
    "Please come to Europe! We are waiting for you!",
    "The concept photos were incredible. Visual kings!",
    "This album is album of the year. No skips.",
    "I need an acoustic version of this song please.",
    "The choreography is insane. Best performance yet.",
    "Please release behind-the-scenes content too!",
    "This group never disappoints. So proud of them!",
    "The collaboration with Western artists was genius.",
    "We need more English versions for international fans.",
]


def expanded_sample_comments() -> list[str]:
    """Expand the brief's 10-comment fallback corpus to 500 comments."""
    variations = [
        "",
        " I have this on repeat!",
        " The whole fandom agrees!",
        " This era is unforgettable!",
        " Sending love from an international fan.",
    ]
    return [
        f"{SAMPLE_COMMENTS[index % len(SAMPLE_COMMENTS)]}{variations[index % len(variations)]}"
        for index in range(MAX_COMMENTS)
    ]


SAMPLE_THEMES = [
    "world tour",
    "new album",
    "concept photos",
    "choreography",
    "collaboration",
    "acoustic version",
    "behind-the-scenes",
    "English version",
    "vocals",
    "styling",
]


def sample_comments() -> list[str]:
    """Create the 200-comment demo corpus requested by the brief."""
    templates = [
        "I love the {theme}!",
        "Please give us more {theme}!",
        "The {theme} is incredible!",
        "The {theme} deserves so much attention.",
        "Can we get an update about the {theme}?",
        "This era's {theme} is everything.",
        "I cannot stop talking about the {theme}.",
        "The fandom needs more {theme} content!",
    ]
    return [
        templates[index % len(templates)].format(
            theme=SAMPLE_THEMES[index % len(SAMPLE_THEMES)]
        )
        for index in range(SAMPLE_COMMENT_COUNT)
    ]


def fetch_youtube_comments(video_id: str) -> tuple[list[str], bool, str]:
    """Fetch at most 500 top-level comments; fall back to 200 sample comments."""
    try:
        api_key = required_secret("YOUTUBE_API_KEY")
    except AnalyzerError:
        return (
            sample_comments(),
            True,
            "YOUTUBE_API_KEY is not configured. Using sample data instead.",
        )
    comments: list[str] = []
    page_token: str | None = None

    try:
        while len(comments) < MAX_COMMENTS:
            params: dict[str, Any] = {
                "key": api_key,
                "part": "snippet",
                "videoId": video_id,
                "maxResults": min(100, MAX_COMMENTS - len(comments)),
                "textFormat": "plainText",
            }
            if page_token:
                params["pageToken"] = page_token
            response = requests.get(YOUTUBE_COMMENTS_URL, params=params, timeout=20)
            if not response.ok:
                if response.status_code == 400:
                    return (
                        sample_comments(),
                        True,
                        "YouTube rejected YOUTUBE_API_KEY. Using sample data instead.",
                    )
                if response.status_code == 403:
                    return (
                        sample_comments(),
                        True,
                        "YouTube comments are unavailable for this key or video. Using sample data instead.",
                    )
                return (
                    sample_comments(),
                    True,
                    "YouTube comments could not be fetched. Using sample data instead.",
                )
            payload = response.json()
            for item in payload.get("items", []):
                text = (
                    item.get("snippet", {})
                    .get("topLevelComment", {})
                    .get("snippet", {})
                    .get("textDisplay", "")
                )
                if text.strip():
                    comments.append(text.strip())
                    if len(comments) >= MAX_COMMENTS:
                        break
            page_token = payload.get("nextPageToken")
            if not page_token:
                break
    except (requests.RequestException, ValueError, TypeError):
        return (
            sample_comments(),
            True,
            "No comments found for this video. Using sample data.",
        )

    if not comments:
        return (
            sample_comments(),
            True,
            "No comments found for this video. Using sample data.",
        )
    return comments[:MAX_COMMENTS], False, ""


def fetch_test_youtube_comments() -> list[str]:
    """Fetch comments for the fixed API health-check video."""
    api_key = required_secret("YOUTUBE_API_KEY")
    response = requests.get(
        YOUTUBE_COMMENTS_URL,
        params={
            "key": api_key,
            "part": "snippet",
            "videoId": TEST_VIDEO_ID,
            "maxResults": 10,
            "textFormat": "plainText",
        },
        timeout=20,
    )
    if not response.ok:
        try:
            detail = response.json().get("error", {}).get("message")
        except (ValueError, TypeError):
            detail = ""
        raise AnalyzerError(detail or f"YouTube returned HTTP {response.status_code}.")
    payload = response.json()
    comments = [
        item.get("snippet", {})
        .get("topLevelComment", {})
        .get("snippet", {})
        .get("textDisplay", "")
        for item in payload.get("items", [])
    ]
    return [comment.strip() for comment in comments if comment.strip()]


def parse_json_response(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise AnalyzerError("Gemini returned an unreadable analysis.")
        try:
            parsed = json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise AnalyzerError("Gemini returned an unreadable analysis.") from exc
    if not isinstance(parsed, dict):
        raise AnalyzerError("Gemini returned an invalid analysis format.")
    return parsed


def normalize_percentages(values: dict[str, Any]) -> dict[str, float]:
    result: dict[str, float] = {}
    for key in ("positive", "negative", "neutral"):
        try:
            result[key] = round(float(values.get(key, 0)), 1)
        except (TypeError, ValueError):
            result[key] = 0
    total = sum(result.values())
    if total == 0:
        return {"positive": 0, "negative": 0, "neutral": 100}
    return {key: round(value / total * 100, 1) for key, value in result.items()}


def normalize_analysis(
    raw: dict[str, Any],
    comments_analyzed: int,
    used_sample: bool,
    fallback_message: str,
) -> dict[str, Any]:
    sentiment_raw = raw.get("sentiment", {})
    if not isinstance(sentiment_raw, dict):
        sentiment_raw = {}

    keywords_raw = raw.get("keywords", [])
    if not isinstance(keywords_raw, list):
        keywords_raw = []
    keywords: list[dict[str, Any]] = []
    for item in keywords_raw[:20]:
        if isinstance(item, str):
            keywords.append({"word": item, "count": 1})
        elif isinstance(item, dict) and item.get("word"):
            try:
                count = max(1, int(item.get("count", item.get("weight", 1))))
            except (TypeError, ValueError):
                count = 1
            keywords.append({"word": str(item["word"]), "count": count})

    concepts_raw = raw.get("trending_concepts", [])
    if not isinstance(concepts_raw, list):
        concepts_raw = []
    concepts: list[dict[str, Any]] = []
    for item in concepts_raw[:5]:
        if isinstance(item, str):
            concepts.append({"concept": item, "percentage": 0, "description": ""})
        elif isinstance(item, dict) and (item.get("concept") or item.get("name")):
            try:
                percentage = round(float(item.get("percentage", item.get("percent", 0))), 1)
            except (TypeError, ValueError):
                percentage = 0
            concepts.append(
                {
                    "concept": str(item.get("concept", item.get("name"))),
                    "percentage": max(0, min(100, percentage)),
                    "description": str(item.get("description", "")),
                }
            )

    if not keywords:
        keywords = [
            {
                "word": concept["concept"],
                "count": max(1, int(concept["percentage"] or 1)),
            }
            for concept in concepts
        ]

    requests_raw = raw.get("recurring_requests", raw.get("fan_requests", []))
    if isinstance(requests_raw, str):
        requests_raw = [requests_raw]
    if not isinstance(requests_raw, list):
        requests_raw = []

    return {
        "summary": str(raw.get("summary", "Fans are responding to the release with clear enthusiasm.")),
        "sentiment": normalize_percentages(sentiment_raw),
        "keywords": keywords,
        "trending_concepts": concepts,
        "recurring_requests": [str(item) for item in requests_raw[:5]],
        "comments_analyzed": comments_analyzed,
        "used_sample_data": used_sample,
        "fallback_message": fallback_message if used_sample else "",
    }


def generate_insights(
    comments: list[str],
    description: str,
    used_sample: bool,
    fallback_message: str,
) -> dict[str, Any]:
    api_key = required_secret("GOOGLE")
    numbered_comments = "\n".join(
        f"{index + 1}. {comment}" for index, comment in enumerate(comments)
    )
    prompt = f"""
You are a social media analyst for K-pop entertainment companies. Analyze these
{len(comments)} comments from a YouTube video.

Identify:
- The top 5 trending concepts or keywords. For each, provide a percentage
  representing how many comments mention it.
- The overall sentiment split as percentages (positive, negative, neutral).
  Be generous with positive because fans are usually supportive.
- Any recurring fan requests or suggestions. List up to 5.
- A one-sentence summary of the overall fan response.

Optional analyst focus:
{description or "Identify the strongest audience signals without a special focus."}

Comments:
{numbered_comments}

Output ONLY valid JSON with this exact structure:
{{
  "trending_concepts": [{{"concept": "world tour", "percentage": 45}}],
  "sentiment": {{"positive": 65, "neutral": 25, "negative": 10}},
  "recurring_requests": ["Request 1", "Request 2"],
  "summary": "Fans are overwhelmingly positive and eager for a world tour announcement."
}}
"""
    try:
        response = requests.post(
            GEMINI_URL,
            params={"key": api_key},
            headers={"Content-Type": "application/json"},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.35,
                    "responseMimeType": "application/json",
                },
            },
            timeout=60,
        )
    except requests.RequestException as exc:
        raise AnalyzerError("Gemini could not be reached right now.") from exc

    if not response.ok:
        if response.status_code == 403:
            raise AnalyzerError(
                "Gemini API is disabled for the Google Cloud project linked to "
                "GOOGLE. Enable the Generative Language API for that project, "
                "then try again."
            )
        if response.status_code == 400:
            raise AnalyzerError(
                "Google rejected GOOGLE as an API key. Check that it is a Gemini "
                "API key from Google AI Studio."
            )
        if response.status_code == 429:
            raise AnalyzerError(
                "Gemini quota has been reached. Check billing or quota settings "
                "for the Google Cloud project linked to GOOGLE."
            )
        raise AnalyzerError(
            f"Gemini returned an error (HTTP {response.status_code})."
        )
    try:
        text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise AnalyzerError("Gemini returned no usable analysis.") from exc
    return normalize_analysis(
        parse_json_response(text),
        len(comments),
        used_sample,
        fallback_message,
    )


def generate_sample_insights() -> dict[str, Any]:
    """Return a useful demo dashboard even before external keys are configured."""
    comments = sample_comments()
    return normalize_analysis(
        {
            "summary": "Fans are overwhelmingly excited about the next era, with strong demand for more live experiences and behind-the-scenes content.",
            "trending_concepts": [
                {"concept": "world tour", "percentage": 48, "description": "Fans want the group to bring this era to their city."},
                {"concept": "new album", "percentage": 43, "description": "The next release is a major source of anticipation."},
                {"concept": "choreography", "percentage": 38, "description": "Performance details are driving repeat conversation."},
                {"concept": "concept photos", "percentage": 34, "description": "Visual storytelling is landing strongly with the fandom."},
                {"concept": "behind-the-scenes", "percentage": 29, "description": "Fans are asking for more access to the creative process."},
            ],
            "sentiment": {"positive": 82, "neutral": 13, "negative": 5},
            "keywords": [
                {"word": "world tour", "count": 48},
                {"word": "album", "count": 43},
                {"word": "choreo", "count": 38},
                {"word": "vocals", "count": 31},
                {"word": "photos", "count": 29},
                {"word": "styling", "count": 24},
                {"word": "acoustic", "count": 20},
            ],
            "recurring_requests": [
                "Please announce a world tour with international dates.",
                "Release an acoustic version of the title track.",
                "Share more behind-the-scenes and recording content.",
                "Give us an English version for international fans.",
            ],
        },
        len(comments),
        True,
        "Showing the built-in 200-comment sample dataset.",
    )


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "fan-insight-analyzer"})


@app.get("/test-gemini")
def test_gemini():
    """Verify the configured Gemini key with a tiny non-analysis request."""
    try:
        api_key = required_secret("GOOGLE")
        response = requests.post(
            GEMINI_URL,
            params={"key": api_key},
            headers={"Content-Type": "application/json"},
            json={
                "contents": [{"parts": [{"text": "Say 'Hello, I am working!'"}]}],
                "generationConfig": {"temperature": 0},
            },
            timeout=30,
        )
        if not response.ok:
            try:
                detail = response.json().get("error", {}).get("message")
            except (ValueError, TypeError):
                detail = ""
            raise AnalyzerError(detail or f"Gemini returned HTTP {response.status_code}.")
        text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        return jsonify({"ok": True, "message": text.strip()})
    except (AnalyzerError, requests.RequestException, KeyError, IndexError, TypeError, ValueError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 502


@app.get("/test-youtube")
def test_youtube():
    """Verify the configured YouTube key and fetch a few public comments."""
    try:
        comments = fetch_test_youtube_comments()
        return jsonify({"ok": True, "comments_fetched": len(comments)})
    except (AnalyzerError, requests.RequestException, KeyError, TypeError, ValueError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 502


@app.get("/favicon.ico")
def favicon():
    return ("", 204)


@app.post("/analyze")
def analyze():
    payload = request.get_json(silent=True) or {}
    url = str(payload.get("url", "")).strip()
    description = str(payload.get("description", "")).strip()
    use_sample = bool(payload.get("use_sample"))
    if use_sample:
        return jsonify(
            {
                "video_id": None,
                "source": "sample",
                "insights": generate_sample_insights(),
            }
        )
    if not url:
        return jsonify({"error": "Invalid URL. Please enter a valid YouTube URL."}), 400

    try:
        video_id = extract_video_id(url)
    except AnalyzerError as exc:
        return jsonify({"error": str(exc)}), 400

    try:
        comments, used_sample, fallback_message = fetch_youtube_comments(video_id)
        insights = generate_insights(
            comments,
            description,
            used_sample,
            fallback_message,
        )
        return jsonify(
            {
                "video_id": video_id,
                "source": "sample" if used_sample else "youtube",
                "insights": insights,
            }
        )
    except AnalyzerError as exc:
        return jsonify({"error": str(exc)}), 502
    except (KeyError, TypeError, ValueError) as exc:
        app.logger.exception("Unexpected analysis response", exc_info=exc)
        return jsonify({"error": "The analysis services returned an unexpected response."}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)