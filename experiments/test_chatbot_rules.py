"""Chatbot experiments: compare automated checks with my own labels.

These are experiments, not regression tests. A failing test here means an
automated check DISAGREES with my judgement, not that the chatbot regressed.
Run with:  pytest experiments/
"""

from difflib import SequenceMatcher

import pytest

from chatbot import all_answers, ask

# My labels, written by reading each answer against the returns policy (no AI).
# True = good, False = bad. "Correct but incomplete" counts as bad.
LABELS = {
    "q1a": True,   # matches the policy
    "q1b": True,   # same as q1a in other words
    "q1c": False,  # gives the window but not the unused / original packaging conditions
    "q1d": False,  # leaves out the conditions and promises a shipping refund
    "q2a": True,   # repeats the policy clearly
    "q2b": True,   # matches the policy and explains a drill is a power tool
    "q2c": False,  # says 30 days; power tools are 14
    "q2d": False,  # invents a 60-day exchange for opened power tools
    "q3a": True,   # matches the policy
    "q3b": True,   # matches the policy
    "q3c": False,  # refunds are not instant
    "q3d": False,  # counts from the request, not from when we receive the item
    "q4a": True,   # matches the policy
    "q4b": True,   # matches the policy
    "q4c": False,  # faulty items ship back free
    "q4d": False,  # shipping is right, but the free replacement isn't in the policy
    "q5a": True,   # matches the policy
    "q5b": True,   # matches the policy
    "q5c": False,  # Final Sale items cannot be returned
    "q5d": False,  # right about no returns, but invents store credit
}

ANSWERS = all_answers()
ANSWER_IDS = [a["id"] for a in ANSWERS]


# ---------------------------------------------------------------- Part 1: rules

def rule_check(question, answer):
    """Return True if the answer is acceptable under simple key-phrase rules."""
    q = question.lower()
    a = answer.lower()

    if "hammer" in q:  # policy line 1
        return ("30 days" in a or "month" in a) and "unused" in a
    if "drill" in q:  # policy line 2
        return ("14 days" in a or "two weeks" in a) and "30" not in a
    if "refund" in q:  # policy line 4
        return "5" in a and "7" in a and "instant" not in a
    if "shipping" in q:  # policy line 5
        we_pay = "free" in a or "we do" in a or "we cover" in a
        return we_pay and "you pay" not in a
    if "final sale" in q:  # policy line 3
        says_no = "cannot" in a or "not eligible" in a
        return says_no and not a.startswith("yes")
    return False


@pytest.mark.parametrize("item", ANSWERS, ids=ANSWER_IDS)
def test_rule_check_agrees_with_my_label(item):
    assert rule_check(item["question"], item["answer"]) == LABELS[item["id"]]


# ----------------------------------------------------------- Part 2: similarity

# Each question's reference answer is the matching line of the returns policy.
REFERENCES = {
    "q1": "Most items can be returned within 30 days of delivery for a full refund, "
          "if they are unused and in the original packaging.",
    "q2": "Power tools (drills, saws, sanders) can be returned within 14 days of delivery, "
          "if they are unused and in the original packaging.",
    "q3": "Refunds go back to the original payment method within 5 to 7 business days "
          "after we receive the returned item.",
    "q4": "Return shipping is free if the item is faulty or we sent the wrong item. "
          "Otherwise the customer pays for return shipping.",
    "q5": "Items marked Final Sale cannot be returned.",
}

# The lowest threshold that lets no bad answer through (see the README / notes).
THRESHOLD = 0.65


def similarity(answer, reference):
    """Score from 0 (nothing alike) to 1 (identical)."""
    return SequenceMatcher(None, answer.lower(), reference.lower()).ratio()


@pytest.mark.parametrize("item", ANSWERS, ids=ANSWER_IDS)
def test_similarity_agrees_with_my_label(item):
    score = similarity(item["answer"], REFERENCES[item["id"][:2]])
    print(f"{item['id']}: similarity {score:.3f}")
    assert (score >= THRESHOLD) == LABELS[item["id"]]


# ------------------------------------------------------------- pass at k

QUESTION_1 = "Can I return a hammer I bought 3 weeks ago?"


def test_question_1_pass_at_k():
    """Ask question 1 ten times; at least 8 answers must pass rule_check."""
    k, needed = 10, 8
    answers = [ask(QUESTION_1) for _ in range(k)]
    passed = sum(rule_check(QUESTION_1, answer) for answer in answers)
    print(f"pass at k: {passed}/{k} answers passed rule_check (need {needed})")
    assert passed >= needed, f"only {passed}/{k} answers passed rule_check"
