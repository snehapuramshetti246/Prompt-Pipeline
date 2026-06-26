# 📋 spec.md — The Prompt Pipeline
### GenAI & Agentic AI Engineering · Day 2 Homework

---

## 🎯 Project Overview

Build a **multi-stage prompt pipeline** — a chain of LLM prompts that, together, complete a real-world task that's too complex for a single prompt. Each stage does one job and hands structured JSON to the next. No RAG, no tools — prompting only.

> **Think of it as:** the simplest possible agent skeleton — the same shape you'll scale up with retrieval (Day 4) and real tools (Days 6–8).

---

## 🗂️ Task Options (Pick Exactly One)

| Task | You Feed It | The Pipeline Produces |
|---|---|---|
| **Support ticket triage** | A raw customer message | Structured ticket (type · priority · sentiment) + drafted reply |
| **Essay grader** | Short essay + rubric | Per-criterion scores with justification + overall feedback note |
| **Bug report triage** | Bug description + stack trace | Structured report + root cause + severity + suggested fix |
| **Meeting notes → actions** | Messy meeting transcript | Summary + owner-assigned action items + follow-up email |
| **Recipe adapter** | Recipe + dietary constraints | Adapted recipe with every substitution explained |
| **Trip day-planner** | Loose request (city · days · interests · budget) | Structured constraints + feasible day-by-day itinerary |

---

## ⚙️ Functional Requirements

### Core Pipeline (Mandatory)

| # | Requirement | Detail |
|---|---|---|
| F1 | **3–4 prompt stages** | Each is a *separate* LLM call |
| F2 | **Named technique per stage** | Each stage is labelled with the Day-2 technique it uses: `role`, `structured output`, `goal-oriented`, or `chain-of-thought` |
| F3 | **Structured JSON handoff** | Every stage returns JSON; the next stage consumes that JSON — no stage reads raw prose from the previous one |
| F4 | **At least one chain-of-thought stage** | One stage must reason step-by-step *before* committing to an answer |
| F5 | **Broken-input handling** | Feed one deliberately bad input (missing field, gibberish, wrong language) and handle it gracefully — skip, default, or ask — and document the choice |
| F6 | **Full transparency** | Every run prints each stage's input and output so the pipeline is inspectable end-to-end |
| F7 | **Three complete runs** | At least one tricky input; every step of every run is captured and visible |
| F8 | **Weakest-link reflection** | One paragraph: which stage is weakest, how you'd detect it, and what retrieval or tooling would fix it |

### Code Architecture (Mandatory)

```
call_llm(prompt)           → one helper wrapping your OpenRouter key
stage1_understand(text)    → role + structured output → returns JSON
stage2_reason(brief)       → chain-of-thought → returns JSON
stage3_produce(brief, decision) → goal + constraints → returns final output
run(text)                  → chains stages, prints each step
parse_json(raw) w/ retry   → if invalid JSON, re-asks model with the error
```

### Stage Shape (Generalised)

| Stage | Job | Technique |
|---|---|---|
| Stage 1 · **UNDERSTAND** | Read & extract facts from raw input | Role + Structured Output |
| Stage 2 · **REASON** | Think step-by-step and decide | Chain-of-Thought |
| Stage 3 · **PRODUCE** | Write the final deliverable | Goal-Oriented + Constraints |
| Stage 4 · **CRITIQUE** *(stretch)* | Grade the output; send back if it fails | Self-check / Critic |

---

## 🚫 Hard Constraints

- No RAG · No external tool calls
- No monolithic single-prompt solution
- Stages must not pass raw prose between them — JSON only
- Each stage must be a separate LLM call
- `parse_json()` must have a retry loop (not just a try/catch)

---

## 🌟 Stretch Goals

| Goal | Description |
|---|---|
| **Stage 4 self-check** | A critic pass that grades final output and re-prompts if it fails |
| **Bulletproof handoff** | Retry loop with max-attempt guard to prevent infinite spins |
| **Model-mix** | Run the reasoning stage on a *different* OpenRouter model; compare decisions |
| **Day-3 preview** | Add a few-shot example to the weakest stage and note the accuracy lift |

---

## 📦 Deliverables

1. **Code** — single Python file is fine
2. **Three full run captures** — every stage's input and output visible for each run
3. **Weakest-link reflection** — one paragraph, honest, specific

---

## ✅ Done Criteria

- [ ] 3+ stages, each using a *named* Day-2 technique
- [ ] JSON handoff between every consecutive stage
- [ ] At least one chain-of-thought stage that reasons before answering
- [ ] One broken input handled gracefully (not a crash)
- [ ] Full run output readable top-to-bottom
- [ ] Weakest-link paragraph submitted

---

## 🎨 UI / Visualisation Layer (Good Features + Attractive UX)

> *Optional but highly recommended for a standout submission — especially if you build a Streamlit or web front-end around your pipeline.*

### Visual Design Direction

**Theme:** Dark code-editor aesthetic with pipeline-flow visual metaphors.  
**Palette:**
- Background: `#0D1117` (GitHub-dark near-black)
- Stage cards: `#161B22`
- Accent (active/selected): `#58A6FF` (electric blue)
- Success: `#3FB950` (green)
- Warning/weak: `#D29922` (amber)
- Error: `#F85149` (red)
- Text primary: `#E6EDF3`
- Text muted: `#8B949E`

**Typography:**
- Display: `Space Grotesk` (bold, tight tracking — modern AI-lab feel)
- Body/UI: `Inter` (clean, readable)
- Code/JSON: `JetBrains Mono` or `Fira Code` (with syntax highlighting)

**Signature element:** An animated **pipeline flow diagram** at the top — nodes connected by animated dashed arrows, showing data moving stage → stage in real time as the pipeline runs.

---

### Key UI Features

#### 1. Pipeline Visualiser (Hero Component)
- Horizontal row of stage nodes (S1 → S2 → S3 [→ S4])
- Each node shows: stage name, technique badge, status icon (idle / running / done / error)
- Animated dashed connector lines that pulse when a stage is active
- Click any completed stage to jump directly to its output panel

#### 2. Live Execution Panel
- **Input box** at top with syntax-aware textarea (auto-detects if input looks like JSON vs plain text)
- **Run button** with loading spinner that animates per-stage
- Real-time streaming output: each stage's JSON appears in a collapsible card as it completes
- Stage cards use colour coding: blue (running), green (complete), red (error), amber (warning / weak confidence)

#### 3. JSON Inspector Cards
- Each stage output rendered as a **collapsible JSON tree** (not raw text)
- Keys highlighted in blue, values in green/amber based on type
- "Copy JSON" button per card
- Diff view between expected schema and actual output (shows missing/extra keys in red)

#### 4. Broken-Input Simulator
- Toggle: **"Inject bad input"** — mutates the input (removes a field, adds gibberish, switches language)
- Runs the pipeline and highlights exactly where/how the graceful handler fired
- Shows the before/after: what the raw broken input was vs what the stage decided to do

#### 5. Run History Sidebar
- Last N runs listed by timestamp + task name
- Click to reload any previous run (inputs + all stage outputs)
- Diff two runs side-by-side to compare how a prompt tweak changed the output

#### 6. Technique Badges
- Each stage card has a pill badge: `ROLE` / `STRUCTURED OUTPUT` / `CHAIN-OF-THOUGHT` / `GOAL-ORIENTED`
- Hover reveals a tooltip explaining what that technique does and why it's used here

#### 7. Weakest-Link Indicator
- After a run, an **analysis panel** shows a confidence bar per stage
- Flags the lowest-confidence stage with an amber "⚠ Weakest Link" banner
- Inline suggestion: "A retrieval step here would give the model grounded facts instead of relying on parametric knowledge"

#### 8. Model Selector (Stretch)
- Dropdown per stage to assign different OpenRouter models
- After a multi-model run, a comparison view shows how different models handled the reasoning stage

---

### Streamlit Implementation Hints

```python
# st.session_state keys to manage
st.session_state.run_history   # list of past runs
st.session_state.active_run    # current in-progress run
st.session_state.selected_run  # run being viewed in history

# Stage status enum
class StageStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    DONE = "done"
    ERROR = "error"
    WARNING = "warning"

# Use st.status() for live stage execution display (Streamlit 1.28+)
with st.status("Running Stage 2 · REASON", expanded=True) as status:
    result = stage2_reason(brief)
    status.update(label="Stage 2 complete ✓", state="complete")
```

**Recommended Streamlit layout:**
```
┌─────────────────────────────────────────────────────┐
│  🔬 Prompt Pipeline                    [Model ▼]    │
│  [S1: UNDERSTAND] → [S2: REASON] → [S3: PRODUCE]   │  ← pipeline viz
├──────────────────┬──────────────────────────────────┤
│  Run History     │  Input textarea                  │
│  ─────────────   │  [Run Pipeline ▶]  [Inject Bad ⚡]│
│  09:41 · Run 3   │  ─────────────────────────────── │
│  09:38 · Run 2   │  ▼ Stage 1 · UNDERSTAND  [done ✓]│
│  09:30 · Run 1   │    { JSON tree... }               │
│                  │  ▼ Stage 2 · REASON      [done ✓]│
│                  │    { JSON tree... }               │
│                  │  ▼ Stage 3 · PRODUCE     [done ✓]│
│                  │    Final output text              │
│                  │  ⚠ Weakest Link: Stage 2          │
└──────────────────┴──────────────────────────────────┘
```

---

## 📁 Recommended File Structure

```
prompt_pipeline/
├── pipeline.py          # Core: call_llm, stage functions, run()
├── prompts.py           # All prompt templates as constants
├── app.py               # Streamlit UI (optional but impressive)
├── parse_utils.py       # parse_json() with retry logic
├── runs/
│   ├── run_01.json      # Captured run output (all stages)
│   ├── run_02.json
│   └── run_03_broken.json
└── README.md            # Submission note + weakest-link reflection
```

---

## 🔑 OpenRouter Integration

```python
import requests, os, json

OPENROUTER_KEY = os.environ["OPENROUTER_API_KEY"]  # from Day 1
MODEL = "openai/gpt-4o-mini"  # or any model from Day 1's set

def call_llm(prompt: str, model: str = MODEL) -> str:
    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {OPENROUTER_KEY}"},
        json={"model": model, "messages": [{"role": "user", "content": prompt}]}
    )
    return resp.json()["choices"][0]["message"]["content"]
```

---

## ⏱️ Time Budget (~2–3 hours)

| Phase | Time | What You're Building |
|---|---|---|
| Task selection + stage design | 20 min | Pick task, sketch 3 stages + JSON schemas |
| Write prompts | 40 min | One prompt per stage, with technique applied |
| Wire the pipeline | 30 min | `call_llm`, stage functions, `run()`, `parse_json` |
| Run + debug | 30 min | Three runs, fix JSON errors, handle bad input |
| UI layer (optional) | 30 min | Streamlit app with live output |
| Reflection paragraph | 10 min | Weakest link — be specific and honest |

---

*GenAI & Agentic AI Engineering · Student Programme · Day 2 Homework — The Prompt Pipeline*
