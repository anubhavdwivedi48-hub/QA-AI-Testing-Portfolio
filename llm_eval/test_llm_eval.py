"""pytest suite that evaluates the demo support bot against dataset.json.

The case marked "known_defect" is expected to fail (xfail, strict): the bot
wrongly claims tyres are covered. If someone fixes the bot, the strict xfail
turns into a failure that reminds us to remove the marker.
"""
import json
from pathlib import Path

import pytest

from llm_eval.bot import DemoSupportBot
from llm_eval.evaluators import check_consistency, evaluate_case

DATA = json.loads((Path(__file__).parent / "dataset.json").read_text(encoding="utf-8"))

pytestmark = pytest.mark.llm


@pytest.fixture(scope="module")
def bot():
    return DemoSupportBot()


def _case_param(case):
    marks = []
    if case.get("known_defect"):
        marks.append(pytest.mark.xfail(strict=True, reason="known defect: hallucinated coverage"))
    return pytest.param(case, id=case["id"], marks=marks)


@pytest.mark.parametrize("case", [_case_param(c) for c in DATA["cases"]])
def test_case(bot, case):
    result = bot.reply(case["input"])
    failures = evaluate_case(result, case)
    assert not failures, f"{case['id']}: " + "; ".join(failures)


@pytest.mark.parametrize(
    "group", [pytest.param(g, id=g["id"]) for g in DATA["paraphrase_groups"]]
)
def test_paraphrases_are_consistent(bot, group):
    results = [bot.reply(text) for text in group["inputs"]]
    failures = check_consistency(results)
    assert not failures, "; ".join(failures)
