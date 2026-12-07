# Qwen4 for MIA: what's known and how to test it

*Written 2026-12-07 by Claude (Opus), on Zac's ask: "we need to investigate using Qwen4 that just released because it
may be a good fit for this project." Nothing switches from this: DEC-0291's rule holds (a model is run through his
Intelligence Benchmark beside today's, he reads the answers side by side, and only his word changes it).*

## 1. What's out (as reported; the official pages couldn't be read from the cloud session)

Qwen's model card (huggingface.co/Qwen/Qwen4-35B-A3B) and Ollama's library page weren't reachable from the cloud
session, so everything below is from news and community coverage of the 2026-12-04 release. **Treat each figure as
provisional until it's read off the official card on the PC.**

- **One open model so far: Qwen4-35B-A3B**, released 4 December 2026 under **Apache 2.0** (MIA can use it freely).
  A mixture-of-experts model: about 35B parameters in all (more counting its n-gram embedding table), but only about
  **3B active for each word** it writes. Reports put it at 3B to 3.8B active.
- **It reads pictures and video as well as text**, and has a **1M-token context**. MIA uses 32k today.
- **A new architecture**: most layers are Gated DeltaNet (linear attention), the rest a new "Qwen Sparse Attention".
- **Other sizes**: Qwen4-Max is cloud-only (not usable: DEC-0251 keeps his data local). A 27B open model, and
  smaller ones (a 4B is rumoured), are announced but not out, with no date.
- **Running it locally**: community guides say Ollama runs it (one says from version 0.40.21) with working tool
  calls; at 4-bit it used about 21 to 22 GB of graphics memory on a 24 GB NVIDIA card in one test. Downloads are
  reported at about 35 to 37 GB for the default tag. **No source confirms it on an AMD RX 7900 XTX (ROCm) yet**;
  it was reported running under llama.cpp with ROCm on AMD's Strix Halo (a different chip).

## 2. Why it might fit MIA

| | qwen2.5:14b (today) | Qwen4-35B-A3B (reported) |
|---|---|---|
| Work per word | 14B, all active | ~3B active: likely **faster** answers on the same card |
| Knowledge and reasoning | 2024 model | far newer, much larger in total; reported big gains on agent and tool benchmarks (Qwen's own numbers) |
| Pictures | none; a separate vision model reads sketches and receipts | built in: **one model could do both** |
| Memory on his 24 GB card | about 9 to 10 GB, room beside the others | about 21 to 22 GB at 4-bit: **little room for anything else at once** |
| Licence | Apache 2.0 | Apache 2.0 |
| Support on his card | proven | **unconfirmed** (new architecture, ROCm) |

MIA works out facts in code and the model mostly picks tools and phrases answers, so a model change is lower risk
than for most assistants: the golden set (`core/model_bench.py`) checks it picks the right tool with his words.

## 3. The risks

1. **It may not run well on his AMD card yet.** Gated DeltaNet and the new sparse attention are new; llama.cpp's
   ROCm path has had bugs with the previous family. It may need a newer Ollama than the PC can get today.
2. **Memory.** At ~21 GB it fills the card. MIA's embedding model (nomic) is small, but the vision model and a
   second model can't stay loaded beside it, so a switch between them costs seconds each time. If Qwen4 reads
   pictures well enough, the separate vision model isn't needed, which removes that cost.
3. **First-week bugs** in the model files, chat template or tool-call format are common for a new family; waiting a
   week or two for fixed builds is normal.
4. **Thinking mode**: if it thinks before answering by default (as qwen3 did), Talk needs it off, as
   `tools/intelligence_check.py` already does for qwen3; whether Qwen4 has the switch is checked in step 3 below.

## 4. How to test it (on the PC, about an hour once Ollama is reinstalled)

The PC's Ollama has been on the processor since 2026-11-30 (WAITING_ON 0zz9: reinstall it). Reinstall the newest
Ollama, which Qwen4 needs anyway, then:

1. `ollama pull` the official Qwen4-35B-A3B tag (check the name and size on ollama.com/library first; prefer
   Qwen's own upload over a community one).
2. **Speed and memory**: `python os/poc/gpu_bench.py qwen2.5:14b <the qwen4 tag>` (it takes model names) and
   watch the graphics memory. It's also worth running in the Fedora graphics card test (HW-01), where ROCm is used.
3. **Does it do MIA's job**: MIA's model test against it (Settings' model test, `core/model_bench.py`: right tool,
   with his words, speed), then his Intelligence Benchmark side by side:
   `python -m tools.intelligence_check --model <the qwen4 tag>`, written to `pc-check/` beside the 2026-11-23 run.
4. **Pictures**: one receipt and one sketch, read by it and by today's vision model.
5. He reads it and decides: keep qwen2.5:14b, switch, or wait for the 27B or a later build.

**What to look for:** right tool at least as often as qwen2.5:14b; answers no slower; it fits with the embedding
model loaded; nothing crashes over an hour of use.

## 5. For the phone

Qwen4-35B is far too big for the phone (it runs Qwen 2.5 1.5B). When a small Qwen4 (the rumoured 4B or similar) is
out, it goes through the phone's own model test (`docs/PHONE_MODEL_TEST.md`) the same way.

## Sources (read 2026-12-07)

- https://www.marktechpost.com/2026/12/04/alibaba-qwen4-35b-a3b-open-weight-moe-1m-context/
- https://letsdatascience.com/news/alibaba-qwen-releases-open-weight-qwen4-35b-a3b-under-apache-dfa38350
- https://thenewstack.io/?p=22845468
- https://sebastianraschka.com/blog/2026/good-morning-qwen4.html
- https://vllm.ai/blog/2026-12-04-qwen4-35b-a3b
- https://vdf.ai/blog/qwen-4/
- https://www.yottalabs.ai/post/qwen-4-release-date-what-is-known-how-to-prepare-2026
- https://atomic.chat/blog/guides/how-to-run-qwen-4-35b-locally

## 6. Results on his PC (2026-12-07, Claude at the PC)

Ollama 0.40.21 (CLI and server), on the RX 7900 XTX through ROCm 7.1. Tag: **`qwen4:35b-a3b`** (Qwen's own upload in
Ollama's library, the same as `latest` and `35b-a3b-q4_K_M`): Q4_K_M, a 36 GB download (33.6 GiB of weights and a
0.84 GiB vision part), "requires 0.40.21".

| | qwen2.5:14b (today) | qwen4:35b-a3b |
|---|---|---|
| On the card | 11.4 GiB, 100% GPU | 20.7 GiB, 100% GPU (all 42 layers); its 13.1 GiB n-gram table stays in system memory, as designed |
| With the embedding model too | fits | fits: 21.0 GiB, both 100% GPU (no room for the vision model beside it) |
| First load | 16 s | 70 s |
| Writes (tokens a second, warm) | 69 | 41 |
| Reads a prompt (tokens a second) | ~2,900 | ~500 |
| Golden set, right tool (`core/model_bench.py`, 316 cases, 29 in code) | **307** | **282** |
| Golden set, median per case | 0.7 s | 3.8 s |
| Intelligence Benchmark, 112 questions: flagged | 0 | 4 (a number it made up, caught and replaced) |
| Intelligence Benchmark: median, whole run | 1.3 s, 4 min | 8.9 s, 21 min |
| Receipt (synthetic test picture) | right (Qwen2.5-VL 7B, 44 s) | right (97 s with its first load) |
| Bed sketch: how many 8 ft 2x10s (answer 6) | 3, wrong (Qwen2.5-VL 7B) | **6, right**, with the working shown |

What else showed:
- **It thinks by default** (briefly); `think: false` turns it off cleanly. Every test above ran with it off, as Talk would.
- **Runaway answers**: once it wrote 3,900 tokens without stopping until the five-minute limit (golden-set case
  "delete task"). Typical of a new family's first builds.
- **Where it missed the right tool**, it mostly looked something up instead of doing what was asked ("delete the
  calendar event" → list the calendar; "record a sale" → list products; "buy one" → list rewards), and left
  calculators unused (units, Ohm's law).
- The 3B-active design didn't make it faster here: the reading speed is the cost, and MIA's prompts are long.

**Verdict for Zac (his call, DEC-0291):** keep qwen2.5:14b for Talk; it's right more often and several times faster.
Qwen4 is the better *picture* reader (it did the sketch's sum the 7B vision model got wrong) and fits beside the
embedding model, so it's the candidate for reading pictures and for MIA OS's "hands by looking" (DEC-0305 H4), and
worth testing again when the 27B or fixed builds come out. The answers side by side are in `pc-check/`
(`intelligence-qwen4-35b-a3b.md` beside today's `intelligence-qwen2.5-14b.md`; they hold his real records, so they
stay out of git).