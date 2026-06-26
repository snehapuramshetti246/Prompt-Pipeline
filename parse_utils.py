import json
import re

MAX_RETRIES = 3

def parse_json(raw: str, call_llm_fn=None, original_prompt: str = "") -> dict:
    """
    Parse JSON from raw LLM output. If invalid, retries by re-asking the model.
    Falls back to a default error dict after MAX_RETRIES.
    """
    def extract(text: str):
        # Strip markdown code fences if present
        match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if match:
            text = match.group(1)
        return json.loads(text.strip())

    # First attempt
    try:
        return extract(raw)
    except (json.JSONDecodeError, ValueError):
        pass

    # Retry loop
    if call_llm_fn and original_prompt:
        last_raw = raw
        for attempt in range(1, MAX_RETRIES + 1):
            retry_prompt = (
                f"{original_prompt}\n\n"
                f"Your previous response was not valid JSON:\n{last_raw}\n\n"
                f"Return ONLY a valid JSON object, no explanation."
            )
            last_raw = call_llm_fn(retry_prompt)
            try:
                return extract(last_raw)
            except (json.JSONDecodeError, ValueError):
                continue

    # Graceful fallback
    return {"error": "Failed to parse JSON", "raw": raw}
