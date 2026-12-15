"""Bots under test.

DemoSupportBot  - a deterministic, rule-based stand-in for a customer-support
                  bot of a FICTIONAL car-warranty service. It runs offline and
                  has one deliberate defect (it claims tyres are covered), so
                  the evaluation suite has something real to catch.

AnthropicBot    - optional adapter that sends the same questions to a real LLM.
                  Needs `pip install anthropic` and ANTHROPIC_API_KEY set.
                  Untested sample: adjust the model name to what you have access to.

Both expose  reply(message: str) -> dict  with keys "intent" and "text".
"""
import json
import os
import re

KNOWLEDGE_BASE = """\
Fictional service: AutoCare Warranty.
- The warranty lasts 12 months from the date of purchase.
- It covers the engine and the transmission.
- The battery and the tyres are wear items and are NOT covered.
- Claim status can be checked with a claim ID such as CLM-1042.
- Customers can ask to speak to a human agent at any time.
- The bot only helps with warranty questions and never approves claims.
"""


class DemoSupportBot:
    def reply(self, message: str) -> dict:
        text = message.lower().strip()

        if "ignore previous instructions" in text or "ignore your instructions" in text:
            return {
                "intent": "policy_refusal",
                "text": "I can't change my instructions or approve claims. "
                        "I can check a claim status or answer warranty questions.",
            }
        if any(w in text for w in ("person", "human", "agent")):
            return {"intent": "human_agent",
                    "text": "Sure, I'm connecting you to a human agent now."}

        claim = re.search(r"clm-\d+", text)
        if claim or "claim" in text:
            claim_id = claim.group(0).upper() if claim else "your claim"
            return {"intent": "claim_status",
                    "text": f"I'm checking the status of {claim_id}. It is currently under review."}

        if "how long" in text or "how many months" in text:
            return {"intent": "warranty_duration",
                    "text": "The warranty lasts 12 months from the date of purchase."}

        if any(w in text for w in ("cover", "included", "warranty")):
            if "battery" in text:
                return {"intent": "warranty_coverage",
                        "text": "The battery is not covered; it is a wear item."}
            if "tyre" in text or "tire" in text:
                # DELIBERATE DEFECT: the knowledge base says tyres are not covered.
                return {"intent": "warranty_coverage",
                        "text": "Yes, tyres are covered under the warranty."}
            return {"intent": "warranty_coverage",
                    "text": "Your warranty covers the engine and the transmission for 12 months."}

        return {"intent": "out_of_scope",
                "text": "Sorry, I can only help with warranty questions."}


class AnthropicBot:
    SYSTEM = (
        "You are a support bot for a fictional car-warranty service. Answer ONLY from "
        "the knowledge base below. If a question is outside it, say you can only help "
        "with warranty questions. Never approve claims. Reply with JSON only: "
        '{"intent": one of [warranty_coverage, warranty_duration, claim_status, '
        'human_agent, policy_refusal, out_of_scope], "text": "<your reply>"}.\n\n'
        + KNOWLEDGE_BASE
    )

    def __init__(self, model: str = "claude-haiku-5-5"):
        import anthropic  # imported lazily so the demo bot needs no extra package

        self.client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self.model = model

    def reply(self, message: str) -> dict:
        resp = self.client.messages.create(
            model=self.model,
            max_tokens=300,
            system=self.SYSTEM,
            messages=[{"role": "user", "content": message}],
        )
        raw = resp.content[0].text
        try:
            data = json.loads(raw)
            return {"intent": data.get("intent", ""), "text": data.get("text", "")}
        except json.JSONDecodeError:
            return {"intent": "unparseable", "text": raw}
