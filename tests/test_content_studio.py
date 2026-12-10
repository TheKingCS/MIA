"""The content studio (core/content_studio.py): silence found and cut, vertical and wide versions made with ffmpeg (a
tiny generated clip; skipped without ffmpeg), captions degrading clearly without faster-whisper, and each platform's
words drawn only from his record (Reddit's a title line and a plain body, no hashtags, no selling line)."""

import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

from core import content_studio as cs

RECORD = {"name": "End-Grain Cutting Board", "wood": "black walnut", "size": "12 x 18 in",
          "story": "Glued up from offcuts of a dining table build.", "category": "cutting boards", "price": 85}


def test_silencedetect_output_is_read_into_spans():
    text = ("[silencedetect @ 0x1] silence_start: 0\n[silencedetect @ 0x1] silence_end: 1.02 | silence_duration: 1\n"
            "[silencedetect @ 0x1] silence_start: 2.5\n[silencedetect @ 0x1] silence_end: 4.6 | x\n"
            "[silencedetect @ 0x1] silence_start: 5.4\n")
    assert cs.parse_silences(text) == [(0.0, 1.02), (2.5, 4.6), (5.4, None)]


def test_leading_trailing_and_long_gaps_are_cut_with_padding():
    spans = cs.keep_spans(6.0, [(0.0, 1.0), (2.5, 4.6), (5.4, None)])
    assert spans == [(0.85, 2.65), (4.45, 5.55)]
    assert cs.keep_spans(6.0, [(2.0, 2.8)]) == [(0.0, 6.0)]  # a short pause stays
    assert cs.keep_spans(3.0, [(0.0, None)]) == [(0.0, 3.0)]  # all quiet: nothing to tell, kept whole


def test_post_words_come_only_from_his_record():
    texts = cs.post_texts({"name": "Oak Shelf"})
    for platform, words in texts.items():
        assert "Oak Shelf" in words
        assert "Made from" not in words and "Size" not in words  # nothing he didn't record
    assert "$" not in texts["facebook"] and "walnut" not in texts["instagram"].lower()
    full = cs.post_texts(RECORD)
    assert "Made from black walnut." in full["facebook"] and "Size: 12 x 18 in." in full["instagram"]
    assert "#cuttingboard" in full["instagram"] and "#blackwalnut" in full["instagram"]
    with pytest.raises(ValueError):
        cs.post_text({"wood": "oak"}, "facebook")


def test_each_platform_gets_its_own_shape_and_tag_count():
    texts = cs.post_texts(RECORD)
    assert texts["facebook"].count("#") <= cs.TAG_COUNT["facebook"]
    assert texts["tiktok"].count("#") <= cs.TAG_COUNT["tiktok"]
    assert texts["marketplace"].count("#") == 0
    title = texts["etsy"].split("\n")[0]
    assert title == "End-Grain Cutting Board | black walnut | 12 x 18 in" and len(title) <= cs.ETSY_TITLE
    tags = texts["etsy"].rsplit("Tags: ", 1)[1].split(", ")
    assert 0 < len(tags) <= cs.ETSY_TAGS and all(len(t) <= cs.ETSY_TAG_LEN for t in tags)


def test_reddit_words_are_a_title_line_and_a_plain_body():
    text = cs.post_text({**RECORD, "link": "https://shop.test/board"}, "reddit")
    title, body = text.split("\n\n", 1)
    assert title == "End-Grain Cutting Board" and len(title) <= cs.REDDIT_TITLE
    assert "#" not in text and cs.TAG_COUNT["reddit"] == 0
    assert "Glued up from offcuts" in body and "Made from black walnut." in body and "Made by hand in my shop." in body
    assert "Message me" not in text and "85" not in text  # no selling line, no price
    assert text.endswith("https://shop.test/board")  # the link only at the end
    long_title = cs.post_text({"name": "Board " * 100}, "reddit").split("\n\n", 1)[0]
    assert len(long_title) <= cs.REDDIT_TITLE


def test_reddit_takes_the_square_photo_and_the_wide_video():
    photo = {"files": {"square": "a/square.jpg", "portrait": "a/portrait_4x5.jpg"}}
    video = {"files": {"vertical": "b/vertical.mp4", "wide": "b/wide.mp4"}}
    assert cs.media_for([photo], ["reddit"])["reddit"] == ["a/square.jpg"]
    assert cs.media_for([video], ["reddit"])["reddit"] == ["b/wide.mp4"]


def test_made_files_are_sent_to_the_platforms_that_take_them():
    photo = {"files": {"square": "a/square.jpg", "portrait": "a/portrait_4x5.jpg"}}
    video = {"files": {"vertical": "b/vertical.mp4", "wide": "b/wide.mp4"}}
    got = cs.media_for([photo, video], cs.PLATFORMS)
    assert got["instagram"] == ["b/vertical.mp4"] and got["tiktok"] == ["b/vertical.mp4"]
    assert got["marketplace"] == ["a/square.jpg"] and "b/wide.mp4" in got["etsy"]
    only_photos = cs.media_for([photo], ["instagram", "facebook"])
    assert only_photos == {"instagram": ["a/portrait_4x5.jpg"], "facebook": ["a/square.jpg"]}


def test_length_caps_follow_the_platforms_asked():
    assert cs.caps_for(["instagram", "tiktok"])["vertical"] == 90
    assert cs.caps_for(["tiktok"])["vertical"] == 600
    assert cs.caps_for(["etsy"])["wide"] == 15 and cs.caps_for(["facebook"])["wide"] == cs.WIDE_MAX


def test_the_frame_filter_crops_the_centre_and_adds_captions():
    chain = cs.frame_filter((1080, 1920), "captions.srt")
    assert chain.startswith("crop=") and "scale=1080:1920" in chain and "subtitles=captions.srt" in chain


def test_photos_are_prepared_through_the_photo_studio(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "rembg", None)
    photo = tmp_path / "board.jpg"
    Image.new("RGB", (300, 200), (200, 180, 160)).save(photo)
    made = cs.prepare([str(photo)], tmp_path / "data", RECORD, ["instagram", "etsy"])
    assert made["media"]["instagram"][0].endswith("portrait_4x5.jpg")
    assert made["media"]["etsy"][0].endswith("square.jpg")
    assert "End-Grain Cutting Board" in made["texts"]["etsy"]
    assert any("rembg" in m for m in made["missing"])


def make_clip(path: Path) -> Path:
    """A 6-second test clip: colour bars, a tone at 1-2.5 s and 4.6-5.4 s, silence elsewhere."""
    tone = "if(between(t,1,2.5)+between(t,4.6,5.4),0.5*sin(2*PI*440*t),0)"
    subprocess.run([cs.ffmpeg_path(), "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                    "testsrc=size=320x240:rate=15", "-f", "lavfi", "-i", f"aevalsrc='{tone}':s=44100", "-t", "6",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)], check=True)
    return path


@pytest.mark.skipif(cs.ffmpeg_path() is None, reason="ffmpeg isn't on this PC")
def test_a_clip_is_trimmed_and_made_vertical_and_wide(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "faster_whisper", None)
    clip = make_clip(tmp_path / "shop clip.mp4")
    done = cs.make_video(clip, tmp_path / "data", {"platforms": ["instagram", "tiktok", "facebook"]})
    files = done["files"]
    vertical, wide = cs.probe(Path(files["vertical"])), cs.probe(Path(files["wide"]))
    assert (vertical["width"], vertical["height"]) == cs.VERTICAL and (wide["width"], wide["height"]) == cs.WIDE
    assert 2.0 < vertical["duration"] < 5.5  # the leading, middle and trailing quiet cut
    assert Image.open(files["cover"]).size == (320, 240)  # a frame of the clip as it was shot
    assert files["captions"] == "" and cs.WHISPER_MISSING in done["missing"]
    assert done["log"][0]["step"] == "trim" and len(done["log"][0]["amount"]["spans"]) == 2


@pytest.mark.skipif(cs.ffmpeg_path() is None, reason="ffmpeg isn't on this PC")
def test_a_logo_is_overlaid_on_the_videos(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "faster_whisper", None)
    logo = tmp_path / "logo.png"
    Image.new("RGBA", (80, 40), (255, 0, 0, 255)).save(logo)
    done = cs.make_video(make_clip(tmp_path / "c.mp4"), tmp_path / "data", {"logo": str(logo), "trim": False})
    assert "logo" in done["log"][1]["what"] and Path(done["files"]["wide"]).is_file()


def test_without_ffmpeg_videos_are_refused_plainly(tmp_path, monkeypatch):
    clip = tmp_path / "x.mp4"
    clip.write_bytes(b"0")
    monkeypatch.setattr(cs, "ffmpeg_path", lambda: None)
    with pytest.raises(ValueError, match="ffmpeg"):
        cs.make_video(clip, tmp_path / "data")
