---
id: K-0512
kind: lesson
title: Live checks ran on the defaults small model, and his Ollama had dropped to the processor: check both
status: confirmed
by: claude
created: 2026-12-01T19:02:53+00:00
concerns: tests/live_model_check.py, core/llm_manager.py
from: commit:cda5d113
---
Found 2026-12-01, after twenty-two live sweeps: tests/live_model_check redirects the config to a temp file, so every live check ran on default_config llm.model (llama3.2, 3B) instead of his qwen2.5:14b; it now copies his llm settings (read only) from config/config.json (_his_model_settings). And his Ollama had been on the processor since a failed automatic update on 2026-11-30 16:55 (upgrade.log: a DLL in use, rolled back; server 0.40.16 against a 0.40.19 CLI; server.log shows "discovering available GPUs..." and no "inference compute" line), so answers took 100 to 300 s. Until 2026-11-29 the RX 7900 XTX (ROCm, gfx1100) carried every layer. curl localhost:11434/api/ps shows size_vram 0 when a model is on the processor. MIA now says so in the turn level for the chosen model too (llm_manager._on_processor), not only the fallback. The fix is his (WAITING_ON 0zz9: reinstall Ollama). Before calling a reply the model got wrong or slow, check which model answered and where it ran.

Resolved 2026-12-07 without a reinstall: the PC session found the CLI and server both at 0.40.21 (the failed update finished when Ollama started that morning), server.log's "inference compute ... library=ROCm compute=gfx1100" line back, and qwen2.5:14b at 100% GPU (size_vram about 12 GB). A mixed install can heal on the next start: check versions and server.log before reinstalling.
