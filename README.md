# 🔬 Prompt Pipeline — Support Ticket Triage

A multi-stage LLM prompt chain that triages customer support tickets using 4 chained prompts over OpenRouter.

## Task
**Support Ticket Triage** — given a raw customer message, the pipeline produces:
- A structured ticket classification (type · priority · sentiment)
- A routing decision with reasoning
- A drafted reply email
- A QA critique with optional revision

## Stages

| Stage | Name | Technique | Output |
|---|---|---|---|
| 1 | UNDERSTAND | Role + Structured Output | `ticket_type`, `priority`, `sentiment`, `key_facts` |
| 2 | REASON | Chain-of-Thought | `reasoning_steps`, `assigned_team`, `sla_hours`, `response_tone` |
| 3 | PRODUCE | Goal-Oriented + Constraints | `subject`, `body`, `confidence` |
| 4 | CRITIQUE | Self-Check / Critic | `passed`, `score`, `revised_body` |

## Setup

```bash
pip install requests streamlit
export OPENROUTER_API_KEY=your_key_here
```

## Run

**CLI:**
```bash
python pipeline.py "Your customer message here"
```

**Streamlit UI:**
```bash
streamlit run app.py
```

## Broken-Input Handling

If Stage 1 detects `is_intelligible: false` (gibberish, missing fields, unknown language), Stages 2 & 3 are skipped and a polite clarification reply is returned directly. No crash, no hallucinated classification.

## Project Structure

```
prompt_pipeline/
├── pipeline.py       # Core: call_llm, stage functions, run()
├── prompts.py        # All prompt templates
├── parse_utils.py    # parse_json() with retry loop (max 3)
├── app.py            # Streamlit UI
├── runs/             # Auto-saved JSON run outputs
└── README.md
```

## ⚠ Weakest-Link Reflection

**Stage 2 · REASON** is the weakest stage. It relies entirely on the model's parametric knowledge to decide SLA hours, team routing, and escalation — there is no ground truth to check against. A bad classification in Stage 1 silently propagates here, and the chain-of-thought reasoning can be plausible-sounding but wrong (e.g. routing a billing issue to engineering). Detection: add a schema validator that checks `sla_hours` is within known SLA tiers, and track routing accuracy against resolved tickets in a database. Fix: a retrieval step over the company's internal routing rules and SLA policy document would replace parametric guessing with grounded facts — exactly what Day 4 RAG enables.
