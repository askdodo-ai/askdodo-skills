---
name: askdodo-video-budget
description: Budget a complete Askdodo video project across shots, references, narration and retries.
---

# Askdodo video budget

Treat the budget as a manifest of actual paid operations, not runtime multiplied by a family “from” rate. Establish the hard ceiling, target runtime, shot lengths, source requirements, output settings, narration and retry allowance. Separate expected final charge, maximum temporary reservation, settled cost and pending refunds. A project may fit final cost and still require more available balance at acceptance.

For video read the [catalog](https://gateway.askdodo.com/v1/api-models?type=video), [video pricing](https://askdodo.com/askdodo-api/pricing/video/) and [overview](https://askdodo.com/askdodo-api/overview/). Exact text-only/default tiers can be checked with [askdodo-video-cost](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-cost) when installed; source/reference operations need their exact free `/video/quote` request. Quotes are USD, catalog Credits convert at USD 0.01 each, and microUSD divides by 1,000,000. Quotes do not lock price. Never interpolate absent durations or apply the no-reference tier to reference work.

Create one item per operation/configuration, including image edits for continuity, narration chunks, paid caption transcription if needed and separately counted retakes. Keep zero-cost local work distinct from unpriced external services. A dash/null price is unknown and blocks an asserted total. Budgeted retry jobs are permission limits only when actually authorized; arithmetic itself grants no spend permission.

[scripts/project_budget.py](scripts/project_budget.py) is standalone Python standard-library arithmetic. It reads a local JSON manifest, never uploads, fetches prices or creates jobs, rounds each supplied per-job USD amount upward to a microUSD, and includes explicit retries. It cannot verify supplied quotes, infer missing components, or calculate peak concurrent reservations. Exit 0 means a complete supplied total within budget; 2 means unknown/over budget/invalid input. Keep private IDs and URLs out of manifests intended for sharing.

Example manifest format (illustrative prices, refresh each source before use):

```json
{
  "budget_usd": "20",
  "items": [
    {"label":"three text-only shots", "jobs":3, "retry_jobs":1,
     "usd_per_job":"1.76", "source":"https://askdodo.com/askdodo-api/pricing/video/",
     "checked_utc":"2026-12-25", "conditions":"seedance-2-5-flash-u, 720p, 16:9, 10s, text only, sound on, no references"},
    {"label":"narration", "jobs":1, "retry_jobs":0, "usd_per_job":null,
     "source":"https://gateway.askdodo.com/v1/api-models?type=audio",
     "checked_utc":"2026-12-25", "conditions":"voice/model/script not selected; estimate required"}
  ]
}
```

The video-only known subtotal is USD 7.04 including one replacement; the complete project total remains unknown. Confirm the exact model ID in the live catalog before replacing the illustrative line. Run `python3 scripts/project_budget.py project.json`. Unknown items are emitted rather than treated as zero. Do not claim the full USD 20 project is approved or feasible until the missing scope and prices are resolved.

Before execution, present the manifest, source timestamps, base cost, retry ceiling, unknown items and balance/reservation constraints. If too expensive, reduce shot count/duration or use authorized still-image/local motion alternatives and recompute. During execution record accepted IDs, actual charges and refunds separately; stop before the next paid operation would exceed authorization. Requote changed inputs and stale configurations; do not quietly borrow budget from another deliverable.

## Free quote example and boundaries

With an existing environment-provided key, this authenticated quote is free and does not create video:

```sh
curl --fail-with-body -sS https://gateway.askdodo.com/api/v1/video/quote \
  -H "Authorization: Bearer $ASKDODO_API_KEY" -H 'Content-Type: application/json' \
  --data '{"model":"gemini-omni-flash-1-2","resolution":"4k","duration":3,"input":"text"}'
```

Use returned `quote` as USD. Quote accepts `model`, `resolution`, `duration`, optional `input` (`text`, `image`, `video`) and documented applicable reference/advanced fields; omit `prompt`, `image_url`, `video_url`, `aspect_ratio`, `audio` and `audio_url`. Keep applicable `seed`, `negative_prompt`, `prompt_extend` and `audio_setting` identical to the planned queue because they can change channel selection and price. `audio_setting` is distinct from the queue's `audio` toggle; validate aspect/audio separately. The `input` selector is quote-only and must not be copied into a paid queue body.

This three-second 4K example is a separate configuration from the ten-second 720p manifest. For v2v/lip sync quote measured input-video seconds, including fractions; queue uses `video_url` without `duration`. For reference video, verify the exact surcharge and per-clip duration rounding; the free tier quote alone may exclude it. Keep reference URLs private, and never submit private assets just to obtain a family-level price.

If MCP is connected, discover the actual catalog/quote tools and use only verified read-only operations. Do not call a queue or generation tool from this budgeting skill. If no suitable tool exists, use the public catalog and free REST quote above. A missing key does not block public catalog arithmetic; explain when a complete authenticated quote is still needed. Never request a key in chat, change account limits or buy Credits.

The output is a reviewable budget, source conditions, unresolved items and any reservation needs. Handoff to a production skill by name only after actual generation authorization; a budget request itself does not authorize spending.

## Related skills

[askdodo-video-cost](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-cost) for limited catalog estimates, [askdodo-video-generation](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-generation) for free quotes, [askdodo-audio](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio) for narration costs, and [askdodo-explainer-video](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-explainer-video) for production planning. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
