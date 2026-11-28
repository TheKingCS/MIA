"""
core.money_actions
====================

Every change the Money screen can make (2026-10-06, DEC-0017: the web
does everything the PC app's Budget screen does), as action kinds on the
contract in core/actions.py: Propose → Approve → Execute → Record → Undo.

One table, `RECORDS`, describes each kind of money record (bills, income
sources, income, expenses, debts, savings goals): its fields, and the BudgetManager
methods that add, edit and delete it. From it come the action kinds
(`bill.add`, `bill.edit`, `bill.delete`, ...), the sentence the person
approves ("Change Electric: amount $120.00 → $130.00"), and the forms the
web shows (`form_spec()`), so they can't drift apart. Plus `debt.pay`,
savings goals and what's put into them (`savings_goal.put_in`: only the count, no money moves), monthly budget
targets, and `expense.business`: which of your businesses
a charge was for, or that it was personal (core/business_tagging.py; by
voice, tag_charge).

The engine keeps every rule: amounts can't be negative, dates are real
dates, categories come from the budget's own lists. None of these are
for a child account (core/actions.py refuses them).
"""

from __future__ import annotations

from core.actions import ACTION_TYPES, ActionError, ActionType, _need
from core.record_actions import Field, Record, field_dict, get, parse, record_form, record_kinds


def _lists():
    """The expense categories, income categories and debt types, imported late from the budget store."""
    from core.budget_manager import DEBT_TYPES, EXPENSE_CATEGORIES, INCOME_CATEGORIES

    return tuple(EXPENSE_CATEGORIES), tuple(INCOME_CATEGORIES), tuple(DEBT_TYPES)


_EXPENSE, _INCOME, _DEBT = _lists()

RECORDS: dict[str, Record] = {r.key: r for r in (
    Record("bill", "bill", "bill_id", "get_bill", "add_bill", "update_bill", "delete_bill", delete_note="Its past payments stay in Expenses.", fields=(
        Field("name", "Name", "text", True),
        Field("amount", "Amount", "money", True),
        Field("due_date", "Due date", "date", True, say="due"),
        Field("recurrence", "Repeats", "recurrence", default="monthly", say="repeats"),
        Field("category", "Category", "choice", options=_EXPENSE, default="Utilities"),
        Field("notes", "Notes", "textarea"),
    )),
    Record("income_source", "income source", "source_id", "get_income_source", "add_income_source",
           "update_income_source", "delete_income_source", (
               Field("name", "Name", "text", True),
               Field("expected_amount", "Expected amount", "money", True, say="expected"),
               Field("next_date", "Next date", "date", True, say="next"),
               Field("recurrence", "Repeats", "recurrence", default="biweekly", say="repeats"),
               Field("category", "Category", "choice", options=_INCOME, default="Salary"),
               Field("notes", "Notes", "textarea"),
           )),
    Record("income", "income", "entry_id", "get_income", "add_income", "update_income", "delete_income", (
        Field("amount", "Amount", "money", True),
        Field("date", "Date", "date", True),
        Field("category", "Category", "choice", options=_INCOME, default="Other"),
        Field("description", "What it was", "text", say="for"),
        Field("notes", "Notes", "textarea"),
    ), ("description", "category")),
    Record("expense", "expense", "entry_id", "get_expense", "add_expense", "update_expense", "delete_expense", (
        Field("amount", "Amount", "money", True),
        Field("date", "Date", "date", True),
        Field("category", "Category", "choice", options=_EXPENSE, default="Other"),
        Field("description", "What it was", "text", say="for"),
        Field("payee", "Paid to", "text", say="paid to"),
        Field("notes", "Notes", "textarea"),
    ), ("description", "payee", "category")),
    Record("debt", "debt", "debt_id", "get_debt", "add_debt", "update_debt", "delete_debt", (
        Field("name", "Name", "text", True),
        Field("balance", "Balance", "money", True),
        Field("interest_rate", "APR (%)", "rate", True, say="APR"),
        Field("minimum_payment", "Minimum payment", "money", default=0.0, say="minimum"),
        Field("debt_type", "Type", "choice", options=_DEBT, default="Credit Card"),
        Field("promo_apr", "Promo APR (%)", "rate", say="promo APR"),
        Field("promo_expires_date", "Promo ends", "date", say="promo ends"),
        Field("notes", "Notes", "textarea"),
    )),
    Record("savings_goal", "savings goal", "goal_id", "get_savings_goal", "add_savings_goal", "update_savings_goal",
           "delete_savings_goal", delete_note="Only the count goes: what you saved stays where you put it.", fields=(
               Field("name", "What it's for", "text", True, say="for"),
               Field("target_amount", "Target", "money", True, say="target"),
               Field("target_date", "By", "date", say="by"),
               Field("saved", "Saved so far", "money", default=0.0, say="saved", quiet_default=True),
               Field("notes", "Notes", "textarea"),
           )),
)}

# ------------------------------------------------------------------ debts and budgets


_PAYMENT = Field("amount", "Payment", "money", True)
_PUT_IN = Field("amount", "Put in", "money", True)
_TARGET = Field("monthly_amount", "Monthly budget", "money", True)
_CATEGORY = Field("category", "Category", "choice", True, _EXPENSE)


def _describe_debt_pay(context, params) -> str:
    """The sentence the approval card shows for `debt.pay` (Propose); raises ActionError when it can't be done. It names the amount (the minimum payment when none is given) and what will be
    left.
    """
    from core.region import money

    debt = get(context, RECORDS["debt"], params)
    amount = parse(_PAYMENT, params.get("amount", debt.minimum_payment or None))
    return f"Record a {money(amount)} payment on {debt.name} ({money(max(0.0, debt.balance - amount))} left)"


def _debt_pay(context, params) -> str:
    """Does `debt.pay` once approved, and says what happened. The budget store records the payment and lowers the balance."""
    from core.region import money

    debt = get(context, RECORDS["debt"], params)
    amount = parse(_PAYMENT, params.get("amount", debt.minimum_payment or None))
    _need(context, "budget").record_debt_payment(debt.debt_id, amount)
    return f"Paid {money(amount)} on {debt.name}. {money(debt.balance)} left."


def _describe_put_in(context, params) -> str:
    """The approval sentence for `savings_goal.put_in`: "Count $300 put into House fund ($3,300 of $27,000)"."""
    from core.region import money

    goal = get(context, RECORDS["savings_goal"], params)
    amount = parse(_PUT_IN, params.get("amount"))
    if not amount:
        raise ActionError("How much did you put in?")
    return f"Count {money(amount)} put into {goal.name} ({money(goal.saved + amount)} of {money(goal.target_amount)})"


def _put_in(context, params) -> str:
    """Does `savings_goal.put_in`: the count goes up (no money moves), and says where it stands."""
    from core.region import money

    goal = get(context, RECORDS["savings_goal"], params)
    amount = parse(_PUT_IN, params.get("amount"))
    if not amount:
        raise ActionError("How much did you put in?")
    goal = _need(context, "budget").add_to_savings_goal(goal.goal_id, amount)
    left = goal.target_amount - goal.saved
    return (f"{goal.name}: {money(goal.saved)} of {money(goal.target_amount)}"
            + (f", {money(left)} to go." if left > 0 else ". You've reached it."))


def _describe_target(context, params) -> str:
    """The sentence the approval card shows for `budget_target.set` (Propose); raises ActionError when it can't be done."""
    from core.region import money

    category = parse(_CATEGORY, params.get("category"))
    return f"Set a monthly {category} budget of {money(parse(_TARGET, params.get('monthly_amount')))}"


def _set_target(context, params) -> str:
    """Does `budget_target.set` once approved, and says what happened."""
    category = parse(_CATEGORY, params.get("category"))
    _need(context, "budget").set_budget_target(category, parse(_TARGET, params.get("monthly_amount")))
    return f"{category} has a monthly budget now."


def _describe_target_delete(context, params) -> str:
    """The sentence the approval card shows for `budget_target.delete` (Propose); raises ActionError when it can't be done. A category with no budget is refused."""
    category = parse(_CATEGORY, params.get("category"))
    if _need(context, "budget").get_budget_target(category) is None:
        raise ActionError(f"There's no {category} budget.")
    return f"Remove the monthly {category} budget"


def _delete_target(context, params) -> str:
    """Does `budget_target.delete` once approved, and says what happened."""
    category = parse(_CATEGORY, params.get("category"))
    _need(context, "budget").delete_budget_target(category)
    return f"The {category} budget is removed."


def _business_choice(context, params):
    """The expense and the business `expense.business` names: (expense, entity id or PERSONAL, its name in words).
    ActionError when either isn't there or no business is set up."""
    from core.business_tagging import PERSONAL

    budget = _need(context, "budget")
    expense = get(context, RECORDS["expense"], params)
    names = {e.entity_id: e.name for e in budget.all_business_entities()}
    if not names:
        raise ActionError("You haven't set up a business yet.")
    choice = str(params.get("entity_id") or "").strip() or PERSONAL
    if choice != PERSONAL and choice not in names:
        raise ActionError("That business isn't one of yours.")
    return expense, choice, "personal" if choice == PERSONAL else names[choice]


def _describe_business(context, params) -> str:
    """The approval sentence for `expense.business`: "Put the Shell charge ($42.10, 2026-11-03) under Lawn Care"."""
    from core.region import money

    expense, choice, where = _business_choice(context, params)
    what = f"the {expense.payee or expense.description or expense.category} charge ({money(expense.amount)}, {expense.date})"
    return f"Mark {what} as personal" if where == "personal" else f"Put {what} under {where}"


def _set_business(context, params) -> str:
    """Does `expense.business`: the person's choice, which MIA also learns for that store (business_tagging.apply_choice)."""
    from core.business_tagging import apply_choice

    expense, choice, where = _business_choice(context, params)
    apply_choice(context, expense.entry_id, choice)
    return f"{expense.payee or expense.description or 'That charge'}: {where}. I'll remember that store."


# ------------------------------------------------------------------ the kinds


def _kinds() -> list[ActionType]:
    """Every money action kind: the record kinds for each record (bills, debts, savings goals...), paying a debt,
    counting money put into a savings goal (only the count: no money moves), setting or
    removing a monthly budget, and sorting a charge to a business.
    """
    kinds = []
    for record in RECORDS.values():
        kinds += record_kinds(record)
    kinds += [
        ActionType("debt.pay", "Record payment", {"debt_id": "the debt", "amount": "what was paid"},
                   _describe_debt_pay, _debt_pay),
        ActionType("savings_goal.put_in", "Put money in", {"goal_id": "the goal", "amount": "what you put in"},
                   _describe_put_in, _put_in),
        ActionType("budget_target.set", "Set budget", {"category": "the category", "monthly_amount": "per month"},
                   _describe_target, _set_target),
        ActionType("budget_target.delete", "Remove", {"category": "the category"},
                   _describe_target_delete, _delete_target),
        ActionType("expense.business", "Sort it", {"entry_id": "the expense", "entity_id": "the business, or personal"},
                   _describe_business, _set_business),
    ]
    return kinds


MONEY_ACTIONS: dict[str, ActionType] = {k.kind: k for k in _kinds()}
ACTION_TYPES.update(MONEY_ACTIONS)


def form_spec() -> dict:
    """What the web's forms ask for, from the same table (JSON-ready), plus a debt payment, money put into a
    savings goal, and a monthly budget."""
    forms = {key: record_form(r) for key, r in RECORDS.items()}
    forms["debt_payment"] = {"noun": "payment", "id_param": "debt_id", "fields": [field_dict(_PAYMENT)]}
    forms["savings_put_in"] = {"noun": "money in", "id_param": "goal_id", "fields": [field_dict(_PUT_IN)]}
    forms["budget_target"] = {"noun": "budget", "id_param": None, "fields": [field_dict(_CATEGORY), field_dict(_TARGET)]}
    return forms
