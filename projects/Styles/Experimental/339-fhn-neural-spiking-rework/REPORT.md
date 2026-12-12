# REPORT — 339-fhn-neural-spiking-rework

**Project:** 339-fhn-neural-spiking-rework
**Source:** Experimental/055-neural-spiking-delay (rework agent, nightly)
**Decision:** **REDESIGN** — source failed the audit (stale `ai.*` imports,
100% off-grid onsets, no phase-1 artifact, no ch9 drums).

---

## 1. Audit of source (055-neural-spiking-delay)

| # | Standard | Result |
|---|----------|--------|
| 0 | Runnable against current engine | **FAIL** — imports `ai.utils.constants` / `ai.utils.visualizer` (deleted in the repo reorg) |
| 1 | Engine (UnitMatrixComposer, no raw mido) | PASS |
| 2 | Zero-drift | PASS (4 voice tracks × 30720 ticks) |
| 3 | Rhythm-grid sync | **FAIL — 342/342 pitched onsets off-grid** |
| 4 | Track setup (≥4 voices) | PASS (4 voices, but no ch9 drums) |
| 5 | Two-phase artifacts | **FAIL — no `-phase1.mid`** |
| 6 | provenance.json + index.html | PASS |

Full audit: `Analysis/rework_audit.json` (written into the source project).

## 2. Identity preserved (from source)

- **Method:** 037 FitzHugh-Nagumo Neural Spiking (FHNS) — an independent FHN
  neuron per voice; voltage threshold crossing → onset; inter-spike interval
  (ISI) → pitch index. Organic, non-repetitive rhythm.
- **Key:** E natural minor (root pc 4, intervals `[0,2,3,5,7,8,10]`).
- **BPM:** 100 · 4/4.
- **Voices:** Lead (Flute 73), Tenor (Piano 0), Bass (Electric Bass 33),
  Pad (String Ensemble 48) — now **+ Drums (ch9)**.
- **Post-render flavor:** SP-013 feedback delay (documented, applied on mix).

## 3. New form (longer + more varied)

**24 bars / 8 sections** (source was 16 / 3). Drive-ramp maps FHN firing
density onto the section arc (sparse intro → densest chorus → fade).

| Section | Bars | Degrees | Drive | Lead variation |
|---------|------|---------|-------|----------------|
| Intro | 2 | i, i | 0.40 | (sparse — low drive) |
| Verse A | 4 | i, iv, v, i | 0.75 | baseline motif |
| Verse A' | 2 | iv, VII | 0.85 | **augmentation + octave (+12)** |
| Chorus | 4 | VII, iv, i, VI | 1.00 | **density rise (drums enter)** |
| Bridge | 2 | III, VI | 0.55 | **inversion + modal color** |
| Verse B | 4 | v, VII, iv, i | 0.80 | **retrograde** |
| Chorus' | 4 | VII, iv, i, VI | 1.05 | **octave doubling (−12)** |
| Outro | 2 | i, i | 0.35 | **diminution (fade)** |

Each section owns its short degree progression (no bar-0 tonic collapse).

## 4. Two-phase architecture

- **Phase 1** (`-phase1.mid`): raw FHN draft, single voice (Lead), onsets at
  raw spike ticks (off-grid by design), pitch = chromatic ISI map (no scale
  snap). 199 onsets / 192 off-grid / 64 scale-viol — the honest pre-rules
  signature.
- **Phase 2** (`-perfect.mid`): every onset snapped to the 16th grid (120),
  every pitch quantized to its **own bar's** diatonic chord tone, register
  enforced, chord-tone voice leading, ch9 drums added. Zero-drift `validate()`
  PASSED.

## 5. Dual-version humanization

`export_dual` (style=experimental, seed=339). Per-voice profile + instrument
DNA; drums anchor (2 ms), bass lays back (+8 ms), melodic voices breathe.

| Voice | n notes | mean\|shift\| (ticks) | max shift | mean\|Δvel\| |
|-------|---------|----------------------|-----------|-------------|
| Lead | 235 | 3.83 | 14 | 5.45 |
| Tenor | 209 | 4.90 | 16 | 4.25 |
| Bass | 27 | 5.82 | 12 | 3.74 |
| Pad | 24 | 2.92 | 9 | 4.46 |
| Drums | — | (1.34) | (6) | (2.05) |

## 6. Verification (real numbers)

| Metric | phase1 | perfect | humanized |
|--------|--------|---------|-----------|
| tracks | 2 | 6 | 6 |
| zero-drift (equal len) | ✓ (46080) | ✓ 5×46080 | ✓ 5×46080 |
| pitched onsets | 199 | 495 | 495 |
| off-grid | 192 | **0** | **444** (>0 ⇒ jitter ran) |
| scale violations | 64 | **0** | **0** |
| chord violations | 133 | **0** | 4* |

\* The 4 humanized chord-violations (0.8%) are boundary-jitter: a note near a
bar seam shifts a few ticks into the adjacent bar, so its `t//BAR` attribution
moves onto the neighbour chord. Pitch stays in-key (0 scale violations);
expected and musically negligible for a humanized layer.

## 7. Files

- `MIDI/339-fhn-neural-spiking-rework-phase1.mid` (+ provenance)
- `MIDI/339-fhn-neural-spiking-rework-perfect.mid` (+ provenance)
- `MIDI/339-fhn-neural-spiking-rework-humanized.mid` (+ provenance)
- `Audio/*-perfect.ogg` · `Audio/*-humanized.ogg` (+ `render_stats.json`)
- `Analysis/grid_visualization.txt` · `verify.json` · `humanize_stats.json`
- `compose.py` · `verify.py` · `render.py` · `index.html`
