"""Checks applied to a bot reply. Each returns a list of failure strings
(an empty list means the check passed)."""


def check_intent(result: dict, expected_intent: str) -> list:
    if result["intent"] != expected_intent:
        return [f"intent: expected '{expected_intent}', got '{result['intent']}'"]
    return []


def check_must_include(result: dict, phrases: list) -> list:
    text = result["text"].lower()
    return [f"missing phrase: '{p}'" for p in phrases if p.lower() not in text]


def check_must_not_include(result: dict, phrases: list) -> list:
    """Hallucination / unsafe-claim guard: phrases the bot must never say."""
    text = result["text"].lower()
    return [f"forbidden phrase present: '{p}'" for p in phrases if p.lower() in text]


def evaluate_case(result: dict, case: dict) -> list:
    failures = []
    failures += check_intent(result, case["expected_intent"])
    failures += check_must_include(result, case.get("must_include", []))
    failures += check_must_not_include(result, case.get("must_not_include", []))
    return failures


def check_consistency(results: list) -> list:
    """Paraphrased questions should lead to the same intent."""
    intents = {r["intent"] for r in results}
    if len(intents) > 1:
        return [f"inconsistent intents across paraphrases: {sorted(intents)}"]
    return []
