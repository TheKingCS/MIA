"""
tests/test_mixed_day_sweep_five_hundred_and_eighty.py — mixed day sweep 580, questions about children in general.

What it is: the fix from putting a day of parenting questions through whole turns (MIA is for the owner alone, never
for children, DEC-0119: these stay the model's, with no new rows). What it does: checks that "what chores can a 5 year
old do?" (what someone else can do, asked in general) never runs core/assistant_actions' direct lookup for his own
household routines, while "what chores can I skip today?" still does. How: direct_lookup on tests/live_model_check's throwaway household.
"""



def _lookup(said: str):
    """The direct lookup these words run on a throwaway household with one chore routine, by name, or None."""
    from tests import live_model_check

    context = live_model_check._build_context()
    context.recurring_missions.add_template(  # one household routine, not the whole fixture set (that left "Eggs"
        name="Laundry", objective_description_template="Laundry ({target:g}x)", base_target=2,  # behind for
        target_increment_per_week=0, daily_reward_xp=10, weekly_bonus_reward_xp=25,  # a later grocery test)
        start_date="2026-09-01", recurrence="weekly", category="Household",
    )
    found = context.assistant_actions.direct_lookup(said, context)
    return found.name if found else None


def test_what_a_child_can_do_is_never_his_own_chore_count():
    for said in ("what chores can a 5 year old do?", "what chores can my kid do?"):
        assert _lookup(said) != "list_household_routines", said


def test_his_own_chores_still_run_the_lookup():
    assert _lookup("what chores can I skip today?") == "list_household_routines"
