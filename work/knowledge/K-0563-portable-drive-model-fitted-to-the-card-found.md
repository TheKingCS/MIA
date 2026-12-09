---
id: K-0563
kind: implementation
title: Portable drive: model fitted to the card found
status: confirmed
by: claude
created: 2026-12-09T17:11:18+00:00
concerns: core/model_fit.py, core/llm_manager.py
from: commit:b8073ce, dec:DEC-0308
---
core/model_fit.fitted(config) is applied in llm_manager.make_backend (Ollama only), wrapped so a failure keeps his choice. Wanted on the portable drive (key_unlock.portable) or llm.fit_to_card. Cards from /sys/class/drm/card*/device: only AMD on amdgpu counts (mem_info_vram_total); Intel and NVIDIA (nouveau, no proprietary driver in Fedora) mean the processor, so 3b. STEPS memory needs are estimates from qwen2.5 4-bit weights plus KV cache; unchecked on real hardware. Never steps up past his choice; a model not in STEPS is left alone.
