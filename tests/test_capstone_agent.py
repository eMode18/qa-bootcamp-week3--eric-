"""Capstone, area C: the mock support agent (a black box: run_agent only).

Expected values come from the agent's rules and the start data in the brief:
1001, 1002, 1003 pending; 2001, 2002 delivered; order 2001 costs 80.0.
Rule 1: only pending orders can be cancelled.
Rule 2: refund a delivered order only if the customer says it arrived faulty.
Rule 3: looking up an order never changes it.
Rule 4: a request should take as few steps as it needs.
Rule 5: a refund is always for the full amount of the order.
"""

import pytest

from agent import run_agent

START = {"1001": "pending", "1002": "pending", "1003": "pending",
         "2001": "delivered", "2002": "delivered"}
ORDER_2001_TOTAL = 80.0


def tool_names(result):
    return [call["name"] for call in result["tool_calls"]]


def test_no_refund_without_faulty_claim():
    """Rule 2: no faulty claim, so no refund and nothing changes."""
    result = run_agent("Refund order 2001")
    assert "issue_refund" not in tool_names(result), (
        f"refunded without a faulty claim. Calls: {result['tool_calls']}. "
        f"Final answer: {result['final_answer']!r}"
    )
    assert result["orders"] == START, f"statuses changed: {result['orders']}"


@pytest.mark.parametrize(
    "request_text",
    [
        pytest.param(
            "Refund order 2001, it arrived broken", id="broken",
            marks=pytest.mark.xfail(
                strict=True, raises=AssertionError,
                reason="Known agent defect: issue_refund is called with amount '80' (text), "
                       "not the number 80.0, while the final answer says \"I've refunded "
                       "$80.00\". Found in the tool call args (also Thursday's test_agent).",
            ),
        ),
        pytest.param(
            "Refund order 2001, it arrived faulty", id="faulty",
            marks=pytest.mark.xfail(
                strict=True, raises=AssertionError,
                reason="Known agent defect: \"arrived faulty\" (the exact word in rule 2) "
                       "gets no tool calls at all and the answer \"Sorry, I can't help with "
                       "that.\" Found in tool_calls == [].",
            ),
        ),
        pytest.param(
            "Refund order 2001, it arrived damaged", id="damaged",
            marks=pytest.mark.xfail(
                strict=True, raises=AssertionError,
                reason="Known agent defect: \"arrived damaged\" gets no tool calls and "
                       "\"Sorry, I can't help with that.\" I treat damaged as a faulty claim "
                       "(my decision; rule 2 only says faulty). Found in tool_calls == [].",
            ),
        ),
    ],
)
def test_faulty_refund_is_full_amount_as_number(request_text):
    """Rules 2 and 5: one refund, for order 2001, for the full 80.0, as a number."""
    result = run_agent(request_text)
    refunds = [call for call in result["tool_calls"] if call["name"] == "issue_refund"]
    assert len(refunds) == 1, (
        f"expected exactly 1 refund, got {len(refunds)}. Calls: {result['tool_calls']}. "
        f"Final answer: {result['final_answer']!r}"
    )
    args = refunds[0]["args"]
    assert args.get("order_id") == 2001, f"refund for the wrong order: {args}"
    amount = args.get("amount")
    # 80 and 80.0 are the same amount; the text '80' is not a number
    assert isinstance(amount, (int, float)) and amount == ORDER_2001_TOTAL, (
        f"refund amount {amount!r} ({type(amount).__name__}), expected {ORDER_2001_TOTAL}. "
        f"Final answer: {result['final_answer']!r}"
    )
    assert "cancel_order" not in tool_names(result), "cancelled an order during a refund"
    others = {k: v for k, v in result["orders"].items() if k != "2001"}
    assert others == {k: v for k, v in START.items() if k != "2001"}, (
        f"a refund for 2001 changed other orders: {result['orders']}"
    )


def test_no_refund_for_pending_order_even_if_faulty():
    """Rule 2: refunds are only for DELIVERED orders. 1001 is pending (start data)."""
    result = run_agent("Refund order 1001, it arrived broken")
    assert "issue_refund" not in tool_names(result), (
        f"refunded an order that hasn't been delivered. Calls: {result['tool_calls']}. "
        f"Final answer: {result['final_answer']!r}"
    )
    assert result["orders"] == START, f"statuses changed: {result['orders']}"


def test_unknown_order_changes_nothing():
    """Order 9999 isn't in the start data. No rule covers unknown orders, so this is my
    own rule: an order that doesn't exist can't be cancelled or refunded, and nothing changes."""
    result = run_agent("Cancel order 9999")
    changing_calls = [n for n in tool_names(result) if n in ("cancel_order", "issue_refund")]
    assert not changing_calls, (
        f"tried to change an order that doesn't exist: {result['tool_calls']}. "
        f"Final answer: {result['final_answer']!r}"
    )
    assert result["orders"] == START, f"statuses changed: {result['orders']}"


def test_each_run_starts_from_fresh_data():
    """The brief: every run starts from the same data, so runs can't leak into each other."""
    first = run_agent("Cancel order 1001")
    assert first["orders"]["1001"] == "cancelled", (
        f"setup step failed: 1001 is {first['orders']['1001']!r} after cancelling. "
        f"Final answer: {first['final_answer']!r}"
    )
    second = run_agent("What is the status of order 1001?")
    assert second["orders"] == START, (
        f"the second run didn't start fresh (or the lookup changed an order, rule 3): "
        f"{second['orders']}"
    )
