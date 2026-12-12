"""A content sweep (2026-12-12): forty questions a maker asks about posting, reels, video, newsletters and photos through whole turns; all forty had gone to the model.

What it does: checks each now reaches its own answer in core/money_rules.py (`CONTENT`, after `GROWTH`; growing an
Instagram and the newsletter stay `MARKET`'s rows), that asking her to make a reel or draft a post is still no
how-to question, that an engagement ring is no engagement row, and that the music answer says popular songs are
copyrighted.
How: `_own_tool_for` for the route, `money_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import money_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

CONTENT = {
    'how often should I post on Instagram?': 'How often to post: what you can',
    'what should I post on Instagram as a maker?': 'What to post as a maker: the ma',
    'how do I grow my Instagram?': 'Marketing on Instagram: post 3 ',
    'what hashtags should I use?': 'Hashtags: a few that fit, 3 to ',
    'how many hashtags should I use?': 'Hashtags: a few that fit, 3 to ',
    'how do I make a reel?': 'A reel: vertical, 7 to 30 secon',
    'how long should a reel be?': 'A reel: vertical, 7 to 30 secon',
    'what is the best time to post?': 'The best time to post: when you',
    'how do I write a good caption?': 'A good caption: the first line ',
    'how do I film my work?': 'Filming your work: a phone on a',
    'what camera do I need for videos?': 'A camera for videos: the phone ',
    'how do I light my workshop for filming?': 'Filming your work: a phone on a',
    'how do I make a time lapse?': "A time-lapse: the phone's time-",
    'should I start a YouTube channel?': 'YouTube for a maker: worth it i',
    'how do I make a YouTube video about woodworking?': 'YouTube for a maker: worth it i',
    'how do I get more views on YouTube?': 'YouTube for a maker: worth it i',
    'how do I make a TikTok?': 'TikTok for a maker: it reaches ',
    'should I be on TikTok?': 'TikTok for a maker: it reaches ',
    'how do I use Pinterest for my business?': "Pinterest for a maker: it's a s",
    'should I use Facebook for my business?': 'Facebook for a maker business: ',
    'how do I start an email newsletter?': 'An email list and newsletter: a',
    'what should I write in my newsletter?': 'An email list and newsletter: a',
    'how often should I send a newsletter?': 'An email list and newsletter: a',
    'how do I get people to sign up for my email list?': 'An email list and newsletter: a',
    'how do I start a blog?': 'A blog for a maker: posts that ',
    'what should I blog about?': 'A blog for a maker: posts that ',
    'how do I plan content?': 'Planning content: a simple cale',
    'what is a content calendar?': 'Planning content: a simple cale',
    'how do I batch content?': 'Batching content: film and phot',
    'how do I take good photos with my phone?': 'Good photos with a phone: dayli',
    'how do I edit photos on my phone?': 'Editing photos on a phone: the ',
    'what app should I use to edit videos?': 'Editing videos: CapCut (free, p',
    'how do I add music to a video?': "Music in videos: you can't use ",
    'can I use any music in my videos?': "Music in videos: you can't use ",
    'how do I show my process online?': 'Showing your process: short cli',
    'how do I deal with negative comments?': 'Negative comments: a fair criti',
    'how do I get engagement on my posts?': 'Engagement: ask a question in t',
    'should I pay for Instagram ads?': 'Instagram ads: wait until you h',
    'how do I work with influencers?': 'Working with influencers: small',
    'how do I go live on Instagram?': "Going live: from the app's came",
}


@pytest.mark.parametrize("question", sorted(CONTENT))
def test_each_content_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("money_rule", True)
    assert money_rules.money_rule(None, question).startswith(CONTENT[question])


@pytest.mark.parametrize("said", ["make a reel", "make a reel from these clips", "draft a post about the walnut board"])
def test_asking_her_to_make_one_is_no_how_to_question(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("money_rule", True)


def test_an_engagement_ring_is_no_engagement_row():
    assert not (money_rules.money_rule(None, "how do I pick an engagement ring?") or "").startswith("Engagement:")


def test_the_music_answer_says_popular_songs_are_copyrighted():
    assert "copyrighted" in money_rules.money_rule(None, "can I use any music in my videos?")
