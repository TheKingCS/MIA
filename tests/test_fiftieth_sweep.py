"""
tests.test_fiftieth_sweep
===========================

A money sweep (2026-12-02): plain arithmetic said in words, a markup from two prices, interest on a sum, how long a
balance takes to pay off and what saving a month comes to, each worked out in code (core/money_math) where the local
model had been trusted with the arithmetic; and lookalikes ("what is 2x4 lumber", "my net worth", "my credit card")
left to what answered them before.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, lesson_answer, money_math


def test_arithmetic_said_in_words():
    """Percent of, times, divided by, plus and minus, percent off and on, what percent; never eval, never a bare
    number or a sentence."""
    for words, answer in (("what is 15% of 2400?", "That's 360."), ("what's 2400 times 0.15?", "That's 360."),
                          ("calculate 128 divided by 50", "That's 2.56."), ("what is 15 percent off 80?", "That's 68."),
                          ("what's 1,200 plus 350 minus 75?", "That's 1,475."), ("what is 80 plus 15%?", "That's 92."),
                          ("what is (12 + 8) * 3?", "That's 60."), ("what is 5 x 4?", "That's 20."),
                          ("what percent is 30 of 120?", "30 is 25% of 120."),
                          ("30 is what percent of 120?", "30 is 25% of 120.")):
        assert money_math.arithmetic(None, words) == answer, words
    for words in ("what is my net worth?", "what is 2024", "what is 2x4 lumber cost?", "what is __import__('os')"):
        assert money_math.arithmetic(None, words) is None, words
    assert "divides by zero" in money_math.arithmetic(None, "what is 10 / 0")


def test_markup_interest_payoff_and_savings():
    """Each sum, in his currency."""
    assert "a 50% markup on the cost and a 33% margin on the price" in money_math.markup(
        None, "what's the markup if I buy at 10 and sell at 15?")
    assert "compounded yearly $1,576.25" in money_math.interest(None, "what's the interest on 10000 at 5% for 3 years?")
    assert money_math.payoff(None, "how long to pay off a 5000 dollar loan at 200 a month?").startswith(
        "$5,000 at $200 a month: about 25 months")
    assert "about 32 months (2.7 years) at 18%: $1,313.96 of interest" in money_math.payoff(
        None, "how long to pay off 5000 at 200 a month at 18%?")
    assert "doesn't cover the interest" in money_math.payoff(None, "how long to pay off 5000 at 50 a month at 18%?")
    assert money_math.savings_growth(None, "if I save 500 a month how much will I have in 5 years?").startswith(
        "$500 a month for 5 years is $30,000 put away; at 4%")


def test_the_harder_phrasings_of_each_sum():
    """A spaced percent, a mixed number, powers (bounded), money growing, a weekly saving, words between a verb and
    its price, a count sold, and a loss said as one."""
    for words, answer in (("what is 10 % of 50", "That's 5."), ("what is 4 1/2 times 2", "That's 9."),
                          ("what is 3 squared", "That's 9."), ("what is 2 to the power of 3", "That's 8.")):
        assert money_math.arithmetic(None, words) == answer, words
    assert money_math.arithmetic(None, "what is 10 to the power of 400") is None
    assert "compounded yearly $4,835.76" in money_math.interest(None, "how much will 5000 grow to at 7% in 10 years")
    assert money_math.savings_growth(None, "if I save 200 a week how much will I have in a year").startswith(
        "$200 a week (about $866.67 a month) for 1 year is $10,400 put away")
    assert money_math.markup(None, "what's my profit if I buy eggs at 3 a dozen and sell them for 6").startswith(
        "Bought at $3, sold at $6: $3 profit each")
    assert "$5 profit each ($25 on 5)" in money_math.markup(
        None, "how much would I make if I buy at 10 and sell 5 of them at 15")
    assert "a loss of $2 each" in money_math.markup(None, "what's the markup if I buy at 10 and sell at 8")


def test_the_money_questions_route_and_their_lookalikes_do_not():
    """Each reaches its own tool; a markup with both prices is no longer the pricing lesson."""
    for words, name in (("what is 15% of 2400?", "arithmetic"), ("calculate 128 divided by 50", "arithmetic"),
                        ("what's the markup if I buy at 10 and sell at 15?", "markup"),
                        ("what's the interest on 10000 at 5% for 3 years?", "interest"),
                        ("how long to pay off a 5000 dollar loan at 200 a month?", "loan_payoff"),
                        ("if I save 500 a month how much will I have in 5 years?", "savings_growth")):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) == (name, True), words
    for words in ("what is 2x4 lumber cost?", "how long to pay off my credit card?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) is None, words
    assert lesson_answer.find("what's the markup if I buy at 10 and sell at 15?") is None
    assert lesson_answer.find("how much markup should I put on my eggs?") == ("business", "biz_price")
