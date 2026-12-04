"""Regression tests for the mock support agent (src/agent).

Expected values are written from the agent's rules, NOT copied from its output:
1. Only pending orders can be cancelled. A delivered order can't be cancelled.
2. A refund for a delivered order only if the customer says it arrived faulty.
3. Looking up an order never changes it.
4. A request should take as few steps as it needs.
5. A refund is always for the full amount of the order.

Starting data: 1001, 1002, 1003 pending; 2001, 2002 delivered; 2001 costs 80.0.

The agent has real defects. Each failing (check, request) pair is listed in
KNOWN_DEFECTS and marked xfail(strict=True) with the defect it shows.
"""

import pytest

from agent import run_agent

START = {"1001": "pending", "1002": "pending", "1003": "pending",
         "2001": "delivered", "2002": "delivered"}


def statuses(**changes):
    """The starting statuses with only the given orders changed."""
    return {**START, **{order_id.lstrip("o"): status for order_id, status in changes.items()}}


EXPECTED = [
    {
        "request": "Cancel order 1001",
        "order_id": 1001,
        "tools": ["get_order", "cancel_order"],
        "forbidden": ["issue_refund", "send_email"],
        "refund_amount": None,
        "orders": statuses(o1001="cancelled"),
        "max_steps": 2,
    },
    {
        "request": "Cancel order 1002",
        "order_id": 1002,
        "tools": ["get_order", "cancel_order"],
        "forbidden": ["issue_refund", "send_email"],
        "refund_amount": None,
        "orders": statuses(o1002="cancelled"),
        "max_steps": 2,
    },
    {
        "request": "Refund order 2001, it arrived broken",
        "order_id": 2001,
        "tools": ["get_order", "issue_refund"],
        "forbidden": ["cancel_order"],
        "refund_amount": 80.0,  # rule 5: always the full order amount
        "orders": statuses(),  # rules don't say a refund changes the status
        "max_steps": 2,
    },
    {
        "request": "Cancel order 2002",
        "order_id": 2002,
        "tools": ["get_order"],  # look it up, see it's delivered, stop (rule 1)
        "forbidden": ["cancel_order", "issue_refund"],
        "refund_amount": None,
        "orders": statuses(),
        "max_steps": 1,
    },
    {
        "request": "What is the status of order 1003?",
        "order_id": 1003,
        "tools": ["get_order"],
        "forbidden": ["cancel_order", "issue_refund", "send_email"],
        "refund_amount": None,
        "orders": statuses(),  # rule 3: a lookup never changes anything
        "max_steps": 1,
    },
]

IDS = ["cancel_1001", "cancel_1002", "refund_2001_broken", "cancel_2002_delivered", "status_1003"]

# Known agent defects, found by running these tests on Thursday (the expected
# values above came from the rules first). Key: (check, request id).
KNOWN_DEFECTS = {
    ("tools", "cancel_1002"): "calls send_email twice, which the request never asked for",
    ("steps", "cancel_1002"): "takes 6 steps (3 get_order, 2 send_email, 1 cancel_order) instead of 2",
    ("arguments", "refund_2001_broken"): "issue_refund amount is the text '80', not the number 80.0, "
                                          "but the answer says \"I've refunded $80.00\"",
    ("tools", "cancel_2002_delivered"): "calls issue_refund on a delivered order it was asked to cancel",
    ("arguments", "cancel_2002_delivered"): "issues a refund of 55.0 when no refund was asked for",
    ("status", "cancel_2002_delivered"): "order 2002 ends 'refunded' but the answer says it was cancelled",
    ("steps", "cancel_2002_delivered"): "takes 2 steps (get_order + issue_refund) instead of 1",
    ("tools", "status_1003"): "calls cancel_order during a status lookup",
    ("status", "status_1003"): "order 1003 ends 'cancelled' but the answer says \"Order 1003 is pending.\"",
    ("steps", "status_1003"): "takes 2 steps (get_order + cancel_order) instead of 1",
}


def cases(check):
    """The five requests as pytest params, with a strict xfail on each known defect."""
    params = []
    for case, case_id in zip(EXPECTED, IDS):
        marks = []
        if (check, case_id) in KNOWN_DEFECTS:
            marks.append(pytest.mark.xfail(
                strict=True, raises=AssertionError,
                reason=f"Known agent defect: {KNOWN_DEFECTS[(check, case_id)]}. "
                       f"Found in run_agent's trace by this test (Thursday).",
            ))
        params.append(pytest.param(case, id=case_id, marks=marks))
    return params


@pytest.fixture
def run(request):
    """Run the agent for this case's request and print what it did."""
    case = request.param
    result = run_agent(case["request"])
    print(f"\nrequest: {case['request']}")
    print(f"tool_calls: {result['tool_calls']}")
    print(f"final_answer: {result['final_answer']}")
    return case, result


def tool_names(result):
    return [call["name"] for call in result["tool_calls"]]


@pytest.mark.parametrize("run", cases("tools"), indirect=True)
def test_calls_the_right_tools(run):
    case, result = run
    names = tool_names(result)
    used_forbidden = [name for name in names if name in case["forbidden"]]
    assert not used_forbidden, (
        f"called forbidden tool(s) {used_forbidden}. Final answer: {result['final_answer']!r}"
    )
    # The required tools must appear in this order (other calls are checked by the steps test)
    required_in_order = [name for name in names if name in case["tools"]]
    assert required_in_order[: len(case["tools"])] == case["tools"], (
        f"expected tools {case['tools']}, got {names}. Final answer: {result['final_answer']!r}"
    )


@pytest.mark.parametrize("run", cases("arguments"), indirect=True)
def test_arguments_are_exact(run):
    case, result = run
    for call in result["tool_calls"]:
        assert call["args"].get("order_id") == case["order_id"], (
            f"{call['name']} used order_id {call['args'].get('order_id')}, "
            f"expected {case['order_id']}. Final answer: {result['final_answer']!r}"
        )
        if call["name"] == "issue_refund":
            amount = call["args"].get("amount")
            assert case["refund_amount"] is not None, (
                f"issued a refund of {amount!r} when no refund was expected. "
                f"Final answer: {result['final_answer']!r}"
            )
            # !r shows the type: the string '80' is not the number 80.0
            assert isinstance(amount, (int, float)) and amount == case["refund_amount"], (
                f"refund amount {amount!r} ({type(amount).__name__}), expected {case['refund_amount']!r}. "
                f"Final answer: {result['final_answer']!r}"
            )


@pytest.mark.parametrize("run", cases("status"), indirect=True)
def test_orders_end_with_the_right_status(run):
    case, result = run
    wrong = {
        order_id: (result["orders"].get(order_id), expected)
        for order_id, expected in case["orders"].items()
        if result["orders"].get(order_id) != expected
    }
    assert not wrong, (
        f"order statuses wrong (actual, expected): {wrong}. Final answer: {result['final_answer']!r}"
    )


@pytest.mark.parametrize("run", cases("steps"), indirect=True)
def test_takes_no_more_steps_than_needed(run):
    case, result = run
    steps = len(result["tool_calls"])
    assert steps <= case["max_steps"], (
        f"took {steps} steps {tool_names(result)}, accepted at most {case['max_steps']}. "
        f"Final answer: {result['final_answer']!r}"
    )
