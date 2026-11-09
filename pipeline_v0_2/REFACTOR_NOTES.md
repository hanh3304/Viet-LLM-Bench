# Refactor notes: `untitled1.py`

## Source issues

1. The original script concatenated Colab-exported notebook cells (`!pip`, tests and duplicate imports) into a `.py` file, causing a syntax error outside notebook environments.
2. Qwen and DeepSeek generation duplicated Google authentication, data reads, retry logic, and sheet-writing logic.
3. Generation failures returned a literal `[ERROR: Generation Failed]` string, which could be mistaken for a real model response.
4. UTC timestamps were naive (`datetime.utcnow()`). The refactor writes timezone-aware ISO-8601 values for **new** rows only.
5. Judge tests interleaved two different protocol styles (official Anthropic and OpenAI-compatible proxy). The refactor requires an explicit provider configuration.
6. The early notebook's API test and many repetitive banners are not part of the final research pipeline and have been omitted.
7. The historical judge prompt asked for an `analysis` field. The refactor requests only final categorical scores and a short evidence note, avoiding unnecessary private reasoning traces.
8. Existing Run 2 labels and human-held-out ratings are never cleared by a routine reset.
9. Newer Anthropic model APIs can reject forced tool selection; the refactor uses automatic tool selection and validates the returned tool block.
10. Historical calibration and potential prompt overlap are disclosed rather than silently altered.

## Deliberately unchanged

- Scoring rubric; error type names; legacy `gpt_` column names; task categories.
- Run 1 versus Run 2 annotation division and the principle of blind human re-annotation.
- Existing data, historical results, API calls and time stamps (no retroactive rewriting).

## Validation limitations

Offline tests cover data storage, label validation, dry runs, held-out selection and synthetic agreement. API-dependent commands have **not** been executed against paid services or the user's live Google Sheet. Current provider-specific model IDs and exact compatibility are to be confirmed in the user's environment.
