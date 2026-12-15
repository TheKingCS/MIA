"""The sixty-third mixed day sweep: flower and houseplant troubles said as they are.

What it is: the tests for a sixty-third mixed sweep (2026-12-15), in which all 30 flower and houseplant troubles said as
statements ("the roses have black spots", "the pothos is turning yellow", "the christmas cactus won't bloom") went to
the model, five of them with an answer crop_growing already had (a Christmas cactus and an orchid that won't bloom, a
mushy snake plant, a soft cactus and a stretching succulent).
What it does: checks that each trouble has a route and its answer (new SPRING_GARDEN rows in core/crop_growing.py for
black spot and roses not blooming, a wilting hydrangea and brown hydrangea flowers, tulips that didn't come up,
daffodils without flowers, ants on peonies, a lilac, drooping sunflowers, leggy petunias, a hanging basket drying out,
yellow geraniums, powdery mildew on zinnias, rotting dahlias, crowded irises, browning houseplant leaves, a yellow
pothos, a fiddle leaf fig dropping leaves, a drooping peace lily, curling monstera leaves,
brown spider plant tips, bugs on houseplants, a brown aloe, a jade losing leaves and mold on potting soil); that
ants on peonies are called harmless; and that nearby everyday sentences aren't routed.
How: `_own_tool_for` picks the tool and `crop_growing.grow_rule` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its grow_rule answer, from the probe after the fix
ROUTED = {
    'the roses have black spots': 'Black spots on roses are black',
    "the roses aren't blooming": 'Roses not blooming: too little',
    'the hydrangea is wilting': 'A hydrangea wilting: on a hot ',
    'the hydrangea flowers are brown': 'Hydrangea flowers turning brow',
    "the tulips didn't come up": "Tulips that didn't come up: sq",
    'the daffodils have no flowers': 'Daffodils with leaves but no f',
    'the peonies have ants on them': 'Ants on peonies are normal and',
    "the lilac won't bloom": "A lilac that won't bloom: prun",
    'the sunflowers are drooping': 'Sunflowers drooping: heavy hea',
    'the petunias are leggy': 'Leggy petunias in midsummer: c',
    'the hanging basket is drying out': 'A hanging basket drying out: i',
    'the geraniums are turning yellow': 'Geraniums with yellow leaves: ',
    'the zinnias have powdery mildew': 'Powdery mildew on zinnias (a w',
    'the dahlias are rotting': 'Dahlias rotting: in the ground',
    'the irises are crowded': 'Crowded irises: divide them ev',
    'the houseplant leaves are turning brown': 'Houseplant leaves turning brow',
    'the snake plant is mushy': 'Saving an overwatered plant: s',
    'the pothos is turning yellow': 'A pothos turning yellow: overw',
    'the fiddle leaf fig is dropping leaves': 'A fiddle leaf fig dropping lea',
    'the succulent is stretching': 'A leggy succulent is reaching ',
    'the cactus is turning soft': 'Saving an overwatered plant: s',
    "the orchid won't rebloom": 'Getting an orchid to rebloom: ',
    'the peace lily is drooping': 'A drooping peace lily is almos',
    'the monstera leaves are curling': 'Monstera leaves curling: usual',
    'the spider plant tips are brown': 'Brown tips on a spider plant: ',
    'there are bugs on my houseplants': 'Bugs on houseplants, by what y',
    'the aloe is turning brown': 'An aloe turning brown: reddish',
    'the jade plant is losing leaves': 'A jade plant losing leaves: ov',
    "the christmas cactus won't bloom": 'Getting a Christmas cactus to ',
    'the potted plant has mold on the soil': "Mold on a potted plant's soil ",
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the roses are red',
    'the hydrangea is blue',
    'the tulips are up',
    'the peonies are blooming',
    'the sunflowers are tall',
    'the hanging basket is pretty',
    'the geraniums are on the porch',
    'the houseplants are watered',
    'the pothos is growing',
    'the succulent is cute',
    'the orchid is blooming',
    'the peace lily is white',
    'the aloe is in the kitchen',
    'the christmas cactus is blooming',
    'the potted plant is by the window',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_flower_or_houseplant_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("grow_rule", True)
    assert crop_growing.grow_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_flower_or_houseplant_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("grow_rule", True)


def test_ants_on_peonies_are_called_harmless():
    assert "harmless" in crop_growing.grow_rule(None, "the peonies have ants on them")


def test_no_sixty_third_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in crop_growing.grow_rule(None, said)
