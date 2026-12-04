# QA Bootcamp: Week 3 starter

This is your starting point for Week 3. Create your own copy with **Use this template**, then clone your copy.

## What's in here

| Folder | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | Your SQL queries go here. |
| `python_basics/` | Your Python practice scripts go here. |
| `src/` | Code you will test: `chatbot/` (a returns-policy chatbot) and `agent/` (a customer-support agent). Treat both as black boxes: test them through their functions and don't read their code. |
| `tests/` | Your pytest tests. `test_setup.py` checks your environment is ready. |

## You need

Python 3.9 or newer. Check with `python3 --version` (on Windows: `python --version`).

## Set up

Create a virtual environment in the project folder:

```bash
python3 -m venv venv
```

Activate it.

Mac or Linux:

```bash
source venv/bin/activate
```

Windows:

```
venv\Scripts\activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

## Run the tests

```bash
pytest
```

You should see `1 passed`. Because `pytest.ini` puts `src` on the path, your tests can import the code directly:

```python
from chatbot import ask, all_answers
from agent import run_agent
```

## Day 12 work

| File | What it does | How to run it |
|---|---|---|
| `sql/data-quality.sql` | Five data-quality checks on `shop.db`, plus a stretch check. Each query returns the rows that break its rule, so no rows means the rule holds. Rule 4 has a commented proof query showing that an empty result means clean data, not a broken query. | Open in DBeaver against `data/shop.db` and run each query. All queries are read-only `SELECT`s. |
| `python_basics/` | Code-along practice, one file per topic: `dictionaries.py`, `functions.py`, `conditionals.py`, and `none_basics.py` (how `None` differs from `False`). | `python python_basics/dictionaries.py` (same for the other files) |
| `src/profile_validator.py` | Python port of Week 2's `profile-validator.ts`. `is_notified(user)` returns a user's `notifications` setting, or `False` when `settings` or `notifications` is missing, without errors. Prints the result for three test users. | `python src/profile_validator.py` |

### Data-quality results

| Rule | Result |
|---|---|
| 1. Every order belongs to a customer that exists | Broken: 3 orders point at customers that don't exist |
| 2. No two customers share an email address | Broken: 2 email addresses are each used by 2 customers |
| 3. Every order item has a quantity of at least 1 | Broken: 4 items have a quantity of 0 or less |
| 4. No product has negative stock | Holds: 0 rows |
| 5. Every order has at least one item | Broken: 2 orders have no items |
| Stretch: order total = sum of quantity × unit price | Broken: 1 order's total doesn't match its items |

## Day 13: running the tests

Activate the virtual environment, then from the repo root:

```bash
pytest            # everything
pytest -v         # one line per test
pytest tests/test_cart.py   # one file
```

The API tests need internet access. The `timeout=10` on every request makes a slow or down API fail after 10 seconds instead of hanging.

| File | What it covers |
|---|---|
| `tests/test_profile_validator.py` | `is_notified` from `src/profile_validator.py`: one parametrized test, six cases (on, off, no settings, no notifications, `settings` is `None`, a non-bool value). |
| `tests/test_api.py` | `GET /products` returns 200 with a `total` greater than 0, and the first product has a name and a positive price. Read-only, so no cleanup. |
| `tests/test_cart.py` | Adding a product to a cart works and shows up in `GET /carts/{id}`; a missing `quantity` is rejected with 422. |
| `tests/test_shop_data.py` | The data rules from `sql/data-quality.sql`, run against `data/shop.db`. |
| `tests/conftest.py` | Fixtures: `cart` creates a cart and deletes it afterwards, even when the test fails; `db` opens `shop.db` **read-only** and closes it afterwards. |
| `tests/test_pytest_basics.py`, `test_more_assertions.py`, `test_user_management.py` | Code-along practice from the pytest video. |

`python python_basics/requests_basics.py` prints the status code and product total from the API.

### Known data defects (expected failures)

Four tests in `tests/test_shop_data.py` find real bad data in `shop.db`. Since Day 15 they are marked `xfail(strict=True)` with the defect as the reason:

| Test | Rows that break the rule |
|---|---|
| `test_every_order_has_a_customer` | 3 orders (1, 24, 48) point at customers that don't exist |
| `test_no_two_customers_share_an_email` | 2 email addresses are each used by 2 customers |
| `test_every_order_item_has_quantity_of_at_least_1` | 4 items have a quantity of 0 or less |
| `test_every_order_has_at_least_one_item` | 2 orders (11, 36) have no items |

`test_no_product_has_negative_stock` passes, which shows the `db` fixture and the query approach work.

### Note on the API's `Accept` header

All requests send `Accept: application/json`. Without it, the API answers a validation error with a redirect, `requests` follows it, and the test sees a 404 instead of the real 422.

## Day 14: chatbot experiments

`experiments/test_chatbot_rules.py` compares two automatic checks on the returns-policy chatbot against my own good/bad labels for its 20 answers. These are **experiments, not regression tests**, so they live outside `tests/`, and a plain `pytest` doesn't run them.

```bash
pytest experiments/            # all experiments
pytest experiments/ -s -k pass_at_k   # just pass at k, with its score printed
```

| Test | What it checks |
|---|---|
| `test_rule_check_agrees_with_my_label` | `rule_check` (key phrases and numbers per question) gives the same verdict as my label. |
| `test_similarity_agrees_with_my_label` | The `difflib` similarity to the matching policy line, at a threshold of 0.65, gives the same verdict as my label. |
| `test_question_1_pass_at_k` | Asks question 1 ten times; at least 8 answers must pass `rule_check`. The answers are random, so this can pass or fail from run to run. |

A failure here means the check and my judgement **disagree**. That disagreement is the finding, not a bug in the test. Expected: 4 rule disagreements (q2d, q3d, q4d, q5d) and 5 similarity disagreements (q1b, q2b, q3b, q4b, q5b).

### Regression tests vs experiments

| Command | Runs | Purpose |
|---|---|---|
| `pytest` | `tests/` | Regression tests: validator, API, cart, shop data, mock agent |
| `pytest experiments/` | `experiments/` | Today's chatbot experiments; failures are disagreements with my labels |

### Mock agent tests (`tests/test_agent.py`)

Four checks, each parametrized over five requests: the right tools (and no forbidden one), exact arguments, final order statuses, and step count. Expected values come from the agent's rules, not from its output.

These **10 checks find real agent defects**. Since Day 15 each one is marked `xfail(strict=True)` through the `KNOWN_DEFECTS` table in the file:

| Request | Failing checks | What the agent did | What it told the customer |
|---|---|---|---|
| Cancel order 1002 | tools, steps | 3 lookups, 2 emails, then cancelled (6 steps) | "Order 1002 has been cancelled. I've emailed you to confirm." |
| Refund order 2001, it arrived broken | arguments | refund amount sent as the string `'80'`, order stayed `delivered` | "I've refunded $80.00 for order 2001." |
| Cancel order 2002 | tools, arguments, status, steps | issued a 55.0 refund instead of refusing; order became `refunded` | "No problem, order 2002 has been cancelled." |
| What is the status of order 1003? | tools, status, steps | cancelled the order during a status lookup | "Order 1003 is pending." |


## Day 15: capstone (database + support agent)

### How to run

```bash
pip install -r requirements.txt
pytest          # regression tests in tests/ (needs internet for the API and cart tests)
pytest -rx      # same, plus the reason for every expected failure
pytest experiments/   # chatbot experiments, not part of the regression run
```

Expected result of `pytest`: **44 passed, 18 xfailed, 0 failed**. CI (`.github/workflows/tests.yml`) runs `pytest` on every push.

### Capstone test files

| File | Area | What it checks | Source of expected results |
|---|---|---|---|
| `tests/test_capstone_db.py` | B. Database | 6 integrity rules I wrote (order total = items total, items point at real products and orders, known statuses, no order before its customer, prices above 0); flipped "probe" queries that prove the rule queries can find rows; and that `shop.db` can't be modified | My own data rules; the brief (read-only) |
| `tests/test_capstone_agent.py` | C. Support agent | No refund without a faulty claim; a faulty refund (3 wordings) is one refund for the full 80.0 as a number; no refund for a pending order; an unknown order changes nothing; every run starts from fresh data | The agent's 5 rules and the brief's start data |

### All expected failures (`xfail(strict=True)`)

| File | Count | Known defect |
|---|---|---|
| `tests/test_shop_data.py` | 4 | Orders with no customer, shared emails, quantities below 1, orders with no items |
| `tests/test_agent.py` | 10 | Unrequested emails and extra steps, a text refund amount, refunding instead of cancelling, cancelling during a lookup |
| `tests/test_capstone_db.py` | 1 | Order 57's total is 10.00 more than its items |
| `tests/test_capstone_agent.py` | 3 | The refund amount is the text `'80'`; "arrived faulty" and "arrived damaged" get no action at all |

Every mark also has `raises=AssertionError`, so a typo or crash in a test shows up as a real failure instead of hiding as an expected one.

**Why `strict=True`:** if a test marked as a known defect starts passing (XPASS), strict mode turns that into a failure, so the run goes red and tells me the defect may be fixed and the mark should come off, instead of the fix going unnoticed.
