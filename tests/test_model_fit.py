"""
tests.test_model_fit
======================

Her model fitted to the graphics card on whatever PC the portable drive starts (DEC-0308, core/model_fit.py): the
cards read from Linux's own listing (an AMD card's memory; Intel and an NVIDIA card without its driver not usable),
the step down from his choice to what fits, never up past it, a model outside the steps left alone, and only on the
portable drive (or when asked), his setting never changed.
"""

from __future__ import annotations

from core import key_unlock, model_fit


class Config(dict):
    """Settings as dotted keys."""

    def get(self, key, default=None):
        """One setting."""
        return super().get(key, default)


def _card(drm, name, vendor, driver, vram=None):
    """A card in a stand-in /sys/class/drm."""
    device = drm / name / "device"
    (drm / "drivers" / driver).mkdir(parents=True, exist_ok=True)
    device.mkdir(parents=True)
    (device / "vendor").write_text(vendor + "\n")
    (device / "driver").symlink_to(drm / "drivers" / driver)
    if vram is not None:
        (device / "mem_info_vram_total").write_text(str(vram) + "\n")


def test_cards_are_read_from_linux_with_only_an_amd_card_on_amdgpu_usable(tmp_path):
    _card(tmp_path, "card0", "0x8086", "i915")
    _card(tmp_path, "card1", "0x1002", "amdgpu", 24 * 1024 ** 3)
    _card(tmp_path, "card2", "0x10de", "nouveau")
    (tmp_path / "card1-DP-1").mkdir()  # an output, not a card
    cards = model_fit.read_cards(tmp_path)
    assert [(c["maker"], c["usable"]) for c in cards] == [("Intel", False), ("AMD", True), ("NVIDIA", False)]
    assert model_fit.best_memory(cards) == 24.0
    assert model_fit.read_cards(tmp_path / "none") == []


def test_the_model_steps_down_to_what_fits_and_never_up_past_his_choice():
    assert model_fit.fit("qwen2.5:14b", 32768, 24.0) == ("qwen2.5:14b", 32768)
    assert model_fit.fit("qwen2.5:14b", 32768, 16.0) == ("qwen2.5:14b", 16384)
    assert model_fit.fit("qwen2.5:14b", 32768, 8.0) == ("qwen2.5:7b", 16384)
    assert model_fit.fit("qwen2.5:14b", 32768, 0.0) == ("qwen2.5:3b", 8192)
    assert model_fit.fit("qwen2.5:7b", 16384, 24.0) == ("qwen2.5:7b", 16384)  # a bigger card: still his choice
    assert model_fit.fit("llama3.2", 16384, 0.0) == ("llama3.2", 16384)  # not one of the steps: left alone


def test_only_the_portable_drive_fits_it_and_his_setting_is_never_changed(monkeypatch):
    config = Config({"llm.model": "qwen2.5:14b", "llm.num_ctx": 32768})
    small = [{"maker": "AMD", "vram_gb": 8.0, "driver": "amdgpu", "usable": True}]
    monkeypatch.setenv(key_unlock.ENV_PORTABLE, "0")
    assert model_fit.fitted(config, small) == ("qwen2.5:14b", 32768)
    monkeypatch.setenv(key_unlock.ENV_PORTABLE, "1")
    assert model_fit.fitted(config, small) == ("qwen2.5:7b", 16384)
    assert config["llm.model"] == "qwen2.5:14b"
    config["llm.fit_to_card"] = False
    assert model_fit.fitted(config, small) == ("qwen2.5:14b", 32768)
