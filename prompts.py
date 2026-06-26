# ── Stage 1 · UNDERSTAND ─────────────────────────────────────────────────────
# Technique: Role + Structured Output
STAGE1_UNDERSTAND = """You are an expert support ticket classifier at a SaaS company.

Analyse the customer message below and extract structured information.

Customer message:
\"\"\"
{raw_text}
\"\"\"

Respond ONLY with a valid JSON object — no explanation, no markdown fences:
{{
  "ticket_type": "<billing | technical | account | feature_request | other>",
  "priority": "<critical | high | medium | low>",
  "sentiment": "<angry | frustrated | neutral | satisfied | positive>",
  "language": "<detected language, e.g. English>",
  "is_intelligible": <true | false>,
  "key_facts": ["<fact 1>", "<fact 2>"]
}}

Rules:
- If the message is gibberish or unintelligible, set is_intelligible to false and use sensible defaults for the other fields.
- key_facts: 2-4 short bullet points summarising what the customer actually said.
"""

# ── Stage 2 · REASON ─────────────────────────────────────────────────────────
# Technique: Chain-of-Thought
STAGE2_REASON = """You are a senior support manager deciding how to handle a classified ticket.

Ticket classification:
{stage1_json}

Think step-by-step before reaching your conclusions:
1. Consider the ticket type and what team/resource it needs.
2. Consider the priority — what SLA does this imply?
3. Consider the sentiment — does tone change how we should respond?
4. If is_intelligible is false, decide the best graceful action.
5. Decide on an escalation path and a response tone.

After your reasoning, respond ONLY with a valid JSON object:
{{
  "reasoning_steps": ["<step 1>", "<step 2>", "<step 3>"],
  "assigned_team": "<billing | engineering | account_management | product | support_general>",
  "sla_hours": <integer — target first response in hours>,
  "response_tone": "<empathetic | professional | apologetic | informative>",
  "escalate": <true | false>,
  "graceful_action": "<null, or description if input was bad>"
}}
"""

# ── Stage 3 · PRODUCE ────────────────────────────────────────────────────────
# Technique: Goal-Oriented + Constraints
STAGE3_PRODUCE = """You are a customer support agent writing a reply email.

Use these inputs to craft the response:

Classification:
{stage1_json}

Decision:
{stage2_json}

Goal: Write a helpful, on-brand reply that resolves or acknowledges the customer's issue.

Constraints:
- Match the response_tone from the decision.
- Keep the reply under 120 words.
- Do NOT promise specific timelines unless sla_hours is provided.
- If graceful_action is not null, acknowledge the issue politely and ask for clarification.
- Open with a greeting, close with a support signature.

Respond ONLY with a valid JSON object:
{{
  "subject": "<email subject line>",
  "body": "<full reply email body>",
  "confidence": <0.0–1.0, your confidence this reply fully addresses the ticket>
}}
"""

# ── Stage 4 · CRITIQUE (stretch) ─────────────────────────────────────────────
# Technique: Self-Check / Critic
STAGE4_CRITIQUE = """You are a quality-assurance reviewer for customer support replies.

Original ticket (raw):
{raw_text}

Classification: {stage1_json}
Decision:       {stage2_json}
Draft reply:    {stage3_json}

Evaluate the draft reply on these criteria:
1. Does it address the ticket_type correctly?
2. Does it match the specified response_tone?
3. Is it under 120 words?
4. Is it free of false promises?

Respond ONLY with a valid JSON object:
{{
  "passed": <true | false>,
  "score": <0–10>,
  "issues": ["<issue 1 if any>"],
  "revised_body": "<improved email body if passed is false, else null>"
}}
"""
