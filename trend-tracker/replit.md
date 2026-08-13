# Fan Insight Analyzer

Fan Insight Analyzer turns K-pop YouTube comments into audience sentiment, trending concepts, keyword signals, and recurring fan requests using Gemini.

## Run & Operate

- `python main.py` — run Fan Insight Analyzer on port 8080
- Required secrets: `GOOGLE` and `YOUTUBE_API_KEY`
- `Use Sample Data` posts `{ "use_sample": true }` to `/analyze` and renders the built-in 200-comment demo dashboard.

## Stack

- Python with Flask and Requests
- YouTube Data API v3 for comment retrieval
- Gemini Flash Latest for audience analysis
- HTML, CSS, JavaScript, and Chart.js for the dashboard

## Where things live

- `main.py` — production entry point
- `app.py` — YouTube comment pagination, 200-comment sample fallback, Gemini analysis, and Flask routes
- `templates/index.html` — Fan Insight Analyzer dashboard
- `static/styles.css` — dark K-pop-inspired visual system
- `static/app.js` — analysis request, sentiment chart, keyword cloud, concepts, and fan requests

## Product

- Accept a YouTube video URL and optional analysis focus
- Fetch up to 500 top-level YouTube comments
- Fall back to the brief's 200-comment sample corpus when comments are unavailable
- Generate exact structured sentiment, trending concept, recurring request, and summary JSON through Gemini
- Present findings as a polished corporate-style dashboard

## API checks

- `GET /test-gemini` sends a minimal prompt to Gemini and reports a clear configuration/API error when Google has not enabled the Generative Language API.
- `GET /test-youtube` fetches public comments from the fixed test video `dQw4w9WgXcQ`.
- `POST /analyze` accepts live YouTube URLs or `{ "use_sample": true }` for the 200-comment demo mode.

## Deployment

- The managed service serves the Flask app on `0.0.0.0:8080`
- `/health` is the startup health endpoint