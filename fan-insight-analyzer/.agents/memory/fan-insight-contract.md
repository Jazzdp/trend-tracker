---
name: Fan insight response contract
description: The durable JSON contract used by the K-pop audience analyzer.
---

The Fan Insight Analyzer's Gemini response contract uses `trending_concepts` items with `concept` and `percentage`, a `sentiment` object with positive/neutral/negative percentages, a `recurring_requests` array capped at five, and a one-sentence `summary`.

**Why:** The uploaded product brief specifies these exact keys, and generated model output can otherwise drift into alternate names such as `name`, `fan_requests`, or extra keyword fields.

**How to apply:** Keep backend normalization and frontend rendering compatible with the exact brief keys; derive optional presentation-only keyword data from concepts when Gemini does not return a separate keyword list.