# trend-tracker

A customized YouTube video analyzer that uses Gemini AI and Replit — built for DevPost demos.

Live demo: https://trend-tracker--jazzjdpr.replit.app/

## Overview
trend-tracker analyzes YouTube videos to extract topics, chapters, summaries, and discoverability suggestions. It combines automated transcript extraction with Gemini AI-powered natural language analysis to help creators and researchers identify trends and highlightable moments quickly.

## Key features
- Short and long-form summaries of video content
- Automatic chapter (timestamp) generation
- Topic and keyword extraction for improved discoverability
- Sentiment / "vibe" analysis
- Title, description, and tag suggestions

## How it works (high level)
1. User provides a YouTube URL.
2. The app fetches the video's transcript and metadata.
3. Gemini AI analyzes the transcript to generate chapters, topics, sentiment, and highlights.
4. The app returns a structured report and suggested improvements for publishing.

## Tech stack
- TypeScript
- Node.js / Express (backend)
- Gemini AI (NLP & analysis)
- Replit (hosting & quick deployment)

## Getting started (local)
1. Clone the repo:
   ```bash
   git clone https://github.com/Jazzdp/trend-tracker.git
   cd trend-tracker
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Create a `.env` file with the required API keys (example):
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   YOUTUBE_API_KEY=your_youtube_api_key
   PORT=3000
   ```
4. Start the development server:
   ```bash
   npm run dev
   ```
5. Open the app in your browser or use the Replit link above.

## Deployment
This project is set up to run on Replit for quick demos. To deploy elsewhere, push the repository to your host and configure the environment variables for the chosen platform.

## Contributing
Contributions are welcome — open an issue or submit a pull request. For larger changes, please open an issue first to discuss the design.

## License
MIT License

---

If you want, I can also:
- Add a Replit configuration snippet (.replit) and start script
- Add example screenshots or a short demo GIF
- Expand the Getting Started section with exact environment variables and instructions for obtaining API keys

Tell me which you'd like and I'll update the README accordingly.