"""
core.model_fit
================

Her model fitted to the graphics card she finds (DEC-0308, docs/mia_os/MIA_OS_PORTABLE_DRIVE_PLAN.md §2): on MIA OS's
portable drive she starts on whatever PC the drive is plugged into, and the model he chose (qwen2.5:14b with a 32k
context, sized for his 7900 XTX) may not fit another PC's card. So at her start she looks at the card and, when it's
smaller, runs a smaller step of the same family for that start only. His choice in the settings is never changed:
back on his own PC she runs it again.

- `read_cards()`: the graphics cards Linux shows (/sys/class/drm/card*/device): the maker, the memory (AMD's
  `mem_info_vram_total`), the driver, and whether her model server can run on it (AMD with amdgpu; Intel and an
  NVIDIA card without NVIDIA's own driver, which Fedora doesn't ship, run her on the processor instead).
- `fit(chosen, num_ctx, vram_gb)`: pure. The step of `STEPS` she runs: the first at or below his choice whose memory
  need fits the card; with no usable card, the smallest (the processor runs it). A model not in `STEPS` is left as
  it is (nothing to step down to that's known to be the same kind of model).
- `fitted(config)`: what `core/llm_manager.make_backend` runs with: his choice everywhere except on the portable drive
  (`core.key_unlock.portable`), or where `llm.fit_to_card` is set true.

The memory needs are measured from qwen2.5 at Ollama's default 4-bit weights plus the context's cache, with room
left for the desktop; they're estimates, and the first run on a real other PC is their check.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

DRM = Path("/sys/class/drm")
AMD, INTEL, NVIDIA = "0x1002", "0x8086", "0x10de"
MAKERS = {AMD: "AMD", INTEL: "Intel", NVIDIA: "NVIDIA"}
# (model, context, graphics memory it needs in GB), biggest first: what she steps down through.
STEPS = (
    ("qwen2.5:14b", 32768, 20.0),
    ("qwen2.5:14b", 16384, 14.0),
    ("qwen2.5:7b", 32768, 10.0),
    ("qwen2.5:7b", 16384, 7.0),
    ("qwen2.5:3b", 8192, 0.0),  # the processor runs this one when no card can
)
_told: dict = {}  # the last fit logged, so a start says it once


def _read(path: Path) -> str:
    """One sysfs value, or "" when it isn't there."""
    try:
        return path.read_text(encoding="ascii", errors="replace").strip()
    except OSError:
        return ""


def read_cards(drm: Path = DRM) -> list[dict]:
    """The graphics cards Linux shows: {maker, vram_gb, driver, usable}, one per card (not per output)."""
    cards = []
    try:
        names = sorted(p for p in drm.iterdir() if p.name.startswith("card") and "-" not in p.name)
    except OSError:
        return []
    for card in names:
        device = card / "device"
        vendor = _read(device / "vendor").lower()
        try:
            driver = (device / "driver").resolve().name
        except OSError:
            driver = ""
        total = _read(device / "mem_info_vram_total")
        vram_gb = round(int(total) / 1024 ** 3, 1) if total.isdigit() else 0.0
        cards.append({"maker": MAKERS.get(vendor, vendor or "unknown"), "vram_gb": vram_gb, "driver": driver,
                      "usable": vendor == AMD and driver == "amdgpu" and vram_gb >= 2})
    return cards


def best_memory(cards: list[dict]) -> float:
    """Pure logic. The most graphics memory on a card her model server can use; 0 when none can."""
    return max((c["vram_gb"] for c in cards if c.get("usable")), default=0.0)


def fit(chosen: str, num_ctx: int, vram_gb: float) -> tuple[str, int]:
    """Pure logic. The model and context she runs with on a card with `vram_gb` usable (0: none): the first step at
    or below his choice that fits. His choice unchanged when it isn't one of `STEPS` or it already fits."""
    mine = [i for i, (model, ctx, _) in enumerate(STEPS) if model == chosen and (not num_ctx or ctx <= num_ctx)]
    if not mine:
        return chosen, num_ctx
    for model, ctx, need in STEPS[mine[0]:]:
        if need <= vram_gb:
            return model, ctx
    model, ctx, _ = STEPS[-1]
    return model, ctx


def wanted(config) -> bool:
    """Whether her model is fitted to the card here: on the portable drive, or when `llm.fit_to_card` is true."""
    if config.get("llm.fit_to_card", None) is not None:
        return bool(config.get("llm.fit_to_card"))
    from core.key_unlock import portable

    return portable()


def fitted(config, cards: Optional[list[dict]] = None) -> tuple[str, int]:
    """The model and context to run with: his choice (`llm.model`, `llm.num_ctx`), stepped down to the card found
    when `wanted`. Logged once when it differs from his choice."""
    chosen = str(config.get("llm.model", "") or "")
    num_ctx = int(config.get("llm.num_ctx", 0) or 0)
    if not wanted(config):
        return chosen, num_ctx
    cards = read_cards() if cards is None else cards
    model, ctx = fit(chosen, num_ctx, best_memory(cards))
    if (model, ctx) != (chosen, num_ctx) and _told.get("last") != (model, ctx):
        _told["last"] = (model, ctx)
        shown = ", ".join(f"{c['maker']} {c['vram_gb']} GB ({c['driver'] or 'no driver'})" for c in cards) or "none"
        log.info("Running %s with %d of context on this PC's card (%s) instead of %s; back on a bigger card, %s again",
                 model, ctx, shown, chosen, chosen)
    return model, ctx
