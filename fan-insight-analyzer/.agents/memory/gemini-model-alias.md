---
name: Gemini model alias
description: Why this analyzer uses Google's current Flash model alias instead of a dated Gemini model ID.
---

The analyzer should use Google's `gemini-flash-latest` model alias for GenerateContent requests rather than pinning to an older dated Flash model.

**Why:** Google rejected older model IDs as retired or unavailable to new users, while the current Flash alias was listed for the configured project and passed the live API check.

**How to apply:** If Gemini starts returning a model-retired or model-unavailable error, query the project's model catalog and prefer a current supported alias over guessing a dated model name.