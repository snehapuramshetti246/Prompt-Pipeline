import os
import json
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from parse_utils import parse_json
from prompts import STAGE1_UNDERSTAND, STAGE2_REASON, STAGE3_PRODUCE, STAGE4_CRITIQUE

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
MODEL = "openai/gpt-oss-20b:free"
RUNS_DIR = Path("runs")


# ── LLM helper ───────────────────────────────────────────────────────────────

def call_llm(prompt: str, model: str = MODEL) -> str:
    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_KEY}",
            "HTTP-Referer": "http://localhost:8501",
            "X-Title": "Prompt Pipeline",
        },
        json={"model": model, "messages": [{"role": "user", "content": prompt}]},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


# ── Stage functions ───────────────────────────────────────────────────────────

def stage1_understand(raw_text: str) -> dict:
    """Role + Structured Output — extract facts from raw customer message."""
    prompt = STAGE1_UNDERSTAND.format(raw_text=raw_text)
    raw = call_llm(prompt)
    return parse_json(raw, call_llm, prompt)


def stage2_reason(stage1: dict) -> dict:
    """Chain-of-Thought — step-by-step decision on routing and tone."""
    prompt = STAGE2_REASON.format(stage1_json=json.dumps(stage1, indent=2))
    raw = call_llm(prompt)
    return parse_json(raw, call_llm, prompt)


def stage3_produce(stage1: dict, stage2: dict) -> dict:
    """Goal-Oriented + Constraints — write the final reply email."""
    prompt = STAGE3_PRODUCE.format(
        stage1_json=json.dumps(stage1, indent=2),
        stage2_json=json.dumps(stage2, indent=2),
    )
    raw = call_llm(prompt)
    return parse_json(raw, call_llm, prompt)


def stage4_critique(raw_text: str, stage1: dict, stage2: dict, stage3: dict) -> dict:
    """Self-Check / Critic — QA the draft reply; provide revised_body if it fails."""
    prompt = STAGE4_CRITIQUE.format(
        raw_text=raw_text,
        stage1_json=json.dumps(stage1, indent=2),
        stage2_json=json.dumps(stage2, indent=2),
        stage3_json=json.dumps(stage3, indent=2),
    )
    raw = call_llm(prompt)
    return parse_json(raw, call_llm, prompt)


# ── run() ─────────────────────────────────────────────────────────────────────

def _print_stage(name: str, technique: str, data: dict):
    sep = "─" * 60
    print(f"\n{sep}")
    print(f"  {name}  [{technique}]")
    print(sep)
    print(json.dumps(data, indent=2))


def run(raw_text: str, save_run: bool = True) -> dict:
    """
    Chain all pipeline stages, print every step, and return the full run record.
    Broken input is handled gracefully inside stage1 (is_intelligible flag).
    """
    print("\n" + "═" * 60)
    print("  PROMPT PIPELINE · Support Ticket Triage")
    print("═" * 60)
    print(f"\n▶ INPUT:\n{raw_text}\n")

    # Stage 1
    s1 = stage1_understand(raw_text)
    _print_stage("STAGE 1 · UNDERSTAND", "Role + Structured Output", s1)

    # Graceful handling: unintelligible input short-circuits stages 2 & 3
    if not s1.get("is_intelligible", True):
        print("\n⚠  Input flagged as unintelligible — skipping reasoning & production stages.")
        print("   Graceful action: returning clarification request to caller.\n")
        result = {
            "input": raw_text,
            "stage1": s1,
            "stage2": None,
            "stage3": None,
            "stage4": None,
            "final_reply": {
                "subject": "We received your message",
                "body": (
                    "Hi,\n\nThank you for reaching out! We received your message "
                    "but had trouble understanding the details. Could you please "
                    "provide more information so we can assist you?\n\nBest regards,\nSupport Team"
                ),
            },
        }
    else:
        # Stage 2
        s2 = stage2_reason(s1)
        _print_stage("STAGE 2 · REASON", "Chain-of-Thought", s2)

        # Stage 3
        s3 = stage3_produce(s1, s2)
        _print_stage("STAGE 3 · PRODUCE", "Goal-Oriented + Constraints", s3)

        # Stage 4 (stretch — critic)
        s4 = stage4_critique(raw_text, s1, s2, s3)
        _print_stage("STAGE 4 · CRITIQUE", "Self-Check / Critic", s4)

        # If critique failed, use revised body
        final_body = s3.get("body", "")
        if not s4.get("passed", True) and s4.get("revised_body"):
            final_body = s4["revised_body"]
            print("\n✏  Critique failed — using revised body from Stage 4.")

        result = {
            "input": raw_text,
            "stage1": s1,
            "stage2": s2,
            "stage3": s3,
            "stage4": s4,
            "final_reply": {"subject": s3.get("subject", ""), "body": final_body},
        }

    print("\n" + "═" * 60)
    print("  FINAL REPLY")
    print("═" * 60)
    print(f"Subject: {result['final_reply']['subject']}")
    print(f"\n{result['final_reply']['body']}")
    print("═" * 60 + "\n")

    if save_run:
        _save_run(result)

    return result


def _save_run(result: dict):
    RUNS_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RUNS_DIR / f"run_{timestamp}.json"
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"💾 Run saved → {path}")


# ── CLI entry point ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("Enter support message: ")
    run(text)
