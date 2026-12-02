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
