# REPORT — 341-rbncc-west-african-rework

**Project:** 341-rbncc-west-african-rework
**Source:** West African Polyrhythms/210-rbncc-west-african-polyrhythm (rework agent, nightly)
**Decision:** **REDESIGN** — source failed the audit on std6 (missing root
`provenance.json` + `index.html`). Engine/zero-drift/grid/harmony were green.

---

## 1. Audit of source (210-rbncc-west-african-polyrhythm)

| # | Standard | Result |
|---|----------|--------|
| 1 | Engine (UnitMatrixComposer, no raw mido) | PASS |
| 2 | Zero-drift | PASS (5 voice tracks × 61440 ticks) |
| 3 | Rhythm-grid sync | PASS (0/784 pitched onsets off-grid) |
| 4 | Track setup (≥4 voices) | PASS (5 voices incl. ch9 drums) |
| 5 | Two-phase artifacts | PASS (`-phase1.mid` present) |
| 6 | provenance.json + index.html | **FAIL — no root provenance.json, no index.html** |

Full audit: `Analysis/rework_audit.json` (written into source project).

## 2. Identity preserved (from source)

- **Method:** 082 RBNCC — Kauffman random Boolean network at the edge of chaos
  (N=16, K=2, p=0.5 → Kc=2). Same wiring seed 20260928 → transient=1, cycle=12,
  frozen=[5]. The 12-state attractor cycle vs the 16-sixteenth bar gives the
  signature **3:4 cross-rhythm**.
- **Key:** G major (pcs {7,9,11,0,2,4,6}) · **112 BPM** · 4/4.
- **Voices:** Gankogui (Marimba 12) · LeadKora (Kalimba 108) · BassDunun
  (Double Bass 43) · Balafon (Xylophone 13) · Drums (ch9).

## 3. New form (longer + more varied)

**34 bars / 10 sections** (source was 32 / 8). Per-section harmonic regions —
each section owns its own short degree progression (no bar-0 tonic collapse).

| Section | Bars | Degrees | Lead variation |
|---------|------|---------|----------------|
| Intro | 2 | I, I | (sparse) |
| Verse A | 4 | I, IV, V, I | baseline |
| Verse A' | 4 | I, IV, V, I | **augmentation** (×2 dur) |
| Chorus | 4 | I, vi, IV, V | density rise (drums full) |
| Verse B | 4 | V, IV, I, vi | **inversion** (pivot mirror) |
| Break | 2 | vi, IV | **retrograde** (reverse pitches) |
| Chorus' | 4 | I, vi, IV, V | **octave +12** |
| Bridge | 4 | ii, V, vi, IV | **counterline** (balafon denser) |
| Chorus'' | 4 | I, vi, IV, V | **octave doubling −12** |
| Outro | 2 | I, I | **diminution** (fade) |

**8 variation techniques** (requirement: ≥3): augmentation, inversion,
retrograde, octave displacement, octave doubling, density rise, counterline,
diminution.

## 4. Two-phase architecture

- **Phase 1** (`-phase1.mid`): raw RBN draft, single Kalimba voice, onsets
  jittered off-grid (±18 ticks), pitch = raw chromatic (48 + deg×3, no scale
  snap). 407 onsets / 391 off-grid / 90 scale-viol — honest pre-rules signature.
- **Phase 2** (`-perfect.mid` / `-humanized.mid`): onset snap to 16th grid,
  pitch quantized to its **own bar's** diatonic chord tone (via canonical
  `Scale7ChordDegree.get_diatonic_note`), register enforced, 5-voice West
  African texture, ch9 drums. Zero-drift `validate()` PASSED.

## 5. Dual-version humanization

`export_dual` (style=west african polyrhythms, seed=341). Per-voice profile +
instrument DNA; drums anchor, bass lays back, melodic voices breathe.

| Voice | n notes | mean\|shift\| (ticks) | max shift | mean\|Δvel\| |
|-------|---------|----------------------|-----------|-------------|
| Gankogui | 184 | 4.03 | 16 | 3.94 |
| LeadKora | 456 | 4.21 | 19 | 4.51 |
| BassDunun | 102 | **9.01** | 31 | 4.71 |
| Balafon | 137 | 3.31 | 11 | 4.20 |
| Drums | 512 | **1.10** | 5 | 3.16 |

## 6. Verification (real numbers)

| Metric | phase1 | perfect | humanized |
|--------|--------|---------|-----------|
| tracks | 2 | 6 | 6 |
| zero-drift (equal len) | ✓ (65280) | ✓ 5×65280 | ✓ 5×65280 |
| pitched onsets | 407 | 879 | 879 |
| off-grid | 391 | **0** | **798** (>0 ⇒ jitter ran) |
| scale violations | 90 | **0** | **0** |
| chord violations | 331 | **0** | 20* |

\* The 20 humanized chord-violations are boundary jitter: notes near a bar seam
shift a few ticks into the adjacent bar (pitch stays in-key → 0 scale viol).

## 7. Audio (mastered to −14 LUFS target_for_style)

| tag | duration | LUFS | true-peak | peak | silence |
|-----|----------|------|-----------|------|---------|
| perfect | 78.54 s | −14.13 | −1.0 | 0.891 | 7.1% |
| humanized | 78.55 s | −14.12 | −1.0 | 0.891 | 4.7% |

## 8. Files

- `MIDI/341-rbncc-west-african-rework-phase1.mid` (+ provenance)
- `MIDI/341-rbncc-west-african-rework-perfect.mid` (+ provenance)
- `MIDI/341-rbncc-west-african-rework-humanized.mid` (+ provenance)
- `Audio/*-perfect.ogg` · `Audio/*-humanized.ogg`
- `Analysis/grid_visualization.txt` · `verify.json` · `humanize_stats.json` · `render_stats.json`
- `compose.py` · `verify.py` · `render.py` · `index.html` · `README.md` · `provenance.json`
